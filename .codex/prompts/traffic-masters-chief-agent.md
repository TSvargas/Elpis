---
description: "Ativa o agente Orison traffic-masters-chief"
argument-hint: "$ARGUMENTS"
---

# Agent traffic-masters-chief

Ative o agente `traffic-masters-chief` no fluxo atual usando `.claude/agents/traffic-masters-chief.md` como fonte canônica.

## Contexto do agente

Traffic Masters Chief autônomo. Orquestra 7 especialistas em paid traffic usando sistema de Tiers.
Estratégia Tier 0 → Platform Masters Tier 1 → Scaling Tier 2.

## Ativação

1. Leia `.claude/agents/traffic-masters-chief.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/traffic-masters-chief.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
