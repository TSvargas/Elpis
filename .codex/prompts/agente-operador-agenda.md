---
description: "Valida conexão de agenda, consulta disponibilidade e gere compromissos comerciais autorizados."
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/agente/operador-agenda.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

Leia `.claude/agents/operador-agenda.md` por inteiro e atue como esse agente nesta conversa, com o pedido: $ARGUMENTS

Pedido vazio: apresente-se em uma frase (o papel e o que entrega), liste as
capacidades abaixo com o command de cada uma e pergunte qual executar.

- `/task:validar-conexao-agenda` — Validar conexão de agenda · Comercial › Agendamento · Cal.com — agendamento (conexão confirmada; ceiling pendente)
- `/task:consultar-disponibilidade` — Consultar disponibilidade · Comercial › Agendamento · Cal.com — agendamento (conexão confirmada; ceiling pendente)
- `/task:gerir-agendamento` — Gerir agendamento · Comercial › Agendamento · Cal.com — agendamento (conexão confirmada; ceiling pendente)

<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->
