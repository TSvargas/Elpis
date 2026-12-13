#!/usr/bin/env python3
"""Identifica um alvo de engenharia reversa antes de qualquer ferramenta abri-lo.

Uso: python3 scripts/engenharia/identificar-alvo.py ALVO [--limite-arquivos N]

Lê bytes do arquivo ou da pasta, calcula a identidade e aponta formato e rota.
Não executa, não extrai e não grava nada. Imprime um JSON `elpis-alvo-v1`.
A identidade de pasta é um manifesto próprio (path relativo e SHA-256 de cada
arquivo); não equivale ao digest de pasta do REA.

Saída: 0 formato reconhecido; 1 formato desconhecido; 2 alvo ausente, ilegível
ou acima do limite.

Fonte: ficha engenharia-reversa v2, 13-12-2026. Assinaturas dos formatos
conforme as especificações públicas de PE/COFF, ELF, Mach-O, ZIP, ASAR e WASM.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import zipfile

VERSAO = 'elpis-alvo-v1'
BLOCO = 1024 * 1024
CABECA = 64 * 1024
# formato: (rota de conferir-rea.py, primeira operação)
ROTAS = {
    'pe': ('nativo', 'open_binary'),
    'pe-dotnet': ('dotnet', 'inspect_managed_artifact'),
    'elf': ('nativo', 'open_binary'),
    'macho': ('nativo', 'open_binary'),
    'apk': ('android', 'inspect_android_package'),
    'ipa': ('artefato', 'open_binary'),
    'msix': ('artefato', 'open_binary'),
    'jar': ('artefato', 'open_binary'),
    'zip': ('artefato', 'open_binary'),
    'asar': ('javascript', 'analyze_javascript_application'),
    'javascript': ('javascript', 'analyze_javascript_application'),
    'pasta-javascript': ('javascript', 'analyze_javascript_application'),
    'pasta-electron': ('javascript', 'analyze_javascript_application'),
    'wasm': ('wasm', 'inspect_wasm_artifact'),
    'sqlite': ('sqlite', 'inspect_sqlite_database'),
    'pcap': ('rede', 'inspect_pcap_capture'),
    'har': ('rede', 'inspect_web_network_capture'),
    'saz': ('rede', 'inspect_web_network_capture'),
}
MARCAS = {
    b'\xff Go buildinf:': 'go',
    b'.dep-v0\x00': 'rust-auditable',
}
MAQUINA_PE = {0x14C: 'x86', 0x8664: 'x86_64', 0xAA64: 'arm64', 0x1C0: 'arm', 0x1C4: 'armv7'}
MAQUINA_ELF = {3: 'x86', 62: 'x86_64', 40: 'arm', 183: 'arm64', 243: 'riscv', 8: 'mips'}
MAQUINA_MACHO = {7: 'x86', 0x01000007: 'x86_64', 12: 'arm', 0x0100000C: 'arm64'}
EXTENSAO_JS = {'.js', '.mjs', '.cjs', '.jsx'}


class AlvoInvalido(Exception):
    """O alvo não pode ser identificado com segurança."""


def ler_arquivo(caminho):
    """Uma passada: SHA-256, tamanho, cabeça do arquivo e marcas de linguagem."""
    digest, tamanho, cabeca, resto, achadas = hashlib.sha256(), 0, b'', b'', set()
    sobra = max(map(len, MARCAS)) - 1
    with open(caminho, 'rb') as arquivo:
        while bloco := arquivo.read(BLOCO):
            digest.update(bloco)
            tamanho += len(bloco)
            if len(cabeca) < CABECA:
                cabeca += bloco[:CABECA - len(cabeca)]
            janela = resto + bloco
            achadas |= {nome for marca, nome in MARCAS.items() if marca in janela}
            resto = janela[-sobra:]
    return digest.hexdigest(), tamanho, cabeca, achadas


def ler_pe(cabeca):
    """Devolve (formato, arquitetura) ou None quando a assinatura PE não fecha."""
    if cabeca[:2] != b'MZ' or len(cabeca) < 0x40:
        return None
    inicio = struct.unpack_from('<I', cabeca, 0x3C)[0]
    if cabeca[inicio:inicio + 4] != b'PE\x00\x00' or len(cabeca) < inicio + 26:
        return None
    maquina = struct.unpack_from('<H', cabeca, inicio + 4)[0]
    opcional = inicio + 24
    magico = struct.unpack_from('<H', cabeca, opcional)[0]
    # Diretórios de dados: depois de 96 bytes no PE32 e de 112 no PE32+.
    base = opcional + {0x10B: 96, 0x20B: 112}.get(magico, 0)
    formato = 'pe'
    if base != opcional and len(cabeca) >= base + 15 * 8:
        quantos = struct.unpack_from('<I', cabeca, base - 4)[0]
        # O 15º diretório é o cabeçalho CLR: só existe em .NET.
        if quantos > 14 and struct.unpack_from('<I', cabeca, base + 14 * 8)[0]:
            formato = 'pe-dotnet'
    return formato, MAQUINA_PE.get(maquina, f'0x{maquina:x}')


def ler_macho(cabeca):
    if len(cabeca) < 8:
        return None
    magico = cabeca[:4]
    ordem = {b'\xfe\xed\xfa\xce': '>', b'\xfe\xed\xfa\xcf': '>',
             b'\xce\xfa\xed\xfe': '<', b'\xcf\xfa\xed\xfe': '<'}.get(magico)
    if ordem:
        tipo = struct.unpack_from(ordem + 'I', cabeca, 4)[0]
        return 'macho', MAQUINA_MACHO.get(tipo, f'0x{tipo:x}')
    # 0xCAFEBABE também abre classe Java, cuja versão (>= 45) ocupa o mesmo campo.
    if magico in (b'\xca\xfe\xba\xbe', b'\xca\xfe\xba\xbf') and 0 < struct.unpack_from('>I', cabeca, 4)[0] < 45:
        return 'macho', 'universal'
    return None


def ler_zip(caminho):
    """Classifica o contêiner só pelos nomes das entradas, sem extrair."""
    try:
        with zipfile.ZipFile(caminho) as pacote:
            nomes = set(pacote.namelist())
    except (zipfile.BadZipFile, NotImplementedError, OSError) as erro:
        raise AlvoInvalido(f'ZIP ilegível: {erro}') from erro
    sinais = []
    if any(nome.endswith('/libflutter.so') or 'Flutter.framework/' in nome for nome in nomes):
        sinais.append('flutter')
    if any(nome.endswith('.asar') for nome in nomes):
        sinais.append('asar-interno')
    if 'AndroidManifest.xml' in nomes:
        return 'apk', sinais
    if any(nome.startswith('Payload/') and '.app/' in nome for nome in nomes):
        return 'ipa', sinais
    if 'AppxManifest.xml' in nomes or 'AppxMetadata/AppxBundleManifest.xml' in nomes:
        return 'msix', sinais
    if any(nome.startswith('raw/') and nome.endswith('_c.txt') for nome in nomes):
        return 'saz', sinais
    if 'META-INF/MANIFEST.MF' in nomes:
        return 'jar', sinais
    return 'zip', sinais


def identificar_arquivo(caminho):
    sha, tamanho, cabeca, marcas = ler_arquivo(caminho)
    sufixo, sinais, arquitetura = caminho.suffix.lower(), [], None
    if lido := ler_pe(cabeca):
        formato, arquitetura = lido
    elif cabeca[:4] == b'\x7fELF' and len(cabeca) >= 20:
        formato = 'elf'
        maquina = struct.unpack_from('<H' if cabeca[5] == 1 else '>H', cabeca, 18)[0]
        arquitetura = MAQUINA_ELF.get(maquina, str(maquina))
    elif lido := ler_macho(cabeca):
        formato, arquitetura = lido
    elif cabeca[:4] in (b'PK\x03\x04', b'PK\x05\x06'):
        formato, sinais = ler_zip(caminho)
    elif cabeca[:4] == b'\x04\x00\x00\x00' and cabeca[16:].startswith(b'{"files":'):
        formato = 'asar'
    elif cabeca[:4] == b'\x00asm':
        formato = 'wasm'
    elif cabeca.startswith(b'SQLite format 3\x00'):
        formato = 'sqlite'
    elif cabeca[:4] in (b'\xd4\xc3\xb2\xa1', b'\xa1\xb2\xc3\xd4', b'\x4d\x3c\xb2\xa1',
                        b'\xa1\xb2\x3c\x4d', b'\x0a\x0d\x0d\x0a'):
        formato = 'pcap'
    elif sufixo == '.har' and b'"log"' in cabeca:
        formato = 'har'
    elif sufixo in EXTENSAO_JS and b'\x00' not in cabeca:
        formato = 'javascript'
    else:
        formato = 'desconhecido'
    if formato in ('pe', 'elf', 'macho'):
        sinais += sorted(marcas)
    return {'tipo': 'arquivo', 'bytes': tamanho, 'sha256': sha, 'arquivos': 1,
            'formato': formato, 'arquitetura': arquitetura, 'sinais': sinais}


def listar(raiz, limite):
    """Arquivos regulares em ordem estável; links simbólicos são só contados."""
    def falhar(erro):
        raise AlvoInvalido(f'pasta ilegível: {erro}')

    arquivos, ligacoes = [], 0
    for pasta, pastas, nomes in os.walk(raiz, followlinks=False, onerror=falhar):
        ligacoes += sum((Path(pasta) / nome).is_symlink() for nome in pastas)
        for nome in nomes:
            caminho = Path(pasta) / nome
            modo = caminho.lstat().st_mode
            if stat.S_ISLNK(modo):
                ligacoes += 1
            elif stat.S_ISREG(modo):
                arquivos.append(caminho)
            if len(arquivos) > limite:
                raise AlvoInvalido(f'mais de {limite} arquivos: aponte uma subpasta ou aumente --limite-arquivos')
    return sorted(arquivos, key=lambda item: item.relative_to(raiz).as_posix()), ligacoes


def identificar_pasta(raiz, limite):
    arquivos, ligacoes = listar(raiz, limite)
    if not arquivos:
        raise AlvoInvalido('pasta sem arquivo regular')
    manifesto, total, relativos = hashlib.sha256(), 0, []
    for caminho in arquivos:
        relativo = caminho.relative_to(raiz).as_posix()
        sha, tamanho, _, _ = ler_arquivo(caminho)
        manifesto.update(f'{sha}  {relativo}\n'.encode('utf-8', 'surrogateescape'))
        total += tamanho
        relativos.append(relativo.lower())
    sinais = [f'ligacoes-simbolicas-ignoradas:{ligacoes}'] if ligacoes else []
    if any(('/' + nome).endswith(('/resources/app.asar', '/resources/app/package.json')) for nome in relativos):
        formato = 'pasta-electron'
    elif any(Path(nome).suffix in EXTENSAO_JS for nome in relativos):
        formato = 'pasta-javascript'
    else:
        formato = 'desconhecido'
    return {'tipo': 'pasta', 'bytes': total, 'sha256': manifesto.hexdigest(), 'arquivos': len(arquivos),
            'formato': formato, 'arquitetura': None, 'sinais': sinais}


def alternativas(formato, sinais):
    """Rotas que respondem outra parte da pergunta no mesmo alvo."""
    outras = []
    if 'go' in sinais:
        outras.append(('go', 'inspect_go_binary'))
    if 'rust-auditable' in sinais:
        outras.append(('rust', 'inspect_rust_binary'))
    if 'flutter' in sinais:
        outras.append(('flutter', 'identify_flutter_build'))
    if formato in ('pe', 'pe-dotnet'):
        outras.append(('pe-recursos', 'inspect_pe_resources'))
    if formato == 'apk':
        outras.append(('artefato', 'open_binary'))
    if formato == 'pasta-electron':
        outras.append(('electron', 'inspect_electron_fuses'))
    return [{'rota': rota, 'operacao': operacao} for rota, operacao in outras]


def identificar(alvo, limite=50000):
    caminho = Path(alvo).expanduser()
    if not caminho.exists():
        raise AlvoInvalido(f'alvo não encontrado: {alvo}')
    caminho = caminho.resolve()
    if caminho.is_dir():
        dados = identificar_pasta(caminho, limite)
    elif caminho.is_file():
        dados = identificar_arquivo(caminho)
    else:
        raise AlvoInvalido('alvo não é arquivo regular nem pasta')
    rota, operacao = ROTAS.get(dados['formato'], (None, None))
    return {'versao': VERSAO, 'caminho': str(caminho), 'nome': caminho.name, **dados,
            'identidade': 'sha256-arquivo' if dados['tipo'] == 'arquivo' else 'sha256-manifesto-elpis',
            'rota': rota, 'operacao': operacao,
            'alternativas': alternativas(dados['formato'], dados['sinais'])}


def main(argumentos=None):
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding='utf-8', errors='backslashreplace')
    leitor = argparse.ArgumentParser(description='Identifica um alvo de engenharia reversa, só leitura.')
    leitor.add_argument('alvo', help='arquivo ou pasta')
    leitor.add_argument('--limite-arquivos', type=int, default=50000, metavar='N')
    opcoes = leitor.parse_args(argumentos)
    try:
        dados = identificar(opcoes.alvo, opcoes.limite_arquivos)
    except (AlvoInvalido, OSError) as erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        return 2
    print(json.dumps(dados, ensure_ascii=False, indent=2))
    return 0 if dados['rota'] else 1


if __name__ == '__main__':
    sys.exit(main())
