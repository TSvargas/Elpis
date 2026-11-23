#!/usr/bin/env python3
"""Testes offline da compilação SQLite, enquadramento e cálculo da RTC (CBS/IBS)."""

from __future__ import annotations

from decimal import Decimal
import json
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
    SITR_FIM_VIGENCIA TEXT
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
VALUES ('2026-11-09 00:00:00', 'Base de teste V0073', 'V0073');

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
(1, '000', 'Tributação integral', '2026-01-01', NULL),
(2, '200', 'Alíquota reduzida', '2026-01-01', NULL),
(3, '999', 'Situação expirada ou de IS', '2025-01-01', '2025-12-31');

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


class RtcTeste(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pasta = Path(temp.name)
        self.sql_dir = self.pasta / "sql"
        (self.sql_dir / "criacao").mkdir(parents=True)
        (self.sql_dir / "manutencao").mkdir(parents=True)
        (self.sql_dir / "criacao/B0001__base.sql").write_text(SQL_CRIAR, encoding="utf-8")
        (self.sql_dir / "manutencao/V0073__carga.sql").write_text(SQL_V0073, encoding="utf-8")
        (self.sql_dir / "criacao/afterMigrate.sql").write_text("ANALYZE;", encoding="utf-8")
        self.dados = self.pasta / "dados"

    def executar(self, *args: str) -> dict:
        return rtc.executar(rtc.argumentos(["--diretorio", str(self.dados), *args]))

    def test_compila_base_corrige_issue_19_e_evita_recarga_desnecessaria(self):
        recibo = self.executar("atualizar", "--sql-dir", str(self.sql_dir))
        self.assertEqual(recibo["resultado"], "ATUALIZADA")
        self.assertEqual(recibo["versao_base"], "V0073")
        self.assertEqual(recibo["correcoes_aplicadas"]["nbs_aplicavel_anxo_id_issue_19"], 1)
        self.assertEqual(self.executar("atualizar", "--sql-dir", str(self.sql_dir))["resultado"], "JA_ATUALIZADA")

        # Issue #7 (prefixo '122011' casando com NBS de 9 dígitos '122011100')
        # e Issue #19 (NBSA_ANXO_ID corrigido de 730 'Vinhaça' para 731 'Ensino Infantil')
        enq_edu = self.executar("enquadrar", "--nbs", "122011100", "--cclasstrib", "200028", "--data", "2026-12-01")
        self.assertEqual(len(enq_edu["vinculos_nbs_aplicavel"]), 1)
        vinculo = enq_edu["vinculos_nbs_aplicavel"][0]
        self.assertEqual(vinculo["anexo_id"], 731)
        self.assertEqual(vinculo["anexo_numero"], "II")
        self.assertIn("Ensino Infantil", vinculo["anexo_texto"])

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
        issue_total = self.executar("calcular-nfse", "--itens-json", itens, "--data", "2026-12-01")
        tot_cbs = issue_total["regime_regular"]["totais"]
        self.assertEqual(tot_cbs["vBCIBSCBS"], "3006.31")
        self.assertEqual(tot_cbs["vCBS"], "27.05")
        self.assertEqual(tot_cbs["vIBS"], "3.01")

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


if __name__ == "__main__":
    unittest.main()
