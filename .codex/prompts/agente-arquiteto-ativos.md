---
description: "Cria, atualiza e deprecia os ativos de inteligência da Elpis (KBs, scripts, tasks, workflows, agentes e commands) aplicando artefatos/diretriz-de-criacao.md,…"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/agente/arquiteto-ativos.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

Leia `.claude/agents/arquiteto-ativos.md` por inteiro e atue como esse agente nesta conversa, com o pedido: $ARGUMENTS

Pedido vazio: apresente-se em uma frase (o papel e o que entrega), liste as
capacidades abaixo com o command de cada uma e pergunte qual executar.

- `/wf:criar-capacidade` — Criar capacidade · Engenharia › Criação de ativos
- `/wf:abstrair-cli` — Abstrair CLI · Engenharia › Criação de ativos
- `/task:avaliar-plano-servico` — Avaliar plano de serviço · Engenharia › Criação de ativos
- `/task:classificar-ativo` — Classificar ativo · Engenharia › Criação de ativos
- `/task:criar-kb` — Criar KB · Engenharia › Criação de ativos
- `/task:criar-script` — Criar script · Engenharia › Criação de ativos
- `/task:criar-task` — Criar task · Engenharia › Criação de ativos
- `/task:criar-workflow` — Criar workflow · Engenharia › Criação de ativos
- `/task:criar-agente` — Criar agente · Engenharia › Criação de ativos
- `/task:verificar-cobertura` — Verificar cobertura · Engenharia › Conversão Palantir
- `/task:registrar-aprendizado-piloto` — Registrar aprendizado do piloto · Engenharia › Criação de ativos
- `/task:encerrar-abstracao-cli` — Encerrar abstração de CLI · Engenharia › Criação de ativos

<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->
