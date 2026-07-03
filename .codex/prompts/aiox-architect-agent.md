---
description: "Ativa o agente Orison aiox-architect"
argument-hint: "$ARGUMENTS"
---

# Agent aiox-architect

Ative o agente `aiox-architect` no fluxo atual usando `.claude/agents/aiox-architect.md` como fonte canônica.

## Contexto do agente

AIOX Architect autônomo. Análise de impacto, design de arquitetura,
validação de PRD, research. Usa task files reais do AIOX.

## Ativação

1. Leia `.claude/agents/aiox-architect.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/aiox-architect.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
