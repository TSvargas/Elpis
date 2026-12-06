#!/usr/bin/env python3
"""Gera commands e índice de ativos; preserva manuais e verifica pendências."""

from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

from ativos import MARCA, NAMESPACE, RAIZ, Ativo, Inventario, carregar, caminho_local, command_gerado, commands_existentes, primeira_frase

CORPO = {
    "agente": (
        "Leia `{rel}` por inteiro e atue como esse agente nesta conversa, com o "
        "pedido: $ARGUMENTS\n\n"
        "Pedido vazio: apresente-se em uma frase (o papel e o que entrega), liste as\n"
        "capacidades abaixo com o command do workflow ou o path da task e pergunte qual executar.\n\n"
        "{capacidades}\n"
    ),
    "workflow": (
        "Leia `{rel}` e o DEFINE apontado em `define_ref`, ambos por inteiro. "
        "Confirme que o Clarity Score é de pelo menos 12/15 e conduza os steps com a "
        "entrada: $ARGUMENTS\n"
    ),
}
DICA_PADRAO = {"agente": "[pedido]", "workflow": "[entrada]"}
INICIO = "<!-- ativos:inicio — gerado por scripts/engenharia/sincronizar-commands.py; não edite à mão -->"
FIM = "<!-- ativos:fim -->"


def titulo(ativo: Ativo) -> str:
    if ativo.tipo == "workflow":
        return str(ativo.meta.get("name") or ativo.nome)
    match = re.search(r"^# (.+)$", ativo.corpo, re.M)
    return match[1].strip() if match else ativo.nome


def lugar(ativo: Ativo, inv: Inventario) -> str:
    topico = inv.topicos[ativo.topico]
    sub = topico["subtopicos"].get(ativo.subtopico)
    return topico["nome"] + (f" › {sub['nome']}" if sub else "")


def linha(ativo: Ativo, inv: Inventario) -> str:
    rotulos = {i["id"]: i.get("name") or i["id"]
               for i in inv.integracoes.get("integrations") or []}
    integracoes = "".join(f" · {rotulos.get(i, i)}"
                         for i in ativo.meta.get("integrations") or [])
    referencia = ativo.relativo if ativo.tipo == "task" else f"/{NAMESPACE[ativo.tipo]}:{ativo.nome}"
    return (f"- `{referencia}` — {titulo(ativo)}"
            f" · {lugar(ativo, inv)}{integracoes}")


def handoffs(inv: Inventario) -> list[str]:
    # Lê o campo `handoffs` de cada workflow. Declaração malformada aparece como
    # inválida, nunca some: o índice não bloqueia a construção, o validador bloqueia o fechamento.
    por_id = {w.nome: w for w in inv.workflows}
    itens = []
    for origem in inv.workflows:
        declarados = origem.meta.get("handoffs") or []
        inicio = f"- `/wf:{origem.nome}` · {lugar(origem, inv)} → "
        if not isinstance(declarados, list):
            itens.append(inicio + "handoffs inválidos (veja o validador)")
            continue
        for h in declarados:
            alvo = h.get("to") if isinstance(h, dict) else None
            destino = por_id.get(alvo) if isinstance(alvo, str) else None
            contrato = h.get("contract") if isinstance(h, dict) else None
            if not destino or not isinstance(contrato, str) or not contrato.strip():
                itens.append(inicio + "handoff inválido (veja o validador)")
            else:
                itens.append(inicio + f"`/wf:{destino.nome}` · {lugar(destino, inv)} — `{contrato}`")
    return itens or ["Nenhum handoff entre Execution Workflows declarado."]


def capacidades(agente: Ativo, inv: Inventario) -> list[Ativo]:
    por_path = {a.relativo: a for a in inv.workflows + inv.tasks}
    deps = agente.meta.get("dependencies") or {}
    return [por_path[rel] for chave in ("workflows", "tasks")
            for rel in deps.get(chave) or [] if rel in por_path]


def executavel(arvore: ast.Module) -> bool:
    # Apenas um guard real no nível do módulo; comentários e strings não contam.
    for node in arvore.body:
        if not isinstance(node, ast.If) or not isinstance(node.test, ast.Compare):
            continue
        teste = node.test
        if len(teste.ops) != 1 or not isinstance(teste.ops[0], ast.Eq):
            continue
        esquerda, direita = teste.left, teste.comparators[0]
        if (isinstance(esquerda, ast.Name) and esquerda.id == "__name__"
                and isinstance(direita, ast.Constant) and direita.value == "__main__"):
            return True
    return False


def indice(inv: Inventario) -> str:
    """Porta o bloco de índice do repositório anterior para tópicos e registros da Elpis."""
    partes = [INICIO, "", "## Ativos por agente", ""]
    usados = set()
    for agente in sorted(inv.agentes, key=lambda a: a.nome):
        itens = capacidades(agente, inv)
        partes += [f"### {titulo(agente)} — `/agente:{agente.nome}`", ""]
        partes += [linha(a, inv) for a in itens] + [""]
        usados.update(a.relativo for a in itens)
    soltos = [a for a in inv.workflows + inv.tasks if a.relativo not in usados]
    if soltos:
        partes += ["### Sem agente dono", ""]
        partes += [linha(a, inv) for a in soltos] + [""]
    partes += ["## Handoffs", ""] + handoffs(inv) + [""]
    partes += ["## Conhecimento", ""]
    dominios = inv.kb.get("domains") or {}
    for topico, info in inv.topicos.items():
        itens = [f"- `kb/{d['path'].rstrip('/')}/` — {d.get('name') or ident}"
                 for ident, d in dominios.items()
                 if d["path"].split("/")[0] == topico]
        if itens:
            partes += [f"### {info['nome']}", ""] + itens + [""]
    partes += ["## Scripts", ""]
    for topico, info in inv.topicos.items():
        itens = []
        for p in sorted((inv.raiz / "scripts" / topico).glob("*.py")):
            arvore = ast.parse(inv.ler(p), filename=str(p))
            if executavel(arvore):
                doc = ast.get_docstring(arvore) or p.stem
                itens.append(f"- `{p.relative_to(inv.raiz).as_posix()}` — {doc.splitlines()[0]}")
        if itens:
            partes += [f"### {info['nome']}", ""] + itens + [""]
    return "\n".join(partes + [FIM])


def atualizar_readme(inv: Inventario) -> str | None:
    """Planeja o conteúdo; a escrita participa do mesmo lote dos commands."""
    readme = inv.raiz / "README.md"
    if not readme.exists():
        return None
    atual = inv.ler(readme)
    if INICIO not in atual or FIM not in atual:
        return None
    inicio = atual.index(INICIO)
    fim = atual.find(FIM, inicio + len(INICIO))
    if fim < 0:
        return None
    novo = atual[:inicio] + indice(inv) + atual[fim + len(FIM):]
    return novo if novo != atual else None


def conteudo(ativo: Ativo, inv: Inventario) -> str:
    descricao = primeira_frase(str(ativo.meta.get("description", ativo.nome)))
    dica = str(ativo.meta.get("argument-hint") or DICA_PADRAO[ativo.tipo])
    itens = capacidades(ativo, inv) if ativo.tipo == "agente" else []
    # JSON strings são escalares YAML válidos, inclusive com aspas e quebras.
    return (
        "---\n"
        f"description: {json.dumps(descricao, ensure_ascii=False)}\n"
        f"argument-hint: {json.dumps(dica, ensure_ascii=False)}\n"
        "---\n\n"
        + CORPO[ativo.tipo].format(
            rel=ativo.relativo,
            capacidades="\n".join(linha(a, inv) for a in itens)
            or "(nenhuma task ou workflow ainda)",
        )
        + f"\n{MARCA}\n"
    )


def sincronizar(raiz: Path = RAIZ, verificar: bool = False, podar: bool = False) -> int:
    inv = carregar(raiz)
    erros = list(inv.erros)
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
            novo = conteudo(ativo, inv)
            if destino.exists():
                atual = inv.ler(destino)
                if not command_gerado(atual) or atual == novo:
                    continue
                acao = "atualizar"
            else:
                acao = "criar"
            mudancas.append(f"{acao} {destino.relative_to(inv.raiz)}")
            gravar.append((destino, novo))
        esperados = {a.command for a in inv.commands}
        for cmd in commands_existentes(inv.raiz):
            if cmd in esperados or not command_gerado(inv.ler(cmd)):
                continue
            if podar:
                mudancas.append(f"remover {cmd.relative_to(inv.raiz)}")
                remover.append(cmd)
            else:
                mudancas.append(f"órfão {cmd.relative_to(inv.raiz)} (use --podar)")
        readme = atualizar_readme(inv)
        if readme is not None:
            mudancas.append("atualizar README.md (índice de ativos)")
            gravar.append((inv.raiz / "README.md", readme))
        if not verificar:
            for destino, novo in gravar:
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_text(novo, encoding="utf-8")
            for cmd in remover:
                cmd.unlink()
            legado = inv.raiz / ".claude/commands/task"
            if podar and legado.is_dir() and not any(legado.iterdir()):
                legado.rmdir()
    except (OSError, UnicodeError, ValueError, SyntaxError) as exc:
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
