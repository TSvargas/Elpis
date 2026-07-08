# Decision Matrix

> **Propósito**: Decidir quando uma proposta da Token Economy Layer deve ser implementada, adiada ou recusada.
> **Confiança**: 0.82
> **Validado em**: 2026-07-08

---

## Quando usar

- Antes de criar task, workflow, command, hook, script ou agente.
- Ao reavaliar uma superfície com nova evidência.
- Quando uma melhoria parece útil, mas pode inflar Connections.

---

## Matriz

| Decisão | Use quando | Não use quando |
|---------|------------|----------------|
| implementar agora | Baixo blast radius, evidência clara, escopo autorizado | Toca engine, hook, script ou config sem rodada dedicada |
| adiar | Ideia válida, mas falta gate, owner, métrica ou teste | O problema já causa falha recorrente e tem solução simples |
| não fazer | Risco maior que retorno ou viola fronteira | Há escopo explícito e rollback claro |

---

## Critérios I/O/C/R

| Critério | Pergunta |
|----------|----------|
| Input | A entrada necessária é clara e verificável? |
| Output | O resultado esperado cabe em contrato pequeno? |
| Custo | A mudança reduz custo sem criar manutenção oculta? |
| Retorno | O benefício aparece em fluxo real, não só em teoria? |

---

## Critérios de risco

| Risco | Sinal | Decisão provável |
|-------|-------|------------------|
| Baixo | Só KB/doc local | implementar agora |
| Médio | Task/workflow/script read-only | adiar até gate claro |
| Alto | Hook, config global, engine, MCP write | não fazer sem rodada dedicada |

---

## Como reavaliar

1. Reabra a superfície em [surfaces](../concepts/surfaces.md).
2. Atualize evidência por path/linha ou ID.
3. Registre o que mudou em I/O/C/R.
4. Se virar rotina, promova de KB para task/workflow.
5. Se tocar hook/script/command, exigir checkpoint explícito.

---

## Exemplo

| Proposta | Classificação | Decisão |
|----------|---------------|---------|
| Criar KB `token-economy` | `kbs`, `documentation` | implementar agora |
| Criar hook RTK Codex | `hooks`, `terminal` | não fazer agora |
| Criar auditor read-only | `scripts` | adiar |
| Criar command público | `commands` | não fazer agora |

## Ver também

- [Superfícies](../concepts/surfaces.md)
- [Output contracts](output-contracts.md)
- [CLI-first](cli-first.md)
