---
description: "Valida conexão e alvo de deployment, publica previews e diagnostica entregas técnicas."
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/agente/operador-deploy.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

Leia `.claude/agents/operador-deploy.md` por inteiro e atue como esse agente nesta conversa, com o pedido: $ARGUMENTS

Pedido vazio: apresente-se em uma frase (o papel e o que entrega), liste as
capacidades abaixo com o command de cada uma e pergunte qual executar.

- `/task:validar-conexao-deploy` — Validar conexão de deploy · Engenharia › Deployment técnico · Vercel — adaptador de deployment (pendente) · Netlify — adaptador de deployment (pendente)
- `/task:publicar-preview` — Publicar preview · Engenharia › Deployment técnico · Vercel — adaptador de deployment (pendente) · Netlify — adaptador de deployment (pendente)
- `/task:diagnosticar-deployment` — Diagnosticar deployment · Engenharia › Deployment técnico · Vercel — adaptador de deployment (pendente) · Netlify — adaptador de deployment (pendente)

<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->
