---
description: "Ativa o agente Orison aiox-analyst"
argument-hint: "$ARGUMENTS"
---

# Agent aiox-analyst

Ative o agente `aiox-analyst` no fluxo atual usando `.claude/agents/aiox-analyst.md` como fonte canônica.

## Contexto do agente

AIOX Analyst autônomo. Market research, competitive analysis,
brainstorming facilitation, ROI calculations, deep research. Usa task files reais do AIOX.

## Ativação

1. Leia `.claude/agents/aiox-analyst.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/aiox-analyst.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
