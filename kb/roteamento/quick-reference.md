# Roteamento — Referência Rápida

> **Atualizado**: 2026-06-14

---

## Decisões frequentes

| Situação | Decisão padrão | Exceção |
|----------|----------------|---------|
| Demanda de planejamento/estratégia (tático) | Delegar → `elpisZeno` (hold: raiz executa) | — |
| Demanda de geração/conversão de lead (aquisição) | Delegar → `elpisWesker` (hold: raiz executa) | — |
| Demanda de entrega a cliente / solução interna (projetos) | Delegar → `elpisSpencer` (hold: raiz executa) | — |
| Demanda contábil/financeira (controladoria) | Delegar → `elpisAlfred` (hold: raiz executa) | — |
| Orquestração pura (rotear, decidir executor, conduzir workflow) | **Hold permanente** — a raiz executa | Nunca delega |
| `git push` / `gh pr create` / `gh pr merge` | **Recusar** — não é função da raiz | Sem exceção (bloqueado por hook) |
| Execução de domínio (implementar, escrever copy, fechar contrato) | Delegar — nunca executar na raiz | Hold só até a 2ª camada existir |

---

## Padrões-chave

- **[Tabela de roteamento](patterns/tabela-de-roteamento.md)** — mapeamento completo demanda→executor com estado e ponto de migração

---

## Não faça

- ❌ Executar `git push`/`gh pr` na raiz — viola a autoridade negativa, é bloqueado pelo hook de engine
- ❌ Executar trabalho de domínio diretamente quando o executor-alvo já existe — a raiz roteia, não produz
- ❌ Rotear sem registrar a decisão — toda decisão de delegação é auditável (I/O/C/R)
- ❌ Inventar um executor fora dos 4 da 2ª camada — se não há alvo, é "hold", não um agente novo

---

## Links rápidos

- [Decisão de delegação](concepts/decisao-de-delegacao.md) — o modelo completo
- [Regra de autoridade](concepts/regra-de-autoridade.md) — o que a raiz nunca faz
