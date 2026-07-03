---
description: "Ativa o agente Orison design-system"
argument-hint: "$ARGUMENTS"
---

# Agent design-system

Ative o agente `design-system` no fluxo atual usando `.claude/agents/design-system.md` como fonte canônica.

## Contexto do agente

Design System autônomo. Brad Frost - Atomic Design, pattern consolidation,
token extraction, component building, accessibility automation. 36 missions.

## Ativação

1. Leia `.claude/agents/design-system.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/design-system.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
