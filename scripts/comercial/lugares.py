"""Publica e consulta um recorte local de Overture Maps Places."""

import argparse
from collections import defaultdict
from contextlib import closing
import fcntl
from importlib import import_module
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
from urllib.request import urlopen

from cnpj import COMPARTILHADO


pj = import_module("contatos-pj")
CATALOGO = "https://stac.overturemaps.org/catalog.json"
S3 = "s3://overturemaps-us-west-2/release"
BRASIL = (-74, -35, -28, 6)
BANCO = "lugares.duckdb"
ATRIBUICAO = {
    "fonte": "Overture Maps Foundation, dados Places. Recortados e normalizados pela Orison.",
    "licencas": "CDLA Permissive 2.0, Apache 2.0 e CC0 1.0, conforme a fonte",
    "foursquare": "Copyright 2024 Foursquare Labs, Inc. All rights reserved.",
    "referencia_e_notice": "https://docs.overturemaps.org/attribution/#places",
    "notice_foursquare": "https://opensource.foursquare.com/places-notice-txt/",
}
CONFIG_SQL = """
SET allow_community_extensions=false;
SET allow_persistent_secrets=false;
SET autoinstall_known_extensions=false;
SET autoload_known_extensions=false;
SET enable_progress_bar=false;
"""
SUFIXO_SOCIAL = r"( (ltda|limitada|eireli|s a|sa|me|epp|slu))+$"
# Nome no mesmo município é pré-requisito; CEP de 5 dígitos sozinho só vale
# com nome exato. Confiança alta a partir de 90.
PONTOS = {
    "exato": {"telefone": 100, "cep_endereco": 100, "cep": 90, "endereco": 85, "cep5": 70},
    "prefixo": {"telefone": 95, "cep_endereco": 90, "cep": 80, "endereco": 75},
    "outro": {"telefone": 85},
}


def literal(texto):
    return "'" + str(texto).replace("'", "''") + "'"


def duck(banco, sql, *, leitura=False, tempo=120):
    cli = Path.home() / ".local/bin/duckdb"
    argv = [str(cli), "-no-agent", "-init", "/dev/null", "-batch", "-bail", "-json"]
    if leitura:
        argv += ["-readonly"]
    processo = subprocess.run(
        [*argv, str(banco)], input=CONFIG_SQL + sql, text=True, capture_output=True,
        timeout=tempo, check=False,
    )
    if processo.returncode:
        # O SQL só contém a fonte pública fixa ou caminhos e entradas locais.
        raise pj.Falha("duckdb_falhou", diagnostico=processo.stderr.strip()[:1200])
    decoder = json.JSONDecoder()
    saida, resultado = processo.stdout.strip(), []
    try:
        while saida:
            resultado, fim = decoder.raw_decode(saida)
            saida = saida[fim:].lstrip()
    except ValueError as erro:
        raise pj.Falha("duckdb_saida_invalida", linha=erro.lineno, coluna=erro.colno) from None
    return resultado


def release_atual():
    with urlopen(CATALOGO, timeout=20) as resposta:
        if resposta.geturl() != CATALOGO:
            raise pj.Falha("catalogo_redirecionado")
        release = json.loads(resposta.read(2_000_001)).get("latest")
    if not isinstance(release, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}\.\d+", release):
        raise pj.Falha("release_invalido")
    return release


def municipio_sql(campo):
    return f"trim(regexp_replace(lower(strip_accents({campo})), '[^a-z0-9]+', ' ', 'g'))"


def extrair_sql(release, bbox, municipio):
    oeste, sul, leste, norte = bbox
    fonte = f"{S3}/{release}/theme=places/type=place/*.parquet"
    filtro_municipio = ""
    if municipio:
        filtro_municipio = f" AND {municipio_sql('a.locality')} = {literal(pj.normalizar(municipio))}"
    brasil = f"upper(a.country) = 'BR'{filtro_municipio}"
    gratuitos = ", ".join(map(literal, sorted(pj.GRATUITOS)))
    return f"""
    LOAD httpfs;
    CREATE TEMPORARY SECRET overture_publica (TYPE s3, PROVIDER config,
        REGION 'us-west-2', ENDPOINT 's3.us-west-2.amazonaws.com', SCOPE '{S3}/');
    CREATE TABLE lugares AS
    SELECT id, names."primary" AS nome,
        regexp_replace({municipio_sql('names."primary"')}, {literal(SUFIXO_SOCIAL)}, '') AS nome_normalizado,
        basic_category AS categoria, taxonomy."primary" AS taxonomia,
        taxonomy.hierarchy AS hierarquia, taxonomy.alternates AS alternativas,
        confidence AS confianca_fonte, websites AS sites, phones AS telefones,
        socials AS redes, list_distinct(list_transform(sources, lambda s: s.dataset)) AS fontes,
        list_distinct(list_transform(
            list_filter(addresses, lambda a: {brasil}),
            lambda a: struct_pack(municipio := a.locality, municipio_normalizado := {municipio_sql('a.locality')},
                             uf := a.region, cep := a.postcode, endereco := a.freeform)
        )) AS enderecos,
        list_distinct(list_filter(list_transform(emails, lambda e: lower(trim(e))), lambda e:
            regexp_full_match(e, {literal(pj.EMAIL_PJ)}) AND
            split_part(e, '@', 2) NOT IN ({gratuitos}) AND
            list_contains(list_transform(websites, lambda w:
                regexp_extract(lower(trim(w)), {literal(pj.HOST_HTTP)}, 1)), split_part(e, '@', 2))
        )) AS emails
    FROM read_parquet({literal(fonte)}, hive_partitioning=false)
    WHERE bbox.xmin >= {oeste} AND bbox.xmax <= {leste}
      AND bbox.ymin >= {sul} AND bbox.ymax <= {norte}
      AND len(list_filter(addresses, lambda a: {brasil})) > 0;
    CREATE INDEX lugares_nome ON lugares(nome_normalizado);
    CREATE TABLE metadados AS SELECT {literal(release)} AS release,
        {literal(municipio) if municipio else 'NULL::VARCHAR'} AS amostra_municipio,
        {literal(json.dumps(bbox))} AS bbox,
        count(*) AS lugares, count(DISTINCT id) AS ids_distintos,
        count(*) FILTER (WHERE len(sites) > 0) AS com_site,
        count(*) FILTER (WHERE len(emails) > 0) AS com_email_institucional
    FROM lugares;
    CHECKPOINT;
    SELECT * FROM metadados;
    """


def atualizar(diretorio, *, forcar=False, municipio=None, bbox=None, consultar_release=None, executar=None):
    consultar_release = consultar_release or release_atual
    executar = executar or duck
    diretorio.mkdir(mode=0o700, exist_ok=True, parents=True)
    banco = diretorio / BANCO
    bbox = bbox or BRASIL
    with (diretorio / "atualizar.lock").open("a") as trava:
        fcntl.flock(trava, fcntl.LOCK_EX)
        release = consultar_release()
        if banco.is_file() and not forcar:
            antigo, = executar(banco, "SELECT * FROM metadados;", leitura=True)
            if (antigo["release"], antigo["amostra_municipio"], json.loads(antigo["bbox"])) == (
                release, municipio, list(bbox)
            ):
                return {"resultado": "JA_ATUALIZADA", **antigo, "atribuicao": ATRIBUICAO}
        with tempfile.TemporaryDirectory(dir=diretorio, prefix=".carga-") as temporario:
            novo = Path(temporario) / BANCO
            metadados, = executar(novo, extrair_sql(release, bbox, municipio), tempo=7 * 3600)
            if not metadados["lugares"] or metadados["lugares"] != metadados["ids_distintos"]:
                raise pj.Falha("carga_vazia_ou_id_duplicado")
            with novo.open("rb") as arquivo:
                os.fsync(arquivo.fileno())
            os.replace(novo, banco)
            fd = os.open(diretorio, os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        return {"resultado": "ATUALIZADA", **metadados, "atribuicao": ATRIBUICAO}


def projetar(lugar):
    return {
        "id_overture": lugar["id"], "nome": lugar["nome"], "categoria": lugar["categoria"],
        "taxonomia": lugar["taxonomia"], "confianca_fonte": lugar["confianca_fonte"],
        "enderecos": [{k: v for k, v in e.items() if k != "municipio_normalizado"}
                      for e in lugar["enderecos"]],
        "fontes": lugar["fontes"],
        **pj.contatos(lugar["sites"], lugar["telefones"], lugar["emails"], lugar["redes"]),
    }


def consultar_lugares(banco, sql, executar):
    if not banco.is_file():
        raise pj.Falha("base_overture_ausente")
    return executar(banco, sql, leitura=True)


def buscar(banco, args, oposicao, executar=None):
    executar = executar or duck
    condicoes = []
    if args.nome:
        nome = re.sub(SUFIXO_SOCIAL, "", pj.normalizar(args.nome))
        condicoes.append(f"contains(nome_normalizado, {literal(nome)})")
    if args.municipio:
        condicoes.append("len(list_filter(enderecos, lambda a: a.municipio_normalizado = "
                         f"{literal(pj.normalizar(args.municipio))})) > 0")
    if args.categoria:
        valor = literal(args.categoria.lower())
        condicoes.append(f"({valor} IN (categoria, taxonomia) OR list_contains(hierarquia, {valor}) "
                         f"OR list_contains(alternativas, {valor}))")
    base = f"SELECT * FROM lugares WHERE {' AND '.join(condicoes)} ORDER BY confianca_fonte DESC NULLS LAST, id"
    saida = []
    # A oposição pode eliminar linhas anteriores ao limite solicitado.
    pagina = max(50, args.limite)
    for numero_pagina in range(100):
        registros = consultar_lugares(banco, f"{base} LIMIT {pagina} OFFSET {numero_pagina * pagina};", executar)
        for registro in registros:
            dado = projetar(registro)
            if not pj.em_oposicao(dado, oposicao):
                saida.append(dado)
                if len(saida) == args.limite:
                    return {"locais": saida, "truncado": False}
        if len(registros) < pagina:
            return {"locais": saida, "truncado": False}
    return {"locais": saida, "truncado": True}


def cadastro(caminho, cnpjs):
    if not caminho.is_file():
        raise pj.Falha("base_cnpj_ausente")
    with closing(sqlite3.connect(caminho.resolve().as_uri() + "?mode=ro", uri=True)) as banco:
        banco.row_factory = sqlite3.Row
        argumentos = ",".join("?" for _ in cnpjs)
        colunas = {linha[1] for linha in banco.execute("PRAGMA table_info(estabelecimento)")}
        # Base anterior à versão 2 do cnpj.py não tem telefone; o casamento segue sem ele.
        fones = ("""e.telefone_1, e.telefone_2,
                (SELECT empresas FROM telefone_uso WHERE telefone = e.telefone_1) AS empresas_1,
                (SELECT empresas FROM telefone_uso WHERE telefone = e.telefone_2) AS empresas_2"""
                 if {"telefone_1", "telefone_2"} <= colunas else
                 "NULL AS telefone_1, NULL AS telefone_2, NULL AS empresas_1, NULL AS empresas_2")
        return {r["cnpj"]: dict(r) for r in banco.execute(f"""
            SELECT e.cnpj, p.razao_social, e.nome_fantasia, m.descricao AS municipio,
                e.uf, e.cep, e.tipo_logradouro, e.logradouro, e.numero, {fones}
            FROM estabelecimento e JOIN empresa p USING (cnpj_basico)
            LEFT JOIN dominio m ON m.tipo='Municipios' AND m.codigo=e.codigo_municipio
            WHERE e.cnpj IN ({argumentos})
        """, cnpjs)}


def telefones_cadastrais(estabelecimento, limite):
    """Números da Receita, sem o +, presentes em menos de `limite` empresas."""
    return {estabelecimento[f"telefone_{i}"][1:] for i in (1, 2)
            if estabelecimento.get(f"telefone_{i}") and (estabelecimento.get(f"empresas_{i}") or 1) < limite}


def telefones_do_lugar(lugar):
    return {numero[1:] for numero in filter(None, map(pj.telefone, pj.itens(lugar.get("telefones"))))}


def nomes_cadastrais(estabelecimento):
    return {re.sub(SUFIXO_SOCIAL, "", pj.normalizar(estabelecimento[campo]))
            for campo in ("razao_social", "nome_fantasia")} - {""}


def tipo_de_nome(nome_lugar, nomes):
    # Prefixo em palavras inteiras: "localiza" casa "localiza servicos prime";
    # "estacionamento" não casa "park show estacionamento".
    if nome_lugar in nomes:
        return "exato"
    for nome in nomes:
        curto, longo = sorted((nome, nome_lugar or ""), key=len)
        if len(curto) >= 5 and longo.startswith(curto + " "):
            return "prefixo"
    return None


def nota(lugar, estabelecimento):
    tipo = tipo_de_nome(lugar["nome_normalizado"], nomes_cadastrais(estabelecimento))
    # Telefone da Receita prova com nome quando não é de contador (menos de 5
    # empresas); sem nome, só quando é exclusivo da empresa.
    proprios = telefones_cadastrais(estabelecimento, COMPARTILHADO if tipo else 2)
    mesmo_telefone = bool(proprios & telefones_do_lugar(lugar))
    if tipo is None and not mesmo_telefone:
        return (0, "")
    cep = re.sub(r"\D", "", estabelecimento["cep"] or "")
    municipio = pj.normalizar(estabelecimento["municipio"])
    rua = pj.normalizar(estabelecimento["logradouro"])
    numero = pj.normalizar(estabelecimento["numero"])
    endereco = f" {rua} {numero} "
    melhor = (0, "")
    for local in lugar["enderecos"]:
        if local["municipio_normalizado"] != municipio:
            continue
        uf = (local["uf"] or "").upper().removeprefix("BR-")
        if uf and uf != estabelecimento["uf"]:
            continue
        cep_fonte = re.sub(r"\D", "", local["cep"] or "")
        mesmo_cep = len(cep) == 8 and cep == cep_fonte
        endereco_fonte = re.sub(r"\b(?:n|no|numero) (?=\d)", "", pj.normalizar(local["endereco"]))
        mesmo_endereco = (bool(rua and numero and re.search(r"\d", numero))
                          and endereco in f" {endereco_fonte} ")
        if mesmo_telefone:
            prova = "telefone"
        elif mesmo_cep and mesmo_endereco:
            prova = "cep_endereco"
        elif mesmo_cep:
            prova = "cep"
        elif mesmo_endereco:
            prova = "endereco"
        elif len(cep) == 8 and cep[:5] == cep_fonte[:5]:
            prova = "cep5"
        else:
            continue
        pontos = PONTOS[tipo or "outro"].get(prova, 0)
        if pontos:
            melhor = max(melhor, (pontos, f"nome_{tipo}_{prova}" if tipo else f"so_{prova}"))
    return melhor


def casar(banco, receita, cnpjs, oposicao, executar=None):
    executar = executar or duck
    ativos = [cnpj for cnpj in cnpjs if cnpj not in oposicao["cnpjs"]]
    if not ativos:
        return []
    ficha = cadastro(receita, ativos)
    alvos = []
    for estabelecimento in ficha.values():
        municipio = pj.normalizar(estabelecimento["municipio"])
        if municipio:
            alvos.extend((estabelecimento["cnpj"], nome, municipio)
                         for nome in sorted(nomes_cadastrais(estabelecimento)))
    candidatos = defaultdict(list)
    fones = sorted({(cnpj, numero[2:]) for cnpj, estabelecimento in ficha.items()
                    for numero in telefones_cadastrais(estabelecimento, COMPARTILHADO)})
    if alvos:
        valores = ", ".join("(" + ", ".join(map(literal, alvo)) + ")" for alvo in alvos)
        # Por telefone, compara a parte nacional (DDD e número) dos dois lados.
        por_fone = "" if not fones else f""",
            fones(cnpj, nacional) AS (VALUES {", ".join(f"({literal(c)}, {literal(n)})" for c, n in fones)}),
            digitos AS (SELECT id, regexp_replace(unnest(telefones), '[^0-9]', '', 'g') AS d FROM lugares),
            por_fone AS (
                SELECT DISTINCT f.cnpj, g.id FROM digitos g JOIN fones f
                  ON f.nacional = CASE WHEN length(g.d) IN (12, 13) AND starts_with(g.d, '55')
                                       THEN substr(g.d, 3) ELSE g.d END)"""
        uniao = " UNION SELECT cnpj, id FROM por_fone" if fones else ""
        # Junta por município e filtra nome exato ou prefixo em palavras
        # inteiras; tipo_de_nome repete a regra em Python antes da nota.
        sql = f"""
            WITH alvos(cnpj, nome, municipio) AS (VALUES {valores}),
            perto AS (
                SELECT DISTINCT a.cnpj, l.id
                FROM (SELECT id, nome_normalizado, unnest(enderecos) AS e FROM lugares) l
                JOIN alvos a ON l.e.municipio_normalizado = a.municipio
                WHERE l.nome_normalizado = a.nome
                   OR (length(a.nome) >= 5 AND starts_with(l.nome_normalizado, a.nome || ' '))
                   OR (length(l.nome_normalizado) >= 5 AND starts_with(a.nome, l.nome_normalizado || ' '))){por_fone},
            todos AS (SELECT cnpj, id FROM perto{uniao})
            SELECT p.cnpj, l.* FROM todos p JOIN lugares l ON l.id = p.id;
        """
        for linha in consultar_lugares(banco, sql, executar):
            candidatos[linha["cnpj"]].append(linha)
    saida = []
    for cnpj in ativos:
        estabelecimento = ficha.get(cnpj)
        if estabelecimento is None:
            saida.append({"cnpj": cnpj, "resultado": "CNPJ_AUSENTE"})
            continue
        avaliados = [(nota(lugar, estabelecimento), lugar) for lugar in candidatos[cnpj]]
        maior = max((p[0] for p, _ in avaliados), default=0)
        vencedores = [(prova, lugar) for (pontos, prova), lugar in avaliados if pontos == maior and maior]
        if not vencedores:
            saida.append({"cnpj": cnpj, "resultado": "SEM_CASAMENTO"})
            continue
        projetados = [dict(projetar(lugar), cnpj=cnpj) for _, lugar in vencedores]
        if any(pj.em_oposicao(dado, oposicao) for dado in projetados):
            continue
        if len(vencedores) != 1:
            saida.append({"cnpj": cnpj, "resultado": "AMBIGUO"})
            continue
        saida.append({
            "resultado": "CASADO", "confianca": "alta" if maior >= 90 else "media",
            "nota_casamento": maior, "evidencia_casamento": vencedores[0][0], **projetados[0],
        })
    return saida


def argumentos(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    padrao = pj.dados_orison() / "overture"
    parser.add_argument("--diretorio", type=Path, default=padrao)
    subs = parser.add_subparsers(dest="operacao", required=True)
    carga = subs.add_parser("atualizar")
    carga.add_argument("--forcar", action="store_true")
    carga.add_argument("--amostra-municipio")
    carga.add_argument("--bbox", nargs=4, type=float, metavar=("OESTE", "SUL", "LESTE", "NORTE"))
    busca = subs.add_parser("buscar")
    busca.add_argument("--nome")
    busca.add_argument("--municipio")
    busca.add_argument("--categoria")
    busca.add_argument("--limite", type=int, default=50)
    match = subs.add_parser("casar")
    match.add_argument("cnpjs", nargs="+")
    match.add_argument("--base-cnpj", type=Path, default=pj.dados_orison() / "cnpj/cnpj.sqlite")
    args = parser.parse_args(argv)
    if args.operacao == "atualizar":
        if bool(args.amostra_municipio) != bool(args.bbox):
            raise pj.Falha("amostra_exige_municipio_e_bbox")
        if args.bbox:
            oeste, sul, leste, norte = args.bbox
            if (not pj.normalizar(args.amostra_municipio) or args.diretorio.resolve() == padrao.resolve()
                    or not all(map(math.isfinite, args.bbox))
                    or not (BRASIL[0] <= oeste < leste <= BRASIL[2] and BRASIL[1] <= sul < norte <= BRASIL[3])
                    or leste - oeste > 2 or norte - sul > 2):
                raise pj.Falha("amostra_invalida")
    if args.operacao == "buscar":
        if not any(map(pj.normalizar, (args.nome, args.municipio, args.categoria))) or not 1 <= args.limite <= 500:
            raise pj.Falha("busca_invalida")
        if any(campo is not None and not pj.normalizar(campo) for campo in (args.nome, args.municipio, args.categoria)):
            raise pj.Falha("busca_invalida")
    if args.operacao == "casar":
        args.cnpjs = list(dict.fromkeys(map(pj.identificador_cnpj, args.cnpjs)))
        if None in args.cnpjs or len(args.cnpjs) > 500:
            raise pj.Falha("cnpj_invalido_ou_limite_excedido")
    return args


def main(argv=None):
    try:
        args = argumentos(argv)
        if args.operacao == "atualizar":
            pj.emitir(atualizar(args.diretorio, forcar=args.forcar, municipio=args.amostra_municipio, bbox=args.bbox))
            return 0
        banco = args.diretorio / BANCO
        oposicao = pj.carregar_oposicao()
        if args.operacao == "buscar":
            dados = buscar(banco, args, oposicao)
        else:
            dados = {"casamentos": casar(banco, args.base_cnpj, args.cnpjs, oposicao)}
        pj.emitir({"resultado": "OK", **dados, "atribuicao": ATRIBUICAO})
        return 0
    except pj.Falha as erro:
        pj.emitir(erro.dados, sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.SubprocessError) as erro:
        pj.emitir({"erro": "operacao_indisponivel", "tipo": type(erro).__name__}, sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
