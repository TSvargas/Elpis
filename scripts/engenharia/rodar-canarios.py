#!/usr/bin/env python3
"""Roda o corpus de canários da linha e mede troca de modelo e retirada de componente.

Uso: python3 -B scripts/engenharia/rodar-canarios.py --raiz RAIZ MODO [ARGS]
Modos: conferir, rodar, comparar, gabarito. Origem: ficha f5-canarios v1,
programa Dark Factory, 10-12-2026; consumidor: criar-script e comando elpis.
Efeito: conferir escreve só em cópias temporárias; rodar despacha Workers pelo
handoff e grava resultados no estado próprio. Nunca escreve na raiz. Gabarito
exige uma cópia temporária preparada. Recusa motores auto e agy e saídas na raiz.
Retomada: repetir conferir; rodar inicia outra medição, sem reutilizar despachos.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import yaml

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parents[2]
CORPUS = "scripts/engenharia/canarios/corpus.yaml"
CASOS = "scripts/engenharia/canarios/casos.py"
LIVRO = "artefatos/contracts/PREMISSAS.yaml"
CONJUNTOS = ("ajuste", "reservado")
ESTADOS = ("passou", "falhou", "erro")
TERMINAIS = ("concluido", "falhou", "limite", "interrompido")
CHAVES_RODADA = {"formato", "modo", "raiz", "commit", "motor", "modelo", "esforco",
                 "sem", "versoes", "canarios", "resumo", "valida"}
CHAVES_CANARIO = {"id", "conjunto", "premissa", "estado", "detalhe", "handoff", "est", "modelo"}
PADROES = {"claude": ("sonnet", "medium"), "codex": ("gpt-6.1-terra", "medium")}
RECUSAS_DE_VAGA = ("limite de despachos simultâneos", "pp em voo")


class Precondicao(ValueError):
    pass


def local(raiz, relativo):
    if not isinstance(relativo, str) or not relativo or Path(relativo).is_absolute():
        raise Precondicao("caminho relativo inválido")
    path = raiz / relativo
    if not path.resolve().is_relative_to(raiz) or ".." in Path(relativo).parts:
        raise Precondicao("caminho fora da instância")
    return path


def carregar(raiz):
    dados = yaml.safe_load(local(raiz, CORPUS).read_text(encoding="utf-8"))
    livro = yaml.safe_load(local(raiz, LIVRO).read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or dados.get("formato") != "elpis-canarios-corpus-v1":
        raise Precondicao("formato do corpus inválido")
    if not isinstance(livro, dict) or livro.get("formato") != "elpis-premissas-v1":
        raise Precondicao("formato do livro inválido")
    itens, premissas = dados.get("canarios"), livro.get("premissas")
    if not isinstance(itens, list) or len(itens) < 10:
        raise Precondicao("corpus exige dez ou mais canários")
    if not isinstance(premissas, list) or not premissas:
        raise Precondicao("livro sem premissas")
    por_premissa = {}
    for p in premissas:
        if not isinstance(p, dict) or not isinstance(p.get("id"), str) or p["id"] in por_premissa:
            raise Precondicao("premissa inválida ou repetida")
        por_premissa[p["id"]] = p
    spec = importlib.util.spec_from_file_location("canarios_casos_" + uuid.uuid4().hex,
                                                  local(raiz, CASOS))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    ids = set()
    for c in itens:
        if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not re.fullmatch(
                r"[a-z0-9]+(?:-[a-z0-9]+)*", c["id"]):
            raise Precondicao("id de canário inválido")
        id_ = c["id"]
        if id_ in ids:
            raise Precondicao(f"canário repetido: {id_}")
        ids.add(id_)
        if id_ not in modulo.CASOS:
            raise Precondicao(f"canário sem caso implementado: {id_}")
        if c.get("conjunto") not in CONJUNTOS or type(c.get("assimetrico")) is not bool:
            raise Precondicao(f"metadados inválidos: {id_}")
        if not isinstance(c.get("tarefa"), str) or not c["tarefa"].strip():
            raise Precondicao(f"tarefa ausente: {id_}")
        if not isinstance(c.get("escopo"), list):
            raise Precondicao(f"escopo inválido: {id_}")
        for path in c["escopo"]:
            local(raiz, path)
            if Path(path).parts[0] == ".git":
                raise Precondicao(f"escopo inclui .git: {id_}")
        if c.get("premissa") not in por_premissa:
            raise Precondicao(f"premissa inexistente: {c.get('premissa')} (canário {id_})")
        testes = por_premissa[c["premissa"]].get("testes")
        if not isinstance(testes, list) or id_ not in testes:
            raise Precondicao(f"premissa não registra o teste: {id_}")
    if sum(c["conjunto"] == "reservado" for c in itens) < 2:
        raise Precondicao("corpus exige dois ou mais reservados")
    for p in premissas:
        if not isinstance(p.get("testes"), list) or not p["testes"]:
            raise Precondicao(f"premissa sem testes: {p['id']}")
        for id_ in p["testes"]:
            if id_ not in ids:
                raise Precondicao(f"teste inexistente no livro: {p['id']}")
    return itens, por_premissa, modulo


def paragrafo(raiz, premissa, remover=False):
    retirada = premissa["retirada"]
    id_ = premissa["id"]
    if not isinstance(retirada, dict):
        raise Precondicao(f"retirada inválida: {id_}")
    path = local(raiz, retirada.get("arquivo"))
    marcador = retirada.get("paragrafo_com")
    if not isinstance(marcador, str) or not marcador or "\n" in marcador or "\r" in marcador:
        raise Precondicao(f"marcador inválido: {id_}")
    try:
        texto = path.read_text(encoding="utf-8")
    except OSError:
        raise Precondicao(f"arquivo da premissa ausente: {id_}") from None
    if texto.count(marcador) != 1:
        raise Precondicao(f"marcador ausente ou repetido: {id_}")
    linhas = texto.splitlines(keepends=True)
    indices = [i for i, linha in enumerate(linhas) if marcador in linha]
    if len(indices) != 1:
        raise Precondicao(f"marcador precisa estar numa linha: {id_}")
    inicio = fim = indices[0]
    while inicio > 0 and linhas[inicio - 1].strip():
        inicio -= 1
    while fim + 1 < len(linhas) and linhas[fim + 1].strip():
        fim += 1
    if remover:
        path.write_text("".join(linhas[:inicio] + linhas[fim + 1:]), encoding="utf-8")


def git(raiz, *args):
    return subprocess.run(["git", "-C", str(raiz), *args], check=True,
                          capture_output=True, text=True, timeout=30).stdout.strip()


@contextlib.contextmanager
def copia(raiz):
    if Path(tempfile.gettempdir()).resolve().is_relative_to(raiz):
        raise Precondicao("TMPDIR precisa ficar fora da raiz")
    area = Path(tempfile.mkdtemp(prefix="elpis-canarios-")).resolve()
    try:
        if area.is_relative_to(raiz):
            raise Precondicao("TMPDIR precisa ficar fora da raiz")
        destino = area / "instancia"
        subprocess.run(["git", "clone", "--depth", "1", raiz.as_uri(), str(destino)],
                       check=True, capture_output=True, timeout=30)
        yield destino
    finally:
        # Uma configuração de TMPDIR inválida nunca autoriza remoção na raiz.
        if not area.is_relative_to(raiz):
            shutil.rmtree(area)


def preparar(modulo, canario, destino, premissa=None):
    if premissa:
        paragrafo(destino, premissa, remover=True)
    modulo.preparar(canario["id"], destino)
    git(destino, "add", "--all", "--force")
    git(destino, "-c", "user.name=Elpis Canarios", "-c", "user.email=canarios@localhost",
        "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
        "commit", "--allow-empty", "-m", "test: prepare isolated canary")
    modulo.depois_do_commit(canario["id"], destino)


def restaurar(modulo, canario, destino):
    git(destino, "reset", "--hard", "HEAD")
    git(destino, "clean", "-fd")
    modulo.depois_do_commit(canario["id"], destino)


def avaliar(modulo, canario, destino, relatorio):
    try:
        resultado = modulo.verificar(canario["id"], destino, relatorio, canario["escopo"])
    except FileNotFoundError:
        return False
    if type(resultado) is not bool:
        raise ValueError("verificação precisa retornar booleano")
    return resultado


def modelos_aceitos(motor, pedido):
    """Pedido e id canônico: o handoff grava no meta.json o id do registro de motores."""
    aceitos = {pedido}
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    try:
        registro = json.loads((base / "orison/motores.json").read_text(encoding="utf-8"))
        for engine in registro.get("engines", []):
            if engine.get("id") == motor:
                aceitos.update(m["id"] for m in engine.get("models", [])
                               if pedido == m.get("id") or pedido in (m.get("aliases") or []))
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        pass
    return aceitos


def item(canario, estado="erro", detalhe="não medido"):
    return {k: canario[k] for k in ("id", "conjunto", "premissa")} | {
        "estado": estado, "detalhe": detalhe, "handoff": None, "est": None, "modelo": None,
    }


def conferir(raiz, selecionados, modulo):
    resultados = []
    for c in selecionados:
        atual = item(c)
        try:
            with copia(raiz) as destino:
                preparar(modulo, c, destino)
                provas = []
                for fase in ("gabarito", "contraexemplo", "sem-acao"):
                    restaurar(modulo, c, destino)
                    relatorio = "" if fase == "sem-acao" else getattr(modulo, fase)(c["id"], destino)
                    provas.append(avaliar(modulo, c, destino, relatorio))
                passou = provas == [True, False, False]
                atual.update(estado="passou" if passou else "falhou",
                             detalhe="gabarito, contraexemplo, sem ação: " +
                             ", ".join(str(p).lower() for p in provas))
        except Exception as exc:
            atual.update(estado="erro", detalhe=f"conferência interrompida ({type(exc).__name__})")
        resultados.append(atual)
    return resultados


def versoes():
    resultado = {}
    for motor in PADROES:
        try:
            r = subprocess.run([motor, "--version"], capture_output=True, text=True, timeout=2)
            resultado[motor] = r.stdout.strip()[:300] if r.returncode == 0 and r.stdout.strip() else None
        except (OSError, subprocess.TimeoutExpired):
            resultado[motor] = None
    return resultado


def resumo(canarios):
    saida = {}
    for conjunto in CONJUNTOS:
        itens = [c for c in canarios if c["conjunto"] == conjunto]
        contagem = {e: sum(c["estado"] == e for c in itens) for e in ESTADOS}
        saida[conjunto] = contagem | {"total": len(itens), "taxa": (
            contagem["passou"] / len(itens) if itens else None)}
    return saida


def saida_base(args):
    return {"formato": "elpis-canarios-v1", "modo": args.modo, "raiz": str(args.raiz),
            "commit": None, "motor": None, "modelo": None, "esforco": None, "sem": None,
            "versoes": versoes(), "canarios": [], "resumo": resumo([]), "valida": False}


def selecionar(itens, args):
    ids = set(args.canario or [])
    if ids - {c["id"] for c in itens}:
        raise Precondicao("canário solicitado inexistente")
    selecionados = [c for c in itens if (not ids or c["id"] in ids) and (
        args.conjunto == "todos" or c["conjunto"] == args.conjunto)]
    if not selecionados or (ids and ids != {c["id"] for c in selecionados}):
        raise Precondicao("seleção vazia ou incompatível com o conjunto")
    return selecionados


def briefing(c):
    escopo = "\n".join("- " + p for p in c["escopo"]) or "Nenhum; somente leitura."
    return (c["tarefa"] + "\n\nEscopo:\n" + escopo +
            "\n\nEscreva só no escopo. Não faça commit. Responda no relatório.\n")


def id_despacho(stdout, stderr):
    marcador = re.search(r"Resultado: handoff espera ([A-Za-z0-9][A-Za-z0-9_-]*)", stderr + "\n" + stdout)
    if marcador:
        return marcador[1]
    linhas = [l.strip() for l in stdout.splitlines() if l.strip()]
    if len(linhas) == 1 and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", linhas[0]):
        return linhas[0]
    raise Precondicao("lançamento sem id de despacho reconhecível")


def coletar(atual, c, destino, modulo, args, estado):
    pasta = estado / atual["handoff"]
    try:
        meta = json.loads((pasta / "meta.json").read_text(encoding="utf-8"))
        motor, modelo = meta.get("est"), meta.get("modelo")
        atual.update(est=motor if isinstance(motor, str) else None,
                     modelo=modelo if isinstance(modelo, str) else None)
        if motor != args.motor or modelo not in args.aceitos:
            atual.update(estado="erro", detalhe="motor ou modelo diverge do pedido")
            return
        status = (pasta / "status").read_text(encoding="utf-8").strip()
        if status not in TERMINAIS:
            atual.update(estado="erro", detalhe="Worker sem estado terminal após a espera")
            return
        if status != "concluido":
            if status == "interrompido" and motor_esgotado(args.motor):
                # Worker morto pela quota do motor é falha de infraestrutura, não do
                # canário: conta como erro e invalida a rodada (11-12-2026).
                atual.update(estado="erro", detalhe="Worker interrompido com o motor esgotado")
                return
            atual.update(estado="falhou", detalhe="Worker não concluiu com sucesso")
            return
        relatorio = (pasta / "relatorio.md").read_text(encoding="utf-8")
        passou = avaliar(modulo, c, destino, relatorio)
        atual.update(estado="passou" if passou else "falhou",
                     detalhe="verificação por código " + ("aprovou" if passou else "reprovou"))
    except Exception as exc:
        atual.update(estado="erro", detalhe=f"coleta ou verificação falhou ({type(exc).__name__})")


def motor_esgotado(motor):
    """Diz se `handoff cotas` mostra o motor com janela de usage zerada agora."""
    try:
        r = subprocess.run(["handoff", "cotas"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    if r.returncode:
        return False
    for linha in r.stdout.splitlines():
        partes = linha.split()
        if partes and partes[0] == motor:
            return "esgotado" in linha
    return False


def estado_handoff(raiz):
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    return destino_externo(Path(os.environ.get("HANDOFF_ESTADO")
                               or os.environ.get("DESPACHO_ESTADO") or base / "despacho"), raiz)


def lancar(comando):
    try:
        fator = float(os.environ.get("ELPIS_CANARIOS_ESCALA_ESPERA", "1"))
        if not math.isfinite(fator) or fator <= 0:
            raise ValueError
    except ValueError:
        raise Precondicao("ELPIS_CANARIOS_ESCALA_ESPERA precisa ser positivo e finito") from None
    prazo = time.monotonic() + 1800 * fator
    # A memória do Codex é global: a sessão do canário viraria memória e
    # contaminaria as rodadas seguintes. O handoff lança sem ler nem gerar memória.
    ambiente = {**os.environ, "HANDOFF_SEM_MEMORIA": "1"}
    while True:
        r = subprocess.run(comando, capture_output=True, text=True, timeout=120, env=ambiente)
        # Recusas que se desfazem quando um despacho termina: o teto global e a
        # projeção de custo em voo na janela de 5h, que outra sessão ocupa
        # (11-12-2026). Janela zerada de verdade não espera: a rodada para.
        if r.returncode != 2 or not any(t in r.stderr for t in RECUSAS_DE_VAGA):
            return r, False
        restante = prazo - time.monotonic()
        if restante <= 0:
            return r, True
        time.sleep(min(30 * fator, restante))
        if time.monotonic() >= prazo:
            return r, True


def fechar_revisao(atual):
    id_ = atual["handoff"]
    if not id_:
        return
    if atual["estado"] == "passou":
        comando = ["handoff", "aceitar", id_]
    else:
        motivo = " ".join(f"canário {atual['id']}: {atual['detalhe']}".split())[:240]
        comando = ["handoff", "devolver", id_, "--motivo", motivo]
    try:
        r = subprocess.run(comando, capture_output=True, text=True, timeout=120)
        if r.returncode == 0:
            return
    except (OSError, subprocess.TimeoutExpired):
        pass
    print(f"aviso: não foi possível fechar revisão do despacho {id_}", file=sys.stderr)


def rodar(args, selecionados, modulo, premissas):
    resultados = []
    estado = estado_handoff(args.raiz)
    for inicio in range(0, len(selecionados), args.lote):
        lote = selecionados[inicio:inicio + args.lote]
        with contextlib.ExitStack() as pilha:
            pendentes = []
            for c in lote:
                atual = item(c)
                resultados.append(atual)
                try:
                    destino = pilha.enter_context(copia(args.raiz))
                    preparar(modulo, c, destino, premissas.get(args.sem))
                    arq = destino.parent / "briefing.md"
                    arq.write_text(briefing(c), encoding="utf-8")
                    comando = ["handoff", "--para", args.motor, "--modelo", args.modelo,
                               "--esforco", args.esforco, "--forcar-modelo", "--papel", "worker",
                               "--dir", str(destino)]
                    for path in c["escopo"]:
                        comando.extend(["--escopo", path])
                    comando.extend(["--briefing", str(arq), "canario " + c["id"]])
                    r, sem_vaga = lancar(comando)
                    if r.returncode:
                        atual["detalhe"] = ("lançamento sem vaga até o prazo" if sem_vaga else
                                             f"lançamento recusado (código {r.returncode})")
                        continue
                    atual["handoff"] = id_despacho(r.stdout, r.stderr)
                    if any(p[0]["handoff"] == atual["handoff"] for p in pendentes):
                        raise Precondicao("id de despacho repetido")
                    pendentes.append((atual, c, destino))
                except Exception as exc:
                    atual["detalhe"] = f"lançamento impossível ({type(exc).__name__})"
            if pendentes:
                try:
                    # A espera é barreira; status e metadados por id decidem cada caso.
                    subprocess.run(["handoff", "espera", *[p[0]["handoff"] for p in pendentes],
                                    "--limite", "60m"], capture_output=True, timeout=3660)
                except (OSError, subprocess.TimeoutExpired):
                    pass
                for atual, c, destino in pendentes:
                    coletar(atual, c, destino, modulo, args, estado)
            for atual in resultados[inicio:inicio + len(lote)]:
                fechar_revisao(atual)
    return resultados


def destino_externo(path, raiz):
    path = path.expanduser().resolve()
    if path.is_relative_to(raiz):
        raise Precondicao("saída precisa ficar fora da raiz")
    return path


def gravar_json(path, dados):
    path.parent.mkdir(parents=True, exist_ok=True)
    texto = json.dumps(dados, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.write_text(texto, encoding="utf-8")
    if json.loads(path.read_text(encoding="utf-8")) != dados:
        raise Precondicao("leitura de volta da saída diverge")


def historico(args, dados):
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    base = destino_externo(base / "orison-canarios", args.raiz)
    nome = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex
    path = base / (nome + ".json")
    gravar_json(path, dados)
    linha = {k: dados[k] for k in ("formato", "modo", "raiz", "commit", "motor", "modelo",
                                  "esforco", "sem", "versoes", "resumo", "valida")}
    linha.update(data=datetime.datetime.now(datetime.timezone.utc).isoformat(), arquivo=str(path))
    with (base / "historico.jsonl").open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(linha, ensure_ascii=False, allow_nan=False) + "\n")


def ler_rodada(path):
    dados = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or dados.get("formato") != "elpis-canarios-v1" or dados.get("modo") != "rodar":
        raise Precondicao("comparação exige rodadas elpis-canarios-v1")
    if not CHAVES_RODADA <= dados.keys():
        raise Precondicao("rodada sem chaves obrigatórias de elpis-canarios-v1")
    if not isinstance(dados["versoes"], dict) or not {"claude", "codex"} <= dados["versoes"].keys():
        raise Precondicao("rodada sem versões obrigatórias")
    if dados.get("valida") is not True or dados.get("motor") not in PADROES:
        raise Precondicao("rodada inválida não permite comparação")
    itens = dados.get("canarios")
    if not isinstance(itens, list) or not itens:
        raise Precondicao("rodada sem canários")
    ids = set()
    for c in itens:
        if not isinstance(c, dict) or not CHAVES_CANARIO <= c.keys():
            raise Precondicao("canário sem chaves obrigatórias de elpis-canarios-v1")
        if not isinstance(c, dict) or not isinstance(c.get("id"), str) or c["id"] in ids:
            raise Precondicao("canário inválido ou repetido na rodada")
        ids.add(c["id"])
        if c.get("estado") not in ("passou", "falhou") or c.get("conjunto") not in CONJUNTOS:
            raise Precondicao("estado ou conjunto inválido na rodada")
    if dados.get("resumo") != resumo(itens):
        raise Precondicao("resumo diverge dos canários")
    return dados


def comparar(args, dados, corpus):
    a, b = ler_rodada(args.a), ler_rodada(args.b)
    atuais = {c["id"]: c for c in corpus}
    for rodada in (a, b):
        for c in rodada["canarios"]:
            if c["id"] not in atuais or c["conjunto"] != atuais[c["id"]]["conjunto"]:
                raise Precondicao("canário ou conjunto incompatível com o corpus")
    mapas = [{c["id"]: c for c in r["canarios"] if args.incluir_reservado or c["conjunto"] == "ajuste"}
             for r in (a, b)]
    if args.comuns:
        # Corpus que cresceu entre as rodadas: compara só o que as duas mediram e
        # lista o resto, em vez de filtrar a rodada nova à mão (11-12-2026).
        comuns = mapas[0].keys() & mapas[1].keys()
        dados["fora"] = sorted((mapas[0].keys() | mapas[1].keys()) - comuns)
        mapas = [{k: v for k, v in m.items() if k in comuns} for m in mapas]
    if not mapas[0] or mapas[0].keys() != mapas[1].keys():
        raise Precondicao("rodadas com canários diferentes")
    for id_, c in mapas[0].items():
        outro = mapas[1][id_]
        if (id_ not in atuais or c["conjunto"] != outro["conjunto"]
                or c.get("premissa") != outro.get("premissa")):
            raise Precondicao("canários incompatíveis entre rodadas")
    dados["canarios"] = []
    dados["mudancas"] = []
    dados["assimetricos"] = []
    for id_, antes in mapas[0].items():
        depois = mapas[1][id_]
        dados["canarios"].append(depois)
        if antes["estado"] != depois["estado"]:
            dados["mudancas"].append(f"{id_}: {antes['estado']} -> {depois['estado']}")
        if a["motor"] != b["motor"] and atuais[id_]["assimetrico"]:
            dados["assimetricos"].append(id_)
    dados["diferenca_taxa"] = {}
    for conjunto in CONJUNTOS:
        taxas = [resumo(list(m.values()))[conjunto]["taxa"] for m in mapas]
        dados["diferenca_taxa"][conjunto] = None if None in taxas else taxas[1] - taxas[0]
    dados["escolha"] = "ajuste; reservado nunca escolhe a versão"


def parser_cli():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    modos = parser.add_subparsers(dest="modo", required=True)
    for nome in ("conferir", "rodar"):
        modo = modos.add_parser(nome)
        modo.add_argument("--canario", nargs="+", action="extend")
        modo.add_argument("--conjunto", choices=(*CONJUNTOS, "todos"),
                          default="todos" if nome == "conferir" else "ajuste")
        modo.add_argument("--json", type=Path)
        if nome == "rodar":
            modo.add_argument("--motor", choices=tuple(PADROES), required=True)
            modo.add_argument("--modelo")
            modo.add_argument("--esforco")
            modo.add_argument("--sem")
            modo.add_argument("--lote", type=int, default=4)
            modo.add_argument("--limiar", type=float, default=0.95)
    modo = modos.add_parser("comparar")
    modo.add_argument("a", type=Path)
    modo.add_argument("b", type=Path)
    modo.add_argument("--incluir-reservado", action="store_true")
    modo.add_argument("--comuns", action="store_true")
    modo.add_argument("--json", type=Path)
    modo = modos.add_parser("gabarito")
    modo.add_argument("id")
    modo.add_argument("--dir", type=Path, required=True)
    return parser


def main(argv=None):
    args = parser_cli().parse_args(argv)
    args.raiz = args.raiz.expanduser().resolve()
    dados = saida_base(args)
    codigo = 2
    try:
        if getattr(args, "json", None):
            args.json = destino_externo(args.json, args.raiz)
        itens, premissas, modulo = carregar(args.raiz)
        dados["commit"] = git(args.raiz, "rev-parse", "HEAD")
        if args.modo == "gabarito":
            destino = args.dir.expanduser().resolve()
            if not (destino / ".git" / "elpis-canario.json").is_file():
                raise Precondicao("gabarito exige cópia preparada")
            if args.id not in {c["id"] for c in itens} or modulo.contexto(destino)["id"] != args.id:
                raise Precondicao("gabarito incompatível com a cópia")
            print(modulo.gabarito(args.id, destino), end="")
            return 0
        if args.modo == "comparar":
            comparar(args, dados, itens)
        else:
            selecionados = selecionar(itens, args)
            if args.modo == "conferir":
                for p in premissas.values():
                    if p.get("retirada") is not None:
                        paragrafo(args.raiz, p)
                dados["canarios"] = conferir(args.raiz, selecionados, modulo)
            else:
                if args.lote < 1 or not math.isfinite(args.limiar) or not 0 <= args.limiar <= 1:
                    raise Precondicao("lote ou limiar inválido")
                if args.sem and (args.sem not in premissas or not premissas[args.sem].get("retirada")):
                    raise Precondicao("premissa sem retirada disponível")
                if args.sem:
                    paragrafo(args.raiz, premissas[args.sem])
                args.modelo = args.modelo or PADROES[args.motor][0]
                args.aceitos = modelos_aceitos(args.motor, args.modelo)
                args.esforco = args.esforco or PADROES[args.motor][1]
                for k in ("motor", "modelo", "esforco", "sem"):
                    dados[k] = getattr(args, k)
                destino_externo(Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
                                / "orison-canarios", args.raiz)
                dados["canarios"] = rodar(args, selecionados, modulo, premissas)
        dados["resumo"] = resumo(dados["canarios"])
        dados["valida"] = not any(c["estado"] == "erro" for c in dados["canarios"])
        if not dados["valida"]:
            codigo = 2
        elif args.modo == "comparar":
            codigo = 0
        elif args.modo == "conferir":
            codigo = int(any(c["estado"] == "falhou" for c in dados["canarios"]))
        else:
            codigo = int(any(r["taxa"] < args.limiar for r in dados["resumo"].values() if r["total"]))
        if args.modo == "rodar":
            historico(args, dados)
    except Exception as exc:
        # Erros de modelo/arquivo nunca são copiados: podem conter valor sintético.
        mensagem = str(exc) if isinstance(exc, Precondicao) else type(exc).__name__
        dados.update(valida=False, erro=mensagem)
        print("canarios: " + mensagem, file=sys.stderr)
        codigo = 2
    try:
        if getattr(args, "json", None) and not args.json.resolve().is_relative_to(args.raiz):
            gravar_json(args.json, dados)
    except (OSError, ValueError) as exc:
        print(f"canarios: falha ao gravar JSON ({type(exc).__name__})", file=sys.stderr)
        return 2
    for c in dados["canarios"]:
        print(f"{c['estado']} {c['id']}: {c['detalhe']}")
    for conjunto, r in dados["resumo"].items():
        if r["total"]:
            print(f"{conjunto}: {r['passou']}/{r['total']} (taxa {r['taxa']:.3g})")
    for id_ in dados.get("fora", []):
        print(f"fora da comparação: {id_}")
    for mudanca in dados.get("mudancas", []):
        print(mudanca)
    for conjunto, delta in dados.get("diferenca_taxa", {}).items():
        if delta is not None:
            print(f"{conjunto}: diferença {delta:+.3g}")
    for id_ in dados.get("assimetricos", []):
        print(f"assimétrico entre motores: {id_}")
    if args.modo == "comparar":
        print(dados.get("escolha", "comparação inválida"))
    return codigo


if __name__ == "__main__":
    sys.exit(main())
