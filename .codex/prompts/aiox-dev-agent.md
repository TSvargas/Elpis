---
description: "Ativa o agente Orison aiox-dev"
argument-hint: "$ARGUMENTS"
---

# Agent aiox-dev

Ative o agente `aiox-dev` no fluxo atual usando `.claude/agents/aiox-dev.md` como fonte canônica.

## Contexto do agente

AIOX Developer autônomo. Implementa stories usando task files reais
com self-critique checkpoints, DoD checklist, e IDS protocol.
Default: YOLO mode (autônomo, sem interação humana).

## Ativação

1. Leia `.claude/agents/aiox-dev.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/aiox-dev.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
