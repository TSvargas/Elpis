# Cadeia causal de valor

> **Propósito**: como ligar a decisão ou ação do loop ao dinheiro e calcular o
> valor do problema com faixa e procedência, sem passar estimativa por baseline
> ou outcome.
>
> **Confiança**: 0.70
>
> **Fonte**: cartão 1A e pedido do Nobel de 25-11-2026; MAP-GA-01-B,
> MC-GC-07-02, MC-GC-07-05, PG-GC-07-01, PG-GC-07-03, DC-GC-07-005,
> DC-GC-07-023, F-GA-04-26, PG-GA-04-07, DC-GA-089 e DC-GC-10-007. Método local,
> ensaiado só com números fictícios.
>
> **Validado em**: 25-11-2026

---

## Visão geral

A conta raramente calcula a perda do seu problema. A cadeia causal o torna
explícito e o conta com a mesma fórmula da pesquisa ao resultado. Isso ajuda a
selecionar Problem × Account (MAP-GA-01-B), sustentar a consequência econômica
(PG-GC-07-01) e propor sem prometer (MC-GC-07-05).

---

## O conceito

### Da decisão ao dinheiro

```text
decisão ou ação → evento observável (sintoma)
  → consequência operacional → consequência financeira
```

A decisão do começo da cadeia é o First Loop candidato. O valor de cada linha é
um produto de fatores não negativos, na forma canônica:

```text
volume × incidência × impacto
```

- **Faixa:** base no provável; mínimo e máximo no produto dos extremos, exato
  para produto de fatores não negativos.
- **Sensibilidade:** oscilação de cada fator do mínimo ao máximo, com os demais
  no provável. A maior é a primeira pergunta do follow-up e a primeira medição
  da baseline.

### Procedência e rótulo

Da mais fraca à mais forte: `assumida`, `referencia` (setorial, com fonte),
`declarada` (a conta disse, mesmo lendo de relatório) e `medida` (depois do
acesso, com janela). Antes do contrato e do caixa, o máximo é `declarada`
(DC-GC-07-005). Número sugerido pela Orison e só confirmado pela conta mantém a
procedência de origem. A linha herda a procedência mais fraca dos fatores.

### Classes que não se somam

| Classe  | O que é                                    | Papel                 |
| ------- | ------------------------------------------ | --------------------- |
| `perda` | perda corrente e recorrente                | é o valor do problema |
| `horas` | horas valoradas de retrabalho; não é caixa | fica separada         |

Os subtotais são por classe e supõem cadeias sem custo em comum.

### Benefício é projeção

O valor do problema é a perda corrente. A parte evitável só aparece como
benefício, com a redução declarada por linha, e é sempre PROJEÇÃO, como a
anualização. Estimativa não é baseline (F-GA-04-26) nem outcome (DC-GA-089).

---

## Referência rápida

| Momento             | O que permite alegar                           |
| ------------------- | ---------------------------------------------- |
| Pré-reunião         | Hipóteses por CNAE e perguntas, sem reais      |
| Pós-reunião         | Estimativa declarada, com faixa e rótulo       |
| Proposta e contrato | Critério de sucesso: a métrica, não os reais   |
| Checkpoint          | Baseline medida e calibração (DC-GC-07-023)    |
| Resultado           | Variação, efeito da métrica, restante e limiar |

### Efeito da métrica no resultado

| Parte             | Como se calcula                                       |
| ----------------- | ----------------------------------------------------- |
| Variação total    | valor do resultado menos valor da baseline            |
| efeito da métrica | métrica no resultado, demais fatores na baseline      |
| Restante          | variação total menos o efeito da métrica              |
| Limiar            | comparação numérica; o veredito é da `testar-outcome` |

Assim, queda de volume não vira melhora. O claim econômico usa o efeito da
métrica, nunca só a variação total. O threshold se fixa no checkpoint e o First
Loop Contract é o registro canônico dele (PG-GC-07-03). O resultado só é outcome
pela `testar-outcome` (PG-GA-04-07), com a validação do cliente (DC-GC-10-007).
O snapshot congela métrica, linhas e fatores, e a reconciliação recusa
definições diferentes.

### Revelar problema desconhecido

Três caminhos, sempre como hipótese até a conta confirmar:

1. o catálogo por CNAE e área traz cadeias que a conta não citou;
2. a busca por sintoma leva do relato às cadeias que o produzem;
3. a decomposição mostra fatores que a conta não somava.

O cliente nomeia e valida o seu problema (MC-GC-07-02).

### Catálogo e como cresce

Em `../references/cadeias-causais.yaml`, cinco cadeias semente com origem e
confiança abaixo de 0.70: geram hipótese e pergunta, não decisão. Cresce por
pesquisa com fonte e por calibração de campo, via Field Learning Record e
`testar-promocao`. Regra de um cliente só vira geral com segunda ocorrência ou
decisão do Nobel.

### Limites

Preço e captura ficam fora, com a DR-12, conversão futura. O valor também não é
threshold nem validação. A saída é evidência, não critério novo de veto nem
score.

---

## Errado vs correto

**Errado:**

```text
"Vocês perdem R$ 40.000 por mês." (só o máximo, de número do setor)
```

**Correto:**

```text
"Estimativa declarada em DD-MM-AAAA: base R$ X por mês, entre R$ A e R$ B.
A baseline será medida no checkpoint."
```

---

## Relacionados

- [Referência rápida](../quick-reference.md) — rótulos, momentos e comandos
- `kb/campo/implantacao/concepts/outcome.md` — baseline e Outcome Gate
- `kb/comercial/venda/concepts/paid-first.md` — checkpoint e contrato
