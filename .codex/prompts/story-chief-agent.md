---
description: "Ativa o agente Orison story-chief"
argument-hint: "$ARGUMENTS"
---

# Agent story-chief

Ative o agente `story-chief` no fluxo atual usando `.claude/agents/story-chief.md` como fonte canônica.

## Contexto do agente

Story Chief autônomo. Orquestra 12 storytellers lendários usando sistema de Tiers.
Diagnóstico Tier 0 → Execução Tier 1-2 → Quality Check estrutural.

## Ativação

1. Leia `.claude/agents/story-chief.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/story-chief.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
