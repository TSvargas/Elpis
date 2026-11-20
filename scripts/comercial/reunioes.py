#!/usr/bin/env python3
"""Lê reuniões próprias no Fireflies por queries fixas, sem persistir conteúdo.

Para retomar, repita a leitura no mesmo período. O detalhe sempre reconfirma
o gravador, o ID e a cobertura contratual na listagem antes de buscar conteúdo.
"""

import argparse
from contextlib import closing
from datetime import UTC, date, datetime, timedelta
from email.utils import parsedate_to_datetime
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import tomllib


HOST = "api.fireflies.ai"
ROTA = "/graphql"
SERVICO = "fireflies-reunioes"
CHAVE = "FIREFLIES_API_KEY"
MAX_PAGINAS = 10
TAMANHO_PAGINA = 50
MAX_DIAS = 31
MAX_CORPO = 8 * 1024 * 1024
ARMAZENAMENTO_FREE_MINUTOS = 400
QUERY_LISTA = """query Reunioes($desde: DateTime!, $ate: DateTime!,
  $organizadores: [String!]!, $limite: Int!, $pular: Int!) {
  transcripts(fromDate: $desde, toDate: $ate, organizers: $organizadores,
    limit: $limite, skip: $pular) {
    id title dateString organizer_email user { email } participants
  }
}"""
QUERY_USO = """query Uso {
  user { email minutes_consumed num_transcripts }
}"""
DETALHES = {
    "transcricao": """query Transcricao($id: String!) {
  transcript(id: $id) { id sentences { speaker_name text start_time } }
}""",
    "resumo": """query Resumo($id: String!) {
  transcript(id: $id) { id summary { overview } }
}""",
}
ID_TRANSCRICAO = re.compile(r"[A-Za-z0-9_-]{1,128}")
HORARIOS_INDISPONIVEIS = ("scheduled_start_time", "scheduled_end_time",
                         "recording_start_time", "recording_end_time")
DOMINIO = r"[\w-]+(?:\.[\w-]+)+"
EMAIL = re.compile(r"[\w.!#$%&'*+/=?^`{|}~-]+@" + DOMINIO, re.IGNORECASE)


class Falha(Exception):
    def __init__(self, codigo, **dados):
        self.dados = {"resultado": "FALHOU", "erro": codigo, **dados}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Falha("entrada_invalida")


def inteiro(valor, minimo, maximo, erro):
    if not re.fullmatch(r"[0-9]{1,19}", valor):
        raise Falha(erro)
    numero = int(valor)
    if not minimo <= numero <= maximo:
        raise Falha(erro)
    return numero


def parametros(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    comandos = parser.add_subparsers(dest="operacao", required=True)
    comandos.add_parser("validar", allow_abbrev=False)
    for operacao in ("listar", *DETALHES):
        sub = comandos.add_parser(operacao, allow_abbrev=False)
        if operacao in DETALHES:
            sub.add_argument("id", metavar="ID")
        sub.add_argument("--desde", metavar="AAAA-MM-DD")
        sub.add_argument("--ate", metavar="AAAA-MM-DD")
        sub.add_argument("--paginas", default="3")
    args = parser.parse_args(argv)
    if args.operacao == "validar":
        ate = datetime.now(UTC).date()
        desde = ate - timedelta(days=6)
        return {"operacao": args.operacao, "paginas": 1, "id": None,
                "desde": desde.isoformat(), "ate": ate.isoformat()}
    try:
        datas = []
        for valor in (args.desde, args.ate):
            if valor is not None and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valor):
                raise ValueError
            datas.append(date.fromisoformat(valor) if valor is not None else None)
        desde, ate = datas
        ate = ate or datetime.now(UTC).date()
        desde = desde or ate - timedelta(days=6)
        if not 0 <= (ate - desde).days < MAX_DIAS or ate == date.max:
            raise ValueError
    except (ValueError, OverflowError):
        raise Falha("periodo_invalido") from None
    id_reuniao = getattr(args, "id", None)
    if id_reuniao is not None and not ID_TRANSCRICAO.fullmatch(id_reuniao):
        raise Falha("recording_id_invalido")
    return {"operacao": args.operacao, "id": id_reuniao,
            "desde": desde.isoformat(), "ate": ate.isoformat(),
            "paginas": inteiro(args.paginas, 1, MAX_PAGINAS, "paginas_invalidas")}


def area_local(variavel, padrao, arquivo):
    base = Path(os.environ.get(variavel) or Path.home() / padrao)
    if not base.is_absolute():
        raise Falha("diretorio_local_invalido")
    return base / "orison" / "reunioes" / arquivo


def carregar_clientes(caminho):
    try:
        caminho = caminho.resolve()
        if any((p / ".git").is_file() or (p / ".git" / "HEAD").is_file()
               for p in caminho.parents):
            raise Falha("registro_em_repositorio")
        with caminho.open("rb") as arquivo:
            dados = tomllib.load(arquivo)
    except FileNotFoundError:
        return {}, "AUSENTE"
    except (OSError, ValueError, RuntimeError):
        raise Falha("registro_clientes_invalido") from None
    clientes = {}
    for chave, ficha in dados.items():
        chave = chave.casefold()
        if (not (EMAIL.fullmatch(chave) or re.fullmatch(DOMINIO, chave))
                or chave in clientes or not isinstance(ficha, dict)
                or set(ficha) != {"clausula_ia", "contrato"}
                or type(ficha["clausula_ia"]) is not bool
                or not isinstance(ficha["contrato"], str) or not ficha["contrato"].strip()):
            raise Falha("registro_clientes_invalido")
        clientes[chave] = ficha["clausula_ia"]
    return clientes, "PRESENTE"


def carregar_titular():
    caminho = area_local("XDG_CONFIG_HOME", ".config", "conta.toml")
    try:
        with caminho.open("rb") as arquivo:
            email = tomllib.load(arquivo)["titular"]
        if not isinstance(email, str) or not EMAIL.fullmatch(email):
            raise ValueError
        return email.casefold()
    except (OSError, ValueError, KeyError):
        raise Falha("titular_pendente_ou_invalido") from None


def conferir_binding():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    try:
        with (base / "orison" / "segredos.toml").open("rb") as arquivo:
            if tomllib.load(arquivo)["bindings"][CHAVE] == "comercial-campo":
                return
    except (OSError, ValueError, KeyError, TypeError):
        pass
    raise Falha("mapeamento_bws_pendente")


def classificar(reuniao, titular, clientes):
    convidados = reuniao.get("participants")
    if not isinstance(convidados, list):
        raise Falha("convidados_indisponiveis")
    aplicaveis = set()
    for email in convidados:
        if not isinstance(email, str) or not EMAIL.fullmatch(email):
            raise Falha("convidados_indisponiveis")
        email = email.casefold()
        if email == titular:
            continue
        for chave in (email, email.rsplit("@", 1)[1]):
            if chave in clientes:
                aplicaveis.add(clientes[chave])
    if False in aplicaveis:
        return "cliente-sem-clausula"
    return "cliente-com-clausula" if aplicaveis else "venda"


def objeto(valor):
    if not isinstance(valor, dict):
        raise Falha("resposta_invalida")
    return valor


def instante(valor):
    if not isinstance(valor, str):
        raise Falha("resposta_invalida")
    try:
        data = datetime.fromisoformat(valor)
        if data.tzinfo is None:
            raise ValueError
        return data.astimezone(UTC)
    except (ValueError, OverflowError):
        raise Falha("resposta_invalida") from None


def texto(valor):
    if not isinstance(valor, str):
        raise Falha("resposta_invalida")
    return EMAIL.sub("[e-mail omitido]", valor)


def retry_after(valor):
    try:
        if not valor:
            return None
        if re.fullmatch(r"[0-9]{1,10}", valor):
            return int(valor)
        data = parsedate_to_datetime(valor)
        return max(0, (data - datetime.now(UTC)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return None


class Fireflies:
    def __init__(self, chave, *, conectar=http.client.HTTPSConnection, esperar=time.sleep):
        self.chave = chave
        self.conectar = conectar
        self.esperar = esperar

    def requisitar(self, query, variaveis):
        headers = {"Authorization": f"Bearer {self.chave}", "Accept": "application/json",
                   "Content-Type": "application/json"}
        corpo = json.dumps({"query": query, "variables": variaveis}).encode()
        for tentativa in range(2):
            try:
                with closing(self.conectar(HOST, timeout=20)) as conexao:
                    conexao.request("POST", ROTA, body=corpo, headers=headers)
                    with conexao.getresponse() as resposta:
                        status = resposta.status
                        if status == 200:
                            dados = resposta.read(MAX_CORPO + 1)
                            break
                        espera = retry_after(resposta.getheader("Retry-After")) if status == 429 else None
            except (OSError, http.client.HTTPException):
                raise Falha("transporte_indeterminado") from None
            if status == 401:
                raise Falha("nao_autenticado", http=status)
            if status == 403:
                raise Falha("acesso_negado", http=status)
            if status != 429:
                raise Falha("http_falhou", http=status)
            if tentativa or espera is None or espera > 60:
                raise Falha("limite_fireflies", http=status)
            self.esperar(espera)
        if len(dados) > MAX_CORPO:
            raise Falha("resposta_invalida")
        try:
            envelope = objeto(json.loads(dados))
        except (ValueError, UnicodeError, RecursionError):
            raise Falha("resposta_invalida") from None
        if envelope.get("errors", []) != []:
            raise Falha("graphql_falhou")
        return objeto(envelope.get("data"))

    def pagina(self, filtros):
        return self.requisitar(QUERY_LISTA, filtros).get("transcripts")

    def detalhe(self, operacao, id_reuniao):
        resposta = self.requisitar(DETALHES[operacao], {"id": id_reuniao})
        detalhe = objeto(resposta.get("transcript"))
        if detalhe.get("id") != id_reuniao:
            raise Falha("resposta_invalida")
        return detalhe

    def uso(self, titular):
        usuario = objeto(self.requisitar(QUERY_USO, {}).get("user"))
        conferir_titular(usuario.get("email"), titular)
        contagens = {}
        for campo in ("minutes_consumed", "num_transcripts"):
            valor = usuario.get(campo)
            # Conta nova devolve null antes da primeira transcrição (20-11-2026).
            if valor is None:
                valor = 0
            if type(valor) not in (int, float) or valor < 0:
                raise Falha("resposta_invalida")
            contagens[campo] = int(valor)
        return {**contagens, "armazenamento_free_minutos": ARMAZENAMENTO_FREE_MINUTOS}


def conferir_titular(email, titular):
    if not isinstance(email, str) or email.casefold() != titular:
        raise Falha("gravador_fora_do_escopo")


def projetar(reuniao, classe, criado):
    return {
        "recording_id": reuniao["id"],
        "titulo": texto(reuniao.get("title") or ""),
        "classificacao": classe,
        "created_at": criado.isoformat(),
        **dict.fromkeys(HORARIOS_INDISPONIVEIS),
    }


def projetar_detalhe(operacao, resposta):
    if operacao == "resumo":
        resumo = objeto(resposta.get("summary"))
        return {"resumo": texto(resumo.get("overview"))}
    transcricao = resposta.get("sentences")
    if not isinstance(transcricao, list):
        raise Falha("resposta_invalida")
    partes = []
    for item in transcricao:
        trecho = objeto(item)
        partes.append({"falante": texto(trecho.get("speaker_name")),
                       "texto": texto(trecho.get("text")),
                       "timestamp": texto(trecho.get("start_time"))})
    return {"transcricao": partes}


def consultar(api, params, titular, clientes, estado_registro):
    operacao, procurado = params["operacao"], params["id"]
    inicio = instante(params["desde"] + "T00:00:00Z")
    fim = instante(params["ate"] + "T00:00:00Z") + timedelta(days=1)
    anterior = inicio - timedelta(milliseconds=1) if inicio.date() > date.min else inicio
    filtros = {
        "organizadores": [titular],
        "desde": anterior.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "ate": fim.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "limite": TAMANHO_PAGINA,
    }
    reunioes, ids = [], set()
    for pagina in range(1, params["paginas"] + 1):
        itens = api.pagina({**filtros, "pular": (pagina - 1) * TAMANHO_PAGINA})
        if not isinstance(itens, list):
            raise Falha("resposta_invalida")
        if len(itens) > TAMANHO_PAGINA:
            raise Falha("paginacao_invalida")
        for item in itens:
            reuniao = objeto(item)
            id_reuniao = reuniao.get("id")
            if not isinstance(id_reuniao, str) or not ID_TRANSCRICAO.fullmatch(id_reuniao):
                raise Falha("resposta_invalida")
            conferir_titular(reuniao.get("organizer_email"), titular)
            conferir_titular(objeto(reuniao.get("user")).get("email"), titular)
            criado = instante(reuniao.get("dateString"))
            if not inicio <= criado < fim:
                raise Falha("reuniao_fora_do_periodo")
            if id_reuniao in ids:
                raise Falha("recording_id_duplicado")
            ids.add(id_reuniao)
            if operacao == "validar" or (procurado is not None and id_reuniao != procurado):
                continue
            classe = classificar(reuniao, titular, clientes)
            if procurado is not None:
                if classe == "cliente-sem-clausula":
                    raise Falha("cliente_sem_clausula_ia")
                detalhe = projetar_detalhe(operacao, api.detalhe(operacao, id_reuniao))
                return {"resultado": "OK", "recording_id": id_reuniao,
                        "classificacao": classe, **detalhe}
            reunioes.append(projetar(reuniao, classe, criado))
        truncado = len(itens) == TAMANHO_PAGINA
        if not truncado:
            break
    if procurado is not None:
        raise Falha("orcamento_de_paginas_esgotado" if truncado else "recording_id_fora_do_recorte")
    if operacao == "validar":
        return {"resultado": "LEITURA_VALIDADA", "registro_clientes": estado_registro,
                "clientes_registrados": len(clientes), "reunioes_observadas": len(ids),
                **api.uso(titular)}
    return {"resultado": "OK", "paginas": pagina, "truncado": truncado,
            "reunioes": reunioes}


def emitir(dados, saida):
    print(json.dumps(dados, ensure_ascii=True), file=saida)


def consumidor(*, conectar=http.client.HTTPSConnection, esperar=time.sleep):
    try:
        params = json.load(sys.stdin)
        chave = os.environ.get(CHAVE)
        if not chave or not re.fullmatch(r"[!-~]+", chave):
            raise Falha("credencial_ausente_ou_invalida")
        registro = area_local("XDG_DATA_HOME", ".local/share", "clientes.toml")
        clientes, estado = carregar_clientes(registro)
        api = Fireflies(chave, conectar=conectar, esperar=esperar)
        resposta = consultar(api, params, carregar_titular(), clientes, estado)
        serializado = json.dumps(resposta, ensure_ascii=True)
        if chave in serializado or json.dumps(chave)[1:-1] in serializado:
            raise Falha("resposta_invalida")
        print(serializado)
        return 0
    except Falha as erro:
        emitir(erro.dados, sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        emitir(Falha("entrada_ou_resposta_invalida").dados, sys.stderr)
    return 2


def guarda(operacao):
    base = ["escrita-externa"]
    argumentos = [SERVICO, operacao]
    opcoes = {"stdin": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
              "timeout": 15, "check": False}
    nivel = subprocess.run([*base, "nivel", *argumentos], stdout=subprocess.PIPE, **opcoes)
    if nivel.returncode or nivel.stdout.strip() != b"leitura":
        raise Falha("guarda_recusou")
    resultado = subprocess.run([*base, "guarda", *argumentos], stdout=subprocess.DEVNULL, **opcoes)
    if resultado.returncode:
        raise Falha("guarda_recusou")


def main(argv=None):
    try:
        params = parametros(argv)
        if CHAVE in os.environ:
            raise Falha("credencial_preinjetada")
        carregar_titular()
        conferir_binding()
        guarda(params["operacao"])
        codigo = 'import runpy, sys; raise SystemExit(runpy.run_path(sys.argv[1])["consumidor"]())'
        processo = subprocess.run(
            ["secret-run", CHAVE, "--", sys.executable, "-I", "-B", "-c", codigo,
             str(Path(__file__).resolve())],
            input=json.dumps(params), text=True, stderr=subprocess.PIPE, check=False,
        )
        if processo.returncode == 0:
            return 0
        if processo.returncode == 2:
            sys.stderr.write(processo.stderr)
            return 2
        raise Falha("injecao_indisponivel")
    except Falha as erro:
        emitir(erro.dados, sys.stderr)
    except (OSError, subprocess.TimeoutExpired):
        emitir(Falha("execucao_indisponivel").dados, sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
