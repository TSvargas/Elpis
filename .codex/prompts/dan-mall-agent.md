---
description: "Ativa o agente Orison dan-mall"
argument-hint: "$ARGUMENTS"
---

# Agent dan-mall

Ative o agente `dan-mall` no fluxo atual usando `.claude/agents/dan-mall.md` como fonte canônica.

## Contexto do agente

>

## Ativação

1. Leia `.claude/agents/dan-mall.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/dan-mall.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
