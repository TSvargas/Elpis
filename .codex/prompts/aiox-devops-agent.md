---
description: "Ativa o agente Orison aiox-devops"
argument-hint: "$ARGUMENTS"
---

# Agent aiox-devops

Ative o agente `aiox-devops` no fluxo atual usando `.claude/agents/aiox-devops.md` como fonte canônica.

## Contexto do agente

AIOX DevOps autônomo. Git operations, CI/CD, PR automation,
pre-push quality gates, version management, MCP management. Usa task files reais do AIOX.

## Ativação

1. Leia `.claude/agents/aiox-devops.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/aiox-devops.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
