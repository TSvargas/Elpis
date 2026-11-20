#!/usr/bin/env python3
"""Testes offline de máscaras, saída sanitizada e guarda de quota de Places."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
import tempfile
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import locais


CHAVE_FICTICIA = "chave-ficticia-de-teste"
ID = "ChI-teste_926"


class Servidor(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def responder(self):
        corpo = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.server.chamadas.append((self.command, self.path, dict(self.headers), corpo))
        self.send_response(self.server.status)
        self.end_headers()
        self.wfile.write(json.dumps(self.server.resposta).encode())

    do_GET = responder
    do_POST = responder


class PlacesTeste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Servidor)
        cls.pool = ThreadPoolExecutor()
        cls.pool.submit(cls.servidor.serve_forever)

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()
        cls.pool.shutdown()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.estado = Path(temp.name)
        self.servidor.chamadas = []
        self.servidor.status = 200
        self.servidor.resposta = {"id": ID}

    def consultar(self, *args):
        def conectar(host, timeout):
            self.assertEqual(host, "places.googleapis.com")
            return http.client.HTTPConnection("127.0.0.1", self.servidor.server_port, timeout=timeout)
        return locais.consultar(locais.argumentos(args), self.estado, CHAVE_FICTICIA, conectar)

    def test_buscar_usa_text_search_e_mascara_ids(self):
        self.servidor.resposta = {"places": [{"id": ID, "websiteUri": "descartar"}], "nextPageToken": "descartar"}
        self.assertEqual(self.consultar("buscar", "Empresa, Recife PE"), {"places": [{"id": ID}]})
        metodo, caminho, headers, corpo = self.servidor.chamadas[0]
        self.assertEqual((metodo, caminho), ("POST", "/v1/places:searchText"))
        self.assertEqual(headers["X-Goog-Api-Key"], CHAVE_FICTICIA)
        self.assertEqual(headers["X-Goog-FieldMask"], "places.id")
        self.assertEqual(json.loads(corpo)["textQuery"], "Empresa, Recife PE")
        self.assertEqual(locais.uso(self.estado)["tentativas_por_sku"], {"635D-A9DD-C520": 1})

    def test_detalhes_pro_e_enterprise_so_projetam_a_mascara(self):
        self.servidor.resposta = {"id": ID, "displayName": {"text": "Empresa", "extra": "descartar"},
                                  "businessStatus": "OPERATIONAL", "nationalPhoneNumber": "000000000",
                                  "websiteUri": "https://example.test"}
        pro = self.consultar("detalhar", ID, "--perfil", "pro", "--uso-externo-maximo", "0")
        enterprise = self.consultar("detalhar", ID, "--perfil", "enterprise", "--uso-externo-maximo", "0",
                                    "--referencia-concessao", "fixture")
        self.assertEqual(pro, {"id": ID, "displayName": {"text": "Empresa"}, "businessStatus": "OPERATIONAL"})
        self.assertEqual(enterprise, {"id": ID, "nationalPhoneNumber": "000000000", "websiteUri": "https://example.test"})
        pro, empresa = self.servidor.chamadas
        self.assertEqual(pro[0], "GET")
        self.assertEqual(pro[1].split("?", 1)[0], f"/v1/places/{ID}")
        self.assertEqual(pro[2]["X-Goog-FieldMask"], "id,displayName,businessStatus,googleMapsUri")
        self.assertEqual(empresa[2]["X-Goog-FieldMask"], "id,nationalPhoneNumber,websiteUri")

    def test_recusa_curinga_perfil_invalido_e_falta_de_concessao(self):
        for args in (("--perfil", "*"), ("--mascara", "*"), ("--perfil", "essentials"), ("--perfil", "enterprise")):
            with self.assertRaises(locais.Falha):
                self.consultar("buscar", "Empresa", *args)
        self.assertEqual(self.servidor.chamadas, [])

    def test_limite_e_consumo_externo_por_sku(self):
        with self.assertRaises(locais.Falha) as erro:
            self.consultar("buscar", "Empresa", "--perfil", "pro")
        self.assertEqual(erro.exception.recibo["erro"], "uso_agregado_nao_delimitado")
        self.servidor.resposta = {"places": []}
        with self.assertRaises(locais.Falha) as erro:
            self.consultar("buscar", "Empresa", "--perfil", "pro", "--uso-externo-maximo", "4500")
        self.assertEqual(erro.exception.recibo["erro"], "teto_mensal_atingido")
        self.consultar("buscar", "Empresa", "--perfil", "pro", "--uso-externo-maximo", "4499")
        with self.assertRaises(locais.Falha) as erro:
            self.consultar("buscar", "Empresa", "--perfil", "pro", "--uso-externo-maximo", "4499")
        self.assertEqual(erro.exception.recibo["erro"], "teto_mensal_atingido")
        self.assertEqual(len(self.servidor.chamadas), 1)

    def test_reserva_concorrente_e_virada_no_pacifico(self):
        antes = datetime(2026, 12, 1, 7, 59, tzinfo=timezone.utc)
        depois = datetime(2026, 12, 1, 8, 0, tzinfo=timezone.utc)

        def tentativa(_):
            try:
                locais.reservar(self.estado, "detalhar", "enterprise", 899, antes)
                return "reservada"
            except locais.Falha as erro:
                return erro.recibo["erro"]

        with ThreadPoolExecutor(max_workers=8) as pool:
            resultados = list(pool.map(tentativa, range(8)))
        self.assertCountEqual(resultados, ["reservada", *(["teto_mensal_atingido"] * 7)])
        locais.reservar(self.estado, "detalhar", "enterprise", 899, depois)
        with locais.contador(self.estado) as conexao:
            self.assertEqual(conexao.execute("SELECT mes, tentativas FROM consumo ORDER BY mes").fetchall(),
                             [("2026-11", 1), ("2026-12", 1)])

    def test_contador_corrompido_falha_fechado(self):
        for bruto in (b"", b"corrompido"):
            (self.estado / locais.BANCO).write_bytes(bruto)
            with self.assertRaises(locais.Falha) as erro:
                self.consultar("detalhar", ID)
            self.assertEqual(erro.exception.recibo["erro"], "contador_indisponivel")
        self.assertFalse(self.servidor.chamadas)

    def test_http_e_resposta_suspeita_sem_vazar_chave_ou_repetir(self):
        self.servidor.resposta = {"error": CHAVE_FICTICIA}
        for status in (403, 429, 302):
            self.servidor.status = status
            with self.assertRaises(locais.Falha) as erro:
                self.consultar("detalhar", ID)
            self.assertEqual(erro.exception.recibo, {"resultado": "FALHOU", "erro": "places_http_falhou", "http": status})
        self.servidor.status = 200
        self.servidor.resposta = {"id": CHAVE_FICTICIA}
        with self.assertRaises(locais.Falha) as erro:
            self.consultar("detalhar", ID)
        self.assertNotIn(CHAVE_FICTICIA, str(erro.exception.recibo))
        self.assertEqual(locais.uso(self.estado)["tentativas_por_sku"], {"5C36-E272-E88F": 4})


if __name__ == "__main__":
    unittest.main()
