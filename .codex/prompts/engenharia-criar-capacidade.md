---
description: "Conduz o workflow Orison criar-capacidade via agente condutor"
argument-hint: "$ARGUMENTS"
---

Generated from workflows/engenharia/criacao/criar-capacidade.yaml.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Criar capacidade

Conduza o workflow `criar-capacidade` com `arquiteto-de-ativos` como agente condutor quando ele estiver ativo no repo.

## Ativação

1. Resolva o condutor pelo workflow: use o primeiro `sequence[].agent` de orquestração; se ausente, peça ao operador qual agente conduz.
2. Carregue `workflows/engenharia/criacao/criar-capacidade.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `workflows/engenharia/criacao/define/criar-capacidade.md` existe e tem Clarity Score >= 12/15.
3. Preserve a fonte de verdade: a lógica vive no YAML/DEFINE/task referenciada, não neste prompt.
4. Quando um agente executor for necessário, leia `.claude/agents/{nome}.md` ou use `.codex/agents/{nome}.toml` ao spawnar subagente Codex.
5. Quando houver caminho `.codex` equivalente, use-o como espelho Codex; quando não houver, trate `.claude` como fonte legada canônica.
