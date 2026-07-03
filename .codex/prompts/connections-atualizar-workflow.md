---
description: "Conduz o workflow Orison connections-atualizar-workflow via agente condutor"
argument-hint: "$ARGUMENTS"
---

Generated from workflows/connections/atualizar-workflow.yaml.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# connections-atualizar-workflow

Conduza o workflow `connections-atualizar-workflow` com `elpisArk` como agente condutor quando ele estiver ativo no repo.

## Ativação

1. Resolva o condutor pelo workflow: use o primeiro `sequence[].agent` de orquestração; se ausente, use `elpisArk` para `connections`/`x` ou roteie via `elpisArk` até o orquestrador departamental existir.
2. Carregue `workflows/connections/atualizar-workflow.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `workflows/connections/define/DEFINE_atualizar-workflow.md` existe e tem Clarity Score >= 12/15.
3. Preserve a fonte de verdade: a lógica vive no YAML/DEFINE/task referenciada, não neste prompt.
4. Quando um agente executor for necessário, leia `.claude/agents/{nome}.md` ou use `.codex/agents/{nome}.toml` ao spawnar subagente Codex.
5. Quando houver caminho `.codex` equivalente, use-o como espelho Codex; quando não houver, trate `.claude` como fonte legada canônica.
