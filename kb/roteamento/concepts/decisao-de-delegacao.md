# Decisão de Delegação

> **Propósito**: Define como a raiz decide entre delegar, segurar ("hold") ou usar um executor temporário para cada demanda recebida.
> **Confiança**: 0.80 — derivado da anatomia do aiox-master e das Regras de Decisão Orison; ainda não testado em produção
> **Validado em**: 2026-06-14

---

## Visão geral

O orquestrador-raiz não produz trabalho de domínio — ele **roteia e governa**. Para toda demanda, decide quem executa. A decisão tem três saídas possíveis: **delegar** (para a 2ª camada), **hold** (a raiz executa porque o alvo ainda não existe) ou **executor temporário** (um agente AIOX cobre a lacuna). Confundir roteamento com execução é o erro-raiz que esta KB existe para evitar.

---

## O conceito

A decisão segue a ordem: **classificar a demanda → identificar o executor-alvo → checar se o alvo existe → escolher a saída.**

| Passo | Pergunta | Resultado |
|-------|----------|-----------|
| 1. Classificar | A demanda é orquestração pura ou trabalho de domínio? | Orquestração → raiz executa (hold permanente). Domínio → segue para o passo 2. |
| 2. Mapear | Qual departamento/papel da 2ª camada é dono? | Aponta para `elpisZeno/Wesker/Spencer/Alfred` via [tabela de roteamento](../patterns/tabela-de-roteamento.md). |
| 3. Existência | O executor-alvo já existe? | Sim → delega. Não → passo 4. |
| 4. Lacuna | Há agente AIOX que cobre temporariamente? | Sim → executor temporário (marca migração). Não → hold (raiz executa). |

**Orquestração pura** (hold permanente, nunca delega): rotear demanda, decidir executor, conduzir workflow, registrar decisão, governar autoridade.

**Trabalho de domínio** (sempre delegável): implementar, qualificar lead, escrever copy, fechar contrato, conciliar financeiro. A raiz só segura isso enquanto a 2ª camada não existe.

Aplicar as Regras de Decisão Orison antes de rotear: **Simplicidade** (caminho mais direto até o executor), **Pareto** (não rotear o que não é alavanca), **I/O/C/R** (a decisão de delegação tem Input, Output, Custo e Retorno claros), **Decomposição** (demanda composta → subtarefas, cada uma roteada).

---

## Referência rápida

| Entrada / Condição | Saída / Resultado | Observação |
|--------------------|-------------------|------------|
| Demanda de orquestração | Hold permanente — raiz executa | Nunca delega |
| Demanda de domínio, alvo existe | Delega para a 2ª camada | — |
| Demanda de domínio, alvo não existe, há AIOX | Executor temporário | Registrar ponto de migração |
| Demanda de domínio, alvo não existe, sem AIOX | Hold — raiz executa por ora | Marcar como dívida da 2ª camada |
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
Raiz: classifica como domínio (aquisição) → alvo elpisWesker → não existe →
      há executor temporário? sim/não → delega ou hold, e registra a decisão.
→ A raiz roteou. A execução é de outro corpo (ou hold explícito, auditável).
```

---

## Relacionados

- [Regra de autoridade](regra-de-autoridade.md)
- [Tabela de roteamento](../patterns/tabela-de-roteamento.md)
