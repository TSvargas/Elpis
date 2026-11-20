#!/usr/bin/env python3
"""Localiza uma conta B2B pela Places API (New), com máscaras e SKUs fixos.

Lê a chave apenas no processo. Persiste somente contagens por SKU/mês e reserva
antes de enviar. Uma tentativa incerta continua contada. Concilie o consumo
antes de repetir. Conteúdo retornado é transitório, salvo o ID confirmado,
cuja escrita segue a task registrar-crm.
"""

import argparse
from contextlib import closing, contextmanager
from datetime import datetime
import fcntl
import http.client
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from zoneinfo import ZoneInfo


HOST = "places.googleapis.com"
FUSO_FATURAMENTO = ZoneInfo("America/Los_Angeles")
CAMPOS = {
    "ids": ("id",),
    "pro": ("id", "displayName", "businessStatus", "googleMapsUri"),
    "enterprise": ("id", "nationalPhoneNumber", "websiteUri"),
}
SKUS = {
    ("buscar", "ids"): ("635D-A9DD-C520", None),
    ("buscar", "pro"): ("4FDA-34B1-A910", 5000),
    ("buscar", "enterprise"): ("E967-44BC-B44D", 1000),
    ("detalhar", "ids"): ("5C36-E272-E88F", None),
    ("detalhar", "pro"): ("4ED6-464A-2AFC", 5000),
    ("detalhar", "enterprise"): ("2D9A-3DE0-3766", 1000),
}
SKU_IDS = {sku for sku, _ in SKUS.values()}
PLACE_ID = re.compile(r"[A-Za-z0-9_-]+")
BANCO = "uso.sqlite"


class Falha(Exception):
    def __init__(self, codigo, **detalhes):
        self.recibo = {"resultado": "FALHOU", "erro": codigo, **detalhes}


def estado_padrao():
    diretorio = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "orison/places"
    diretorio = diretorio.resolve()
    if diretorio.is_relative_to(Path(__file__).resolve().parents[2]):
        raise Falha("diretorio_de_estado_dentro_da_elpis")
    return diretorio


def mes_faturamento(agora):
    return agora.astimezone(FUSO_FATURAMENTO).strftime("%Y-%m")


@contextmanager
def contador(diretorio, *, criar=False):
    if criar:
        diretorio.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(diretorio, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        caminho = diretorio / BANCO
        novo = criar and not caminho.exists()
        modo = "rwc" if novo else "rw" if criar else "ro"
        uri = caminho.absolute().as_uri() + "?mode=" + modo
        with closing(sqlite3.connect(uri, uri=True)) as conexao, conexao:
            if novo:
                conexao.execute("BEGIN IMMEDIATE")
                conexao.execute("""CREATE TABLE consumo (
                    mes TEXT, sku TEXT, tentativas INTEGER NOT NULL CHECK (tentativas > 0),
                    PRIMARY KEY (mes, sku)
                ) STRICT, WITHOUT ROWID""")
                conexao.commit()
            if conexao.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                raise Falha("contador_indisponivel")
            yield conexao
    except sqlite3.Error:
        raise Falha("contador_indisponivel") from None
    finally:
        os.close(fd)


def reservar(diretorio, operacao, perfil, uso_externo, agora=None):
    sku, franquia = SKUS[operacao, perfil]
    if franquia is not None and uso_externo is None:
        raise Falha("uso_agregado_nao_delimitado", sku=sku)
    with contador(diretorio, criar=True) as conexao:
        mes = mes_faturamento(agora or datetime.now(FUSO_FATURAMENTO))
        linha = conexao.execute("SELECT tentativas FROM consumo WHERE mes = ? AND sku = ?", (mes, sku)).fetchone()
        proxima = (linha[0] if linha else 0) + 1
        if franquia is not None and proxima + uso_externo > franquia * 9 // 10:
            raise Falha("teto_mensal_atingido", sku=sku, mes=mes)
        conexao.execute("""INSERT INTO consumo VALUES (?, ?, ?)
            ON CONFLICT (mes, sku) DO UPDATE SET tentativas = excluded.tentativas""", (mes, sku, proxima))


def uso(diretorio):
    mes = mes_faturamento(datetime.now(FUSO_FATURAMENTO))
    if not (diretorio / BANCO).exists():
        return {"mes": mes, "tentativas_por_sku": {}}
    with contador(diretorio) as conexao:
        linhas = conexao.execute("SELECT sku, tentativas FROM consumo WHERE mes = ?", (mes,))
        contagens = dict(linhas)
        if contagens.keys() - SKU_IDS:
            raise Falha("contador_indisponivel")
    return {"mes": mes, "tentativas_por_sku": contagens}


def mascara(operacao, campos):
    prefixo = "places." if operacao == "buscar" else ""
    return ",".join(prefixo + campo for campo in campos)


def projetar(lugar, campos, chave):
    if not isinstance(lugar, dict) or not isinstance(lugar.get("id"), str) or not PLACE_ID.fullmatch(lugar["id"]):
        raise Falha("resposta_places_invalida")
    resultado = {}
    for campo in campos:
        if campo not in lugar:
            continue
        valor = lugar[campo]
        if campo == "displayName":
            if not isinstance(valor, dict):
                raise Falha("resposta_places_invalida")
            valor = {k: valor[k] for k in ("text", "languageCode") if k in valor}
            valores = valor.values()
        else:
            valores = (valor,)
        if any(not isinstance(texto, str) or chave in texto for texto in valores):
            raise Falha("resposta_places_invalida")
        resultado[campo] = valor
    return resultado


def consultar(args, diretorio, chave, conectar=http.client.HTTPSConnection):
    if not chave or not re.fullmatch(r"[A-Za-z0-9_-]+", chave):
        raise Falha("credencial_ausente_ou_invalida")
    operacao = args.operacao
    campos = CAMPOS[args.perfil]
    cabecalhos = {"X-Goog-Api-Key": chave, "X-Goog-FieldMask": mascara(operacao, campos)}
    if operacao == "buscar":
        metodo, caminho = "POST", "/v1/places:searchText"
        cabecalhos["Content-Type"] = "application/json"
        corpo = json.dumps({"textQuery": args.texto, "regionCode": "BR", "languageCode": "pt-BR", "pageSize": 10})
    else:
        metodo, caminho = "GET", f"/v1/places/{args.place_id}?languageCode=pt-BR&regionCode=BR"
        corpo = None
    reservar(diretorio, operacao, args.perfil, args.uso_externo_maximo)
    with closing(conectar(HOST, timeout=20)) as conexao:
        try:
            conexao.request(metodo, caminho, body=corpo, headers=cabecalhos)
            with conexao.getresponse() as resposta:
                if resposta.status != 200:
                    raise Falha("places_http_falhou", http=resposta.status)
                bruto = resposta.read(256 * 1024 + 1)
        except (OSError, http.client.HTTPException):
            raise Falha("places_rede_falhou") from None
    if len(bruto) > 256 * 1024:
        raise Falha("resposta_places_invalida")
    try:
        dados = json.loads(bruto)
    except (ValueError, UnicodeError):
        raise Falha("resposta_places_invalida") from None
    if not isinstance(dados, dict) or "error" in dados:
        raise Falha("resposta_places_invalida")
    if operacao == "buscar":
        lugares = dados.get("places", [])
        if not isinstance(lugares, list) or len(lugares) > 10:
            raise Falha("resposta_places_invalida")
        return {"places": [projetar(lugar, campos, chave) for lugar in lugares]}
    return projetar(dados, campos, chave)


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, allow_abbrev=False, **kwargs)

    def error(self, _message):
        raise Falha("argumentos_invalidos")


def argumentos(argv):
    parser = Parser(description=__doc__)
    sub = parser.add_subparsers(dest="operacao", required=True)
    busca = sub.add_parser("buscar", help="uma busca de conta identificada")
    busca.add_argument("texto", type=str.strip)
    detalhe = sub.add_parser("detalhar", help="detalhes de um Place ID")
    detalhe.add_argument("place_id")
    sub.add_parser("uso", help="tentativas locais por SKU no mês de faturamento")
    for comando in (busca, detalhe):
        comando.add_argument("--perfil", choices=CAMPOS, default="ids")
        comando.add_argument("--uso-externo-maximo", type=int, help="limite de uso mensal fora deste contador para o SKU")
        comando.add_argument("--referencia-concessao", type=str.strip, help="registro da concessão por uso de Enterprise")
    args = parser.parse_args(argv)
    if args.operacao == "uso":
        return args
    if args.perfil == "enterprise" and not args.referencia_concessao:
        raise Falha("concessao_enterprise_ausente")
    if args.uso_externo_maximo is not None and args.uso_externo_maximo < 0:
        raise Falha("uso_externo_invalido")
    if args.operacao == "buscar" and (not args.texto or len(args.texto) > 500 or not args.texto.isprintable()):
        raise Falha("texto_invalido")
    if args.operacao == "detalhar" and not PLACE_ID.fullmatch(args.place_id):
        raise Falha("place_id_invalido")
    return args


def main(argv=None):
    try:
        args = argumentos(argv)
        diretorio = estado_padrao()
        if args.operacao == "uso":
            resultado = uso(diretorio)
        else:
            resultado = consultar(args, diretorio, os.environ.get("GOOGLE_MAPS_API_KEY"))
    except Falha as erro:
        print(json.dumps(erro.recibo, ensure_ascii=False), file=sys.stderr)
        return 1
    except OSError:
        print(json.dumps(Falha("estado_local_indisponivel").recibo), file=sys.stderr)
        return 1
    print(json.dumps(resultado, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(main())
