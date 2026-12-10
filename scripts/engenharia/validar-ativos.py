#!/usr/bin/env python3
"""Valida contratos e referências dos ativos Orison; --listar mostra inventário."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from ativos import ID, NAMESPACE, RAIZ, Inventario, carregar, caminho_local, command_gerado, commands_existentes

# Moldes v3: campos da seção, na ordem do molde, e o início exigido de alguns valores.
ACTION_CONTRACT = ("Natureza", "Alvo e mudança", "Execution principal", "Right exigido", "Risk tier",
                   "Writeback externo", "Execução pelo tier", "Side effects", "Postcondition", "Audit",
                   "Reconciliação")
ACTION_VALORES = {"Natureza": ("escrita de engenharia", "escrita externa"),
                  "Risk tier": ("LOW", "MEDIUM", "HIGH", "NÃO DEFINIDO")}
ENVELOPE = ("Legitimidade", "Execution principal", "Rights", "Scope", "Credencial", "Ceiling")
ENVELOPE_VALORES = {"Ceiling": ("DENTRO", "VIOLADO", "PENDENTE")}


def texto(valor: object) -> bool:
    return isinstance(valor, str) and bool(valor.strip())


def rodada_do_wf(raiz: Path) -> str:
    """Lê a execução que o wf mantém sob lock enquanto este gate roda."""
    estado = estado_do_wf(raiz, "abstrair-cli")
    if (not isinstance(estado, dict) or estado.get("raiz") != str(raiz.resolve())
            or estado.get("atual") != "conferir-ativacao" or estado.get("estado") != "rodando"
            or not texto(estado.get("execucao"))):
        raise ValueError("execução corrente do wf ausente ou divergente")
    return estado["execucao"]


def estado_do_wf(raiz: Path, fluxo: str) -> dict:
    estado_home = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    base = Path(os.environ.get("WF_ESTADO") or estado_home / "orison-wf")
    return json.loads((base / raiz.name / f"{fluxo}.json").read_text())


def conferir_ativacao(integracoes: list, rodada: str, ficha: Path, recibo: Path) -> None:
    """Reconcilia a ficha aprovada, a projeção do operador e o registro publicado."""
    campos = ("binding", "runtime", "principal", "alvo", "operacao")
    registro = {item["id"]: item for item in integracoes}
    bruto = recibo.read_bytes()
    digest = hashlib.sha256(bruto).hexdigest()

    def objeto_unico(pares):
        objeto = dict(pares)
        if len(objeto) != len(pares):
            raise ValueError("campo JSON repetido na ativação")
        return objeto

    def leituras(documento, observadas):
        if (not isinstance(documento, dict) or set(documento) != {"rodada", "leituras"}
                or not texto(rodada) or documento["rodada"] != rodada):
            raise ValueError("documento inválido ou de outra rodada")
        linhas = documento["leituras"]
        if not isinstance(linhas, list) or not linhas:
            raise ValueError("ao menos uma leitura é necessária")
        chaves = set(campos) | ({"data", "resultado"} if observadas else set())
        conjunto = set()
        for linha in linhas:
            if (not isinstance(linha, dict) or set(linha) != chaves
                    or not all(texto(linha[c]) for c in chaves)):
                raise ValueError("campos da leitura inválidos")
            chave = tuple(linha[c] for c in campos)
            if chave in conjunto:
                raise ValueError("leitura duplicada")
            conjunto.add(chave)
            if observadas:
                binding = registro.get(linha["binding"], {})
                check = binding.get("connection-check")
                dia = date.fromisoformat(linha["data"])
                if (linha["resultado"] != "VALIDADA" or dia > date.today()
                        or dia.isoformat() != linha["data"]):
                    raise ValueError("leitura sem sucesso confirmado ou data inválida")
                runtimes = binding.get("runtime")
                if (binding.get("ceiling") != "DENTRO" or not isinstance(runtimes, list)
                        or linha["runtime"] not in runtimes
                        or str(binding.get("validated")) != linha["data"] or not isinstance(check, dict)
                        or check.get("result") != "VALIDADA" or str(check.get("date")) != linha["data"]
                        or not texto(check.get("method"))
                        or check.get("receipt-sha256") != digest):
                    raise ValueError("binding, runtime, teto, data ou hash diverge do registro")
        return conjunto

    esperadas = leituras(json.loads(ficha.read_bytes(), object_pairs_hook=objeto_unico), False)
    observadas = leituras(json.loads(bruto, object_pairs_hook=objeto_unico), True)
    if esperadas != observadas:
        raise ValueError("as leituras observadas divergem da ficha aprovada")


REGISTRO = "artefatos/registro-de-ativos.md"
SHA256 = re.compile(r"[0-9a-f]{64}")


def campos_unicos(pares):
    dados = dict(pares)
    if len(dados) != len(pares):
        raise ValueError("campo JSON repetido na ficha")
    return dados


def unidades_da_ficha(bruto: bytes) -> list[dict]:
    """A lista aprovada é o denominador da conferência, inclusive descartes."""
    linhas = bruto.decode("utf-8").splitlines()
    abertura = [i for i, linha in enumerate(linhas) if linha == "```elpis-entrega-v1"]
    if len(abertura) != 1:
        raise ValueError("esperado um bloco elpis-entrega-v1 na ficha")
    inicio = abertura[0] + 1
    if "```" not in linhas[inicio:]:
        raise ValueError("bloco elpis-entrega-v1 sem fechamento")
    valor = json.loads("\n".join(linhas[inicio:linhas.index("```", inicio)]),
                       object_pairs_hook=campos_unicos)
    if not isinstance(valor, list) or not valor:
        raise ValueError("a ficha precisa enumerar as unidades")
    destinos = set()
    for i, un in enumerate(valor, 1):
        if not isinstance(un, dict) or not texto(un.get("path")):
            raise ValueError(f"unidade {i}: path ausente")
        path = un["path"]
        rel = Path(path)
        if (rel.is_absolute() or rel.as_posix() != path or not rel.parts
                or ".." in rel.parts or ".git" in rel.parts or not path.isprintable()
                or path != path.strip() or path == REGISTRO):
            raise ValueError(f"unidade {i}: caminho inválido ou reservado: {path!r}")
        if path in destinos:
            raise ValueError(f"{path}: unidade repetida")
        destinos.add(path)
        if un.get("acao") == "descartar":
            if (set(un) != {"acao", "path", "motivo", "antes"} or not texto(un["motivo"])
                    or (un["antes"] is not None and not (isinstance(un["antes"], str)
                            and SHA256.fullmatch(un["antes"])))):
                raise ValueError(f"{path}: descarte exige motivo e versão anterior ou null")
            continue
        campos = {"acao", "path"}
        if un.get("acao") == "atualizar":
            campos.add("antes")
            if not isinstance(un.get("antes"), str) or not SHA256.fullmatch(un["antes"]):
                raise ValueError(f"{path}: SHA-256 anterior inválido")
        elif un.get("acao") != "criar":
            raise ValueError(f"{path}: ação desconhecida")
        if set(un) == campos | {"contem"}:
            trechos = un["contem"]
            if isinstance(trechos, list) and trechos and all(texto(t) for t in trechos):
                continue
        if (set(un) == campos | {"sha256"} and isinstance(un["sha256"], str)
                and SHA256.fullmatch(un["sha256"])):
            continue
        raise ValueError(f"{path}: declarar um SHA-256 final ou trechos obrigatórios")
    return valor


def escopos_de_criacao(unidades: list[dict]) -> dict[str, list[str]]:
    """Distribui arquivos explícitos da ficha pela camada que os constrói."""
    camadas = {"kb": "kb", "scripts": "script", "tasks": "tasks", "workflows": "workflow",
               "artefatos": "fechar"}
    escopos = {etapa: [] for etapa in ("kb", "script", "tasks", "workflow", "agente", "fechar")}
    for unidade in unidades:
        if unidade["acao"] == "descartar":
            continue
        nome = unidade["path"]
        partes = Path(nome).parts
        if any(c in nome for c in "*?[]") or nome in {"AGENTS.md", "ARCHITECTURE.md"}:
            raise ValueError(f"{nome}: encaminhar o destino ao Chief fora da escrita automática")
        if nome == "README.md":
            camada = "fechar"
        elif partes[:2] == (".claude", "agents") and len(partes) == 3:
            camada = "agente"
        elif (partes[:2] in ((".claude", "commands"), (".codex", "agents"),
                             (".codex", "commands"), (".codex", "prompts")) and len(partes) >= 3):
            camada = "fechar"
        elif len(partes) >= 2 and partes[0] in camadas and not any(p.startswith(".") for p in partes):
            camada = camadas[partes[0]]
        else:
            raise ValueError(f"{nome}: destino sem etapa de construção reconhecida")
        escopos[camada].append(nome)
    escopos["fechar"].append(REGISTRO)
    # O índice lista todos os scripts de tópico. Criar um deles exige uma
    # atualização explícita do README na ficha, antes de qualquer despacho.
    cria_script = any(u["acao"] == "criar" and len(Path(u["path"]).parts) == 3
                     and Path(u["path"]).parts[0] == "scripts"
                     and u["path"].endswith(".py") for u in unidades)
    if cria_script and not any(u["path"] == "README.md" and u["acao"] == "atualizar"
                              for u in unidades):
        raise ValueError("README.md: criação de script exige atualização do índice na ficha; "
                         "inclua a unidade antes de pedir aprovação")
    return escopos


def exigir_teste_de_script_novo(unidades: list[dict]) -> None:
    """Script novo nasce com o teste declarado na mesma ficha (piece p-261201-01)."""
    declarados = {un["path"] for un in unidades if un["acao"] != "descartar"}
    for un in unidades:
        partes = Path(un["path"]).parts
        if (un["acao"] == "criar" and len(partes) == 3 and partes[0] == "scripts"
                and partes[2].endswith(".py")):
            teste = f"scripts/{partes[1]}/testes/{partes[2][:-3]}-teste.py"
            if teste not in declarados:
                raise ValueError(f"{un['path']}: script novo sem teste declarado ({teste})")


TETO_SUITE_S = 600


def suites_do_passo(raiz: Path, escopo: set[str]) -> list[str]:
    """Suítes do escopo e testes convencionais dos scripts do escopo que existem."""
    suites = set()
    for path in escopo:
        partes = Path(path).parts
        if len(partes) == 4 and partes[0] == "scripts" and partes[2] == "testes":
            suites.add(path)
        elif len(partes) == 3 and partes[0] == "scripts" and partes[2].endswith(".py"):
            suites.add(f"scripts/{partes[1]}/testes/{partes[2][:-3]}-teste.py")
    return sorted(p for p in suites if p.endswith("-teste.py") and (raiz / p).is_file())


def falha_da_suite(raiz: Path, path: str) -> str | None:
    """Roda a suíte como a saúde completa, só com HOME e PATH (piece p-261210-03)."""
    try:
        r = subprocess.run([sys.executable, "-B", path], cwd=raiz, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=TETO_SUITE_S,
                           env={"HOME": str(Path.home()), "PATH": os.environ.get("PATH", "")})
    except subprocess.TimeoutExpired:
        return f"suíte passou de {TETO_SUITE_S} s no ambiente da saúde"
    if r.returncode == 0:
        return None
    linhas = r.stdout.decode("utf-8", errors="replace").splitlines()
    ultima = next((x.strip() for x in reversed(linhas) if x.strip()), f"código {r.returncode}")
    return f"suíte falhou no ambiente da saúde (só HOME e PATH): {ultima}"


def rebasear_base(raiz: Path, ficha: Path) -> str:
    """Atualiza o antes de arquivos alterados por terceiros desde a ficha (piece p-261201-02).

    Recusa quando o destino já traz literal da entrega: pode ser entrega parcial.
    """
    texto_ficha = ficha.read_bytes().decode("utf-8")
    unidades = unidades_da_ficha(texto_ficha.encode("utf-8"))
    linhas = []
    for un in unidades:
        if un["acao"] != "atualizar":
            continue
        atual = caminho_local(raiz, un["path"]).read_bytes()
        digest = hashlib.sha256(atual).hexdigest()
        if digest == un["antes"]:
            continue
        conteudo = atual.decode("utf-8", errors="replace")
        if un.get("sha256") == digest or any(t in conteudo for t in un.get("contem", [])):
            raise ValueError(f"{un['path']}: destino já traz parte da entrega; conferir à mão")
        linhas.append(f"rebase {un['path']} {un['antes'][:12]} -> {digest[:12]}")
        un["antes"] = digest
    if not linhas:
        return "base em dia"
    abertura = "```elpis-entrega-v1\n"
    inicio = texto_ficha.index(abertura) + len(abertura)
    fim = texto_ficha.index("\n```", inicio)
    novo = texto_ficha[:inicio] + json.dumps(unidades, ensure_ascii=False, indent=2) + texto_ficha[fim:]
    ficha.write_text(novo, encoding="utf-8")
    linhas.append("sha256-ficha " + hashlib.sha256(novo.encode("utf-8")).hexdigest())
    return "\n".join(linhas)


def ler_ficha_conferida(raiz: Path, ficha: Path, fase: str,
                       esperado: str | None, *, passo: str | None = None) -> tuple[str, list[dict]]:
    """Confere a versão aprovada e o passo autorizado antes de consumir a ficha."""
    if not ficha.is_file():
        raise ValueError("ficha ausente ou não é arquivo regular")
    bruto = ficha.read_bytes()
    digest = hashlib.sha256(bruto).hexdigest()
    if esperado == "@wf":
        estado = estado_do_wf(raiz, "criar-capacidade")
        try:
            produtor = estado["steps"]["classificar"]
            evidencia = produtor["historico"][-1]["arquivos"]["ficha"]
            passos = {"base": ("conferir-base",), "entrega": ("conferir-entrega", "fechar"),
                      "materializar": ("materializar",),
                      "pendentes": ("kb", "script", "tasks", "workflow", "agente")}[fase]
            if passo is not None and passo != estado["atual"]:
                raise ValueError(f"passo {passo} diverge do passo corrente {estado['atual']}")
            if (estado["raiz"] != str(raiz.resolve()) or estado["atual"] not in passos
                    or estado["estado"] != "rodando" or produtor["estado"] != "cumprido"
                    or produtor["resposta"] != "1A" or evidencia["arquivo"] != str(ficha.resolve())):
                raise ValueError("ficha fora da decisão ou do passo corrente")
            esperado = evidencia["sha256"]
            if not isinstance(esperado, str):
                raise ValueError("decisão sem SHA-256 da ficha")
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("estado da decisão incompleto") from exc
    if esperado is not None and esperado != digest:
        raise ValueError("o conteúdo lido diverge do SHA-256 aprovado da ficha")
    return digest, unidades_da_ficha(bruto)


def pendentes_da_ficha(raiz: Path, ficha: Path, esperado: str,
                       *, passo: str | None = None) -> dict[str, dict]:
    """Restringe a tolerância às unidades aprovadas que ainda não cumprem a entrega."""
    _, unidades = ler_ficha_conferida(raiz, ficha, "pendentes", esperado, passo=passo)
    escopo = set(escopos_de_criacao(unidades)[passo]) if passo else set()
    pendentes = {}
    erros = []
    for un in unidades:
        if un["acao"] == "descartar":
            continue
        destino = caminho_local(raiz, un["path"])
        if destino != raiz.resolve() / un["path"]:
            raise ValueError(f"{un['path']}: link simbólico não identifica o arquivo próprio da unidade")
        if destino.is_file():
            dados = destino.read_bytes()
            if (hashlib.sha256(dados).hexdigest() == un["sha256"] if "sha256" in un
                    else all(t.encode("utf-8") in dados for t in un["contem"])):
                continue
        pendentes[un["path"]] = un
        if un["path"] in escopo:
            if not destino.is_file():
                motivo = "arquivo regular ausente"
            elif "sha256" in un:
                motivo = "SHA-256 final divergente"
            else:
                i = next(i for i, t in enumerate(un["contem"], 1) if t.encode("utf-8") not in dados)
                motivo = f"critério de conteúdo {i} ausente"
            erros.append(f"passo {passo}: {un['path']}: {motivo}")
    if erros:
        raise ValueError("\n".join(erros))
    if passo == "script":
        # A saúde completa roda as suítes sem o ambiente do Worker; o gate também.
        for path in suites_do_passo(raiz, escopo):
            falha = falha_da_suite(raiz, path)
            if falha:
                erros.append(f"passo script: {path}: {falha}")
        if erros:
            raise ValueError("\n".join(erros))
    return pendentes


def blocos_cercados(texto: str) -> list[str]:
    """Conteúdo de cada bloco cercado da ficha, com a quebra de linha final do arquivo."""
    blocos, aberto, linhas = [], False, []
    for linha in texto.splitlines():
        if not aberto:
            if linha.startswith("```"):
                aberto, linhas = True, []
        elif linha == "```":
            blocos.append("\n".join(linhas) + "\n")
            aberto = False
        else:
            linhas.append(linha)
    return blocos


def materializar(raiz: Path, ficha: Path, esperado: str) -> str:
    """Grava a unidade a criar cujo conteúdo integral é um bloco da ficha aprovada.

    Só escreve quando o SHA-256 do bloco é o da própria unidade: os bytes já foram
    aprovados com a ficha. Unidade sem bloco correspondente fica para os Workers.
    """
    digest, unidades = ler_ficha_conferida(raiz, ficha, "materializar", esperado)
    bruto = ficha.read_bytes()
    if hashlib.sha256(bruto).hexdigest() != digest:
        raise ValueError("a ficha mudou durante a leitura")
    blocos = {hashlib.sha256(b.encode("utf-8")).hexdigest(): b.encode("utf-8")
              for b in blocos_cercados(bruto.decode("utf-8"))}
    linhas = []
    for un in unidades:
        if un["acao"] != "criar" or un.get("sha256") not in blocos:
            continue
        destino = caminho_local(raiz, un["path"])
        if destino != raiz.resolve() / un["path"]:
            raise ValueError(f"{un['path']}: link simbólico não identifica o arquivo próprio da unidade")
        if destino.exists() or destino.is_symlink():
            if (destino.is_file() and not destino.is_symlink()
                    and hashlib.sha256(destino.read_bytes()).hexdigest() == un["sha256"]):
                linhas.append(f"já materializado {un['path']}")
                continue
            raise ValueError(f"{un['path']}: destino existe com outro conteúdo")
        destino.parent.mkdir(parents=True, exist_ok=True)
        with destino.open("xb") as saida:
            saida.write(blocos[un["sha256"]])
        linhas.append(f"materializado {un['path']} {un['sha256'][:12]}")
    return "\n".join(linhas) or "nenhuma unidade com conteúdo integral na ficha"


def conferir_ficha(raiz: Path, ficha: Path, fase: str, esperado: str | None = None,
                   *, emitir_escopos: bool = False) -> str:
    digest, unidades = ler_ficha_conferida(raiz, ficha, fase, esperado)
    if fase == "base":
        exigir_teste_de_script_novo(unidades)
    recibo = ["```elpis-recibo-v1", f"ficha-sha256 {digest}"]
    erros = []
    for un in unidades:
        path, acao = un["path"], un["acao"]
        try:
            destino = caminho_local(raiz, path)
            if destino != raiz.resolve() / path:
                raise ValueError("link simbólico não identifica o arquivo próprio da unidade")
            if acao == "descartar":
                if un["antes"] is None:
                    preservado = not destino.exists()
                else:
                    preservado = (destino.is_file()
                                  and hashlib.sha256(destino.read_bytes()).hexdigest() == un["antes"])
                if not preservado:
                    raise ValueError("destino descartado diverge da versão a preservar")
                motivo = json.dumps(un["motivo"], ensure_ascii=False)
                recibo.append(f"descartar {un['antes'] or 'ausente'} {path} — {motivo}")
                continue
            if fase == "base" and acao == "criar":
                if destino.exists():
                    raise ValueError("criação já existe antes da construção")
                continue
            if not destino.is_file():
                raise ValueError("arquivo regular ausente")
            dados = destino.read_bytes()
            atual = hashlib.sha256(dados).hexdigest()
            if fase == "base":
                if atual != un["antes"]:
                    raise ValueError("versão anterior diverge da ficha")
                if ("contem" in un and all(t.encode("utf-8") in dados for t in un["contem"])
                        or atual == un.get("sha256")):
                    raise ValueError("o estado anterior já satisfaz todos os critérios da atualização")
                continue
            if not dados or atual == un.get("antes"):
                raise ValueError("entrega vazia ou atualização sem mudança")
            if "sha256" in un and atual != un["sha256"]:
                raise ValueError("SHA-256 final divergente")
            for i, trecho in enumerate(un.get("contem", []), 1):
                if trecho.encode("utf-8") not in dados:
                    raise ValueError(f"critério de conteúdo {i} ausente")
            recibo.append(f"{acao} {atual} {path}")
        except (OSError, RuntimeError, ValueError) as exc:
            erros.append(f"{path}: {exc}")
    if erros:
        raise ValueError("\n".join(erros))
    if fase == "base":
        if emitir_escopos:
            return json.dumps(escopos_de_criacao(unidades), ensure_ascii=False)
        return f"base da ficha {digest} conferida ({len(unidades)} unidades)"
    recibo.append("```")
    bloco = "\n".join(recibo)
    if fase == "entrega":
        registro = caminho_local(raiz, REGISTRO).read_text(encoding="utf-8")
        linhas = registro.splitlines()
        if (linhas.count(recibo[1]) != 1
                or "\n" + bloco + "\n" not in "\n" + registro + "\n"):
            raise ValueError(f"{REGISTRO}: recibo ausente, repetido ou divergente da ficha {digest}")
    return bloco


def efetivo(corpo: str) -> str:
    """Markdown que vale: comentários HTML e blocos de código viram linhas vazias."""
    sem_comentarios = re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), corpo, flags=re.S)
    linhas, cerca = [], None
    for linha in sem_comentarios.splitlines():
        marca = re.match(r"\s*(`{3,}|~{3,})", linha)
        if cerca:
            if marca and marca[1][0] == cerca[0] and len(marca[1]) >= len(cerca):
                cerca = None
            linha = ""
        elif marca:
            cerca, linha = marca[1], ""
        linhas.append(linha)
    return "\n".join(linhas)


def enumerado(valor: str, opcoes: tuple) -> bool:
    # A opção precisa terminar ali: "LOW:" vale, "LOWER" não.
    return any(re.match(rf"{re.escape(o)}(?!\w)", valor) for o in opcoes)


def secao(corpo: str, titulo: str) -> str | None:
    inicio = re.search(rf"^## {re.escape(titulo)}[ \t]*$", corpo, re.M)
    if not inicio:
        return None
    fim = re.search(r"^## ", corpo[inicio.end():], re.M)
    return corpo[inicio.end():inicio.end() + fim.start()] if fim else corpo[inicio.end():]


def campos(trecho: str) -> dict[str, str]:
    """Lê itens `- **Campo:** valor`; a continuação é indentada e sem linha vazia antes."""
    valores: dict[str, str] = {}
    atual = None
    for linha in trecho.splitlines():
        item = re.match(r"- \*\*([^*]+?):\*\*\s*(.*)$", linha)
        if item:
            atual = item[1].strip()
            valores[atual] = item[2].strip()
        elif atual and linha.startswith("  ") and linha.strip():
            valores[atual] = f"{valores[atual]} {linha.strip()}".strip()
        else:
            atual = None
    return valores


class Validador:
    def __init__(self, inv: Inventario, pendentes: dict[str, dict] | None = None):
        self.inv = inv
        self.erros = list(inv.erros)
        self.avisos: list[str] = []
        self.ceilings: dict[str, str] = {}
        self.pendentes = pendentes or {}

    def erro(self, origem: str, mensagem: str) -> None:
        self.erros.append(f"{origem}: {mensagem}")

    def mapa(self, valor: object, origem: str, campo: str) -> dict:
        if not isinstance(valor, dict):
            self.erro(origem, f"{campo} deve ser mapa")
            return {}
        return valor

    def lista(self, valor: object, origem: str, campo: str) -> list:
        if not isinstance(valor, list):
            self.erro(origem, f"{campo} deve ser lista")
            return []
        return valor

    def strings(self, valor: object, origem: str, campo: str) -> list[str]:
        itens = self.lista(valor, origem, campo)
        if any(not texto(i) for i in itens):
            self.erro(origem, f"{campo} deve conter somente strings não vazias")
        return [i for i in itens if texto(i)]

    def caminho(self, valor: object, origem: str, campo: str, base: Path | None = None, pasta: bool = False) -> Path | None:
        try:
            p = caminho_local(base or self.inv.raiz, valor)
            if not (p.is_dir() if pasta else p.is_file()):
                raise ValueError("destino inexistente ou de tipo incorreto")
            return p
        except (OSError, ValueError) as exc:
            self.erro(origem, f"{campo} '{valor}' inválido ({exc})")
            return None

    def referencia(self, valor: object, origem: str, campo: str, tipo: str) -> None:
        pasta, ext = {"task": ("tasks", "md"), "workflow": ("workflows", "yaml")}[tipo]
        match = re.fullmatch(rf"{pasta}/({ID})/(?:({ID})/)?{ID}\.{ext}", valor) if texto(valor) else None
        if not match:
            self.erro(origem, f"{campo} deve usar {pasta}/{{topico}}/[{{subtopico}}/]{{id}}.{ext}")
            return
        if match[1] not in self.inv.topicos:
            self.erro(origem, f"{campo}: tópico '{match[1]}' não registrado")
            return
        if match[2] and match[2] not in self.inv.topicos[match[1]]["subtopicos"]:
            self.erro(origem, f"{campo}: subtópico '{match[2]}' não registrado em '{match[1]}'")
            return
        if self.pendentes.get(valor, {}).get("acao") == "criar":
            try:
                destino = caminho_local(self.inv.raiz, valor)
                if not destino.exists():
                    self.avisos.append(f"pendente na ficha: {origem}: {campo} '{valor}' inválido "
                                       "(destino inexistente ou de tipo incorreto)")
                    return
            except (OSError, ValueError):
                pass  # A checagem estrita abaixo conserva os erros de caminho.
        self.caminho(valor, origem, campo)

    def versao(self, meta: dict, origem: str) -> None:
        valor = meta.get("version")
        if isinstance(valor, bool) or not isinstance(valor, (str, int, float)) or not str(valor).strip():
            self.erro(origem, "version ausente ou inválida")

    def executor(self, meta: dict, origem: str, *, passo: bool = False) -> None:
        papel = meta.get("executor")
        if papel not in ("mecanismo", "worker", "chief", "human"):
            self.erro(origem, "executor deve ser mecanismo, worker, chief ou human")
        if papel in ("worker", "chief"):
            if meta.get("perfil") not in ("rapido", "padrao", "profundo", "macro"):
                self.erro(origem, "perfil deve ser rapido, padrao, profundo ou macro para worker/chief")
        elif "perfil" in meta:
            self.erro(origem, "perfil só se aplica a worker ou chief")
        if papel == "mecanismo" and "mecanismo" not in meta:
            self.erro(origem, "executor mecanismo exige mecanismo com caminho do arquivo")
        if "mecanismo" in meta:
            comando = meta["mecanismo"]
            if passo and isinstance(comando, list) and comando and all(texto(arg) for arg in comando):
                comando = comando[0]
            self.caminho(comando, origem, "mecanismo")

    def classificacao(self, meta: dict, origem: str) -> None:
        """Valida a forma da classificação individual, sem inferir os eixos.

        Legado continua classificado por grupo. Unidades NOVO passam a declarar
        os três eixos; a decisão semântica permanece no gate humano.
        """
        if "artifact-classification" not in meta:
            return
        campos = ("role", "scope", "lifecycle")
        valor = self.mapa(meta["artifact-classification"], origem, "artifact-classification")
        for campo in campos:
            if not texto(valor.get(campo)):
                self.erro(origem, f"artifact-classification exige {campo} não vazio")
        if set(valor) - set(campos):
            self.erro(origem, "artifact-classification contém campo desconhecido")

    def ler(self, caminho: Path) -> str:
        try:
            return self.inv.ler(caminho)
        except (OSError, UnicodeError, ValueError) as exc:
            self.erro(str(caminho.relative_to(self.inv.raiz)), f"leitura inválida ({exc})")
            return ""

    def kb(self) -> set[str]:
        origem = "kb/_index.yaml"
        dados = self.inv.kb
        for p in sorted((self.inv.raiz / "kb").glob("*")):
            if p.is_dir() and p.name != "_template" and p.name not in self.inv.topicos:
                self.erro(p.relative_to(self.inv.raiz).as_posix(), "pasta não é tópico registrado nem _template")
        domains = self.mapa(dados.get("domains"), origem, "domains")
        pendentes = self.strings(dados.get("pending_domains"), origem, "pending_domains")
        limites = self.mapa(dados.get("limits"), origem, "limits")
        for chave in ("quick_reference", "concept", "pattern"):
            limite = limites.get(chave)
            if type(limite) is not int or limite < 1:
                self.erro(origem, f"limits.{chave} deve ser inteiro positivo")
        for dominio, bruto in domains.items():
            if not texto(dominio):
                self.erro(origem, "id de domínio inválido")
                continue
            info = self.mapa(bruto, origem, dominio)
            self.classificacao(info, f"{origem}:{dominio}")
            path = info.get("path")
            match = re.fullmatch(rf"({ID})/({ID})/?", path) if texto(path) else None
            base = None
            if not match:
                self.erro(origem, f"{dominio}.path deve usar {{topico}}/{{dominio}}/ relativo a kb/")
            elif match[1] not in self.inv.topicos:
                self.erro(origem, f"{dominio}.path: tópico '{match[1]}' não registrado")
            elif match[2] not in self.inv.topicos[match[1]]["subtopicos"]:
                # O domínio de KB é o subtópico: kb/{topico}/{subtopico}/.
                self.erro(origem, f"{dominio}.path: '{match[2]}' não é subtópico registrado de '{match[1]}'")
            elif match[2] != dominio:
                self.erro(origem, f"{dominio}: o id do domínio deve ser o subtópico '{match[2]}'")
            else:
                base = self.caminho(path, origem, f"{dominio}.path", self.inv.raiz / "kb", pasta=True)
            entrada = self.mapa(info.get("entry_points"), origem, f"{dominio}.entry_points")
            arquivos = [("index", entrada.get("index")), ("quick_reference", entrada.get("quick_reference"))]
            for secao, tipo in (("concepts", "concept"), ("patterns", "pattern"), ("references", "reference")):
                for i, bruto_item in enumerate(self.lista(info.get(secao, []), origem, f"{dominio}.{secao}")):
                    item = self.mapa(bruto_item, origem, f"{dominio}.{secao}[{i}]")
                    arquivos.append((tipo, item.get("path")))
            if base is None:
                continue
            for tipo, relativo in arquivos:
                p = self.caminho(relativo, origem, f"{dominio}.{tipo}", base)
                if p is None:
                    continue
                corpo = self.ler(p)
                limite = limites.get(tipo) if tipo in ("quick_reference", "concept", "pattern") else None
                linhas = len(corpo.splitlines())
                if type(limite) is int and linhas > limite:
                    self.erro(str(p.relative_to(self.inv.raiz)), f"{linhas} linhas, limite {limite}")
                if tipo in ("quick_reference", "concept", "pattern"):
                    cabecalho = re.split(r"^##\s", corpo, maxsplit=1, flags=re.M)[0]
                    if not re.search(r"^\s*(?:>\s*)?\*\*Fonte\*\*:\s*\S", cabecalho, re.M):
                        self.erro(str(p.relative_to(self.inv.raiz)), "cabeçalho sem **Fonte**:")
        return {d for d in domains if texto(d)} | set(pendentes)

    def scripts(self) -> None:
        base = self.inv.raiz / "scripts"
        for p in sorted(base.glob("*")):
            origem = p.relative_to(self.inv.raiz).as_posix()
            if p.is_file() and p.suffix in (".py", ".sh"):
                self.erro(origem, "script na raiz; use scripts/{topico}/")
            elif p.is_dir() and not p.name.startswith(("_", ".")) and p.name not in self.inv.topicos:
                self.erro(origem, "pasta de scripts não é tópico registrado nem reservada")

    def integracoes(self) -> dict[str, str]:
        origem = "artefatos/contracts/INTEGRATION_CONTRACTS.yaml"
        registro = {}
        for i, bruto in enumerate(self.lista(self.inv.integracoes.get("integrations"), origem, "integrations")):
            item = self.mapa(bruto, origem, f"integrations[{i}]")
            self.classificacao(item, f"{origem}:integrations[{i}]")
            ident, prefixo = item.get("id"), item.get("tool_prefix")
            if not texto(ident) or not texto(prefixo):
                self.erro(origem, f"integrations[{i}] exige id e tool_prefix não vazios")
                continue
            if ident in registro:
                self.erro(origem, f"id de integração duplicado '{ident}'")
            ceiling = item.get("ceiling")
            if ceiling not in ENVELOPE_VALORES["Ceiling"]:
                self.erro(origem, f"integração '{ident}' exige ceiling DENTRO, VIOLADO ou PENDENTE (DC-GA-098)")
            elif ceiling != "PENDENTE" and not texto(item.get("ceiling_evidence")):
                self.erro(origem, f"integração '{ident}' com ceiling {ceiling} exige ceiling_evidence; sem evidência, PENDENTE")
            # cada entrada é um External Binding (DC-GA-120): dono e steward com evidência, sem default.
            for campo in ("system_owner", "binding_steward", "ownership_evidence"):
                if not texto(item.get(campo)):
                    self.erro(origem, f"integração '{ident}' exige {campo} (External Binding, DR-06; sem default)")
            registro[ident] = prefixo
            self.ceilings[ident] = ceiling
        return registro

    def contratos(self) -> dict[str, dict]:
        origem = "artefatos/contracts/WORKFLOW_CONTRACTS.yaml"
        handoffs = self.mapa(self.inv.contratos.get("handoffs"), origem, "handoffs")
        por_id = {}
        for i, bruto in enumerate(self.lista(handoffs.get("contracts"), origem, "handoffs.contracts")):
            item = self.mapa(bruto, origem, f"handoffs.contracts[{i}]")
            if not texto(item.get("id")):
                self.erro(origem, f"handoffs.contracts[{i}] sem id")
            elif item["id"] in por_id:
                self.erro(origem, f"id de contrato duplicado '{item['id']}'")
            else:
                por_id[item["id"]] = item
        return por_id

    def ficha(self, origem: str, corpo: str, titulo: str, exigidos: tuple, inicios: dict) -> None:
        trecho = secao(corpo, titulo)
        if trecho is None:
            self.erro(origem, f"falta a seção '## {titulo}'")
            return
        valores = campos(trecho)
        for campo in exigidos:
            if not valores.get(campo):
                self.erro(origem, f"{titulo} sem o campo '{campo}'")
        for campo, opcoes in inicios.items():
            if valores.get(campo) and not enumerado(valores[campo], opcoes):
                self.erro(origem, f"{titulo}: '{campo}' deve começar por {' | '.join(opcoes)}")

    def subtopico(self, ativo) -> None:
        # A pasta é a fonte do subtópico. Fora de um, vira aviso só no tópico
        # que já registrou subtópicos (a fronteira ainda pode não estar estável).
        if "subtopico" in ativo.meta:
            self.erro(ativo.relativo, "campo subtopico não é usado: o subtópico vem da pasta")
        if ativo.subtopico is None and self.inv.topicos[ativo.topico]["subtopicos"]:
            self.avisos.append(f"{ativo.relativo}: sem subtópico em '{ativo.topico}'")

    def executar(self) -> tuple[list[str], list[str]]:
        self.scripts()
        dominios = self.kb()
        integracoes = self.integracoes()
        contratos = self.contratos()
        agentes = {a.nome for a in self.inv.agentes}
        workflows = {w.nome for w in self.inv.workflows}

        def agente(valor: object, origem: str, campo: str) -> None:
            if not texto(valor) or valor not in agentes:
                mensagem = f"{campo} '{valor}' não existe em .claude/agents/"
                if (texto(valor) and self.pendentes.get(
                        f".claude/agents/{valor}.md", {}).get("acao") == "criar"):
                    self.avisos.append(f"pendente na ficha: {origem}: {mensagem}")
                else:
                    self.erro(origem, mensagem)

        def dono_lista(nome: object, ativo, campo: str) -> None:
            # O dono (primeiro de `agents`, ou o condutor) declara o ativo nas próprias dependências.
            dono = next((a for a in self.inv.agentes if a.nome == nome), None)
            deps = dono.meta.get("dependencies") if dono else None
            refs = deps.get(campo) if isinstance(deps, dict) else None
            if dono and ativo.relativo not in (refs if isinstance(refs, list) else []):
                mensagem = f"dono '{nome}' não lista o ativo em dependencies.{campo}"
                unidade = self.pendentes.get(f".claude/agents/{nome}.md", {})
                if ativo.relativo in unidade.get("contem", []):
                    self.avisos.append(f"pendente na ficha: {ativo.relativo}: {mensagem}")
                else:
                    self.erro(ativo.relativo, mensagem)

        for a in self.inv.agentes + self.inv.tasks:
            m, origem = a.meta, a.relativo
            ident = "name" if a.tipo == "agente" else "id"
            if m.get(ident) != a.nome:
                self.erro(origem, f"{ident} '{m.get(ident)}' difere do arquivo")
            self.versao(m, origem)
            self.classificacao(m, origem)
            for dominio in self.strings(m.get("kb_domains"), origem, "kb_domains"):
                if dominio not in dominios:
                    self.erro(origem, f"kb_domains '{dominio}' não registrado nem pendente")
            if a.tipo == "agente":
                if not texto(m.get("description")):
                    self.erro(origem, "description ausente ou vazia")
                deps = self.mapa(m.get("dependencies", {}), origem, "dependencies")
                for campo, tipo in (("tasks", "task"), ("workflows", "workflow")):
                    for ref in self.strings(deps.get(campo, []), origem, f"dependencies.{campo}"):
                        self.referencia(ref, origem, f"dependencies.{campo}", tipo)
                self.ficha(origem, efetivo(a.corpo), "Envelope de authority", ENVELOPE, ENVELOPE_VALORES)
                continue
            self.subtopico(a)
            self.executor(m, origem)
            nomes = self.strings(m.get("agents"), origem, "agents")
            if not nomes:
                self.erro(origem, "agents exige pelo menos um agente existente")
            for nome in nomes:
                agente(nome, origem, "agents")
            if nomes:
                dono_lista(nomes[0], a, "tasks")
            for ref in self.strings(m.get("requires_tasks"), origem, "requires_tasks"):
                self.referencia(ref, origem, "requires_tasks", "task")
            if m.get("effect") not in ("read", "write"):
                self.erro(origem, "effect deve ser read ou write")
            declaradas = self.strings(m.get("integrations"), origem, "integrations")
            for ident in declaradas:
                if ident not in integracoes:
                    self.erro(origem, f"integração '{ident}' não registrada")
            # Uso detectado no corpo: código inline, linhas de bloco de código e,
            # para prefixo MCP, qualquer ocorrência. Uso sem declarar é erro, e o
            # ceiling vale para o declarado e para o usado (DC-GA-098).
            usos = set(re.findall(r"(?<!`)`([^`\n]+)`(?!`)", a.corpo))
            for bloco in re.findall(r"^ {0,3}```[^\n]*\n(.*?)^ {0,3}```", a.corpo, re.S | re.M):
                usos.update(linha.strip() for linha in bloco.splitlines() if linha.strip())
            usadas = set()
            for ident, prefixo in integracoes.items():
                inicio = re.compile(r"(?:^|[\s|;&(])" + re.escape(prefixo))
                if any(u.startswith(prefixo) or inicio.search(u) for u in usos) or ("__" in prefixo and prefixo in a.corpo):
                    usadas.add(ident)
                    if ident not in declaradas:
                        self.erro(origem, f"usa a integração '{ident}' sem declará-la em integrations")
            for ident in sorted(set(declaradas) & set(integracoes) | usadas):
                if self.ceilings.get(ident) == "VIOLADO":
                    self.erro(origem, f"integração '{ident}' com ceiling VIOLADO: credencial acima da authority delegada (DC-GA-098)")
                elif self.ceilings.get(ident) == "PENDENTE":
                    self.avisos.append(f"{origem}: integração '{ident}' com ceiling PENDENTE (DC-GA-098)")
            for tool in sorted(usos):
                for achado in re.findall(r"mcp__[^\s`]+?__", tool):
                    if not any(achado.startswith(prefixo) or prefixo.startswith(achado) for prefixo in integracoes.values()):
                        self.avisos.append(f"{origem}: tool `{tool}` sem integração registrada com esse prefixo")
                        break
            corpo = efetivo(a.corpo)
            secoes = ["Execução", "Critérios de aceite", "Saída"]
            if m.get("effect") == "write":
                secoes += ["Entradas", "Pré-condições"]
                self.ficha(origem, corpo, "Action Contract", ACTION_CONTRACT, ACTION_VALORES)
            elif secao(corpo, "Action Contract") is not None:
                self.erro(origem, "task read não tem Action Contract: Function não muta estado (DC-GA-052)")
            for titulo in secoes:
                if secao(corpo, titulo) is None:
                    self.erro(origem, f"falta a seção '## {titulo}'")

        for w in self.inv.workflows:
            m, origem = w.meta, w.relativo
            self.classificacao(m, origem)
            if m.get("id") != w.nome:
                self.erro(origem, f"id '{m.get('id')}' difere do arquivo")
            self.subtopico(w)
            agente(m.get("conductor"), origem, "conductor")
            dono_lista(m.get("conductor"), w, "workflows")
            pasta = w.caminho.parent.relative_to(self.inv.raiz).as_posix()
            esperado = f"{pasta}/define/{w.nome}.md"
            define = None
            if m.get("define_ref") != esperado:
                self.erro(origem, f"define_ref deve ser '{esperado}' (mesma pasta e id do workflow)")
            else:
                define = self.caminho(m.get("define_ref"), origem, "define_ref")
            if define:
                # Suporta **12**/15, **12/15** e tabela com rótulo em negrito.
                score = re.search(r"Clarity Score(?:\*\*)?\s*\|\s*(?:\*\*)?(\d+)(?:\*\*)?\s*/\s*15\b", self.ler(define))
                if not score:
                    self.erro(origem, "Clarity Score não encontrado no DEFINE")
                elif int(score[1]) < 12:
                    self.erro(origem, f"Clarity Score {score[1]}/15 abaixo de 12")
            steps = self.lista(m.get("steps"), origem, "steps")
            ids = set()
            for i, bruto in enumerate(steps):
                step = self.mapa(bruto, origem, f"steps[{i}]")
                ident = step.get("id")
                if not texto(ident):
                    self.erro(origem, f"steps[{i}] sem id")
                elif ident in ids:
                    self.erro(origem, f"step id duplicado '{ident}'")
                else:
                    ids.add(ident)
            for i, step in enumerate(steps):
                if not isinstance(step, dict):
                    continue
                campo = f"steps[{i}]"
                self.executor(step, f"{origem}:{campo}", passo=True)
                agente(step.get("agent"), origem, f"{campo}.agent")
                if "task" in step:
                    self.referencia(step["task"], origem, f"{campo}.task", "task")
                elif step.get("inline") is not True or not texto(step.get("does")):
                    self.erro(origem, f"{campo} exige task ou inline: true com does")
                if not step.get("gate") or (isinstance(step["gate"], str) and not step["gate"].strip()):
                    self.erro(origem, f"{campo}.gate ausente ou vazio")
                on_fail = step.get("on_fail")
                if not texto(on_fail):
                    self.erro(origem, f"{campo}.on_fail ausente ou inválido")
                elif on_fail not in ("retry", "escalate", "halt") and not (on_fail.startswith("return_to:") and on_fail.removeprefix("return_to:") in ids):
                    self.erro(origem, f"{campo}.on_fail '{on_fail}' inválido ou step de retorno inexistente")
            for i, bruto in enumerate(self.lista(m.get("handoffs", []), origem, "handoffs")):
                item = self.mapa(bruto, origem, f"handoffs[{i}]")
                destino, contrato = item.get("to"), item.get("contract")
                if not texto(destino) or destino not in workflows:
                    self.erro(origem, f"handoff para workflow inexistente '{destino}'")
                if not texto(contrato) or contrato not in contratos:
                    self.erro(origem, f"contrato '{contrato}' ausente em handoffs.contracts")
                elif (contratos[contrato].get("from_workflow"), contratos[contrato].get("to_workflow")) != (w.nome, destino):
                    # O índice do README lista o handoff a partir dos dois lados; eles precisam concordar.
                    self.erro(origem, f"contrato '{contrato}' não liga {w.nome} → {destino} em from_workflow/to_workflow")
            resume = self.mapa(m.get("resume"), origem, "resume")
            estado = resume.get("state_file")
            try:
                p = caminho_local(self.inv.raiz, estado)
                base = (self.inv.raiz / "workflows/.estado").resolve()
                if not p.is_relative_to(base) or p == base:
                    raise ValueError("fora de workflows/.estado/")
            except (OSError, ValueError) as exc:
                self.erro(origem, f"resume.state_file inválido ({exc})")

        esperados = {a.command for a in self.inv.commands}
        for a in self.inv.commands:
            rel = a.command.relative_to(self.inv.raiz).as_posix()
            if self.pendentes.get(rel, {}).get("acao") == "criar":
                # O fechamento gera o command aprovado na ficha (sincronizar-commands.py).
                try:
                    if not caminho_local(self.inv.raiz, rel).exists():
                        self.avisos.append(f"pendente na ficha: {a.relativo}: command '{rel}' "
                                           "ainda não gerado")
                        continue
                except (OSError, ValueError):
                    pass  # A checagem estrita abaixo conserva os erros de caminho.
            self.caminho(rel, a.relativo, "command")
        for cmd in commands_existentes(self.inv.raiz):
            if command_gerado(self.ler(cmd)) and cmd not in esperados:
                self.erro(str(cmd.relative_to(self.inv.raiz)), "command gerado órfão")
        return self.erros, self.avisos


def validar(raiz: Path = RAIZ) -> tuple[list[str], list[str]]:
    return Validador(carregar(raiz)).executar()


def listar(inv: Inventario) -> None:
    for titulo, ativos in (("Agentes", inv.agentes), ("Workflows", inv.workflows), ("Tasks", inv.tasks)):
        print(f"\n{titulo} ({len(ativos)})")
        for a in ativos:
            command = "task por referência" if a.tipo == "task" else f"/{NAMESPACE[a.tipo]}:{a.nome}"
            integracoes = a.meta.get("integrations", [])
            marcas = "".join(f" [integração:{i}]" for i in integracoes if texto(i)) if isinstance(integracoes, list) else ""
            marcas = (f" [subtópico:{a.subtopico}]" if a.subtopico else "") + marcas
            print(f"  {a.relativo} → {command}{marcas}")
    dominios = inv.kb.get("domains", {})
    print(f"\nKBs ({len(dominios) if isinstance(dominios, dict) else 0})")
    if isinstance(dominios, dict):
        for dominio in dominios:
            print(f"  {dominio}")
    print(f"Domínios pendentes: {inv.kb.get('pending_domains', [])}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    parser.add_argument("--listar", action="store_true")
    fases = parser.add_mutually_exclusive_group()
    fases.add_argument("--conferir-ativacao", nargs=3, metavar=("RODADA", "FICHA", "RECIBO"),
                        help="confere o recibo de leitura sanitizado com a ficha e o binding canônico")
    parser.add_argument("--sha256-ficha", help="SHA-256 aprovado ou @wf para ler a decisão corrente")
    parser.add_argument("--passo", choices=("kb", "script", "tasks", "workflow", "agente"),
                        help="exige os critérios de entrega das unidades do passo corrente")
    for flag in ("conferir-base", "emitir-recibo", "conferir-entrega", "pendentes-da-ficha",
                 "materializar"):
        fases.add_argument("--" + flag, metavar="FICHA", type=Path)
    fases.add_argument("--rebasear-base", metavar="FICHA", type=Path,
                       help="atualiza o antes de arquivos alterados por terceiros, sem entrega parcial")
    parser.add_argument("--emitir-escopos", action="store_true",
                        help="após conferir a base, imprimir os arquivos por Worker em JSON")
    args = parser.parse_args()
    if args.emitir_escopos and not args.conferir_base:
        parser.error("--emitir-escopos exige --conferir-base")
    if args.passo and not args.pendentes_da_ficha:
        parser.error("--passo exige --pendentes-da-ficha")
    if args.pendentes_da_ficha and not args.sha256_ficha:
        parser.error("--pendentes-da-ficha exige --sha256-ficha")
    if args.materializar and not args.sha256_ficha:
        parser.error("--materializar exige --sha256-ficha")
    if args.materializar:
        try:
            print(materializar(args.raiz, args.materializar, args.sha256_ficha))
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"erro: {exc}")
            return 1
        return 0
    if args.rebasear_base:
        try:
            print(rebasear_base(args.raiz, args.rebasear_base))
        except (OSError, ValueError) as exc:
            print(f"erro: {exc}")
            return 1
        return 0
    if args.conferir_base or args.emitir_recibo:
        try:
            print(conferir_ficha(args.raiz, args.conferir_base or args.emitir_recibo,
                                 "base" if args.conferir_base else "recibo", args.sha256_ficha,
                                 emitir_escopos=args.emitir_escopos))
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"erro: {exc}")
            return 1
        return 0
    pendentes = {}
    if args.pendentes_da_ficha:
        try:
            pendentes = pendentes_da_ficha(args.raiz, args.pendentes_da_ficha, args.sha256_ficha,
                                           passo=args.passo)
        except (OSError, RuntimeError, ValueError) as exc:
            for erro in str(exc).splitlines():
                print(f"erro: {erro}")
            return 1
    inv = carregar(args.raiz)
    if args.listar:
        listar(inv)
    erros, avisos = Validador(inv, pendentes).executar()
    if args.conferir_ativacao and not erros:
        rodada, ficha, recibo = args.conferir_ativacao
        try:
            if rodada == "@wf":
                rodada = rodada_do_wf(inv.raiz)
            conferir_ativacao(inv.integracoes["integrations"], rodada, Path(ficha), Path(recibo))
        except (OSError, ValueError) as exc:
            erros.append(f"ativação: {exc}")
        else:
            print("ativação: recibo do operador reconciliado com a ficha e o registro")
    if args.conferir_entrega:
        try:
            print(conferir_ficha(inv.raiz, args.conferir_entrega, "entrega", args.sha256_ficha))
        except (OSError, RuntimeError, ValueError) as exc:
            erros.append(f"entrega: {exc}")
    for aviso in avisos:
        print(f"aviso: {aviso}")
    for erro in erros:
        print(f"erro: {erro}")
    print(f"\n{len(erros)} erro(s), {len(avisos)} aviso(s)")
    return int(bool(erros))


if __name__ == "__main__":
    raise SystemExit(main())
