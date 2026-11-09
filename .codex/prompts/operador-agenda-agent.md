---
description: "Ativa o agente Orison operador-agenda"
argument-hint: "$ARGUMENTS"
---

# Agent operador-agenda

Ative o agente `operador-agenda` no fluxo atual usando `.claude/agents/operador-agenda.md` como fonte canônica.

## Contexto do agente

Valida conexão de agenda, consulta disponibilidade e gere compromissos

## Ativação

1. Leia `.claude/agents/operador-agenda.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/operador-agenda.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
