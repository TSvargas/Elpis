# Decisão de Delegação

> **Propósito**: Define como a raiz decide entre delegar, segurar ("hold") ou usar um executor temporário para cada demanda recebida.
> **Confiança**: 0.80 — derivado da anatomia do aiox-master e das Regras de Decisão Orison; mapeamento alinhado à doutrina ratificada dos 5 pilares; ainda não testado em produção
> **Validado em**: 2026-07-24

---

## Visão geral

O orquestrador-raiz não produz trabalho de domínio — ele **roteia e governa**. Para toda demanda, decide quem executa. A decisão tem três saídas possíveis: **delegar** (ao agente departamental ou ao orquestrador de pilar), **hold** (a raiz executa porque o alvo ainda não existe) ou **executor temporário** (um agente AIOX cobre a lacuna). Confundir roteamento com execução é o erro-raiz que esta KB existe para evitar.

---

## O conceito

A decisão segue a ordem: **classificar a demanda → identificar o executor-alvo → checar se o alvo existe → escolher a saída.**

| Passo | Pergunta | Resultado |
|-------|----------|-----------|
| 1. Classificar | A demanda é de **domínio** (entregável) ou de **função de orquestração** (rotear/conectar/governar/lembrar/projetar)? | Domínio → agente departamental (Execução), passo 3. Função → orquestrador de 2ª camada, passo 2. |
| 2. Mapear | Qual **função** é dona? | `rotear`→`elpisArk` · `conectar`→`elpisSpencer` · `governar`→`elpisWesker` · `lembrar`→`elpisAlfred` · `projetar`→`elpisZeno` — por função, não por departamento, via [tabela de roteamento](../patterns/tabela-de-roteamento.md). |
| 3. Existência | O executor-alvo já existe em disco? | Sim → delega. Não → passo 4. |
| 4. Lacuna | Há agente AIOX que cobre temporariamente? | Sim → executor temporário (marca migração). Não → hold (raiz executa). |

**Orquestração pura** (hold permanente, nunca delega): rotear demanda, decidir executor, conduzir workflow, registrar decisão, governar autoridade.

**Trabalho de domínio** (sempre delegável): implementar, qualificar lead, escrever copy, fechar contrato, conciliar financeiro. A raiz só segura isso enquanto a 2ª camada não existe.

Aplicar as Regras de Decisão Orison antes de rotear: **Simplicidade** (caminho mais direto até o executor), **Pareto** (não rotear o que não é alavanca), **I/O/C/R** (a decisão de delegação tem Input, Output, Custo e Retorno claros), **Decomposição** (demanda composta → subtarefas, cada uma roteada).

---

## Referência rápida

| Entrada / Condição | Saída / Resultado | Observação |
|--------------------|-------------------|------------|
| Função *rotear* (a própria raiz) | Hold permanente — raiz executa | Nunca delega |
| Função conectar/governar/lembrar/projetar, pilar vivo | Delega ao orquestrador do pilar | — |
| Demanda de domínio, agente departamental vivo | Delega ao agente departamental (Execução) | — |
| Alvo não existe, há AIOX temporário | Executor temporário | Registrar ponto de migração |
| Alvo não existe, sem AIOX | Hold — raiz executa por ora | Marcar dívida (do pilar ou do agente departamental) |
| Operação de autoridade negativa | Recusar | Ver [regra de autoridade](regra-de-autoridade.md) |

---

## Errado vs correto

**Errado:**

```
Demanda: "Qualifica esse lead da fila."
Raiz: qualifica o lead diretamente e entrega o resultado.
→ A raiz produziu trabalho de domínio. Misturou roteamento com execução.
```

**Correto:**

```
Demanda: "Qualifica esse lead da fila."
Raiz: classifica como domínio (aquisição) → alvo = agente departamental de
      aquisição (a criar) → não existe → há executor temporário? sim/não →
      delega ou hold, e registra a decisão.
→ A raiz roteou. A execução é de outro corpo (ou hold explícito, auditável).
```

---

## Relacionados

- [Regra de autoridade](regra-de-autoridade.md)
- [Tabela de roteamento](../patterns/tabela-de-roteamento.md)
