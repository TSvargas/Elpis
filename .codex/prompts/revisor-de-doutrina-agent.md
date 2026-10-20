---
description: "Ativa o agente Orison revisor-de-doutrina"
argument-hint: "$ARGUMENTS"
---

# Agent revisor-de-doutrina

Ative o agente `revisor-de-doutrina` no fluxo atual usando `.claude/agents/revisor-de-doutrina.md` como fonte canônica.

## Contexto do agente

Testa afirmações, mecanismos e propostas da Orison contra a constituição do Gate A (DR-00.1): Simplicity Gate, Completeness Check e Structural Claim Gate. Use antes de criar camada, agente, integração externa ou mecanismo novo, antes de dar um mecanismo como completo e antes de levar uma afirmação arquitetural à canonização. Só lê e propõe veredito; não aprova.

## Ativação

1. Leia `.claude/agents/revisor-de-doutrina.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/revisor-de-doutrina.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
