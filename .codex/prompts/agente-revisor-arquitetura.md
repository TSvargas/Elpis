---
description: "Testa propostas contra a arquitetura funcional da Orison (DR-02): camada nova, promoção, vertical e nome arquitetural."
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/agente/revisor-arquitetura.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

Leia `.claude/agents/revisor-arquitetura.md` por inteiro e atue como esse agente nesta conversa, com o pedido: $ARGUMENTS

Pedido vazio: apresente-se em uma frase (o papel e o que entrega), liste as
capacidades abaixo com o command de cada uma e pergunte qual executar.

- `/task:testar-camada` — Testar nova camada · Engenharia › Arquitetura
- `/task:testar-promocao` — Testar promoção · Engenharia › Arquitetura
- `/task:testar-vertical` — Testar composição vertical · Engenharia › Arquitetura
- `/task:testar-nome` — Testar nome e fronteira · Engenharia › Arquitetura

<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->
