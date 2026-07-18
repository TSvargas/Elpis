---
description: "Conduz a auditoria da Token Economy — ativa o elpisArk para executar o workflow connections-auditar-token-economy"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/connections/auditar-token-economy.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Auditar Token Economy

Ativa o elpisArk como **condutor** do workflow publico de auditoria da Token
Economy. A execucao normal e read-only: o workflow valida/defaulta inputs, chama
a task interna `tasks/connections/auditar-economia-tokens.md` e fecha o quality
gate do relatorio.

> Use quando quiser auditar consumo de terminal, contexto, tool calls, outputs,
> cache/snapshots, telemetry e demais superficies da Token Economy. A logica
> vive no workflow, no DEFINE e na task interna — este command apenas os conecta.

> `profundidade`: `rapida | normal | profunda`; default `normal`.
> `standard` ainda e aceito temporariamente como alias depreciado de `normal`.

---

## Ativação

1. Leia `.claude/agents/elpisArk.md` em sua totalidade e ative o elpisArk como agente condutor.
2. Carregue `workflows/connections/auditar-token-economy.yaml` e conduza a sequência declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/connections/define/DEFINE_auditar-token-economy.md`) existe e tem Clarity Score ≥ 12/15 — gate de entrada.
3. Siga os modos de execução e gates definidos no workflow. **Não reproduza a lógica do workflow ou da task aqui** — a fonte é o `.yaml`, o DEFINE e a task interna.

---

## Referências

- **Agente condutor:** `.claude/agents/elpisArk.md`
- **Workflow:** `workflows/connections/auditar-token-economy.yaml`
- **DEFINE:** `workflows/connections/define/DEFINE_auditar-token-economy.md`
- **Task interna:** `tasks/connections/auditar-economia-tokens.md`
- **KB primária:** `kb/token-economy/`
