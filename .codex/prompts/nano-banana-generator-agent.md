---
description: "Ativa o agente Orison nano-banana-generator"
argument-hint: "$ARGUMENTS"
---

# Agent nano-banana-generator

Ative o agente `nano-banana-generator` no fluxo atual usando `.claude/agents/nano-banana-generator.md` como fonte canônica.

## Contexto do agente

>

## Ativação

1. Leia `.claude/agents/nano-banana-generator.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/nano-banana-generator.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
