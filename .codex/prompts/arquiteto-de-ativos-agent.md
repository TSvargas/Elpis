---
description: "Ativa o agente Orison arquiteto-de-ativos"
argument-hint: "$ARGUMENTS"
---

# Agent arquiteto-de-ativos

Ative o agente `arquiteto-de-ativos` no fluxo atual usando `.claude/agents/arquiteto-de-ativos.md` como fonte canônica.

## Contexto do agente

Cria, atualiza e deprecia os ativos de inteligência da Elpis (KBs, scripts, tasks, workflows, agentes e commands) aplicando artefatos/diretriz-de-criacao.md, inclusive ao promover material de outras filebases. Use quando surgir uma necessidade de trabalho recorrente, quando um ativo precisar mudar ou quando for preciso decidir se algo deve ser task, workflow, agente, KB ou script.

## Ativação

1. Leia `.claude/agents/arquiteto-de-ativos.md` antes de executar comportamento especializado do agente.
2. Se a intenção for delegação/subagent Codex, use `.codex/agents/arquiteto-de-ativos.toml` como configuração nativa do subagente.
3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.
4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.
5. Use os argumentos do operador como demanda específica:

```text
$ARGUMENTS
```
