#!/usr/bin/env python3
"""Comando único da Elpis: painel, saúde, validação, inventário, sincronização e diagnóstico.

Uso: python3 -B scripts/engenharia/elpis.py [--raiz DIR] COMANDO [ARGS]
     python3 -B scripts/engenharia/elpis.py [--raiz DIR] --cc [ARGS]

Efeito: leitura local, exceto sincronizar, que escreve os gerados da instância.
--verificar executa os conversores em cópia temporária, sem escrever na raiz.
Retomada: corrigir a falha informada e repetir; sincronização é idempotente.
Origem: ficha elpis-cli v1 (09-12-2026), mecanismos da Elpis e painel
dotfiles@b217b69. O painel é sempre o código distribuído ao lado deste script.
"""

from __future__ import annotations

import argparse
import importlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parents[2]
SCRIPTS = {
    "canarios": "rodar-canarios.py",
    "falhas": "ensaiar-falhas.py",
    "saude": "checar-saude.py",
    "validar": "validar-ativos.py",
    "ativos": "validar-ativos.py",
}
CONVERSORES = ("convert-claude-agents.cjs", "convert-claude-commands.cjs")
COMANDOS = (*SCRIPTS, "sincronizar", "doctor")


def executar(argv, raiz, silencioso=False):
    """Preserva o código do mecanismo; ausência de executável vira erro legível."""
    try:
        resultado = subprocess.run(argv, cwd=raiz, capture_output=silencioso)
    except OSError as exc:
        if not silencioso:
            print(f"elpis: {exc}", file=sys.stderr)
        return 1
    return resultado.returncode


def arquivos(pasta):
    return {
        p.relative_to(pasta): p.read_bytes()
        for p in pasta.rglob("*") if p.is_file()
    }


def sincronizar(raiz, verificar=False, podar=False, silencioso=False):
    comando = [sys.executable, "-B", str(raiz / "scripts/engenharia/sincronizar-commands.py"),
               "--raiz", str(raiz)]
    if verificar:
        comando.append("--verificar")
    if podar:
        comando.append("--podar")
    codigo = executar(comando, raiz, silencioso)
    if codigo:
        return codigo
    if not verificar:
        for nome in CONVERSORES:
            codigo = executar(["node", str(raiz / ".codex/tools" / nome)], raiz, silencioso)
            if codigo:
                return codigo
        return 0

    # copytree materializa links: nenhum conversor escreve através deles na origem.
    with tempfile.TemporaryDirectory(prefix="elpis-sincronizar-") as diretorio:
        copia = Path(diretorio)
        for pasta in (".claude", ".codex"):
            shutil.copytree(raiz / pasta, copia / pasta,
                            ignore=shutil.ignore_patterns("__pycache__"))
        for nome in CONVERSORES:
            codigo = executar(["node", str(copia / ".codex/tools" / nome)], copia, silencioso)
            if codigo:
                return codigo
        diferentes = []
        for pasta in ("agents", "commands"):
            antes = arquivos(raiz / ".codex" / pasta)
            depois = arquivos(copia / ".codex" / pasta)
            for relativo in sorted(antes.keys() | depois.keys()):
                if antes.get(relativo) != depois.get(relativo):
                    diferentes.append(f".codex/{pasta}/{relativo.as_posix()}")
        if not silencioso:
            for path in diferentes:
                print(f"divergente: {path}")
        return int(bool(diferentes))


def doctor(raiz, como_json=False):
    checks = []

    def check(id_, ok, detalhe, obrigatorio=False):
        checks.append({"id": id_, "estado": "ok" if ok else (
            "falha" if obrigatorio else "aviso"), "detalhe": detalhe})

    check("python", sys.version_info >= (3, 11), sys.version.split()[0], True)
    try:
        importlib.import_module("yaml")
    except ImportError:
        check("yaml", False, "yaml não importável; requer python3-yaml", True)
    else:
        check("yaml", True, "yaml importável", True)
    for nome in ("node", "git"):
        path = shutil.which(nome)
        check(nome, bool(path), path or f"{nome} ausente do PATH")
    faltantes = [p for p in ("AGENTS.md", "artefatos/contracts/SAUDE.yaml",
                            "scripts/engenharia/validar-ativos.py")
                 if not (raiz / p).is_file()]
    check("raiz", not faltantes, "ausentes: " + ", ".join(faltantes)
          if faltantes else "instância reconhecida", True)
    faltantes = [p for p in ("wf", "handoff", "verificar", "cartao") if not shutil.which(p)]
    check("oficina", not faltantes, "ausentes: " + ", ".join(faltantes)
          if faltantes else "wf, handoff, verificar e cartao no PATH")
    try:
        codigo = sincronizar(raiz, verificar=True, silencioso=True)
        detalhe = f"sincronizar --verificar: código {codigo}"
    except (OSError, shutil.Error) as exc:
        codigo, detalhe = 1, str(exc)
    check("commands", codigo == 0, detalhe)
    if como_json:
        print(json.dumps({"formato": "elpis-doctor-v1", "raiz": str(raiz),
                          "checks": checks}, ensure_ascii=False))
    else:
        for item in checks:
            print(f"{item['estado']} {item['id']}: {item['detalhe']}")
    return int(any(c["estado"] == "falha" for c in checks))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="elpis", description=__doc__.splitlines()[0],
        epilog="comandos: " + ", ".join(COMANDOS),
    )
    parser.add_argument("--raiz", type=Path, default=RAIZ, help="raiz da instância")
    parser.add_argument("--cc", nargs=argparse.REMAINDER, metavar="ARGS", help="abre o painel local")
    parser.add_argument("comando", nargs=argparse.REMAINDER, help="comando e seus argumentos")
    args = parser.parse_args(argv)
    raiz = args.raiz.expanduser().resolve()
    try:
        if args.cc is not None:
            if args.comando:
                parser.error("use --cc ou um comando")
            sys.path.insert(0, str(Path(__file__).resolve().parent / "cc"))
            servidor = importlib.import_module("servidor")
            painel = list(args.cc)
            if "--global" not in painel and not any(
                a == "--projeto" or a.startswith("--projeto=") for a in painel
            ):
                painel = ["--projeto", str(raiz), *painel]
            return servidor.main(painel)
        if not args.comando:
            parser.print_help()
            return 0
        comando, *resto = args.comando
        if comando not in COMANDOS:
            parser.error(f"comando desconhecido: {comando}")
        if comando in SCRIPTS:
            return executar([sys.executable, "-B", str(raiz / "scripts/engenharia" / SCRIPTS[comando]),
                             "--raiz", str(raiz), *(["--listar"] if comando == "ativos" else []),
                             *resto], raiz)
        subparser = argparse.ArgumentParser(prog=f"elpis {comando}")
        if comando == "doctor":
            subparser.add_argument("--json", action="store_true")
            return doctor(raiz, subparser.parse_args(resto).json)
        subparser.add_argument("--verificar", action="store_true")
        subparser.add_argument("--podar", action="store_true")
        opcoes = subparser.parse_args(resto)
        return sincronizar(raiz, opcoes.verificar, opcoes.podar)
    except (OSError, shutil.Error) as exc:
        print(f"elpis: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
