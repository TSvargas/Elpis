---
description: "Conduz a criação de um workflow Orison — ativa o elpisArk para executar o workflow connections-criar-workflow"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/connections/criar-workflow.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Criar Workflow

Ativa o elpisArk como **condutor** do workflow de criação de workflow: elicitação do processo (incluindo a pergunta de distrito — ponto de entrada vs interno), ground-truth do Notion quando necessário, geração do DEFINE par (Clarity ≥ 12) e do workflow no molde, respeitando as costuras (`define_ref` correto, agentes flat, `define_sections` válidos).

> Use quando for criar um novo workflow Orison. A lógica vive no workflow e no agente condutor — este command apenas os conecta.

---

## Ativação

1. Leia `.claude/agents/elpisArk.md` em sua totalidade e ative o elpisArk como agente condutor.
2. Carregue `workflows/connections/criar-workflow.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/connections/define/DEFINE_criar-workflow.md`) existe e tem Clarity Score ≥ 12/15 — gate de entrada.
3. Siga os modos de execução e gates definidos no workflow (default: `interactive`). **Não reproduza a lógica do workflow aqui** — a fonte é o `.yaml`.

---

## Referências

- **Agente condutor:** `.claude/agents/elpisArk.md`
- **Workflow:** `workflows/connections/criar-workflow.yaml`
- **DEFINE:** `workflows/connections/define/DEFINE_criar-workflow.md`
- **Command gêmeo:** `/connections:criar-task` — cria as tasks que os steps do workflow referenciam
