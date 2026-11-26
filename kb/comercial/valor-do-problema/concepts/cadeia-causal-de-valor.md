# Cadeia causal de valor

> **Propósito**: como ligar a decisão ou ação do loop ao dinheiro e às horas da
> equipe e calcular o valor do problema com faixa e procedência, sem passar
> estimativa por baseline ou outcome.
>
> **Confiança**: 0.70
>
> **Fonte**: cartão 1A e pedidos do Nobel de 25-11-2026; MAP-GA-01-B,
> MC-GC-07-02, MC-GC-07-05, PG-GC-07-01, PG-GC-07-03, DC-GC-07-005,
> DC-GC-07-023, F-GA-04-26, PG-GA-04-07, DC-GA-089 e DC-GC-10-007. Método local,
> ensaiado só com dados fictícios.
>
> **Validado em**: 25-11-2026

---

## Visão geral

A conta raramente calcula a perda do seu problema. A cadeia causal a torna
explícita, com a mesma fórmula da pesquisa ao resultado, para selecionar Problem
× Account (MAP-GA-01-B), sustentar a consequência econômica (PG-GC-07-01) e
propor sem prometer (MC-GC-07-05).

---

## O conceito

### Da decisão ao dinheiro e às horas

```text
decisão ou ação → evento observável (sintoma)
  → consequência operacional → perda em reais e horas da equipe
```

A decisão do começo da cadeia é o First Loop candidato. Cada linha é um produto
de fatores não negativos, na forma canônica `volume × incidência × impacto`:
base no provável; mínimo e máximo no produto dos extremos. A sensibilidade é a
oscilação de cada fator do mínimo ao máximo, com os demais no provável.

### Horas como segunda via

| Linha     | O que é                          | Como sai                        |
| --------- | -------------------------------- | ------------------------------- |
| `perda`   | perda corrente e recorrente      | reais; é o valor do problema    |
| `horas`   | horas da equipe presas no evento | horas, mesmo sem custo por hora |
| valoração | horas × variável em `R$/h`       | opcional, em reais; não é caixa |

Quando a cadeia tem as duas linhas, a mesma incidência move a perda e as horas:
a métrica é fator das duas, e o contrato mede uma métrica e mostra duas
conversões. Linha `perda` tem fator em `R$`; linha `horas` não tem, leva um só
fator `h/` e valora pela variável de `valoracao`, com a procedência mais fraca
dos dois. Reais e horas nunca se somam. Hora extra paga é caixa: entra como
linha `perda` acrescentada à cadeia no snapshot, e as horas continuam na linha
`horas`. Os subtotais são por classe e supõem cadeias sem custo em comum.

### Procedência e rótulo

Da mais fraca à mais forte: `assumida`, `referencia` (setorial, com fonte),
`declarada` (a conta disse, mesmo lendo de documento) e `medida` (depois do
acesso, com janela). Antes do contrato e do caixa, o máximo é `declarada`
(DC-GC-07-005). Número sugerido pela Orison e só confirmado mantém a procedência
de origem. A linha herda a procedência mais fraca dos fatores. A parte evitável
só aparece como benefício, com a redução por linha, e é sempre PROJEÇÃO, como a
anualização. Estimativa não é baseline (F-GA-04-26) nem outcome (DC-GA-089).

### O que a conta disse

| Situação                          | Tratamento                                     |
| --------------------------------- | ---------------------------------------------- |
| Total por período, sem os fatores | `declarado` na linha, só no pós-reunião        |
| Cadeia revelada, com fatores      | calculada, com o aviso "fora do catálogo"      |
| Problema sugerido pela Orison     | `nomeado_por: orison`, com aviso (MC-GC-07-02) |

O total declarado nunca é medida. Com os fatores completos, o cálculo vale e o
declarado sai ao lado; sem eles, viram follow-up, sem taxa inventada. O cliente
nomeia e valida o seu problema (MC-GC-07-02).

---

## Referência rápida

| Momento             | O que permite alegar                               |
| ------------------- | -------------------------------------------------- |
| Pré-reunião         | Hipóteses por setor e área, sem reais              |
| Pós-reunião         | Estimativa declarada, com faixa e rótulo           |
| Proposta e contrato | Critério de sucesso: a métrica, não reais ou horas |
| Checkpoint          | Baseline medida e calibração (DC-GC-07-023)        |
| Resultado           | Variação, efeito da métrica, restante e limiar     |

### Efeito da métrica no resultado

| Parte             | Como se calcula                                       |
| ----------------- | ----------------------------------------------------- |
| Variação total    | valor do resultado menos valor da baseline            |
| efeito da métrica | métrica no resultado, demais fatores na baseline      |
| Restante          | variação total menos o efeito da métrica              |
| Limiar            | comparação numérica; o veredito é da `testar-outcome` |

Assim, queda de volume não vira melhora. O claim econômico usa o efeito da
métrica, nunca só a variação total. A linha de horas reconcilia em horas; a
valoração não se reconcilia, porque custo por hora é preço. O snapshot congela
métrica, linhas, fatores e `valoracao`, e a reconciliação recusa definições
diferentes. O threshold se fixa no checkpoint, com o First Loop Contract como
registro canônico (PG-GC-07-03). O resultado só é outcome pela `testar-outcome`
(PG-GA-04-07), com a validação do cliente (DC-GC-10-007).

### Setor, área e triagem

O setor, pelo CNAE principal, lista até seis áreas com até três cadeias cada. O
roteiro faz a triagem (sim ou não) de toda cadeia e as perguntas de valor só da
primeira de cada área; `--todas`, para o dossiê, imprime tudo. Sem setor para o
CNAE, as áreas saem das cadeias que casam. A ordem é hipótese de roteiro, não
pontuação, e os números ficam para a reunião. Problema desconhecido aparece como
hipótese pela triagem, pela busca por sintoma (confira o trecho que casou) e
pela decomposição em fatores que a conta não somava.

### Catálogo, crescimento e limites

Em `../references/cadeias-causais.yaml`: 18 cadeias em cinco setores, com origem
e confiança abaixo de 0.70, que geram hipótese e pergunta, não decisão. A
`referencia` setorial é contexto: não sai em `hipoteses` nem em `esqueleto`; o
condutor a copia à mão, com essa procedência, só para o que a conta não soube
declarar, e o número segue HIPÓTESE. Cresce por pesquisa com fonte e calibração
de campo (Field Learning Record e `testar-promocao`). Cadeia revelada só entra
com segunda ocorrência ou decisão do Nobel. Preço e captura ficam com a DR-12,
conversão futura; o valor não é threshold, validação, veto novo nem score.

---

## Errado vs correto

| Errado                                    | Correto                                             |
| ----------------------------------------- | --------------------------------------------------- |
| "Perdem R$ 40.000 por mês." (só o máximo) | "Estimativa declarada em DD-MM-AAAA: base e faixa." |
| "São R$ X por mês, já contando as horas." | "R$ X e H h por mês, lado a lado, sem total."       |

---

## Relacionados

- [Referência rápida](../quick-reference.md) — rótulos, comandos e derivação
- `kb/campo/implantacao/concepts/outcome.md` — baseline e Outcome Gate
- `kb/comercial/venda/concepts/paid-first.md` — checkpoint e contrato
