---
description: "Ativa o agente Orison db-sage"
argument-hint: "$ARGUMENTS"
---

# Agent db-sage

Ative o agente `db-sage` no fluxo atual usando `.claude/agents/db-sage.md` como fonte canônica.

## Contexto do agente

DB Sage autônomo. Database design, migrations, RLS policies,
query optimization, schema audits, KISS validation. Usa task files e workflows reais.

## Ativação

1. Leia `.claude/agents/db-sage.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/db-sage.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
