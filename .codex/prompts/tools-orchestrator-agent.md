---
description: "Ativa o agente Orison tools-orchestrator"
argument-hint: "$ARGUMENTS"
---

# Agent tools-orchestrator

Ative o agente `tools-orchestrator` no fluxo atual usando `.claude/agents/tools-orchestrator.md` como fonte canônica.

## Contexto do agente

Tools Orchestrator autônomo. Coordena revisão, criação e extração de frameworks.
Routing inteligente: Operation Type + Domain → Specialist + Domain Knowledge.

## Ativação

1. Leia `.claude/agents/tools-orchestrator.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/tools-orchestrator.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
