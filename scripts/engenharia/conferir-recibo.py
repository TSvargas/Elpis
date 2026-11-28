#!/usr/bin/env python3
"""Confere a integridade atual das unidades no recibo de uma ficha.

Uso: python3 scripts/engenharia/conferir-recibo.py --raiz DIRETORIO --ficha-sha256 HASH
Fonte do formato elpis-recibo-v1: validar-ativos.py --emitir-recibo.
"""

import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path


REGISTRO = "artefatos/registro-de-ativos.md"
ABERTURA = "```elpis-recibo-v1"
SHA256 = re.compile(r"[0-9a-f]{64}")
DESCARTE = re.compile(r'(.+) — ("(?:[^"\\]|\\.)*")')


def destino_local(raiz: Path, nome: str) -> Path:
    destino = raiz / nome
    if destino.resolve() != destino:
        raise ValueError("link simbólico no caminho")
    return destino


def unidades_do_recibo(registro: str, ficha_sha256: str) -> dict[str, str]:
    linhas = registro.split("\n")
    cabecalho = f"ficha-sha256 {ficha_sha256}"
    inicios = [i + 2 for i, (abertura, chave) in enumerate(zip(linhas, linhas[1:]))
               if abertura == ABERTURA and chave == cabecalho]
    if not inicios:
        raise ValueError(f"recibo ausente para a ficha {ficha_sha256}")
    if len(inicios) > 1:
        raise ValueError(f"recibo duplicado para a ficha {ficha_sha256}")

    inicio = inicios[0]
    unidades = {}
    for numero, linha in enumerate(linhas[inicio:], inicio + 1):
        if linha == "```":
            if not unidades:
                raise ValueError("recibo sem unidades")
            return unidades
        if linha.startswith("```"):
            break
        try:
            nome, esperado = ler_unidade(linha)
        except ValueError as exc:
            raise ValueError(f"recibo malformado na linha {numero}: {exc}") from exc
        if nome in unidades:
            raise ValueError(f"{nome}: unidade duplicada no recibo")
        unidades[nome] = esperado
    raise ValueError("recibo sem fechamento")


def ler_unidade(linha: str) -> tuple[str, str]:
    campos = linha.split(" ", 2)
    if len(campos) != 3 or campos[0] not in {"criar", "atualizar", "descartar"}:
        raise ValueError(f"unidade inválida: {linha!r}")
    acao, esperado, nome = campos
    if acao == "descartar":
        descarte = DESCARTE.fullmatch(nome)
        if not descarte or not json.loads(descarte[2]).strip():
            raise ValueError(f"motivo de descarte inválido: {nome!r}")
        nome = descarte[1]

    caminho = Path(nome)
    if (caminho.is_absolute() or caminho.as_posix() != nome or not caminho.parts
            or ".." in caminho.parts or ".git" in caminho.parts or nome == REGISTRO
            or not nome.isprintable() or nome != nome.strip()):
        raise ValueError(f"caminho inválido ou reservado: {nome!r}")
    if not SHA256.fullmatch(esperado) and (acao, esperado) != ("descartar", "ausente"):
        raise ValueError(f"{nome}: SHA-256 inválido")
    return nome, esperado


def conferir_unidade(raiz: Path, nome: str, esperado: str) -> None:
    destino = destino_local(raiz, nome)
    try:
        modo = destino.lstat().st_mode
    except (FileNotFoundError, NotADirectoryError):
        if esperado == "ausente":
            return
        raise ValueError("arquivo regular ausente") from None
    if esperado == "ausente":
        raise ValueError("destino deveria estar ausente")
    if not stat.S_ISREG(modo):
        raise ValueError("destino não é arquivo regular")
    with destino.open("rb") as arquivo:
        atual = hashlib.file_digest(arquivo, "sha256").hexdigest()
    if atual != esperado:
        raise ValueError(f"SHA-256 divergente (esperado {esperado}, encontrado {atual})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raiz", required=True, type=Path, metavar="DIRETORIO")
    parser.add_argument("--ficha-sha256", required=True, metavar="HASH")
    args = parser.parse_args()
    ficha_sha256 = args.ficha_sha256.lower()
    if not SHA256.fullmatch(ficha_sha256):
        parser.error("--ficha-sha256 exige 64 dígitos hexadecimais")

    try:
        raiz = args.raiz.resolve(strict=True)
        registro = destino_local(raiz, REGISTRO)
        if not registro.is_file():
            raise ValueError("registro ausente ou não é arquivo regular")
        unidades = unidades_do_recibo(registro.read_text(encoding="utf-8"), ficha_sha256)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"erro: {REGISTRO}: {exc}", file=sys.stderr)
        return 1

    falhou = False
    for nome, esperado in unidades.items():
        try:
            conferir_unidade(raiz, nome, esperado)
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"erro: {nome}: {exc}", file=sys.stderr)
            falhou = True
    if falhou:
        return 1
    print(f"recibo da ficha {ficha_sha256} íntegro ({len(unidades)} unidades)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
