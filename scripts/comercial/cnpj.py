#!/usr/bin/env python3
"""Inteligência comercial B2B e quadro proprietário de contas-alvo.

Atualiza uma cópia SQLite local da Receita. Só publica após validar a carga.
Buscar devolve cadastros, e só consultar um CNPJ devolve sócios. A consulta
fresca envia apenas o CNPJ à BrasilAPI e não persiste a resposta. Ambas as
fontes são públicas. Após interrupção, repita a operação de forma explícita.
"""

import argparse
from contextlib import closing, contextmanager
import csv
import fcntl
from http.client import HTTPException
import io
from itertools import islice
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import sqlite3
import sys
import tempfile
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import error as ZipError

from crm import Failure as CnpjInvalido, cnpj


RFB_URL = "https://arquivos.receitafederal.gov.br/public.php/dav/files/YggdBLfdninEJX9/"
BRASILAPI_URL = "https://brasilapi.com.br/api/cnpj/v1/"
BANCO = "cnpj.sqlite"
DOMINIOS = ("Cnaes", "Motivos", "Municipios", "Naturezas", "Paises", "Qualificacoes")
FAMILIAS = ("Estabelecimentos", "Empresas", "Socios")
ARQUIVOS = tuple(f"{familia}{i}.zip" for familia in FAMILIAS for i in range(10))
ARQUIVOS += ("Simples.zip", *(f"{nome}.zip" for nome in DOMINIOS))
# Pausas, em segundos, entre retomadas de um download cortado pelo servidor.
PAUSAS_RETOMADA = (5, 15, 30, 60, 120)
MES = re.compile(r"[0-9]{4}-(0[1-9]|1[0-2])")
CNPJ = re.compile(r"[0-9A-Z]{12}[0-9]{2}")
CPF_MASCARADO = re.compile(r"\*{3}[0-9]{6}\*{2}")
UF = "AC AL AM AP BA CE DF ES EX GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split()
PORTES = ("00", "01", "03", "05")
DAV = "{DAV:}"
PROPFIND = b'<propfind xmlns="DAV:"><prop><resourcetype/><getcontentlength/></prop></propfind>'
# Versão do esquema publicado: mudança de colunas recarrega a mesma competência.
VERSAO_ESQUEMA = 3
LOTE_SIMPLES = 10_000
# Número presente em 5 ou mais empresas distintas: provável contador ou escritório.
COMPARTILHADO = 5
CONTROLE_CSV = re.compile(r"[\x00-\x1f\x7f-\x9f]")
FAIXAS_ETARIAS = {
    "0": "Não se aplica",
    "1": "0 a 12 anos",
    "2": "13 a 20 anos",
    "3": "21 a 30 anos",
    "4": "31 a 40 anos",
    "5": "41 a 50 anos",
    "6": "51 a 60 anos",
    "7": "61 a 70 anos",
    "8": "71 a 80 anos",
    "9": "Maiores de 80 anos",
}
# DDDs válidos da Anatel. A Receita guarda celular com 8 dígitos; o nono
# dígito volta pela regra da migração (número iniciado por 6 a 9).
DDDS = frozenset((
    "11 12 13 14 15 16 17 18 19 21 22 24 27 28 31 32 33 34 35 37 38 41 42 43 44 45 46 "
    "47 48 49 51 53 54 55 61 62 63 64 65 66 67 68 69 71 73 74 75 77 79 81 82 83 84 85 "
    "86 87 88 89 91 92 93 94 95 96 97 98 99"
).split())
SCHEMA = """
CREATE TABLE metadados (competencia TEXT NOT NULL, est_ativos INTEGER, inclui_mei INTEGER,
    versao INTEGER NOT NULL);
CREATE TABLE dominio (tipo TEXT, codigo TEXT, descricao TEXT, PRIMARY KEY (tipo, codigo)) WITHOUT ROWID;
CREATE TABLE mei (cnpj_basico TEXT PRIMARY KEY) WITHOUT ROWID;
CREATE TABLE simples (
    cnpj_basico TEXT PRIMARY KEY, opcao_simples TEXT, data_opcao_simples TEXT,
    data_exclusao_simples TEXT, opcao_mei TEXT
) WITHOUT ROWID;
CREATE TABLE estabelecimento (
    cnpj TEXT NOT NULL UNIQUE, cnpj_basico TEXT NOT NULL, matriz_filial TEXT,
    nome_fantasia TEXT, situacao_cadastral TEXT, data_situacao_cadastral TEXT,
    motivo_situacao_cadastral TEXT, cidade_exterior TEXT, codigo_pais TEXT,
    data_inicio_atividade TEXT, cnae_principal TEXT, cnaes_secundarios TEXT,
    tipo_logradouro TEXT, logradouro TEXT, numero TEXT, complemento TEXT,
    bairro TEXT, cep TEXT, uf TEXT, codigo_municipio TEXT, telefone_1 TEXT, telefone_2 TEXT
);
CREATE TABLE telefone_uso (telefone TEXT PRIMARY KEY, empresas INTEGER NOT NULL) WITHOUT ROWID;
CREATE TABLE empresa (
    cnpj_basico TEXT PRIMARY KEY, razao_social TEXT NOT NULL, codigo_natureza_juridica TEXT,
    capital_social REAL, porte TEXT
) WITHOUT ROWID;
CREATE TABLE socio (
    cnpj_basico TEXT NOT NULL, tipo TEXT, nome TEXT, documento TEXT,
    codigo_qualificacao TEXT, data_entrada TEXT, codigo_pais TEXT, faixa_etaria TEXT
);
CREATE VIRTUAL TABLE nomes USING fts5(razao_social, nome_fantasia, tokenize='trigram', content='');
"""
CADASTRO = """e.cnpj, e.matriz_filial, p.razao_social, e.nome_fantasia, e.cnae_principal,
    cnae.descricao AS cnae_descricao, e.codigo_municipio, m.descricao AS municipio,
    e.uf, p.porte, p.codigo_natureza_juridica, nat.descricao AS natureza_juridica_descricao,
    p.capital_social, e.situacao_cadastral, e.data_inicio_atividade,
    (SELECT count(*) FROM estabelecimento e2 WHERE e2.cnpj_basico = e.cnpj_basico
        AND e2.situacao_cadastral IN ('2', '02')) AS estabelecimentos_ativos"""
ORIGEM_CADASTRO = """FROM estabelecimento e JOIN empresa p USING (cnpj_basico)
    LEFT JOIN dominio m ON m.tipo = 'Municipios' AND m.codigo = e.codigo_municipio
    LEFT JOIN dominio cnae ON cnae.tipo = 'Cnaes' AND cnae.codigo = e.cnae_principal
    LEFT JOIN dominio nat ON nat.tipo = 'Naturezas' AND nat.codigo = p.codigo_natureza_juridica"""
DETALHES = """e.data_situacao_cadastral, e.motivo_situacao_cadastral,
    mot.descricao AS motivo_situacao_descricao, e.cidade_exterior, e.codigo_pais,
    pais.descricao AS pais_descricao, e.cnaes_secundarios, e.tipo_logradouro,
    e.logradouro, e.numero, e.complemento, e.bairro, e.cep"""
ORIGEM_DETALHES = """LEFT JOIN dominio mot ON mot.tipo = 'Motivos' AND mot.codigo = e.motivo_situacao_cadastral
    LEFT JOIN dominio pais ON pais.tipo = 'Paises' AND pais.codigo = e.codigo_pais"""
FRESCO = {
    "cnpj": "cnpj", "razao_social": "razao_social", "nome_fantasia": "nome_fantasia",
    "cnae_fiscal": "cnae_principal", "cnae_fiscal_descricao": "cnae_descricao",
    "codigo_municipio": "codigo_municipio", "municipio": "municipio", "uf": "uf",
    "codigo_porte": "porte", "situacao_cadastral": "situacao_cadastral",
    "data_inicio_atividade": "data_inicio_atividade", "identificador_matriz_filial": "matriz_filial",
    "data_situacao_cadastral": "data_situacao_cadastral", "motivo_situacao_cadastral": "motivo_situacao_cadastral",
    "descricao_motivo_situacao_cadastral": "motivo_situacao_descricao",
    "nome_cidade_no_exterior": "cidade_exterior", "codigo_pais": "codigo_pais",
    "pais": "pais_descricao",
    "descricao_tipo_de_logradouro": "tipo_logradouro", "logradouro": "logradouro",
    "numero": "numero", "complemento": "complemento", "bairro": "bairro", "cep": "cep",
    "codigo_natureza_juridica": "codigo_natureza_juridica", "natureza_juridica": "natureza_juridica_descricao",
    "capital_social": "capital_social",
    "opcao_pelo_mei": "opcao_pelo_mei",
    "opcao_pelo_simples": "opcao_pelo_simples",
    "data_opcao_pelo_simples": "data_opcao_simples",
    "data_exclusao_do_simples": "data_exclusao_simples",
}


class Falha(Exception):
    def __init__(self, codigo, **detalhes):
        self.recibo = {"resultado": "FALHOU", "erro": codigo, **detalhes}


class SemRedirecionar(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", (texto or "").casefold())
                   if not unicodedata.combining(c))


def diretorio_padrao():
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "orison/cnpj"


@contextmanager
def travar(diretorio, nome):
    diretorio.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(diretorio / nome, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as arquivo:
        try:
            fcntl.flock(arquivo, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Falha("operacao_em_andamento") from None
        yield


def cache_cnpj():
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "orison/cnpj"


def requisitar(url, **opcoes):
    headers = {"User-Agent": "ElpisCNPJ/1.0", **opcoes.pop("headers", {})}
    return build_opener(SemRedirecionar()).open(Request(url, headers=headers, **opcoes), timeout=60)


class Receita:
    def __init__(self, url=RFB_URL):
        self.url = url

    def indice(self, pasta=""):
        with requisitar(self.url + pasta, method="PROPFIND", data=PROPFIND,
                        headers={"Depth": "1", "Content-Type": "application/xml"}) as resposta:
            if resposta.status != 207:
                raise Falha("indice_webdav_invalido")
            raiz = ElementTree.parse(resposta).getroot()
        if raiz.tag != DAV + "multistatus":
            raise Falha("indice_webdav_invalido")
        entradas = {}
        for item in raiz.findall(DAV + "response"):
            href = item.findtext(DAV + "href", "")
            nome = PurePosixPath(unquote(urlsplit(href).path)).name
            if not nome or nome == (pasta.rstrip("/") or PurePosixPath(self.url).name):
                continue
            propriedades = {}
            for grupo in item.findall(DAV + "propstat"):
                if " 200 " in (grupo.findtext(DAV + "status") or ""):
                    prop = grupo.find(DAV + "prop")
                    if prop is not None:
                        propriedades.update((campo.tag, campo) for campo in prop)
            tipo = propriedades.get(DAV + "resourcetype")
            tamanho = propriedades.get(DAV + "getcontentlength")
            if tipo is not None and tipo.find(DAV + "collection") is not None:
                entradas[nome] = None
            elif tamanho is not None and re.fullmatch(r"[0-9]+", tamanho.text or ""):
                if nome in entradas:
                    raise Falha("entrada_webdav_duplicada")
                entradas[nome] = int(tamanho.text)
        return entradas

    def competencia(self):
        meses = [nome for nome, tamanho in self.indice().items()
                 if tamanho is None and MES.fullmatch(nome)]
        if not meses:
            raise Falha("competencia_ausente")
        return max(meses)

    def arquivos(self, mes):
        indice = self.indice(mes + "/")
        faltam = [nome for nome in ARQUIVOS if not indice.get(nome)]
        if faltam:
            raise Falha("competencia_incompleta", competencia=mes, faltam=faltam)
        return {nome: indice[nome] for nome in ARQUIVOS}

    @contextmanager
    def baixar(self, mes, nome, tamanho, pasta):
        # Cache por competência: arquivo completo não volta a ser baixado se a
        # carga falhar adiante. ZIP corrompido sai do cache para nova tentativa.
        destino = cache_cnpj() / mes / nome
        if not (destino.is_file() and destino.stat().st_size == tamanho):
            destino.parent.mkdir(parents=True, exist_ok=True)
            parcial = destino.with_name(destino.name + ".parcial")
            with parcial.open("wb") as arquivo:
                self.transferir(self.url + mes + "/" + nome, nome, tamanho, arquivo)
            parcial.replace(destino)
        with destino.open("rb") as arquivo:
            try:
                yield arquivo
            except Falha as erro:
                if erro.recibo.get("erro") in ("zip_ou_csv_invalido", "layout_zip_invalido"):
                    destino.unlink(missing_ok=True)
                raise

    def transferir(self, url, nome, tamanho, arquivo):
        # O servidor da Receita corta transferências longas sem erro (EOF antes
        # do Content-Length). Retoma por faixa HTTP a partir do byte recebido.
        recebido = 0
        for pausa in (*PAUSAS_RETOMADA, None):
            cabecalhos = {"Range": f"bytes={recebido}-"} if recebido else {}
            try:
                with requisitar(url, headers=cabecalhos) as resposta:
                    if recebido and resposta.status == 200:
                        arquivo.seek(0)
                        arquivo.truncate()
                        recebido = 0
                    faixa = resposta.headers.get("Content-Range", "")
                    anunciado = resposta.headers.get("Content-Length")
                    if (resposta.status not in ((206,) if recebido else (200,))
                            or (recebido and not (faixa.startswith(f"bytes {recebido}-")
                                                  and faixa.endswith(f"/{tamanho}")))
                            or (anunciado is not None and anunciado != str(tamanho - recebido))):
                        raise Falha("tamanho_zip_divergente", arquivo=nome, esperado=tamanho)
                    while bloco := resposta.read(1024 * 1024):
                        if recebido + len(bloco) > tamanho:
                            raise Falha("tamanho_zip_divergente", arquivo=nome, esperado=tamanho,
                                        recebido=recebido + len(bloco))
                        arquivo.write(bloco)
                        recebido += len(bloco)
            except (OSError, HTTPException):
                pass
            if recebido == tamanho or pausa is None:
                break
            time.sleep(pausa)
        if recebido != tamanho:
            raise Falha("tamanho_zip_divergente", arquivo=nome, esperado=tamanho, recebido=recebido)


def linhas_zip(arquivo, nome, colunas):
    with ZipFile(arquivo) as zip_file:
        membros = zip_file.infolist()
        if len(membros) != 1 or membros[0].is_dir():
            raise Falha("layout_zip_invalido", arquivo=nome)
        # cp1252 com ignore e limpeza de C0/C1 descarta bytes indefinidos como 0x8F
        # (issue #68 de aphonsoar) preservando todos os acentos latinos.
        with zip_file.open(membros[0]) as bruto, io.TextIOWrapper(bruto, encoding="cp1252", errors="ignore", newline="") as texto:
            for numero, linha in enumerate(csv.reader(texto, delimiter=";", strict=True), 1):
                if len(linha) != colunas:
                    raise Falha("layout_csv_invalido", arquivo=nome, linha=numero, colunas=len(linha))
                yield [CONTROLE_CSV.sub("", campo) for campo in linha]


def capital_numero(valor):
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return round(float(valor), 2)
    texto = str(valor or "").strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        numero = round(float(texto), 2)
    except ValueError:
        return 0.0
    return numero if numero >= 0 else 0.0


def data_cadastro(valor):
    texto = str(valor or "").strip()
    return texto if texto and set(texto) != {"0"} else None


def documento_socio(tipo, documento):
    if not isinstance(documento, str):
        return None
    if tipo == "2" and CPF_MASCARADO.fullmatch(documento):
        return documento
    if tipo == "1" and CNPJ.fullmatch(documento):
        return documento
    return None


def telefone(ddd, numero):
    """Telefone cadastral em E.164, ou None quando DDD ou número não fecham."""
    ddd = re.sub(r"\D", "", ddd or "").lstrip("0")
    numero = re.sub(r"\D", "", numero or "")
    if ddd not in DDDS or len(set(numero)) < 2:
        return None
    if len(numero) == 8 and numero[0] in "6789":
        numero = "9" + numero
    if not ((len(numero) == 8 and numero[0] in "2345") or (len(numero) == 9 and numero[0] == "9")):
        return None
    return "+55" + ddd + numero


def estabelecimentos(linhas, ativos):
    for linha in linhas:
        if ativos and linha[5] not in ("2", "02"):
            continue
        documento = "".join(linha[:3])
        if not CNPJ.fullmatch(documento):
            raise Falha("cnpj_de_origem_invalido")
        yield (documento, linha[0], *linha[3:21], telefone(linha[21], linha[22]), telefone(linha[23], linha[24]))


def empresas(linhas):
    for linha in linhas:
        yield (linha[0], linha[1], linha[2], capital_numero(linha[4]), linha[5])


def socios(linhas):
    for linha in linhas:
        base, tipo, nome, documento, qualificacao, entrada, pais = linha[:7]
        faixa_etaria = linha[10] if len(linha) > 10 else None
        yield (base, tipo, nome, documento_socio(tipo, documento), qualificacao, entrada, pais, faixa_etaria)


def carregar_zip(conexao, receita, mes, nome, tamanho, pasta, carregar, colunas):
    print(f"{mes} {nome}", file=sys.stderr, flush=True)
    with receita.baixar(mes, nome, tamanho, pasta) as arquivo:
        try:
            with conexao, closing(linhas_zip(arquivo, nome, colunas)) as linhas:
                carregar(conexao, linhas)
        except (BadZipFile, ZipError, csv.Error, EOFError, NotImplementedError):
            raise Falha("zip_ou_csv_invalido", arquivo=nome) from None


def carregar(conexao, receita, mes, arquivos, pasta, *, ativos, incluir_mei):
    conexao.create_function("normalizar", 1, normalizar, deterministic=True)
    conexao.executescript(SCHEMA)

    def importar(nome, colunas, comando, projetar):
        def inserir(db, linhas):
            db.executemany(comando, projetar(linhas))
        carregar_zip(conexao, receita, mes, nome, arquivos[nome], pasta, inserir, colunas)

    for tipo in DOMINIOS:
        importar(f"{tipo}.zip", 2, "INSERT INTO dominio VALUES (?, ?, ?)",
                 lambda linhas: ((tipo, *linha) for linha in linhas))

    def importar_simples(db, linhas):
        # carregar_zip mantém todos os lotes do ZIP na mesma transação.
        while lote := list(islice(linhas, LOTE_SIMPLES)):
            db.executemany("INSERT OR REPLACE INTO simples VALUES (?, ?, ?, ?, ?)",
                           (linha[:5] for linha in lote))
            db.executemany("INSERT OR REPLACE INTO mei VALUES (?)",
                           ((linha[0],) for linha in lote if linha[4] == "S"))

    carregar_zip(conexao, receita, mes, "Simples.zip", arquivos["Simples.zip"], pasta, importar_simples, 7)
    marcadores = ", ".join("?" for _ in range(22))
    filtro_mei = "" if incluir_mei else " WHERE NOT EXISTS (SELECT 1 FROM mei WHERE cnpj_basico = ?2)"
    for nome in (n for n in arquivos if n.startswith("Estabelecimentos")):
        importar(nome, 30, f"INSERT INTO estabelecimento SELECT {marcadores}{filtro_mei}",
                 lambda linhas: estabelecimentos(linhas, ativos))
    conexao.execute("CREATE INDEX estabelecimento_base ON estabelecimento(cnpj_basico)")
    conexao.execute("DELETE FROM mei WHERE cnpj_basico NOT IN (SELECT cnpj_basico FROM estabelecimento)")
    conexao.execute("DELETE FROM simples WHERE cnpj_basico NOT IN (SELECT cnpj_basico FROM estabelecimento)")

    existe = " WHERE EXISTS (SELECT 1 FROM estabelecimento WHERE cnpj_basico = ?1)"
    # A Receita publica cnpj_basico repetido entre arquivos de Empresas
    # (competência 2026-11); vale a primeira ocorrência.
    for nome in (n for n in arquivos if n.startswith("Empresas")):
        importar(nome, 7, "INSERT OR IGNORE INTO empresa SELECT ?, ?, ?, ?, ?" + existe, empresas)
    for nome in (n for n in arquivos if n.startswith("Socios")):
        importar(nome, 11, "INSERT INTO socio SELECT ?, ?, ?, ?, ?, ?, ?, ?" + existe, socios)

    print(f"{mes} índices e integridade", file=sys.stderr, flush=True)
    conexao.executescript("""
        CREATE INDEX estabelecimento_cnae ON estabelecimento(cnae_principal);
        CREATE INDEX estabelecimento_municipio ON estabelecimento(codigo_municipio, uf);
        CREATE INDEX estabelecimento_uf ON estabelecimento(uf);
        CREATE INDEX empresa_porte ON empresa(porte);
        CREATE INDEX socio_base ON socio(cnpj_basico);
        CREATE INDEX municipio_nome ON dominio(normalizar(descricao)) WHERE tipo = 'Municipios';
    """)
    with conexao:
        # Número repetido em empresas diferentes costuma ser de contador ou
        # escritório; a contagem acompanha cada telefone na saída.
        conexao.execute("""INSERT INTO telefone_uso
            SELECT telefone, count(DISTINCT cnpj_basico) FROM (
                SELECT telefone_1 AS telefone, cnpj_basico FROM estabelecimento WHERE telefone_1 IS NOT NULL
                UNION ALL
                SELECT telefone_2, cnpj_basico FROM estabelecimento WHERE telefone_2 IS NOT NULL)
            GROUP BY telefone HAVING count(DISTINCT cnpj_basico) > 1""")
        # Estabelecimento sem empresa na mesma competência entra no índice só
        # pelo nome fantasia, para a contagem fechar sem perder a linha.
        conexao.execute("""INSERT INTO nomes(rowid, razao_social, nome_fantasia)
            SELECT e.rowid, normalizar(coalesce(p.razao_social, '')), normalizar(e.nome_fantasia)
            FROM estabelecimento e LEFT JOIN empresa p USING (cnpj_basico) ORDER BY e.rowid""")
        conexao.execute("INSERT INTO nomes(nomes) VALUES ('integrity-check')")
        contagens = {tabela: conexao.execute(f"SELECT count(*) FROM {tabela}").fetchone()[0]
                     for tabela in ("estabelecimento", "empresa", "socio", "nomes")}
        contagens["sem_empresa"] = conexao.execute("""SELECT count(*) FROM estabelecimento e
            WHERE NOT EXISTS (SELECT 1 FROM empresa p WHERE p.cnpj_basico = e.cnpj_basico)""").fetchone()[0]
        # Até 1% de estabelecimentos sem empresa é ruído da publicação; acima
        # disso, a carga perdeu arquivo ou linhas e não substitui a base.
        if (not contagens["estabelecimento"] or contagens["estabelecimento"] != contagens["nomes"]
                or contagens["sem_empresa"] * 100 > contagens["estabelecimento"]):
            raise Falha("contagem_cadastral_divergente", contagens=contagens)
        contagens["com_telefone"] = conexao.execute("""SELECT count(*) FROM estabelecimento
            WHERE telefone_1 IS NOT NULL OR telefone_2 IS NOT NULL""").fetchone()[0]
        contagens["telefones_compartilhados"] = conexao.execute(
            "SELECT count(*) FROM telefone_uso WHERE empresas >= ?", (COMPARTILHADO,)).fetchone()[0]
        conexao.execute("INSERT INTO metadados VALUES (?, ?, ?, ?)", (mes, ativos, incluir_mei, VERSAO_ESQUEMA))
    if conexao.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
        raise Falha("integridade_sqlite_falhou")
    return contagens


def publicada(diretorio):
    """Competência e recorte da base publicada, ou None sem base legível."""
    caminho = diretorio / BANCO
    if not caminho.is_file():
        return None
    try:
        with closing(sqlite3.connect(caminho.resolve().as_uri() + "?mode=ro", uri=True)) as conexao:
            # Base anterior à coluna versao falha aqui e recarrega.
            linha = conexao.execute("SELECT competencia, est_ativos, inclui_mei, versao FROM metadados").fetchone()
    except sqlite3.Error:
        return None
    return tuple(linha) if linha else None


def atualizar(diretorio, *, ativos, incluir_mei, receita=None, forcar=False):
    receita = receita or Receita()
    with travar(diretorio, "atualizar.lock"):
        mes = receita.competencia()
        # A rotina também recarrega quando mudam o recorte ou a versão do esquema.
        if not forcar and publicada(diretorio) == (mes, int(ativos), int(incluir_mei), VERSAO_ESQUEMA):
            return {"resultado": "JA_ATUALIZADA", "competencia": mes}
        arquivos = receita.arquivos(mes)
        with tempfile.TemporaryDirectory(prefix=".carga-", dir=diretorio) as pasta:
            caminho = Path(pasta) / BANCO
            with closing(sqlite3.connect(caminho)) as conexao:
                # A cópia em construção é descartável. O banco publicado não usa este ajuste.
                conexao.execute("PRAGMA journal_mode = OFF")
                contagens = carregar(conexao, receita, mes, arquivos, pasta, ativos=ativos,
                                     incluir_mei=incluir_mei)
            if receita.arquivos(mes) != arquivos:
                raise Falha("indice_mudou_durante_a_carga", competencia=mes)
            tamanho = caminho.stat().st_size
            with caminho.open("rb") as banco:
                os.fsync(banco.fileno())
            os.replace(caminho, diretorio / BANCO)
            fd = os.open(diretorio, os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        # Mantém só a competência publicada no cache, para recarga sem novo download.
        for antiga in (cache_cnpj().glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]") if cache_cnpj().is_dir() else ()):
            if antiga.name != mes:
                shutil.rmtree(antiga, ignore_errors=True)
    return {"resultado": "ATUALIZADA", "competencia": mes, "bytes_sqlite": tamanho, "contagens": contagens}


@contextmanager
def ler_banco(diretorio):
    caminho = diretorio / BANCO
    if not caminho.is_file():
        raise Falha("base_local_ausente")
    with closing(sqlite3.connect(caminho.resolve().as_uri() + "?mode=ro", uri=True)) as conexao:
        conexao.row_factory = sqlite3.Row
        conexao.create_function("normalizar", 1, normalizar, deterministic=True)
        yield conexao


def tem_tabela(conexao, nome):
    return bool(conexao.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (nome,)).fetchone())


def colunas_telefone(conexao):
    colunas = {linha[1] for linha in conexao.execute("PRAGMA table_info(estabelecimento)")}
    if not {"telefone_1", "telefone_2"} <= colunas:
        # Base publicada antes da versão 2: sem telefone até a recarga.
        return "NULL AS telefone_1, NULL AS empresas_1, NULL AS telefone_2, NULL AS empresas_2"
    return """e.telefone_1, (SELECT empresas FROM telefone_uso WHERE telefone = e.telefone_1) AS empresas_1,
        e.telefone_2, (SELECT empresas FROM telefone_uso WHERE telefone = e.telefone_2) AS empresas_2"""


def colunas_simples(conexao):
    if not tem_tabela(conexao, "simples"):
        return "NULL AS opcao_simples, NULL AS data_opcao_simples, NULL AS data_exclusao_simples"
    return """(SELECT opcao_simples FROM simples WHERE cnpj_basico = e.cnpj_basico) AS opcao_simples,
        (SELECT data_opcao_simples FROM simples WHERE cnpj_basico = e.cnpj_basico) AS data_opcao_simples,
        (SELECT data_exclusao_simples FROM simples WHERE cnpj_basico = e.cnpj_basico) AS data_exclusao_simples"""


def com_telefones(linha):
    dados = dict(linha)
    telefones = []
    for indice in (1, 2):
        numero, empresas = dados.pop(f"telefone_{indice}"), dados.pop(f"empresas_{indice}")
        if numero and numero not in (item["numero"] for item in telefones):
            telefones.append({"numero": numero, "empresas_no_numero": empresas or 1,
                              "compartilhado": (empresas or 1) >= COMPARTILHADO})
    dados["telefones_receita"] = telefones
    if "capital_social" in dados:
        dados["capital_social"] = capital_numero(dados["capital_social"])
    if "opcao_simples" in dados:
        opcao = dados.pop("opcao_simples")
        # O layout da Receita define S, N e branco ("outros"). Sem S ou N,
        # inclusive se faltar a linha ou a tabela, a fonte não confirma a opção.
        dados["opcao_pelo_simples"] = {"S": True, "N": False}.get(opcao)
        dados["data_opcao_simples"] = data_cadastro(dados.get("data_opcao_simples"))
        dados["data_exclusao_simples"] = data_cadastro(dados.get("data_exclusao_simples"))
    return dados


def buscar(conexao, args):
    condicoes, valores = [], []
    if args.nome:
        nome = normalizar(args.nome)
        if len(nome) >= 3:
            condicoes.append("e.rowid IN (SELECT rowid FROM nomes WHERE nomes MATCH ?)")
            valores.append('"' + nome.replace('"', '""') + '"')
        else:
            condicoes.append("(instr(normalizar(p.razao_social), ?) OR instr(normalizar(e.nome_fantasia), ?))")
            valores.extend((nome, nome))
    if args.municipio:
        if re.fullmatch(r"[0-9]{1,4}", args.municipio):
            condicoes.append("e.codigo_municipio = ?")
            valores.append(args.municipio.zfill(4))
        else:
            condicoes.append("""e.codigo_municipio IN (SELECT codigo FROM dominio
                               WHERE tipo = 'Municipios' AND normalizar(descricao) = ?)""")
            valores.append(normalizar(args.municipio))
    if args.cnae:
        if args.incluir_cnae_secundario:
            condicoes.append("(e.cnae_principal = ? OR ',' || coalesce(e.cnaes_secundarios, '') || ',' LIKE '%,' || ? || ',%')")
            valores.extend((args.cnae, args.cnae))
        else:
            condicoes.append("e.cnae_principal = ?")
            valores.append(args.cnae)
    for valor, coluna in ((args.uf, "e.uf"), (args.porte, "p.porte"),
                          (args.natureza_juridica, "p.codigo_natureza_juridica")):
        if valor:
            condicoes.append(f"{coluna} = ?")
            valores.append(valor)
    if args.somente_matriz:
        condicoes.append("e.matriz_filial = '1'")
    if args.capital_min is not None:
        condicoes.append("CAST(replace(coalesce(p.capital_social, '0'), ',', '.') AS REAL) >= ?")
        valores.append(args.capital_min)
    if args.simples:
        if not tem_tabela(conexao, "simples"):
            raise Falha("esquema_simples_ausente_recarregue_a_base")
        condicoes.append("""EXISTS (SELECT 1 FROM simples sm
                            WHERE sm.cnpj_basico = e.cnpj_basico AND sm.opcao_simples = ?)""")
        valores.append(args.simples.upper())
    if args.depois:
        # Paginação por chave: a ordem por CNPJ continua após o último recebido.
        condicoes.append("e.cnpj > ?")
        valores.append(args.depois)
    sql = (f"SELECT {CADASTRO}, {colunas_telefone(conexao)}, {colunas_simples(conexao)} {ORIGEM_CADASTRO} "
           f"WHERE {' AND '.join(condicoes)} ORDER BY e.cnpj LIMIT ?")
    linhas = conexao.execute(sql, (*valores, args.limite + 1)).fetchall()
    return {"resultado": "CONSULTADO", "fonte": "Receita Federal (base local)",
            "competencia": conexao.execute("SELECT competencia FROM metadados").fetchone()[0],
            "empresas": [com_telefones(linha) for linha in linhas[:args.limite]],
            "truncado": len(linhas) > args.limite}


def consultar(conexao, documento):
    cadastro = conexao.execute(f"""SELECT {CADASTRO}, {DETALHES}, {colunas_telefone(conexao)},
        {colunas_simples(conexao)},
        EXISTS (SELECT 1 FROM mei WHERE cnpj_basico = e.cnpj_basico) AS opcao_pelo_mei
        {ORIGEM_CADASTRO} {ORIGEM_DETALHES} WHERE e.cnpj = ?""", (documento,)).fetchone()
    if cadastro is None:
        raise Falha("cnpj_ausente_no_recorte_local")
    colunas_socio = {linha[1] for linha in conexao.execute("PRAGMA table_info(socio)")}
    campo_faixa = "s.faixa_etaria" if "faixa_etaria" in colunas_socio else "NULL AS faixa_etaria"
    quadro = conexao.execute(f"""SELECT s.tipo, s.nome, s.documento, s.codigo_qualificacao,
        q.descricao AS qualificacao, s.data_entrada, s.codigo_pais,
        pais.descricao AS pais_descricao, {campo_faixa} FROM socio s
        LEFT JOIN dominio q ON q.tipo = 'Qualificacoes' AND q.codigo = s.codigo_qualificacao
        LEFT JOIN dominio pais ON pais.tipo = 'Paises' AND pais.codigo = s.codigo_pais
        WHERE s.cnpj_basico = ? ORDER BY s.nome, s.documento, s.codigo_qualificacao""", (documento[:8],))
    dados = com_telefones(cadastro)
    dados["opcao_pelo_mei"] = bool(dados["opcao_pelo_mei"])
    codigos_sec = [cnae for cnae in (dados["cnaes_secundarios"] or "").split(",") if cnae]
    dados["cnaes_secundarios"] = codigos_sec
    if codigos_sec:
        marcadores = ", ".join("?" for _ in codigos_sec)
        mapa_cnae = dict(conexao.execute(
            f"SELECT codigo, descricao FROM dominio WHERE tipo = 'Cnaes' AND codigo IN ({marcadores})",
            codigos_sec).fetchall())
        dados["cnaes_secundarios_detalhados"] = [{"codigo": c, "descricao": mapa_cnae.get(c)} for c in codigos_sec]
    else:
        dados["cnaes_secundarios_detalhados"] = []
    lista_socios = []
    for socio in quadro:
        item = dict(socio)
        faixa = item.get("faixa_etaria")
        item["faixa_etaria_descricao"] = FAIXAS_ETARIAS.get(str(faixa)) if faixa is not None else None
        lista_socios.append(item)
    return {"resultado": "CONSULTADO", "fonte": "Receita Federal (base local)",
            "competencia": conexao.execute("SELECT competencia FROM metadados").fetchone()[0],
            "cadastro": dados, "socios": lista_socios}


def escalar(valor):
    if valor is not None and type(valor) not in (str, int, float, bool):
        raise Falha("resposta_brasilapi_invalida")
    return valor


def consultar_fresco(diretorio, documento, url=BRASILAPI_URL):
    with travar(diretorio, "brasilapi.lock"):
        try:
            with requisitar(url + documento) as resposta:
                if resposta.status != 200:
                    raise Falha("resposta_brasilapi_invalida")
                bruto = resposta.read(4 * 1024 * 1024 + 1)
                if len(bruto) > 4 * 1024 * 1024:
                    raise Falha("resposta_brasilapi_invalida")
                corpo = json.loads(bruto)
        finally:
            time.sleep(1)
    if not isinstance(corpo, dict) or corpo.get("cnpj") != documento or not isinstance(corpo.get("qsa"), list):
        raise Falha("resposta_brasilapi_invalida")
    cadastro = {destino: escalar(corpo.get(campo)) for campo, destino in FRESCO.items()}
    cadastro["capital_social"] = capital_numero(cadastro.get("capital_social"))
    secundarios = corpo.get("cnaes_secundarios") or []
    if not isinstance(secundarios, list) or any(not isinstance(item, dict) for item in secundarios):
        raise Falha("resposta_brasilapi_invalida")
    cadastro["cnaes_secundarios"] = [escalar(item.get("codigo")) for item in secundarios]
    cadastro["cnaes_secundarios_detalhados"] = [
        {"codigo": escalar(item.get("codigo")), "descricao": escalar(item.get("descricao"))}
        for item in secundarios
    ]
    quadro = []
    for socio in corpo["qsa"]:
        if not isinstance(socio, dict):
            raise Falha("resposta_brasilapi_invalida")
        tipo = str(escalar(socio.get("identificador_de_socio")))
        faixa = escalar(socio.get("codigo_faixa_etaria") if "codigo_faixa_etaria" in socio else socio.get("faixa_etaria"))
        quadro.append({"tipo": tipo, "nome": escalar(socio.get("nome_socio")),
                       "documento": documento_socio(tipo, socio.get("cnpj_cpf_do_socio")),
                       "codigo_qualificacao": escalar(socio.get("codigo_qualificacao_socio")),
                       "qualificacao": escalar(socio.get("qualificacao_socio")),
                       "data_entrada": escalar(socio.get("data_entrada_sociedade")),
                       "codigo_pais": escalar(socio.get("codigo_pais")),
                       "pais_descricao": escalar(socio.get("pais")),
                       "faixa_etaria": str(faixa) if faixa is not None else None,
                       "faixa_etaria_descricao": FAIXAS_ETARIAS.get(str(faixa)) if faixa is not None else None})
    return {"resultado": "CONSULTADO", "fonte": "BrasilAPI", "cadastro": cadastro, "socios": quadro}


def argumentos(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--diretorio", type=Path, default=diretorio_padrao(), help="diretório do SQLite local")
    sub = parser.add_subparsers(dest="operacao", required=True)
    carga = sub.add_parser("atualizar", allow_abbrev=False, help="carregar a competência mais recente")
    carga.add_argument("--incluir-inativas", action="store_true")
    carga.add_argument("--incluir-mei", action="store_true")
    carga.add_argument("--forcar", action="store_true", help="recarregar mesmo com a competência já publicada")
    busca = sub.add_parser("buscar", allow_abbrev=False, help="filtrar cadastros locais, sem quadro de sócios")
    busca.add_argument("--nome", type=str.strip)
    busca.add_argument("--cnae", help="CNAE fiscal principal (ou também secundário com --incluir-cnae-secundario)")
    busca.add_argument("--incluir-cnae-secundario", action="store_true", help="buscar também em CNAEs secundários")
    busca.add_argument("--municipio", type=str.strip, help="nome ou código da tabela da Receita Federal")
    busca.add_argument("--uf", type=str.upper, choices=UF)
    busca.add_argument("--porte", choices=PORTES)
    busca.add_argument("--simples", type=str.lower, choices=("s", "n"), help="filtrar optantes (s) ou não optantes (n) pelo Simples Nacional")
    busca.add_argument("--capital-min", help="capital social mínimo em BRL")
    busca.add_argument("--somente-matriz", action="store_true", help="retornar apenas estabelecimentos matriz (matriz_filial = 1)")
    busca.add_argument("--natureza-juridica", help="código de natureza jurídica de 4 dígitos (ex.: 2062)")
    busca.add_argument("--limite", type=int, default=30)
    busca.add_argument("--depois", type=str.upper, help="continuar após este CNPJ, na ordem da busca")
    consulta = sub.add_parser("consultar", allow_abbrev=False, help="cadastro e sócios de um CNPJ")
    consulta.add_argument("--cnpj", required=True)
    consulta.add_argument("--fresco", action="store_true", help="consultar apenas a BrasilAPI")
    args = parser.parse_args(argv)
    if args.operacao == "buscar":
        if args.cnae:
            if not re.fullmatch(r"[0-9]{7}|[0-9]{4}-[0-9]/[0-9]{2}", args.cnae):
                raise Falha("cnae_invalido")
            args.cnae = re.sub(r"[-/]", "", args.cnae)
        elif args.incluir_cnae_secundario:
            raise Falha("cnae_obrigatorio_para_secundario")
        if args.natureza_juridica:
            limpa = re.sub(r"[-.]", "", args.natureza_juridica.strip())
            if not re.fullmatch(r"[0-9]{4}", limpa):
                raise Falha("natureza_juridica_invalida")
            args.natureza_juridica = limpa
        if args.capital_min is not None:
            texto_cap = str(args.capital_min).strip().replace(",", ".")
            if not re.fullmatch(r"[0-9]+(\.[0-9]{1,2})?", texto_cap):
                raise Falha("capital_min_invalido")
            args.capital_min = float(texto_cap)
        if not any((args.nome, args.cnae, args.municipio, args.uf, args.porte,
                    args.simples, args.capital_min is not None, args.somente_matriz, args.natureza_juridica)):
            raise Falha("informe_um_filtro")
        if not 1 <= args.limite <= 100:
            raise Falha("limite_busca_invalido")
        if args.depois is not None and not CNPJ.fullmatch(args.depois):
            raise Falha("cnpj_invalido")
        if args.nome and (not args.nome.isprintable() or not normalizar(args.nome)):
            raise Falha("nome_invalido")
    return args


def executar(args):
    diretorio = args.diretorio.expanduser().resolve()
    if diretorio.is_relative_to(Path(__file__).resolve().parents[2]):
        raise Falha("diretorio_de_dados_dentro_da_elpis")
    if args.operacao == "atualizar":
        return atualizar(diretorio, ativos=not args.incluir_inativas, incluir_mei=args.incluir_mei,
                         forcar=args.forcar)
    if args.operacao == "consultar":
        args.cnpj = cnpj(args.cnpj)
        if args.fresco:
            return consultar_fresco(diretorio, args.cnpj)
    with ler_banco(diretorio) as conexao:
        return buscar(conexao, args) if args.operacao == "buscar" else consultar(conexao, args.cnpj)


def main(argv=None):
    try:
        recibo = executar(argumentos(argv))
    except Falha as erro:
        recibo = erro.recibo
    except CnpjInvalido:
        recibo = Falha("cnpj_invalido").recibo
    except HTTPError as erro:
        recibo = Falha("http_falhou", http=erro.code).recibo
    except (URLError, HTTPException, TimeoutError):
        recibo = Falha("rede_falhou").recibo
    except (ValueError, ElementTree.ParseError):
        recibo = Falha("resposta_invalida").recibo
    except sqlite3.Error as erro:
        recibo = Falha("sqlite_falhou", sqlite=getattr(erro, "sqlite_errorname", None)).recibo
    except OSError as erro:
        recibo = Falha("io_falhou", errno=erro.errno).recibo
    except KeyboardInterrupt:
        recibo = Falha("operacao_interrompida").recibo
    print(json.dumps(recibo, ensure_ascii=False))
    return int(recibo["resultado"] == "FALHOU")


def interromper(_sinal, _quadro):
    raise KeyboardInterrupt


if __name__ == "__main__":
    os.umask(0o077)
    signal.signal(signal.SIGTERM, interromper)
    sys.exit(main())
