# Context Budget

> **Propósito**: Separar a política Elpis de economia de contexto da engine Synapse.
> **Confiança**: 0.85
> **Validado em**: 2026-07-08

---

## Visão geral

Context budget é a disciplina de manter o contexto útil, pequeno e priorizado. Na Elpis, isso é política de uso e desenho de artefatos. Na engine, Synapse já possui mecanismo próprio de brackets e truncation.

---

## Relação com Synapse

| Ponto | Evidência |
|-------|-----------|
| Synapse calcula brackets de contexto | `.codex/skills/synapse/references/layers.md:107-116` |
| Formatter aplica token budgets | `.codex/skills/synapse/references/brackets.md:79-100` |
| Orison não deve mexer na engine | `ARCHITECTURE.md:36-42` |

---

## O que reaproveitar conceitualmente

- Prioridade explícita de contexto.
- Orçamento por situação.
- Truncation previsível.
- Separação entre regra constitucional e conteúdo auxiliar.
- Saída pequena e orientada por evidence.

---

## O que não mexer

| Item | Motivo |
|------|--------|
| `.aiox-core/core/synapse/*` | Engine intocável |
| `.codex/hooks.json` | Hook não autorizado nesta rodada |
| `.claude/hooks/*` | Código de engine/hook |
| Brackets Synapse | Mecanismo já existente, não política Connections |

---

## Política Elpis futura

1. KBs continuam on-demand: consultar `_index.yaml` antes de abrir arquivos.
2. Workflows carregam DEFINE completo; tasks carregam apenas critérios de aceite.
3. Outputs devem citar evidência mínima em vez de copiar blocos longos.
4. MCP calls devem retornar o mínimo necessário para a decisão.
5. Auditoria futura mede superfícies, não só tokens brutos.

---

## Errado vs correto

**Errado:**

```text
Duplicar Synapse em uma camada Connections paralela.
```

**Correto:**

```text
Usar Synapse como referência conceitual e manter a política Elpis em KB/tasks/workflows.
```

## Relacionados

- [Superfícies](surfaces.md)
- [Output contracts](../patterns/output-contracts.md)
- [Decision matrix](../patterns/decision-matrix.md)
