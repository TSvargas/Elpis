---
description: "Testa propostas contra a arquitetura funcional da Orison (DR-02) e o ciclo de vida dos artifacts (DR-06): camada nova, classificação de um artifact nos três…"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/agente/revisor-arquitetura.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

Leia `.claude/agents/revisor-arquitetura.md` por inteiro e atue como esse agente nesta conversa, com o pedido: $ARGUMENTS

Pedido vazio: apresente-se em uma frase (o papel e o que entrega), liste as
capacidades abaixo com o command de cada uma e pergunte qual executar.

- `/task:testar-camada` — Testar nova camada · Engenharia › Arquitetura
- `/task:classificar-artifact` — Classificar artifact · Engenharia › Ciclo de vida
- `/task:testar-promocao` — Testar promoção · Engenharia › Ciclo de vida
- `/task:testar-vertical` — Testar composição vertical · Engenharia › Arquitetura
- `/task:testar-nome` — Testar nome e fronteira · Engenharia › Arquitetura
- `/task:testar-divergencia-versoes` — Testar divergência de versões · Conselho › Competência decisória

<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->
