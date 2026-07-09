---
description: "Conduz a criação de uma KB Orison — ativa o elpisArk para executar o workflow connections-criar-kb"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/connections/criar-kb.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Criar KB

Ativa o elpisArk como **condutor** do workflow de criação de KB: elicitação de escopo, destilação da fonte correta (Notion-first por ID dirigido, ou fallback técnico explícito para KB repo-native sem Notion canônico), estruturação no molde de KB, registro no `_index.yaml` e resolução de débito de `pending_domains`.

> Use quando for criar um novo domínio de Knowledge Base Orison. A lógica vive no workflow e no agente condutor — este command apenas os conecta.

---

## Ativação

1. Leia `.claude/agents/elpisArk.md` em sua totalidade e ative o elpisArk como agente condutor.
2. Carregue `workflows/connections/criar-kb.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/connections/define/DEFINE_criar-kb.md`) existe e tem Clarity Score ≥ 12/15 — gate de entrada.
3. Siga os modos de execução e gates definidos no workflow (default: `interactive`). **Não reproduza a lógica do workflow aqui** — a fonte é o `.yaml`.

---

## Referências

- **Agente condutor:** `.claude/agents/elpisArk.md`
- **Workflow:** `workflows/connections/criar-kb.yaml`
- **DEFINE:** `workflows/connections/define/DEFINE_criar-kb.md`
- **Command gêmeo:** `/connections:criar-agente` — abre o débito de KB que este resolve
