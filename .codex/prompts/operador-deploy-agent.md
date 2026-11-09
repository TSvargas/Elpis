---
description: "Ativa o agente Orison operador-deploy"
argument-hint: "$ARGUMENTS"
---

# Agent operador-deploy

Ative o agente `operador-deploy` no fluxo atual usando `.claude/agents/operador-deploy.md` como fonte canônica.

## Contexto do agente

Valida conexão e alvo de deployment, publica previews e diagnostica entregas técnicas. Use para deploy de uma aplicação Orison por adaptador autorizado, inicialmente Vercel ou Netlify; não para adoption ou outcome no cliente.

## Ativação

1. Leia `.claude/agents/operador-deploy.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/operador-deploy.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
