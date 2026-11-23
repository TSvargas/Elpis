#!/usr/bin/env python3
"""Lê metadados do Resend no domínio aprovado, sem persistir conteúdo.

Uso: python3 scripts/comercial/resend.py OPERACAO [ID] [--paginas N].
O ponto de entrada tipado chama secret-run após o guarda. No principal protegido,
o consumidor recebe RESEND_API_KEY só pelo ambiente. Retome por nova leitura
do mesmo ID ou recorte, respeitando a indicação de limite.
"""

import argparse
from datetime import UTC, datetime
from email import policy
from email.errors import HeaderParseError
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import subprocess
import sys
import tempfile
import time
import tomllib

SERVICO = "resend-orison"
CHAVE = "RESEND_API_KEY"
VERSAO = "2.29.0"
VERSAO_CLI = f"resend-cli v{VERSAO}"
BINARIO = Path("/opt/orison/cli/resend/2.29.0/bin/resend")
ATESTADO = Path("/etc/orison/comercial/resend-orison.toml")
DOMINIO = "envio.orison.com.br"
REGIAO = "sa-east-1"
PRINCIPAL = "time-resend:orison"
CHAVE_ALIAS = "chave-resend:resend-orison-leitura"
MAX_SAIDA = 8 * 1024 * 1024
LIMITE = 100
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
LISTAS = {
    "listar-dominios": "domains",
    "listar-chaves": "api-keys",
    "listar-envios": "emails",
    "listar-webhooks": "webhooks",
}
EVENTOS = {
    "bounced", "canceled", "clicked", "complained", "delivered",
    "delivery_delayed", "failed", "opened", "queued", "scheduled", "sent",
    "suppressed",
}
LIMITES_HTTP = {
    "rate_limit_exceeded": "taxa_resend",
    "daily_quota_exceeded": "quota_diaria_resend",
    "monthly_quota_exceeded": "quota_mensal_resend",
}


class Falha(Exception):
    def __init__(self, erro, codigo=2, **dados):
        self.codigo = codigo
        self.dados = {"resultado": "FALHOU", "erro": erro, **dados}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Falha("entrada_vedada", 3)


def parametros(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--version", action="version", version=VERSAO)
    sub = parser.add_subparsers(dest="operacao", required=True)
    for operacao in (*LISTAS, "consultar-envio"):
        comando = sub.add_parser(operacao, allow_abbrev=False)
        comando.add_argument("--paginas", type=int, default=3, choices=range(1, 11))
        if operacao == "consultar-envio":
            comando.add_argument("id")
    args = parser.parse_args(argv)
    if args.operacao == "consultar-envio" and not UUID.fullmatch(args.id):
        raise Falha("id_invalido", 3)
    return args


def guarda(operacao):
    base = ["escrita-externa"]
    ambiente = {nome: os.environ[nome] for nome in
                ("PATH", "HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME") if nome in os.environ}
    opcoes = {"stdin": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
              "timeout": 10, "check": False, "env": ambiente}
    try:
        nivel = subprocess.run([*base, "nivel", SERVICO, operacao],
                               stdout=subprocess.PIPE, **opcoes)
        if nivel.returncode or nivel.stdout.strip() != b"leitura":
            raise Falha("guarda_recusou", 3)
        decisao = subprocess.run([*base, "guarda", SERVICO, operacao],
                                 stdout=subprocess.DEVNULL, **opcoes)
        if decisao.returncode:
            raise Falha("guarda_recusou", 3)
    except (OSError, subprocess.TimeoutExpired):
        raise Falha("guarda_indisponivel", 3) from None


def carregar_atestado(operacao):
    try:
        with ATESTADO.open("rb") as arquivo:
            dados = tomllib.load(arquivo)
        if (set(dados) != {"runtime", "estado", "dominio-id", "chave-id", "cli-sha256"}
                or dados["runtime"] != "claude"
                or dados["estado"] not in ("VALIDACAO", "DENTRO")
                or (dados["estado"] == "VALIDACAO" and operacao not in LISTAS)
                or not all(UUID.fullmatch(dados[campo]) for campo in ("dominio-id", "chave-id"))
                or not re.fullmatch(r"[0-9a-f]{64}", dados["cli-sha256"])):
            raise ValueError
        return dados
    except (OSError, ValueError, TypeError, KeyError):
        raise Falha("binding_pendente_ou_atestado_invalido", 3) from None


def executar_cli(argumentos, ambiente):
    """Limita ambos os canais da CLI sem persistir respostas em disco."""
    prazo = time.monotonic() + 15
    with subprocess.Popen(
        [str(BINARIO), *argumentos], stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ambiente["HOME"], env=ambiente,
    ) as processo, selectors.DefaultSelector() as seletor:
        canais = {processo.stdout: bytearray(), processo.stderr: bytearray()}
        for canal in canais:
            seletor.register(canal, selectors.EVENT_READ)
        try:
            while seletor.get_map():
                eventos = seletor.select(max(0, prazo - time.monotonic()))
                if not eventos:
                    raise Falha("cli_timeout")
                for evento, _ in eventos:
                    canal = evento.fileobj
                    dados = os.read(canal.fileno(), 65536)
                    if dados:
                        canais[canal].extend(dados)
                        if len(canais[canal]) > MAX_SAIDA:
                            raise Falha("saida_cli_excedida")
                    else:
                        seletor.unregister(canal)
            codigo = processo.wait(timeout=max(0, prazo - time.monotonic()))
        except subprocess.TimeoutExpired:
            raise Falha("cli_timeout") from None
        finally:
            if processo.poll() is None:
                processo.kill()
        return codigo, canais[processo.stdout], canais[processo.stderr]


def conferir_cli(atestado):
    try:
        if BINARIO.resolve(strict=True) != BINARIO or not BINARIO.is_file():
            raise OSError
        with BINARIO.open("rb") as arquivo:
            if hashlib.file_digest(arquivo, "sha256").hexdigest() != atestado["cli-sha256"]:
                raise Falha("binario_divergente", 3)
    except OSError:
        raise Falha("binario_fixado_indisponivel", 3) from None


def objeto(valor):
    if not isinstance(valor, dict):
        raise Falha("resposta_cli_invalida")
    return valor


def instante(valor):
    if not isinstance(valor, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}:[0-9]{2}"
        r"(?:\.[0-9]{1,9})?(?:Z|[+-][0-9]{2}(?::?[0-9]{2})?)", valor,
    ):
        raise Falha("horario_invalido")
    try:
        return datetime.fromisoformat(valor).isoformat()
    except ValueError:
        raise Falha("horario_invalido") from None


def identificador(item):
    valor = objeto(item).get("id")
    if not isinstance(valor, str) or not UUID.fullmatch(valor):
        raise Falha("id_de_resposta_invalido")
    return valor


def comando(argumentos, ambiente):
    codigo, saida, erros = executar_cli([*argumentos, "--json"], ambiente)
    if codigo:
        try:
            erro = objeto(objeto(json.loads(erros)).get("error"))
            status = erro.get("statusCode")
        except (Falha, ValueError, UnicodeError, RecursionError):
            status = None
        if status == 429:
            nome = erro.get("code")
            try:
                corpo = json.loads(erro.get("body", ""))
                if isinstance(corpo, dict):
                    nome = corpo.get("name", nome)
            except (TypeError, ValueError, RecursionError):
                pass
            limite = LIMITES_HTTP.get(nome) if isinstance(nome, str) else None
            raise Falha(limite or "limite_resend", http=429)
        if type(status) is int and 400 <= status <= 599:
            raise Falha("http_falhou", http=status)
        raise Falha("cli_falhou")
    try:
        return objeto(json.loads(saida))
    except (ValueError, UnicodeError, RecursionError):
        raise Falha("resposta_cli_invalida") from None


def listar(grupo, ambiente, paginas):
    itens, vistos, cursor = [], set(), []
    for _ in range(paginas):
        resposta = comando([grupo, "list", "--limit", str(LIMITE), *cursor], ambiente)
        lote, mais = resposta.get("data"), resposta.get("has_more")
        if (not isinstance(lote, list) or len(lote) > LIMITE
                or type(mais) is not bool or (mais and not lote)):
            raise Falha("paginacao_invalida")
        for item in lote:
            atual = identificador(item)
            if atual in vistos:
                raise Falha("cursor_ou_id_duplicado")
            vistos.add(atual)
            itens.append(item)
        if not mais:
            break
        cursor = ["--after", atual]
    return itens, mais


def vincular_principal(ambiente, atestado, paginas):
    dominios, _ = listar("domains", ambiente, paginas)
    alvos = [item for item in dominios if item.get("name") == DOMINIO]
    if (len(alvos) != 1 or alvos[0]["id"] != atestado["dominio-id"]
            or alvos[0].get("region") != REGIAO or alvos[0].get("status") != "verified"):
        raise Falha("dominio_atestado_nao_confirmado")
    chaves, _ = listar("api-keys", ambiente, paginas)
    if not any(item["id"] == atestado["chave-id"] for item in chaves):
        raise Falha("chave_atestada_nao_confirmada")


def no_dominio(item):
    remetente = item.get("from")
    if not isinstance(remetente, str) or any(c in remetente for c in "\r\n"):
        return False
    try:
        # O Resend admite tanto endereço puro como "Nome <endereço>".
        campo = policy.default.header_factory("From", remetente)
        return (not campo.defects and len(campo.addresses) == 1
                and campo.addresses[0].domain.casefold() == DOMINIO)
    except (ValueError, IndexError, HeaderParseError):
        return False


def projetar_envio(item):
    evento = item.get("last_event")
    if "last_event" not in item or (evento is not None and (
        not isinstance(evento, str) or evento not in EVENTOS
    )):
        raise Falha("estado_de_envio_invalido")
    return {"id": identificador(item), "last_event": evento,
            "created_at": instante(item.get("created_at"))}


def consultar(args, ambiente, atestado, observado):
    vinculacao = {"principal": PRINCIPAL, "alvo": DOMINIO}
    vincular_principal(ambiente, atestado, args.paginas)
    if args.operacao == "listar-dominios":
        return {**vinculacao, "regiao": REGIAO, "status": "verified"}
    if args.operacao == "listar-chaves":
        return {**vinculacao, "alvo": CHAVE_ALIAS}
    if args.operacao == "consultar-envio":
        envio = comando(["emails", "get", args.id], ambiente)
        if identificador(envio) != args.id or not no_dominio(envio):
            raise Falha("envio_fora_do_alvo")
        return {**vinculacao, "observed_at": observado, **projetar_envio(envio)}
    itens, mais = listar(LISTAS[args.operacao], ambiente, args.paginas)
    if args.operacao == "listar-envios":
        return {**vinculacao, "observed_at": observado, "mais": mais,
                "data": [projetar_envio(item) for item in itens if no_dominio(item)]}
    return {"principal": PRINCIPAL, "alvo": PRINCIPAL, "mais": mais,
            "data": [{"id": item["id"], "created_at": instante(item.get("created_at"))}
                     for item in itens]}


def consumir(args, atestado):
    chave = os.environ.get(CHAVE)
    if not chave or not re.fullmatch(r"[!-~]+", chave):
        raise Falha("credencial_ausente_ou_invalida", 3)
    conferir_cli(atestado)
    with tempfile.TemporaryDirectory(prefix="resend-orison-") as home:
        ambiente = {"HOME": home, "PATH": os.defpath, "CI": "1",
                    "RESEND_TELEMETRY_DISABLED": "1", "RESEND_NO_UPDATE_NOTIFIER": "1"}
        for nome in ("CONFIG", "DATA", "STATE", "CACHE", "RUNTIME"):
            caminho = Path(home) / nome.lower()
            caminho.mkdir(mode=0o700)
            ambiente[f"XDG_{nome}_HOME" if nome != "RUNTIME" else "XDG_RUNTIME_DIR"] = str(caminho)
        codigo, saida, _ = executar_cli(["--version"], ambiente)
        if codigo or saida.strip() != VERSAO_CLI.encode():
            raise Falha("versao_cli_divergente", 3)
        ambiente[CHAVE] = chave
        dados = consultar(args, ambiente, atestado, datetime.now(UTC).isoformat())
    resposta = json.dumps({"resultado": "OK", "operacao": args.operacao,
                           "versao": VERSAO, **dados}, ensure_ascii=True)
    if chave in resposta or json.dumps(chave)[1:-1] in resposta:
        raise Falha("resposta_cli_invalida")
    print(resposta)
    return 0


def main(argv=None, *, consumidor_protegido=False):
    argv = sys.argv[1:] if argv is None else argv
    operacao = None
    try:
        args = parametros(argv)
        operacao = args.operacao
        if not consumidor_protegido:
            guarda(operacao)
        atestado = carregar_atestado(operacao)
        if consumidor_protegido or CHAVE in os.environ:
            return consumir(args, atestado)
        conferir_cli(atestado)
        codigo = 'import runpy, sys; sys.exit(runpy.run_path(sys.argv[1])["main"](sys.argv[2:], consumidor_protegido=True))'
        retorno = subprocess.run(
            ["secret-run", CHAVE, "--", sys.executable, "-I", "-B", "-c", codigo,
             str(Path(__file__).resolve()), *argv],
            stdin=subprocess.DEVNULL, check=False, timeout=510,
        ).returncode
        if retorno in (0, 2, 3):
            return retorno
        raise Falha("injecao_indisponivel")
    except Falha as erro:
        print(json.dumps({"operacao": operacao, "versao": VERSAO, **erro.dados}),
              file=sys.stderr)
        return erro.codigo
    except (OSError, subprocess.TimeoutExpired):
        print(json.dumps({"operacao": operacao, "versao": VERSAO,
                          "resultado": "FALHOU", "erro": "execucao_indisponivel"}),
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
