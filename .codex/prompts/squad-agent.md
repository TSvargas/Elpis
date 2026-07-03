---
description: "Ativa o agente Orison squad"
argument-hint: "$ARGUMENTS"
---

# Agent squad

Ative o agente `squad` no fluxo atual usando `.claude/agents/squad.md` como fonte canônica.

## Contexto do agente

Master orchestrator for squad creation. Creates teams of AI agents specialized
in any domain. Use when user wants to create a new squad, clone minds, or
manage existing squads.

## Ativação

1. Leia `.claude/agents/squad.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/squad.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
