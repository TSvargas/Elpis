#!/usr/bin/env python3
"""Regressões de scripts/comercial/sincronizar-design-system.py."""

from __future__ import annotations

import contextlib
import importlib.util
import io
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
        self.origem.write_text("---\nversion: 4.7.0\n---\n# DS\n", encoding="utf-8")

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


if __name__ == "__main__":
    unittest.main()
