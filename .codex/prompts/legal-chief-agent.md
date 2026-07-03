---
description: "Ativa o agente Orison legal-chief"
argument-hint: "$ARGUMENTS"
---

# Agent legal-chief

Ative o agente `legal-chief` no fluxo atual usando `.claude/agents/legal-chief.md` como fonte canônica.

## Contexto do agente

Legal Chief autônomo. Orquestra especialistas jurídicos usando sistema de Tiers.
Diagnóstico Tier 0 → Frameworks Globais Tier 1 → Especialistas BR Tier 2 → Tools de validação.

## Ativação

1. Leia `.claude/agents/legal-chief.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/legal-chief.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
