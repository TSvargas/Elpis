#!/usr/bin/env python3
"""Confere ou atualiza a cópia do DESIGN.md do Orison Design System na KB.

Uso:
  python3 scripts/comercial/sincronizar-design-system.py            # confere
  python3 scripts/comercial/sincronizar-design-system.py --copiar   # atualiza

O DESIGN.md vive no repositório do DS (`~/Orison/Tatico/designSystem/`), que
vence em qualquer divergência. A KB guarda uma cópia literal em
`kb/comercial/design/references/design-system.md`, para que os agentes leiam a
norma sem sair da Elpis. Conferir é somente leitura; `--copiar` reescreve só a
cópia. Biblioteca padrão.

Códigos de saída: 0 cópia igual à origem (ou atualizada), 1 cópia divergente
ou ausente, 2 origem ilegível.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

RAIZ = Path(__file__).resolve().parents[2]
ORIGEM = Path.home() / "Orison" / "Tatico" / "designSystem" / "DESIGN.md"
COPIA = RAIZ / "kb" / "comercial" / "design" / "references" / "design-system.md"


def versao(texto: str) -> str:
    achado = re.search(r"^version:\s*(\S+)", texto, re.M)
    return achado[1] if achado else "sem versão"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--copiar", action="store_true", help="reescreve a cópia a partir da origem")
    parser.add_argument("--origem", type=Path, default=ORIGEM, help=argparse.SUPPRESS)
    parser.add_argument("--copia", type=Path, default=COPIA, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    try:
        origem = args.origem.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"origem ilegível: {args.origem} ({exc})", file=sys.stderr)
        return 2
    copia = args.copia.read_text(encoding="utf-8") if args.copia.is_file() else None

    if copia == origem:
        print(f"cópia igual à origem (DESIGN.md {versao(origem)})")
        return 0
    if args.copiar:
        args.copia.parent.mkdir(parents=True, exist_ok=True)
        args.copia.write_text(origem, encoding="utf-8")
        antes = versao(copia) if copia is not None else "ausente"
        print(f"cópia atualizada: {antes} → {versao(origem)}")
        return 0
    if copia is None:
        print(f"cópia ausente: {args.copia}; rode com --copiar")
    else:
        print(f"cópia divergente: KB {versao(copia)} · origem {versao(origem)}; rode com --copiar")
    return 1


if __name__ == "__main__":
    sys.exit(main())
