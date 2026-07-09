---
description: "Conduz a criação de uma task Orison — ativa o elpisArk para executar o workflow connections-criar-task"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/connections/criar-task.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Criar Task

Ativa o elpisArk como **condutor** do workflow de criação de task: elicitação de requisitos (incluindo a pergunta de distrito — ponto de entrada vs interna), fonte Notion-first quando necessária ou fonte local-KB/técnica como exceção controlada, validação contra o molde de task e geração de `tasks/{depto}/{verbo-objeto}.md`.

> Use quando for criar uma nova task Orison. A lógica vive no workflow e no agente condutor — este command apenas os conecta.

---

## Ativação

1. Leia `.claude/agents/elpisArk.md` em sua totalidade e ative o elpisArk como agente condutor.
2. Carregue `workflows/connections/criar-task.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/connections/define/DEFINE_criar-task.md`) existe e tem Clarity Score ≥ 12/15 — gate de entrada.
3. Siga os modos de execução e gates definidos no workflow (default: `interactive`). **Não reproduza a lógica do workflow aqui** — a fonte é o `.yaml`.

---

## Referências

- **Agente condutor:** `.claude/agents/elpisArk.md`
- **Workflow:** `workflows/connections/criar-task.yaml`
- **DEFINE:** `workflows/connections/define/DEFINE_criar-task.md`
- **Command gêmeo:** `/connections:criar-workflow` — encadeia tasks em um processo orquestrado
