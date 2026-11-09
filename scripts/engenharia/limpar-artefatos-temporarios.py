#!/usr/bin/env python3
"""Encerra um dossiê temporário após conferir destinos, registro e gates.

Uso: --preparar ID --closure-id MARCA --destino PATH [--destino PATH ...]
Depois: --manifesto artefatos/temporarios/ID/encerramento.json [--aplicar]
Efeito: escrita local; remove só arquivos inventariados de um dossiê direto em
artefatos/temporarios. Não usa rmtree, não segue symlinks, não acessa rede nem
credenciais. Sem --aplicar, apenas confere. Retry após interrupção aceita
arquivos já removidos, mas nunca arquivos novos ou modificados.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

RAIZ = Path(__file__).resolve().parents[2]
REGISTRO = 'artefatos/registro-de-ativos.md'
MANIFESTO = 'encerramento.json'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local(raiz: Path, relativo: str) -> Path:
    if not isinstance(relativo, str):
        raise ValueError('path deve ser string')
    p = Path(relativo)
    if p.is_absolute() or not p.parts or any(x in ('.', '..') for x in p.parts):
        raise ValueError('path relativo inválido')
    atual = raiz
    for parte in p.parts:
        atual = atual / parte
        if atual.is_symlink():
            raise ValueError('symlink recusado')
    return atual


def arvore(pasta: Path) -> dict[str, Path]:
    saida = {}
    for p in pasta.rglob('*'):
        modo = p.lstat().st_mode
        if stat.S_ISLNK(modo) or not (stat.S_ISDIR(modo) or stat.S_ISREG(modo)):
            raise ValueError('árvore contém symlink ou arquivo especial')
        if stat.S_ISREG(modo):
            saida[p.relative_to(pasta).as_posix()] = p
    return saida


def dossie(raiz: Path, ident: str) -> Path:
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', ident):
        raise ValueError('id inválido')
    pasta = local(raiz, f'artefatos/temporarios/{ident}')
    if not pasta.is_dir():
        raise ValueError('dossiê inexistente')
    return pasta


def destino(raiz: Path, rel: str) -> Path:
    permitidos = ('kb/', 'tasks/', 'workflows/', 'scripts/', '.claude/',
                  '.codex/agents/', '.codex/commands/', '.codex/prompts/',
                  'artefatos/contracts/', 'artefatos/templates/')
    documentos = {'README.md', 'AGENTS.md', 'artefatos/topicos.yaml',
                  'artefatos/diretriz-de-criacao.md', 'artefatos/README.md',
                  'artefatos/ativos/classificacao-tres-eixos.md'}
    if rel not in documentos and not rel.startswith(permitidos):
        raise ValueError('destino não é ativo durável permitido')
    p = local(raiz, rel)
    if not p.is_file():
        raise ValueError('destino ausente')
    return p


def preparar(raiz: Path, ident: str, marca: str, destinos: list[str]) -> Path:
    pasta = dossie(raiz, ident)
    manifesto = pasta / MANIFESTO
    if manifesto.exists():
        raise ValueError('manifesto já existe; não sobrescrever evidência de fechamento')
    if not marca or not destinos or marca not in local(raiz, REGISTRO).read_text():
        raise ValueError('destinos ou marca de encerramento ausentes no registro')
    dados = {'schema': 1, 'dossie': ident, 'closure-id': marca,
             'receipt-sha256': sha(local(raiz, REGISTRO)),
             'destinations': {rel: sha(destino(raiz, rel)) for rel in destinos},
             'files': {rel: sha(p) for rel, p in arvore(pasta).items()}}
    manifesto.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + '\n')
    return manifesto


def conferir(raiz: Path, relativo: str) -> tuple[Path, dict]:
    manifesto = local(raiz, relativo)
    if manifesto.name != MANIFESTO:
        raise ValueError('nome de manifesto inválido')
    dados = json.loads(manifesto.read_text())
    if dados.get('schema') != 1:
        raise ValueError('schema inválido')
    pasta = dossie(raiz, dados.get('dossie', ''))
    if manifesto != pasta / MANIFESTO:
        raise ValueError('manifesto fora do dossiê declarado')
    registro = local(raiz, REGISTRO)
    marca = dados.get('closure-id')
    if not isinstance(marca, str) or not marca or marca not in registro.read_text():
        raise ValueError('encerramento não registrado')
    if sha(registro) != dados.get('receipt-sha256'):
        raise ValueError('registro mudou desde a preparação; revisar antes de apagar')
    for campo in ('destinations', 'files'):
        if not isinstance(dados.get(campo), dict) or not dados[campo]:
            raise ValueError(f'{campo} vazio ou inválido')
        for rel, digest in dados[campo].items():
            if not isinstance(digest, str) or not re.fullmatch('[a-f0-9]{64}', digest):
                raise ValueError('hash inválido')
            local(pasta if campo == 'files' else raiz, rel)
    prefixo = pasta.relative_to(raiz).as_posix()
    for rel, digest in dados['destinations'].items():
        p = destino(raiz, rel)
        if sha(p) != digest:
            raise ValueError('destino alterado desde a preparação')
        if prefixo in p.read_text(errors='replace'):
            raise ValueError('destino ainda referencia dossiê temporário')
    atuais = arvore(pasta)
    if set(atuais) - {MANIFESTO} - set(dados['files']):
        raise ValueError('arquivo não inventariado; nenhuma remoção realizada')
    if MANIFESTO in dados['files']:
        raise ValueError('manifesto não pode integrar files')
    for rel, digest in dados['files'].items():
        p = local(pasta, rel)
        if p.exists() and (not p.is_file() or sha(p) != digest):
            raise ValueError('temporário alterado desde a preparação')
    return pasta, dados


def gates(raiz: Path) -> None:
    for args in [('validar-ativos.py',), ('sincronizar-commands.py', '--verificar')]:
        resultado = subprocess.run([sys.executable, str(raiz / 'scripts/engenharia' / args[0]),
                                    *args[1:]], cwd=raiz, capture_output=True, text=True)
        if resultado.returncode:
            raise ValueError('gate de ativos/commands recusou encerramento')
    # Avisos não equivalem a erros; bindings pendentes não se tornam operacionais.


def remover(raiz: Path, relativo: str) -> int:
    pasta, dados = conferir(raiz, relativo)
    gates(raiz)
    pasta, dados = conferir(raiz, relativo)
    for rel in dados['files']:
        p = local(pasta, rel)
        if p.exists():
            if not p.is_file() or sha(p) != dados['files'][rel]:
                raise ValueError('temporário mudou durante a limpeza')
            p.unlink()
    # Só remove diretórios vazios; arquivo novo impede conclusão.
    for p in sorted(pasta.rglob('*'), key=lambda p: len(p.parts), reverse=True):
        if p.is_symlink():
            raise ValueError('symlink encontrado durante limpeza')
        if p.is_dir():
            p.rmdir()
    if set(arvore(pasta)) != {MANIFESTO}:
        raise ValueError('dossiê ganhou conteúdo durante limpeza')
    (pasta / MANIFESTO).unlink()
    pasta.rmdir()
    return len(dados['files'])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raiz', type=Path, default=RAIZ)
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument('--preparar')
    grupo.add_argument('--manifesto')
    parser.add_argument('--closure-id')
    parser.add_argument('--destino', action='append', default=[])
    parser.add_argument('--aplicar', action='store_true')
    args = parser.parse_args()
    try:
        raiz = args.raiz.resolve()
        if args.preparar:
            if args.aplicar:
                raise ValueError('preparar e aplicar são etapas separadas')
            print(preparar(raiz, args.preparar, args.closure_id, args.destino).relative_to(raiz))
        elif args.aplicar:
            total = remover(raiz, args.manifesto)
            print(f'{total} arquivo(s) temporário(s) removido(s); destinos preservados.')
        else:
            _, dados = conferir(raiz, args.manifesto)
            gates(raiz)
            print(f'{len(dados["files"])} arquivo(s) conferido(s); simulação, sem remoção.')
        return 0
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f'erro: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
