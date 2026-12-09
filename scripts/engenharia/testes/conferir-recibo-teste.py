#!/usr/bin/env python3
"""Regressões autocontidas da integridade de recibos elpis-recibo-v1.

Fonte: ficha saude-elpis v3, 09-12-2026, que preserva os cenários da etapa 1.
Executa somente o leitor ao lado contra fixtures temporárias próprias.
"""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'conferir-recibo.py'
REGISTRO = 'artefatos/registro-de-ativos.md'
HASH = 'ab' * 32
OUTRO_HASH = 'cd' * 32


def sha(conteudo):
    return hashlib.sha256(conteudo.encode()).hexdigest()


def bloco(unidades, ficha=HASH, fechar=True):
    return '```elpis-recibo-v1\nficha-sha256 ' + ficha + '\n' + '\n'.join(unidades) + ('\n```\n' if fechar else '\n')


def snapshot(pasta):
    saida = {}
    for p in sorted(pasta.rglob('*')):
        nome = p.relative_to(pasta).as_posix()
        if p.is_symlink():
            saida[nome] = ('link', os.readlink(p))
        elif p.is_file():
            saida[nome] = hashlib.sha256(p.read_bytes()).hexdigest()
        else:
            saida[nome] = 'diretório'
    return saida


class ReciboTeste(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory(prefix='elpis-recibo-teste-')
        self.addCleanup(temporario.cleanup)
        self.base = Path(temporario.name)
        self.raiz = self.base / 'raiz'
        self.raiz.mkdir()
        self.registro = self.escrever(REGISTRO, '')
        self.escrever('destino.txt', 'íntegro')
        self.unidade = f'criar {sha("íntegro")} destino.txt'

    def escrever(self, nome, conteudo):
        path = self.raiz / nome
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(conteudo, encoding='utf-8')
        return path

    def rodar(self, codigo=0, ficha=HASH):
        antes = snapshot(self.base)
        resultado = subprocess.run([sys.executable, '-B', str(SCRIPT), '--raiz', str(self.raiz),
                                   '--ficha-sha256', ficha], cwd=self.base,
                                  env={'HOME': str(self.base), 'PATH': os.defpath},
                                  text=True, capture_output=True, timeout=10)
        self.assertEqual(resultado.returncode, codigo, resultado.stdout + resultado.stderr)
        self.assertEqual(snapshot(self.base), antes, 'Leitor alterou a fixture.')
        return resultado

    def test_recibo_integro_contagem_e_atualizacao(self):
        self.escrever('outro.txt', 'outro')
        self.registro.write_text(bloco([self.unidade, f'atualizar {sha("outro")} outro.txt']))
        resultado = self.rodar()
        self.assertIn('íntegro (2 unidades)', resultado.stdout)
        self.assertEqual(resultado.stderr, '')

    def test_selecao_hash_entre_dois_recibos(self):
        self.registro.write_text(bloco(['criar ' + '0' * 64 + ' inexistente'], OUTRO_HASH) + bloco([self.unidade]))
        self.rodar()

    def test_hash_maiusculo_e_hash_invalido(self):
        self.registro.write_text(bloco([self.unidade]))
        self.rodar(ficha=HASH.upper())
        self.assertIn('64 dígitos hexadecimais', self.rodar(codigo=2, ficha='invalido').stderr)

    def test_recibo_ausente(self):
        self.registro.write_text(bloco([self.unidade], OUTRO_HASH))
        self.assertIn('recibo ausente', self.rodar(codigo=1).stderr)

    def test_registro_ausente(self):
        self.registro.unlink()
        self.assertIn('registro ausente', self.rodar(codigo=1).stderr)

    def test_bloco_duplicado(self):
        self.registro.write_text(bloco([self.unidade]) * 2)
        self.assertIn('recibo duplicado', self.rodar(codigo=1).stderr)

    def test_unidade_duplicada(self):
        self.registro.write_text(bloco([self.unidade, self.unidade]))
        self.assertIn('unidade duplicada', self.rodar(codigo=1).stderr)

    def test_formato_invalido(self):
        for linha in (self.unidade.replace('criar', 'inventar'), 'criar errado destino.txt',
                      'descartar ausente destino.txt', 'descartar ausente destino.txt — ""',
                      'descartar ausente destino.txt — "   "', 'criar ausente destino.txt'):
            with self.subTest(linha=linha):
                self.registro.write_text(bloco([linha]))
                self.assertIn('malformado', self.rodar(codigo=1).stderr)

    def test_sem_fechamento_e_sem_unidades(self):
        self.registro.write_text(bloco([self.unidade], fechar=False).rstrip('\n'))
        self.assertIn('sem fechamento', self.rodar(codigo=1).stderr)
        self.registro.write_text('```elpis-recibo-v1\nficha-sha256 ' + HASH + '\n```\n')
        self.assertIn('sem unidades', self.rodar(codigo=1).stderr)

    def test_caminho_com_espacos(self):
        self.escrever('pasta com espaço/arquivo final.md', 'ok')
        self.registro.write_text(bloco([f'criar {sha("ok")} pasta com espaço/arquivo final.md']))
        self.rodar()

    def test_caminhos_reservados_e_escape(self):
        for nome in ('../fora', str(self.base / 'absoluto'), '.git/config', 'pasta/.git/config',
                     REGISTRO, './destino.txt', 'pasta/../destino.txt'):
            with self.subTest(nome=nome):
                self.registro.write_text(bloco([f'criar {sha("íntegro")} {nome}']))
                self.assertIn('inválido ou reservado', self.rodar(codigo=1).stderr)

    def test_symlink_arquivo_diretorio_e_registro(self):
        destino = self.raiz / 'destino.txt'
        (self.raiz / 'link.txt').symlink_to(destino)
        (self.raiz / 'pasta-link').symlink_to(self.raiz, target_is_directory=True)
        for nome in ('link.txt', 'pasta-link/destino.txt'):
            with self.subTest(nome=nome):
                self.registro.write_text(bloco([f'criar {sha("íntegro")} {nome}']))
                self.assertIn('link simbólico', self.rodar(codigo=1).stderr)
        fora = self.base / 'registro-fora.md'
        fora.write_text(bloco([self.unidade]))
        self.registro.unlink()
        self.registro.symlink_to(fora)
        self.assertIn('link simbólico', self.rodar(codigo=1).stderr)

    def test_arquivo_alterado_removido_e_diretorio(self):
        self.registro.write_text(bloco([self.unidade]))
        destino = self.escrever('destino.txt', 'alterado')
        self.assertIn('SHA-256 divergente', self.rodar(codigo=1).stderr)
        destino.unlink()
        self.assertIn('arquivo regular ausente', self.rodar(codigo=1).stderr)
        destino.mkdir()
        self.assertIn('não é arquivo regular', self.rodar(codigo=1).stderr)

    def test_descarte_ausente_preservado_e_violado(self):
        self.registro.write_text(bloco(['descartar ausente removido.txt — "substituído"',
                                       f'descartar {sha("íntegro")} destino.txt — "preservado por uso"']))
        self.rodar()
        self.escrever('removido.txt', 'voltou')
        self.assertIn('deveria estar ausente', self.rodar(codigo=1).stderr)
        (self.raiz / 'removido.txt').unlink()
        self.escrever('destino.txt', 'mudou')
        self.assertIn('SHA-256 divergente', self.rodar(codigo=1).stderr)


if __name__ == '__main__':
    unittest.main()
