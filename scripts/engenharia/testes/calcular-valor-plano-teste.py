#!/usr/bin/env python3
"""Confere cálculo econômico e recusa de entradas ambíguas."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    'valor', Path(__file__).resolve().parents[1] / 'calcular-valor-plano.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class ValorTest(unittest.TestCase):
    def caso(self):
        return {'custo-atual': 0, 'custo-novo': 245, 'operacao-adicional': 55,
                'valor-hora': 100, 'horas-poupadas': 2,
                'margem-incremental': 200, 'perda-evitada': 0}

    def test_referencia_manual(self):
        r = mod.calcular(self.caso())
        self.assertEqual((r['custo-incremental'], r['beneficio'], r['saldo']),
                         ('300', '400', '100'))
        self.assertEqual(r['horas-equilibrio-sem-outros-beneficios'], '3')

    def test_conferencia_do_resultado_entregue(self):
        with tempfile.TemporaryDirectory() as diretorio:
            entrada = Path(diretorio) / 'entrada do cenário.json'
            saida = Path(diretorio) / 'resultado.json'
            entrada.write_text(json.dumps(self.caso()))
            comando = [sys.executable, mod.__file__, str(entrada)]
            original = subprocess.check_output(comando, text=True)
            conferir = [*comando, '--conferir', str(saida)]
            for conteudo, codigo in [(original, 0),
                                     (json.dumps(dict(json.loads(original), saldo='101')), 1),
                                     ('{}', 1), ('{', 1)]:
                with self.subTest(conteudo=conteudo):
                    saida.write_text(conteudo)
                    processo = subprocess.run(conferir, capture_output=True)
                    self.assertEqual(processo.returncode, codigo, processo.stderr)

    def test_reserva_e_piso(self):
        for custo, esperado in [(1, 60), (9, 6), (100, 0)]:
            c = self.caso()
            c['orcamento-creditos'] = {'saldo': 75, 'reserva': 15,
                                      'custo-unitario-maximo': custo}
            self.assertEqual(mod.calcular(c)['unidades-maximas'], esperado)

    def test_roi_nao_definido(self):
        c = self.caso()
        c.update({'custo-novo': 0, 'operacao-adicional': 0, 'valor-hora': 0})
        r = mod.calcular(c)
        self.assertIsNone(r['roi'])
        self.assertIsNone(r['horas-equilibrio-sem-outros-beneficios'])

    def test_dado_ausente_nao_vira_zero(self):
        c = self.caso()
        del c['margem-incremental']
        with self.assertRaises(KeyError):
            mod.calcular(c)

    def test_valores_invalidos(self):
        for valor in [-1, 'NaN', 'Infinity', True, None, []]:
            with self.subTest(valor=valor):
                c = self.caso()
                c['custo-novo'] = valor
                with self.assertRaises(ValueError):
                    mod.calcular(c)

    def test_orcamento_invalido(self):
        for reserva, custo in [(76, 1), (15, 0)]:
            c = self.caso()
            c['orcamento-creditos'] = {'saldo': 75, 'reserva': reserva,
                                      'custo-unitario-maximo': custo}
            with self.assertRaises(ValueError):
                mod.calcular(c)


if __name__ == '__main__':
    unittest.main()
