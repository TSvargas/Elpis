#!/usr/bin/env python3
"""Lê e organiza uma caixa própria na origem https://api.mail.hostinger.com.

Uso: python3 scripts/comercial/caixa-comercial.py OPERACAO [--help].
O ponto de entrada usa o guarda antes de secret-run HOSTINGER_MAIL_API_TOKEN.
Só permite flags Seen/Flagged e movimento entre pastas ordinárias aprovadas.
Em falha de escrita, confira os UIDs nas duas pontas antes de decidir se repete.
"""

import argparse
from contextlib import closing, contextmanager
from datetime import date, datetime
from email.utils import parsedate_to_datetime
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import tomllib
from urllib.parse import quote, urlencode

SERVICO = "hostinger-mail-orison"
CHAVE = "HOSTINGER_MAIL_API_TOKEN"
HOST = "api.mail.hostinger.com"
REVISAO = "4f0ab15c3c07b1250c414157a4ccc32d3d4b50b9"
ATESTADO = Path("/etc/orison/comercial/hostinger-mail-orison.toml")
EXPORTACOES = Path("/var/lib/orison/caixa-comercial/exports")
PRINCIPAL = "ordem-hostinger:orison-email"
CAIXA = "caixa-hostinger:profissional-orison"
LEITURAS_INICIAIS = ("identificar-caixa", "listar-pastas", "listar-mensagens")
DETALHES = {
    "consultar-mensagem": "",
    "ler-texto": "/text",
    "ler-fonte": "/source",
    "baixar-anexo": "/attachments/",
}
ESCRITAS = {
    "marcar-mensagem": "flags",
    "marcar-lote": "flags",
    "mover-mensagem": "mover",
    "mover-lote": "mover",
}
FLAGS = frozenset((r"\Seen", r"\Flagged"))
PASTAS_VEDADAS = {
    "trash", "junk", "spam", "lixo", "lixeira", "deleted", "deleted items",
    "deleted messages", "itens excluídos", "mensagens excluídas",
}
MAX_UID = 2**32 - 1
MAX_LOTE = 20
MAX_JSON = 8 * 1024 * 1024
MAX_MIDIA = 64 * 1024 * 1024
POR_PAGINA = 50
MAX_PAGINAS = 10
ANEXO = re.compile(r"[A-Za-z0-9_+/.-]{1,512}={0,2}")
ARQUIVO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}")


class Falha(Exception):
    def __init__(self, erro, codigo=2, **dados):
        self.codigo = codigo
        self.dados = {"resultado": "FALHOU", "erro": erro, **dados}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Falha("entrada_vedada", 3)


def pasta_valida(valor):
    return (isinstance(valor, str) and 1 <= len(valor) <= 100
            and valor == valor.strip() and valor.isprintable()
            and valor not in {".", ".."}
            and not any(p.casefold() in PASTAS_VEDADAS
                        for p in re.split(r"[./\\]", valor)))


def uid_valido(valor):
    return type(valor) is int and 1 <= valor <= MAX_UID


def data_consulta(valor):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valor):
        raise argparse.ArgumentTypeError("data inválida")
    return date.fromisoformat(valor).isoformat()


def parametros(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--version", action="version", version=REVISAO)
    sub = parser.add_subparsers(dest="operacao", required=True)
    for nome in (*LEITURAS_INICIAIS, "buscar-mensagens", *DETALHES, *ESCRITAS):
        comando = sub.add_parser(nome, allow_abbrev=False)
        if nome not in LEITURAS_INICIAIS[:2]:
            comando.add_argument("pasta")
        if nome in LEITURAS_INICIAIS[1:] or nome == "buscar-mensagens":
            comando.add_argument("--paginas", type=int, choices=range(1, 11), default=2)
        if nome in DETALHES or nome in ESCRITAS:
            comando.add_argument("uids", type=int, nargs="+" if nome.endswith("-lote") else 1)
        if nome in ("ler-texto", "ler-fonte", "baixar-anexo"):
            comando.add_argument("--saida", required=True, metavar="NOME-DO-ARQUIVO")
        if nome == "baixar-anexo":
            comando.add_argument("anexo")
        if ESCRITAS.get(nome) == "flags":
            comando.add_argument("--adicionar", action="append", choices=sorted(FLAGS), default=[])
            comando.add_argument("--remover", action="append", choices=sorted(FLAGS), default=[])
        if ESCRITAS.get(nome) == "mover":
            comando.add_argument("--destino", required=True)
        if nome == "buscar-mensagens":
            comando.add_argument("--desde", type=data_consulta)
            comando.add_argument("--antes", type=data_consulta)
            comando.add_argument("--uid", type=int, action="append", default=[])
    args = parser.parse_args(argv)
    for campo in ("pasta", "destino"):
        if hasattr(args, campo) and not pasta_valida(getattr(args, campo)):
            raise Falha("pasta_vedada", 3)
    uids = getattr(args, "uids", getattr(args, "uid", []))
    if len(uids) > MAX_LOTE or len(uids) != len(set(uids)) or not all(map(uid_valido, uids)):
        raise Falha("uid_invalido", 3)
    if hasattr(args, "adicionar"):
        add, rem = set(args.adicionar), set(args.remover)
        if (not (add or rem) or add & rem or len(add) != len(args.adicionar)
                or len(rem) != len(args.remover)):
            raise Falha("flags_invalidas", 3)
    if getattr(args, "destino", None) == getattr(args, "pasta", ""):
        raise Falha("destino_igual_a_origem", 3)
    if args.operacao == "buscar-mensagens":
        if (not (args.desde or args.antes or args.uid)
                or (args.desde and args.antes and args.desde >= args.antes)):
            raise Falha("filtro_invalido", 3)
    if hasattr(args, "anexo") and (not ANEXO.fullmatch(args.anexo) or args.anexo in {".", ".."}):
        raise Falha("anexo_invalido", 3)
    if hasattr(args, "saida"):
        if not ARQUIVO.fullmatch(args.saida):
            raise Falha("saida_local_invalida", 3)
        args.saida = EXPORTACOES / args.saida
        if os.path.lexists(args.saida):
            raise Falha("saida_local_indisponivel", 3)
    return args


def guarda(operacao, classe):
    base = ["escrita-externa"]
    ambiente = {nome: os.environ[nome] for nome in
                ("PATH", "HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME") if nome in os.environ}
    opcoes = {"stdin": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
              "timeout": 10, "check": False, "env": ambiente}
    try:
        nivel = subprocess.run([*base, "nivel", SERVICO, operacao],
                               stdout=subprocess.PIPE, **opcoes)
        if nivel.returncode or nivel.stdout.strip() != classe.encode():
            raise Falha("guarda_recusou", 3)
        decisao = subprocess.run([*base, "guarda", SERVICO, operacao],
                                 stdout=subprocess.DEVNULL, **opcoes)
        if decisao.returncode:
            raise Falha("guarda_recusou", 3)
    except (OSError, subprocess.TimeoutExpired):
        raise Falha("guarda_indisponivel", 3) from None


def carregar_atestado(args):
    try:
        with ATESTADO.open("rb") as arquivo:
            dados = tomllib.load(arquivo)
        if (set(dados) != {"runtime", "estado", "ordem-id", "caixa-id", "endereco",
                           "pastas-leitura", "pastas-organizacao", "leituras-conferidas"}
                or dados["runtime"] != "claude"
                or dados["estado"] not in ("VALIDACAO", "DENTRO")
                or not re.fullmatch(r"OR[A-Za-z0-9]{1,128}", dados["ordem-id"])
                or not re.fullmatch(r"AC[A-Za-z0-9]{1,128}", dados["caixa-id"])
                or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", dados["endereco"])):
            raise ValueError
        for campo in ("pastas-leitura", "pastas-organizacao"):
            pastas = dados[campo]
            if (not isinstance(pastas, list) or not all(map(pasta_valida, pastas))
                    or len({p.casefold() for p in pastas}) != len(pastas)):
                raise ValueError
        liberadas = dados["leituras-conferidas"]
        if (not isinstance(liberadas, list) or not all(o in DETALHES for o in liberadas)
                or len(liberadas) != len(set(liberadas))
                or "INBOX" not in dados["pastas-leitura"]
                or not set(dados["pastas-organizacao"]) <= set(dados["pastas-leitura"])):
            raise ValueError
    except (OSError, ValueError, KeyError, TypeError):
        raise Falha("binding_pendente_ou_atestado_invalido", 3) from None
    if dados["estado"] == "VALIDACAO" and (
        args.operacao not in LEITURAS_INICIAIS or getattr(args, "pasta", "INBOX") != "INBOX"
    ):
        raise Falha("binding_em_validacao", 3)
    if args.operacao in DETALHES and args.operacao not in liberadas:
        raise Falha("efeito_incidental_pendente", 3)
    if hasattr(args, "pasta") and args.pasta not in dados["pastas-leitura"]:
        raise Falha("pasta_fora_do_atestado", 3)
    if args.operacao in ESCRITAS and (
        args.pasta not in dados["pastas-organizacao"]
        or getattr(args, "destino", args.pasta) not in dados["pastas-organizacao"]
    ):
        raise Falha("organizacao_fora_do_atestado", 3)
    return dados


def objeto(valor):
    if not isinstance(valor, dict):
        raise Falha("resposta_invalida")
    return valor


def lista(valor):
    if not isinstance(valor, list):
        raise Falha("resposta_invalida")
    return valor


def json_resposta(dados):
    try:
        return objeto(json.loads(dados))
    except (ValueError, UnicodeError, RecursionError):
        raise Falha("resposta_invalida") from None


def retry_after(valor):
    if valor and re.fullmatch(r"[0-9]{1,10}", valor):
        return int(valor)
    try:
        return max(0, int(parsedate_to_datetime(valor).timestamp() - time.time()))
    except (TypeError, ValueError, OverflowError, OSError):
        return None


class Mail:
    def __init__(self, chave, atestado, *, conectar=http.client.HTTPSConnection):
        self.chave = chave
        self.atestado = atestado
        self.conectar = conectar
        self.base = "/api/v1/mailboxes/" + quote(atestado["caixa-id"], safe="")
        self.prazo = time.monotonic() + 120

    def requisitar(self, metodo, rota, corpo=None, *, aceitos=(200,), midia=None):
        headers = {"Authorization": f"Bearer {self.chave}",
                   "Accept": midia or "application/json"}
        if corpo is not None:
            corpo = json.dumps(corpo).encode()
            headers["Content-Type"] = "application/json"
        try:
            restante = self.prazo - time.monotonic()
            if restante <= 0:
                raise TimeoutError
            # HTTPSConnection liga só ao host indicado, sem proxy e sem redireção.
            with closing(self.conectar(HOST, timeout=min(15, restante))) as conexao:
                conexao.request(metodo, rota, body=corpo, headers=headers)
                with conexao.getresponse() as resposta:
                    status = resposta.status
                    if 300 <= status < 400:
                        raise Falha("redirecionamento_recusado", http=status)
                    if status == 429:
                        raise Falha("limite_mail_api", http=status,
                                    retry_after=retry_after(resposta.getheader("Retry-After")))
                    if status not in aceitos:
                        raise Falha("http_falhou", http=status)
                    if status == 204:
                        return status, None
                    if midia:
                        tipo = (resposta.getheader("Content-Type") or "").split(";")[0].strip()
                        if tipo.casefold() != midia:
                            raise Falha("tipo_de_midia_invalido")
                    limite = MAX_MIDIA if midia else MAX_JSON
                    # read(n) pode devolver curto no encerramento prematuro.
                    tamanho = resposta.getheader("Content-Length")
                    if tamanho is not None and (
                        not re.fullmatch(r"[0-9]{1,12}", tamanho) or int(tamanho) > limite
                    ):
                        raise Falha("tamanho_de_resposta_invalido")
                    dados = resposta.read(limite + 1)
                    if (len(dados) > limite or (tamanho is not None and len(dados) != int(tamanho))):
                        raise Falha("tamanho_de_resposta_invalido")
        except (OSError, http.client.HTTPException):
            raise Falha("transporte_indeterminado") from None
        return status, dados if midia else json_resposta(dados)

    def identificar(self):
        data = objeto(self.requisitar("GET", "/api/v1/me")[1].get("data"))
        caixas = lista(data.get("mailboxes"))
        if data.get("orderResourceId") != self.atestado["ordem-id"] or len(caixas) != 1:
            raise Falha("ordem_ou_caixa_divergente")
        caixa = objeto(caixas[0])
        endereco = caixa.get("address")
        if (caixa.get("resourceId") != self.atestado["caixa-id"]
                or not isinstance(endereco, str)
                or endereco.casefold() != self.atestado["endereco"].casefold()):
            raise Falha("ordem_ou_caixa_divergente")

    def paginar(self, rota, paginas, filtro=None):
        itens, total_anterior = [], None
        for pagina in range(1, paginas + 1):
            query = urlencode({"page": pagina, "perPage": POR_PAGINA})
            resposta = self.requisitar("POST" if filtro is not None else "GET",
                                       rota + "?" + query, filtro)[1]
            lote = lista(resposta.get("data"))
            info = objeto(resposta.get("pagination"))
            total = info.get("totalPages")
            if (type(total) is not int or total < 0 or type(info.get("page")) is not int
                    or info["page"] != pagina or info.get("perPage") != POR_PAGINA
                    or len(lote) > POR_PAGINA or (total < pagina and (lote or pagina != 1))
                    or (total_anterior is not None and total_anterior != total)):
                raise Falha("paginacao_invalida")
            itens.extend(map(objeto, lote))
            total_anterior = total
            if pagina >= total:
                break
        return itens, pagina < total

    def pastas(self, paginas):
        itens, mais = self.paginar(self.base + "/folders", paginas)
        pastas = {}
        for item in itens:
            caminho = item.get("path")
            tipo = item.get("specialUse")
            if (not isinstance(caminho, str) or caminho in pastas
                    or "specialUse" not in item or (tipo is not None and not isinstance(tipo, str))):
                raise Falha("pasta_ou_paginacao_invalida")
            pastas[caminho] = tipo
        return pastas, mais

    def rota_pasta(self, pasta):
        return self.base + "/folders/" + quote(pasta, safe="") + "/messages"

    def mensagens(self, pasta, paginas, filtro=None):
        rota = self.rota_pasta(pasta) + ("/search" if filtro is not None else "")
        itens, mais = self.paginar(rota, paginas, filtro)
        mensagens = {}
        for item in itens:
            uid = item.get("uid")
            if not uid_valido(uid) or item.get("path") != pasta or uid in mensagens:
                raise Falha("mensagem_fora_do_alvo_ou_duplicada")
            mensagens[uid] = item
        return mensagens, mais

    def por_uids(self, pasta, uids):
        mensagens, mais = self.mensagens(pasta, MAX_PAGINAS, {"uid": ",".join(map(str, uids))})
        if mais or mensagens.keys() - set(uids):
            raise Falha("leitura_por_uid_inconclusiva")
        return mensagens


def flags(item):
    valores = lista(item.get("flags"))
    if not all(isinstance(v, str) for v in valores):
        raise Falha("resposta_invalida")
    return set(valores)


def projetar(item):
    uid = item.get("uid")
    data, anexos = item.get("date"), lista(item.get("attachments"))
    try:
        instante = datetime.fromisoformat(data)
        if instante.tzinfo is None:
            raise ValueError
    except (TypeError, ValueError):
        raise Falha("data_de_mensagem_invalida") from None
    ids = []
    for anexo in anexos:
        identificador = objeto(anexo).get("id")
        if (not isinstance(identificador, str) or not ANEXO.fullmatch(identificador)
                or identificador in {".", ".."} or identificador in ids):
            raise Falha("id_de_anexo_invalido")
        ids.append(identificador)
    identificador = item.get("messageId")
    digest = (hashlib.sha256(identificador.encode()).hexdigest()
              if isinstance(identificador, str) and identificador else None)
    return {"uid": uid, "date": instante.isoformat(), "flags": sorted(flags(item) & FLAGS),
            "message_id_sha256": digest, "anexos": ids}


def guardar_arquivo(caminho, dados, chave):
    if chave.encode() in dados:
        raise Falha("resposta_invalida")
    with tempfile.NamedTemporaryFile(dir=caminho.parent) as arquivo:
        arquivo.write(dados)
        arquivo.flush()
        os.link(arquivo.name, caminho)
    return {"bytes": len(dados), "sha256": hashlib.sha256(dados).hexdigest()}


def ler_detalhe(api, args):
    uid = args.uids[0]
    inicio = api.por_uids(args.pasta, args.uids).get(uid)
    if inicio is None:
        raise Falha("uid_nao_encontrado")
    rota = api.rota_pasta(args.pasta) + f"/{uid}" + DETALHES[args.operacao]
    midia = None
    if args.operacao == "ler-fonte":
        midia = "message/rfc822"
    if args.operacao == "baixar-anexo":
        if args.anexo not in projetar(inicio)["anexos"]:
            raise Falha("anexo_fora_do_alvo")
        rota += quote(args.anexo, safe="")
        midia = "application/octet-stream"
    dados = api.requisitar("GET", rota, midia=midia)[1]
    fim = api.por_uids(args.pasta, args.uids).get(uid)
    if fim is None or flags(inicio) != flags(fim) or inicio.get("messageId") != fim.get("messageId"):
        raise Falha("efeito_incidental_ou_mensagem_divergente")
    if args.operacao == "consultar-mensagem":
        detalhe = objeto(dados.get("data"))
        if (detalhe.get("uid") != uid or detalhe.get("path") != args.pasta
                or detalhe.get("messageId") != inicio.get("messageId")):
            raise Falha("mensagem_fora_do_alvo")
        return projetar(detalhe)
    if args.operacao == "ler-texto":
        texto = objeto(dados.get("data")).get("text")
        if not isinstance(texto, str):
            raise Falha("texto_indisponivel")
        dados = texto.encode()
    return {"uid": uid, **guardar_arquivo(args.saida, dados, api.chave)}


def marcar(api, args, antes):
    corpo = {campo: valores for campo, valores in
             (("addFlags", args.adicionar), ("removeFlags", args.remover)) if valores}
    rota = api.rota_pasta(args.pasta)
    if args.operacao == "marcar-mensagem":
        status, resposta = api.requisitar("PATCH", rota + f"/{args.uids[0]}", corpo)
        item = objeto(resposta.get("data"))
        if item.get("uid") != args.uids[0] or item.get("path") != args.pasta:
            raise Falha("resposta_de_escrita_divergente", http=status)
        sucesso, falhas = args.uids, []
    else:
        status, resposta = api.requisitar("POST", rota + "/flags",
                                         {**corpo, "uids": args.uids}, aceitos=(200, 207))
        lote = objeto(resposta.get("data"))
        sucesso = lista(lote.get("successful"))
        falhas = [objeto(item).get("uid") for item in lista(lote.get("failed"))]
        todos = sucesso + falhas
        if (not all(map(uid_valido, todos)) or sorted(todos) != sorted(args.uids)
                or bool(falhas) != (status == 207)):
            raise Falha("resposta_de_escrita_divergente", http=status)
    depois = api.por_uids(args.pasta, args.uids)
    add, rem = set(args.adicionar), set(args.remover)
    reconciliacao = []
    for uid in args.uids:
        observado = depois.get(uid)
        esperado = (flags(antes[uid]) | add) - rem if uid in sucesso else flags(antes[uid])
        confere = (observado is not None and flags(observado) == esperado
                   and observado.get("messageId") == antes[uid].get("messageId"))
        reconciliacao.append({"uid": uid, "aceito": uid in sucesso, "conferido": confere})
    if falhas or not all(item["conferido"] for item in reconciliacao):
        raise Falha("conciliacao_parcial_ou_divergente", http=status, uids=reconciliacao)
    return status, reconciliacao


def chave_movimento(item):
    valor = item.get("messageId")
    if not isinstance(valor, str) or not re.fullmatch(r"<[!-~]{1,250}>", valor):
        raise Falha("message_id_indisponivel_para_movimento")
    return valor


def no_destino(api, pasta, chave):
    itens, mais = api.mensagens(pasta, MAX_PAGINAS, {"header": "Message-ID:" + chave})
    if mais:
        raise Falha("destino_inconclusivo")
    return [uid for uid, item in itens.items() if item.get("messageId") == chave]


def mover(api, args, antes):
    chaves = {uid: chave_movimento(item) for uid, item in antes.items()}
    if len(set(chaves.values())) != len(chaves) or any(
        no_destino(api, args.destino, chave) for chave in chaves.values()
    ):
        raise Falha("mensagem_ambigua_no_movimento")
    rota = api.rota_pasta(args.pasta)
    corpo = {"targetFolder": args.destino}
    if args.operacao == "mover-mensagem":
        rota += f"/{args.uids[0]}"
    else:
        corpo["uids"] = args.uids
    status, _ = api.requisitar("POST", rota + "/move", corpo, aceitos=(204,))
    origem = api.por_uids(args.pasta, args.uids)
    itens = []
    for uid, chave in chaves.items():
        candidatos = no_destino(api, args.destino, chave)
        itens.append({"uid_origem": uid,
                      "uid_destino": candidatos[0] if len(candidatos) == 1 else None,
                      "conferido": uid not in origem and len(candidatos) == 1})
    if not all(item["conferido"] for item in itens):
        raise Falha("conciliacao_parcial_ou_divergente", http=status, uids=itens)
    return status, itens


def consultar(api, args):
    api.identificar()
    if args.operacao == "identificar-caixa":
        return {"alvo": CAIXA}
    paginas = getattr(args, "paginas", MAX_PAGINAS)
    pastas, mais = api.pastas(paginas if args.operacao == "listar-pastas" else MAX_PAGINAS)
    seguras = {pasta for pasta, tipo in pastas.items() if pasta in api.atestado["pastas-leitura"]
               and (tipo is None or tipo.casefold() not in (r"\trash", r"\junk"))}
    if "INBOX" not in seguras:
        raise Falha("inbox_nao_confirmada")
    if args.operacao == "listar-pastas":
        return {"alvo": CAIXA, "mais": mais, "pastas": sorted(seguras)}
    if args.pasta not in seguras:
        raise Falha("pasta_nao_confirmada")
    alvo = CAIXA + "/" + args.pasta
    if args.operacao in ESCRITAS:
        destino = getattr(args, "destino", args.pasta)
        if destino not in seguras or pastas[args.pasta] is not None or pastas[destino] is not None:
            raise Falha("pasta_de_organizacao_nao_ordinaria", 3)
        antes = api.por_uids(args.pasta, args.uids)
        if antes.keys() != set(args.uids):
            raise Falha("uids_de_origem_nao_confirmados")
        try:
            acao = marcar if ESCRITAS[args.operacao] == "flags" else mover
            status, itens = acao(api, args, antes)
        except Falha as erro:
            erro.dados.update(alvo=alvo, reconciliar_antes_de_repetir=True)
            raise
        return {"alvo": alvo, "http": status, "guarda": "permitiu_escrita",
                "uids": itens, **({"destino": destino} if destino != args.pasta else {})}
    if args.operacao in DETALHES:
        return {"alvo": alvo, **ler_detalhe(api, args)}
    filtro = None
    if args.operacao == "buscar-mensagens":
        filtro = {campo: valor for campo, valor in (
            ("since", args.desde), ("before", args.antes), ("uid", ",".join(map(str, args.uid))),
        ) if valor}
    itens, mais = api.mensagens(args.pasta, paginas, filtro)
    if filtro and args.uid and itens.keys() - set(args.uid):
        raise Falha("mensagem_fora_do_uid_solicitado")
    return {"alvo": alvo, "mais": mais, "data": [projetar(item) for item in itens.values()]}


@contextmanager
def limitar_ambiente():
    with tempfile.TemporaryDirectory(prefix="caixa-comercial-") as home:
        # O consumidor protegido termina após uma operação. O TLS usa a
        # confiança do sistema, sem overrides ou registro de chaves TLS.
        os.environ.clear()
        os.environ.update(HOME=home, PATH=os.defpath)
        for nome in ("CONFIG", "DATA", "STATE", "CACHE", "RUNTIME"):
            caminho = Path(home) / nome.lower()
            caminho.mkdir(mode=0o700)
            variavel = f"XDG_{nome}_HOME" if nome != "RUNTIME" else "XDG_RUNTIME_DIR"
            os.environ[variavel] = str(caminho)
        yield


def consumir(args, atestado):
    chave = os.environ.get(CHAVE)
    if not chave or not re.fullmatch(r"[!-~]+", chave):
        raise Falha("credencial_ausente_ou_invalida", 3)
    with limitar_ambiente():
        dados = consultar(Mail(chave, atestado), args)
    resposta = json.dumps({"resultado": "OK", "operacao": args.operacao,
                           "versao": REVISAO, "principal": PRINCIPAL, **dados}, ensure_ascii=True)
    if chave in resposta or json.dumps(chave)[1:-1] in resposta:
        raise Falha("resposta_invalida")
    print(resposta, file=sys.stderr if dados.get("http") == 204 else sys.stdout)
    return 0


def main(argv=None, *, consumidor_protegido=False):
    argv = sys.argv[1:] if argv is None else argv
    operacao = None
    try:
        args = parametros(argv)
        operacao = args.operacao
        if not consumidor_protegido:
            guarda(operacao, "escrita" if operacao in ESCRITAS else "leitura")
        atestado = carregar_atestado(args)
        if consumidor_protegido or CHAVE in os.environ:
            return consumir(args, atestado)
        codigo = 'import runpy, sys; sys.exit(runpy.run_path(sys.argv[1])["main"](sys.argv[2:], consumidor_protegido=True))'
        retorno = subprocess.run(
            ["secret-run", CHAVE, "--", sys.executable, "-I", "-B", "-c", codigo,
             str(Path(__file__).resolve()), *argv],
            stdin=subprocess.DEVNULL, timeout=150, check=False,
        ).returncode
        if retorno in (0, 2, 3):
            return retorno
        raise Falha("injecao_indisponivel", reconciliar_antes_de_repetir=operacao in ESCRITAS)
    except Falha as erro:
        print(json.dumps({"operacao": operacao, "versao": REVISAO, **erro.dados}),
              file=sys.stderr)
        return erro.codigo
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        print(json.dumps({"operacao": operacao, "versao": REVISAO, "resultado": "FALHOU",
                          "erro": "execucao_indisponivel",
                          "reconciliar_antes_de_repetir": operacao in ESCRITAS}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
