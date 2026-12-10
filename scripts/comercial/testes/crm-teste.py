"""Exercita o adaptador com um servidor HTTP local e dados sintéticos."""

from collections import deque
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import http.client
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import time
import unittest
from urllib.parse import parse_qs, urlsplit
from uuid import UUID


SPEC = importlib.util.spec_from_file_location("crm", Path(__file__).parents[1] / "crm.py")
crm = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(crm)
CNPJ = "12ABC34501DE35"
EMAIL = "contato@example.test"
BOT = str(UUID(int=100))
OUTSIDE = str(UUID(int=999))
NOTE_TITLE = "Pesquisa pré-reunião · 2026-11-24"
NOTE_MARKDOWN = ("# Setor\n## Sinais\n### Fonte\n- Site institucional\n\n"
                 "Parágrafo de pesquisa\ncom segunda linha.\n")


def list_response(results, cursor=None):
    return {"object": "list", "results": results, "has_more": cursor is not None, "next_cursor": cursor}


def schema(source):
    identifier, database = crm.SOURCES[source]
    props = {}
    for field, (names, kinds) in crm.SCHEMA[source].items():
        name, kind = names.split("|")[0], kinds.split("|")[0]
        config = {}
        if kind in ("status", "select"):
            options = crm.OPTIONS.get(field, ("Conta existente",))
            config["options"] = [{"id": f"opt-{n}", "name": label} for n, label in enumerate(options)]
        if kind == "relation":
            config["data_source_id"] = crm.SOURCES["conta"][0]
        props[name] = {"id": field, "name": name, "type": kind, kind: config}
    return {"object": "data_source", "id": identifier, "in_trash": False,
            "parent": {"type": "database_id", "database_id": database},
            "database_parent": {"type": "page_id", "page_id": crm.CRM}, "properties": props}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def route(self):
        api = self.server.fixture
        data = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        body = json.loads(data) if data else None
        api.assertEqual(self.headers["Authorization"], "Bearer fixture")
        api.assertEqual(self.headers["Notion-Version"], "2026-03-11")
        url = urlsplit(self.path)
        path = url.path
        api.calls.append((self.command, path, body))
        api.call_times.append(time.monotonic())
        status, headers, output = api.respond(self.command, path, body, parse_qs(url.query))
        if status is None:
            self.close_connection = True
            return
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(json.dumps(output).encode())

    do_GET = do_POST = do_PATCH = route


class CRMTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.call_times = []
        self.schemas = {src: schema(src) for src in crm.SOURCES}
        self.sources = {obj["id"]: src for src, obj in self.schemas.items()}
        self.pages = {}
        self.blocks = {}
        self.block_cursors = []
        self.page_parent_override = None
        self.replies = deque()
        self.search_extra = []
        self.crm_parent = {"type": "workspace", "workspace": True}
        self.readback_failure = False
        self.truncated = False
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.fixture = self
        worker = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def respond(self, method, path, body, query):
        if path == "/v1/users/me":
            return 200, {}, {"object": "user", "type": "bot", "id": BOT, "name": "Elpis CRM",
                             "private": "informação que não deve sair"}
        if path == "/v1/search":
            if body.get("start_cursor") == "pagina-2":
                return 200, {}, list_response([*self.schemas.values(), *self.search_extra])
            return 200, {}, list_response([{"object": "page", "id": crm.CRM, "in_trash": False,
                                            "parent": self.crm_parent}], "pagina-2")
        if path.startswith("/v1/data_sources/"):
            identifier = path.split("/")[3]
            if identifier not in self.sources:
                return 404, {}, {}
            source = self.sources[identifier]
            if method == "GET":
                return 200, {}, self.schemas[source]
            if self.truncated:
                return 200, {}, {**list_response([]), "request_status": {"type": "incomplete"}}
            rows = [page for page in self.pages.values() if page["parent"]["data_source_id"] == identifier
                    and self.matches_filter(page, body.get("filter", {}))]
            if body.get("sorts"):
                field = body["sorts"][0]["property"]
                rows.sort(key=lambda page: crm.property_value(page, field, "date"))
            offset = int(body.get("start_cursor", 0))
            stop = offset + body["page_size"]
            return 200, {}, list_response(rows[offset:stop], str(stop) if stop < len(rows) else None)
        if path.startswith("/v1/blocks/"):
            self.assertTrue(path.endswith("/children"))
            return self.block_children(method, path.split("/")[3], body, query)
        if method in ("POST", "PATCH"):
            mode = self.replies.popleft() if self.replies else "ok"
            if mode == "429":
                return 429, {"Retry-After": "0"}, {"message": "privado"}
            if mode == "429-com-espera":
                return 429, {"Retry-After": "1"}, {"message": "privado"}
            if mode == "429-longo":
                return 429, {"Retry-After": "120"}, {"message": "privado"}
            if mode == "503":
                return 503, {}, {"message": "privado"}
            page = self.write(path, body)
            if mode == "desconexao":
                return None, {}, {}
            if mode == "falha-leitura":
                self.readback_failure = True
            return 200, {}, page
        if self.readback_failure:
            self.readback_failure = False
            return 404, {}, {"message": "privado"}
        page = self.pages.get(path.split("/")[-1])
        if page is not None and self.page_parent_override is not None:
            page = {**page, "parent": self.page_parent_override}
        return (200, {}, page) if page is not None else (404, {}, {"message": "privado"})

    def block_children(self, method, account_id, body, query):
        self.assertIn(account_id, self.pages)
        blocks = self.blocks.setdefault(account_id, [])
        if method == "GET":
            self.assertIsNone(body)
            cursor = query.get("start_cursor", [None])[0]
            self.block_cursors.append(cursor)
            offset = int(cursor.removeprefix("página / ")) if cursor else 0
            stop = offset + int(query["page_size"][0])
            return 200, {}, list_response(blocks[offset:stop], f"página / {stop}" if stop < len(blocks) else None)
        self.assertEqual(method, "PATCH")
        self.assertEqual(body["notifications"], {"mode": "silent"})
        mode = self.replies.popleft() if self.replies else "ok"
        if mode == "429":
            return 429, {"Retry-After": "0"}, {"message": "privado"}
        if mode == "503":
            return 503, {}, {"message": "privado"}
        created = []
        for payload in body["children"]:
            kind = payload["type"]
            text = payload[kind]["rich_text"][0]["text"]["content"]
            identifier = str(UUID(int=10_000 + len(blocks)))
            block = {"object": "block", "id": identifier, "type": kind, "in_trash": False,
                     kind: {"rich_text": [{"type": "text", "plain_text": text}]}}
            blocks.append(block)
            created.append(block)
        if mode == "desconexao":
            return None, {}, {}
        if mode == "incompleta":
            blocks.pop()
        return 200, {}, list_response(created)

    def matches_filter(self, page, condition):
        if "and" in condition:
            return all(self.matches_filter(page, item) for item in condition["and"])
        if not condition:
            return True
        field = condition["property"]
        kind = next(key for key in condition if key != "property")
        query = condition[kind]
        if field not in page["properties"]:
            return False
        value = crm.property_value(page, field, kind)
        if "equals" in query:
            return value == query["equals"]
        if "contains" in query:
            return query["contains"] in value
        if "on_or_before" in query:
            return value <= query["on_or_before"]
        return bool(value)

    def write(self, path, body):
        if path == "/v1/pages":
            self.assertEqual(set(body), {"parent", "properties"})
            source = self.sources[body["parent"]["data_source_id"]]
            identifier = str(UUID(int=len(self.pages) + 1))
            self.pages[identifier] = {"object": "page", "id": identifier, "in_trash": False,
                                      "parent": body["parent"], "properties": {}}
        else:
            self.assertEqual(set(body), {"properties"})
            identifier = path.split("/")[-1]
            source = self.sources[self.pages[identifier]["parent"]["data_source_id"]]
        page = self.pages[identifier]
        for name, payload in body["properties"].items():
            prop = self.schemas[source]["properties"][name]
            kind = prop["type"]
            self.assertEqual(set(payload), {kind})
            value = payload[kind]
            if kind in ("title", "rich_text"):
                value = [{"plain_text": item["text"]["content"]} for item in value]
            if kind in ("status", "select"):
                value = next(option for option in prop[kind]["options"] if option["id"] == value["id"])
            page["properties"][name] = {"type": kind, kind: value}
        return page

    def run_crm(self, *args, interval=0):
        notion = crm.Notion("fixture", lambda: http.client.HTTPConnection(
            "127.0.0.1", self.server.server_port, timeout=2), interval=interval)
        return crm.dispatch(crm.CRMAdapter(notion), crm.cli(args))

    def register_account(self, *args):
        return self.run_crm("registrar-conta", "--cnpj", "12.abc.345/01de-35", "--nome", "Conta", *args)

    def register_opportunity(self):
        self.register_account()
        return self.run_crm("registrar-oportunidade", "--cnpj", CNPJ, "--nome", "Conta · Problema",
                            "--problema", "Problema")

    def mutations(self):
        return [call for call in self.calls if call[1].startswith("/v1/pages") and call[0] != "GET"]

    def annotate_account(self, markdown=NOTE_MARKDOWN, title=NOTE_TITLE):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "nota.md"
            path.write_text(markdown, encoding="utf-8")
            return self.run_crm("anotar-conta", "--cnpj", CNPJ, "--titulo", title, "--arquivo", str(path))

    def appends(self):
        return [call for call in self.calls if call[0] == "PATCH" and call[1].startswith("/v1/blocks/")]

    def test_anotar_conta_anexa_e_rele(self):
        account = self.register_account()["id"]
        path = f"/v1/blocks/{account}/children"
        receipt = self.annotate_account()
        self.assertEqual(receipt, {"resultado": "ANOTADA", "conta_id": account,
                                   "bloco_id": self.blocks[account][0]["id"], "blocos": 6})
        self.assertEqual([call[:2] for call in self.calls if call[1] == path],
                         [("GET", path), ("PATCH", path), ("GET", path)])
        self.assertEqual([block["type"] for block in self.blocks[account]],
                         ["heading_1", "heading_1", "heading_2", "heading_3", "bulleted_list_item", "paragraph"])
        self.assertEqual(self.blocks[account][-1]["paragraph"]["rich_text"][0]["plain_text"],
                         "Parágrafo de pesquisa com segunda linha.")
        self.assertEqual(len(self.mutations()), 1)

    def test_anotar_conta_mesmo_titulo_na_segunda_pagina(self):
        account = self.register_account()["id"]
        self.annotate_account("- Sinal\n" * 99, title="Nota anterior")
        first = self.annotate_account()
        second = self.annotate_account("Texto diferente.")
        self.assertEqual(second, {"resultado": "JA_ANOTADA", "conta_id": account,
                                  "bloco_id": first["bloco_id"]})
        self.assertIn("página / 100", self.block_cursors)
        self.assertEqual(len(self.appends()), 2)

    def test_anotar_conta_reconcilia_resposta_incerta(self):
        self.register_account()
        self.replies.append("desconexao")
        self.assertEqual(self.annotate_account()["resultado"], "ANOTADA")
        self.assertEqual(len(self.appends()), 1)
        self.assertEqual(self.calls[-1][:2], ("GET", self.appends()[0][1]))
        for mode in ("503", "incompleta"):
            with self.subTest(mode=mode):
                before = len(self.appends())
                self.replies.append(mode)
                with self.assertRaisesRegex(crm.Failure, "escrita_indeterminada") as error:
                    self.annotate_account(title=f"Pesquisa · {mode}")
                self.assertEqual(error.exception.receipt()["resultado"], "INDETERMINADO")
                self.assertEqual(len(self.appends()), before + 1)
                self.assertEqual(self.calls[-1][:2], ("GET", self.appends()[-1][1]))
        self.replies.append("429")
        self.assertEqual(self.annotate_account(title="Pesquisa · limite temporário")["resultado"], "ANOTADA")
        self.assertEqual([method for method, _, _ in self.calls[-4:]], ["PATCH", "GET", "PATCH", "GET"])

    def test_anotar_conta_recusa_cpf_antes_da_rede(self):
        for cpf in ("123.456.789-00", "12345678900", "***456789**", "***.456.789-**"):
            with self.subTest(cpf=cpf):
                with self.assertRaisesRegex(crm.Failure, "cpf_na_nota") as error:
                    self.annotate_account(f"- Documento {cpf}\n")
                self.assertEqual(error.exception.receipt(),
                                 {"resultado": "FALHOU", "erro": "cpf_na_nota", "campo": "arquivo"})
        with self.assertRaisesRegex(crm.Failure, "cpf_na_nota"):
            self.annotate_account(title="Pesquisa · 123.456.789-00")
        self.assertEqual(self.calls, [])

    def test_anotar_conta_ausente_tem_erro_tipado(self):
        with self.assertRaisesRegex(crm.Failure, "conta_ausente") as error:
            self.annotate_account()
        self.assertEqual(error.exception.receipt(), {"resultado": "FALHOU", "erro": "conta_ausente"})
        self.assertFalse(any("/blocks/" in path for _, path, _ in self.calls))
        self.assertFalse(self.mutations())

    def test_anotar_conta_recusa_limites_e_formato_antes_da_rede(self):
        for markdown, title, error in (
            ("- Sinal\n" * 100, NOTE_TITLE, "limite_blocos_nota"),
            ("á" * 2001, NOTE_TITLE, "campo_invalido"),
            (("🙂" * 2000 + "\n\n") * 99, NOTE_TITLE, "limite_payload_nota"),
            (NOTE_MARKDOWN, " ", "campo_invalido"),
            ("", NOTE_TITLE, "markdown_nota_invalido"),
            ("#### Título fora do formato", NOTE_TITLE, "markdown_nota_invalido"),
            ("1. Lista numerada", NOTE_TITLE, "markdown_nota_invalido"),
            ("A | B\n--- | ---\nC | D", NOTE_TITLE, "markdown_nota_invalido"),
            ("\n> Citação", NOTE_TITLE, "markdown_nota_invalido"),
            ("- **Formatação**", NOTE_TITLE, "markdown_nota_invalido"),
        ):
            with self.subTest(title=title, error=error), self.assertRaisesRegex(crm.Failure, error):
                self.annotate_account(markdown, title)
        self.assertEqual(self.calls, [])

    def test_anotar_conta_recusa_parent_fora_de_contas(self):
        account = self.register_account()["id"]
        self.page_parent_override = {"type": "data_source_id", "data_source_id": OUTSIDE}
        with self.assertRaisesRegex(crm.Failure, "pagina_fora_do_escopo"):
            self.annotate_account()
        self.assertEqual(self.calls[-1][:2], ("GET", f"/v1/pages/{account}"))
        self.assertFalse(any("/blocks/" in path for _, path, _ in self.calls))

    def test_cnpj_e_email(self):
        self.assertEqual(crm.cnpj("12.abc.345/01de-35"), CNPJ)
        self.assertEqual(crm.cnpj("04.252.011/0001-10"), "04252011000110")
        self.assertEqual(crm.email(" Contato@EXAMPLE.TEST "), EMAIL)
        for invalid in ("12ABC34501DE34", "12ABC34501DE3K", "12ABC34501DÉ35", "00000000000000"):
            with self.subTest(invalid=invalid), self.assertRaises(crm.Failure):
                crm.cnpj(invalid)
        self.assertEqual(self.calls, [])

    def test_crm_sob_pagina_pai_valida_e_pai_visivel_e_recusado(self):
        self.crm_parent = {"type": "page_id", "page_id": OUTSIDE}
        self.assertEqual(self.run_crm("validar")["resultado"], "VALIDADA")
        self.search_extra = [{"object": "page", "id": OUTSIDE, "in_trash": False,
                              "parent": {"type": "workspace", "workspace": True}}]
        with self.assertRaisesRegex(crm.Failure, "busca_fora_do_escopo"):
            self.run_crm("validar")

    def test_validacao_paginada_e_fontes_vazias(self):
        result = self.run_crm("validar")
        self.assertEqual(result["resultado"], "VALIDADA")
        self.assertEqual(result["bot_id"], BOT)
        self.assertEqual(result["crm_id"], crm.CRM)
        self.assertEqual(len(result["fontes"]), 3)
        self.assertEqual(len(result["fontes_na_busca"]), 3)
        self.assertNotIn("informação", json.dumps(result, ensure_ascii=False))
        queries = [body for _, path, body in self.calls if path.endswith("/query")]
        self.assertEqual(queries, [{"page_size": 1}] * 3)
        self.assertFalse(self.mutations())

    def test_fonte_ou_resultado_externo_recusado(self):
        self.search_extra = [{"object": "page", "id": OUTSIDE, "parent": {"type": "workspace"}}]
        with self.assertRaisesRegex(crm.Failure, "busca_fora_do_escopo"):
            self.run_crm("validar")
        self.schemas["conta"]["database_parent"]["page_id"] = OUTSIDE
        with self.assertRaisesRegex(crm.Failure, "fonte_fora_do_escopo"):
            self.register_account()
        self.assertFalse(self.mutations())

    def test_upsert_conta_contato_e_leitura_de_volta(self):
        created = self.register_account("--google-place-id", "place-fixture")
        self.assertEqual(created["resultado"], "CRIADO")
        self.assertEqual(created["cnpj"], CNPJ)
        self.assertEqual(self.calls[-1][:2], ("GET", f"/v1/pages/{created['id']}"))
        updated = self.run_crm("registrar-conta", "--cnpj", CNPJ, "--nome", "Conta revisada")
        self.assertEqual((updated["resultado"], updated["id"]), ("ATUALIZADO", created["id"]))
        self.assertEqual(self.run_crm("conta", "--cnpj", CNPJ)["id"], created["id"])

        args = ("registrar-contato", "--cnpj", CNPJ, "--nome", "Somente no CRM", "--email",
                " Contato@EXAMPLE.TEST ", "--base-legal", "Contrato")
        contact = self.run_crm(*args)
        self.assertEqual(contact["resultado"], "CRIADO")
        self.assertEqual(contact["email"], EMAIL)
        self.assertEqual(self.mutations()[-1][2]["properties"]["Conta"], {"relation": [{"id": created["id"]}]})
        self.assertEqual(self.run_crm(*args)["resultado"], "SEM_ALTERACAO")
        self.assertEqual(self.run_crm("contato", "--email", EMAIL)["id"], contact["id"])
        self.assertNotIn("Somente no CRM", str(contact))

    def test_oportunidade_pipeline_e_proximas_acoes(self):
        created = self.register_opportunity()
        identifier = created["id"]
        self.assertEqual(created["resultado"], "CRIADO")
        result = self.run_crm("atualizar-oportunidade", "--id", identifier, "--estagio", "Proposta",
                              "--valor-inicial", "1234,56", "--proxima-acao", "Revisar proposta",
                              "--data-proxima-acao", "2026-12-01", "--registro-git", "ref-git")
        self.assertEqual(result["resultado"], "ATUALIZADO")
        self.assertEqual(self.mutations()[-1][2]["properties"]["Valor inicial"], {"number": 1234.56})
        self.assertEqual(self.register_opportunity()["resultado"], "SEM_ALTERACAO")
        overdue = self.run_crm("proximas-acoes", "--ate", "2026-11-30")
        self.assertEqual(overdue["oportunidades"], [])
        rows = self.run_crm("proximas-acoes")["oportunidades"]
        self.assertEqual((rows[0]["id"], rows[0]["proxima_acao"]), (identifier, "Revisar proposta"))
        pipeline = self.run_crm("pipeline", "--estagio", "Proposta")["oportunidades"]
        self.assertEqual(pipeline, [{"id": identifier, "estagio": "Proposta", "conta_id": created["conta_id"]}])

    def test_alvo_invalido_e_operacoes_sem_rota(self):
        with self.assertRaisesRegex(crm.Failure, "oportunidade_ausente_no_escopo"):
            self.run_crm("atualizar-oportunidade", "--id", OUTSIDE, "--estagio", "Proposta")
        self.assertFalse(any(OUTSIDE in path for _, path, _ in self.calls))
        before = list(self.calls)
        for args in (("excluir",), ("registrar-conta", "--nome", "Conta", "--cnpj", CNPJ, "--parent", OUTSIDE),
                     ("atualizar-oportunidade", "--id", OUTSIDE, "--in-trash", "true"),
                     ("atualizar-oportunidade", "--id", OUTSIDE, "--nome", "outro")):
            with self.subTest(args=args), self.assertRaisesRegex(crm.Failure, "argumentos_invalidos"):
                self.run_crm(*args)
        self.assertEqual(before, self.calls)
        self.assertFalse(self.mutations())

    def test_duplicata_truncamento_e_relacao_desviada_impedem_escrita(self):
        created = self.register_account()
        duplicate = deepcopy(self.pages[created["id"]])
        duplicate["id"] = OUTSIDE
        self.pages[OUTSIDE] = duplicate
        with self.assertRaisesRegex(crm.Failure, "chave_duplicada"):
            self.register_account()
        self.truncated = True
        with self.assertRaisesRegex(crm.Failure, "consulta_truncada"):
            self.register_account()
        self.truncated = False
        self.pages.pop(OUTSIDE)
        self.schemas["contato"]["properties"]["Conta"]["relation"]["data_source_id"] = OUTSIDE
        with self.assertRaisesRegex(crm.Failure, "relacao_fora_do_escopo"):
            self.run_crm("registrar-contato", "--cnpj", CNPJ, "--nome", "Contato", "--email",
                         EMAIL, "--base-legal", "Contrato")
        self.assertEqual(len(self.mutations()), 1)

    def test_escrita_confirmada_apos_desconexao(self):
        self.replies.append("desconexao")
        result = self.register_account()
        self.assertEqual(result["resultado"], "RECONCILIADO")
        self.assertEqual(len(self.mutations()), 1)
        self.assertEqual(self.calls[-2][1], f"/v1/data_sources/{crm.SOURCES['conta'][0]}/query")
        self.assertEqual(self.calls[-1][:2], ("GET", f"/v1/pages/{result['id']}"))

    def test_leitura_de_volta_falha_e_consulta_pela_chave_reconcilia(self):
        self.replies.append("falha-leitura")
        self.assertEqual(self.register_account()["resultado"], "RECONCILIADO")
        self.assertEqual(len(self.mutations()), 1)

    def test_erro_ambiguo_sem_registro_nao_repete(self):
        self.replies.append("503")
        with self.assertRaisesRegex(crm.Failure, "escrita_indeterminada") as error:
            self.register_account()
        self.assertEqual(error.exception.receipt()["resultado"], "INDETERMINADO")
        self.assertEqual(len(self.mutations()), 1)
        self.assertTrue(self.calls[-1][1].endswith("/query"))

    def test_429_reconcilia_e_limita_tentativas(self):
        self.replies.extend(["429"] * 3)
        with self.assertRaisesRegex(crm.Failure, "escrita_indeterminada"):
            self.register_account()
        self.assertEqual(len(self.mutations()), 3)
        for index, call in enumerate(self.calls):
            if call[:2] == ("POST", "/v1/pages"):
                self.assertTrue(self.calls[index + 1][1].endswith("/query"))

    def test_retry_after_acima_do_teto(self):
        self.replies.append("429-longo")
        with self.assertRaisesRegex(crm.Failure, "retry_after_acima_do_teto"):
            self.register_account()
        self.assertEqual(self.calls[-1][:2], ("POST", "/v1/pages"))
        self.assertEqual(len(self.mutations()), 1)

    def test_intervalo_e_retry_after_antes_da_reconciliacao(self):
        self.replies.append("429-com-espera")
        receipt = self.run_crm("registrar-conta", "--cnpj", CNPJ, "--nome", "Conta", interval=0.34)
        self.assertEqual(receipt["resultado"], "CRIADO")
        gaps = [right - left for left, right in zip(self.call_times, self.call_times[1:])]
        first_write = self.calls.index(self.mutations()[0])
        # O cliente espaça 0,34 s no próprio relógio; o servidor de teste mede a
        # chegada, que a variação do transporte local adianta em alguns ms.
        self.assertGreaterEqual(min(gaps), 1 / 3 - 0.02)
        self.assertGreaterEqual(gaps[first_write], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
