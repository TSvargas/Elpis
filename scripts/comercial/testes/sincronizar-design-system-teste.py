#!/usr/bin/env python3
"""Regressões de scripts/comercial/sincronizar-design-system.py."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "sincronizar-design-system.py"
spec = importlib.util.spec_from_file_location("sincronizar_design_system", SCRIPT)
modulo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo)


class Sincronizar(unittest.TestCase):
    def rodar(self, *args: str) -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return modulo.main(["--origem", str(self.origem), "--copia", str(self.copia), *args])

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.origem = base / "DESIGN.md"
        self.copia = base / "kb" / "design-system.md"
        self.origem.write_text("---\nversion: 4.9.0\n---\n# DS\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_copia_ausente_falha_e_copiar_cria(self) -> None:
        self.assertEqual(self.rodar(), 1)
        self.assertEqual(self.rodar("--copiar"), 0)
        self.assertEqual(self.copia.read_text(encoding="utf-8"), self.origem.read_text(encoding="utf-8"))
        self.assertEqual(self.rodar(), 0)

    def test_divergente_falha_sem_reescrever(self) -> None:
        self.copia.parent.mkdir(parents=True)
        self.copia.write_text("---\nversion: 4.6.0\n---\n", encoding="utf-8")
        self.assertEqual(self.rodar(), 1)
        self.assertIn("4.6.0", self.copia.read_text(encoding="utf-8"))

    def test_origem_ilegivel(self) -> None:
        self.origem.unlink()
        self.assertEqual(self.rodar(), 2)

    def test_catalogo_multi_sistema(self) -> None:
        base = Path(self.tmp.name) / "multi"
        ds_dir = base / "marketplace-design"
        elpis_dir = base / "elpis"
        (ds_dir / "sistemas" / "orison").mkdir(parents=True)
        (ds_dir / "sistemas" / "cursor").mkdir(parents=True)
        (ds_dir / "sistemas" / "orison" / "DESIGN.md").write_text("---\nversion: 4.9.0\n---\n# Orison\n", encoding="utf-8")
        (ds_dir / "sistemas" / "cursor" / "DESIGN.md").write_text("---\nversion: 1.1.0\n---\n# Cursor\n", encoding="utf-8")
        catalogo = ds_dir / "catalog.json"
        catalogo.write_text(
            json.dumps(
                {
                    "systems": [
                        {
                            "id": "orison",
                            "name": "Orison DS",
                            "canonical_default": True,
                            "version": "4.9.0",
                            "design_md": "sistemas/orison/DESIGN.md",
                            "elpis_ref": "kb/comercial/design/references/systems/orison.md",
                            "legacy_elpis_ref": "kb/comercial/design/references/design-system.md",
                        },
                        {
                            "id": "cursor",
                            "name": "DS cursor (Orison)",
                            "canonical_default": False,
                            "version": "1.1.0",
                            "design_md": "sistemas/cursor/DESIGN.md",
                            "elpis_ref": "kb/comercial/design/references/systems/cursor.md",
                        },
                    ]
                }
            ),
            encoding="utf-8",
        )

        def call(*extra: str) -> tuple[int, str]:
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                rc = modulo.main(["--catalogo", str(catalogo), "--raiz-elpis", str(elpis_dir), *extra])
            return rc, out.getvalue()

        rc_list, texto_list = call("--listar")
        self.assertEqual(rc_list, 0)
        self.assertIn("orison [padrão]", texto_list)
        self.assertIn("cursor:", texto_list)

        self.assertEqual(call("--todos")[0], 1)
        self.assertEqual(call("--sistema", "cursor", "--copiar")[0], 0)
        self.assertTrue((elpis_dir / "kb/comercial/design/references/systems/cursor.md").is_file())
        self.assertEqual(call("--todos")[0], 1)  # orison ainda ausente

        self.assertEqual(call("--copiar")[0], 0)  # copia o padrão (orison + legacy)
        self.assertTrue((elpis_dir / "kb/comercial/design/references/design-system.md").is_file())
        self.assertTrue((elpis_dir / "kb/comercial/design/references/systems/orison.md").is_file())
        self.assertEqual(call("--todos")[0], 0)
        self.assertEqual(call("--sistema", "inexistente")[0], 2)


if __name__ == "__main__":
    unittest.main()
