---
description: "Avalia a estrategia tecnica de uma Connection — ativa o elpisArk para executar o workflow connections-criar-connection"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/connections/criar-connection.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Criar Connection

Ativa o elpisArk como **condutor** do workflow publico de criacao de Connection:
avalia e seleciona a melhor estrategia tecnica, seguindo CLI-first e MCP apenas
como fallback justificado. A v1 produz decisao, evidencia e handoff explicito.

> Use quando uma nova Connection precisar ser planejada antes de implementacao.
> A v1 nao instala, nao configura, nao autentica e nao cria a integracao.
> O owner futuro desta capacidade e `elpisSpencer`.

---

## Ativação

1. Leia `.claude/agents/elpisArk.md` em sua totalidade e ative o elpisArk como agente condutor.
2. Carregue `workflows/connections/criar-connection.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/connections/define/DEFINE_criar-connection.md`) existe e tem Clarity Score ≥ 12/15 — gate de entrada.
3. Siga os modos de execução e gates definidos no workflow. **Não reproduza a lógica do workflow ou da task aqui** — a fonte é o `.yaml`, o DEFINE e a task interna.

---

## Referências

- **Agente condutor:** `.claude/agents/elpisArk.md`
- **Workflow:** `workflows/connections/criar-connection.yaml`
- **DEFINE:** `workflows/connections/define/DEFINE_criar-connection.md`
- **Task interna:** `tasks/connections/avaliar-connection.md`
- **KB primária:** `kb/token-economy/`
