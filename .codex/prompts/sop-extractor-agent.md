---
description: "Ativa o agente Orison sop-extractor"
argument-hint: "$ARGUMENTS"
---

# Agent sop-extractor

Ative o agente `sop-extractor` no fluxo atual usando `.claude/agents/sop-extractor.md` como fonte canônica.

## Contexto do agente

SOP extraction specialist. Extracts standard operating procedures
from content, interviews, and documentation.

## Ativação

1. Leia `.claude/agents/sop-extractor.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/sop-extractor.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
