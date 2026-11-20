from base64 import b64decode
from email.parser import BytesParser
from email.policy import default
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import UUID

from servidor import servidor
import autentique as a
import controladoria as c


DOC = str(UUID(int=10))
SIGNER = str(UUID(int=20))
FOLDER = "e" * 40  # formato real das pastas do Autentique
PRINCIPAL = "d" * 40
ADDR = "ficticio@example.invalid"
PDF = b"%PDF-1.4\nfixture\n%%EOF"
CONFIG = {"organizacao": 321, "pasta": FOLDER, "principal": PRINCIPAL}


class AutentiqueTest(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(a.os.environ, {a.TOKEN: "fake-autentique-token"}))
        self.db = self.enterContext(c.journal(self.directory))
        self.docs = {}
        self.calls = []
        self.org = CONFIG["organizacao"]
        self.uncertain = False
        self.resend_error = False
        self.adapter = a.Autentique(CONFIG, self.enterContext(servidor(self.route)))
        (self.directory / "teste.pdf").write_bytes(PDF)

    def document(self, identifier=DOC, title="Contrato fictício", signatures=None):
        signatures = signatures if signatures is not None else [self.signature(SIGNER, ADDR)]
        self.docs[identifier] = {"id": identifier, "name": title, "sandbox": False, "deleted_at": None,
                                 "deadline_at": None, "signatures": signatures}
        return self.docs[identifier]

    @staticmethod
    def signature(ident, address):
        return {"public_id": ident, "email": address, "signed": None, "rejected": None,
                "signed_unapproved": None, "email_events": {"sent": "2026-11-20", "delivered": None}}

    def route(self, method, path, headers, body):
        assert method == "POST" and path == "/v2/graphql"
        assert headers["Authorization"] == "Bearer fake-autentique-token"
        content_type = headers["Content-Type"]
        if content_type.startswith("multipart/form-data"):
            payload = BytesParser(policy=default).parsebytes(
                ("Content-Type: " + content_type + "\r\n\r\n").encode() + body)
            parts = {part.get_param("name", header="content-disposition"): part.get_payload(decode=True)
                     for part in payload.iter_parts()}
            assert parts["file"] == PDF and json.loads(parts["map"]) == {"file": ["variables.file"]}
            body = parts["operations"]
        payload = json.loads(body)
        q, v = payload["query"], payload["variables"]
        self.calls.append((q, v))
        if q == a.IDENTITY:
            return 200, {"data": {"me": {"id": PRINCIPAL, "organization": {"id": self.org}}}}
        if q == a.IN_FOLDER:
            assert v["folder"] == FOLDER
            names = ("id", "name", "sandbox", "deleted_at")
            return 200, {"data": {"documentsByFolder": {
                "data": [{name: doc[name] for name in names} for doc in self.docs.values()],
                "has_more_pages": False}}}
        if q == a.DETAIL:
            return 200, {"data": {"document": self.docs.get(v["id"])}}
        if q == a.CREATE:
            assert v["folder"] == FOLDER and v["org"] == self.org and v["file"] is None
            if self.uncertain:
                return 200, {"errors": [{"message": "never copies private payload"}]}
            ident = str(UUID(int=100 + len(self.docs)))
            self.document(ident, v["document"]["name"], [
                self.signature(str(UUID(int=i + 200)), row["email"]) for i, row in enumerate(v["signers"])])
            return 200, {"data": {"createDocument": {"id": ident}}}
        if q == a.RESEND:
            assert v["ids"] == [SIGNER]
            if self.resend_error:
                return 200, {"data": {"resendSignatures": False}, "errors": [{"message": "timeout"}]}
            return 200, {"data": {"resendSignatures": True}}
        if q == a.CANCEL:
            doc = self.docs[v["id"]]
            doc["deadline_at"] = v["document"]["deadline_at"]
            return 200, {"data": {"updateDocument": {"id": doc["id"], "deadline_at": doc["deadline_at"]}}}
        return 400, {}

    def plan_send(self, reference=1, outside=0):
        raw = {"operacao": "enviar-pdf", "alvo": str(UUID(int=reference)),
               "dados": {"titulo": "Contrato fictício", "pdf": "teste.pdf",
                         "pdf_sha256": hashlib.sha256(PDF).hexdigest(),
                         "signatarios": [ADDR], "competencia": c.month(),
                         "uso_externo_maximo": outside}}
        manifest, pdf = a.prepare(raw, CONFIG, self.directory, "executar")
        return manifest, b64decode(pdf)

    def plan_doc(self, op, data, ref=None):
        manifest = {"operacao": op, "alvo": DOC, "dados": data, "estado": a.state_digest(self.docs[DOC])}
        if ref:
            manifest["referencia"] = str(UUID(int=ref))
        return a.prepare(manifest, CONFIG, self.directory, "executar")[0]

    def test_leitura_restrita_e_recibo_minimo(self):
        self.document()
        self.assertEqual(self.adapter.read({"command": "validar", "id": DOC})["signatarios"], 1)
        read = self.adapter.read({"command": "consultar-status", "id": DOC})
        self.assertNotIn(ADDR, json.dumps(read))
        self.assertFalse(read["item"]["signatarios"][0]["entrega_registrada"])
        self.calls.clear()
        foreign = str(UUID(int=999))
        self.assertEqual(self.adapter.read({"command": "consultar-status", "id": foreign})["resultado"], "AUSENTE")
        self.assertFalse(any(q == a.DETAIL for q, _ in self.calls))
        self.org = 999
        with self.assertRaisesRegex(c.Falha, "principal_ou_organizacao_divergente"):
            self.adapter.read({"command": "listar-documentos", "pagina": 1})

    def test_envio_multipart_lido_de_volta_e_repeticao_sem_novo_envio(self):
        manifest, pdf = self.plan_send()
        result = self.adapter.write(self.db, manifest, pdf, False)
        self.assertEqual(result["resultado"], "CONFERIDO")
        self.assertEqual(self.adapter.write(self.db, manifest, pdf, False), result)
        self.assertEqual(sum(q == a.CREATE for q, _ in self.calls), 1)
        with self.assertRaisesRegex(c.Falha, "referencia_ja_usada"):
            self.adapter.write(self.db, {**manifest, "dados": {**manifest["dados"],
                               "uso_externo_maximo": 1}}, pdf, False)

    def test_teto_dez_conta_tentativa_incerta_e_bloqueia_decima_primeira(self):
        for n in range(1, 11):
            self.uncertain = n == 10
            manifest, pdf = self.plan_send(reference=n)
            result = self.adapter.write(self.db, manifest, pdf, False)
        self.assertEqual(result["resultado"], "INDETERMINADO")
        self.assertNotIn("private payload", json.dumps(result))
        self.assertEqual(self.adapter.write(self.db, manifest, pdf, True), result)
        self.assertEqual(self.adapter.write(self.db, manifest, pdf, False), result)
        manifest, pdf = self.plan_send(reference=11)
        with self.assertRaisesRegex(c.Falha, "teto_mensal_atingido"):
            self.adapter.write(self.db, manifest, pdf, False)
        self.assertEqual(sum(q == a.CREATE for q, _ in self.calls), 10)

    def test_teto_agregado_conta_uso_fora_do_diario_e_separa_competencia(self):
        manifest, pdf = self.plan_send(reference=1, outside=9)
        self.adapter.write(self.db, manifest, pdf, False)
        manifest, pdf = self.plan_send(reference=2, outside=9)
        with self.assertRaisesRegex(c.Falha, "teto_mensal_atingido"):
            self.adapter.write(self.db, manifest, pdf, False)
        next_cycle = "2030-01"
        with patch.object(c, "month", return_value=next_cycle):
            manifest, pdf = self.plan_send(reference=3, outside=9)
            self.assertEqual(self.adapter.write(self.db, manifest, pdf, False)["resultado"], "CONFERIDO")

    def test_reenvio_pontual_cancelamento_sem_exclusao(self):
        observed = self.document()
        resend = self.plan_doc("reenviar-assinatura", {"signatario": SIGNER}, ref=2)
        result = self.adapter.write(self.db, resend, None, False)
        self.assertEqual(result["resultado"], "REENVIO_ACEITO")
        self.assertFalse(observed["signatures"][0]["email_events"]["delivered"])
        cancel = self.plan_doc("cancelar-assinaturas", {"prazo": "2020-01-01T00:00:00Z"})
        self.assertTrue(self.adapter.write(self.db, cancel, None, False)["bloqueado"])
        self.assertIn(DOC, self.docs)

    def test_reenvio_indeterminado_nao_repete_com_nova_referencia(self):
        self.document()
        self.resend_error = True
        resend = self.plan_doc("reenviar-assinatura", {"signatario": SIGNER}, ref=2)
        self.assertEqual(self.adapter.write(self.db, resend, None, False)["resultado"], "INDETERMINADO")
        alternate = self.plan_doc("reenviar-assinatura", {"signatario": SIGNER}, ref=3)
        with self.assertRaisesRegex(c.Falha, "outra_intencao_pendente_no_alvo"):
            self.adapter.write(self.db, alternate, None, False)
        self.assertEqual(sum(q == a.RESEND for q, _ in self.calls), 1)

    def test_pdf_modificado_e_operacoes_livres_recusados(self):
        manifest, _ = self.plan_send()
        raw = {"operacao": "enviar-pdf", "alvo": str(UUID(int=1)),
               "dados": {"titulo": "Contrato fictício", "pdf": "teste.pdf", "signatarios": [ADDR],
                         "pdf_sha256": manifest["dados"]["pdf_sha256"], "competencia": c.month(),
                         "uso_externo_maximo": 0}}
        (self.directory / "teste.pdf").write_bytes(PDF.replace(b"fixture", b"substituido"))
        with self.assertRaisesRegex(c.Falha, "pdf_divergente"):
            a.prepare(raw, CONFIG, self.directory, "executar")
        with self.assertRaisesRegex(c.Falha, "operacao_nao_disponivel"):
            a.prepare({**raw, "operacao": "assinar-documento"}, CONFIG, self.directory, "executar")
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
