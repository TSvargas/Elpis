from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from servidor import servidor
import asaas as a
import controladoria as c


KEYS = {a.READ: "fake-read-token", a.BILLING: "fake-billing-token", a.FISCAL: "fake-fiscal-token"}


class AsaasTest(unittest.TestCase):
    def setUp(self):
        self.temp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(a.os.environ, KEYS))
        self.db = self.enterContext(c.journal(Path(self.temp)))
        self.calls = []
        self.rows = {}
        self.error = None
        self.apply_then_error = False
        self.adapter = a.Asaas(self.enterContext(servidor(self.route)))

    def route(self, method, path, headers, body):
        parts = urlsplit(path)
        pieces = parts.path.split("/")
        assert pieces[1] == "v3"
        family = pieces[2]
        target = pieces[3] if len(pieces) > 3 else None
        key = headers["access_token"]
        data = json.loads(body) if body else {}
        self.calls.append((method, pieces[2:], key, data))
        if self.error and not self.apply_then_error:
            return self.error, {"errors": [{"description": "detail ignored"}]}
        if family == "finance":
            return 200, {"balance": 152.45}
        if method == "GET":
            if target:
                row = self.rows.get(target)
                return (200, row) if row else (404, {})
            requested = parse_qs(parts.query)
            rows = [row for ident, row in self.rows.items() if ident.startswith(a.IDS[family])]
            if "externalReference" in requested:
                rows = [row for row in rows if row["externalReference"] in requested["externalReference"]]
            return 200, {"data": rows, "hasMore": False}
        if method == "DELETE":
            self.rows.pop(target, None)
            return 200, {"id": target, "deleted": True}
        if len(pieces) > 4:
            self.rows[target]["status"] = "AUTHORIZED" if pieces[4] == "authorize" else "PROCESSING_CANCELLATION"
        elif target is None:
            target = a.IDS[family] + str(len(self.rows) + 1)
            status = {"invoices": "SCHEDULED", "subscriptions": "ACTIVE", "payments": "PENDING"}[family]
            self.rows[target] = {**data, "status": status, "id": target}
        else:
            self.rows[target].update(data)
        if self.error and self.apply_then_error:
            return self.error, {}
        return 200, self.rows[target]

    def plan(self, operation, target, data, state=None):
        raw = {"operacao": operation, "alvo": target, "dados": deepcopy(data)}
        if state:
            raw["estado"] = state
        return a.prepare(raw, {"conta": "teste"}, None, "executar")[0]

    def charge(self, ref="pedido-A", amount=90.20):
        return self.plan("emitir-cobranca", ref,
                         {"customer": "cus_123", "billingType": "PIX",
                          "value": amount, "dueDate": "2026-12-01"})

    def test_leitura_e_chave(self):
        self.assertEqual(self.adapter.read({"command": "validar"})["rotas"], 5)
        self.assertTrue(all(method == "GET" and key == KEYS[a.READ] for method, _, key, _ in self.calls))
        self.assertEqual(self.adapter.read({"command": "consultar-saldo"})["saldo"], 152.45)

    def test_cobranca_releitura_deduplicacao_e_cancelamento(self):
        manifest = self.charge()
        receipt = self.adapter.write(self.db, manifest, False)
        self.assertEqual(receipt["resultado"], "CONFERIDO")
        ident = receipt["id"]
        self.assertEqual(self.adapter.write(self.db, manifest, False), receipt)
        self.assertEqual([item[2] for item in self.calls if item[0] == "POST"], [KEYS[a.BILLING]])
        detail = self.adapter.read({"command": "consultar-cobranca", "id": ident})
        self.assertEqual(detail["item"]["value"], 90.2)
        cancel = self.plan("cancelar-cobranca", ident, {}, detail["estado"])
        self.assertEqual(self.adapter.write(self.db, cancel, False)["estado_remoto"], "AUSENTE")

    def test_403_429_leitura_e_reconciliacao_de_efeito_incerto(self):
        for code in (403, 429):
            self.error = code
            with self.assertRaises(c.Falha) as error:
                self.adapter.read({"command": "consultar-saldo"})
            self.assertEqual(error.exception.recibo["http"], code)
        self.error = 503
        self.apply_then_error = True
        receipt = self.adapter.write(self.db, self.charge(), False)
        self.assertEqual(receipt["resultado"], "CONFERIDO")
        self.assertEqual(sum(call[0] == "POST" for call in self.calls), 1)

    def test_nota_escreve_so_com_fiscal_e_acompanha_estado(self):
        note = self.plan("agendar-nota", "nf-A",
                         {"customer": "cus_123", "serviceDescription": "Serviço",
                          "observations": "", "value": 500, "deductions": 0, "effectiveDate": "2026-12-01",
                          "municipalServiceCode": "1.01", "municipalServiceName": "Serviço",
                          "taxes": {name: False if name == "retainIss" else 0 for name in a.TAXES}})
        receipt = self.adapter.write(self.db, note, False)
        ident = receipt["id"]
        self.assertEqual(receipt["estado_remoto"], "SCHEDULED")
        issue = self.plan("emitir-nota", ident, {}, a.state_digest(self.rows[ident], "invoices"))
        self.assertEqual(self.adapter.write(self.db, issue, False)["estado_remoto"], "AUTHORIZED")
        cancel = self.plan("cancelar-nota", ident, {}, a.state_digest(self.rows[ident], "invoices"))
        pending = self.adapter.write(self.db, cancel, False)
        self.assertEqual(pending["resultado"], "INDETERMINADO")
        self.assertEqual(pending["estado_remoto"], "PROCESSING_CANCELLATION")
        self.rows[ident]["status"] = "CANCELED"
        self.assertEqual(self.adapter.write(self.db, cancel, True)["estado_remoto"], "CANCELED")
        self.assertTrue(all(key == KEYS[a.FISCAL] for method, _, key, _ in self.calls if method == "POST"))

    def test_assinatura_atualiza_so_futuras_e_recusa_estado_desatualizado(self):
        create = self.plan("criar-assinatura", "assinatura-A",
                           {"customer": "cus_123", "billingType": "BOLETO", "value": 95,
                            "nextDueDate": "2026-12-01", "cycle": "MONTHLY"})
        ident = self.adapter.write(self.db, create, False)["id"]
        state = a.state_digest(self.rows[ident], "subscriptions")
        alter = self.plan("alterar-assinatura", ident, {"value": 110}, state)
        self.assertEqual(self.adapter.write(self.db, alter, False)["resultado"], "CONFERIDO")
        self.assertIs(next(data for method, _, _, data in self.calls if method == "PUT")["updatePendingPayments"], False)
        cancel = self.plan("cancelar-assinatura", ident, {}, state)
        with self.assertRaisesRegex(c.Falha, "estado_divergente"):
            self.adapter.write(self.db, cancel, False)

    def test_validacao_do_manifesto_e_do_digest_antes_da_injecao(self):
        for action in ("transferir", "estornar-cobranca", "registrar-cliente"):
            with self.assertRaises(c.Falha):
                self.plan(action, "pay_1", {})
        with self.assertRaises(c.Falha):
            self.charge(amount=0.001)
        with self.assertRaises(c.Falha):
            a.read_identity({"command": "consultar-cobranca", "id": "pay_A/../../transfers"})
        original = self.charge()
        changed = self.charge(amount=90.21)
        self.assertNotEqual(c.digest(original), c.digest(changed))
        self.assertNotEqual(c.digest(original), c.digest({**original, "ambiente": "sandbox"}))
        self.assertEqual(self.calls, [])

    def test_cli_escrita_guardada_antes_da_injecao_e_leitura_sem_fallback(self):
        raw = {"operacao": "emitir-cobranca", "alvo": "pedido-A",
               "dados": {"customer": "cus_123", "billingType": "PIX",
                         "value": 90.2, "dueDate": "2026-12-01"}}
        manifest = Path(self.temp) / "manifesto.json"
        manifest.write_text(json.dumps(raw))
        events = []
        with (patch.object(a, "settings", return_value={"conta": "teste"}),
              patch.object(c, "check_bindings", side_effect=lambda names: events.append(("mapa", names))),
              patch.object(c, "guard", side_effect=lambda *args, **kwargs: events.append(("guarda", args, kwargs))),
              patch.object(c, "injected", side_effect=lambda *args: events.append(("injecao", args[1])) or 0)):
            result = c.cli("asaas", a, ["executar", str(manifest), "--digest", c.digest(self.charge())])
        self.assertEqual(result, 0)
        self.assertEqual([event[0] for event in events], ["mapa", "guarda", "injecao"])
        self.assertEqual(events[-1][1], (a.READ, a.BILLING))
        config = Path(self.temp)
        (config / "segredos.toml").write_text('[bindings]\nASAAS_COBRANCA_API_KEY="controladoria"\n')
        with patch.object(c, "config_path", return_value=config):
            with self.assertRaisesRegex(c.Falha, "mapeamento_bws_pendente"):
                c.check_bindings((a.READ,))


if __name__ == "__main__":
    unittest.main()
