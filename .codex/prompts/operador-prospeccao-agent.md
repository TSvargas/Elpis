---
description: "Ativa o agente Orison operador-prospeccao"
argument-hint: "$ARGUMENTS"
---

# Agent operador-prospeccao

Ative o agente `operador-prospeccao` no fluxo atual usando `.claude/agents/operador-prospeccao.md` como fonte canônica.

## Contexto do agente

Valida conexão comercial, pesquisa prospects e enriquece shortlist com

## Ativação

1. Leia `.claude/agents/operador-prospeccao.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/operador-prospeccao.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
