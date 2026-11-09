#!/usr/bin/env python3
"""Regressões da forma opcional dos três eixos em unidades novas."""
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('validador', SCRIPTS / 'validar-ativos.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class ClassificacaoTeste(unittest.TestCase):
    def avaliar(self, meta):
        val = mod.Validador(SimpleNamespace(erros=[]))
        val.classificacao(meta, 'fixture')
        return val.erros

    def test_legado_sem_campo_permanece_valido(self):
        self.assertEqual(self.avaliar({}), [])

    def test_tres_eixos_validos(self):
        self.assertEqual(self.avaliar({'artifact-classification': {
            'role': 'Tooling/Deployment', 'scope': 'Shared Orison Mechanism',
            'lifecycle': 'Orison Shared Lifecycle'}}), [])

    def test_ausente_vazio_tipo_errado_e_campo_desconhecido(self):
        for valor in [None, [], {}, {'role': ''},
                      {'role': 'x', 'scope': 'y', 'lifecycle': 'z', 'authority': 'admin'}]:
            with self.subTest(valor=valor):
                self.assertTrue(self.avaliar({'artifact-classification': valor}))


if __name__ == '__main__':
    unittest.main()
