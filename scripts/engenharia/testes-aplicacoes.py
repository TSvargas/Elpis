#!/usr/bin/env python3
"""Lê metadados TestSprite do workspace e projeto sintético atestados.

V1, efeito read: três operações GET fechadas, sem proxy, redirect ou retry.
Guarda e atestado antecedem secret-run TESTSPRITE_API_KEY. A construção não
instala consumidor protegido nem ativa o binding testsprite-orison.
"""

import argparse
from contextlib import closing
import http.client
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tomllib
from urllib.parse import urlencode

SERVICO = "testsprite-orison"
VERSAO = "v1"
HOST = "api.testsprite.com"
CHAVE = "TESTSPRITE_API_KEY"
ITEM = "TestSprite Orison — leitura de testes"
ATESTADO = Path("/etc/orison/engenharia/testsprite-orison.toml")
MAX_ATESTADO = 4096
MAX_RESPOSTA = 64 * 1024
MAX_PAGINAS = 10
TAMANHO_PAGINA = 100
TIMEOUT = 15
ESCOPOS = frozenset(("read:me", "read:projects", "read:tests"))
OPERACOES = ("identificar-workspace", "listar-projetos", "listar-testes")


class Falha(Exception):
    def __init__(self, erro, codigo=2, **dados):
        self.codigo = codigo
        self.dados = {"resultado": "PENDENTE", "erro": erro, **dados}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Falha("entrada_vedada", 3)


def parametros(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--version", action="version", version=VERSAO)
    parser.add_argument("operacao", choices=OPERACOES)
    return parser.parse_args(argv)


def guarda(operacao):
    if operacao not in OPERACOES:
        raise Falha("entrada_vedada", 3)
    esperado = "reservado" if operacao == "identificar-workspace" else "leitura"
    ambiente = {nome: os.environ[nome] for nome in
                ("PATH", "HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME") if nome in os.environ}
    opcoes = dict(stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                  timeout=10, check=False, env=ambiente)
    try:
        nivel = subprocess.run(["escrita-externa", "nivel", SERVICO, operacao],
                               stdout=subprocess.PIPE, **opcoes)
        if nivel.returncode or nivel.stdout.strip() != esperado.encode():
            raise Falha("guarda_recusou", 3)
        decisao = subprocess.run(["escrita-externa", "guarda", SERVICO, operacao],
                                 stdout=subprocess.DEVNULL, **opcoes)
        if decisao.returncode:
            raise Falha("guarda_recusou", 3)
    except (OSError, subprocess.TimeoutExpired):
        raise Falha("guarda_indisponivel", 3) from None


def identificador(valor):
    return isinstance(valor, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", valor)


def validar_atestado(dados):
    fixos = {"binding": SERVICO, "runtime": "claude", "item": ITEM, "host": HOST}
    campos = {"estado", "principal", "key_id", "user_id", "org_id", "project_id"}
    if (not isinstance(dados, dict) or set(dados) != set(fixos) | campos
            or any(dados[k] != v for k, v in fixos.items())
            or dados["estado"] not in ("VALIDACAO", "DENTRO")
            or any(not identificador(dados[k]) for k in
                   ("key_id", "user_id", "org_id", "project_id"))
            or dados["principal"] != "workspace-key:" + dados["key_id"]):
        raise Falha("binding_pendente_ou_atestado_invalido", 3)
    return dados


def carregar_atestado():
    try:
        for pai in ATESTADO.parents:
            info = pai.lstat()
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
                raise ValueError
        fd = os.open(ATESTADO, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as arquivo:
            info = os.fstat(arquivo.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0
                    or info.st_mode & 0o022 or info.st_size > MAX_ATESTADO):
                raise ValueError
            bruto = arquivo.read(MAX_ATESTADO + 1)
        if len(bruto) > MAX_ATESTADO:
            raise ValueError
        return validar_atestado(tomllib.loads(bruto.decode("utf-8")))
    except (OSError, ValueError, TypeError, UnicodeError):
        raise Falha("binding_pendente_ou_atestado_invalido", 3) from None


def objeto_unico(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError
        objeto[chave] = valor
    return objeto


def ler_json(resposta):
    tamanho = resposta.getheader("Content-Length")
    if tamanho is not None:
        if not re.fullmatch(r"[0-9]{1,10}", tamanho):
            raise Falha("resposta_invalida")
        if int(tamanho) > MAX_RESPOSTA:
            raise Falha("resposta_acima_do_limite")
    bruto = resposta.read(MAX_RESPOSTA + 1)
    if len(bruto) > MAX_RESPOSTA:
        raise Falha("resposta_acima_do_limite")
    try:
        dados = json.loads(bruto, object_pairs_hook=objeto_unico,
                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
        if not isinstance(dados, dict):
            raise ValueError
        return dados
    except (ValueError, UnicodeError, RecursionError):
        raise Falha("resposta_invalida") from None


def requisitar(chave, operacao, atestado, cursor, conectar):
    # Os únicos seletores vêm do atestado; cursor só é usado como query codificada.
    if operacao == "identificar-workspace":
        caminho = "/api/cli/v1/me"
    else:
        query = {"pageSize": TAMANHO_PAGINA}
        if operacao == "listar-testes":
            query["projectId"] = atestado["project_id"]
        if cursor is not None:
            query["cursor"] = cursor
        recurso = "projects" if operacao == "listar-projetos" else "tests"
        caminho = "/api/cli/v1/" + recurso + "?" + urlencode(query)
    try:
        # HTTPSConnection usa TLS padrão; não usa proxy e não segue Location.
        with closing(conectar(HOST, port=443, timeout=TIMEOUT)) as conexao:
            conexao.request("GET", caminho, headers={"x-api-key": chave,
                                                     "Accept": "application/json"})
            with conexao.getresponse() as resposta:
                status = resposta.status
                if 300 <= status < 400:
                    raise Falha("redirecionamento_recusado", http=status)
                if status == 429:
                    retry = resposta.getheader("Retry-After")
                    if retry is not None and (len(retry) > 128 or not retry.isprintable()):
                        retry = None
                    raise Falha("limite_api", http=status, retry_after=retry)
                erros = {401: "credencial_recusada", 403: "permissao_insuficiente",
                         404: "recurso_nao_encontrado"}
                if status != 200:
                    raise Falha(erros.get(status, "http_falhou"), http=status)
                return ler_json(resposta)
    except TimeoutError:
        raise Falha("timeout") from None
    except (OSError, http.client.HTTPException, ValueError):
        raise Falha("transporte_indisponivel") from None


def projetar_identidade(dados, atestado):
    org = dados.get("org")
    if (not isinstance(org, dict) or not identificador(org.get("id"))
            or any(not identificador(dados.get(k)) for k in ("keyId", "userId"))
            or not isinstance(dados.get("scopes"), list)
            or any(not isinstance(s, str) for s in dados["scopes"])):
        raise Falha("identidade_inconclusiva")
    if (org["id"] != atestado["org_id"] or dados["keyId"] != atestado["key_id"]
            or dados["userId"] != atestado["user_id"]):
        raise Falha("identidade_divergente", 3)
    if set(dados["scopes"]) != ESCOPOS:
        raise Falha("escopos_divergentes", 3)
    return {"userId": dados["userId"], "keyId": dados["keyId"],
            "orgId": org["id"], "scopes": sorted(ESCOPOS)}


def consultar(chave, operacao, atestado, *, conectar=None):
    if operacao not in OPERACOES:
        raise Falha("entrada_vedada", 3)
    atestado = validar_atestado(atestado)
    conectar = conectar or http.client.HTTPSConnection
    if operacao == "identificar-workspace":
        return projetar_identidade(requisitar(chave, operacao, atestado, None, conectar), atestado)
    cursor = None
    vistos = set()
    itens = {}
    for _ in range(MAX_PAGINAS):
        dados = requisitar(chave, operacao, atestado, cursor, conectar)
        pagina = dados.get("items")
        proximo = dados.get("nextToken")
        if (not isinstance(pagina, list) or len(pagina) > TAMANHO_PAGINA
                or (proximo is not None and (not isinstance(proximo, str)
                    or not proximo or len(proximo) > 2048 or not proximo.isprintable()))):
            raise Falha("resposta_invalida")
        for item in pagina:
            if not isinstance(item, dict) or not identificador(item.get("id")):
                raise Falha("resposta_invalida")
            if operacao == "listar-projetos":
                if item["id"] != atestado["project_id"]:
                    continue  # Não expõe outros projetos visíveis à chave.
                if item.get("orgId") is None:
                    raise Falha("alvo_inconclusivo")
                if item["orgId"] != atestado["org_id"]:
                    raise Falha("alvo_divergente", 3)
                projetado = {"id": item["id"], "orgId": item["orgId"]}
            else:
                if item.get("projectId") is None:
                    raise Falha("alvo_inconclusivo")
                if item["projectId"] != atestado["project_id"]:
                    raise Falha("alvo_divergente", 3)
                projetado = {"id": item["id"], "projectId": item["projectId"]}
            if item["id"] in itens:
                raise Falha("paginacao_inconclusiva")
            itens[item["id"]] = projetado
        if proximo is None:
            if not itens:
                # Filtro enviado e lista vazia não comprovam vínculo observado.
                raise Falha("alvo_inconclusivo")
            return {"items": list(itens.values()), "completo": True}
        if proximo in vistos:
            raise Falha("paginacao_inconclusiva")
        vistos.add(proximo)
        cursor = proximo
    raise Falha("limite_de_paginas")


def serializar_sem_eco(dados, chave):
    texto = json.dumps(dados, ensure_ascii=True)
    # Barreira de saída: não valida o valor da chave e não o registra.
    if chave in texto or json.dumps(chave)[1:-1] in texto:
        raise Falha("resposta_invalida")
    return texto


def consumir(operacao, atestado):
    chave = os.environ.pop(CHAVE, None)
    if not chave:
        raise Falha("credencial_ausente", 3)
    # Remove overrides de proxy, CA, TLS keylog e seletores antes de abrir TLS.
    os.environ.clear()
    try:
        dados = consultar(chave, operacao, atestado)
    except Falha as erro:
        serializar_sem_eco(erro.dados, chave)
        raise
    print(serializar_sem_eco({"resultado": "OK", "binding": SERVICO, "versao": VERSAO,
                             "operacao": operacao, "http": 200, "dados": dados}, chave))
    return 0


def main(argv=None, *, consumidor_protegido=False):
    operacao = None
    try:
        args = parametros(sys.argv[1:] if argv is None else argv)
        operacao = args.operacao
        if not consumidor_protegido:
            guarda(operacao)
        atestado = carregar_atestado()
        if consumidor_protegido:
            return consumir(operacao, atestado)
        codigo = ('import runpy, sys; sys.exit(runpy.run_path(sys.argv[1])'
                  '["main"](sys.argv[2:], consumidor_protegido=True))')
        retorno = subprocess.run(
            ["secret-run", CHAVE, "--", sys.executable, "-I", "-B", "-c", codigo,
             str(Path(__file__).resolve()), operacao],
            stdin=subprocess.DEVNULL, timeout=180, check=False).returncode
        if retorno in (0, 2, 3):
            return retorno
        raise Falha("injecao_indisponivel", 3)
    except Falha as erro:
        dados, codigo = erro.dados, erro.codigo
    except (OSError, subprocess.TimeoutExpired):
        dados = {"resultado": "PENDENTE", "erro": "execucao_indisponivel"}
        codigo = 2
    print(json.dumps({"binding": SERVICO, "versao": VERSAO,
                      "operacao": operacao, **dados}), file=sys.stderr)
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
