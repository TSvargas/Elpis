#!/usr/bin/env python3
"""Gera commands Orison; preserva arquivos manuais e permite verificar/podar."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ativos import MARCA, RAIZ, Ativo, carregar, caminho_local, commands_existentes, primeira_frase, resumo_task

CORPO = {
    "agente": (
        "Leia `{rel}` por inteiro e atue como esse agente nesta conversa, com o "
        "pedido: $ARGUMENTS\n\n"
        "Pedido vazio: apresente em poucas linhas as tasks e os workflows do agente "
        "e pergunte qual executar.\n"
    ),
    "task": "Leia `{rel}` por inteiro e execute a task com a entrada: $ARGUMENTS\n",
    "workflow": (
        "Leia `{rel}` e o DEFINE apontado em `define_ref`, ambos por inteiro. "
        "Confirme que o Clarity Score é de pelo menos 12/15 e conduza os steps com a "
        "entrada: $ARGUMENTS\n"
    ),
}
DICA_PADRAO = {"agente": "[pedido]", "task": "[entrada]", "workflow": "[entrada]"}


def conteudo(ativo: Ativo) -> str:
    descricao = resumo_task(ativo) if ativo.tipo == "task" else primeira_frase(str(ativo.meta.get("description", ativo.nome)))
    dica = str(ativo.meta.get("argument-hint") or DICA_PADRAO[ativo.tipo])
    # JSON strings são escalares YAML válidos, inclusive com aspas e quebras.
    return (
        "---\n"
        f"description: {json.dumps(descricao, ensure_ascii=False)}\n"
        f"argument-hint: {json.dumps(dica, ensure_ascii=False)}\n"
        "---\n\n"
        + CORPO[ativo.tipo].format(rel=ativo.relativo)
        + f"\n{MARCA}\n"
    )


def sincronizar(raiz: Path = RAIZ, verificar: bool = False, podar: bool = False) -> int:
    inv = carregar(raiz)
    erros = list(inv.erros)
    for task in inv.tasks:
        if type(task.meta.get("command", False)) is not bool:
            erros.append(f"{task.relativo}: command deve ser booleano")
    if erros:
        for erro in erros:
            print(f"erro: {erro}")
        return 1  # Leitura incompleta nunca autoriza poda nem geração parcial.

    mudancas = []
    # Planeja e lê tudo antes de começar a escrever.
    gravar: list[tuple[Path, str]] = []
    remover: list[Path] = []
    try:
        for ativo in inv.commands:
            destino = ativo.command
            caminho_local(inv.raiz, destino.relative_to(inv.raiz).as_posix())
            novo = conteudo(ativo)
            if destino.exists():
                atual = inv.ler(destino)
                if MARCA not in atual or atual == novo:
                    continue
                acao = "atualizar"
            else:
                acao = "criar"
            mudancas.append(f"{acao} {destino.relative_to(inv.raiz)}")
            gravar.append((destino, novo))
        esperados = {a.command for a in inv.commands}
        for cmd in commands_existentes(inv.raiz):
            if cmd in esperados or MARCA not in inv.ler(cmd):
                continue
            if podar:
                mudancas.append(f"remover {cmd.relative_to(inv.raiz)}")
                remover.append(cmd)
            else:
                mudancas.append(f"órfão {cmd.relative_to(inv.raiz)} (use --podar)")
        if not verificar:
            for destino, novo in gravar:
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_text(novo, encoding="utf-8")
            for cmd in remover:
                cmd.unlink()
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"erro: sincronização interrompida ({exc})")
        return 1
    for mudanca in mudancas:
        print(mudanca)
    print(f"{len(mudancas)} mudança(s){' pendente(s)' if verificar else ''}")
    return int(verificar and bool(mudancas))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    parser.add_argument("--verificar", action="store_true", help="somente leitura; sai 1 se houver diferença")
    parser.add_argument("--podar", action="store_true", help="remove somente gerados sem alvo")
    args = parser.parse_args()
    return sincronizar(args.raiz, args.verificar, args.podar)


if __name__ == "__main__":
    raise SystemExit(main())
