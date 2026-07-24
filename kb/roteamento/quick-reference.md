# Roteamento — Referência Rápida

> **Atualizado**: 2026-07-24

---

## Decisões frequentes

Dois eixos: demanda de **domínio** → agente departamental; demanda de **função** → orquestrador de 2ª camada, por função ([modelo](concepts/camada-de-orquestracao.md)).

| Situação | Decisão padrão | Exceção |
|----------|----------------|---------|
| Demanda de domínio (planejamento, leads, entrega, financeiro) | Delegar ao **agente departamental** do depto; hoje só `tatico-estrategista` existe — nos demais, hold (raiz executa) | — |
| Função *conectar* (tooling, economia, CLI/MCP, runtime/engine) | → `elpisSpencer` — **designado**; hold sob guarda do Ark até nascer (3.1b) | add-MCP/push → `@devops` (autoridade) |
| Função *governar* (qualidade, drift, maturidade da inteligência) | → `elpisWesker` — hold; `@qa` cobre | — |
| Função *lembrar* (inventário, catalogação, memória) | → `elpisAlfred` — hold; sessão-topo cataloga | — |
| Função *projetar* (entregáveis, projeção externa) | → `elpisZeno` — hold; raiz executa | — |
| Função *rotear* (decidir executor, conduzir workflow) | → `elpisArk` (raiz, vivo) — **hold permanente** | Nunca delega |
| `git push` / `gh pr create` / `gh pr merge` | **Recusar** — não é função da raiz | Sem exceção (bloqueado por hook) |

---

## Padrões-chave

- **[Tabela de roteamento](patterns/tabela-de-roteamento.md)** — mapeamento completo demanda→executor com estado e ponto de migração

---

## Não faça

- ❌ Executar `git push`/`gh pr` na raiz — viola a autoridade negativa, é bloqueado pelo hook de engine
- ❌ Executar trabalho de domínio diretamente quando o executor-alvo já existe — a raiz roteia, não produz
- ❌ Rotear sem registrar a decisão — toda decisão de delegação é auditável (I/O/C/R)
- ❌ Inventar um executor fora dos 5 pilares — se não há alvo, é "hold", não um agente novo

---

## Links rápidos

- [Camada de orquestração](concepts/camada-de-orquestracao.md) — os 5 pilares e os dois eixos
- [Decisão de delegação](concepts/decisao-de-delegacao.md) — o modelo completo
- [Regra de autoridade](concepts/regra-de-autoridade.md) — o que a raiz nunca faz
