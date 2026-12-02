#!/usr/bin/env python3
"""Consulta somente o projeto Supabase próprio identificado no atestado protegido.

Efeito read: um GET HTTPS em api.supabase.com, sem proxy, redireção ou retry.
Uso: python3 scripts/engenharia/supabase-deployment.py consultar-projeto.
O guarda e o atestado antecedem secret-run SUPABASE_ORISON_READ_PAT. Falhas
devolvem pendência tipada; nenhuma escrita ou retomada automática tem rota.
Binding, instalação do consumidor e atestado permanecem PENDENTES até ativar.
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

SERVICO = "supabase-deployment"
VERSAO = "v1"
HOST = "api.supabase.com"
CHAVE = "SUPABASE_ORISON_READ_PAT"
PRINCIPAL = "pat:supabase-orison-leitura"
ITEM = "supabase-orison-leitura"
ALVO = "projeto-supabase:orison"
# Caminho proposto para credenciar; não há atestado instalado nesta construção.
ATESTADO = Path("/etc/orison/supabase-deployment.toml")
MAX_ATESTADO = 4096
MAX_RESPOSTA = 64 * 1024
TIMEOUT = 15
OPERACAO = "consultar-projeto"
CAMPOS = ("ref", "organization_slug", "name", "region", "status")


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
    parser.add_argument("operacao", choices=(OPERACAO,))
    return parser.parse_args(argv)


def guarda(operacao):
    if operacao != OPERACAO:
        raise Falha("entrada_vedada", 3)
    ambiente = {nome: os.environ[nome] for nome in
                ("PATH", "HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME") if nome in os.environ}
    opcoes = dict(stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                  timeout=10, check=False, env=ambiente)
    try:
        nivel = subprocess.run(
            ["escrita-externa", "nivel", SERVICO, operacao],
            stdout=subprocess.PIPE, **opcoes)
        if nivel.returncode or nivel.stdout.strip() != b"leitura":
            raise Falha("guarda_recusou", 3)
        decisao = subprocess.run(
            ["escrita-externa", "guarda", SERVICO, operacao],
            stdout=subprocess.DEVNULL, **opcoes)
        if decisao.returncode:
            raise Falha("guarda_recusou", 3)
    except (OSError, subprocess.TimeoutExpired):
        raise Falha("guarda_indisponivel", 3) from None


def validar_atestado(dados):
    fixos = {"binding": SERVICO, "runtime": "claude", "principal": PRINCIPAL,
             "item": ITEM, "alvo": ALVO}
    if (not isinstance(dados, dict)
            or set(dados) != set(fixos) | {"estado", "ref", "organization_slug"}
            or any(dados[k] != v for k, v in fixos.items())
            or dados["estado"] not in ("VALIDACAO", "DENTRO")
            or not isinstance(dados["ref"], str)
            or not re.fullmatch(r"[a-z]{20}", dados["ref"])
            or not isinstance(dados["organization_slug"], str)
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", dados["organization_slug"])):
        raise Falha("binding_pendente_ou_atestado_invalido", 3)
    return dados


def carregar_atestado():
    try:
        # O agente não pode substituir arquivo, pais ou destino por symlink.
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


def projetar(bruto, atestado):
    try:
        dados = json.loads(bruto, object_pairs_hook=objeto_unico)
        if not isinstance(dados, dict):
            raise ValueError
        if any(not isinstance(dados.get(k), str) or not dados[k]
               or len(dados[k]) > 256 or not dados[k].isprintable() for k in CAMPOS):
            raise ValueError
    except (ValueError, UnicodeError, RecursionError):
        raise Falha("resposta_invalida") from None
    if any(dados[k] != atestado[k] for k in ("ref", "organization_slug")):
        raise Falha("alvo_divergente", 3)
    # INACTIVE é um estado válido de projeto pausado. Nunca o restaura.
    return {campo: dados[campo] for campo in CAMPOS}


def consultar_projeto(chave, atestado, *, conectar=None):
    atestado = validar_atestado(atestado)
    conectar = conectar or http.client.HTTPSConnection
    try:
        # HTTPSConnection não usa proxies e não segue Location.
        with closing(conectar(HOST, port=443, timeout=TIMEOUT)) as conexao:
            conexao.request("GET", "/v1/projects/" + atestado["ref"],
                            headers={"Authorization": "Bearer " + chave,
                                     "Accept": "application/json"})
            with conexao.getresponse() as resposta:
                status = resposta.status
                # O status governa antes de ler qualquer corpo ou Location.
                if 300 <= status < 400:
                    raise Falha("redirecionamento_recusado", http=status)
                if status == 429:
                    retry = resposta.getheader("Retry-After")
                    if retry is not None and (len(retry) > 128 or not retry.isprintable()):
                        retry = None
                    raise Falha("limite_api", http=status, retry_after=retry)
                erros = {401: "credencial_recusada", 403: "permissao_insuficiente",
                         404: "projeto_nao_encontrado"}
                if status != 200:
                    raise Falha(erros.get(status, "http_falhou"), http=status)
                tamanho = resposta.getheader("Content-Length")
                if tamanho is not None:
                    if not re.fullmatch(r"[0-9]{1,10}", tamanho):
                        raise Falha("resposta_invalida")
                    if int(tamanho) > MAX_RESPOSTA:
                        raise Falha("resposta_acima_do_limite")
                bruto = resposta.read(MAX_RESPOSTA + 1)
                if len(bruto) > MAX_RESPOSTA:
                    raise Falha("resposta_acima_do_limite")
                return projetar(bruto, atestado)
    except TimeoutError:
        raise Falha("timeout") from None
    except (OSError, http.client.HTTPException, ValueError):
        raise Falha("transporte_indisponivel") from None


def serializar_sem_eco(dados, chave):
    texto = json.dumps(dados, ensure_ascii=True)
    # Barreira de saída, não validação da credencial: a API não pode ecoar o
    # Bearer em nome, status ou Retry-After, nem mesmo com escapes JSON.
    if chave in texto or json.dumps(chave)[1:-1] in texto:
        raise Falha("resposta_invalida")
    return texto


def consumir(atestado):
    chave = os.environ.pop(CHAVE, None)
    if not chave:
        raise Falha("credencial_ausente", 3)
    # Processo de uma operação: TLS usa confiança do sistema, sem overrides,
    # proxy, seleção de projeto ou registro de chaves TLS por ambiente.
    os.environ.clear()
    try:
        projeto = consultar_projeto(chave, atestado)
    except Falha as erro:
        serializar_sem_eco(erro.dados, chave)
        raise
    print(serializar_sem_eco({"resultado": "OK", "binding": SERVICO, "versao": VERSAO,
                             "operacao": OPERACAO, "alvo": ALVO, "http": 200,
                             "projeto": projeto}, chave))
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
            return consumir(atestado)
        codigo = ('import runpy, sys; sys.exit(runpy.run_path(sys.argv[1])'
                  '["main"](sys.argv[2:], consumidor_protegido=True))')
        retorno = subprocess.run(
            ["secret-run", CHAVE, "--", sys.executable, "-I", "-B", "-c", codigo,
             str(Path(__file__).resolve()), operacao],
            stdin=subprocess.DEVNULL, timeout=60, check=False).returncode
        if retorno in (0, 2, 3):
            return retorno
        raise Falha("injecao_indisponivel", 3)
    except Falha as erro:
        dados = erro.dados
        codigo = erro.codigo
    except (OSError, subprocess.TimeoutExpired):
        dados = {"resultado": "PENDENTE", "erro": "execucao_indisponivel"}
        codigo = 2
    print(json.dumps({"binding": SERVICO, "versao": VERSAO,
                      "operacao": operacao, **dados}), file=sys.stderr)
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
