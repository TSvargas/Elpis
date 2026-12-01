#!/usr/bin/env python3
"""Enquadramento e simulação de CBS e IBS da Reforma Tributária (RTC) na NFS-e.

Compila e atualiza localmente a base normativa SQLite oficial da Receita Federal
(migrações Flyway B0001..V0073 e callbacks beforeMigrate/afterMigrate) usando apenas Python 3 e
sqlite3 da biblioteca padrão, preservando os dados da revisão oficial fixada.
Consulta o enquadramento de serviços
(LC 116, NBS 2.0, CST, cClassTrib e cIndOp) e calcula a Base de Cálculo
Unificada da NFS-e, a CBS e o IBS no Regime Regular e no Simples Nacional
seguindo a política numérica ADR003 (Decimal exato e ROUND_HALF_EVEN único por
campo publicado).
"""

from __future__ import annotations

import argparse
from contextlib import closing, contextmanager
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext
import fcntl
import hashlib
from http.client import HTTPException
import io
import json
import os
from pathlib import Path
import re
import shutil
import signal
import sqlite3
import sys
import tarfile
import tempfile
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

if __name__ == "__main__":
    sys.dont_write_bytecode = True


REVISAO_OFICIAL = "39363aa84103c6d58f7e8e76acb2f592691ec382"  # tag 1.7.2
SHA256_TARBALL = "4d7cc4c5c81c747adefd35d13f2c158f629ec757030da84f6e2870938c9f6954"
SHA256_SQL = "01a71e8c95d4ab4e9f41603d61e3fa48c9bdfe2025c2240d6e4d735c6b4e13e9"
URL_TARBALL = f"https://codeload.github.com/ReceitaFederal/calculadora-rtc-regime-regular/tar.gz/{REVISAO_OFICIAL}"
LIMITE_ARQUIVO_SQL = 4 * 1024 * 1024
LIMITE_SQL_EXPANDIDO = 8 * 1024 * 1024
LIMITE_TARBALL = 8 * 1024 * 1024
BANCO = "rtc.sqlite"
VERSAO_ESQUEMA = 2
DATA_ISO = re.compile(r"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])")
VALOR_DECIMAL = re.compile(r"-?[0-9]{1,13}(\.[0-9]{1,4})?")
CENTAVO = Decimal("0.01")
QUATRO_CASAS = Decimal("0.0001")
CEM = Decimal("100")
ZERO = Decimal("0")
ANO_INICIO_RTC = 2026
ANO_EXTINCAO_PIS_COFINS = 2027
ANO_EXTINCAO_ISSQN = 2033

LOCAIS_FORNECIMENTO = {
    1: "Domicílio principal do prestador",
    2: "Estabelecimento do prestador",
    3: "Local da prestação presencial",
    6: "Localidade do imóvel",
    14: "Localidade do imóvel ou da execução da obra",
    16: "Domicílio principal do adquirente ou destinatário",
}

LOCAIS_INCIDENCIA = {
    1: "Domicílio principal do prestador",
    2: "Local da prestação presencial",
    6: "Localidade do imóvel",
    7: "Domicílio principal do destinatário",
    8: "Domicílio principal do adquirente",
    11: "Local da via explorada proporcionalmente à extensão",
}

TIPOS_AJUSTE_IBS_CBS = {"101", "102", "103", "104", "105", "199"}
TIPOS_AJUSTE_SN = {"9", "09"}
TIPOS_AJUSTE_CONHECIDOS = TIPOS_AJUSTE_IBS_CBS | TIPOS_AJUSTE_SN


class Falha(Exception):
    def __init__(self, codigo: str, **detalhes: object):
        super().__init__(codigo)
        self.recibo = {"resultado": "FALHOU", "erro": codigo, **detalhes}


class RedirecionamentoSeguro(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if newurl != URL_TARBALL:
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def diretorio_padrao() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "orison/controladoria"


@contextmanager
def travar(diretorio: Path, nome: str):
    diretorio.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(diretorio / nome, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as arquivo:
        try:
            fcntl.flock(arquivo, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Falha("operacao_em_andamento") from None
        yield


def arred2(valor: Decimal) -> Decimal:
    return valor.quantize(CENTAVO, rounding=ROUND_HALF_EVEN)


def arred4(valor: Decimal) -> Decimal:
    return valor.quantize(QUATRO_CASAS, rounding=ROUND_HALF_EVEN)


def arred_casas(valor: Decimal | None, casas: int | None) -> Decimal | None:
    if valor is None or casas is None:
        return valor
    escala = Decimal(10) ** (-casas)
    return valor.quantize(escala, rounding=ROUND_HALF_EVEN)


def texto2(valor: Decimal | None) -> str | None:
    if valor is None:
        return None
    return f"{arred2(valor):.2f}"


def texto_aliquota(valor: Decimal | None, casas_min: int = 2, casas_max: int = 4) -> str | None:
    if valor is None:
        return None
    arredondado = valor.quantize(Decimal(10) ** (-casas_max), rounding=ROUND_HALF_EVEN)
    texto = f"{arredondado:.{casas_max}f}"
    while len(texto.split(".")[1]) > casas_min and texto.endswith("0"):
        texto = texto[:-1]
    return texto


def decimal_seguro(valor: object, campo: str, *, permitir_negativo: bool = False) -> Decimal:
    if valor is None:
        raise Falha("valor_ausente", campo=campo)
    texto = str(valor).strip()
    if not VALOR_DECIMAL.fullmatch(texto):
        raise Falha("valor_decimal_invalido", campo=campo)
    try:
        numero = Decimal(texto)
    except InvalidOperation:
        raise Falha("valor_decimal_invalido", campo=campo) from None
    if not permitir_negativo and numero < ZERO:
        raise Falha("valor_negativo_invalido", campo=campo)
    return numero


def percentual(valor: object, campo: str) -> Decimal:
    numero = decimal_seguro(valor, campo)
    if numero > CEM:
        raise Falha("percentual_fora_do_dominio", campo=campo)
    return numero


def validar_compra_publica(ente: int | None, data_ref: str | None):
    if ente is not None and (ente != 1 or not data_ref or not "2027-01-01" <= data_ref <= "2028-12-31"):
        raise Falha("compra_publica_fora_do_escopo", data=data_ref, ente=ente)


def classificacao_calculavel(conexao: sqlite3.Connection, codigo: str, data_ref: str) -> sqlite3.Row:
    linhas = conexao.execute(
        """SELECT ct.CLTR_ID, ct.CLTR_TPRBSN, ct.CLTR_TIPO_ALIQUOTA, st.SITR_CD,
                  st.SITR_IND_GIBSCBS
             FROM CLASSIFICACAO_TRIBUTARIA ct
             JOIN SITUACAO_TRIBUTARIA st ON st.SITR_ID = ct.CLTR_SITR_ID
            WHERE ct.CLTR_CD = ?
              AND ? BETWEEN ct.CLTR_INICIO_VIGENCIA AND COALESCE(ct.CLTR_FIM_VIGENCIA, ?)
              AND ? BETWEEN st.SITR_INICIO_VIGENCIA AND COALESCE(st.SITR_FIM_VIGENCIA, ?)
              AND st.SITR_IND_GIBSCBS = 1
              AND NOT EXISTS (
                  SELECT 1 FROM TRIBUTO t WHERE t.TBTO_ID IN (2, 3, 4)
                  AND (NOT (? BETWEEN t.TBTO_INICIO_VIGENCIA AND COALESCE(t.TBTO_FIM_VIGENCIA, ?))
                    OR NOT EXISTS (
                      SELECT 1 FROM TRIBUTO_SITUACAO_TRIBUTARIA tst
                       WHERE tst.TRST_SITR_ID = st.SITR_ID AND tst.TRST_TBTO_ID = t.TBTO_ID
                         AND ? BETWEEN tst.TRST_INICIO_VIGENCIA AND COALESCE(tst.TRST_FIM_VIGENCIA, ?)))
              )
              AND (SELECT count(*) FROM TRIBUTO WHERE TBTO_ID IN (2, 3, 4)) = 3""",
        (codigo, *([data_ref] * 8)),
    ).fetchall()
    if len(linhas) != 1:
        raise Falha("cclasstrib_invalido_ou_fora_de_vigencia", cclasstrib=codigo, data=data_ref)
    linha = linhas[0]
    # Somente tributação ad valorem simples; outras regras exigem pipeline próprio.
    if linha["SITR_CD"] not in ("000", "200") or linha["CLTR_TIPO_ALIQUOTA"] != "Padrão":
        raise Falha("classe_tributaria_nao_implementada", cclasstrib=codigo)
    return linha


def validar_data(texto: str | None) -> str:
    if not texto:
        raise Falha("data_referencia_obrigatoria")
    limpo = texto.strip()
    if not DATA_ISO.fullmatch(limpo):
        raise Falha("data_invalida", data=texto)
    try:
        date.fromisoformat(limpo)
    except ValueError:
        raise Falha("data_invalida", data=texto) from None
    return limpo


def formatar_item_lc116(codigo: str | None) -> str | None:
    if not codigo:
        return None
    limpo = codigo.strip()
    if re.fullmatch(r"[0-9]{1,2}\.[0-9]{2}(\.[0-9]{2})?", limpo):
        partes = limpo.split(".")
        return f"{int(partes[0])}.{partes[1]}"
    digitos = re.sub(r"\D", "", limpo)
    if len(digitos) in (4, 6):
        return f"{int(digitos[:2])}.{digitos[2:4]}"
    raise Falha("item_lc116_invalido", item_lc116=codigo)


def ordem_migracao(caminho: Path) -> int:
    prefixo = caminho.name.split("__")[0]
    if not ( len(prefixo) >= 2 and prefixo[0] in ("B", "V") and prefixo[1:].isdigit() ):
        raise Falha("nome_migracao_invalido", arquivo=caminho.name)
    return int(prefixo[1:])


def localizar_migracoes(pasta_sql: Path) -> tuple[list[Path], list[Path], Path, str]:
    criacao = pasta_sql / "criacao"
    manutencao = pasta_sql / "manutencao"
    if not criacao.is_dir() or not manutencao.is_dir():
        raise Falha("diretorio_sql_invalido", sql_dir=str(pasta_sql))
    bases = sorted(criacao.glob("B*.sql"), key=ordem_migracao)
    versoes = sorted(manutencao.glob("V*.sql"), key=ordem_migracao)
    if len(bases) != 1 or ordem_migracao(bases[0]) != 1 or not versoes:
        raise Falha("sequencia_migracoes_invalida")
    numeros = [ordem_migracao(p) for p in versoes]
    if any(numero != indice for indice, numero in enumerate(numeros, start=2)):
        raise Falha("sequencia_migracoes_invalida")
    after = criacao / "afterMigrate.sql"
    before = criacao / "beforeMigrate.sql"
    if not after.is_file() or not before.is_file():
        raise Falha("callback_sql_ausente")
    esperados = set([*bases, *versoes, before, after])
    arquivos = set(p for p in pasta_sql.rglob("*") if not p.is_dir())
    if arquivos != esperados or any(p.is_symlink() for p in pasta_sql.rglob("*")):
        raise Falha("conjunto_sql_invalido")
    tamanhos = [p.stat().st_size for p in arquivos]
    if max(tamanhos) > LIMITE_ARQUIVO_SQL or sum(tamanhos) > LIMITE_SQL_EXPANDIDO:
        raise Falha("sql_expandido_excede_limite")
    return bases, versoes, after, f"V{numeros[-1]:04d}"


def digest_sql(pasta_sql: Path) -> str:
    localizar_migracoes(pasta_sql)
    manifesto = "".join(
        f"{p.relative_to(pasta_sql).as_posix()}\0{hashlib.sha256(p.read_bytes()).hexdigest()}\n"
        for p in sorted(pasta_sql.rglob("*.sql"))
    )
    return hashlib.sha256(manifesto.encode()).hexdigest()


def extrair_sql_tarball(bruto: bytes, destino: Path) -> Path:
    if len(bruto) > LIMITE_TARBALL:
        raise Falha("tarball_excede_limite")
    if hashlib.sha256(bruto).hexdigest() != SHA256_TARBALL:
        raise Falha("digest_tarball_divergente")
    prefixo = f"calculadora-rtc-regime-regular-{REVISAO_OFICIAL}/flyway/sql/"
    with tarfile.open(fileobj=io.BytesIO(bruto), mode="r:gz") as tar:
        membros = [m for m in tar.getmembers() if m.name.startswith(prefixo) and not m.isdir()]
        nomes = [m.name for m in membros]
        if len(membros) != 75 or len(set(nomes)) != len(nomes):
            raise Falha("conjunto_sql_invalido")
        if any(not m.isfile() or m.size > LIMITE_ARQUIVO_SQL for m in membros):
            raise Falha("membro_sql_invalido")
        if sum(m.size for m in membros) > LIMITE_SQL_EXPANDIDO:
            raise Falha("sql_expandido_excede_limite")
        for membro in membros:
            relativo = Path(membro.name.removeprefix(prefixo))
            if relativo.is_absolute() or ".." in relativo.parts:
                raise Falha("tarball_caminho_inseguro")
            alvo = destino / relativo
            alvo.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(membro) as extraido:
                conteudo = extraido.read(LIMITE_ARQUIVO_SQL + 1)
            if len(conteudo) != membro.size or len(conteudo) > LIMITE_ARQUIVO_SQL:
                raise Falha("membro_sql_invalido")
            alvo.write_bytes(conteudo)
    if digest_sql(destino) != SHA256_SQL:
        raise Falha("digest_sql_divergente")
    return destino


def baixar_sql_tarball(url: str, destino_extracao: Path) -> Path:
    if url != URL_TARBALL:
        raise Falha("origem_rtc_nao_aprovada")
    headers = {"User-Agent": "Orison-Elpis-RTC/2.0"}
    with build_opener(RedirecionamentoSeguro()).open(Request(url, headers=headers), timeout=60) as resposta:
        if resposta.status != 200 or resposta.geturl() != URL_TARBALL:
            raise Falha("origem_ou_resposta_rtc_invalida")
        bruto = resposta.read(LIMITE_TARBALL + 1)
    return extrair_sql_tarball(bruto, destino_extracao)


def publicada(diretorio: Path) -> tuple[str, int, str, str] | None:
    caminho = diretorio / BANCO
    if not caminho.is_file():
        return None
    try:
        with closing(sqlite3.connect(caminho.resolve().as_uri() + "?mode=ro", uri=True)) as conexao:
            linha = conexao.execute(
                "SELECT versao_base, versao_esquema, digest_sql, proveniencia FROM ELPIS_METADADOS"
            ).fetchone()
    except sqlite3.Error:
        return None
    return (str(linha[0]), int(linha[1]), str(linha[2]), str(linha[3])) if linha else None


def compilar_banco(conexao: sqlite3.Connection, pasta_sql: Path, proveniencia: str) -> dict[str, object]:
    bases, versoes, after, ultima_versao = localizar_migracoes(pasta_sql)
    conexao.executescript("PRAGMA foreign_keys = OFF; PRAGMA synchronous = OFF; PRAGMA journal_mode = MEMORY;")
    digest = digest_sql(pasta_sql)
    scripts = [pasta_sql / "criacao/beforeMigrate.sql", *bases, *versoes]
    for script in scripts:
        conexao.execute("PRAGMA foreign_keys = OFF;")
        sql = re.sub(
            r"PRAGMA\s+foreign_keys\s*=\s*(ON|1)\s*;",
            "PRAGMA foreign_keys = OFF;",
            script.read_text(encoding="utf-8"),
            flags=re.IGNORECASE,
        )
        conexao.executescript(sql)
    conexao.execute("PRAGMA foreign_keys = OFF;")
    conexao.executescript(after.read_text(encoding="utf-8"))

    # Preserve os vínculos oficiais: a Issue #19 não constitui migração validada.
    with conexao:
        corrigidos_issue_19 = 0
        versao_row = conexao.execute(
            "SELECT VRBD_VERSAO_BASE_DADO, VRBD_DATA FROM VERSAO_BASE_DADO ORDER BY VRBD_ID DESC LIMIT 1"
        ).fetchone()
        if not versao_row or str(versao_row[0]) != ultima_versao or not versao_row[1]:
            raise Falha("metadados_versao_sql_divergentes")
        versao_base = str(versao_row[0])
        data_base = validar_data(str(versao_row[1]).split()[0])
        conexao.execute(
            """CREATE TABLE IF NOT EXISTS ELPIS_METADADOS (
                   versao_base TEXT NOT NULL,
                   data_base TEXT NOT NULL,
                   versao_esquema INTEGER NOT NULL,
                   scripts_aplicados INTEGER NOT NULL,
                   corrigidos_issue_19 INTEGER NOT NULL,
                   digest_sql TEXT NOT NULL,
                   proveniencia TEXT NOT NULL
               )"""
        )
        conexao.execute("DELETE FROM ELPIS_METADADOS")
        conexao.execute(
            "INSERT INTO ELPIS_METADADOS VALUES (?, ?, ?, ?, ?, ?, ?)",
            (versao_base, data_base, VERSAO_ESQUEMA, len(scripts) + 1, corrigidos_issue_19, digest, proveniencia),
        )

    conexao.executescript("PRAGMA journal_mode = DELETE; PRAGMA foreign_keys = ON;")
    erros_fk = conexao.execute("PRAGMA foreign_key_check").fetchall()
    if erros_fk:
        raise Falha("integridade_fk_falhou", quantidade=len(erros_fk))
    if conexao.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
        raise Falha("integridade_sqlite_falhou")

    contagens = {
        tabela.lower(): conexao.execute(f"SELECT count(*) FROM {tabela}").fetchone()[0]
        for tabela in (
            "CLASSIFICACAO_TRIBUTARIA",
            "SITUACAO_TRIBUTARIA",
            "NBS",
            "LISTA_SERVICOS_LC_116",
            "CLASSIF_NBS_INDOP_LC",
            "INDICADOR_OPERACAO_IBS_CBS",
            "ATIVIDADE_SIMPLES_NACIONAL",
        )
    }
    return {
        "versao_base": versao_base,
        "data_base": data_base,
        "versao_esquema": VERSAO_ESQUEMA,
        "scripts_aplicados": len(scripts) + 1,
        "correcoes_aplicadas": {},
        "digest_sql": digest,
        "proveniencia": proveniencia,
        "ressalvas": ["anexos_oficiais_nao_reconciliados_issue_19"],
        "contagens": contagens,
    }


def atualizar(diretorio: Path, *, sql_dir: Path | None = None, url: str = URL_TARBALL, proveniencia: str | None = None, forcar: bool = False) -> dict:
    if url != URL_TARBALL:
        raise Falha("origem_rtc_nao_aprovada")
    if sql_dir is not None and not (proveniencia and proveniencia.strip()):
        raise Falha("proveniencia_sql_local_obrigatoria")
    origem = f"local:{proveniencia.strip()}" if sql_dir is not None else f"oficial:{REVISAO_OFICIAL}:sha256:{SHA256_TARBALL}"
    with travar(diretorio, "atualizar-rtc.lock"):
        with tempfile.TemporaryDirectory(prefix=".rtc-carga-", dir=diretorio) as pasta_temp:
            temp = Path(pasta_temp)
            origem_sql = sql_dir.expanduser().resolve() if sql_dir is not None else baixar_sql_tarball(url, temp / "src")
            # Compile uma cópia estável; a origem local não pode mudar entre digest e execução.
            if sql_dir is not None:
                localizar_migracoes(origem_sql)
                shutil.copytree(origem_sql, temp / "sql-local")
                origem_sql = temp / "sql-local"
            _, _, _, ultima_versao = localizar_migracoes(origem_sql)
            digest = digest_sql(origem_sql)
            if not forcar and publicada(diretorio) == (ultima_versao, VERSAO_ESQUEMA, digest, origem):
                return {
                    "resultado": "JA_ATUALIZADA",
                    "versao_base": ultima_versao,
                    "versao_esquema": VERSAO_ESQUEMA,
                    "digest_sql": digest,
                    "proveniencia": origem,
                }
            caminho_banco = temp / BANCO
            with closing(sqlite3.connect(caminho_banco)) as conexao:
                resumo = compilar_banco(conexao, origem_sql, origem)
            tamanho = caminho_banco.stat().st_size
            with caminho_banco.open("rb") as arq:
                os.fsync(arq.fileno())
            os.replace(caminho_banco, diretorio / BANCO)
            fd = os.open(diretorio, os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    return {"resultado": "ATUALIZADA", "bytes_sqlite": tamanho, **resumo}


@contextmanager
def ler_banco(diretorio: Path):
    caminho = diretorio / BANCO
    if not caminho.is_file():
        raise Falha("base_rtc_ausente")
    with closing(sqlite3.connect(caminho.resolve().as_uri() + "?mode=ro", uri=True)) as conexao:
        conexao.row_factory = sqlite3.Row
        try:
            meta = conexao.execute("SELECT versao_esquema, digest_sql, proveniencia FROM ELPIS_METADADOS").fetchone()
        except sqlite3.Error:
            raise Falha("base_rtc_requer_reconstrucao") from None
        if meta is None or meta[0] != VERSAO_ESQUEMA or not meta[1] or not meta[2]:
            raise Falha("base_rtc_requer_reconstrucao")
        yield conexao


def reducoes_por_classificacao(conexao: sqlite3.Connection, cltr_id: int, data_ref: str) -> dict[str, float]:
    linhas = conexao.execute(
        """SELECT t.TBTO_SIGLA AS sigla, p.PERE_VALOR AS valor
             FROM PERCENTUAL_REDUCAO p
             JOIN TRIBUTO t ON t.TBTO_ID = p.PERE_TBTO_ID
            WHERE p.PERE_CLTR_ID = ?
              AND ? BETWEEN p.PERE_INICIO_VIGENCIA AND COALESCE(p.PERE_FIM_VIGENCIA, ?)
            ORDER BY t.TBTO_ID""",
        (cltr_id, data_ref, data_ref),
    ).fetchall()
    return {str(linha["sigla"]): float(linha["valor"]) for linha in linhas}


def fundamentacoes_por_classificacao(conexao: sqlite3.Connection, cltr_id: int, data_ref: str) -> list[dict[str, str]]:
    linhas = conexao.execute(
        """SELECT fl.FDLG_TEXTO_CURTO AS texto_curto, fl.FDLG_TEXTO AS texto
             FROM FUNDAMENTACAO_CLASSIFICACAO fc
             JOIN FUNDAMENTACAO_LEGAL fl ON fl.FDLG_ID = fc.FDCL_FDLG_ID
            WHERE fc.FDCL_CLTR_ID = ?
              AND ? BETWEEN fc.FDCL_INICIO_VIGENCIA AND COALESCE(fc.FDCL_FIM_VIGENCIA, ?)
              AND ? BETWEEN fl.FDLG_INICIO_VIGENCIA AND COALESCE(fl.FDLG_FIM_VIGENCIA, ?)
            ORDER BY fl.FDLG_ID""",
        (cltr_id, data_ref, data_ref, data_ref, data_ref),
    ).fetchall()
    return [{"referencia": str(l["texto_curto"] or ""), "texto": str(l["texto"] or "")} for l in linhas]


def anexos_nbs_aplicavel(conexao: sqlite3.Connection, nbs_cd: str, cltr_id: int, data_ref: str) -> list[dict[str, object]]:
    # Correção da Issue #7: NBSA_NBS_CD pode ter 5, 6 ou 9 dígitos (prefixo da NBS de 9 dígitos).
    linhas = conexao.execute(
        """SELECT n.NBSA_ID AS id, n.NBSA_NBS_CD AS prefixo_nbs, n.NBSA_ANXO_ID AS anexo_id,
                  a.ANXO_NUMERO AS anexo_numero, a.ANXO_NUMERO_ITEM AS anexo_item,
                  a.ANXO_TEXTO_ITEM AS anexo_texto
             FROM NBS_APLICAVEL n
             LEFT JOIN ANEXO a ON a.ANXO_ID = n.NBSA_ANXO_ID
             LEFT JOIN EXCECAO_NBS_APLICAVEL e ON e.ENBS_NBSA_ID = n.NBSA_ID
                   AND substr(?, 1, length(e.ENBS_NBS_CD)) = e.ENBS_NBS_CD
                   AND ? BETWEEN e.ENBS_INICIO_VIGENCIA AND COALESCE(e.ENBS_FIM_VIGENCIA, ?)
            WHERE n.NBSA_CLTR_ID = ?
              AND substr(?, 1, length(n.NBSA_NBS_CD)) = n.NBSA_NBS_CD
              AND ? BETWEEN n.NBSA_INICIO_VIGENCIA AND COALESCE(n.NBSA_FIM_VIGENCIA, ?)
              AND e.ENBS_ID IS NULL
            ORDER BY n.NBSA_ID""",
        (nbs_cd, data_ref, data_ref, cltr_id, nbs_cd, data_ref, data_ref),
    ).fetchall()
    return [
        {
            "prefixo_nbs": str(l["prefixo_nbs"]),
            "anexo_id": l["anexo_id"],
            "anexo_numero": l["anexo_numero"],
            "anexo_item": l["anexo_item"],
            "anexo_texto": l["anexo_texto"],
        }
        for l in linhas
    ]


def enquadrar(conexao: sqlite3.Connection, args: argparse.Namespace) -> dict[str, object]:
    data_ref = validar_data(args.data)
    item_lc116 = formatar_item_lc116(args.item_lc116)
    nbs_filtro = args.nbs.strip() if args.nbs else None
    cclasstrib_filtro = args.cclasstrib.strip() if args.cclasstrib else None
    cindop_filtro = args.cindop.strip() if args.cindop else None

    if not any((item_lc116, nbs_filtro, cclasstrib_filtro, cindop_filtro)):
        raise Falha("informe_um_filtro_enquadramento")

    condicoes = [
        "? BETWEEN l.CNIL_INICIO_VIGENCIA AND COALESCE(l.CNIL_FIM_VIGENCIA, ?)",
        "? BETWEEN nbs.NBS_INICIO_VIGENCIA AND COALESCE(nbs.NBS_FIM_VIGENCIA, ?)",
        "? BETWEEN io.IOIC_INICIO_VIGENCIA AND COALESCE(io.IOIC_FIM_VIGENCIA, ?)",
        "? BETWEEN ct.CLTR_INICIO_VIGENCIA AND COALESCE(ct.CLTR_FIM_VIGENCIA, ?)",
        "st.SITR_IND_GIBSCBS = 1",
        "? BETWEEN st.SITR_INICIO_VIGENCIA AND COALESCE(st.SITR_FIM_VIGENCIA, ?)",
        """EXISTS (
               SELECT 1 FROM TRIBUTO_SITUACAO_TRIBUTARIA tst
                WHERE tst.TRST_SITR_ID = st.SITR_ID
                  AND tst.TRST_TBTO_ID IN (2, 3, 4)
                  AND ? BETWEEN tst.TRST_INICIO_VIGENCIA AND COALESCE(tst.TRST_FIM_VIGENCIA, ?)
           )""",
    ]
    parametros: list[object] = [data_ref] * 12

    if item_lc116:
        condicoes.append("l.CNIL_LSLC_CD = ?")
        parametros.append(item_lc116)
    if nbs_filtro:
        condicoes.append("l.CNIL_NBS_CD = ?")
        parametros.append(nbs_filtro)
    if cclasstrib_filtro:
        condicoes.append("ct.CLTR_CD = ?")
        parametros.append(cclasstrib_filtro)
    if cindop_filtro:
        condicoes.append("io.IOIC_CD = ?")
        parametros.append(cindop_filtro)

    sql = f"""
        SELECT l.CNIL_LSLC_CD AS item_lc116,
               lc.LSLC_DESCRICAO AS item_lc116_descricao,
               l.CNIL_NBS_CD AS nbs,
               nbs.NBS_DESCRICAO AS nbs_descricao,
               st.SITR_CD AS cst,
               st.SITR_DESCRICAO AS cst_descricao,
               ct.CLTR_ID AS cltr_id,
               ct.CLTR_CD AS cclasstrib,
               ct.CLTR_DESCRICAO AS cclasstrib_descricao,
               ct.CLTR_TIPO_ALIQUOTA AS tipo_aliquota,
               ct.CLTR_TPRBSN AS tprbsn,
               io.IOIC_CD AS cindop,
               io.IOIC_TIPO_OPERACAO AS tipo_operacao,
               io.IOIC_LOCAL_INCIDENCIA AS local_incidencia,
               io.IOIC_CD_LOCAL_INCIDENCIA AS codigo_local_incidencia,
               io.IOIC_CD_LOCAL_FORNECIMENTO_DFE AS codigo_local_fornecimento,
               l.CNIL_IN_PS_ONEROSA AS prestacao_onerosa,
               l.CNIL_IN_ADQ_EXTERIOR AS adquirente_exterior
          FROM CLASSIF_NBS_INDOP_LC l
          JOIN LISTA_SERVICOS_LC_116 lc ON lc.LSLC_CD = l.CNIL_LSLC_CD
          JOIN NBS nbs ON nbs.NBS_CD = l.CNIL_NBS_CD
          JOIN INDICADOR_OPERACAO_IBS_CBS io ON io.IOIC_ID = l.CNIL_IOIC_ID
          JOIN CLASSIFICACAO_TRIBUTARIA ct ON ct.CLTR_ID = l.CNIL_CLTR_ID
          JOIN SITUACAO_TRIBUTARIA st ON st.SITR_ID = ct.CLTR_SITR_ID
         WHERE {' AND '.join(condicoes)}
         ORDER BY l.CNIL_LSLC_CD, l.CNIL_NBS_CD, ct.CLTR_CD, io.IOIC_CD
         LIMIT ?
    """
    linhas = conexao.execute(sql, (*parametros, args.limite)).fetchall()

    combinacoes = []
    for linha in linhas:
        cltr_id = int(linha["cltr_id"])
        nbs_cd = str(linha["nbs"])
        cod_inc = int(linha["codigo_local_incidencia"]) if linha["codigo_local_incidencia"] is not None else None
        cod_forn = int(linha["codigo_local_fornecimento"]) if linha["codigo_local_fornecimento"] is not None else None
        combinacoes.append(
            {
                "item_lc116": str(linha["item_lc116"]),
                "item_lc116_descricao": str(linha["item_lc116_descricao"]),
                "nbs": nbs_cd,
                "nbs_descricao": str(linha["nbs_descricao"]),
                "cst": str(linha["cst"]),
                "cst_descricao": str(linha["cst_descricao"]),
                "cclasstrib": str(linha["cclasstrib"]),
                "cclasstrib_descricao": str(linha["cclasstrib_descricao"]),
                "tipo_aliquota": str(linha["tipo_aliquota"] or "Padrão"),
                "tprbsn": linha["tprbsn"],
                "cindop": str(linha["cindop"]),
                "tipo_operacao": str(linha["tipo_operacao"]),
                "local_incidencia": str(linha["local_incidencia"] or LOCAIS_INCIDENCIA.get(cod_inc, "")),
                "codigo_local_incidencia": cod_inc,
                "codigo_local_fornecimento": cod_forn,
                "local_fornecimento": LOCAIS_FORNECIMENTO.get(cod_forn),
                "prestacao_onerosa": bool(linha["prestacao_onerosa"]),
                "adquirente_exterior": bool(linha["adquirente_exterior"]),
                "reducoes_percentuais": reducoes_por_classificacao(conexao, cltr_id, data_ref),
                "anexos_aplicaveis": anexos_nbs_aplicavel(conexao, nbs_cd, cltr_id, data_ref),
                "fundamentacoes": fundamentacoes_por_classificacao(conexao, cltr_id, data_ref),
            }
        )

    # Se a busca filtrou apenas NBS ou cClassTrib fora da matriz LC 116 (ex.: Educação 122011000 / 200028),
    # expõe também os vínculos diretos de NBS_APLICAVEL com casamento por prefixo (Issues #7, #11, #12); conserva os anexos da origem.
    vinculos_nbs_aplicavel = []
    if nbs_filtro or cclasstrib_filtro:
        cond_nbs = [
            "? BETWEEN n.NBSA_INICIO_VIGENCIA AND COALESCE(n.NBSA_FIM_VIGENCIA, ?)",
            "? BETWEEN ct.CLTR_INICIO_VIGENCIA AND COALESCE(ct.CLTR_FIM_VIGENCIA, ?)",
            "st.SITR_IND_GIBSCBS = 1",
            "? BETWEEN st.SITR_INICIO_VIGENCIA AND COALESCE(st.SITR_FIM_VIGENCIA, ?)",
            "? BETWEEN nbs.NBS_INICIO_VIGENCIA AND COALESCE(nbs.NBS_FIM_VIGENCIA, ?)",
            "length(nbs.NBS_CD) = 9",
            "e.ENBS_ID IS NULL",
            """EXISTS (
                   SELECT 1 FROM TRIBUTO_SITUACAO_TRIBUTARIA tst
                    WHERE tst.TRST_SITR_ID = st.SITR_ID
                      AND tst.TRST_TBTO_ID IN (2, 3, 4)
                      AND ? BETWEEN tst.TRST_INICIO_VIGENCIA AND COALESCE(tst.TRST_FIM_VIGENCIA, ?)
               )""",
        ]
        params_nbs: list[object] = [data_ref, data_ref, data_ref, data_ref, data_ref, data_ref, data_ref, data_ref, data_ref, data_ref, data_ref, data_ref]
        if nbs_filtro:
            cond_nbs.append("nbs.NBS_CD = ?")
            params_nbs.append(nbs_filtro)
        if cclasstrib_filtro:
            cond_nbs.append("ct.CLTR_CD = ?")
            params_nbs.append(cclasstrib_filtro)
        sql_nbs = f"""
            SELECT DISTINCT nbs.NBS_CD AS nbs, nbs.NBS_DESCRICAO AS nbs_descricao,
                   n.NBSA_NBS_CD AS prefixo_nbs, st.SITR_CD AS cst, ct.CLTR_ID AS cltr_id,
                   ct.CLTR_CD AS cclasstrib, ct.CLTR_DESCRICAO AS cclasstrib_descricao,
                   n.NBSA_ANXO_ID AS anexo_id, a.ANXO_NUMERO AS anexo_numero,
                   a.ANXO_NUMERO_ITEM AS anexo_item, a.ANXO_TEXTO_ITEM AS anexo_texto
              FROM NBS_APLICAVEL n
              JOIN NBS nbs ON substr(nbs.NBS_CD, 1, length(n.NBSA_NBS_CD)) = n.NBSA_NBS_CD
              JOIN CLASSIFICACAO_TRIBUTARIA ct ON ct.CLTR_ID = n.NBSA_CLTR_ID
              JOIN SITUACAO_TRIBUTARIA st ON st.SITR_ID = ct.CLTR_SITR_ID
              LEFT JOIN ANEXO a ON a.ANXO_ID = n.NBSA_ANXO_ID
              LEFT JOIN EXCECAO_NBS_APLICAVEL e ON e.ENBS_NBSA_ID = n.NBSA_ID
                    AND substr(nbs.NBS_CD, 1, length(e.ENBS_NBS_CD)) = e.ENBS_NBS_CD
                    AND ? BETWEEN e.ENBS_INICIO_VIGENCIA AND COALESCE(e.ENBS_FIM_VIGENCIA, ?)
             WHERE {' AND '.join(cond_nbs)}
             ORDER BY nbs.NBS_CD, ct.CLTR_CD
             LIMIT ?
        """
        for l in conexao.execute(sql_nbs, (*params_nbs, args.limite)).fetchall():
            vinculos_nbs_aplicavel.append(
                {
                    "nbs": str(l["nbs"]),
                    "nbs_descricao": str(l["nbs_descricao"]),
                    "prefixo_nbs": str(l["prefixo_nbs"]),
                    "cst": str(l["cst"]),
                    "cclasstrib": str(l["cclasstrib"]),
                    "cclasstrib_descricao": str(l["cclasstrib_descricao"]),
                    "anexo_id": l["anexo_id"],
                    "anexo_numero": l["anexo_numero"],
                    "anexo_item": l["anexo_item"],
                    "anexo_texto": l["anexo_texto"],
                    "reducoes_percentuais": reducoes_por_classificacao(conexao, int(l["cltr_id"]), data_ref),
                }
            )

    data_sn = data_ref
    atividades_sn = [
        {
            "cativ_sn": str(l["ATSN_CATIVSN"]),
            "descricao": str(l["ATSN_DESCRICAO"]),
            "anexo_sem_fator_r": l["ATSN_ANEXO_SEM_FATOR_R"],
            "anexo_com_fator_r": l["ATSN_ANEXO_COM_FATOR_R"],
            "iss_no_simples": bool(l["ATSN_IN_ISS_NO_SIMPLES"]),
            "admite_beneficio_municipal": bool(l["ATSN_IN_ADMITE_BENEFICIO_MUNICIPAL"]),
        }
        for l in conexao.execute(
            """SELECT a.ATSN_CATIVSN, a.ATSN_DESCRICAO, a.ATSN_ANEXO_SEM_FATOR_R,
                      a.ATSN_ANEXO_COM_FATOR_R, a.ATSN_IN_ISS_NO_SIMPLES,
                      a.ATSN_IN_ADMITE_BENEFICIO_MUNICIPAL
                 FROM ATIVIDADE_SIMPLES_NACIONAL a
                 JOIN TIPO_DFE_ATIVIDADE_SIMPLES_NACIONAL d ON d.TDAS_ATSN_ID = a.ATSN_ID
                WHERE d.TDAS_TPDF_ID = 10
                  AND ? BETWEEN a.ATSN_INICIO_VIGENCIA AND COALESCE(a.ATSN_FIM_VIGENCIA, ?)
                  AND ? BETWEEN d.TDAS_INICIO_VIGENCIA AND COALESCE(d.TDAS_FIM_VIGENCIA, ?)
                ORDER BY a.ATSN_ORDEM""",
            (data_sn, data_sn, data_sn, data_sn),
        ).fetchall()
    ]

    versao_row = conexao.execute("SELECT versao_base, digest_sql, proveniencia FROM ELPIS_METADADOS").fetchone()
    resposta: dict[str, object] = {
        "resultado": "CONSULTADO",
        "versao_base": str(versao_row[0]) if versao_row else None,
        "digest_sql": versao_row[1] if versao_row else None,
        "proveniencia": versao_row[2] if versao_row else None,
        "data_referencia": data_ref,
        "combinacoes": combinacoes,
        "vinculos_nbs_aplicavel": vinculos_nbs_aplicavel,
        "atividades_nfse_simples_nacional": atividades_sn,
    }
    if all((item_lc116, nbs_filtro, cclasstrib_filtro, cindop_filtro)):
        resposta["combinacao_valida"] = bool(combinacoes)
    return resposta


def calcular_base_unificada_nfse(
    *,
    ano_fato_gerador: int,
    valor_servico: Decimal,
    desconto_incondicional: Decimal = ZERO,
    iss: Decimal = ZERO,
    pis: Decimal = ZERO,
    cofins: Decimal = ZERO,
    op_simp_nac: int = 1,
    reg_ap_sn: int | None = None,
    situacao: str = "padrao",
    documentos_ajuste: list[dict[str, object]] | None = None,
    locacao: dict[str, object] | None = None,
) -> dict[str, object]:
    if ano_fato_gerador < ANO_INICIO_RTC:
        raise Falha("ano_anterior_inicio_rtc", ano=ano_fato_gerador)

    avisos: list[str] = []
    erros: list[dict[str, str]] = []
    docs = documentos_ajuste or []

    if situacao == "locacao9903" and not isinstance(locacao, dict):
        raise Falha("locacao_obrigatoria_em_locacao9903")

    if op_simp_nac in (3, 4) and reg_ap_sn is None:
        erros.append({"codigo": "EXXX-REGAP", "mensagem": "Campo regApIBSCBSSN obrigatório para optante do Simples Nacional"})
    if op_simp_nac == 1 and reg_ap_sn is not None:
        erros.append({"codigo": "EXXX-REGAP", "mensagem": "Campo regApIBSCBSSN proibido para não optante do Simples Nacional"})
    if op_simp_nac in (2, 3, 4) and situacao == "locacao9903":
        erros.append({"codigo": "EXXX-LOC-SN", "mensagem": "Locação de imóveis incompatível com optante do Simples Nacional"})

    docs_validos: list[dict[str, object]] = []
    for doc in docs:
        tipo = str(doc.get("tpAjusteBC") or "").strip()
        if tipo not in TIPOS_AJUSTE_CONHECIDOS:
            avisos.append(f"Tipo de ajuste '{tipo}' desconhecido: documento ignorado")
            continue
        if tipo == "199" and not str(doc.get("xTpAjusteBC") or "").strip():
            erros.append({"codigo": "LEIAUTE-XTP", "mensagem": "Campo xTpAjusteBC obrigatório para tipo de ajuste 199"})
            continue
        docs_validos.append(doc)

    if op_simp_nac == 2:
        avisos.append("E1302: Operação MEI: bases de cálculo não aplicáveis")
        if docs:
            erros.append({"codigo": "E0436", "mensagem": "Documentos de ajuste não são permitidos para MEI"})
        return {"base_rg": None, "base_sn": None, "avisos": avisos, "erros": erros}

    if situacao == "locacao9903":
        if docs:
            avisos.append("Documentos de ajuste ignorados em contexto de locação de imóveis")
        soma_ibs_cbs = ZERO
        soma_parceiro = ZERO
    else:
        if locacao is not None:
            avisos.append("Grupo locacao ignorado fora de contexto de locação de imóveis")
        soma_ibs_cbs = sum(
            (decimal_seguro(d.get("vAjusteAplic", "0"), "vAjusteAplic") for d in docs_validos if str(d.get("tpAjusteBC")) in TIPOS_AJUSTE_IBS_CBS),
            ZERO,
        )
        soma_parceiro = sum(
            (decimal_seguro(d.get("vAjusteAplic", "0"), "vAjusteAplic") for d in docs_validos if str(d.get("tpAjusteBC")) in TIPOS_AJUSTE_SN),
            ZERO,
        )

    if soma_ibs_cbs > ZERO and soma_ibs_cbs >= valor_servico:
        erros.append(
            {
                "codigo": "E1534",
                "mensagem": f"Soma dos ajustes ({texto2(soma_ibs_cbs)}) excede ou iguala o valor do serviço ({texto2(valor_servico)})",
            }
        )

    deduz_iss = iss if ano_fato_gerador < ANO_EXTINCAO_ISSQN else ZERO
    deduz_pis = pis if ano_fato_gerador < ANO_EXTINCAO_PIS_COFINS else ZERO
    deduz_cofins = cofins if ano_fato_gerador < ANO_EXTINCAO_PIS_COFINS else ZERO

    if situacao == "locacao9903" and isinstance(locacao, dict):
        fator = percentual(locacao.get("pCopropriedade", "100"), "pCopropriedade") / CEM
        v_tot_oper = decimal_seguro(locacao.get("vTotOper", valor_servico), "vTotOper")
        v_desc_tot = decimal_seguro(locacao.get("vDescIncondTot", desconto_incondicional), "vDescIncondTot")
        v_ajuste_loc = decimal_seguro(locacao.get("somaAjustesLocImoveis", "0"), "somaAjustesLocImoveis")
        base_rg_exata = (fator * v_tot_oper) - (fator * v_desc_tot) - (fator * v_ajuste_loc) - deduz_pis - deduz_cofins
    else:
        base_rg_exata = valor_servico - desconto_incondicional - soma_ibs_cbs - deduz_iss - deduz_pis - deduz_cofins

    if base_rg_exata < ZERO:
        raise Falha("base_calculo_invalida", codigos=["BASE-NEGATIVA"])
    base_rg_final = arred2(base_rg_exata)

    base_sn_final: Decimal | None = None
    if op_simp_nac in (3, 4) and reg_ap_sn is not None:
        if situacao == "locacao9903" and isinstance(locacao, dict):
            fator = percentual(locacao.get("pCopropriedade", "100"), "pCopropriedade") / CEM
            v_tot_oper = decimal_seguro(locacao.get("vTotOper", valor_servico), "vTotOper")
            v_desc_tot = decimal_seguro(locacao.get("vDescIncondTot", desconto_incondicional), "vDescIncondTot")
            base_sn_exata = (fator * v_tot_oper) - (fator * v_desc_tot) - soma_ibs_cbs
        else:
            base_sn_exata = valor_servico - desconto_incondicional - soma_ibs_cbs
        if situacao == "salao-parceiro" and reg_ap_sn != 3:
            base_sn_exata -= soma_parceiro
        base_sn_final = arred2(base_sn_exata)
        if base_sn_exata < ZERO:
            erros.append({"codigo": "BASE-NEGATIVA", "mensagem": f"Base de cálculo SN negativa: {texto2(base_sn_final)}"})

    if op_simp_nac == 4:
        avisos.append("Optante pendente: cálculo realizado com ressalva")

    if erros:
        raise Falha("base_calculo_invalida", codigos=[e["codigo"] for e in erros])
    return {
        "base_rg": base_rg_final,
        "base_sn": base_sn_final,
        "avisos": avisos,
        "erros": erros,
    }


def aliquotas_referencia(conexao: sqlite3.Connection, data_ref: str) -> dict[int, Decimal]:
    data_ref = validar_data(data_ref)
    linhas = conexao.execute(
        """SELECT ALRE_TBTO_ID AS tbto_id, ALRE_VALOR AS valor
             FROM ALIQUOTA_REFERENCIA
            WHERE ? BETWEEN ALRE_INICIO_VIGENCIA AND COALESCE(ALRE_FIM_VIGENCIA, ?)""",
        (data_ref, data_ref),
    ).fetchall()
    mapa = {int(l["tbto_id"]): Decimal(str(l["valor"])) for l in linhas}
    if any(sum(int(l["tbto_id"]) == t for l in linhas) != 1 for t in (2, 3, 4)):
        raise Falha("aliquota_referencia_sem_vigencia_ou_ambigua", data=data_ref)
    return {t: mapa[t] for t in (2, 3, 4)}


def calcular_item_regime_regular(
    *,
    v_bc_entrada: Decimal,
    p_cbs_nom: Decimal,
    p_ibs_uf_nom: Decimal,
    p_ibs_mun_nom: Decimal,
    red_cbs: Decimal = ZERO,
    red_ibs_uf: Decimal = ZERO,
    red_ibs_mun: Decimal = ZERO,
    p_redutor_gov: Decimal = ZERO,
    tp_ente_gov: int | None = None,
    p_dif_cbs: Decimal = ZERO,
    p_dif_ibs_uf: Decimal = ZERO,
    p_dif_ibs_mun: Decimal = ZERO,
    data_ref: str | None = None,
) -> dict[str, object]:
    for nome, valor in (("red_cbs", red_cbs), ("red_ibs_uf", red_ibs_uf), ("red_ibs_mun", red_ibs_mun), ("p_redutor_gov", p_redutor_gov), ("p_dif_cbs", p_dif_cbs), ("p_dif_ibs_uf", p_dif_ibs_uf), ("p_dif_ibs_mun", p_dif_ibs_mun)):
        percentual(valor, nome)
    if v_bc_entrada < ZERO:
        raise Falha("base_calculo_invalida", codigos=["BASE-NEGATIVA"])
    validar_compra_publica(tp_ente_gov, data_ref)
    # ADR003: vBC arredondada a 2 casas antes de multiplicar; alíquotas e alíquotas efetivas a 4 casas.
    v_bc = arred2(v_bc_entrada)
    p_cbs = arred4(p_cbs_nom)
    p_ibs_uf = arred4(p_ibs_uf_nom)
    p_ibs_mun = arred4(p_ibs_mun_nom)

    fator_gov = (CEM - p_redutor_gov) / CEM
    efet_cbs_base = arred4(p_cbs * ((CEM - red_cbs) / CEM) * fator_gov)
    efet_ibs_uf_base = arred4(p_ibs_uf * ((CEM - red_ibs_uf) / CEM) * fator_gov)
    efet_ibs_mun_base = arred4(p_ibs_mun * ((CEM - red_ibs_mun) / CEM) * fator_gov)

    compra_gov = None
    if tp_ente_gov is not None:
        v_gov_cbs = arred2(v_bc * efet_cbs_base / CEM)
        v_gov_ibs_uf = arred2(v_bc * efet_ibs_uf_base / CEM)
        v_gov_ibs_mun = arred2(v_bc * efet_ibs_mun_base / CEM)
        compra_gov = {
            "tpEnteGov": tp_ente_gov,
            "pRedutor": texto2(p_redutor_gov),
            "pAliqCBS": texto_aliquota(efet_cbs_base),
            "vTribCBS": texto2(v_gov_cbs),
            "pAliqIBSUF": texto_aliquota(efet_ibs_uf_base),
            "vTribIBSUF": texto2(v_gov_ibs_uf),
            "pAliqIBSMun": texto_aliquota(efet_ibs_mun_base),
            "vTribIBSMun": texto2(v_gov_ibs_mun),
        }

    if tp_ente_gov == 1:
        # Compra da União (T5): grupo principal desloca IBS para CBS.
        efet_cbs = arred4(efet_cbs_base + efet_ibs_uf_base + efet_ibs_mun_base)
        efet_ibs_uf = ZERO
        efet_ibs_mun = ZERO
    else:
        efet_cbs = efet_cbs_base
        efet_ibs_uf = efet_ibs_uf_base
        efet_ibs_mun = efet_ibs_mun_base

    def apurar_tributo(aliquota_nom: Decimal, red_pct: Decimal, aliquota_efet: Decimal, p_dif_pct: Decimal) -> tuple[Decimal, dict[str, object]]:
        exato = v_bc * (aliquota_efet / CEM)
        calculado = arred2(exato)
        bloco: dict[str, object] = {
            "pAliq": texto_aliquota(aliquota_nom),
            "pAliqEfet": texto_aliquota(aliquota_efet),
        }
        if red_pct > ZERO or tp_ente_gov is not None:
            bloco["gRed"] = {
                "pRedAliq": texto2(red_pct),
                "pAliqEfet": texto_aliquota(aliquota_efet),
            }
        if p_dif_pct > ZERO:
            p_dif_pub = arred4(p_dif_pct)
            v_dif = arred2(exato * (p_dif_pub / CEM))
            devido = max(ZERO, calculado - v_dif)
            bloco["gDif"] = {"pDif": texto_aliquota(p_dif_pub), "vDif": texto2(v_dif)}
        else:
            devido = calculado
        bloco["vTribCalc"] = texto2(calculado)
        bloco["vTrib"] = texto2(devido)
        return devido, bloco

    v_cbs, g_cbs = apurar_tributo(p_cbs, red_cbs, efet_cbs, p_dif_cbs)
    v_ibs_uf, g_ibs_uf = apurar_tributo(p_ibs_uf, red_ibs_uf, efet_ibs_uf, p_dif_ibs_uf)
    v_ibs_mun, g_ibs_mun = apurar_tributo(p_ibs_mun, red_ibs_mun, efet_ibs_mun, p_dif_ibs_mun)

    # Invariante ADR003 (Issues #3 e #10): vIBS é a soma exata das parcelas publicadas vIBSUF + vIBSMun.
    v_ibs = v_ibs_uf + v_ibs_mun

    return {
        "vBC": v_bc,
        "vCBS": v_cbs,
        "vIBSUF": v_ibs_uf,
        "vIBSMun": v_ibs_mun,
        "vIBS": v_ibs,
        "gIBSCBS": {
            "vBC": texto2(v_bc),
            "gCBS": {"pCBS": g_cbs["pAliq"], "vCBS": texto2(v_cbs), **({"gRed": g_cbs["gRed"]} if "gRed" in g_cbs else {}), **({"gDif": g_cbs["gDif"]} if "gDif" in g_cbs else {})},
            "gIBSUF": {"pIBSUF": g_ibs_uf["pAliq"], "vIBSUF": texto2(v_ibs_uf), **({"gRed": g_ibs_uf["gRed"]} if "gRed" in g_ibs_uf else {}), **({"gDif": g_ibs_uf["gDif"]} if "gDif" in g_ibs_uf else {})},
            "gIBSMun": {"pIBSMun": g_ibs_mun["pAliq"], "vIBSMun": texto2(v_ibs_mun), **({"gRed": g_ibs_mun["gRed"]} if "gRed" in g_ibs_mun else {}), **({"gDif": g_ibs_mun["gDif"]} if "gDif" in g_ibs_mun else {})},
            "vIBS": texto2(v_ibs),
            **({"gTribCompraGov": compra_gov} if compra_gov else {}),
        },
    }


def escolher_par_aliquotas_sn(
    conexao: sqlite3.Connection,
    *,
    data_ref: str,
    cativ_sn: str,
    fator_r: bool | None,
    impedimento_sublimite: bool,
    fatos: dict[str, int],
) -> dict[str, object]:
    data_sn = validar_data(data_ref)
    codigo = f"0{cativ_sn}" if len(cativ_sn) == 1 and cativ_sn.isdigit() else cativ_sn
    atividade = conexao.execute(
        """SELECT ATSN_ID, ATSN_CATIVSN, ATSN_DESCRICAO, ATSN_ANEXO_SEM_FATOR_R,
                  ATSN_ANEXO_COM_FATOR_R, ATSN_IN_NAO_TRIBUTAVEL,
                  ATSN_IN_ISS_NO_SIMPLES, ATSN_IN_ADMITE_BENEFICIO_MUNICIPAL
             FROM ATIVIDADE_SIMPLES_NACIONAL
            WHERE ATSN_CATIVSN = ?
              AND ? BETWEEN ATSN_INICIO_VIGENCIA AND COALESCE(ATSN_FIM_VIGENCIA, ?)""",
        (codigo, data_sn, data_sn),
    ).fetchone()
    if atividade is None:
        return {"admissivel": False, "anexo": None, "tipo_aliquota": None, "regra": "ATIVIDADE_DESCONHECIDA"}

    vinculo = conexao.execute(
        """SELECT count(*) FROM TIPO_DFE_ATIVIDADE_SIMPLES_NACIONAL
            WHERE TDAS_ATSN_ID = ? AND TDAS_TPDF_ID = 10
              AND ? BETWEEN TDAS_INICIO_VIGENCIA AND COALESCE(TDAS_FIM_VIGENCIA, ?)""",
        (atividade["ATSN_ID"], data_sn, data_sn),
    ).fetchone()[0]
    if not vinculo:
        return {"admissivel": False, "anexo": None, "tipo_aliquota": None, "regra": "DOCUMENTO"}

    anexo_sem = atividade["ATSN_ANEXO_SEM_FATOR_R"]
    anexo_com = atividade["ATSN_ANEXO_COM_FATOR_R"]
    if anexo_sem is None and anexo_com is None:
        return {"admissivel": True, "anexo": None, "tipo_aliquota": "SEM_ALIQUOTA", "regra": "ATIVIDADE_NAO_TRIBUTADA"}

    if anexo_com is not None:
        if fator_r is None:
            raise Falha("fator_r_obrigatorio_atividade_09", cativ_sn=codigo)
        anexo = str(anexo_com if fator_r else anexo_sem)
    else:
        anexo = str(anexo_sem)

    if anexo in ("I", "II"):
        return {"admissivel": True, "anexo": anexo, "tipo_aliquota": "PAR_UNICO", "regra": "ANEXO_SEM_ISS"}

    situacoes = conexao.execute(
        """SELECT SIPA_CAMPO, SIPA_VALOR, SIPA_REGRA, SIPA_TIPO_ALIQUOTA
             FROM SITUACAO_ISS_PAR_ALIQUOTA_SIMPLES_NACIONAL
            WHERE ? BETWEEN SIPA_INICIO_VIGENCIA AND COALESCE(SIPA_FIM_VIGENCIA, ?)
            ORDER BY SIPA_ORDEM, SIPA_ID""",
        (data_sn, data_sn),
    ).fetchall()

    def buscar_regra(nome_regra: str) -> tuple[str, str] | None:
        for s in situacoes:
            if s["SIPA_REGRA"] == nome_regra and fatos.get(str(s["SIPA_CAMPO"])) == int(s["SIPA_VALOR"]):
                return str(s["SIPA_REGRA"]), str(s["SIPA_TIPO_ALIQUOTA"])
        return None

    regra, tipo = "PADRAO", "COM_REDISTRIBUICAO"
    if impedimento_sublimite:
        regra, tipo = "ISS_FORA_DO_SIMPLES", "SEM_REDISTRIBUICAO"
    elif achado := buscar_regra("ISS_FORA_DO_SIMPLES"):
        regra, tipo = achado
    elif not bool(atividade["ATSN_IN_ISS_NO_SIMPLES"]):
        regra, tipo = "ATIVIDADE_SEM_ISS", "SEM_REDISTRIBUICAO"
    else:
        for candidata in ("ISS_NAO_INCIDE", "ISENCAO_MUNICIPAL", "ISS_RETIDO"):
            if achado := buscar_regra(candidata):
                regra, tipo = achado
                break

    return {
        "admissivel": True,
        "cativ_sn": codigo,
        "anexo": anexo,
        "tipo_aliquota": tipo,
        "regra": regra,
        "iss_no_simples": bool(atividade["ATSN_IN_ISS_NO_SIMPLES"]),
        "admite_beneficio_municipal": bool(atividade["ATSN_IN_ADMITE_BENEFICIO_MUNICIPAL"]),
    }


def calcular_nfse_simples(
    conexao: sqlite3.Connection,
    *,
    data_ref: str,
    base_calculo: Decimal,
    cclasstrib: str,
    op_simp_nac: int,
    reg_ap_sn: int,
    reg_ap_trib_sn: int,
    cativ_sn: str,
    fator_r: bool | None,
    p_cbs_sn: Decimal | None,
    p_ibs_sn: Decimal | None,
    trib_issqn: int | None,
    tp_ret_issqn: int | None,
    tp_bm: int | None,
    tp_ente_gov: int | None,
    impedimento_sublimite: bool = False,
    casas_aliquota: int | None = 2,
) -> dict[str, object]:
    data_sn = validar_data(data_ref)
    validar_compra_publica(tp_ente_gov, data_sn)
    enquadramento = conexao.execute(
        """SELECT r.RASN_CD, r.RASN_DESCRICAO, r.RASN_IN_CALCULA_TRIBUTOS,
                  r.RASN_IN_GERA_IBS, r.RASN_DESTINO_DEVIDO, r.RASN_DESTINO_PENDENTE_SUSPENSO
             FROM ENQUADRAMENTO_REGIME_SIMPLES_NACIONAL e
             JOIN REGIME_APURACAO_SIMPLES_NACIONAL r ON r.RASN_ID = e.ERSN_RASN_ID
            WHERE e.ERSN_VOCABULARIO_REGIME = 'NFSE'
              AND e.ERSN_OPSIMPNAC = ?
              AND e.ERSN_REGAPIBSCBSSN = ?
              AND ? BETWEEN e.ERSN_INICIO_VIGENCIA AND COALESCE(e.ERSN_FIM_VIGENCIA, ?)
              AND ? BETWEEN r.RASN_INICIO_VIGENCIA AND COALESCE(r.RASN_FIM_VIGENCIA, ?)""",
        (op_simp_nac, reg_ap_sn, data_sn, data_sn, data_sn, data_sn),
    ).fetchone()
    if enquadramento is None:
        raise Falha("regime_simples_fora_do_escopo", op_simp_nac=op_simp_nac, reg_ap_sn=reg_ap_sn)

    cltr = classificacao_calculavel(conexao, cclasstrib, data_ref)

    if cltr["CLTR_TPRBSN"] is None:
        raise Falha("tprbsn_sem_parametrizacao")
    tp_rbsn = int(cltr["CLTR_TPRBSN"])
    tipo_receita = conexao.execute(
        """SELECT TRBS_CD, TRBS_DESCRICAO, TRBS_IN_COMPOE_RECEITA, TRBS_FATOR_RECEITA,
                  TRBS_IN_PENDENTE_SUSPENSO, TRBS_IN_EXIGE_ALIQUOTA
             FROM TIPO_RECEITA_BRUTA_SIMPLES_NACIONAL
            WHERE TRBS_CD = ?
              AND (TRBS_VOCABULARIO_REGIME = 'NFSE' OR TRBS_VOCABULARIO_REGIME IS NULL)
              AND ? BETWEEN TRBS_INICIO_VIGENCIA AND COALESCE(TRBS_FIM_VIGENCIA, ?)
            ORDER BY CASE WHEN TRBS_VOCABULARIO_REGIME = 'NFSE' THEN 0 ELSE 1 END
            LIMIT 1""",
        (tp_rbsn, data_sn, data_sn),
    ).fetchone()
    if tipo_receita is None:
        raise Falha("tprbsn_sem_parametrizacao", tprbsn=tp_rbsn)

    v_rbsn_item = arred2(base_calculo) if bool(tipo_receita["TRBS_IN_COMPOE_RECEITA"]) else ZERO
    calcula_tributos = bool(enquadramento["RASN_IN_CALCULA_TRIBUTOS"])
    if not calcula_tributos:
        return {
            "estado_item": "NAO_CALCULADO",
            "motivo_estado": "REGIME_SOMENTE_RECEITA",
            "regime_apuracao": str(enquadramento["RASN_CD"]),
            "vRBSNitem": texto2(v_rbsn_item),
            "tpRBSN": tp_rbsn,
            "tpRBSNDescricao": str(tipo_receita["TRBS_DESCRICAO"]),
        }

    fatos: dict[str, int] = {"regApIBSCBSSN": reg_ap_sn, "regApTribSN": reg_ap_trib_sn}
    if trib_issqn is not None:
        fatos["tribISSQN"] = trib_issqn
    if tp_ret_issqn is not None and trib_issqn == 1:
        fatos["tpRetISSQN"] = tp_ret_issqn

    escolha = escolher_par_aliquotas_sn(
        conexao,
        data_ref=data_ref,
        cativ_sn=cativ_sn,
        fator_r=fator_r,
        impedimento_sublimite=impedimento_sublimite,
        fatos={**fatos, **({"tpBM": tp_bm} if tp_bm is not None else {})},
    )
    if not escolha.get("admissivel"):
        return {
            "estado_item": "NAO_CALCULADO",
            "motivo_estado": escolha.get("regra"),
            "regime_apuracao": str(enquadramento["RASN_CD"]),
            "vRBSNitem": texto2(v_rbsn_item),
            "tpRBSN": tp_rbsn,
            "tpRBSNDescricao": str(tipo_receita["TRBS_DESCRICAO"]),
        }
    if tp_bm is not None and not escolha.get("admite_beneficio_municipal"):
        # Regra E0536 da NFS-e: tpBM só vale nas atividades 12 e 13 (subitens 7.02 e 7.05).
        escolha = escolher_par_aliquotas_sn(
            conexao,
            data_ref=data_ref,
            cativ_sn=cativ_sn,
            fator_r=fator_r,
            impedimento_sublimite=impedimento_sublimite,
            fatos=fatos,
        )

    gera_ibs = bool(enquadramento["RASN_IN_GERA_IBS"])
    exige_aliquota = bool(tipo_receita["TRBS_IN_EXIGE_ALIQUOTA"])
    if exige_aliquota and p_cbs_sn is None:
        raise Falha("aliquota_cbs_sn_obrigatoria")
    if exige_aliquota and gera_ibs and p_ibs_sn is None:
        raise Falha("aliquota_ibs_sn_obrigatoria")

    p_ibs = p_ibs_sn if p_ibs_sn is not None else ZERO
    p_cbs = p_cbs_sn if p_cbs_sn is not None else ZERO

    if tp_ente_gov is not None:
        if tp_ente_gov == 1:
            p_cbs = p_cbs + p_ibs
            p_ibs = ZERO
        else:
            transicao = conexao.execute(
                """SELECT TACG_FATOR FROM TRANSICAO_ALIQUOTA_COMPRA_GOV_SIMPLES_NACIONAL
                    WHERE ? BETWEEN TACG_INICIO_VIGENCIA AND COALESCE(TACG_FIM_VIGENCIA, ?)""",
                (data_sn, data_sn),
            ).fetchone()
            if transicao is None:
                raise Falha("compra_gov_sn_sem_vigencia", data=data_ref)
            fator_gov = Decimal(str(transicao[0]))
            p_ibs = p_ibs + (fator_gov * p_cbs)
            p_cbs = (Decimal("1") - fator_gov) * p_cbs

    # Passo 3 do pipeline SN: na NFS-e (TDCS_CASAS_ALIQUOTA_CALCULO = 2), as alíquotas
    # são arredondadas a 2 casas DEPOIS da transformação de compra governamental.
    p_ibs_calc = arred_casas(p_ibs, casas_aliquota) or ZERO
    p_cbs_calc = arred_casas(p_cbs, casas_aliquota) or ZERO

    fator_receita = Decimal(str(tipo_receita["TRBS_FATOR_RECEITA"]))
    pendente_suspenso = bool(tipo_receita["TRBS_IN_PENDENTE_SUSPENSO"])
    v_bc = arred2(v_rbsn_item * fator_receita)
    val_ibs = arred2(v_rbsn_item * fator_receita * (p_ibs_calc / CEM)) if fator_receita > ZERO else ZERO
    val_cbs = arred2(v_rbsn_item * fator_receita * (p_cbs_calc / CEM)) if fator_receita > ZERO else ZERO

    destino = str(enquadramento["RASN_DESTINO_PENDENTE_SUSPENSO"] if pendente_suspenso else enquadramento["RASN_DESTINO_DEVIDO"])

    def repartir(valor: Decimal) -> tuple[Decimal, Decimal]:
        if destino == "DEVIDO":
            return valor, ZERO
        if destino == "PENDENTE_SUSPENSO":
            return ZERO, valor
        return ZERO, ZERO

    cbs_dev, cbs_pend = repartir(val_cbs)
    ibs_dev, ibs_pend = repartir(val_ibs) if gera_ibs else (None, None)
    total_item = cbs_dev + (ibs_dev if ibs_dev is not None else ZERO)

    return {
        "estado_item": "CALCULADO",
        "regime_apuracao": str(enquadramento["RASN_CD"]),
        "resolucao_aliquota": escolha,
        "vRBSNitem": texto2(v_rbsn_item),
        "tpRBSN": tp_rbsn,
        "tpRBSNDescricao": str(tipo_receita["TRBS_DESCRICAO"]),
        "vBC": texto2(v_bc),
        "pIBSSN": texto2(p_ibs_calc) if gera_ibs else None,
        "vIBSSN": texto2(ibs_dev) if gera_ibs else None,
        "vIBSPendSusp": texto2(ibs_pend) if gera_ibs else None,
        "pCBSSN": texto2(p_cbs_calc),
        "vCBSSN": texto2(cbs_dev),
        "vCBSPendSusp": texto2(cbs_pend),
        "totalItem": texto2(total_item),
    }


def calcular_nfse(conexao: sqlite3.Connection, args: argparse.Namespace) -> dict[str, object]:
    data_ref = validar_data(args.data)
    ano = int(data_ref[:4])
    cclasstrib = (args.cclasstrib or "000001").strip()
    docs_ajuste = json.loads(args.ajustes_json, parse_float=Decimal) if args.ajustes_json else []
    locacao = json.loads(args.locacao_json, parse_float=Decimal) if args.locacao_json else None
    if not isinstance(docs_ajuste, list) or (locacao is not None and not isinstance(locacao, dict)):
        raise Falha("json_entrada_invalido")

    if args.regime == "simples":
        if args.op_simp_nac not in (3, 4) or args.reg_ap_sn not in (1, 2):
            raise Falha("regime_incoerente")
    elif args.op_simp_nac != 1 or args.reg_ap_sn is not None:
        # IBS/CBS fora do Simples ainda exige a reconciliação própria do regime misto.
        raise Falha("regime_incoerente")
    for campo in ("reducao_cbs", "reducao_ibs_uf", "reducao_ibs_mun", "redutor_compra_gov", "diferimento"):
        if getattr(args, campo) is not None:
            percentual(getattr(args, campo), campo)
    if args.regime == "simples" and (
        any(v is not None for v in (args.aliquota_cbs, args.aliquota_ibs_uf, args.aliquota_ibs_mun, args.reducao_cbs, args.reducao_ibs_uf, args.reducao_ibs_mun))
        or Decimal(args.redutor_compra_gov) != ZERO or Decimal(args.diferimento) != ZERO
    ):
        raise Falha("parametro_incompativel_com_regime")
    if args.regime == "regular" and any(v is not None for v in (args.p_cbs_sn, args.p_ibs_sn)):
        raise Falha("parametro_incompativel_com_regime")
    validar_compra_publica(args.tp_ente_gov, data_ref)
    if args.tp_ente_gov is None and decimal_seguro(args.redutor_compra_gov, "redutor_compra_gov") != ZERO:
        raise Falha("redutor_sem_compra_publica")
    if any(not isinstance(d, dict) for d in docs_ajuste):
        raise Falha("json_entrada_invalido")
    if args.itens_json:
        brutos = json.loads(args.itens_json, parse_float=Decimal)
        if not isinstance(brutos, list) or not brutos:
            raise Falha("itens_json_invalido")
        if len(brutos) != 1:
            raise Falha("multiplos_itens_nao_implementado")
        if not isinstance(brutos[0], dict) or set(brutos[0]) != {"valor_servico"}:
            raise Falha("item_json_fora_do_escopo")
        itens_entrada = [decimal_seguro(brutos[0].get("valor_servico"), "valor_servico")]
    else:
        itens_entrada = [decimal_seguro(args.valor_servico, "valor_servico")]

    base_unificada = calcular_base_unificada_nfse(
        ano_fato_gerador=ano,
        valor_servico=itens_entrada[0],
        desconto_incondicional=decimal_seguro(args.desconto_incondicional, "desconto_incondicional"),
        iss=decimal_seguro(args.iss, "iss"),
        pis=decimal_seguro(args.pis, "pis"),
        cofins=decimal_seguro(args.cofins, "cofins"),
        op_simp_nac=args.op_simp_nac,
        reg_ap_sn=args.reg_ap_sn,
        situacao=args.situacao,
        documentos_ajuste=docs_ajuste,
        locacao=locacao,
    )

    versao_row = conexao.execute("SELECT versao_base, digest_sql, proveniencia FROM ELPIS_METADADOS").fetchone()
    resposta: dict[str, object] = {
        "resultado": "CALCULADO",
        "uso_fiscal": "VEDADO_ATE_LIBERACAO_NOBEL",
        "versao_base": str(versao_row[0]) if versao_row else None,
        "digest_sql": versao_row[1] if versao_row else None,
        "proveniencia": versao_row[2] if versao_row else None,
        "data_referencia": data_ref,
        "regime": args.regime,
        "cclasstrib": cclasstrib,
        "base_unificada_nfse": {
            "base_rg": texto2(base_unificada["base_rg"]),
            "base_sn": texto2(base_unificada["base_sn"]),
            "avisos": base_unificada["avisos"],
            "erros": base_unificada["erros"],
        },
    }

    if args.regime == "regular":
        refs = aliquotas_referencia(conexao, data_ref) if any(v is None for v in (args.aliquota_cbs, args.aliquota_ibs_uf, args.aliquota_ibs_mun)) else {}
        p_cbs = decimal_seguro(args.aliquota_cbs, "aliquota_cbs") if args.aliquota_cbs is not None else refs[2]
        p_ibs_uf = decimal_seguro(args.aliquota_ibs_uf, "aliquota_ibs_uf") if args.aliquota_ibs_uf is not None else refs[3]
        p_ibs_mun = decimal_seguro(args.aliquota_ibs_mun, "aliquota_ibs_mun") if args.aliquota_ibs_mun is not None else refs[4]

        cltr_row = classificacao_calculavel(conexao, cclasstrib, data_ref)
        reds_banco = reducoes_por_classificacao(conexao, int(cltr_row["CLTR_ID"]), data_ref)
        reducoes = []
        for sigla, entrada in (("CBS", args.reducao_cbs), ("IBSUF", args.reducao_ibs_uf), ("IBSMun", args.reducao_ibs_mun)):
            if entrada is None and sigla not in reds_banco:
                raise Falha("reducao_sem_parametrizacao_vigente", tributo=sigla)
            reducoes.append(percentual(entrada if entrada is not None else str(reds_banco[sigla]), f"reducao_{sigla}"))
        red_cbs, red_ibs_uf, red_ibs_mun = reducoes
        p_red_gov = percentual(args.redutor_compra_gov, "redutor_compra_gov")
        p_dif = percentual(args.diferimento, "diferimento")

        bases_itens = [base_unificada["base_rg"]]
        itens_calculados = [
            calcular_item_regime_regular(
                v_bc_entrada=b,
                p_cbs_nom=p_cbs,
                p_ibs_uf_nom=p_ibs_uf,
                p_ibs_mun_nom=p_ibs_mun,
                red_cbs=red_cbs,
                red_ibs_uf=red_ibs_uf,
                red_ibs_mun=red_ibs_mun,
                p_redutor_gov=p_red_gov,
                tp_ente_gov=args.tp_ente_gov,
                p_dif_cbs=p_dif,
                p_dif_ibs_uf=p_dif,
                p_dif_ibs_mun=p_dif,
                data_ref=data_ref,
            )
            for b in bases_itens
        ]

        # ADR003: cada total é a soma exata dos valores publicados nos itens.
        tot_bc = sum((i["vBC"] for i in itens_calculados), ZERO)
        tot_cbs = sum((i["vCBS"] for i in itens_calculados), ZERO)
        tot_ibs_uf = sum((i["vIBSUF"] for i in itens_calculados), ZERO)
        tot_ibs_mun = sum((i["vIBSMun"] for i in itens_calculados), ZERO)
        tot_ibs = sum((i["vIBS"] for i in itens_calculados), ZERO)

        resposta["regime_regular"] = {
            "itens": [i["gIBSCBS"] for i in itens_calculados],
            "totais": {
                "vBCIBSCBS": texto2(tot_bc),
                "vCBS": texto2(tot_cbs),
                "vIBSUF": texto2(tot_ibs_uf),
                "vIBSMun": texto2(tot_ibs_mun),
                "vIBS": texto2(tot_ibs),
                "vTotTrib": texto2(tot_cbs + tot_ibs),
            },
        }
        return resposta

    # Regime Simples Nacional
    op_sn = args.op_simp_nac
    reg_ap = args.reg_ap_sn
    reg_trib = args.reg_ap_trib_sn if args.reg_ap_trib_sn is not None else 1
    base_sn = base_unificada["base_sn"]
    fator_r = None if args.fator_r is None else (args.fator_r == "s")
    p_cbs_sn = decimal_seguro(args.p_cbs_sn, "p_cbs_sn") if args.p_cbs_sn is not None else None
    p_ibs_sn = decimal_seguro(args.p_ibs_sn, "p_ibs_sn") if args.p_ibs_sn is not None else None

    resposta["simples_nacional"] = calcular_nfse_simples(
        conexao,
        data_ref=data_ref,
        base_calculo=base_sn,
        cclasstrib=cclasstrib,
        op_simp_nac=op_sn,
        reg_ap_sn=reg_ap,
        reg_ap_trib_sn=reg_trib,
        cativ_sn=args.cativ_sn or "09",
        fator_r=fator_r,
        p_cbs_sn=p_cbs_sn,
        p_ibs_sn=p_ibs_sn,
        trib_issqn=args.trib_issqn,
        tp_ret_issqn=args.tp_ret_issqn,
        tp_bm=args.tp_bm,
        tp_ente_gov=args.tp_ente_gov,
        impedimento_sublimite=args.impedimento_sublimite,
    )
    if resposta["simples_nacional"].get("estado_item") != "CALCULADO":
        raise Falha("simples_nao_calculavel", motivo=resposta["simples_nacional"].get("motivo_estado"))
    return resposta


def argumentos(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--diretorio", type=Path, default=diretorio_padrao(), help="diretório do SQLite local")
    sub = parser.add_subparsers(dest="operacao", required=True)

    carga = sub.add_parser("atualizar", allow_abbrev=False, help="compilar e publicar a base SQLite oficial da RTC")
    carga.add_argument("--sql-dir", type=Path, help="diretório local contendo criacao/ e manutencao/")
    carga.add_argument("--proveniencia", help="origem e revisão da entrada SQL local autorizada")
    carga.add_argument("--forcar", action="store_true", help="recompilar mesmo se a versão já estiver publicada")

    enq = sub.add_parser("enquadrar", allow_abbrev=False, help="consultar enquadramento LC 116, NBS, CST, cClassTrib e cIndOp")
    enq.add_argument("--item-lc116", help="subitem da LC 116 (ex.: 1.01 ou 010101)")
    enq.add_argument("--nbs", help="código NBS de 9 dígitos (ex.: 115021000)")
    enq.add_argument("--cclasstrib", help="código de classificação tributária de 6 dígitos (ex.: 000001)")
    enq.add_argument("--cindop", help="código do indicador de operação de 6 dígitos (ex.: 100301)")
    enq.add_argument("--data", help="data de vigência em AAAA-MM-DD")
    enq.add_argument("--limite", type=int, default=50)

    calc = sub.add_parser("calcular-nfse", allow_abbrev=False, help="calcular base unificada da NFS-e, CBS e IBS")
    calc.add_argument("--regime", choices=("regular", "simples"), default="regular")
    calc.add_argument("--data", help="data do fato gerador em AAAA-MM-DD")
    calc.add_argument("--cclasstrib", default="000001")
    calc.add_argument("--valor-servico", default="0.00")
    calc.add_argument("--itens-json", help="lista JSON com um item [{'valor_servico': '...'}]; multitem recusado")
    calc.add_argument("--desconto-incondicional", default="0.00")
    calc.add_argument("--iss", default="0.00")
    calc.add_argument("--pis", default="0.00")
    calc.add_argument("--cofins", default="0.00")
    calc.add_argument("--situacao", choices=("padrao", "salao-parceiro", "locacao9903"), default="padrao")
    calc.add_argument("--ajustes-json", help="lista JSON de documentos de ajuste [{'tpAjusteBC': '101', 'vAjusteAplic': '...'}]")
    calc.add_argument("--locacao-json", help="objeto JSON {'pCopropriedade': '...', 'vTotOper': '...', 'vDescIncondTot': '...', 'somaAjustesLocImoveis': '...'}")
    calc.add_argument("--aliquota-cbs", help="alíquota nominal de CBS em pontos percentuais")
    calc.add_argument("--aliquota-ibs-uf", help="alíquota nominal de IBS Estadual em pontos percentuais")
    calc.add_argument("--aliquota-ibs-mun", help="alíquota nominal de IBS Municipal em pontos percentuais")
    calc.add_argument("--reducao-cbs", help="percentual de redução de alíquota CBS")
    calc.add_argument("--reducao-ibs-uf", help="percentual de redução de alíquota IBS UF")
    calc.add_argument("--reducao-ibs-mun", help="percentual de redução de alíquota IBS Municipal")
    calc.add_argument("--redutor-compra-gov", default="0.00")
    calc.add_argument("--diferimento", default="0.00")
    calc.add_argument("--tp-ente-gov", type=int, choices=(1, 2, 3, 4))
    calc.add_argument("--op-simp-nac", type=int, choices=(1, 2, 3, 4), default=1)
    calc.add_argument("--reg-ap-sn", type=int, choices=(1, 2, 3))
    calc.add_argument("--reg-ap-trib-sn", type=int, choices=(1, 2, 3), default=1)
    calc.add_argument("--cativ-sn", default="09")
    calc.add_argument("--fator-r", choices=("s", "n"))
    calc.add_argument("--p-cbs-sn", help="alíquota efetiva CBS no Simples Nacional")
    calc.add_argument("--p-ibs-sn", help="alíquota efetiva IBS no Simples Nacional")
    calc.add_argument("--trib-issqn", type=int, choices=(1, 2, 3, 4), default=1)
    calc.add_argument("--tp-ret-issqn", type=int, choices=(1, 2, 3), default=1)
    calc.add_argument("--tp-bm", type=int, choices=(1, 2, 3, 4))
    calc.add_argument("--impedimento-sublimite", action="store_true")

    args = parser.parse_args(argv)
    if args.operacao == "enquadrar" and not 1 <= args.limite <= 200:
        raise Falha("limite_invalido")
    return args


def executar(args: argparse.Namespace) -> dict[str, object]:
    diretorio = args.diretorio.expanduser().resolve()
    if diretorio.is_relative_to(Path(__file__).resolve().parents[2]):
        raise Falha("diretorio_de_dados_dentro_da_elpis")
    if args.operacao == "atualizar":
        return atualizar(diretorio, sql_dir=args.sql_dir, proveniencia=args.proveniencia, forcar=args.forcar)
    with ler_banco(diretorio) as conexao:
        if args.operacao == "enquadrar":
            return enquadrar(conexao, args)
        with localcontext() as contexto:
            contexto.prec = 128
            return calcular_nfse(conexao, args)


def main(argv: list[str] | None = None) -> int:
    try:
        recibo = executar(argumentos(argv))
    except Falha as erro:
        recibo = erro.recibo
    except HTTPError as erro:
        recibo = Falha("http_falhou", http=erro.code).recibo
    except (URLError, HTTPException, TimeoutError):
        recibo = Falha("rede_falhou").recibo
    except (ValueError, InvalidOperation, json.JSONDecodeError, tarfile.TarError):
        recibo = Falha("entrada_ou_resposta_invalida").recibo
    except sqlite3.Error as erro:
        recibo = Falha("sqlite_falhou", sqlite=getattr(erro, "sqlite_errorname", None)).recibo
    except OSError as erro:
        recibo = Falha("io_falhou", errno=erro.errno).recibo
    except KeyboardInterrupt:
        recibo = Falha("operacao_interrompida").recibo
    print(json.dumps(recibo, ensure_ascii=False))
    return int(recibo.get("resultado") == "FALHOU")


def interromper(_sinal, _quadro):
    raise KeyboardInterrupt


if __name__ == "__main__":
    os.umask(0o077)
    signal.signal(signal.SIGTERM, interromper)
    sys.exit(main())
