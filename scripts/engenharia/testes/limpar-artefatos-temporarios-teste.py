#!/usr/bin/env python3
"""Regressões de descarte: preservação de destinos, contenção e retomada."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('limpeza', SCRIPTS / 'limpar-artefatos-temporarios.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class LimpezaTeste(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        self.pasta = self.raiz / 'artefatos/temporarios/rodada-teste'
        self.pasta.mkdir(parents=True)
        (self.pasta / 'captura.txt').write_text('ajuda')
        (self.pasta / 'nota.md').write_text('nota')
        (self.raiz / mod.REGISTRO).write_text('ENCERRAMENTO-TESTE')
        self.dest = self.raiz / 'kb/engenharia/teste/index.md'
        self.dest.parent.mkdir(parents=True)
        self.dest.write_text('conteúdo incorporado')
        for nome in ('validar-ativos.py', 'sincronizar-commands.py'):
            p = self.raiz / 'scripts/engenharia' / nome
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('raise SystemExit(0)\n')
        self.rel = 'artefatos/temporarios/rodada-teste/encerramento.json'
        mod.preparar(self.raiz, 'rodada-teste', 'ENCERRAMENTO-TESTE',
                     ['kb/engenharia/teste/index.md'])

    def test_simulacao_e_remocao_preservam_destino(self):
        mod.conferir(self.raiz, self.rel)
        self.assertTrue((self.pasta / 'captura.txt').exists())
        self.assertEqual(mod.remover(self.raiz, self.rel), 2)
        self.assertFalse(self.pasta.exists())
        self.assertEqual(self.dest.read_text(), 'conteúdo incorporado')

    def test_destino_alterado_bloqueia_sem_apagar(self):
        self.dest.write_text('mudou')
        with self.assertRaises(ValueError): mod.remover(self.raiz, self.rel)
        self.assertTrue((self.pasta / 'captura.txt').exists())

    def test_novo_temporario_bloqueia(self):
        (self.pasta / 'nao-inventariado').write_text('preservar')
        with self.assertRaises(ValueError): mod.remover(self.raiz, self.rel)
        self.assertTrue((self.pasta / 'nota.md').exists())

    def test_fonte_alterada_bloqueia(self):
        (self.pasta / 'nota.md').write_text('novo trabalho')
        with self.assertRaises(ValueError): mod.remover(self.raiz, self.rel)
        self.assertTrue((self.pasta / 'captura.txt').exists())

    def test_symlink_recusado(self):
        (self.pasta / 'link').symlink_to(self.dest)
        with self.assertRaises(ValueError): mod.remover(self.raiz, self.rel)
        self.assertTrue(self.dest.exists())

    def test_path_fora_do_escopo_recusado(self):
        import json
        p = self.raiz / self.rel
        dados = json.loads(p.read_text())
        dados['files']['../../registro-de-ativos.md'] = mod.sha(self.raiz / mod.REGISTRO)
        p.write_text(json.dumps(dados))
        with self.assertRaises(ValueError): mod.remover(self.raiz, self.rel)
        self.assertTrue((self.raiz / mod.REGISTRO).exists())

    def test_gate_recusado_preserva_fontes(self):
        (self.raiz / 'scripts/engenharia/validar-ativos.py').write_text('raise SystemExit(1)\n')
        with self.assertRaises(ValueError): mod.remover(self.raiz, self.rel)
        self.assertTrue((self.pasta / 'captura.txt').exists())

    def test_registro_alterado_recusa(self):
        (self.raiz / mod.REGISTRO).write_text('outra rodada')
        with self.assertRaises(ValueError): mod.remover(self.raiz, self.rel)
        self.assertTrue((self.pasta / 'captura.txt').exists())

    def test_retomada_parcial(self):
        (self.pasta / 'captura.txt').unlink()
        mod.remover(self.raiz, self.rel)
        self.assertFalse(self.pasta.exists())
        self.assertTrue(self.dest.exists())

    def test_nao_sobrescreve_manifesto(self):
        with self.assertRaises(ValueError):
            mod.preparar(self.raiz, 'rodada-teste', 'ENCERRAMENTO-TESTE',
                         ['kb/engenharia/teste/index.md'])


if __name__ == '__main__':
    unittest.main()
