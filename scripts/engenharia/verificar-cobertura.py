#!/usr/bin/env python3
"""Confere IDs, handoffs e destinos de um mapa de conversão Palantir.

Uso: python3 scripts/engenharia/verificar-cobertura.py --fonte F --mapa M
     [--raiz R]
Somente leitura, com biblioteca padrão. Não adjudica conteúdo nem encerra IDs.
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re

RAIZ = Path(__file__).resolve().parents[2]
# GA inclui IDs globais (CT-GA-038), por DR (F-GA-00.1-01) e do Closure
# (MAP-GA-CC-A). MC antigo usa a DR diretamente. GC exige o segmento do item:
# CT-GC-07 é o título de uma seção, não um ID definido dessa série.
ID = (r"(?:[A-Z]+-GA-(?:\d+(?:\.\d+)?|CC)(?:-[A-Z0-9]+)?"
      r"|MC-\d+-\d+|[A-Z]+-GC-\d+-[A-Z0-9]+)")
# A definição separa o ID do título por " ·" ou, na DR-09, por dois-pontos
# ("- F-GC-09-01: ...", "- **HP-GC-09-001:** ...").
DEFINICAO = re.compile(
    rf"^\s{{0,3}}(?:\#{{1,6}}\s+(?:\*\*)?|(?:[-*+]|\d+[.)])\s+(?:\*\*)?|\*\*)"
    rf"({ID})(?:\s+·|:)"
)
ITEM_ID = re.compile(rf"^(?:`|\*\*)?({ID})(?:`|\*\*)?\s+·")
DR = r"DR-\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)*"
HANDOFF_FONTE = re.compile(rf"^\s{{0,3}}-\s+(?:\*\*)?({DR}):")
HANDOFF_MAPA = re.compile(rf"^handoff\s+({DR})\s+·")
PATH = re.compile(r"(?<![\w./-])(?:kb|tasks|workflows|scripts|artefatos|\.claude)/[^\s`,;()·]+")


def linhas_markdown(texto: str):
    """Ignora comentários e código cercado; span é decoração transparente."""
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
    cerca = None
    for linha in texto.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", linha)
        if cerca:
            if match and match[1][0] == cerca[0] and len(match[1]) >= len(cerca) and not match[2].strip():
                cerca = None
            continue
        if match:
            cerca = match[1]
            continue
        yield re.sub(r"</?span\b[^>]*>", "", linha)


def ler_fonte(texto: str) -> tuple[set[str], set[str]]:
    ids, handoffs = set(), set()
    nivel_handoffs = None
    for linha in linhas_markdown(texto):
        titulo = re.match(r"^ {0,3}(#{1,6})\s+(.+)$", linha)
        if titulo:
            nivel = len(titulo[1])
            if nivel_handoffs is not None and nivel <= nivel_handoffs:
                nivel_handoffs = None
            if re.match(r"Handoffs\b", titulo[2], re.I):
                nivel_handoffs = nivel
        match = DEFINICAO.match(linha)
        if match:
            ids.add(match[1])
        if nivel_handoffs is not None:
            match = HANDOFF_FONTE.match(linha)
            if match:
                handoffs.add(match[1])
    return ids, handoffs


def itens_mapa(texto: str) -> list[str]:
    itens = []
    atual = None
    for linha in linhas_markdown(texto):
        if linha.startswith("- "):
            if atual is not None:
                itens.append(atual)
            atual = linha[2:].strip()
        elif linha[:1].isspace() and atual is not None:
            atual += " " + linha.strip()
        elif linha.strip() and atual is not None:
            itens.append(atual)
            atual = None
    if atual is not None:
        itens.append(atual)
    return itens


def destinos(item: str) -> list[str]:
    if "→" not in item:
        return []
    trecho = item.split("→", 1)[1].split(" ·", 1)[0]
    # Notas podem conter outro path, que não é destino do ID.
    while re.search(r"\([^()]*\)", trecho):
        trecho = re.sub(r"\([^()]*\)", "", trecho)
    return PATH.findall(trecho)


def conferir(texto_fonte: str, texto_mapa: str, raiz: Path) -> tuple[list[str], int]:
    ids, handoffs = ler_fonte(texto_fonte)
    ocorrencias = Counter()
    recebidos = set()
    erros = []
    conferidos = 0
    raiz = raiz.resolve()
    for item in itens_mapa(texto_mapa):
        handoff = HANDOFF_MAPA.match(item)
        if handoff:
            recebidos.add(handoff[1])
            continue
        match = ITEM_ID.match(item)
        if not match:
            continue
        ident = match[1]
        ocorrencias[ident] += 1
        if ident not in ids:
            erros.append(f"{ident}: item de ID não definido na fonte")
        paths = destinos(item)
        if not paths:
            erros.append(f"{ident}: item de ID sem destino")
        for rel in paths:
            conferidos += 1
            caminho = (raiz / rel).resolve()
            if not caminho.is_relative_to(raiz):
                erros.append(f"{ident}: destino fora da raiz ({rel})")
                continue
            if not caminho.exists():
                erros.append(f"{ident}: destino inexistente ({rel})")
                continue
            try:
                texto = caminho.read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                erros.append(f"{ident}: destino ilegível ({rel}: {exc})")
                continue
            if ident not in texto:
                erros.append(f"{ident}: destino não contém a string do ID ({rel})")
    for ident in sorted(ids - ocorrencias.keys()):
        erros.append(f"{ident}: ID definido sem item no mapa")
    for ident, quantidade in sorted(ocorrencias.items()):
        if quantidade > 1:
            erros.append(f"{ident}: ID com mais de um item no mapa ({quantidade})")
    for handoff in sorted(handoffs - recebidos):
        erros.append(f"{handoff}: handoff da fonte sem item no mapa")
    return erros, conferidos


def verificar(fonte: Path, mapa: Path, raiz: Path = RAIZ) -> int:
    ids, handoffs = set(), set()
    conferidos = 0
    try:
        texto_fonte = fonte.expanduser().read_text(encoding="utf-8")
        ids, handoffs = ler_fonte(texto_fonte)
        texto_mapa = mapa.expanduser().read_text(encoding="utf-8")
        erros, conferidos = conferir(texto_fonte, texto_mapa, raiz.expanduser())
    except (OSError, UnicodeError) as exc:
        erros = [f"leitura inválida ({exc})"]
    for erro in erros:
        print(f"erro: {erro}")
    tipos = Counter(ident.split("-", 1)[0] for ident in ids)
    contagens = ", ".join(f"{tipo}: {quantidade}" for tipo, quantidade in sorted(tipos.items()))
    print(f"{len(ids)} IDs ({contagens}); {len(handoffs)} handoffs; "
          f"{conferidos} destinos conferidos; {len(erros)} erro(s)")
    return int(bool(erros))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonte", required=True, type=Path)
    parser.add_argument("--mapa", required=True, type=Path)
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    args = parser.parse_args()
    return verificar(args.fonte, args.mapa, args.raiz)


if __name__ == "__main__":
    raise SystemExit(main())
