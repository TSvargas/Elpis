#!/usr/bin/env python3
"""Testes offline da compilação SQLite, enquadramento e cálculo da RTC (CBS/IBS)."""

from __future__ import annotations

from decimal import Decimal
import json
import io
import hashlib
import sqlite3
import tarfile
from contextlib import closing, redirect_stdout
from unittest.mock import patch
from pathlib import Path
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rtc


SQL_CRIAR = """
CREATE TABLE VERSAO_BASE_DADO (
    VRBD_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    VRBD_DATA TEXT NOT NULL,
    VRBD_DESCRICAO TEXT NOT NULL,
    VRBD_VERSAO_BASE_DADO TEXT NOT NULL
);
CREATE TABLE TRIBUTO (
    TBTO_ID INTEGER PRIMARY KEY,
    TBTO_NOME TEXT NOT NULL,
    TBTO_SIGLA TEXT NOT NULL,
    TBTO_ENTE_FEDERATIVO TEXT NOT NULL,
    TBTO_INICIO_VIGENCIA TEXT NOT NULL,
    TBTO_FIM_VIGENCIA TEXT
);
CREATE TABLE ALIQUOTA_REFERENCIA (
    ALRE_ID INTEGER PRIMARY KEY,
    ALRE_VALOR REAL NOT NULL,
    ALRE_INICIO_VIGENCIA TEXT NOT NULL,
    ALRE_FIM_VIGENCIA TEXT,
    ALRE_TBTO_ID INTEGER NOT NULL
);
CREATE TABLE LISTA_SERVICOS_LC_116 (
    LSLC_CD TEXT PRIMARY KEY,
    LSLC_DESCRICAO TEXT NOT NULL,
    LSLC_INICIO_VIGENCIA TEXT NOT NULL,
    LSLC_FIM_VIGENCIA TEXT
);
CREATE TABLE NBS (
    NBS_CD TEXT PRIMARY KEY,
    NBS_DESCRICAO TEXT NOT NULL,
    NBS_LC_116 TEXT,
    NBS_INICIO_VIGENCIA TEXT NOT NULL,
    NBS_FIM_VIGENCIA TEXT
);
CREATE TABLE ANEXO (
    ANXO_ID INTEGER PRIMARY KEY,
    ANXO_NUMERO TEXT NOT NULL,
    ANXO_DESCRICAO TEXT NOT NULL,
    ANXO_NUMERO_ITEM TEXT NOT NULL,
    ANXO_TEXTO_ITEM TEXT NOT NULL,
    ANXO_INICIO_VIGENCIA TEXT NOT NULL,
    ANXO_FIM_VIGENCIA TEXT
);
CREATE TABLE SITUACAO_TRIBUTARIA (
    SITR_ID INTEGER PRIMARY KEY,
    SITR_CD TEXT NOT NULL,
    SITR_DESCRICAO TEXT NOT NULL,
    SITR_INICIO_VIGENCIA TEXT NOT NULL,
    SITR_FIM_VIGENCIA TEXT,
    SITR_IND_GIBSCBS INTEGER NOT NULL
);
CREATE TABLE TRIBUTO_SITUACAO_TRIBUTARIA (
    TRST_ID INTEGER PRIMARY KEY,
    TRST_SITR_ID INTEGER NOT NULL,
    TRST_TBTO_ID INTEGER NOT NULL,
    TRST_INICIO_VIGENCIA TEXT NOT NULL,
    TRST_FIM_VIGENCIA TEXT
);
CREATE TABLE CLASSIFICACAO_TRIBUTARIA (
    CLTR_ID INTEGER PRIMARY KEY,
    CLTR_CD TEXT NOT NULL,
    CLTR_DESCRICAO TEXT NOT NULL,
    CLTR_MEMORIA_CALCULO TEXT,
    CLTR_SITR_ID INTEGER NOT NULL,
    CLTR_TIPO_ALIQUOTA TEXT,
    CLTR_INICIO_VIGENCIA TEXT NOT NULL,
    CLTR_FIM_VIGENCIA TEXT,
    CLTR_TPRBSN INTEGER
);
CREATE TABLE PERCENTUAL_REDUCAO (
    PERE_ID INTEGER PRIMARY KEY,
    PERE_CLTR_ID INTEGER NOT NULL,
    PERE_TBTO_ID INTEGER NOT NULL,
    PERE_VALOR REAL NOT NULL,
    PERE_INICIO_VIGENCIA TEXT NOT NULL,
    PERE_FIM_VIGENCIA TEXT
);
CREATE TABLE FUNDAMENTACAO_LEGAL (
    FDLG_ID INTEGER PRIMARY KEY,
    FDLG_TEXTO TEXT NOT NULL,
    FDLG_TEXTO_CURTO TEXT,
    FDLG_REFERENCIA_NORMATIVA TEXT,
    FDLG_INICIO_VIGENCIA TEXT NOT NULL,
    FDLG_FIM_VIGENCIA TEXT
);
CREATE TABLE FUNDAMENTACAO_CLASSIFICACAO (
    FDCL_ID INTEGER PRIMARY KEY,
    FDCL_CLTR_ID INTEGER NOT NULL,
    FDCL_FDLG_ID INTEGER NOT NULL,
    FDCL_INICIO_VIGENCIA TEXT NOT NULL,
    FDCL_FIM_VIGENCIA TEXT
);
CREATE TABLE INDICADOR_OPERACAO_IBS_CBS (
    IOIC_ID INTEGER PRIMARY KEY,
    IOIC_CD TEXT NOT NULL,
    IOIC_LOCAL_INCIDENCIA TEXT NOT NULL,
    IOIC_INICIO_VIGENCIA TEXT NOT NULL,
    IOIC_FIM_VIGENCIA TEXT,
    IOIC_TIPO_OPERACAO TEXT NOT NULL,
    IOIC_CD_LOCAL_INCIDENCIA INTEGER,
    IOIC_CD_LOCAL_FORNECIMENTO_DFE INTEGER
);
CREATE TABLE CLASSIF_NBS_INDOP_LC (
    CNIL_ID INTEGER PRIMARY KEY,
    CNIL_LSLC_CD TEXT NOT NULL,
    CNIL_NBS_CD TEXT NOT NULL,
    CNIL_IOIC_ID INTEGER NOT NULL,
    CNIL_CLTR_ID INTEGER NOT NULL,
    CNIL_INICIO_VIGENCIA TEXT NOT NULL,
    CNIL_FIM_VIGENCIA TEXT,
    CNIL_IN_PS_ONEROSA INTEGER NOT NULL,
    CNIL_IN_ADQ_EXTERIOR INTEGER NOT NULL
);
CREATE TABLE NBS_APLICAVEL (
    NBSA_ID INTEGER PRIMARY KEY,
    NBSA_NBS_CD TEXT NOT NULL,
    NBSA_CLTR_ID INTEGER NOT NULL,
    NBSA_ANXO_ID INTEGER,
    NBSA_INICIO_VIGENCIA TEXT NOT NULL,
    NBSA_FIM_VIGENCIA TEXT
);
CREATE TABLE EXCECAO_NBS_APLICAVEL (
    ENBS_ID INTEGER PRIMARY KEY,
    ENBS_NBS_CD TEXT NOT NULL,
    ENBS_NBSA_ID INTEGER NOT NULL,
    ENBS_INICIO_VIGENCIA TEXT NOT NULL,
    ENBS_FIM_VIGENCIA TEXT
);
CREATE TABLE ATIVIDADE_SIMPLES_NACIONAL (
    ATSN_ID INTEGER PRIMARY KEY,
    ATSN_ORDEM INTEGER NOT NULL,
    ATSN_DESCRICAO TEXT NOT NULL,
    ATSN_ANEXO_SEM_FATOR_R TEXT,
    ATSN_ANEXO_COM_FATOR_R TEXT,
    ATSN_CATIVSN TEXT NOT NULL,
    ATSN_IN_NAO_TRIBUTAVEL INTEGER NOT NULL,
    ATSN_INICIO_VIGENCIA TEXT NOT NULL,
    ATSN_FIM_VIGENCIA TEXT,
    ATSN_IN_ISS_NO_SIMPLES INTEGER NOT NULL,
    ATSN_IN_ADMITE_BENEFICIO_MUNICIPAL INTEGER NOT NULL
);
CREATE TABLE TIPO_DFE_ATIVIDADE_SIMPLES_NACIONAL (
    TDAS_ID INTEGER PRIMARY KEY,
    TDAS_ATSN_ID INTEGER NOT NULL,
    TDAS_TPDF_ID INTEGER NOT NULL,
    TDAS_INICIO_VIGENCIA TEXT NOT NULL,
    TDAS_FIM_VIGENCIA TEXT
);
CREATE TABLE REGIME_APURACAO_SIMPLES_NACIONAL (
    RASN_ID INTEGER PRIMARY KEY,
    RASN_CD TEXT NOT NULL,
    RASN_DESCRICAO TEXT NOT NULL,
    RASN_IN_CALCULA_TRIBUTOS INTEGER NOT NULL,
    RASN_IN_GERA_IBS INTEGER,
    RASN_DESTINO_DEVIDO TEXT,
    RASN_DESTINO_PENDENTE_SUSPENSO TEXT,
    RASN_INICIO_VIGENCIA TEXT NOT NULL,
    RASN_FIM_VIGENCIA TEXT
);
CREATE TABLE ENQUADRAMENTO_REGIME_SIMPLES_NACIONAL (
    ERSN_ID INTEGER PRIMARY KEY,
    ERSN_VOCABULARIO_REGIME TEXT NOT NULL,
    ERSN_CRT INTEGER,
    ERSN_TPREGIMEIBSCBS INTEGER,
    ERSN_OPSIMPNAC INTEGER,
    ERSN_REGAPIBSCBSSN INTEGER,
    ERSN_RASN_ID INTEGER NOT NULL,
    ERSN_INICIO_VIGENCIA TEXT NOT NULL,
    ERSN_FIM_VIGENCIA TEXT
);
CREATE TABLE TIPO_RECEITA_BRUTA_SIMPLES_NACIONAL (
    TRBS_ID INTEGER PRIMARY KEY,
    TRBS_CD INTEGER NOT NULL,
    TRBS_DESCRICAO TEXT NOT NULL,
    TRBS_IN_COMPOE_RECEITA INTEGER NOT NULL,
    TRBS_IN_IS_COMPOE_RECEITA INTEGER NOT NULL,
    TRBS_FATOR_RECEITA REAL NOT NULL,
    TRBS_IN_PENDENTE_SUSPENSO INTEGER NOT NULL,
    TRBS_IN_EXIGE_ALIQUOTA INTEGER NOT NULL,
    TRBS_IN_VEDADO_NAO_TRIBUTAVEL INTEGER NOT NULL,
    TRBS_INICIO_VIGENCIA TEXT NOT NULL,
    TRBS_FIM_VIGENCIA TEXT,
    TRBS_VOCABULARIO_REGIME TEXT
);
CREATE TABLE SITUACAO_ISS_PAR_ALIQUOTA_SIMPLES_NACIONAL (
    SIPA_ID INTEGER PRIMARY KEY,
    SIPA_CAMPO TEXT NOT NULL,
    SIPA_VALOR INTEGER NOT NULL,
    SIPA_REGRA TEXT NOT NULL,
    SIPA_TIPO_ALIQUOTA TEXT NOT NULL,
    SIPA_ORDEM INTEGER NOT NULL,
    SIPA_INICIO_VIGENCIA TEXT NOT NULL,
    SIPA_FIM_VIGENCIA TEXT
);
CREATE TABLE TRANSICAO_ALIQUOTA_COMPRA_GOV_SIMPLES_NACIONAL (
    TACG_ID INTEGER PRIMARY KEY,
    TACG_FATOR REAL NOT NULL,
    TACG_INICIO_VIGENCIA TEXT NOT NULL,
    TACG_FIM_VIGENCIA TEXT
);
"""

SQL_V0073 = """
PRAGMA foreign_keys = ON;
INSERT INTO VERSAO_BASE_DADO (VRBD_DATA, VRBD_DESCRICAO, VRBD_VERSAO_BASE_DADO)
VALUES ('2026-11-09 00:00:00', 'Base de teste V0073', 'V0002');

INSERT INTO TRIBUTO VALUES
(1, 'Imposto Seletivo', 'IS', 'UNIÃO', '2027-01-01', NULL),
(2, 'Contribuição Social sobre Bens e Serviços', 'CBS', 'UNIÃO', '2026-01-01', NULL),
(3, 'Imposto sobre Bens e Serviços', 'IBSUF', 'ESTADO', '2026-01-01', NULL),
(4, 'Imposto sobre Bens e Serviços', 'IBSMun', 'MUNICÍPIO', '2026-01-01', NULL);

INSERT INTO ALIQUOTA_REFERENCIA VALUES
(1, 0.9, '2026-01-01', '2026-12-31', 2),
(2, 0.1, '2026-01-01', '2026-12-31', 3),
(3, 0.0, '2026-01-01', '2026-12-31', 4),
(4, 8.8, '2027-01-01', '2027-12-31', 2),
(5, 0.05, '2027-01-01', '2027-12-31', 3),
(6, 0.05, '2027-01-01', '2027-12-31', 4);

INSERT INTO LISTA_SERVICOS_LC_116 VALUES
('1.01', 'Análise e desenvolvimento de sistemas.', '2026-01-01', NULL),
('1.03', 'Processamento, armazenamento ou hospedagem de dados.', '2026-01-01', NULL);

INSERT INTO NBS VALUES
('115021000', 'Serviços de projeto e desenvolvimento de aplicativos', '1.01', '2026-01-01', NULL),
('115029000', 'Outros serviços de projeto e desenvolvimento de TI', '1.01', '2026-01-01', NULL),
('122011100', 'Serviços de educação infantil - creche', '8.01', '2026-01-01', NULL);

INSERT INTO ANEXO VALUES
(730, 'IX', 'Insumos agropecuários', '35', 'Vinhaça', '2026-01-01', NULL),
(731, 'II', 'Redução de 60% - Educação', '1', 'Ensino Infantil, inclusive creche e pré-escola', '2026-01-01', NULL),
(817, 'XI', 'Soberania e segurança da informação', '1.1', 'Segurança em Tecnologia da Informação', '2026-01-01', NULL);

INSERT INTO SITUACAO_TRIBUTARIA VALUES
(1, '000', 'Tributação integral', '2026-01-01', NULL, 1),
(2, '200', 'Alíquota reduzida', '2026-01-01', NULL, 1),
(3, '999', 'Situação expirada ou de IS', '2025-01-01', '2025-12-31', 0);

INSERT INTO TRIBUTO_SITUACAO_TRIBUTARIA VALUES
(1, 1, 2, '2026-01-01', NULL),
(2, 1, 3, '2026-01-01', NULL),
(3, 1, 4, '2026-01-01', NULL),
(4, 2, 2, '2026-01-01', NULL),
(5, 2, 3, '2026-01-01', NULL),
(6, 2, 4, '2026-01-01', NULL),
(7, 3, 1, '2025-01-01', '2025-12-31');

INSERT INTO CLASSIFICACAO_TRIBUTARIA VALUES
(1, '000001', 'Situações tributadas integralmente pelo IBS e CBS.', 'Regra geral', 1, 'Padrão', '2026-01-01', NULL, 1),
(39, '200028', 'Fornecimento dos serviços de educação (Anexo II)', 'Redução 60%', 2, 'Padrão', '2026-01-01', NULL, 1),
(44, '200044', 'Segurança da informação e segurança cibernética (Anexo XI)', 'Redução 60%', 2, 'Padrão', '2026-01-01', NULL, 1),
(99, '000001', 'Classificação colidente de IS ou expirada', 'Expirada', 3, 'Padrão', '2025-01-01', '2025-12-31', 0);

INSERT INTO PERCENTUAL_REDUCAO VALUES
(1, 1, 2, 0.0, '2026-01-01', NULL),
(2, 1, 3, 0.0, '2026-01-01', NULL),
(3, 1, 4, 0.0, '2026-01-01', NULL),
(4, 39, 2, 60.0, '2026-01-01', NULL),
(5, 39, 3, 60.0, '2026-01-01', NULL),
(6, 39, 4, 60.0, '2026-01-01', NULL),
(7, 44, 2, 60.0, '2026-01-01', NULL),
(8, 44, 3, 60.0, '2026-01-01', NULL),
(9, 44, 4, 60.0, '2026-01-01', NULL);

INSERT INTO FUNDAMENTACAO_LEGAL VALUES
(1, 'Regra Geral da LC 214/2025', 'LC 214/2025', 'Livro I', '2026-01-01', NULL),
(2, 'Anexo XI - Segurança da informação e cibernética', 'Art. 142, Anexo XI', 'Livro I', '2026-01-01', NULL);

INSERT INTO FUNDAMENTACAO_CLASSIFICACAO VALUES
(1, 1, 1, '2026-01-01', NULL),
(2, 44, 2, '2026-01-01', NULL);

INSERT INTO INDICADOR_OPERACAO_IBS_CBS VALUES
(21, '100301', 'Domicílio principal do destinatário', '2026-12-01', NULL, 'Demais serviços prestados de forma não presencial', 7, 16);

INSERT INTO CLASSIF_NBS_INDOP_LC VALUES
(1, '1.01', '115021000', 21, 1, '2026-12-01', NULL, 1, 0),
(2, '1.01', '115029000', 21, 44, '2026-12-01', NULL, 1, 0),
(3, '1.01', '115021000', 21, 99, '2026-12-01', NULL, 1, 0);

-- Issue #19 e Issue #7: prefixo de 6 dígitos '122011' apontando para ANXO_ID 730 (deslocado em -1)
INSERT INTO NBS_APLICAVEL VALUES
(1, '122011', 39, 730, '2026-01-01', NULL),
(200, '115029000', 44, 817, '2026-01-01', NULL);

INSERT INTO ATIVIDADE_SIMPLES_NACIONAL VALUES
(9, 9, 'Demais serviços sujeitos ao fator r', 'V', 'III', '09', 0, '2027-01-01', NULL, 1, 0),
(12, 12, 'Execução de obras de construção civil (7.02 e 7.05)', 'IV', NULL, '12', 0, '2027-01-01', NULL, 1, 1);

INSERT INTO TIPO_DFE_ATIVIDADE_SIMPLES_NACIONAL VALUES
(1, 9, 10, '2027-01-01', NULL),
(2, 12, 10, '2027-01-01', NULL);

INSERT INTO REGIME_APURACAO_SIMPLES_NACIONAL VALUES
(1, 'SN_PLENO', 'Simples Nacional', 1, 1, 'DEVIDO', 'PENDENTE_SUSPENSO', '2027-01-01', NULL),
(2, 'SN_SUBLIMITE', 'Simples Nacional - excesso de sublimite', 1, 0, 'DEVIDO', 'PENDENTE_SUSPENSO', '2027-01-01', NULL),
(3, 'PENDENTE', 'Opção pendente', 1, 1, 'PENDENTE_SUSPENSO', 'ZERO', '2027-01-01', NULL),
(5, 'SOMENTE_RECEITA', 'Regime regular do IBS e da CBS', 0, NULL, NULL, NULL, '2027-01-01', NULL);

INSERT INTO ENQUADRAMENTO_REGIME_SIMPLES_NACIONAL VALUES
(6, 'NFSE', NULL, NULL, 3, 1, 1, '2027-01-01', NULL),
(7, 'NFSE', NULL, NULL, 3, 2, 2, '2027-01-01', NULL),
(8, 'NFSE', NULL, NULL, 3, 3, 5, '2027-01-01', NULL),
(9, 'NFSE', NULL, NULL, 4, 1, 3, '2027-01-01', NULL);

INSERT INTO TIPO_RECEITA_BRUTA_SIMPLES_NACIONAL VALUES
(9, 1, 'Receita bruta - interna', 1, 0, 1.0, 0, 1, 1, '2027-01-01', NULL, 'NFSE');

INSERT INTO SITUACAO_ISS_PAR_ALIQUOTA_SIMPLES_NACIONAL VALUES
(2, 'regApIBSCBSSN', 2, 'ISS_FORA_DO_SIMPLES', 'SEM_REDISTRIBUICAO', 4, '2027-01-01', NULL),
(5, 'tribISSQN', 2, 'ISS_NAO_INCIDE', 'SEM_REDISTRIBUICAO', 6, '2027-01-01', NULL),
(8, 'tpBM', 1, 'ISENCAO_MUNICIPAL', 'SEM_REDISTRIBUICAO', 7, '2027-01-01', NULL),
(9, 'tpRetISSQN', 2, 'ISS_RETIDO', 'SEM_REDISTRIBUICAO', 8, '2027-01-01', NULL);

INSERT INTO TRANSICAO_ALIQUOTA_COMPRA_GOV_SIMPLES_NACIONAL VALUES
(1, 0.0, '2027-01-01', '2028-12-31'),
(2, 0.1, '2029-01-01', '2029-12-31');
"""


# Entradas transpostas da Receita 1.7.2, commit 39363aa84103c6d58f7e8e76acb2f592691ec382.
# src/test/resources/entradas/arredondamento; expectativas dos testes Java da mesma revisão.
CASOS_OFICIAIS = json.loads(r'''
{
  "T1": {
    "id": "arred-rg01",
    "versao": "0.0.1",
    "dhFatoGerador": "2026-10-20T10:00:00-03:00",
    "municipio": 3550308,
    "uf": "SP",
    "tpDoc": 55,
    "itens": [
      {
        "numero": 1,
        "cst": "000",
        "cClassTrib": "000001",
        "baseCalculo": 25.0,
        "ncm": "84713012"
      }
    ]
  },
  "T2": {
    "id": "arred-rg02",
    "versao": "0.0.1",
    "dhFatoGerador": "2027-03-15T10:00:00-03:00",
    "municipio": 3550308,
    "uf": "SP",
    "tpDoc": 55,
    "itens": [
      {
        "numero": 1,
        "cst": "000",
        "cClassTrib": "000001",
        "baseCalculo": 12.0,
        "ncm": "84713012",
        "aliquotasNominais": {
          "cbs": 8.8,
          "ibsEstadual": 0.05,
          "ibsMunicipal": 0.05
        }
      }
    ]
  },
  "T3": {
    "id": "arred-rg03",
    "versao": "0.0.1",
    "dhFatoGerador": "2026-10-20T10:00:00-03:00",
    "municipio": 3550308,
    "uf": "SP",
    "tpDoc": 55,
    "itens": [
      {
        "numero": 1,
        "cst": "000",
        "cClassTrib": "000001",
        "baseCalculo": 14.0,
        "ncm": "84713012"
      },
      {
        "numero": 2,
        "cst": "000",
        "cClassTrib": "000001",
        "baseCalculo": 14.0,
        "ncm": "84713012"
      }
    ]
  },
  "T4": {
    "id": "arred-rg04d",
    "versao": "0.0.1",
    "dhFatoGerador": "2027-03-15T10:00:00-03:00",
    "municipio": 3550308,
    "uf": "SP",
    "tpDoc": 55,
    "itens": [
      {
        "numero": 1,
        "cst": "200",
        "cClassTrib": "200034",
        "baseCalculo": 1000000.0,
        "ncm": "03061200",
        "aliquotasNominais": {
          "cbs": 8.8123,
          "ibsEstadual": 0.05,
          "ibsMunicipal": 0.05
        }
      }
    ]
  },
  "T5": {
    "id": "arred-rg05",
    "versao": "0.0.1",
    "dhFatoGerador": "2027-03-15T10:00:00-03:00",
    "municipio": 3550308,
    "uf": "SP",
    "tpDoc": 55,
    "itens": [
      {
        "numero": 1,
        "cst": "000",
        "cClassTrib": "000001",
        "baseCalculo": 12.0,
        "ncm": "84713012",
        "aliquotasNominais": {
          "cbs": 8.8,
          "ibsEstadual": 0.05,
          "ibsMunicipal": 0.05
        }
      }
    ],
    "gCompraGov": {
      "tpEnteGov": 1,
      "tpOperGov": 1
    }
  },
  "issue_total_cbs": {
    "id": "zz20260000000000001119544",
    "versao": "0.0.1",
    "dataHoraEmissao": "2026-11-12T03:00:00Z",
    "municipio": 4313409,
    "uf": "RS",
    "itens": [
      {
        "numero": 1,
        "ncm": "95030010",
        "cst": "000",
        "baseCalculo": 2315.79,
        "quantidade": 1,
        "unidade": "UN",
        "tributacaoRegular": {
          "cst": "000",
          "cClassTrib": "000000"
        },
        "cClassTrib": "000001"
      },
      {
        "numero": 2,
        "ncm": "95030010",
        "cst": "000",
        "baseCalculo": 690.52,
        "quantidade": 1,
        "unidade": "UN",
        "tributacaoRegular": {
          "cst": "000",
          "cClassTrib": "000000"
        },
        "cClassTrib": "000001"
      }
    ]
  },
  "RG12_base_unificada_nfse": {
    "anoFatoGerador": 2026,
    "opSimpNac": "1",
    "situacao": "locacao9903",
    "vServ": 1000.0,
    "vDescIncond": 0.0,
    "vISSQN": 0.0,
    "vPIS": 0.0,
    "vCOFINS": 0.0,
    "locacao": {
      "pCopropriedade": 33.33,
      "vTotOper": 1000.05,
      "vDescIncondTot": 0.0,
      "somaAjustesLocImoveis": 0.0
    }
  }
}
''')
TARBALL_OFICIAL = None


class RtcTeste(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pasta = Path(temp.name)
        self.sql_dir = self.pasta / "sql"
        (self.sql_dir / "criacao").mkdir(parents=True)
        (self.sql_dir / "manutencao").mkdir(parents=True)
        (self.sql_dir / "criacao/B0001__base.sql").write_text(SQL_CRIAR, encoding="utf-8")
        (self.sql_dir / "manutencao/V0002__carga.sql").write_text(SQL_V0073, encoding="utf-8")
        (self.sql_dir / "criacao/beforeMigrate.sql").write_text("PRAGMA encoding = 'UTF-8';", encoding="utf-8")
        (self.sql_dir / "criacao/afterMigrate.sql").write_text("ANALYZE;", encoding="utf-8")
        self.dados = self.pasta / "dados"

    def executar(self, *args: str) -> dict:
        argumentos = list(args)
        if args[0] == "atualizar" and "--sql-dir" in args:
            argumentos += ["--proveniencia", "fixture sintetica rtc-teste.py"]
        elif args[0] in ("calcular-nfse", "enquadrar") and "--data" not in args:
            argumentos += ["--data", "2026-12-01"]
        return rtc.executar(rtc.argumentos(["--diretorio", str(self.dados), *argumentos]))

    def test_compila_base_preserva_issue_19_e_evita_recarga_desnecessaria(self):
        recibo = self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.assertEqual(recibo["resultado"], "ATUALIZADA")
        self.assertEqual(recibo["versao_base"], "V0002")
        self.assertEqual(recibo["correcoes_aplicadas"], {})
        self.assertEqual(self.executar("atualizar", "--sql-dir", str(self.sql_dir))["resultado"], "JA_ATUALIZADA")

        # Issue #7 (prefixo '122011' casando com NBS de 9 dígitos '122011100')
        # e Issue #19 (NBSA_ANXO_ID de origem preservado; mapeamento ainda não reconciliado)
        enq_edu = self.executar("enquadrar", "--nbs", "122011100", "--cclasstrib", "200028", "--data", "2026-12-01")
        self.assertEqual(len(enq_edu["vinculos_nbs_aplicavel"]), 1)
        vinculo = enq_edu["vinculos_nbs_aplicavel"][0]
        self.assertEqual(vinculo["anexo_id"], 730)
        self.assertEqual(vinculo["anexo_numero"], "IX")
        self.assertIn("Vinhaça", vinculo["anexo_texto"])

    def test_enquadramento_ti_filtra_vigencia_issues_11_e_12(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        enq = self.executar(
            "enquadrar",
            "--item-lc116",
            "010101",
            "--nbs",
            "115021000",
            "--cclasstrib",
            "000001",
            "--cindop",
            "100301",
            "--data",
            "2026-12-01",
        )
        self.assertTrue(enq["combinacao_valida"])
        # A classificação 99 ('000001' expirada/IS) não deve vazar para a resposta
        self.assertEqual(len(enq["combinacoes"]), 1)
        comb = enq["combinacoes"][0]
        self.assertEqual(comb["cst"], "000")
        self.assertEqual(comb["codigo_local_incidencia"], 7)

        # Redução de 60% em segurança da informação (cClassTrib 200044, Anexo XI)
        seg = self.executar("enquadrar", "--item-lc116", "1.01", "--nbs", "115029000", "--cclasstrib", "200044")
        self.assertEqual(seg["combinacoes"][0]["reducoes_percentuais"], {"CBS": 60.0, "IBSUF": 60.0, "IBSMun": 60.0})
        self.assertEqual(seg["combinacoes"][0]["anexos_aplicaveis"][0]["anexo_numero"], "XI")

    def test_regressao_arredondamento_adr003_issues_3_e_10(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))

        # T1: base 25,00 em 2026 — empate exato (0,225 e 0,025) vai para o par (0,22 e 0,02)
        t1 = self.executar("calcular-nfse", "--valor-servico", "25.00", "--data", "2026-12-01")
        self.assertEqual(t1["regime_regular"]["totais"]["vCBS"], "0.22")
        self.assertEqual(t1["regime_regular"]["totais"]["vIBS"], "0.02")

        # T2: base 12,00 em 2027, IBS 0,05% + 0,05% -> vIBSUF=0,01, vIBSMun=0,01, vIBS=0,02
        t2 = self.executar("calcular-nfse", "--valor-servico", "12.00", "--data", "2027-06-01")
        self.assertEqual(t2["regime_regular"]["totais"]["vIBSUF"], "0.01")
        self.assertEqual(t2["regime_regular"]["totais"]["vIBSMun"], "0.01")
        self.assertEqual(t2["regime_regular"]["totais"]["vIBS"], "0.02")
        self.assertEqual(t2["regime_regular"]["totais"]["vCBS"], "1.06")

        # Issue #3 (parte 1): base 11.752,50 com IBSUF 14,7% (1727,62) e IBSMun 3,0% (352,58)
        # vIBS deve ser 1727,62 + 352,58 = 2080,20 (e não 2080,19 da soma de alíquotas 17,7%)
        issue3_ibs = self.executar(
            "calcular-nfse",
            "--valor-servico",
            "11752.50",
            "--aliquota-cbs",
            "8.80",
            "--aliquota-ibs-uf",
            "14.70",
            "--aliquota-ibs-mun",
            "3.00",
        )
        tot_ibs = issue3_ibs["regime_regular"]["totais"]
        self.assertEqual(tot_ibs["vIBSUF"], "1727.62")
        self.assertEqual(tot_ibs["vIBSMun"], "352.58")
        self.assertEqual(tot_ibs["vIBS"], "2080.20")

        # Issue #3 / #10 (parte 2): itens 2315,79 e 690,52 em 2026 (CBS 0,9%)
        # Item 1 = 20,84; Item 2 = 6,21; Total CBS = 27,05 (e não 27,06 sobre 3006,31)
        itens = json.dumps([{"valor_servico": "2315.79"}, {"valor_servico": "690.52"}])
        with self.assertRaises(rtc.Falha) as falha:
            self.executar("calcular-nfse", "--itens-json", itens, "--data", "2026-12-01")
        self.assertEqual(falha.exception.recibo["erro"], "multiplos_itens_nao_implementado")

        # T4: 1.000.000,00 com CBS 8,8123% e redução de 60% (cClassTrib 200044) -> pAliqEfet = 3,5249 -> vCBS = 35249,00
        t4 = self.executar(
            "calcular-nfse",
            "--valor-servico",
            "1000000.00",
            "--cclasstrib",
            "200044",
            "--aliquota-cbs",
            "8.8123",
            "--aliquota-ibs-uf",
            "0.05",
            "--aliquota-ibs-mun",
            "0.05",
        )
        self.assertEqual(t4["regime_regular"]["itens"][0]["gCBS"]["gRed"]["pAliqEfet"], "3.5249")
        self.assertEqual(t4["regime_regular"]["totais"]["vCBS"], "35249.00")

        # T5: compra da União (tpEnteGov = 1) com base 12,00 em 2027 -> desloca IBS para CBS (8,90% -> 1,07)
        t5 = self.executar("calcular-nfse", "--valor-servico", "12.00", "--data", "2027-06-01", "--tp-ente-gov", "1")
        self.assertEqual(t5["regime_regular"]["totais"]["vCBS"], "1.07")
        self.assertEqual(t5["regime_regular"]["totais"]["vIBS"], "0.00")
        self.assertEqual(t5["regime_regular"]["itens"][0]["gTribCompraGov"]["vTribCBS"], "1.06")

    def test_base_unificada_nfse_e_calculo_simples_nacional(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))

        # Dedução de ISS, PIS e COFINS em 2026 vs extinção de PIS/COFINS em 2027
        c2026 = self.executar(
            "calcular-nfse",
            "--valor-servico",
            "10000.00",
            "--desconto-incondicional",
            "500.00",
            "--iss",
            "200.00",
            "--pis",
            "65.00",
            "--cofins",
            "300.00",
            "--data",
            "2026-12-01",
        )
        self.assertEqual(c2026["base_unificada_nfse"]["base_rg"], "8935.00")

        c2027 = self.executar(
            "calcular-nfse",
            "--valor-servico",
            "10000.00",
            "--desconto-incondicional",
            "500.00",
            "--iss",
            "200.00",
            "--pis",
            "65.00",
            "--cofins",
            "300.00",
            "--data",
            "2027-02-01",
        )
        # Em 2027 PIS e COFINS estão extintos e não deduzem da base_rg (10000 - 500 - 200 = 9300)
        self.assertEqual(c2027["base_unificada_nfse"]["base_rg"], "9300.00")

        # Simples Nacional na NFS-e: atividade 09 com Fator R (Anexo III), retenção de ISS (SEM_REDISTRIBUICAO),
        # alíquotas arredondadas a 2 casas no leiaute da NFS-e
        sn = self.executar(
            "calcular-nfse",
            "--regime",
            "simples",
            "--data",
            "2027-03-01",
            "--valor-servico",
            "10000.00",
            "--op-simp-nac",
            "3",
            "--reg-ap-sn",
            "1",
            "--reg-ap-trib-sn",
            "1",
            "--cativ-sn",
            "9",
            "--fator-r",
            "s",
            "--p-cbs-sn",
            "1.6839",
            "--p-ibs-sn",
            "0.5261",
            "--trib-issqn",
            "1",
            "--tp-ret-issqn",
            "2",
        )
        res_sn = sn["simples_nacional"]
        self.assertEqual(res_sn["estado_item"], "CALCULADO")
        self.assertEqual(res_sn["regime_apuracao"], "SN_PLENO")
        self.assertEqual(res_sn["resolucao_aliquota"]["anexo"], "III")
        self.assertEqual(res_sn["resolucao_aliquota"]["tipo_aliquota"], "SEM_REDISTRIBUICAO")
        self.assertEqual(res_sn["resolucao_aliquota"]["regra"], "ISS_RETIDO")
        # Alíquotas arredondadas a 2 casas na NFS-e: 1.6839 -> 1.68 e 0.5261 -> 0.53
        self.assertEqual(res_sn["pCBSSN"], "1.68")
        self.assertEqual(res_sn["vCBSSN"], "168.00")
        self.assertEqual(res_sn["pIBSSN"], "0.53")
        self.assertEqual(res_sn["vIBSSN"], "53.00")
        self.assertEqual(res_sn["totalItem"], "221.00")


    def falha_cli(self, codigo, *args):
        saida = io.StringIO()
        with redirect_stdout(saida):
            status = rtc.main(["--diretorio", str(self.dados), "calcular-nfse", *args])
        recibo = json.loads(saida.getvalue())
        self.assertNotEqual(status, 0, recibo)
        self.assertEqual(recibo["resultado"], "FALHOU")
        self.assertEqual(recibo["erro"], codigo)
        self.assertFalse(set(recibo) & {"regime_regular", "simples_nacional", "totais", "base_unificada_nfse", "vCBS", "vBC"})
        return recibo

    def alterar_base(self, sql):
        with closing(sqlite3.connect(self.dados / rtc.BANCO)) as conexao:
            conexao.executescript(sql)
            conexao.commit()

    def test_classe_ausente_expirada_grupo_cst_e_vinculo_sem_valores(self):
        alteracoes = [
            "DELETE FROM CLASSIFICACAO_TRIBUTARIA WHERE CLTR_ID=1",
            "UPDATE CLASSIFICACAO_TRIBUTARIA SET CLTR_FIM_VIGENCIA='2026-11-30' WHERE CLTR_ID=1",
            "UPDATE SITUACAO_TRIBUTARIA SET SITR_IND_GIBSCBS=0 WHERE SITR_ID=1",
            "UPDATE SITUACAO_TRIBUTARIA SET SITR_FIM_VIGENCIA='2026-11-30' WHERE SITR_ID=1",
            "UPDATE TRIBUTO_SITUACAO_TRIBUTARIA SET TRST_FIM_VIGENCIA='2026-11-30' WHERE TRST_SITR_ID=1 AND TRST_TBTO_ID=3",
            "UPDATE TRIBUTO_SITUACAO_TRIBUTARIA SET TRST_INICIO_VIGENCIA='2027-01-01' WHERE TRST_SITR_ID=1 AND TRST_TBTO_ID=2",
            "UPDATE TRIBUTO SET TBTO_FIM_VIGENCIA='2026-11-30' WHERE TBTO_ID=4",
        ]
        for sql in alteracoes:
            with self.subTest(sql=sql):
                self.executar("atualizar", "--sql-dir", str(self.sql_dir), "--forcar")
                self.alterar_base(sql)
                self.falha_cli("cclasstrib_invalido_ou_fora_de_vigencia", "--data", "2026-12-01", "--valor-servico", "100")

    def test_isencao_e_classes_sem_pipeline_sao_recusadas(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        for cst, tipo, grupo, erro in [("400", "Sem alíquota", 0, "cclasstrib_invalido_ou_fora_de_vigencia"), ("515", "Padrão", 1, "classe_tributaria_nao_implementada"), ("200", "Fixa", 1, "classe_tributaria_nao_implementada")]:
            with self.subTest(cst=cst):
                self.alterar_base(f"UPDATE SITUACAO_TRIBUTARIA SET SITR_CD='{cst}',SITR_IND_GIBSCBS={grupo} WHERE SITR_ID=1; UPDATE CLASSIFICACAO_TRIBUTARIA SET CLTR_TIPO_ALIQUOTA='{tipo}' WHERE CLTR_ID=1")
                self.falha_cli(erro, "--data", "2026-12-01", "--valor-servico", "100")

    def test_base_negativa_e_ajuste_invalido_interrompem_antes_dos_valores(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        for argumentos in [
            ["--desconto-incondicional", "101"],
            ["--desconto-incondicional", "100.0001"],
            ["--ajustes-json", '[{"tpAjusteBC":"101","vAjusteAplic":"100"}]'],
            ["--ajustes-json", '[{"tpAjusteBC":"199","vAjusteAplic":"1"}]'],
        ]:
            with self.subTest(argumentos=argumentos):
                self.falha_cli("base_calculo_invalida", "--data", "2026-12-01", "--valor-servico", "100", *argumentos)

    def test_data_obrigatoria_sem_aliquota_de_reposicao(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.falha_cli("data_referencia_obrigatoria", "--valor-servico", "100")
        for data in ("2025-12-31", "2028-01-01"):
            self.falha_cli("ano_anterior_inicio_rtc" if data < "2026" else "aliquota_referencia_sem_vigencia_ou_ambigua", "--data", data, "--valor-servico", "100")
        self.alterar_base("DELETE FROM ALIQUOTA_REFERENCIA WHERE ALRE_TBTO_ID=4")
        self.falha_cli("aliquota_referencia_sem_vigencia_ou_ambigua", "--data", "2026-12-01", "--valor-servico", "100")
        # Parâmetros explícitos continuam possíveis, sem inventar alíquota de referência.
        r = self.executar("calcular-nfse", "--data", "2027-01-01", "--valor-servico", "100", "--aliquota-cbs", "8.8", "--aliquota-ibs-uf", "0.05", "--aliquota-ibs-mun", "0.05")
        self.assertEqual(r["regime_regular"]["totais"]["vIBSMun"], "0.05")

    def test_regime_simples_nao_troca_data_nem_nao_optante(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        comum = ["--regime", "simples", "--valor-servico", "100", "--reg-ap-sn", "1", "--p-cbs-sn", "0.9", "--p-ibs-sn", "0.1", "--fator-r", "s"]
        self.falha_cli("regime_incoerente", *comum, "--op-simp-nac", "1", "--data", "2027-01-01")
        self.falha_cli("regime_simples_fora_do_escopo", *comum, "--op-simp-nac", "3", "--data", "2026-12-01")
        for op, regime, ap in [("2", "regular", "1"), ("1", "regular", "1"), ("3", "regular", "1"), ("3", "regular", "3"), ("3", "simples", "3")]:
            self.falha_cli("regime_incoerente", "--data", "2027-01-01", "--regime", regime, "--op-simp-nac", op, "--reg-ap-sn", ap)
        enq = self.executar("enquadrar", "--item-lc116", "1.01", "--data", "2026-12-01")
        self.assertEqual(enq["atividades_nfse_simples_nacional"], [])
        with rtc.ler_banco(self.dados) as c:
            escolha = rtc.escolher_par_aliquotas_sn(c, data_ref="2026-12-01", cativ_sn="09", fator_r=True, impedimento_sublimite=False, fatos={})
        self.assertFalse(escolha["admissivel"])

    def test_simples_verifica_vigencia_do_cst_e_vinculos(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.alterar_base("UPDATE TRIBUTO_SITUACAO_TRIBUTARIA SET TRST_FIM_VIGENCIA='2026-12-31' WHERE TRST_SITR_ID=1 AND TRST_TBTO_ID=4")
        self.falha_cli("cclasstrib_invalido_ou_fora_de_vigencia", "--data", "2027-01-01", "--regime", "simples", "--op-simp-nac", "3", "--reg-ap-sn", "1", "--fator-r", "s", "--p-cbs-sn", "0.9", "--p-ibs-sn", "0.1")

    def test_multitem_recusado_nos_dois_regimes_com_e_sem_desconto(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        for regime in ("regular", "simples"):
            for desconto in ("0", "20"):
                args = ["--regime", regime, "--desconto-incondicional", desconto, "--data", "2027-01-01", "--itens-json", '[{"valor_servico":"100"},{"valor_servico":"100"}]']
                if regime == "simples":
                    args += ["--op-simp-nac", "3", "--reg-ap-sn", "1"]
                self.falha_cli("multiplos_itens_nao_implementado", *args)

    def test_compra_publica_recusa_ente_ou_periodo_nao_coberto(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        for regime in ("regular", "simples"):
            for ente, data in [(2, "2027-01-01"), (3, "2027-01-01"), (4, "2027-01-01"), (1, "2026-12-01"), (1, "2029-01-01")]:
                args = ["--regime", regime, "--data", data, "--tp-ente-gov", str(ente), "--valor-servico", "100"]
                if regime == "simples":
                    args += ["--op-simp-nac", "3", "--reg-ap-sn", "1"]
                self.falha_cli("compra_publica_fora_do_escopo", *args)

    def test_escala_e_percentuais_tem_dominio_limitado(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.falha_cli("valor_decimal_invalido", "--data", "2026-12-01", "--valor-servico", "1.0050000000000000000000000000001")
        for campo in ("reducao-cbs", "reducao-ibs-uf", "reducao-ibs-mun", "diferimento", "redutor-compra-gov"):
            args = ["--data", "2027-01-01", "--valor-servico", "100", f"--{campo}", "100.0001"]
            if campo == "redutor-compra-gov":
                args += ["--tp-ente-gov", "1"]
            self.falha_cli("percentual_fora_do_dominio", *args)
        r = self.executar("calcular-nfse", "--data", "2026-12-01", "--valor-servico", "1.0051")
        self.assertEqual(r["base_unificada_nfse"]["base_rg"], "1.01")
        r = self.executar("calcular-nfse", "--data", "2026-12-01", "--valor-servico", "100", "--diferimento", "100")
        self.assertEqual(r["regime_regular"]["totais"]["vTotTrib"], "0.00")

    def test_json_numerico_preserva_escala_antes_de_validar(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        for campo, valor in [
            ("--itens-json", '[{"valor_servico":1.0050000000000000000000000000001}]'),
            ("--ajustes-json", '[{"tpAjusteBC":"101","vAjusteAplic":0.000000000000000000000001}]'),
        ]:
            self.falha_cli("valor_decimal_invalido", "--data", "2026-12-01", "--valor-servico", "100", campo, valor)
        self.falha_cli("valor_decimal_invalido", "--data", "2026-12-01", "--situacao", "locacao9903", "--locacao-json", '{"vTotOper":1.0050000000000000000000000000001}')

    def test_anexos_94_95_preservam_dado_oficial_sem_remendo(self):
        p = self.sql_dir / "manutencao/V0002__carga.sql"
        p.write_text(p.read_text() + "\nINSERT INTO ANEXO VALUES(820,'X','Museus','1','Museus','2026-01-01',NULL),(821,'X','Militares','2','Equipamentos militares','2026-01-01',NULL); INSERT INTO NBS_APLICAVEL VALUES(94,'122011',39,820,'2026-01-01',NULL),(95,'122011',39,821,'2026-01-01',NULL);", encoding="utf-8")
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        with rtc.ler_banco(self.dados) as c:
            self.assertEqual([tuple(r) for r in c.execute("SELECT NBSA_ID,NBSA_ANXO_ID FROM NBS_APLICAVEL WHERE NBSA_ID IN(1,94,95) ORDER BY NBSA_ID")], [(1,730),(94,820),(95,821)])

    def test_origem_local_exige_proveniencia_e_recompila_delta_de_conteudo(self):
        with self.assertRaises(rtc.Falha) as f:
            rtc.atualizar(self.dados, sql_dir=self.sql_dir)
        self.assertEqual(f.exception.recibo["erro"], "proveniencia_sql_local_obrigatoria")
        r1 = self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        p = self.sql_dir / "manutencao/V0002__carga.sql"
        p.write_text(p.read_text() + "\n-- conteudo mudou sem mudar V0002\n", encoding="utf-8")
        r2 = self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.assertEqual(r2["resultado"], "ATUALIZADA")
        self.assertNotEqual(r1["digest_sql"], r2["digest_sql"])

    def test_proveniencia_alterada_e_versao_sql_divergente_nao_sao_ignoradas(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        r = rtc.atualizar(self.dados, sql_dir=self.sql_dir, proveniencia="outra origem autorizada")
        self.assertEqual(r["resultado"], "ATUALIZADA")
        with rtc.ler_banco(self.dados) as c:
            self.assertEqual(c.execute("SELECT proveniencia FROM ELPIS_METADADOS").fetchone()[0], r["proveniencia"])
        anterior = (self.dados / rtc.BANCO).read_bytes()
        p = self.sql_dir / "manutencao/V0002__carga.sql"
        p.write_text(p.read_text() + "\nUPDATE VERSAO_BASE_DADO SET VRBD_VERSAO_BASE_DADO='V0073';\n")
        with self.assertRaises(rtc.Falha) as f:
            self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.assertEqual(f.exception.recibo["erro"], "metadados_versao_sql_divergentes")
        self.assertEqual((self.dados / rtc.BANCO).read_bytes(), anterior)

    def test_parametro_de_outro_regime_nao_e_ignorado(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.falha_cli("parametro_incompativel_com_regime", "--data", "2026-12-01", "--p-cbs-sn", "1")
        for campo in ("reducao-cbs", "diferimento", "redutor-compra-gov", "aliquota-cbs"):
            self.falha_cli("parametro_incompativel_com_regime", "--data", "2027-01-01", "--regime", "simples", "--op-simp-nac", "3", "--reg-ap-sn", "1", f"--{campo}", "1")
        self.falha_cli("percentual_fora_do_dominio", "--data", "2027-01-01", "--regime", "simples", "--op-simp-nac", "3", "--reg-ap-sn", "1", "--diferimento", "101")

    def test_callback_sequencia_conjunto_e_tamanho_sao_obrigatorios(self):
        self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        anterior = (self.dados / rtc.BANCO).read_bytes()
        with patch.object(rtc, "LIMITE_ARQUIVO_SQL", 10):
            with self.assertRaises(rtc.Falha) as f:
                self.executar("atualizar", "--sql-dir", str(self.sql_dir), "--forcar")
            self.assertEqual(f.exception.recibo["erro"], "sql_expandido_excede_limite")
        for nome, conteudo, codigo in [("manutencao/V0004__salto.sql", "SELECT 1;", "sequencia_migracoes_invalida"), ("criacao/intruso.sql", "SELECT 1;", "conjunto_sql_invalido")]:
            alvo = self.sql_dir / nome
            alvo.write_text(conteudo)
            with self.assertRaises(rtc.Falha) as f:
                self.executar("atualizar", "--sql-dir", str(self.sql_dir), "--forcar")
            self.assertEqual(f.exception.recibo["erro"], codigo)
            # Cada contraprova usa uma árvore nova; o banco publicado continua intacto.
            alvo.rename(self.pasta / alvo.name)
        (self.sql_dir / "criacao/afterMigrate.sql").rename(self.pasta / "afterMigrate.sql")
        with self.assertRaises(rtc.Falha) as f:
            self.executar("atualizar", "--sql-dir", str(self.sql_dir), "--forcar")
        self.assertEqual(f.exception.recibo["erro"], "callback_sql_ausente")
        self.assertEqual((self.dados / rtc.BANCO).read_bytes(), anterior)

    def test_origem_remota_restrita_e_digest_antes_de_sql(self):
        with patch.object(rtc, "build_opener") as abrir:
            with self.assertRaises(rtc.Falha) as f:
                rtc.baixar_sql_tarball("https://github.com/atacante/repo", self.pasta / "src")
            self.assertEqual(f.exception.recibo["erro"], "origem_rtc_nao_aprovada")
            abrir.assert_not_called()
        with self.assertRaises(rtc.Falha) as f:
            rtc.extrair_sql_tarball(b"nao e repositorio", self.pasta / "src")
        self.assertEqual(f.exception.recibo["erro"], "digest_tarball_divergente")
        redir = rtc.RedirecionamentoSeguro()
        self.assertIsNone(redir.redirect_request(None, None, 302, "", {}, "https://codeload.github.com/atacante/repo/tar.gz/main"))

    def test_tarball_limita_expansao_tipo_conjunto_e_digest_do_callback(self):
        prefixo = f"calculadora-rtc-regime-regular-{rtc.REVISAO_OFICIAL}/flyway/sql/"
        def arquivo(alterar):
            dados = io.BytesIO()
            with tarfile.open(fileobj=dados, mode="w:gz") as tar:
                nomes = ["criacao/B0001__base.sql", "criacao/beforeMigrate.sql", "criacao/afterMigrate.sql"] + [f"manutencao/V{i:04d}__carga.sql" for i in range(2, 74)]
                for numero, nome in enumerate(nomes):
                    info = tarfile.TarInfo(prefixo + nome)
                    conteudo = b"SELECT 1;"
                    info.size = len(conteudo)
                    alterar(info, numero)
                    tar.addfile(info, io.BytesIO(conteudo) if info.isfile() else None)
            return dados.getvalue()
        casos = [
            (lambda m,n: setattr(m,"type",tarfile.SYMTYPE) if n==0 else None, "membro_sql_invalido"),
            (lambda m,n: setattr(m,"name",prefixo+"criacao/afterMigrate.sql") if n==0 else None, "conjunto_sql_invalido"),
            (lambda m,n: None, "digest_sql_divergente"),
        ]
        for alterar, codigo in casos:
            bruto = arquivo(alterar)
            with self.subTest(codigo=codigo), patch.object(rtc,"SHA256_TARBALL",hashlib.sha256(bruto).hexdigest()):
                with self.assertRaises(rtc.Falha) as f:
                    rtc.extrair_sql_tarball(bruto, self.pasta / codigo)
                self.assertEqual(f.exception.recibo["erro"],codigo)
        bruto = arquivo(lambda m,n: None)
        with patch.object(rtc,"SHA256_TARBALL",hashlib.sha256(bruto).hexdigest()), patch.object(rtc,"LIMITE_SQL_EXPANDIDO",1):
            with self.assertRaises(rtc.Falha) as f:
                rtc.extrair_sql_tarball(bruto,self.pasta / "expansao")
            self.assertEqual(f.exception.recibo["erro"],"sql_expandido_excede_limite")
        self.assertFalse((self.pasta / "expansao").exists())

    def test_base_antiga_com_remendo_exige_reconstrucao(self):
        self.dados.mkdir()
        with closing(sqlite3.connect(self.dados / rtc.BANCO)) as c:
            c.execute("CREATE TABLE ELPIS_METADADOS (versao_base TEXT, versao_esquema INTEGER)")
            c.execute("INSERT INTO ELPIS_METADADOS VALUES ('V0073', 1)")
            c.commit()
        self.falha_cli("base_rtc_requer_reconstrucao", "--data", "2026-12-01")

    def test_casos_oficiais_fixados_offline(self):
        # Sem parâmetro adicional, roda os vetores transpostos na base sintética.
        # Com --tarball-oficial, confere as entradas e roda na base oficial integral.
        if TARBALL_OFICIAL is not None:
            bruto = TARBALL_OFICIAL.read_bytes()
            sql = rtc.extrair_sql_tarball(bruto, self.pasta / "oficial")
            with tarfile.open(fileobj=io.BytesIO(bruto), mode="r:gz") as tar:
                for nome, esperado in CASOS_OFICIAIS.items():
                    caminho = f"calculadora-rtc-regime-regular-{rtc.REVISAO_OFICIAL}/src/test/resources/entradas/arredondamento/{nome}.json"
                    self.assertEqual(json.load(tar.extractfile(caminho)), esperado)
            rtc.atualizar(self.dados, sql_dir=sql, proveniencia=f"ReceitaFederal 1.7.2 {rtc.REVISAO_OFICIAL} sha256:{rtc.SHA256_TARBALL}")
        else:
            self.executar("atualizar", "--sql-dir", str(self.sql_dir))
            self.alterar_base("INSERT INTO CLASSIFICACAO_TRIBUTARIA SELECT 45,'200034',CLTR_DESCRICAO,CLTR_MEMORIA_CALCULO,CLTR_SITR_ID,CLTR_TIPO_ALIQUOTA,CLTR_INICIO_VIGENCIA,CLTR_FIM_VIGENCIA,CLTR_TPRBSN FROM CLASSIFICACAO_TRIBUTARIA WHERE CLTR_ID=39; INSERT INTO PERCENTUAL_REDUCAO SELECT PERE_ID+100,45,PERE_TBTO_ID,PERE_VALOR,PERE_INICIO_VIGENCIA,PERE_FIM_VIGENCIA FROM PERCENTUAL_REDUCAO WHERE PERE_CLTR_ID=39")
        esperado = {"T1": ("0.22", "0.02", "0.00", "0.02"), "T2": ("1.06", "0.01", "0.01", "0.02"), "T4": ("35249.00", "200.00", "200.00", "400.00"), "T5": ("1.07", "0.00", "0.00", "0.00")}
        for nome, pedido in CASOS_OFICIAIS.items():
            if "itens" not in pedido:
                continue
            with self.subTest(oficial=nome):
                data = pedido.get("dhFatoGerador", pedido.get("dataHoraEmissao", "2026-11-12"))[:10]
                if len(pedido["itens"]) != 1:
                    itens = json.dumps([{"valor_servico": str(i["baseCalculo"])} for i in pedido["itens"]])
                    self.falha_cli("multiplos_itens_nao_implementado", "--data", data, "--itens-json", itens)
                    continue
                item = pedido["itens"][0]
                args = ["--data", data, "--valor-servico", str(item["baseCalculo"]), "--cclasstrib", item["cClassTrib"]]
                if "aliquotasNominais" in item:
                    a = item["aliquotasNominais"]
                    args += ["--aliquota-cbs", str(a["cbs"]), "--aliquota-ibs-uf", str(a["ibsEstadual"]), "--aliquota-ibs-mun", str(a["ibsMunicipal"])]
                if "gCompraGov" in pedido:
                    args += ["--tp-ente-gov", str(pedido["gCompraGov"]["tpEnteGov"])]
                r = self.executar("calcular-nfse", *args)
                t = r["regime_regular"]["totais"]
                self.assertEqual(tuple(t[k] for k in ("vCBS", "vIBSUF", "vIBSMun", "vIBS")), esperado[nome])
                item_saida = r["regime_regular"]["itens"][0]
                if nome == "T4":
                    self.assertEqual(item_saida["gCBS"]["gRed"]["pAliqEfet"], "3.5249")
                if nome == "T5":
                    self.assertEqual(item_saida["gTribCompraGov"]["vTribCBS"], "1.06")
        pedido = CASOS_OFICIAIS["RG12_base_unificada_nfse"]
        r = self.executar("calcular-nfse", "--data", "2026-12-01", "--valor-servico", str(pedido["vServ"]), "--situacao", pedido["situacao"], "--locacao-json", json.dumps(pedido["locacao"]))
        self.assertEqual(r["base_unificada_nfse"]["base_rg"], "333.32")


if __name__ == "__main__":
    if "--tarball-oficial" in sys.argv:
        pos = sys.argv.index("--tarball-oficial")
        TARBALL_OFICIAL = Path(sys.argv[pos + 1])
        del sys.argv[pos:pos + 2]
    unittest.main()
