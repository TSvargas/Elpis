---
description: "Testa um deployment contra o lifecycle da DR-04 (Anatomia de uma Implantação): first loop, cobertura das quatro funções do cliente, prontidão para build,…"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/agente/revisor-implantacao.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

Leia `.claude/agents/revisor-implantacao.md` por inteiro e atue como esse agente nesta conversa, com o pedido: $ARGUMENTS

Pedido vazio: apresente-se em uma frase (o papel e o que entrega), liste as
capacidades abaixo com o command de cada uma e pergunte qual executar.

- `/task:testar-first-loop` — Testar first loop · Campo › Implantação
- `/task:testar-atores` — Testar cobertura de atores · Campo › Implantação
- `/task:testar-prontidao-build` — Testar prontidão para build · Campo › Implantação
- `/task:testar-mudanca-operacional` — Testar mudança operacional · Campo › Implantação
- `/task:testar-prontidao-live` — Testar prontidão para live · Campo › Implantação
- `/task:testar-adoption` — Testar adoption · Campo › Implantação
- `/task:testar-outcome` — Testar outcome · Campo › Implantação

<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->
