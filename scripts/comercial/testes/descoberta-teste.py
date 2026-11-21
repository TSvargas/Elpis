"""Gates offline dos mecanismos de descoberta e contatos corporativos."""

from contextlib import closing, redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from importlib import import_module
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apify
import lugares
import sites

pj = import_module("contatos-pj")
AGORA = datetime(2026, 11, 20, tzinfo=timezone.utc)
CNPJ = "12345678000195"
TOKEN_TESTE = "token-sintetico-que-nao-pode-sair"
LUGAR = {
    "id": "overture-1", "nome": "Metal Ágil", "nome_normalizado": "metal agil",
    "categoria": "factory", "taxonomia": "steel_mill",
    "confianca_fonte": 0.85, "fontes": ["meta"],
    "enderecos": [{"municipio": "São Paulo", "municipio_normalizado": "sao paulo",
                   "uf": "BR-SP", "endereco": "Rua Sul, 7 Centro", "cep": "01010-000"}],
    "sites": ["https://www.empresa.com.br"], "telefones": ["(11) 3000-1234"],
    "emails": ["contato@empresa.com.br", "joao@empresa.com.br", "contato@gmail.com"],
    "redes": ["https://www.linkedin.com/company/empresa", "https://www.linkedin.com/in/joao"],
}
GOOGLE = {
    "placeId": "google-1", "website": "https://www.empresa.com.br/", "title": "Metal Ágil",
    "countryCode": "BR", "phone": "(11) 3000-1234", "totalScore": 4.2, "reviewsCount": 10,
    "emails": LUGAR["emails"], "reviews": [{"reviewerName": "Pessoa Física"}],
    "ownerUpdates": [{"author": "Pessoa Física"}],
}


class Arquivos(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.dir = Path(temporario.name)
        self.op = pj.carregar_oposicao(self.dir / "ausente.json")


class Lugares(Arquivos):
    def test_publicacao_atomica_release_e_forcar(self):
        anterior = {"release": "2026-11-18.0", "amostra_municipio": None,
                    "bbox": json.dumps(lugares.BRASIL), "lugares": 5, "ids_distintos": 5}
        comandos = []

        def duck_falso(banco, sql, *, leitura=False, **_):
            comandos.append(sql)
            if leitura:
                self.assertEqual(banco.read_bytes(), b"base nova")
            else:
                self.assertNotEqual(banco.parent, self.dir)
                self.assertIn("upper(a.country) = 'BR'", sql)
                self.assertIn("bbox.xmin >=", sql)
                self.assertIn('taxonomy."primary"', sql)
                self.assertIn("basic_category", sql)
                self.assertIn(pj.EMAIL_PJ, sql)
                banco.write_bytes(b"base nova")
            return [anterior]

        atualizar = lambda **kw: lugares.atualizar(self.dir, consultar_release=lambda: anterior["release"],
                                                   executar=duck_falso, **kw)
        self.assertEqual(atualizar()["resultado"], "ATUALIZADA")
        self.assertEqual(atualizar()["resultado"], "JA_ATUALIZADA")
        self.assertNotIn("read_parquet", comandos[-1])
        self.assertEqual(atualizar(forcar=True)["resultado"], "ATUALIZADA")
        anterior["ids_distintos"] = 4
        with self.assertRaisesRegex(pj.Falha, "id_duplicado"):
            atualizar(forcar=True)
        self.assertEqual((self.dir / lugares.BANCO).read_bytes(), b"base nova")

    def test_cli_duckdb_le_json_e_usa_somente_leitura_em_consulta(self):
        falso = subprocess.CompletedProcess([], 0, stdout='[]\n[{"lugares":5}]\n', stderr="")
        with patch.object(lugares.subprocess, "run", return_value=falso) as chamada:
            self.assertEqual(lugares.duck(self.dir / lugares.BANCO, "SELECT 1", leitura=True), [{"lugares": 5}])
        self.assertIn("-readonly", chamada.call_args.args[0])
        self.assertIn("autoinstall_known_extensions=false", chamada.call_args.kwargs["input"])

    def test_busca_filtros_oposicao_e_atribuicao(self):
        base = self.dir / lugares.BANCO
        base.touch()
        args = lugares.argumentos(["buscar", "--nome", "Metal Ágil", "--municipio", "São Paulo",
                                   "--categoria", "factory", "--limite", "2"])

        def executar(_, sql, *, leitura):
            self.assertTrue(leitura)
            for trecho in ("'metal agil'", "'sao paulo'", "'factory'", "LIMIT 50"):
                self.assertIn(trecho, sql)
            return [LUGAR, dict(LUGAR, id="outro", telefones=["+551130001234"])]

        dados = lugares.buscar(base, args, self.op, executar)
        self.assertEqual(dados["locais"][0]["emails_institucionais"], ["contato@empresa.com.br"])
        self.assertEqual(dados["locais"][0]["redes"], ["https://linkedin.com/company/empresa"])
        self.op["dominios"].add("empresa.com.br")
        self.assertEqual(lugares.buscar(base, args, self.op, executar)["locais"], [])
        self.assertIn("Foursquare", lugares.ATRIBUICAO["foursquare"])

    def test_casamento_confere_nome_municipio_endereco_e_empate(self):
        base = self.dir / lugares.BANCO
        base.touch()
        receita = self.dir / "cnpj.sqlite"
        with closing(sqlite3.connect(receita)) as banco, banco:
            banco.executescript("""
            CREATE TABLE estabelecimento(cnpj TEXT, cnpj_basico TEXT, nome_fantasia TEXT, uf TEXT,
                cep TEXT, tipo_logradouro TEXT, logradouro TEXT, numero TEXT, codigo_municipio TEXT);
            CREATE TABLE empresa(cnpj_basico TEXT, razao_social TEXT);
            CREATE TABLE dominio(tipo TEXT, codigo TEXT, descricao TEXT);
            INSERT INTO empresa VALUES ('12345678','METALURGICA AGIL LTDA');
            INSERT INTO dominio VALUES ('Municipios','7107','SAO PAULO');
            """)
            banco.execute("INSERT INTO estabelecimento VALUES (?,'12345678','METAL ÁGIL','SP',"
                          "'01010000','RUA','SUL','7','7107')", (CNPJ,))
        candidatos = [LUGAR, dict(LUGAR, id="outra-uf",
                                  enderecos=[dict(LUGAR["enderecos"][0], uf="BR-PR")])]

        def executar(_, sql, *, leitura):
            self.assertTrue(leitura)
            for trecho in ("'metal agil'", "'metalurgica agil'", "'sao paulo'"):
                self.assertIn(trecho, sql)
            return [dict(candidato, cnpj=CNPJ) for candidato in candidatos]

        def consultar():
            return lugares.casar(base, receita, [CNPJ], self.op, executar)

        self.assertEqual(consultar()[0]["nota_casamento"], 100)
        candidatos.append(dict(LUGAR, id="empate"))
        self.assertEqual(consultar(), [{"cnpj": CNPJ, "resultado": "AMBIGUO"}])
        candidatos.pop()
        self.op["telefones"].add("+551130001234")
        self.assertEqual(consultar(), [])
        self.op["cnpjs"].add(CNPJ)
        self.assertEqual(lugares.casar(base, self.dir / "ausente.sqlite", [CNPJ], self.op), [])

    def test_nota_e_candidatos_por_telefone_da_receita(self):
        ficha = {"cnpj": CNPJ, "razao_social": "JOSE DA SILVA ALIMENTOS LTDA", "nome_fantasia": "",
                 "municipio": "SAO PAULO", "uf": "SP", "cep": "01010000", "logradouro": "SUL", "numero": "7",
                 "telefone_1": "+551133334444", "empresas_1": None,
                 "telefone_2": "+551130001000", "empresas_2": 5}
        endereco = dict(LUGAR["enderecos"][0], cep="04000-000", endereco="Av. Norte, 1")

        def nota(nome, telefones, **mudancas):
            lugar = {"nome_normalizado": nome, "telefones": telefones, "enderecos": [dict(endereco, **mudancas)]}
            return lugares.nota(lugar, ficha)

        self.assertEqual(nota("restaurante do ze", ["+55 11 3333-4444"]), (85, "so_telefone"))
        self.assertEqual(nota("restaurante do ze", ["(11) 3000-1000"]), (0, ""))
        self.assertEqual(nota("jose da silva alimentos", ["11 3333-4444"]), (100, "nome_exato_telefone"))
        self.assertEqual(nota("jose da silva alimentos", ["+551130001000"]), (0, ""))
        self.assertEqual(nota("restaurante do ze", ["+551133334444"], municipio_normalizado="campinas"), (0, ""))
        ficha["empresas_1"] = 2
        self.assertEqual(nota("restaurante do ze", ["+551133334444"]), (0, ""))
        self.assertEqual(nota("jose da silva alimentos", ["+551133334444"]), (100, "nome_exato_telefone"))
        self.assertEqual(nota("jose da silva", ["+551133334444"]), (95, "nome_prefixo_telefone"))

        base = self.dir / lugares.BANCO
        base.touch()
        receita = self.dir / "cnpj.sqlite"
        with closing(sqlite3.connect(receita)) as banco, banco:
            banco.executescript("""
            CREATE TABLE estabelecimento(cnpj TEXT, cnpj_basico TEXT, nome_fantasia TEXT, uf TEXT, cep TEXT,
                tipo_logradouro TEXT, logradouro TEXT, numero TEXT, codigo_municipio TEXT,
                telefone_1 TEXT, telefone_2 TEXT);
            CREATE TABLE telefone_uso(telefone TEXT PRIMARY KEY, empresas INTEGER);
            CREATE TABLE empresa(cnpj_basico TEXT, razao_social TEXT);
            CREATE TABLE dominio(tipo TEXT, codigo TEXT, descricao TEXT);
            INSERT INTO empresa VALUES ('12345678','JOSE DA SILVA ALIMENTOS LTDA');
            INSERT INTO dominio VALUES ('Municipios','7107','SAO PAULO');
            INSERT INTO telefone_uso VALUES ('+551130001000', 9);
            """)
            banco.execute("INSERT INTO estabelecimento VALUES (?,'12345678','','SP','01010000','RUA','SUL','7',"
                          "'7107','+551133334444','+551130001000')", (CNPJ,))
        sql = []

        def executar(_, consulta, *, leitura):
            sql.append(consulta)
            return [dict(LUGAR, id="ze", nome="Restaurante do Zé", nome_normalizado="restaurante do ze",
                         telefones=["+55 11 3333-4444"], enderecos=[endereco], cnpj=CNPJ)]

        casamento, = lugares.casar(base, receita, [CNPJ], self.op, executar)
        self.assertEqual((casamento["resultado"], casamento["evidencia_casamento"]), ("CASADO", "so_telefone"))
        self.assertIn("('12345678000195', '1133334444')", sql[0])
        self.assertNotIn("1130001000", sql[0])

    def test_nota_por_prefixo_endereco_sem_uf_e_cep5(self):
        ficha = {"cnpj": CNPJ, "razao_social": "LOCALIZA SERVICOS PRIME S/A", "nome_fantasia": "",
                 "municipio": "SAO PAULO", "uf": "SP", "cep": "01010000", "logradouro": "SUL", "numero": "7"}
        endereco = LUGAR["enderecos"][0]

        def nota(nome, **mudancas):
            return lugares.nota({"nome_normalizado": nome, "enderecos": [dict(endereco, **mudancas)]}, ficha)

        self.assertEqual(nota("localiza"), (90, "nome_prefixo_cep_endereco"))
        self.assertEqual(nota("localiza", endereco="Av. Norte, 1"), (80, "nome_prefixo_cep"))
        self.assertEqual(nota("localiza", cep="01010-999", uf=None), (75, "nome_prefixo_endereco"))
        self.assertEqual(nota("localiza", cep="01010-999", endereco="Av. Norte, 1"), (0, ""))
        self.assertEqual(nota("localiza servicos prime", cep="01010-999", endereco="Av. Norte, 1"),
                         (70, "nome_exato_cep5"))
        self.assertEqual(nota("localiza servicos prime", uf="BR-PR"), (0, ""))
        self.assertEqual(nota("prime"), (0, ""))
        self.assertEqual(nota("local"), (0, ""))
        self.assertIsNone(lugares.tipo_de_nome("estacionamento", {"park show estacionamento"}))
        self.assertEqual(lugares.tipo_de_nome("wessler embalagens joinville", {"wessler embalagens"}), "prefixo")


class Apify(Arquivos):
    def setUp(self):
        super().setUp()
        self.banco = apify.abrir(self.dir / "apify.sqlite")
        self.addCleanup(self.banco.close)
        self.ordem = []
        self.http = []
        self.status = "SUCCEEDED"
        self.custo = 0.012
        self.erro_http = None
        self.adaptador = apify.Adaptador(self.banco, self.op, verificar=self.guarda, transmitir=self.transmitir,
                                         relogio=lambda: AGORA)

    def guarda(self, operacao):
        self.ordem.append(("guarda", operacao))

    def transmitir(self, operacao, params):
        self.ordem.append(("rede", operacao))
        return apify.online(TOKEN_TESTE, operacao, params, request=self.request)

    def request(self, chave, metodo, url, **opcoes):
        self.assertEqual(chave, TOKEN_TESTE)
        self.http.append((metodo, url, opcoes))
        if metodo == "POST":
            reserva, status = self.banco.execute("SELECT reserva,status FROM execucoes ORDER BY id DESC").fetchone()
            self.assertEqual(reserva, 200000)
            self.assertEqual(status, "RESERVADA")
            if self.erro_http:
                raise pj.Falha("http_apify", http=self.erro_http)
        if url.startswith("/v2/datasets/"):
            return [GOOGLE, dict(GOOGLE, title="Duplicado"),
                    dict(GOOGLE, placeId="fora", countryCode="PT")]
        return {"data": {"id": "run1", "status": self.status, "defaultDatasetId": "dataset1",
                         "usageTotalUsd": self.custo}}

    def buscar(self, *, reserva=200000, modo="sync", forcar=False, limite=10):
        return self.adaptador.buscar("Metalúrgica", "São Paulo", "SP", limite, reserva, modo, forcar)

    def test_tetos_sem_rede(self):
        with self.assertRaisesRegex(pj.Falha, "teto_por_execucao"):
            self.buscar(reserva=500001)
        with self.assertRaisesRegex(pj.Falha, "orcamento_insuficiente"):
            self.buscar(limite=125)
        with self.banco:
            self.banco.execute("INSERT INTO execucoes (consulta,criado,limite,reserva,status) VALUES (?,?,?,?,?)",
                               ("outra", int(AGORA.timestamp()) - 45 * 86400, 50, 4400000, "INDETERMINADA"))
        with self.assertRaisesRegex(pj.Falha, "teto_mensal"):
            self.buscar()
        self.assertEqual(self.ordem, [])
        self.assertEqual(self.http, [])

    def test_post_obrigatorio_projecao_dedupe_e_cache(self):
        saida = self.buscar()
        metodo, url, opcoes = self.http[0]
        self.assertEqual((metodo, urlsplit(url).path), ("POST", apify.BASE + "/runs"))
        query = parse_qs(urlsplit(url).query)
        self.assertEqual(query["maxItems"], ["10"])
        self.assertEqual(query["maxTotalChargeUsd"], ["0.2"])
        self.assertEqual(query["forcePermissionLevel"], ["LIMITED_PERMISSIONS"])
        self.assertEqual(opcoes["dados"]["maxCrawledPlacesPerSearch"], 10)
        self.assertEqual(opcoes["dados"]["locationQuery"], "São Paulo, SP, Brasil")
        self.assertFalse(opcoes["dados"]["scrapeContacts"])
        self.assertFalse(opcoes["dados"]["scrapeReviewsPersonalData"])
        self.assertEqual(opcoes["dados"]["maxReviews"], 0)
        self.assertEqual(saida["custo_real_usd"], 0.012)
        local, = saida["locais"]
        self.assertEqual(local["nome"], GOOGLE["title"])
        self.assertEqual(local["emails_institucionais"], ["contato@empresa.com.br"])
        self.assertEqual(local["quantidade_avaliacoes"], 10)
        dump = " ".join(self.banco.iterdump())
        for proibido in (TOKEN_TESTE, "reviewerName", "Pessoa Física", "joao@", "@gmail.com", "Duplicado"):
            self.assertNotIn(proibido, dump + json.dumps(saida))
        self.assertEqual(self.ordem, [("guarda", "buscar-locais"), ("rede", "buscar-locais"),
                                     ("guarda", "obter-resultados"), ("rede", "obter-resultados")])
        self.op["dominios"].add("empresa.com.br")
        cache = self.buscar(limite=5)
        self.assertEqual((cache["resultado"], cache["custo_consulta_usd"], cache["locais"]), ("CACHE", 0, []))
        self.assertEqual(len(self.http), 2)

    def test_assincrono_reconcilia_e_nao_reposta(self):
        self.status = "RUNNING"
        self.assertEqual(self.buscar(modo="async")["run_id"], "run1")
        self.assertEqual(self.buscar(modo="async", forcar=True)["resultado"], "RUNNING")
        self.assertEqual(apify.consumo(self.banco, AGORA), 200000)
        self.status = "SUCCEEDED"
        dados = self.adaptador.consultar("run1", coletar=True)
        self.assertEqual((dados["resultado"], len(dados["locais"])), ("SUCCEEDED", 1))
        self.assertEqual(apify.consumo(self.banco, AGORA), 12000)
        with self.assertRaisesRegex(pj.Falha, "execucao_fora_do_livro_razao"):
            self.adaptador.consultar("run-de-outro-actor")
        self.assertEqual([metodo for metodo, _, _ in self.http], ["POST", "GET", "GET"])

    def test_reserva_mantida_em_408_e_429(self):
        for http in (408, 429):
            with self.subTest(http=http):
                self.erro_http = http
                with self.assertRaisesRegex(pj.Falha, "http_apify"):
                    self.adaptador.buscar("Empresa " + str(http), "São Paulo", "SP", 10, 200000, "sync", False)
                with self.assertRaisesRegex(pj.Falha, "post_anterior_indeterminado"):
                    self.adaptador.buscar("Empresa " + str(http), "São Paulo", "SP", 10, 200000, "sync", True)
        self.assertEqual(len(self.http), 2)
        self.assertEqual(apify.consumo(self.banco, AGORA), 400000)
        self.assertEqual(self.adaptador.validar(False)["execucoes_sem_id"], 2)

    def test_guarda_recusa_antes_de_reservar_ou_injetar(self):
        def negar(_):
            raise pj.Falha("guarda_recusou")

        self.adaptador.verificar = negar
        with self.assertRaisesRegex(pj.Falha, "guarda_recusou"):
            self.buscar()
        self.assertEqual(apify.consumo(self.banco, AGORA), 0)
        self.assertEqual(self.http, [])

    def test_consumidor_recusa_eco_do_token_e_main_recusa_preinjecao(self):
        saida, erros = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {apify.CHAVE: TOKEN_TESTE}, clear=True), redirect_stdout(saida), redirect_stderr(erros):
            with patch.object(apify, "online", return_value={"nome": TOKEN_TESTE}), \
                    patch.object(sys, "stdin", io.StringIO('["validar",{}]')):
                self.assertEqual(apify.consumidor(), 2)
            self.assertEqual(apify.main(["validar"]), 2)
        self.assertEqual(saida.getvalue(), "")
        self.assertNotIn(TOKEN_TESTE, erros.getvalue())
        self.assertIn("credencial_preinjetada", erros.getvalue())

    def test_comandos_reais_usam_guarda_antes_do_secret_run(self):
        def executar(argv, **opcoes):
            if argv[0] == "secret-run":
                self.assertEqual(argv[1:3], ["APIFY_TOKEN", "--"])
                self.assertEqual(json.loads(opcoes["input"]), ["validar", {}])
                return subprocess.CompletedProcess(argv, 0, '{"conexao":"VALIDADA"}', "")
            return subprocess.CompletedProcess(argv, 0, b"leitura\n", b"")

        adaptador = apify.Adaptador(self.banco, self.op, relogio=lambda: AGORA)
        with patch.object(apify.subprocess, "run", side_effect=executar) as subprocesso:
            self.assertEqual(adaptador.validar(True)["conexao"], "VALIDADA")
        chamadas = [chamada.args[0] for chamada in subprocesso.call_args_list]
        self.assertEqual(chamadas[0], ["escrita-externa", "nivel", "apify-locais", "validar"])
        self.assertEqual(chamadas[1], ["escrita-externa", "guarda", "apify-locais", "validar"])
        self.assertEqual(chamadas[2][:3], ["secret-run", "APIFY_TOKEN", "--"])


class Sites(Arquivos):
    def setUp(self):
        super().setUp()
        self.banco = sqlite3.connect(":memory:")
        self.addCleanup(self.banco.close)
        self.banco.executescript(sites.SCHEMA)
        self.chamadas = []
        self.respostas = {
            "/robots.txt": (200, "text/plain", 'User-agent: *\nDisallow: /contato*\nAllow: /contatos$'),
            "/": (200, "text/html", """
                <a href="/contato">Bloqueado</a><a href="/contatos">Contato</a>
                <a href="/fale-conosco">Terceiro</a>
                <a href="https://outro.com/contato">Fora</a>
                <a href="mailto:contato@empresa.com.br?subject=Hi">Contato</a>
                <a href="mailto:comercial@gmail.com">Gmail</a> joao@empresa.com.br
                <script>financeiro@empresa.com.br</script>
                <a href="https://api.whatsapp.com/send?phone=5511999991234&amp;text=privado">WhatsApp</a>
                <a href="https://www.linkedin.com/company/empresa">LinkedIn</a>
                <a href="https://linkedin.com/in/joao">Perfil pessoal</a>
                <a href="https://instagram.com/empresa/?utm_source=caso">Instagram</a>"""),
            "/contatos": (200, "text/html", '<a href="tel:+551130001234">Ligue</a> Vendas@empresa.com.br'),
        }

    def request(self, url, timeout, tamanho):
        self.chamadas.append(url)
        self.assertLessEqual(timeout, sites.TIMEOUT)
        path = urlsplit(url).path
        self.assertEqual(tamanho, sites.MAX_ROBOTS if path == "/robots.txt" else sites.MAX_HTML)
        status, tipo, bruto = self.respostas[path]
        return status, {"content-type": tipo}, bruto.encode()

    def visitar(self, url):
        with patch.object(sites.time, "sleep"):
            return sites.Visita(url, self.request).extrair(url)

    def test_robots_wildcard_allow_e_limite_de_paginas_com_cache(self):
        url = "https://empresa.com.br/pessoa"
        dados = sites.enriquecer(url, CNPJ, self.op, self.banco, visitar=self.visitar)
        self.assertEqual(dados["emails_institucionais"], ["contato@empresa.com.br", "vendas@empresa.com.br"])
        self.assertEqual(dados["whatsapp"], ["https://wa.me/5511999991234"])
        self.assertEqual(dados["telefones"], ["+551130001234", "+5511999991234"])
        self.assertEqual(dados["redes"], ["https://instagram.com/empresa", "https://linkedin.com/company/empresa"])
        self.assertEqual([urlsplit(u).path for u in self.chamadas], ["/robots.txt", "/", "/contatos"])
        dados = sites.enriquecer("https://www.empresa.com.br/contato", None, self.op, self.banco, visitar=self.visitar)
        self.assertEqual(dados["origem"], "CACHE")
        self.assertEqual(len(self.chamadas), 3)
        self.op["telefones"].add("+5511999991234")
        self.assertEqual(sites.enriquecer(url, CNPJ, self.op, self.banco, visitar=self.visitar), {"resultado": "SUPRIMIDO"})
        self.assertEqual(len(self.chamadas), 3)

    def test_robots_bloqueia_home_e_precedencia_do_agente(self):
        self.respostas["/robots.txt"] = (200, "text/plain",
            "User-agent: *\nAllow: /\nUser-agent: Orison-Elpis\nDisallow: /")
        with self.assertRaisesRegex(pj.Falha, "robots_bloqueou"):
            self.visitar("https://empresa.com.br")
        self.assertEqual(self.chamadas, ["https://empresa.com.br/robots.txt"])

    def test_redirecionamento_fora_do_dominio_e_dns_privado(self):
        def redirecionar(url, *args):
            self.chamadas.append(url)
            return ((404, {}, b"") if url.endswith("/robots.txt")
                    else (302, {"location": "https://outro.com/"}, b""))

        with patch.object(sites.time, "sleep"), self.assertRaisesRegex(pj.Falha, "fora_do_dominio"):
            sites.Visita("https://empresa.com.br", redirecionar).extrair("https://empresa.com.br")
        self.assertEqual(len(self.chamadas), 2)
        self.assertTrue(pj.mesmo_titular("termotecnica.com.br", "www.termotecnica.ind.br"))
        self.assertTrue(pj.mesmo_titular("loja.empresa.com.br", "empresa.com.br"))
        self.assertFalse(pj.mesmo_titular("empresa.com.br", "outra.com.br"))
        self.assertFalse(pj.mesmo_titular("empresa.com", "empresa.com.br"))
        self.assertFalse(pj.mesmo_titular("acme.com.ar", "outra.com.ar"))
        self.assertFalse(pj.mesmo_titular("empresa.gov.br", "empresa.com.br"))
        self.assertFalse(pj.mesmo_titular(None, None))

        def redirecionar_ind(url, *args):
            self.chamadas.append(url)
            if url.endswith("/robots.txt"):
                return 404, {}, b""
            if urlsplit(url).hostname == "empresa.com.br":
                return 301, {"location": "https://www.empresa.ind.br/"}, b""
            return 200, {"content-type": "text/html"}, b'<a href="mailto:vendas@empresa.ind.br">Vendas</a>'

        with patch.object(sites.time, "sleep"):
            dados = sites.Visita("https://empresa.com.br", redirecionar_ind).extrair("https://empresa.com.br")
        self.assertEqual(dados["site"], "https://www.empresa.ind.br/")
        self.assertEqual(dados["emails_institucionais"], ["vendas@empresa.ind.br"])
        with patch.object(sites.socket, "getaddrinfo", return_value=[(0, 0, 0, "", ("127.0.0.1", 443))]), \
                patch.object(sites.http.client, "HTTPSConnection") as conexao:
            with self.assertRaisesRegex(pj.Falha, "endereco_de_rede_nao_publico"):
                sites.requisicao("https://empresa.com.br/", 1, 100)
            conexao.assert_not_called()

    def test_cliente_http_limita_payload_e_identifica_user_agent(self):
        enderecos = [(sites.socket.AF_INET, sites.socket.SOCK_STREAM, 0, "", ("1.1.1.1", 443))]
        with patch.object(sites.socket, "getaddrinfo", return_value=enderecos), \
                patch.object(sites.http.client, "HTTPSConnection") as classe:
            conexao = classe.return_value
            resposta = conexao.getresponse.return_value
            resposta.status = 200
            resposta.getheaders.return_value = [("Content-Length", "101")]
            with self.assertRaisesRegex(pj.Falha, "resposta_site_grande"):
                sites.requisicao("https://empresa.com.br/contato", sites.TIMEOUT, 100)
            classe.assert_called_once_with("empresa.com.br", timeout=sites.TIMEOUT)
            self.assertEqual(conexao.request.call_args.kwargs["headers"]["User-Agent"], "Orison-Elpis/1.0")
            resposta.read1.assert_not_called()
            conexao.close.assert_called_once()

    def test_oposicao_antes_de_rede_e_filtro_de_dominio(self):
        caminho = self.dir / "oposicao.json"
        caminho.write_text(json.dumps({"dominios": ["www.empresa.com.br"], "cnpjs": ["12.345.678/0001-95"]}))
        oposicao = pj.carregar_oposicao(caminho)
        for url, cnpj in (("https://sub.empresa.com.br/", None), ("https://outra.com.br/", CNPJ)):
            self.assertEqual(sites.enriquecer(url, cnpj, oposicao, self.banco, visitar=self.visitar),
                             {"resultado": "SUPRIMIDO"})
        self.assertEqual(self.chamadas, [])
        self.assertEqual(pj.emails_pj(["vendas@empresa.com.br", "vendas@outra.com.br",
                                      "joao@empresa.com.br", "contato@gmail.com"],
                                      ["https://www.empresa.com.br", "https://gmail.com"]), ["vendas@empresa.com.br"])

    def test_cache_reaplica_normalizacao_atual(self):
        payload = {"site": "https://empresa.com.br/", "sites": ["https://empresa.com.br/", "https://youtube.com/@empresa"],
                   "telefones": ["+5508005126655", "+551130001234"], "emails_institucionais": ["vendas@empresa.com.br"],
                   "redes": [], "dominio": "empresa.com.br", "paginas_lidas": 1, "whatsapp": []}
        with self.banco:
            self.banco.execute("INSERT INTO sites VALUES (?,?,?)", ("empresa.com.br", json.dumps(payload), 2 ** 40))
        dados = sites.enriquecer("https://empresa.com.br", None, self.op, self.banco, visitar=self.fail)
        self.assertEqual(dados["origem"], "CACHE")
        self.assertEqual(dados["sites"], ["https://empresa.com.br/"])
        self.assertEqual(dados["telefones"], ["+551130001234"])
        self.assertEqual(dados["redes"], ["https://youtube.com/@empresa"])
        self.assertEqual(dados["emails_institucionais"], ["vendas@empresa.com.br"])

    def test_perfil_de_plataforma_nao_vira_site(self):
        dados = pj.contatos(["https://www.youtube.com/channel/UCabc", "https://m.facebook.com/empresa",
                             "https://www.empresa.com.br"], emails=["contato@empresa.com.br"])
        self.assertEqual(dados["site"], "https://www.empresa.com.br/")
        self.assertEqual(dados["sites"], ["https://www.empresa.com.br/"])
        self.assertEqual(dados["emails_institucionais"], ["contato@empresa.com.br"])
        self.assertEqual(dados["redes"], ["https://facebook.com/empresa", "https://youtube.com/channel/UCabc"])
        self.assertIsNone(pj.contatos(["https://wa.me/5547999999999"])["site"])
        self.assertIsNone(pj.site_pj("https://linktr.ee/empresa"))
        self.assertIsNone(pj.telefone("0800 512 6655"))
        self.assertIsNone(pj.telefone("+55 0800 512 6655"))
        self.assertEqual(pj.telefone("(47) 3227-0885"), "+554732270885")
        self.assertEqual(pj.site_pj("empresa.com.br"), "https://empresa.com.br/")
        erro = io.StringIO()
        with redirect_stderr(erro):
            self.assertEqual(sites.main(["enriquecer", "--url", "https://www.youtube.com/@empresa"]), 2)
        self.assertEqual(json.loads(erro.getvalue())["erro"], "url_ou_cnpj_invalido")


if __name__ == "__main__":
    unittest.main()
