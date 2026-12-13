#!/usr/bin/env python3
"""Testes autocontidos de identificar-alvo.py.

Fonte: ficha engenharia-reversa v2, 13-12-2026. Os alvos são cabeçalhos mínimos
montados em pasta temporária; nenhum binário de terceiro entra no repositório.
"""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

PASTA = Path(__file__).resolve().parents[1]
SCRIPT = PASTA / 'identificar-alvo.py'


def carregar(nome):
    especificacao = importlib.util.spec_from_file_location(nome.replace('-', '_'), PASTA / f'{nome}.py')
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


def pe(clr=0, magico=0x20B, maquina=0x8664, corpo=b''):
    """PE mínimo: cabeçalho DOS, COFF, opcional e 16 diretórios."""
    antes = 112 if magico == 0x20B else 96
    opcional = bytearray(antes + 16 * 8)
    struct.pack_into('<H', opcional, 0, magico)
    struct.pack_into('<I', opcional, antes - 4, 16)
    struct.pack_into('<I', opcional, antes + 14 * 8, clr)
    dos = bytearray(0x80)
    dos[:2] = b'MZ'
    struct.pack_into('<I', dos, 0x3C, 0x80)
    coff = struct.pack('<HHIIIHH', maquina, 1, 0, 0, 0, len(opcional), 0)
    return bytes(dos) + b'PE\x00\x00' + coff + bytes(opcional) + corpo


def elf(maquina=62, corpo=b''):
    return b'\x7fELF\x02\x01\x01' + bytes(9) + struct.pack('<HH', 2, maquina) + bytes(44) + corpo


def asar():
    cabecalho = b'{"files":{"main.js":{"size":1,"offset":"0"}}}'
    return struct.pack('<IIII', 4, len(cabecalho) + 8, len(cabecalho) + 4, len(cabecalho)) + cabecalho + b'x'


class IdentificarAlvoTeste(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory(prefix='elpis-alvo-teste-')
        self.addCleanup(temporario.cleanup)
        self.base = Path(temporario.name)

    def escrever(self, nome, conteudo):
        caminho = self.base / nome
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(conteudo)
        return caminho

    def compactar(self, nome, entradas):
        caminho = self.base / nome
        with zipfile.ZipFile(caminho, 'w') as pacote:
            for entrada in entradas:
                pacote.writestr(entrada, b'x')
        return caminho

    def rodar(self, alvo, *argumentos, codigo=0):
        processo = subprocess.run([sys.executable, '-B', str(SCRIPT), str(alvo), *argumentos],
                                  capture_output=True, text=True, encoding='utf-8', timeout=60)
        self.assertEqual(processo.returncode, codigo, processo.stdout + processo.stderr)
        return json.loads(processo.stdout) if processo.stdout else processo.stderr

    def conferir(self, alvo, formato, rota, **campos):
        dados = self.rodar(alvo)
        self.assertEqual((dados['versao'], dados['formato'], dados['rota']), ('elpis-alvo-v1', formato, rota))
        for nome, valor in campos.items():
            self.assertEqual(dados[nome], valor, nome)
        return dados

    def test_pe_nativo_e_dotnet(self):
        conteudo = pe()
        self.conferir(self.escrever('app.exe', conteudo), 'pe', 'nativo', arquitetura='x86_64',
                      sha256=hashlib.sha256(conteudo).hexdigest(), bytes=len(conteudo))
        self.conferir(self.escrever('a.dll', pe(clr=0x2008)), 'pe-dotnet', 'dotnet', operacao='inspect_managed_artifact')
        self.conferir(self.escrever('b.dll', pe(clr=0x2008, magico=0x10B, maquina=0x14C)), 'pe-dotnet', 'dotnet', arquitetura='x86')

    def test_elf_macho_e_classe_java(self):
        self.conferir(self.escrever('servico', elf(183)), 'elf', 'nativo', arquitetura='arm64')
        self.conferir(self.escrever('mac', b'\xcf\xfa\xed\xfe' + struct.pack('<I', 0x0100000C)), 'macho', 'nativo', arquitetura='arm64')
        self.conferir(self.escrever('gordo', b'\xca\xfe\xba\xbe' + struct.pack('>I', 2)), 'macho', 'nativo', arquitetura='universal')
        classe = self.escrever('A.class', b'\xca\xfe\xba\xbe' + struct.pack('>I', 61))
        self.assertEqual(self.rodar(classe, codigo=1)['formato'], 'desconhecido')

    def test_marca_de_linguagem_atravessa_o_bloco(self):
        bloco = carregar('identificar-alvo').BLOCO
        base = pe()
        # Metade da marca em cada leitura: a janela precisa juntar as duas.
        recheio = bytes(bloco - len(base) - 7)
        dados = self.rodar(self.escrever('go.exe', base + recheio + b'\xff Go buildinf:' + bytes(8)))
        self.assertEqual(dados['sinais'], ['go'])
        self.assertIn({'rota': 'go', 'operacao': 'inspect_go_binary'}, dados['alternativas'])
        self.assertIn('rust', [item['rota'] for item in self.rodar(self.escrever('r', elf(corpo=b'.dep-v0\x00')))['alternativas']])

    def test_pacotes_zip(self):
        casos = {
            'a.apk': (['AndroidManifest.xml', 'classes.dex', 'lib/arm64-v8a/libflutter.so'], 'apk', 'android'),
            'b.ipa': (['Payload/Nome.app/Info.plist'], 'ipa', 'artefato'),
            'c.msix': (['AppxManifest.xml'], 'msix', 'artefato'),
            'd.saz': (['raw/01_c.txt', 'raw/01_s.txt'], 'saz', 'rede'),
            'e.jar': (['META-INF/MANIFEST.MF'], 'jar', 'artefato'),
            'f.zip': (['leia.txt'], 'zip', 'artefato'),
        }
        for nome, (entradas, formato, rota) in casos.items():
            with self.subTest(nome):
                self.conferir(self.compactar(nome, entradas), formato, rota)
        self.assertEqual(self.rodar(self.base / 'a.apk')['sinais'], ['flutter'])

    def test_asar_javascript_e_demais_formatos(self):
        casos = {
            'app.asar': (asar(), 'asar', 'javascript'),
            'main.js': (b'fetch("/api")', 'javascript', 'javascript'),
            'm.wasm': (b'\x00asm\x01\x00\x00\x00', 'wasm', 'wasm'),
            'dados.db': (b'SQLite format 3\x00' + bytes(80), 'sqlite', 'sqlite'),
            'rede.pcapng': (b'\x0a\x0d\x0d\x0a' + bytes(8), 'pcap', 'rede'),
            'rede.har': (b'{"log": {}}', 'har', 'rede'),
        }
        for nome, (conteudo, formato, rota) in casos.items():
            with self.subTest(nome):
                self.conferir(self.escrever(nome, conteudo), formato, rota)

    def test_pastas_e_manifesto(self):
        self.escrever('app/web/index.js', b'1')
        self.escrever('app/web/z.css', b'2')
        pasta = self.base / 'app'
        um, dois = (hashlib.sha256(item).hexdigest() for item in (b'1', b'2'))
        esperado = hashlib.sha256(f'{um}  web/index.js\n{dois}  web/z.css\n'.encode()).hexdigest()
        self.conferir(pasta, 'pasta-javascript', 'javascript', sha256=esperado, arquivos=2, identidade='sha256-manifesto-elpis')
        self.escrever('app/resources/app.asar', asar())
        self.assertNotEqual(self.conferir(pasta, 'pasta-electron', 'javascript')['sha256'], esperado)

    def test_desconhecido_e_recusas(self):
        desconhecido = self.rodar(self.escrever('x.bin', b'MZ sem cabecalho PE'), codigo=1)
        self.assertEqual((desconhecido['formato'], desconhecido['rota']), ('desconhecido', None))
        self.assertEqual(self.rodar(self.escrever('vazio', b''), codigo=1)['bytes'], 0)
        self.assertIn('não encontrado', self.rodar(self.base / 'ausente', codigo=2))
        self.assertIn('ZIP ilegível', self.rodar(self.escrever('q.zip', b'PK\x03\x04quebrado'), codigo=2))
        (self.base / 'oca').mkdir()
        self.assertIn('sem arquivo', self.rodar(self.base / 'oca', codigo=2))
        self.escrever('muitos/a.js', b'')
        self.escrever('muitos/b.js', b'')
        self.assertIn('mais de 1', self.rodar(self.base / 'muitos', '--limite-arquivos', '1', codigo=2))

    def test_nao_altera_o_alvo(self):
        alvo = self.escrever('app/main.js', b'1')
        antes = (alvo.stat().st_mtime_ns, sorted(os.listdir(alvo.parent)))
        self.rodar(alvo.parent)
        self.assertEqual((alvo.stat().st_mtime_ns, sorted(os.listdir(alvo.parent))), antes)

    def test_toda_rota_existe_em_conferir_rea(self):
        alvo, rea = carregar('identificar-alvo'), carregar('conferir-rea')
        usadas = {rota for rota, _ in alvo.ROTAS.values()}
        usadas |= {item['rota'] for formato in alvo.ROTAS
                   for item in alvo.alternativas(formato, ['go', 'rust-auditable', 'flutter'])}
        self.assertLessEqual(usadas, set(rea.ROTAS))


if __name__ == '__main__':
    unittest.main()
