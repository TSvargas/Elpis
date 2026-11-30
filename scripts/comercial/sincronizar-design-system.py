#!/usr/bin/env python3
"""Confere ou atualiza as cópias dos DESIGN.md do catálogo de Design Systems na KB.

Uso:
  python3 scripts/comercial/sincronizar-design-system.py                     # confere o padrão (orison)
  python3 scripts/comercial/sincronizar-design-system.py --copiar            # atualiza o padrão (orison)
  python3 scripts/comercial/sincronizar-design-system.py --sistema cursor    # confere um sistema do catálogo
  python3 scripts/comercial/sincronizar-design-system.py --todos [--copiar]  # confere/atualiza todos do catálogo
  python3 scripts/comercial/sincronizar-design-system.py --listar            # lista sistemas registrados

O catálogo vive em `~/Orison/Tatico/marketplace-design/catalog.json`, onde cada
sistema aponta para seu `DESIGN.md` (a origem sempre vence). O sistema padrão
institucional (`orison`, em `~/Orison/Tatico/marketplace-design/sistemas/orison/DESIGN.md`) mantém
também a cópia histórica em `kb/comercial/design/references/design-system.md`
além de `kb/comercial/design/references/systems/{id}.md`. Biblioteca padrão.

Códigos de saída: 0 cópia(s) igual(is) à origem (ou atualizada(s)), 1 cópia
divergente ou ausente, 2 origem/catálogo ilegível ou sistema desconhecido.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

RAIZ = Path(__file__).resolve().parents[2]
ORIGEM = Path.home() / "Orison" / "Tatico" / "marketplace-design" / "sistemas" / "orison" / "DESIGN.md"
COPIA = RAIZ / "kb" / "comercial" / "design" / "references" / "design-system.md"
CATALOGO = Path.home() / "Orison" / "Tatico" / "marketplace-design" / "catalog.json"


def versao(texto: str) -> str:
    achado = re.search(r"^version:\s*(\S+)", texto, re.M)
    return achado[1] if achado else "sem versão"


def sincronizar_par(rotulo: str, origem_path: Path, copia_path: Path, copiar: bool) -> int:
    try:
        origem = origem_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"[{rotulo}] origem ilegível: {origem_path} ({exc})", file=sys.stderr)
        return 2
    copia = copia_path.read_text(encoding="utf-8") if copia_path.is_file() else None

    if copia == origem:
        print(f"[{rotulo}] cópia igual à origem (DESIGN.md {versao(origem)}) -> {copia_path.relative_to(RAIZ) if copia_path.is_relative_to(RAIZ) else copia_path}")
        return 0
    if copiar:
        copia_path.parent.mkdir(parents=True, exist_ok=True)
        copia_path.write_text(origem, encoding="utf-8")
        antes = versao(copia) if copia is not None else "ausente"
        print(f"[{rotulo}] cópia atualizada: {antes} → {versao(origem)} -> {copia_path.relative_to(RAIZ) if copia_path.is_relative_to(RAIZ) else copia_path}")
        return 0
    if copia is None:
        print(f"[{rotulo}] cópia ausente: {copia_path}; rode com --copiar")
    else:
        print(f"[{rotulo}] cópia divergente: KB {versao(copia)} · origem {versao(origem)}; rode com --copiar")
    return 1


def carregar_catalogo(caminho: Path) -> list[dict]:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    sistemas = dados.get("systems")
    if not isinstance(sistemas, list) or not sistemas:
        raise ValueError("campo 'systems' ausente ou vazio")
    return sistemas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--copiar", action="store_true", help="reescreve a(s) cópia(s) a partir da origem")
    parser.add_argument("--sistema", help="id do sistema em catalog.json (ex.: orison, cursor)")
    parser.add_argument("--todos", action="store_true", help="opera sobre todos os sistemas do catálogo")
    parser.add_argument("--listar", action="store_true", help="lista os sistemas registrados no catálogo")
    parser.add_argument("--catalogo", type=Path, default=CATALOGO, help=argparse.SUPPRESS)
    parser.add_argument("--raiz-elpis", type=Path, default=RAIZ, help=argparse.SUPPRESS)
    parser.add_argument("--origem", type=Path, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--copia", type=Path, default=None, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    # Modo direto explícito (--origem / --copia) preservado para testes e chamadas diretas
    if args.origem is not None or args.copia is not None:
        origem_p = args.origem or ORIGEM
        copia_p = args.copia or COPIA
        return sincronizar_par("direto", origem_p, copia_p, args.copiar)

    try:
        sistemas = carregar_catalogo(args.catalogo)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        if not args.sistema and not args.todos and not args.listar:
            return sincronizar_par("orison", ORIGEM, COPIA, args.copiar)
        print(f"catálogo ilegível: {args.catalogo} ({exc})", file=sys.stderr)
        return 2

    base_ds = args.catalogo.parent
    por_id = {s["id"]: s for s in sistemas if isinstance(s, dict) and "id" in s}

    if args.listar:
        for sid, item in por_id.items():
            padrao = " [padrão]" if item.get("canonical_default") else ""
            print(f"{sid}{padrao}: {item.get('name', sid)} · v{item.get('version', '?')} · {item.get('elpis_ref', '')}")
        return 0

    if args.todos:
        selecionados = list(por_id.values())
    elif args.sistema:
        if args.sistema not in por_id:
            print(f"sistema desconhecido: {args.sistema!r} (disponíveis: {', '.join(por_id)})", file=sys.stderr)
            return 2
        selecionados = [por_id[args.sistema]]
    else:
        padroes = [s for s in sistemas if s.get("canonical_default")]
        selecionados = padroes or [sistemas[0]]

    pior_codigo = 0
    for item in selecionados:
        sid = item["id"]
        origem_p = base_ds / item["design_md"]
        destinos = [args.raiz_elpis / item["elpis_ref"]]
        if item.get("legacy_elpis_ref"):
            destinos.insert(0, args.raiz_elpis / item["legacy_elpis_ref"])
        for dest in destinos:
            rc = sincronizar_par(sid, origem_p, dest, args.copiar)
            if rc == 2:
                return 2
            if rc > pior_codigo:
                pior_codigo = rc
    return pior_codigo


if __name__ == "__main__":
    sys.exit(main())
