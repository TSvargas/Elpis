---
description: "Conduz a criação de um agente Orison — ativa o elpisArk para executar o workflow connections-criar-agente"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/connections/criar-agente.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Criar Agente

Ativa o elpisArk como **condutor** do workflow de criação de agente: elicitação de escopo, ground-truth do Notion, geração no molde de agente e registro do débito de KB.

> Use quando for criar um novo agente Orison. A lógica vive no workflow e no agente condutor — este command apenas os conecta.

---

## Ativação

1. Leia `.claude/agents/elpisArk.md` em sua totalidade e ative o elpisArk como agente condutor.
2. Carregue `workflows/connections/criar-agente.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/connections/define/DEFINE_criar-agente.md`) existe e tem Clarity Score ≥ 12/15 — gate de entrada.
3. Siga os modos de execução e gates definidos no workflow (default: `interactive`). **Não reproduza a lógica do workflow aqui** — a fonte é o `.yaml`.

---

## Referências

- **Agente condutor:** `.claude/agents/elpisArk.md`
- **Workflow:** `workflows/connections/criar-agente.yaml`
- **DEFINE:** `workflows/connections/define/DEFINE_criar-agente.md`
- **Command gêmeo:** `/connections:criar-kb` — fecha o ciclo agente↔KB
