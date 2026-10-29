"""Regressões de imutabilidade, proveniência e contenção do aprendizado."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "registrar-aprendizado-piloto.py"
SPEC = importlib.util.spec_from_file_location("learning", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class LearningContracts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "pesquisas/relatorio.md"
        self.source.parent.mkdir()
        self.source.write_text("Evidência controlada.\n")
        self.output = self.root / "elpis/aprendizados"
        self.record = {
            "id": "2026-10-27-caso", "version": 1, "date": "2026-10-27",
            "kind": "synthetic-test", "scope": "internal-pilot",
            "claim": "Caso controlado passou.", "consequence": "Manter regressão.",
            "limitations": "Não valida produção.", "reviewer": "Teste",
            "reuse_status": "local", "sources": [{
                "path": "pesquisas/relatorio.md",
                "sha256": hashlib.sha256(self.source.read_bytes()).hexdigest()}]}

    def tearDown(self):
        self.temp.cleanup()

    def save(self, record=None, verify=False):
        return MODULE.register(record or self.record, self.root, self.output, verify)

    def test_verify_never_creates_output(self):
        self.assertFalse(self.save(verify=True)["written"])
        self.assertFalse(self.output.exists())

    def test_replay_does_not_rewrite_and_conflict_keeps_original(self):
        self.assertTrue(self.save()["written"])
        file = self.output / (self.record["id"] + ".json")
        before = file.read_bytes(), file.stat().st_mtime_ns
        self.assertEqual(self.save()["status"], "unchanged")
        changed = dict(self.record, claim="Mudou")
        with self.assertRaisesRegex(ValueError, "ID já existe"):
            self.save(changed)
        self.assertEqual((file.read_bytes(), file.stat().st_mtime_ns), before)

    def test_source_drift_rejected_before_write(self):
        self.source.write_text("Mudou")
        with self.assertRaisesRegex(ValueError, "Fonte mudou"):
            self.save()
        self.assertFalse(self.output.exists())

    def test_traversal_symlink_and_non_report_rejected(self):
        for path in ("", "../relatorio.md", "/tmp/relatorio.md", "piloto/data.db",
                     "pesquisas/.env.md"):
            record = copy.deepcopy(self.record)
            record["sources"][0]["path"] = path
            with self.assertRaises(ValueError):
                self.save(record)
        with tempfile.TemporaryDirectory() as outside:
            external = Path(outside) / "source.md"
            external.write_text("outside")
            self.source.unlink()
            self.source.symlink_to(external)
            with self.assertRaisesRegex(ValueError, "fora da raiz"):
                self.save()

    def test_shared_and_client_records_rejected(self):
        for change in ({"reuse_status": "shared"}, {"scope": "client"}):
            with self.assertRaisesRegex(ValueError, "não promove"):
                self.save(dict(self.record, **change))

    def test_correction_requires_existing_record_and_retains_it(self):
        changed = dict(self.record, id="2026-10-27-correcao",
                       supersedes=self.record["id"], claim="Mais preciso")
        with self.assertRaisesRegex(ValueError, "anterior ausente"):
            self.save(changed)
        self.save()
        self.save(changed)
        self.assertEqual(len(list(self.output.glob("*.json"))), 2)
        self.assertEqual(json.loads((self.output / (self.record["id"] + ".json")).read_text()), self.record)

    def test_invalid_record_does_not_create_output(self):
        for change in ({"version": True}, {"unknown": "value"}, {"date": "invalid"},
                       {"sources": []}, {"kind": "production-certified"}):
            with self.assertRaises(ValueError):
                self.save(dict(self.record, **change))
        self.assertFalse(self.output.exists())

    def test_destination_symlink_rejected_without_outside_write(self):
        outside = self.root / "outside"
        outside.mkdir()
        self.output.parent.mkdir()
        self.output.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Destino não pode"):
            self.save()
        self.assertEqual(list(outside.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
