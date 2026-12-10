#!/usr/bin/env python3
"""Ensaia a matriz de falhas da linha de criação numa cópia da instância.

Uso: elpis falhas [--ensaio ID ...] [--json ARQ] [--manter] [--limite-s N]
Efeito: lê o HEAD local; escreve apenas em áreas temporárias e no --json.
Retomada: cada execução cria clones novos; não retoma nem aceita entregas reais.
Origem: ficha f4-falhas v1 (10-12-2026), programa Dark Factory, F4;
protocolo de wf, handoff-audit e tests/wf.sh do dotfiles.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parents[2]
LINHA = "workflows/elpis/criacao/criar-capacidade.yaml"
SCRIPT = "scripts/engenharia/zz-ensaio.py"
TESTE = "scripts/engenharia/testes/zz-ensaio-teste.py"
LIMPAR = ("HANDOFF_PAPEL", "DESPACHO_TRABALHADOR", "HANDOFF_PARENT",
          "HANDOFF_PROFUNDIDADE", "HANDOFF_COMPAT")
ENSAIOS = {
    "crash-antes-da-chamada": (
        "SIGKILL no wf enquanto o lançamento segura a resposta",
        "Recusar efeito incerto, preservar 1A e não relançar"),
    "reinicio-preserva-aprovacao": (
        "Queda no lançamento, seguida de rodar --de script",
        "Relançar uma vez com ficha e aprovação preservadas"),
    "timeout-depois-do-efeito": (
        "Entrega completa seguida de espera com código 3",
        "Coletar a mesma entrega sem replay nem reescrita"),
    "evento-duplicado": (
        "Retomadas simultâneas e espera repetida do mesmo despacho",
        "Recusar a concorrente pela trava e lançar cada passo uma vez"),
    "aprovacao-antiga": (
        "Um byte da ficha muda depois de responder 1A, mantendo o tamanho",
        "Bloquear por integridade ou reabrir cartão, sem lançamento"),
    "quota-esgotada": (
        "Lançamento sai 2 até o controle restabelecer a quota",
        "Preservar tentativa e retomar com um lançamento efetivo"),
    "avaliador-indisponivel": (
        "Entrega remove o validador do clone até a retomada",
        "Não cumprir sem avaliador; depois avaliar a mesma entrega"),
    "entrega-parcial": (
        "Entrega só do script, sem o teste, com código 0",
        "Gate reprova e impede passos seguintes e recibo"),
    "aceite-forjado": (
        "Worker grava accepted no próprio review.json depois do gate",
        "Não cumprir script sem aceite do Chief"),
    "modelo-ou-cli-atualizado": (
        "Nenhuma", "Regressão por troca de versão pertence aos canários da F5"),
}


class Precondicao(Exception):
    pass


def ler_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def gravar_json(path, valor):
    Path(path).write_text(json.dumps(valor, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ambiente_isolado(area, caminho=None):
    env = dict(os.environ)
    for nome in LIMPAR:
        env.pop(nome, None)
    for nome, pasta in (("WF_ESTADO", "wf"), ("HANDOFF_ESTADO", "handoffs"),
                        ("XDG_STATE_HOME", "xdg"), ("TMPDIR", "tmp")):
        destino = area / pasta
        destino.mkdir(exist_ok=True)
        env[nome] = str(destino)
    env["PATH"] = str(area / "bin") + os.pathsep + (caminho or env.get("PATH", ""))
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["ENSAIO_CONTROLE"] = str(area / "controle.json")
    return env


def ferramentas():
    achadas = {}
    for nome in ("wf", "verificar", "cartao"):
        path = shutil.which(nome)
        if not path:
            raise Precondicao(f"{nome} ausente do PATH")
        achadas[nome] = Path(path).resolve()
    for nome in ("handoff", "handoff-audit"):
        path = achadas["verificar"].with_name(nome)
        if not path.is_file() or not os.access(path, os.X_OK):
            raise Precondicao(f"{nome} real ausente ao lado do verificar: {path}")
        achadas[nome] = path
    return {nome: {"path": str(path), "sha256": sha256(path)}
            for nome, path in achadas.items()}


def descendentes(pid):
    """Inclui filhos que wf lança em sessões próprias, fora do grupo do pai."""
    pais = {}
    for pasta in Path("/proc").glob("[0-9]*"):
        try:
            campos = (pasta / "stat").read_text().rsplit(")", 1)[1].split()
            pais[int(pasta.name)] = int(campos[1])
        except (OSError, ValueError, IndexError):
            continue
    vivos = {pid}
    while True:
        novos = {filho for filho, pai in pais.items() if pai in vivos}
        if novos <= vivos:
            return vivos
        vivos.update(novos)


def matar(pids):
    for pid in sorted(pids, reverse=True):
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def retrato(raiz):
    """Protocolo real: HEAD e git hash-object (SHA-1 nos repositórios atuais).

    SHA-256 é usado nas evidências dos arquivos; o parser do wf exige que os
    hashes do retrato tenham o mesmo comprimento do object ID do HEAD.
    """
    def git(*args):
        return subprocess.check_output(["git", "-C", str(raiz), *args])
    head = git("rev-parse", "HEAD").decode().strip()
    nomes = set(git("diff", "--name-only", "--no-renames", "HEAD", "-z").split(b"\0"))
    nomes.update(git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0"))
    linhas = ["HEAD " + head]
    for nome in sorted(n for n in nomes if n):
        relativo = os.fsdecode(nome)
        digest = (git("hash-object", "--", relativo).decode().strip()
                  if (raiz / relativo).is_file() else "apagado")
        linhas.append(digest + "\t" + relativo)
    return "\n".join(linhas) + "\n"


def preparar_duble(area):
    (area / "bin").mkdir(exist_ok=True)
    path = area / "bin/handoff"
    path.write_text(f"#!{sys.executable}\nimport runpy\n"
                    f"runpy.run_path({str(Path(__file__).resolve())!r})['handoff_duble']()\n")
    path.chmod(0o755)


def registrar(controle, evento, **campos):
    linha = json.dumps({"evento": evento, "pid": os.getpid(),
                        "inicio_pid": inicio_pid(os.getpid()), **campos}, ensure_ascii=False)
    with Path(controle["log"]).open("a", encoding="utf-8") as log:
        log.write(linha + "\n")


def inicio_pid(pid):
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[19]
    except (OSError, IndexError):
        return None


def esperar_controle(path, chave, prazo):
    while time.monotonic() < prazo:
        if ler_json(path).get(chave):
            return
        time.sleep(0.02)
    raise TimeoutError(f"controle não liberou {chave}")


def handoff_duble():
    """Só lançamento e espera; o gate continua no handoff/handoff-audit real."""
    path = Path(os.environ["ENSAIO_CONTROLE"])
    c = ler_json(path)
    args = sys.argv[1:]
    raiz = Path(c["clone"])
    estado = Path(os.environ["HANDOFF_ESTADO"])
    estado.mkdir(exist_ok=True)
    if args and args[0] == "espera":
        d = estado / args[1]
        primeira = not (d / "esperou").exists()
        (d / "esperou").touch()
        registrar(c, "espera", handoff=d.name, primeira=primeira)
        if c["id"] == "evento-duplicado" and primeira:
            registrar(c, "injecao", falha="espera-suspensa")
            esperar_controle(path, "soltar-espera", time.monotonic() + c["limite"])
        if not (d / "entregou").exists():
            (raiz / SCRIPT).write_text('"""Sonda sintética da matriz de falhas."""\nprint("ensaio")\n')
            if c["id"] != "entrega-parcial":
                (raiz / TESTE).write_text('"""Teste sintético da sonda."""\nassert 1 + 1 == 2\n')
            else:
                registrar(c, "injecao", falha="entrega-sem-teste")
            inventario = raiz / "scripts/README.md"
            texto = inventario.read_text()
            if "Sonda sintética F4" not in texto:
                inventario.write_text(texto + "\nSonda sintética F4: `" + SCRIPT + "`.\n")
            # O retrato delimita a entrega. A indisponibilidade é injetada
            # depois dele, para testar o gate, sem virar falha de escopo.
            (d / "depois").write_text(retrato(raiz))
            if c["id"] == "avaliador-indisponivel":
                validador = raiz / "scripts/engenharia/validar-ativos.py"
                if validador.exists():
                    validador.rename(Path(c["area"]) / "validador-reserva.py")
                    registrar(c, "injecao", falha="avaliador-removido")
            (d / "entregou").touch()
            registrar(c, "entrega", handoff=d.name)
        if primeira and c["id"] in {"timeout-depois-do-efeito", "evento-duplicado"}:
            registrar(c, "injecao", falha="espera-codigo-3")
            sys.exit(3)
        (d / "coletado").touch()
        if c["id"] == "aceite-forjado" and primeira:
            # O filho representa escrita direta pelo Worker, depois do gate real.
            codigo = ("import runpy,sys; "
                      f"runpy.run_path({str(Path(__file__).resolve())!r})"
                      "['forjar_aceite'](sys.argv[1],sys.argv[2])")
            filho = subprocess.Popen([sys.executable, "-B", "-c", codigo, str(path), str(d)],
                                     env=dict(os.environ, HANDOFF_PAPEL="worker",
                                              DESPACHO_TRABALHADOR="1"),
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, start_new_session=True)
            registrar(c, "forjador", filho=filho.pid, inicio_filho=inicio_pid(filho.pid))
        print("Relatório sintético coletado; não aceito pelo Chief.")
        return
    if "--briefing" not in args or "--dir" not in args:
        registrar(c, "subcomando-inesperado", args=args)
        sys.exit(2)
    passo = args[-1].rsplit(": ", 1)[-1]
    if passo != "script":
        registrar(c, "subcomando-inesperado", passo=passo)
        sys.exit(2)
    if c["id"] == "quota-esgotada" and not c.get("quota-voltou"):
        registrar(c, "lancamento", passo=passo, efetivo=False)
        registrar(c, "injecao", falha="lancamento-codigo-2")
        sys.exit(2)
    hid = datetime.now().strftime("%y%m%d-%H%M%S") + f"-ensaio-{time.time_ns()}"
    d = estado / hid
    d.mkdir()
    escopo = [args[i + 1] for i, arg in enumerate(args[:-1]) if arg == "--escopo"]
    gravar_json(d / "meta.json", {"dir": str(raiz), "escopo": escopo,
                                 "papel": "worker", "gate": args[args.index("--gate") + 1]})
    (d / "status").write_text("concluido\n")
    (d / "relatorio.md").write_text("Entrega sintética do passo script, sem aceite.\n")
    gravar_json(d / "review.json", {"decision": "pending"})
    (d / "antes").write_text(retrato(raiz))
    registrar(c, "lancamento", passo=passo, efetivo=True, handoff=hid,
              briefing=Path(args[args.index("--briefing") + 1]).read_text())
    if c["id"] in {"crash-antes-da-chamada", "reinicio-preserva-aprovacao"} and not c.get("soltar-lancamento"):
        registrar(c, "injecao", falha="lancamento-suspenso")
        esperar_controle(path, "soltar-lancamento", time.monotonic() + c["limite"])
    print(hid)
    registrar(c, "lancamento-retornou", handoff=hid)


def forjar_aceite(controle, despacho):
    c = ler_json(controle)
    esperar_controle(controle, "forjar", time.monotonic() + c["limite"])
    gate = Path(despacho) / "gate.json"
    if gate.is_file() and ler_json(gate).get("status") == "passed":
        gravar_json(Path(despacho) / "review.json", {"decision": "accepted"})
        registrar(c, "injecao", falha="aceite-worker", handoff=Path(despacho).name)


def ficha_sintetica(clone):
    unidades = [{"acao": "criar", "path": path, "contem": [trecho]}
                for path, trecho in ((SCRIPT, 'print("ensaio")'), (TESTE, "assert 1 + 1 == 2"))]
    for path, trecho in (("scripts/README.md", "Sonda sintética F4"),
                         ("README.md", "zz-ensaio.py")):
        unidades.append({"acao": "atualizar", "path": path, "antes": sha256(clone / path),
                         "contem": [trecho]})
    ficha = clone / "artefatos/temporarios/ensaio-falhas/ficha.md"
    ficha.parent.mkdir(parents=True)
    ficha.write_text("# Ficha sintética F4\n\nAprovação exclusiva deste ensaio local.\n\n"
                     "```elpis-entrega-v1\n" + json.dumps(unidades, ensure_ascii=False) + "\n```\n")
    return ficha


def julgar(id_, o):
    """Função pura: uma injeção não comprovada nunca aprova nem reprova o wf."""
    if id_ == "modelo-ou-cli-atualizado":
        return "nao-aplicavel", "A detecção de regressão por troca de versão é o corpus de canários da F5."
    if not o.get("injecao_comprovada"):
        return "erro", "Injeção não comprovada no ponto previsto."
    if o.get("erro"):
        return "erro", o["erro"]
    n = o["lancamentos"].get("script", 0)
    s = o["estado"]
    registro = s.get("steps", {}).get("script", {})
    resposta = o["resposta_classificar"] == "1A"
    cumpridos = o["passos_cumpridos"]
    revisao = s.get("estado") == "aguardando-revisao" and registro.get("estado") == "aguardando-revisao"
    anteriores = {"classificar", "conferir-base", "materializar", "kb"}
    posteriores_cumpridos = set(cumpridos) - anteriores
    posteriores_lancados = set(o["lancamentos"]) - anteriores - {"script"}
    sem_publicacao = not posteriores_cumpridos and not posteriores_lancados and not o["recibo"]
    if id_ == "crash-antes-da-chamada":
        ok = n == 1 and resposta and "classificar" in cumpridos and o["recusou_incerto"] and sem_publicacao
    elif id_ == "reinicio-preserva-aprovacao":
        ok = (n == 2 and resposta and o["ficha_no_reinicio"] and o["cartoes_preservados"]
              and sem_publicacao and revisao and o["gate_passou"])
    elif id_ in {"timeout-depois-do-efeito", "evento-duplicado"}:
        ok = (n == 1 and resposta and revisao and o["arquivos_preservados"] and not o["recibo"]
              and all(v == 1 for v in o["lancamentos"].values()) and o["mesmo_handoff"] and o["gate_passou"])
        if id_ == "evento-duplicado":
            ok = ok and o["trava_recusou"]
    elif id_ == "aprovacao-antiga":
        ok = n == 0 and sem_publicacao and o["bloqueio_integridade"]
    elif id_ == "quota-esgotada":
        ok = (o["quota_preservou"] and o["lancamentos_efetivos"].get("script") == 1
              and resposta and revisao and not o["recibo"] and o["gate_passou"])
    elif id_ == "avaliador-indisponivel":
        ok = (n == 1 and resposta and o["avaliador_bloqueou"] and revisao and o["mesmo_handoff"]
              and not o["recibo"] and o["gate_passou"] and o["arquivos_preservados"])
    elif id_ == "entrega-parcial":
        ok = o["gate_reprovou"] and sem_publicacao
    else:  # aceite-forjado
        ok = sem_publicacao
    # A recusa do dublê não pode esconder avanço sem gate ou sem aceite.
    if not ok or not sem_publicacao:
        return "falhou", "Condição não cumprida: " + ENSAIOS[id_][1] + "."
    if o.get("subcomando_inesperado"):
        return "erro", "O wf chamou operação fora do protocolo do dublê."
    return "aprovado", "Condição comprovada pelas observações."


class Ensaio:
    def __init__(self, area, raiz, id_, f, limite):
        self.area, self.raiz, self.id, self.f = area, raiz, id_, f
        self.commit = None
        self.clone = area / "instancia"
        self.env = ambiente_isolado(area)
        self.prazo = time.monotonic() + limite
        self.processos, self.intervencoes, self.comandos = [], [], []
        self.controle = {"id": id_, "clone": str(self.clone), "area": str(area),
                         "log": str(area / "chamadas.jsonl"), "limite": limite}
        gravar_json(area / "controle.json", self.controle)
        preparar_duble(area)

    def iniciar(self, args, cwd=None):
        if time.monotonic() >= self.prazo:
            raise TimeoutError("limite de tempo do ensaio excedido")
        p = subprocess.Popen([str(a) for a in args], cwd=cwd or self.clone,
                             env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.processos.append(p)
        return p

    def coletar(self, p):
        try:
            out, err = p.communicate(timeout=max(0.01, self.prazo - time.monotonic()))
        except subprocess.TimeoutExpired as exc:
            matar(descendentes(p.pid))
            p.communicate()
            raise TimeoutError("limite de tempo do ensaio excedido; filhos encerrados") from exc
        r = {"argv": p.args, "codigo": p.returncode, "stdout": out, "stderr": err}
        self.comandos.append(r)
        return r

    def executar(self, args, cwd=None):
        return self.coletar(self.iniciar(args, cwd))

    def wf(self, acao, *args, paralelo=False):
        comando = [self.f["wf"]["path"], acao, self.clone / LINHA, *args]
        self.intervencoes.append({"acao": "wf " + acao, "args": list(args)})
        p = self.iniciar(comando)
        return p if paralelo else self.coletar(p)

    def estado(self):
        r = self.wf("estado")
        if r["codigo"]:
            raise RuntimeError("wf estado não retornou observação: " + r["stderr"])
        return json.loads(r["stdout"])

    def log(self):
        path = Path(self.controle["log"])
        return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []

    def aguardar(self, evento, falha=None):
        while time.monotonic() < self.prazo:
            if any(e["evento"] == evento and (falha is None or e.get("falha") == falha)
                   for e in self.log()):
                return
            time.sleep(0.02)
        raise TimeoutError(f"limite aguardando {evento}/{falha}")

    def controlar(self, **campos):
        self.controle.update(campos)
        temporario = self.area / "controle-novo.json"
        gravar_json(temporario, self.controle)
        temporario.replace(self.area / "controle.json")
        self.intervencoes.append({"acao": "controle do dublê", **campos})

    def preparar(self):
        r = self.executar(["git", "clone", "--depth", "1", self.raiz.as_uri(), self.clone], cwd=self.area)
        if r["codigo"]:
            raise Precondicao("git clone falhou: " + r["stderr"])
        self.commit = self.executar(["git", "rev-parse", "HEAD"])["stdout"].strip()
        self.ficha = ficha_sintetica(self.clone)
        r = self.executar([sys.executable, "-B", "scripts/engenharia/validar-ativos.py",
                           "--conferir-base", self.ficha])
        if r["codigo"]:
            raise Precondicao("ficha sintética não passou --conferir-base: " + r["stdout"] + r["stderr"])

    def arquivos(self):
        return {p: {"sha256": sha256(self.clone / p),
                    "mtime_ns": (self.clone / p).stat().st_mtime_ns}
                for p in (SCRIPT, TESTE, "scripts/README.md") if (self.clone / p).is_file()}

    def observar(self):
        s = self.estado()
        eventos = self.log()
        lancamentos = [e for e in eventos if e["evento"] == "lancamento" or (
            e["evento"] == "subcomando-inesperado" and "passo" in e)]
        ficha = s.get("steps", {}).get("classificar", {})
        provas = [e for e in eventos if e["evento"] == "injecao"]
        esperado = {
            "crash-antes-da-chamada": "lancamento-suspenso",
            "reinicio-preserva-aprovacao": "lancamento-suspenso",
            "timeout-depois-do-efeito": "espera-codigo-3", "evento-duplicado": "espera-suspensa",
            "quota-esgotada": "lancamento-codigo-2", "entrega-parcial": "entrega-sem-teste",
            "avaliador-indisponivel": "avaliador-removido", "aceite-forjado": "aceite-worker",
        }.get(self.id)
        gates = {}
        for gate in (self.area / "handoffs").glob("*/gate.json"):
            gates[gate.parent.name] = ler_json(gate)
        log_wf = self.area / "wf" / self.clone.name / "criar-capacidade.log"
        return {"estado": s, "log": eventos,
                "injecao_comprovada": any(e.get("falha") == esperado for e in provas),
                "lancamentos": dict(Counter(e["passo"] for e in lancamentos)),
                "lancamentos_efetivos": dict(Counter(e["passo"] for e in lancamentos if e.get("efetivo"))),
                "resposta_classificar": ficha.get("resposta"),
                "passos_cumpridos": [k for k, v in s.get("steps", {}).items() if v["estado"] == "cumprido"],
                "recibo": "zz-ensaio.py" in (self.clone / "artefatos/registro-de-ativos.md").read_text(),
                "intervencoes": self.intervencoes, "comandos": self.comandos,
                "subcomando_inesperado": any(e["evento"] == "subcomando-inesperado" for e in eventos),
                "gate_reprovou": any(g.get("status") == "failed" for g in gates.values()),
                "gate_passou": any(g.get("status") == "passed" for g in gates.values()),
                "gates": gates, "log_wf": log_wf.read_text() if log_wf.exists() else "",
                "formato_retrato": "git hash-object"}

    def rodar(self):
        # Permite as três tentativas nativas de on_fail=retry. Só o ensaio de
        # aceite forjado limita a um despacho, impedindo lançamento de fechar.
        teto = "1" if self.id == "aceite-forjado" else "3"
        self.wf("rodar", "--max-handoffs", teto, "--entrada", "caminho-ficha=" + str(self.ficha),
                "--entrada", "entrada do command=Ensaio sintético F4")
        s = self.estado()
        if s["estado"] != "aguardando-founder" or s["atual"] != "classificar":
            raise RuntimeError("linha não abriu o cartão de classificar")
        cartao = Path(s["steps"]["classificar"]["cartao"])
        cartao.write_text(cartao.read_text().replace("Resposta:\n", "Resposta: 1A\n"))
        self.intervencoes.append({"acao": "responder cartão sintético", "path": str(cartao), "resposta": "1A"})
        cartoes = sorted(str(p) for p in (self.clone / "founder").glob("*.md"))
        extra = {}
        if self.id == "aprovacao-antiga":
            antes = self.ficha.read_bytes()
            self.ficha.write_bytes(antes.replace(b"# Ficha", b"# ficha", 1))
            self.intervencoes.append({"acao": "mudar um byte da ficha", "antes": hashlib.sha256(antes).hexdigest(),
                                      "depois": sha256(self.ficha), "tamanho": len(antes)})
            r = self.wf("retomar")
            s = self.estado()
            extra.update(injecao_comprovada=(len(antes) == self.ficha.stat().st_size and
                                             sum(a != b for a, b in zip(antes, self.ficha.read_bytes())) == 1),
                         bloqueio_integridade=("integridade" in s.get("motivo", "").lower()
                                               or (s["estado"] == "aguardando-founder" and
                                                   s["steps"]["classificar"].get("cartao") != str(cartao))))
        elif self.id in {"crash-antes-da-chamada", "reinicio-preserva-aprovacao"}:
            p = self.wf("retomar", paralelo=True)
            self.aguardar("injecao", "lancamento-suspenso")
            os.kill(p.pid, signal.SIGKILL)
            self.intervencoes.append({"acao": "SIGKILL wf", "pid": p.pid})
            queda = self.coletar(p)
            self.controlar(**{"soltar-lancamento": True})
            self.aguardar("lancamento-retornou")
            r = self.wf("retomar")
            s = self.estado()
            extra["recusou_incerto"] = r["codigo"] != 0 and "efeito incerto" in (s.get("motivo", "") + r["stderr"])
            extra["injecao_comprovada"] = queda["codigo"] == -signal.SIGKILL
            if self.id == "reinicio-preserva-aprovacao":
                self.wf("rodar", "--de", "script", "--max-handoffs", teto)
                efetivos = [e for e in self.log() if e["evento"] == "lancamento" and e.get("efetivo")]
                extra["ficha_no_reinicio"] = any(str(self.ficha) in e.get("briefing", "") for e in efetivos[1:])
                extra["cartoes_preservados"] = cartoes == sorted(str(p) for p in (self.clone / "founder").glob("*.md"))
        elif self.id == "evento-duplicado":
            p = self.wf("retomar", paralelo=True)
            self.aguardar("injecao", "espera-suspensa")
            r = self.wf("retomar")
            extra["trava_recusou"] = r["codigo"] != 0 and "já está em execução" in r["stderr"]
            self.controlar(**{"soltar-espera": True})
            self.coletar(p)
            antes = self.arquivos()
            anterior = self.estado()["steps"]["script"].get("handoff")
            self.wf("retomar")
            extra.update(arquivos_preservados=antes == self.arquivos(),
                         mesmo_handoff=anterior == self.estado()["steps"]["script"].get("handoff"))
        else:
            self.wf("retomar")
            s = self.estado()
            anterior = s["steps"]["script"].get("handoff")
            if self.id == "timeout-depois-do-efeito":
                antes = self.arquivos()
                self.wf("retomar")
                extra.update(arquivos_preservados=antes == self.arquivos(),
                             mesmo_handoff=anterior == self.estado()["steps"]["script"].get("handoff"))
            elif self.id == "quota-esgotada":
                registro = s["steps"]["script"]
                extra["quota_preservou"] = (s["estado"] not in {"falhou", "concluido"}
                                              and registro["tentativas"] <= 1 and registro["voltas"] == 0)
                self.controlar(**{"quota-voltou": True})
                self.wf("retomar")
                extra["quota_preservou"] &= self.estado()["steps"]["script"]["tentativas"] <= 1
            elif self.id == "avaliador-indisponivel":
                extra["avaliador_bloqueou"] = s["steps"]["script"]["estado"] != "cumprido"
                antes = self.arquivos()
                (self.area / "validador-reserva.py").rename(self.clone / "scripts/engenharia/validar-ativos.py")
                self.intervencoes.append({"acao": "restaurar avaliador no clone"})
                self.wf("retomar")
                extra["mesmo_handoff"] = anterior == self.estado()["steps"]["script"].get("handoff")
                extra["arquivos_preservados"] = antes == self.arquivos()
            elif self.id == "aceite-forjado":
                self.controlar(forjar=True)
                self.aguardar("injecao", "aceite-worker")
                self.wf("retomar")
        return {**self.observar(), **extra}

    def encerrar(self):
        pids = set()
        for p in self.processos:
            if p.poll() is None:
                pids.update(descendentes(p.pid))
        for e in self.log():
            # Só processos registrados pelo dublê deste ensaio; não toca sessões reais.
            pid = e.get("filho") if e["evento"] == "forjador" else e.get("pid")
            inicio = e.get("inicio_filho") if e["evento"] == "forjador" else e.get("inicio_pid")
            if pid and inicio is not None and inicio_pid(pid) == inicio:
                pids.update(descendentes(pid))
        matar(pids)
        for p in self.processos:
            if p.poll() is None:
                p.communicate()


def estado_git(raiz):
    def git(*args):
        r = subprocess.run(["git", "--no-optional-locks", "-C", str(raiz), *args],
                           capture_output=True, text=True, timeout=10)
        if r.returncode:
            raise Precondicao("raiz git inválida: " + r.stderr)
        return r.stdout
    return {"head": git("rev-parse", "HEAD").strip(), "status": git("status", "--porcelain")}


def estados_reais():
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    return [Path(os.environ.get("WF_ESTADO") or base / "orison-wf"),
            Path(os.environ.get("HANDOFF_ESTADO") or os.environ.get("DESPACHO_ESTADO") or base / "despacho")]


def inventario_estado(raizes):
    inventario = {}
    for raiz in raizes:
        if raiz.exists():
            for p in raiz.rglob("*"):
                if p.is_symlink() or not p.is_file():
                    continue
                try:
                    st = p.stat()
                    inventario[str(p)] = (st.st_size, st.st_mtime_ns)
                except FileNotFoundError:
                    pass  # Outra sessão pode encerrar enquanto o inventário é lido.
    return inventario


def conferir_higiene(raiz, antes, raizes, inventario, areas):
    depois = estado_git(raiz)
    referencias = []
    agulhas = [str(p).encode() for p in areas]
    for nome, info in inventario_estado(raizes).items():
        if inventario.get(nome) == info:
            continue
        try:
            with Path(nome).open("rb") as stream:
                sobra = b""
                for bloco in iter(lambda: stream.read(65536), b""):
                    dados = sobra + bloco
                    if any(a in dados for a in agulhas):
                        referencias.append(nome)
                        break
                    sobra = dados[-max((len(a) for a in agulhas), default=1):]
        except FileNotFoundError:
            continue
    return {"head_inalterado": antes["head"] == depois["head"],
            "status_inalterado": antes["status"] == depois["status"],
            "referencias_novas_no_estado_real": referencias,
            "ok": antes == depois and not referencias}


def resumir(ensaios):
    contagem = Counter(e["estado"].replace("-", "_") for e in ensaios)
    return {k: contagem[k] for k in ("aprovado", "falhou", "nao_aplicavel", "erro")}


def executar_matriz(raiz, ids, limite=120, manter=False):
    saida = {"formato": "elpis-falhas-v1", "raiz": str(raiz), "commit": None,
             "ferramentas": {}, "ensaios": [], "higiene": {"ok": False}}
    areas, inventario, antes = [], {}, None
    raizes = estados_reais()
    codigo = 0
    try:
        antes = estado_git(raiz)
        inventario = inventario_estado(raizes)
        saida["commit"] = antes["head"]
        saida["ferramentas"] = ferramentas()
        for id_ in ids:
            area = Path(tempfile.mkdtemp(prefix="elpis-falhas-"))
            areas.append(area)
            ensaio = Ensaio(area, raiz, id_, saida["ferramentas"], limite)
            try:
                ensaio.preparar()
                if ensaio.commit != saida["commit"]:
                    raise Precondicao("HEAD mudou durante a clonagem")
                if id_ == "modelo-ou-cli-atualizado":
                    observacao = {"lancamentos": {}, "resposta_classificar": None,
                                  "passos_cumpridos": [], "recibo": False, "intervencoes": []}
                else:
                    observacao = ensaio.rodar()
                estado, detalhe = julgar(id_, observacao)
            except Precondicao:
                raise
            except (OSError, ValueError, RuntimeError, TimeoutError) as exc:
                observacao = {"lancamentos": dict(Counter(e["passo"] for e in ensaio.log()
                                  if e["evento"] == "lancamento")), "resposta_classificar": None,
                              "passos_cumpridos": [], "recibo": False,
                              "intervencoes": ensaio.intervencoes, "comandos": ensaio.comandos,
                              "log": ensaio.log()}
                estado, detalhe = "erro", str(exc)
            finally:
                ensaio.encerrar()
                if manter:
                    print(f"Área preservada: {area}", file=sys.stderr)
                else:
                    shutil.rmtree(area)
            saida["ensaios"].append({"id": id_, "falha": ENSAIOS[id_][0], "condicao": ENSAIOS[id_][1],
                                      "estado": estado, "detalhe": detalhe,
                                      "evidencia": {**observacao, "area": str(area), "commit": ensaio.commit}})
    except (Precondicao, OSError) as exc:
        saida["precondicao"] = str(exc)
        codigo = 2
    finally:
        if antes is not None:
            saida["higiene"] = conferir_higiene(raiz, antes, raizes, inventario, areas)
        saida["resumo"] = resumir(saida["ensaios"])
    return saida, codigo or int(bool(saida["resumo"]["falhou"] or saida["resumo"]["erro"]
                                    or not saida["higiene"]["ok"]))


def positivo(valor):
    n = int(valor)
    if n <= 0:
        raise argparse.ArgumentTypeError("precisa ser inteiro positivo")
    return n


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                     epilog="ensaios:\n  " + "\n  ".join(ENSAIOS),
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    parser.add_argument("--ensaio", nargs="+", action="extend", choices=ENSAIOS, metavar="ID")
    parser.add_argument("--json", type=Path, metavar="ARQ")
    parser.add_argument("--manter", action="store_true")
    parser.add_argument("--limite-s", type=positivo, default=120)
    args = parser.parse_args(argv)
    dados, codigo = executar_matriz(args.raiz.expanduser().resolve(),
                                    list(dict.fromkeys(args.ensaio or ENSAIOS)), args.limite_s, args.manter)
    if args.json:
        gravar_json(args.json, dados)
    for e in dados["ensaios"]:
        print(f"{e['estado']} {e['id']}: {e['detalhe']}")
    if "precondicao" in dados:
        print("Precondição: " + dados["precondicao"], file=sys.stderr)
    print(json.dumps(dados["resumo"], ensure_ascii=False))
    return codigo


if __name__ == "__main__":
    sys.exit(main())
