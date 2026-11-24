#!/usr/bin/env python3
"""Testes offline da carga mensal, busca e consulta unitária de CNPJ."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, redirect_stderr
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cnpj


BASE = "12ABC34501DE35"
INATIVA = "19131243000197"
MEI = "00000000000191"
MES = "2026-11"
AMOSTRAS = (Path(__file__).resolve().parents[3] / "artefatos/temporarios/receita-cnpj/bruta" / MES)


def zip_csv(linhas):
    texto = io.StringIO(newline="")
    csv.writer(texto, delimiter=";", quoting=csv.QUOTE_ALL).writerows(linhas)
    bruto = io.BytesIO()
    with ZipFile(bruto, "w", compression=ZIP_DEFLATED) as arquivo:
        arquivo.writestr("fixture.csv", texto.getvalue().encode("latin-1"))
    return bruto.getvalue()


def estabelecimento(documento, nome, situacao, telefones=("", "", "", "")):
    return [documento[:8], documento[8:12], documento[12:], "1", nome, situacao, "20200101",
            "00", "", "", "20200101", "6201501", "6202300", "RUA", "A", "1", "", "CENTRO",
            "01001000", "SP", "7107", *telefones, *([""] * 5)]


class Servidor(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def enviar(self, status, corpo):
        self.send_response(status)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_PROPFIND(self):
        if self.headers.get("Depth") != "1" or not self.rfile.read(int(self.headers["Content-Length"])):
            self.enviar(400, b"")
            return
        if self.path == "/dav/":
            itens = {"": None, "2026-10": None, MES: None, "2026-12": 123}
        elif self.path == f"/dav/{MES}/":
            itens = {nome: len(dados) + (5 if nome == self.server.tamanho_divergente else 0)
                     for nome, dados in self.server.arquivos.items()}
        else:
            self.enviar(404, b"")
            return
        partes = ['<multistatus xmlns="DAV:">']
        for nome, tamanho in itens.items():
            prop = ("<resourcetype><collection/></resourcetype>" if tamanho is None
                    else f"<resourcetype/><getcontentlength>{tamanho}</getcontentlength>")
            partes.append(f"<response><href>{escape(self.path + nome)}</href><propstat><prop>{prop}</prop>"
                          "<status>HTTP/1.1 200 OK</status></propstat></response>")
        partes.append("</multistatus>")
        self.enviar(207, "".join(partes).encode())

    def do_GET(self):
        self.server.gets.append(self.path)
        nome = self.path.removeprefix(f"/dav/{MES}/")
        if nome in self.server.arquivos:
            dados = self.server.arquivos[nome]
            faixa = self.headers.get("Range")
            corte = self.server.truncar.pop(nome, None)
            if faixa:
                inicio = int(faixa.removeprefix("bytes=").rstrip("-"))
                self.send_response(206)
                self.send_header("Content-Length", str(len(dados) - inicio))
                self.send_header("Content-Range", f"bytes {inicio}-{len(dados) - 1}/{len(dados)}")
                self.end_headers()
                self.wfile.write(dados[inicio:])
            elif corte is not None:
                # Anuncia o tamanho inteiro e fecha no meio, como o servidor real.
                self.send_response(200)
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados[:corte])
                self.close_connection = True
            else:
                self.enviar(200, dados)
        elif self.path == f"/api/cnpj/v1/{BASE}":
            self.enviar(200, json.dumps(self.server.fresco).encode())
        else:
            self.enviar(404, b"")


class CnpjTeste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Servidor)
        cls.pool = ThreadPoolExecutor()
        cls.pool.submit(cls.servidor.serve_forever)
        cls.url = f"http://127.0.0.1:{cls.servidor.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()
        cls.pool.shutdown()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pasta = Path(temp.name)
        self.receita = cnpj.Receita(self.url + "/dav/")
        cache = os.environ.get("XDG_CACHE_HOME")
        os.environ["XDG_CACHE_HOME"] = str(self.pasta / "cache")
        self.addCleanup(lambda: os.environ.pop("XDG_CACHE_HOME") if cache is None
                        else os.environ.__setitem__("XDG_CACHE_HOME", cache))
        self.servidor.gets = []
        self.servidor.truncar = {}
        self.servidor.tamanho_divergente = None
        pausas = cnpj.PAUSAS_RETOMADA
        cnpj.PAUSAS_RETOMADA = (0, 0)
        self.addCleanup(setattr, cnpj, "PAUSAS_RETOMADA", pausas)
        self.servidor.arquivos = dict.fromkeys(cnpj.ARQUIVOS, zip_csv([]))
        for nome in ("Cnaes.zip", "Municipios.zip"):
            # As cópias do dossiê servem à construção. A síntese mantém o teste
            # reproduzível após a limpeza do dossiê no encerramento.
            amostra = AMOSTRAS / nome
            dominio = [("6201501", "Desenvolvimento")] if nome.startswith("Cnaes") else [("7107", "SAO PAULO")]
            self.servidor.arquivos[nome] = amostra.read_bytes() if amostra.is_file() else zip_csv(dominio)
        self.servidor.arquivos.update({
            "Qualificacoes.zip": zip_csv([("49", "Sócio-administrador")]),
            "Naturezas.zip": zip_csv([("2062", "Sociedade Empresária Limitada")]),
            "Motivos.zip": zip_csv([("00", "Sem motivo")]),
            "Paises.zip": zip_csv([("105", "Brasil")]),
            "Simples.zip": zip_csv([
                (MEI[:8], "S", "20200101", "00000000", "S", "20200101", "00000000"),
                (BASE[:8], "N", "20190101", "20231231", "N", "00000000", "00000000"),
            ]),
            "Estabelecimentos0.zip": zip_csv([
                estabelecimento(BASE, 'Árvore Azul "Norte"', "02"),
                estabelecimento(INATIVA, "Conta inativa", "08"),
                estabelecimento(MEI, "Conta MEI", "02"),
            ]),
            "Empresas0.zip": zip_csv([
                (doc[:8], nome, "2062", "49", "500,00", "03", "")
                for doc, nome in ((BASE, "Companhia Áurea"), (INATIVA, "Inativa S.A."), (MEI, "MEI Ltda."))
            ]),
            "Socios0.zip": zip_csv([
                (BASE[:8], "2", "Sócia Sintética", "***123456**", "49", "20220301", "105", "***123456**", "R", "00", "4"),
                (BASE[:8], "2", "Dado fora do padrão", "11122233344", "49", "20220301", "", "", "", "00", "1"),
                (MEI[:8], "2", "Sócio fora do recorte", "***000000**", "49", "20220301", "", "", "", "00", "0"),
            ]),
        })
        self.servidor.fresco = {"cnpj": BASE, "razao_social": "Companhia Áurea", "email": "omitido",
                               "qsa": [{"nome_socio": "Sócia Sintética", "identificador_de_socio": 2,
                                        "cnpj_cpf_do_socio": "***123456**", "cpf_representante_legal": "descartar"}]}

    def atualizar(self, *, ativos=True, incluir_mei=False, forcar=False):
        with redirect_stderr(io.StringIO()):
            return cnpj.atualizar(self.pasta, ativos=ativos, incluir_mei=incluir_mei, receita=self.receita,
                                  forcar=forcar)

    def executar(self, *args):
        return cnpj.executar(cnpj.argumentos(["--diretorio", str(self.pasta), *args]))

    def test_publica_carga_e_busca_nome_cnae_municipio_uf_porte(self):
        recibo = self.atualizar()
        self.assertEqual(recibo["competencia"], MES)
        self.assertEqual(recibo["contagens"], {"estabelecimento": 1, "empresa": 1, "socio": 2, "nomes": 1,
                                               "sem_empresa": 0, "com_telefone": 0,
                                               "telefones_compartilhados": 0})
        self.assertEqual(len(self.servidor.gets), 37)
        for trecho in ("aurea", 'azul "norte"', "ÁU"):
            dados = self.executar("buscar", "--nome", trecho, "--cnae", "6201-5/01", "--uf", "sp",
                                  "--municipio", "São Paulo", "--porte", "03")
            self.assertEqual([empresa["cnpj"] for empresa in dados["empresas"]], [BASE])
            self.assertNotIn("Sócia Sintética", str(dados))
        self.assertEqual(self.executar("buscar", "--municipio", "7107", "--uf", "RJ")["empresas"], [])

    def test_quadro_por_cnpj_alfanumerico_e_prune(self):
        self.atualizar()
        dados = self.executar("consultar", "--cnpj", "12.ABC.345/01de-35")
        self.assertEqual(dados["cadastro"]["cnpj"], BASE)
        self.assertEqual(dados["socios"][1]["documento"], "***123456**")
        self.assertIsNone(dados["socios"][0]["documento"])
        self.assertNotIn("representante", str(dados))
        with self.assertRaises(cnpj.Falha):
            self.executar("consultar", "--cnpj", MEI)
        self.atualizar(ativos=False, incluir_mei=True)
        self.assertTrue(self.executar("consultar", "--cnpj", MEI)["cadastro"]["opcao_pelo_mei"])
        self.assertEqual(self.executar("consultar", "--cnpj", INATIVA)["cadastro"]["situacao_cadastral"], "08")
        primeira = self.executar("buscar", "--uf", "SP", "--limite", "1")
        self.assertTrue(primeira["truncado"])
        seguinte = self.executar("buscar", "--uf", "SP", "--limite", "1",
                                 "--depois", primeira["empresas"][0]["cnpj"].lower())
        self.assertGreater(seguinte["empresas"][0]["cnpj"], primeira["empresas"][0]["cnpj"])
        with self.assertRaises(cnpj.Falha):
            self.executar("buscar", "--uf", "SP", "--depois", "123")

    def test_poucos_estabelecimentos_sem_empresa_entram_pelo_nome_fantasia(self):
        documentos = [f"{10_000_000 + i:08d}000100" for i in range(1, 200)]
        self.servidor.arquivos["Estabelecimentos1.zip"] = zip_csv(
            [estabelecimento(doc, f"Loja {i}", "02") for i, doc in enumerate(documentos)])
        self.servidor.arquivos["Empresas1.zip"] = zip_csv(
            [(doc[:8], f"Empresa {i}", "2062", "49", "1,00", "01", "") for i, doc in enumerate(documentos[1:])])
        recibo = self.atualizar()
        contagens = recibo["contagens"]
        self.assertEqual((contagens["estabelecimento"], contagens["nomes"], contagens["sem_empresa"]), (200, 200, 1))

    def test_empresa_repetida_entre_arquivos_vale_a_primeira(self):
        self.servidor.arquivos["Empresas1.zip"] = zip_csv([(BASE[:8], "Repetida S.A.", "2062", "49", "1,00", "05", "")])
        recibo = self.atualizar()
        self.assertEqual(recibo["contagens"]["empresa"], 1)
        self.assertEqual(self.executar("consultar", "--cnpj", BASE)["cadastro"]["razao_social"], "Companhia Áurea")

    def test_cache_da_competencia_evita_novo_download(self):
        self.atualizar()
        self.servidor.gets = []
        recibo = self.atualizar(ativos=False, incluir_mei=True)
        self.assertEqual(recibo["competencia"], MES)
        self.assertEqual(self.servidor.gets, [])
        antiga = self.pasta / "cache" / "orison/cnpj/2026-10"
        antiga.mkdir(parents=True)
        self.atualizar()
        self.assertFalse(antiga.exists())

    def test_telefone_em_e164_com_nono_digito_e_numero_compartilhado(self):
        for entrada, esperado in (
                (("11", "33334444"), "+551133334444"), (("0047", "34371037"), "+554734371037"),
                (("11", "98765432"), "+5511998765432"), (("21", "987654321"), "+5521987654321"),
                (("20", "33334444"), None), (("11", "13334444"), None), (("11", "33333333"), None),
                (("11", "887654321"), None), (("", "33334444"), None), (("11", "3333444"), None)):
            self.assertEqual(cnpj.telefone(*entrada), esperado, entrada)
        contador = ("47", "30001000", "", "")
        documentos = [f"{20_000_000 + i:08d}000100" for i in range(5)]
        self.servidor.arquivos["Estabelecimentos0.zip"] = zip_csv([
            estabelecimento(BASE, "Árvore Azul", "02", ("11", "33334444", "0011", "98765432")),
            *(estabelecimento(doc, f"Cliente {i}", "02", contador) for i, doc in enumerate(documentos)),
            estabelecimento(documentos[0][:8] + "000280", "Filial", "02", contador),
        ])
        self.servidor.arquivos["Empresas1.zip"] = zip_csv(
            [(doc[:8], f"Cliente {i} Ltda", "2062", "49", "1,00", "03", "") for i, doc in enumerate(documentos)])
        recibo = self.atualizar()
        self.assertEqual((recibo["contagens"]["com_telefone"], recibo["contagens"]["telefones_compartilhados"]),
                         (7, 1))
        cadastro = self.executar("consultar", "--cnpj", BASE)["cadastro"]
        self.assertEqual(cadastro["telefones_receita"], [
            {"numero": "+551133334444", "empresas_no_numero": 1, "compartilhado": False},
            {"numero": "+5511998765432", "empresas_no_numero": 1, "compartilhado": False}])
        self.assertNotIn("telefone_1", cadastro)
        empresas = self.executar("buscar", "--nome", "Cliente", "--limite", "10")["empresas"]
        self.assertEqual({e["telefones_receita"][0]["numero"] for e in empresas}, {"+554730001000"})
        self.assertTrue(all(e["telefones_receita"][0]["empresas_no_numero"] == 5 for e in empresas))
        self.assertTrue(all(e["telefones_receita"][0]["compartilhado"] for e in empresas))

    def test_base_sem_versao_recarrega_e_consulta_sem_telefone(self):
        self.atualizar()
        caminho = self.pasta / cnpj.BANCO
        with closing(sqlite3.connect(caminho)) as banco, banco:
            banco.executescript("""ALTER TABLE metadados DROP COLUMN versao;
                ALTER TABLE estabelecimento DROP COLUMN telefone_1;
                ALTER TABLE estabelecimento DROP COLUMN telefone_2;
                DROP TABLE telefone_uso;""")
        self.assertEqual(self.executar("consultar", "--cnpj", BASE)["cadastro"]["telefones_receita"], [])
        self.assertEqual(self.executar("buscar", "--uf", "SP")["empresas"][0]["telefones_receita"], [])
        self.assertIsNone(cnpj.publicada(self.pasta))
        self.assertEqual(self.atualizar()["resultado"], "ATUALIZADA")
        self.assertEqual(cnpj.publicada(self.pasta), (MES, 1, 0, cnpj.VERSAO_ESQUEMA))

    def test_competencia_ja_publicada_nao_recarrega(self):
        # A rotina semanal roda sem custo enquanto a Receita não publica mês novo.
        self.atualizar()
        self.servidor.gets = []
        self.assertEqual(self.atualizar(), {"resultado": "JA_ATUALIZADA", "competencia": MES})
        self.assertEqual(self.servidor.gets, [])
        self.assertEqual(self.atualizar(forcar=True)["resultado"], "ATUALIZADA")

    def test_zip_corrompido_sai_do_cache(self):
        nome = "Cnaes.zip"
        bruto = bytearray(self.servidor.arquivos[nome])
        bruto[bruto.index(b"PK\x01\x02") + 16] ^= 0x01
        self.servidor.arquivos[nome] = bruto
        with self.assertRaises(cnpj.Falha):
            self.atualizar()
        self.assertFalse((self.pasta / "cache" / "orison/cnpj" / MES / nome).exists())

    def test_download_cortado_retoma_por_faixa(self):
        caminho = f"/dav/{MES}/Empresas0.zip"
        self.servidor.truncar = {"Empresas0.zip": len(self.servidor.arquivos["Empresas0.zip"]) // 2}
        recibo = self.atualizar()
        self.assertEqual(recibo["contagens"]["empresa"], 1)
        self.assertEqual(self.servidor.gets.count(caminho), 2)

    def test_tamanho_divergente_e_carga_interrompida_preservam_banco(self):
        self.atualizar()
        banco = self.pasta / cnpj.BANCO
        inode = banco.stat().st_ino
        self.servidor.tamanho_divergente = "Simples.zip"
        # Recarga forçada da mesma competência: a falha preserva o banco publicado.
        with self.assertRaises(cnpj.Falha) as erro:
            self.atualizar(forcar=True)
        self.assertEqual(erro.exception.recibo["erro"], "tamanho_zip_divergente")
        self.servidor.tamanho_divergente = None
        self.servidor.arquivos["Empresas0.zip"] = zip_csv([("linha", "incompleta")])
        with self.assertRaises(cnpj.Falha) as erro:
            self.atualizar(forcar=True)
        self.assertEqual(erro.exception.recibo["erro"], "layout_csv_invalido")
        self.assertEqual(banco.stat().st_ino, inode)
        self.assertEqual(list(self.pasta.glob(".carga-*")), [])

    def test_lote_incompleto_e_contagem_divergente(self):
        originais = self.servidor.arquivos.copy()
        del self.servidor.arquivos["Socios0.zip"]
        with self.assertRaises(cnpj.Falha) as erro:
            self.atualizar()
        self.assertEqual(erro.exception.recibo["erro"], "competencia_incompleta")
        self.assertFalse(self.servidor.gets)
        self.servidor.arquivos = {**originais, "Empresas0.zip": zip_csv([])}
        with self.assertRaises(cnpj.Falha) as erro:
            self.atualizar()
        self.assertEqual(erro.exception.recibo["erro"], "contagem_cadastral_divergente")
        self.assertFalse((self.pasta / cnpj.BANCO).exists())

    def test_crc_divergente_em_zip_com_tamanho_correto(self):
        nome = "Cnaes.zip"
        bruto = bytearray(self.servidor.arquivos[nome])
        # CRC do primeiro membro no diretório central do ZIP.
        posicao = bruto.index(b"PK\x01\x02") + 16
        bruto[posicao] ^= 0x01
        self.servidor.arquivos[nome] = bruto
        with self.assertRaises(cnpj.Falha) as erro:
            self.atualizar()
        self.assertEqual(erro.exception.recibo["erro"], "zip_ou_csv_invalido")
        self.assertFalse((self.pasta / cnpj.BANCO).exists())

    def test_fresco_sem_chave_e_sem_payload_fora_do_recorte(self):
        with patch.object(cnpj.time, "sleep") as intervalo:
            dados = cnpj.consultar_fresco(self.pasta, BASE, self.url + "/api/cnpj/v1/")
        intervalo.assert_called_once_with(1)
        self.assertEqual(self.servidor.gets, [f"/api/cnpj/v1/{BASE}"])
        self.assertEqual(dados["socios"][0]["documento"], "***123456**")
        self.assertNotIn("cpf_representante", str(dados))
        self.assertNotIn("email", dados["cadastro"])
        self.assertFalse((self.pasta / cnpj.BANCO).exists())

    def test_recusa_cnpj_invalido_e_lista_antes_da_rede(self):
        for entrada in ("00000000000000", f"{BASE},{INATIVA}"):
            with self.assertRaises(cnpj.CnpjInvalido):
                self.executar("consultar", "--cnpj", entrada, "--fresco")
        self.assertFalse(self.servidor.gets)

    def test_esquema_v3_simples_capital_cnae_secundario_dominios_matriz_e_byte_0x8f(self):
        # Injeta byte 0x8F (issue #68 de aphonsoar) e filial no mesmo CNPJ básico
        filial = BASE[:8] + "000216"
        est_filial = estabelecimento(filial, "Filial Árvore", "02")
        est_filial[3] = "2"
        self.servidor.arquivos["Estabelecimentos0.zip"] = zip_csv([
            estabelecimento(BASE, 'Árvore Azul "Norte"', "02"),
            est_filial,
        ])
        bruto_emp = io.BytesIO()
        with ZipFile(bruto_emp, "w", compression=ZIP_DEFLATED) as zf:
            zf.writestr(
                "fixture.csv",
                f'"{BASE[:8]}";"Companhia\x8f Áurea";"2062";"49";"150.000,50";"03";""\r\n'.encode("latin-1"),
            )
        self.servidor.arquivos["Empresas0.zip"] = bruto_emp.getvalue()
        self.servidor.arquivos["Cnaes.zip"] = zip_csv([
            ("6201501", "Desenvolvimento de software"),
            ("6202300", "Consultoria em software"),
        ])
        self.atualizar()

        # Busca por CNAE secundário, somente matriz, capital mínimo, natureza jurídica e Simples=n
        busca = self.executar(
            "buscar",
            "--cnae",
            "6202-3/00",
            "--incluir-cnae-secundario",
            "--somente-matriz",
            "--simples",
            "n",
            "--capital-min",
            "100000",
            "--natureza-juridica",
            "2062",
        )
        self.assertEqual([e["cnpj"] for e in busca["empresas"]], [BASE])
        emp = busca["empresas"][0]
        self.assertEqual(emp["razao_social"], "Companhia Áurea")
        self.assertEqual(emp["capital_social"], 150000.5)
        self.assertFalse(emp["opcao_pelo_simples"])
        self.assertEqual(emp["data_opcao_simples"], "20190101")
        self.assertEqual(emp["data_exclusao_simples"], "20231231")
        self.assertEqual(emp["estabelecimentos_ativos"], 2)
        self.assertEqual(emp["natureza_juridica_descricao"], "Sociedade Empresária Limitada")
        self.assertEqual(self.executar("buscar", "--simples", "s")["empresas"], [])
        self.assertEqual(self.executar("buscar", "--capital-min", "200000")["empresas"], [])

        # Consulta detalhada traz descrições de domínio, CNAE secundário detalhado e faixa etária
        detalhe = self.executar("consultar", "--cnpj", BASE)
        cad = detalhe["cadastro"]
        self.assertEqual(cad["motivo_situacao_descricao"], "Sem motivo")
        self.assertEqual(cad["cnaes_secundarios"], ["6202300"])
        self.assertEqual(cad["cnaes_secundarios_detalhados"], [{"codigo": "6202300", "descricao": "Consultoria em software"}])
        self.assertEqual(cad["estabelecimentos_ativos"], 2)
        socios_por_nome = {s["nome"]: s for s in detalhe["socios"]}
        self.assertEqual(socios_por_nome["Sócia Sintética"]["faixa_etaria"], "4")
        self.assertEqual(socios_por_nome["Sócia Sintética"]["faixa_etaria_descricao"], "31 a 40 anos")
        self.assertEqual(socios_por_nome["Sócia Sintética"]["pais_descricao"], "Brasil")

    def test_simples_distingue_s_n_branco_e_linha_ausente(self):
        sem_linha = "11222333000181"
        self.servidor.arquivos["Estabelecimentos1.zip"] = zip_csv([
            estabelecimento(sem_linha, "Sem linha no Simples", "02"),
        ])
        self.servidor.arquivos["Empresas1.zip"] = zip_csv([
            (sem_linha[:8], "Sem linha no Simples Ltda", "2062", "49", "1,00", "03", ""),
        ])
        self.servidor.arquivos["Simples.zip"] = zip_csv([
            (BASE[:8], "N", "20190101", "20231231", "N", "00000000", "00000000"),
            (MEI[:8], "S", "20200101", "00000000", "S", "20200101", "00000000"),
            (INATIVA[:8], "", "00000000", "00000000", "", "00000000", "00000000"),
        ])
        with patch.object(cnpj, "LOTE_SIMPLES", 2):
            self.atualizar(ativos=False, incluir_mei=True)
        empresas = self.executar("buscar", "--uf", "SP")["empresas"]
        self.assertEqual({e["cnpj"]: e["opcao_pelo_simples"] for e in empresas},
                         {BASE: False, MEI: True, INATIVA: None, sem_linha: None})
        self.assertEqual([e["cnpj"] for e in self.executar("buscar", "--simples", "s")["empresas"]], [MEI])
        self.assertEqual([e["cnpj"] for e in self.executar("buscar", "--simples", "n")["empresas"]], [BASE])
        for documento in (INATIVA, sem_linha):
            cadastro = self.executar("consultar", "--cnpj", documento)["cadastro"]
            self.assertIsNone(cadastro["opcao_pelo_simples"])
            self.assertIsNone(cadastro["data_opcao_simples"])
        self.assertIs(self.executar("consultar", "--cnpj", MEI)["cadastro"]["opcao_pelo_mei"], True)

    def test_v2_consultavel_sem_simples_e_sem_faixa_etaria(self):
        self.atualizar()
        with closing(sqlite3.connect(self.pasta / cnpj.BANCO)) as banco, banco:
            banco.executescript("""DROP TABLE simples;
                ALTER TABLE socio DROP COLUMN faixa_etaria;
                UPDATE metadados SET versao = 2;""")
        self.assertEqual(cnpj.publicada(self.pasta), (MES, 1, 0, 2))
        ficha = self.executar("buscar", "--uf", "SP")["empresas"][0]
        self.assertEqual(ficha["cnpj"], BASE)
        self.assertIsNone(ficha["opcao_pelo_simples"])
        detalhe = self.executar("consultar", "--cnpj", BASE)
        self.assertIsNone(detalhe["cadastro"]["opcao_pelo_simples"])
        self.assertTrue(all(s["faixa_etaria"] is None for s in detalhe["socios"]))
        for filtro in ("s", "n"):
            with self.assertRaises(cnpj.Falha) as erro:
                self.executar("buscar", "--simples", filtro)
            self.assertEqual(erro.exception.recibo["erro"], "esquema_simples_ausente_recarregue_a_base")
        self.assertEqual(self.atualizar()["resultado"], "ATUALIZADA")
        self.assertEqual(cnpj.publicada(self.pasta), (MES, 1, 0, 3))

    def test_simples_insere_lote_antes_do_fim_e_reverte_simples_e_mei_juntos(self):
        self.servidor.arquivos["Simples.zip"] = zip_csv([
            (MEI[:8], "S", "20200101", "00000000", "S", "20200101", "00000000"),
            (BASE[:8], "N", "20190101", "20231231", "N", "00000000", "00000000"),
            ("linha inválida depois do primeiro lote",),
        ])
        with closing(sqlite3.connect(":memory:")) as banco, patch.object(cnpj, "LOTE_SIMPLES", 2):
            sql = []
            banco.set_trace_callback(sql.append)
            with self.assertRaises(cnpj.Falha) as erro, redirect_stderr(io.StringIO()):
                cnpj.carregar(banco, self.receita, MES, self.receita.arquivos(MES),
                              self.pasta, ativos=True, incluir_mei=True)
            self.assertEqual(erro.exception.recibo["erro"], "layout_csv_invalido")
            transacao = [s.split()[0] if not s.startswith("INSERT OR REPLACE") else s.split()[4]
                         for s in sql if s.startswith(("BEGIN", "INSERT OR REPLACE", "COMMIT", "ROLLBACK"))]
            self.assertEqual(transacao[-5:], ["BEGIN", "simples", "simples", "mei", "ROLLBACK"])
            self.assertEqual(banco.execute("SELECT count(*) FROM simples").fetchone()[0], 0)
            self.assertEqual(banco.execute("SELECT count(*) FROM mei").fetchone()[0], 0)

    def test_conta_so_estabelecimentos_ativos_mesmo_com_inativas_incluidas(self):
        registros = [estabelecimento(BASE, "Matriz ativa", "02"),
                     estabelecimento(BASE[:8] + "000216", "Filial baixada", "08"),
                     estabelecimento(BASE[:8] + "000397", "Filial ativa", "2")]
        for registro in registros[1:]:
            registro[3] = "2"
        self.servidor.arquivos["Estabelecimentos0.zip"] = zip_csv(registros)
        self.atualizar()
        self.assertEqual(len(self.executar("buscar", "--uf", "SP")["empresas"]), 2)
        with patch.object(cnpj, "Receita", return_value=self.receita), redirect_stderr(io.StringIO()):
            self.assertEqual(self.executar("atualizar", "--incluir-inativas")["resultado"], "ATUALIZADA")
        empresas = self.executar("buscar", "--uf", "SP")["empresas"]
        self.assertEqual(len(empresas), 3)
        self.assertIn("08", {e["situacao_cadastral"] for e in empresas})
        self.assertEqual({e["estabelecimentos_ativos"] for e in empresas}, {2})
        cadastro = self.executar("consultar", "--cnpj", BASE)["cadastro"]
        self.assertEqual(cadastro["estabelecimentos_ativos"], 2)


if __name__ == "__main__":
    unittest.main()
