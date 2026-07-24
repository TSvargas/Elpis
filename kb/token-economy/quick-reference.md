# Token Economy — Referência Rápida

> **Atualizado**: 2026-07-24

---

## Decisão operacional

| Situação | Decisão padrão | Exceção |
|----------|----------------|---------|
| Output de terminal grande | Usar RTK | Se precisar saída bruta, usar `rtk proxy` |
| Fonte local resolve | CLI/local primeiro | Se a fonte externa for obrigatória |
| MCP/Notion necessário | Chamada dirigida por ID | Nunca busca aberta sem justificativa |
| Proposta de hook | Não fazer agora | Só com rodada dedicada e rollback claro |
| Novo ativo economy | Começar por KB/task | Command só se virar rotina |

---

## Superfícies e decisão v2

| Superfície | Decisão | Nota |
|------------|---------|------|
| `terminal` | adiar | RTK já cobre o bastante por ora |
| `context` | adiar | Synapse é engine; Elpis reaproveita conceito |
| `mcp_tool_call` | implementar agora | Governar por política e output contract |
| `model_routing` | não fazer | Exemplo isolado em `squad-chief` |
| `cache_snapshot` | adiar | Leitura e snapshot transitório para delta; sem persistência |
| `telemetry` | adiar | Métricas ainda imaturas |
| `documentation` | implementar agora | KB existe; lacuna atual é maturação e operacionalização |
| `hooks` | não fazer | Hooks Codex existem; hook RTK automático exige rodada dedicada |
| `scripts` | adiar | Auditor read-only futuro |
| `commands` | implementar agora | Status operacional; command criado e testado |
| `workflows` | implementar agora | Status operacional; workflow criado e testado |
| `agents` | adiar | `elpisSpencer` agendado; criável só após corrigir o `criar-agente` (3.1b) |
| `kbs` | implementar agora | `kb/token-economy/` v2 |

---

## Permitido agora

- Manter e consultar esta KB.
- Classificar novas propostas por superfície.
- Usar RTK em comandos de terminal.
- Preferir leitura local/CLI quando suficiente.
- Exigir evidência por path/linha em outputs longos.

## Economia de implementação (`factory`)

Antes de adicionar ou remover estrutura:

1. Confirme necessidade.
2. Procure reuse.
3. Prefira superfície nativa ou dependência existente.
4. Mantenha vocabulário canônico.
5. Exija substituição concreta e equivalência funcional.
6. Calcule o saldo líquido de complexidade.
7. Preserve contratos, gates, evidência, paridade, ownership e handoff.
8. Não force redução quando o ativo já estiver enxuto.

Menor diff não supera contrato. Superfície derivada não é duplicação por padrão.
Configuração declarativa não é código morto por padrão. Para `product` ou
`projection`, exigir benchmark próprio antes de aplicar esta política.

## Proibido sem rodada dedicada

- Alterar `.aiox-core/`.
- Alterar `.codex/hooks.json`.
- Criar hook, script, command, workflow, task ou agente.
- Tratar RTK como solução para MCP/tool calls.
- Criar `elpisSpencer` **antes** de corrigir o `criar-agente` (gate técnico 3.1b) — o nascimento é rodada dedicada (3.2), não avulso.

---

## Próximos ativos planejados

| Ordem | Ativo | Status |
|-------|-------|--------|
| 1 | `tasks/connections/auditar-economia-tokens.md` | criada, interna, read-only |
| 2 | `workflows/connections/auditar-token-economy.yaml` | criado, público, read-only |
| 3 | `.codex/tools/audit-token-economy.cjs` | futuro, read-only |
| 4 | `connections:auditar-token-economy` | criado, público, aponta para workflow |

## Links rápidos

- [surfaces](concepts/surfaces.md)
- [rtk](concepts/rtk.md)
- [mcp-tool-call-economy](concepts/mcp-tool-call-economy.md)
- [cli-first](patterns/cli-first.md)
- [output-contracts](patterns/output-contracts.md)
- [decision-matrix](patterns/decision-matrix.md)
