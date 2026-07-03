---
description: "Ativa o agente Orison pedro-valerio"
argument-hint: "$ARGUMENTS"
---

# Agent pedro-valerio

Ative o agente `pedro-valerio` no fluxo atual usando `.claude/agents/pedro-valerio.md` como fonte canônica.

## Contexto do agente

Process absolutist. Validates workflows for zero wrong paths.
Audits veto conditions, unidirectional flow, and checkpoint coverage.

## Ativação

1. Leia `.claude/agents/pedro-valerio.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/pedro-valerio.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
