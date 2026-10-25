# Macro e implantação

> **Propósito**: como a macroestrutura administrativa `Product → Integration →
> Project` convive com o deployment lifecycle: hipótese forte da DR-04, cuja
> adjudicação é da DR-06.
>
> **Confiança**: 0.80
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, DC-GA-090, MAP-GA-04-D,
> HP-GA-022, HP-GA-023, HP-GA-027, CT-GA-018 e CT-GA-019 (Gate A, fechada em
> 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A macroestrutura pode sobreviver como envelope administrativo enquanto o
deployment lifecycle opera granularmente por loop dentro dela. É hipótese
forte, ainda não fechamento da DR-06 (Executive adjudication). Nada aqui é
regra.

Linguagem: product e production são CANDIDATO; integration é TRADUZIDO como
stage (Integration); Project é o stage do macro da Ground Truth.

---

## O conceito

### DC-GA-090 · TESTAR

Não remover o macro `Product → Integration → Project` nesta DR. Hipótese:
sobrevive como macro administrativo e comercial, com o deployment lifecycle
granular por loop embaixo. Teste e adjudicação final: DR-06 (DC-GA-090 ·
TESTAR/REFINAR).

### MAP-GA-04-D · Macro × Deployment (reproduzido da fonte)

```text
PRODUCT
shared mechanics / reusable patterns
        ↓
INTEGRATION
commercial + access + first-loop readiness + semantic/source setup
        ↓
PROJECT
build / validation / production / adoption / outcome work

────────────────────────────────────────────
DEPLOYMENT LOOP atravessa as boundaries acima
e não deve ser confundido com nenhum stage isolado.
```

Status na fonte: hipótese estrutural; a DR-06 fecha a boundary.

Observação da conversão: a DR-06 mantém o macro só como administrativo e de
criação e redefine cada stage (DC-GA-128 a 132, MAP-GA-06-F), sem citar
DC-GA-090 nem as hipóteses abaixo, que seguem como a DR-04 as declarou
(`kb/engenharia/ciclo-de-vida/concepts/dois-ciclos.md`).

### Hipóteses em quarentena

- HP-GA-022: o macro sobrevive como administrativo, com o lifecycle abaixo.
- HP-GA-023: a Integration continua como gate binário, mas por first loop.
- HP-GA-027: o Project continua depois do First Loop Live, ou há uma fase
  operacional distinta.

O texto e o estado de cada uma estão em
[abertos-na-origem.md](../abertos-na-origem.md).

### Tensões com o macro atual

- CT-GA-018: "sistema rodando" como fim do Project × deployment completo só
  depois de adoption e outcome.
- CT-GA-019: Integration "100% ou não começa" × implantação iterativa por first
  loop.

A DR-04 responde às duas em DC-GA-084 e DC-GA-075; o texto completo está em
[abertos-na-origem.md](../abertos-na-origem.md).

### O Closure Check

O Closure Check registra que alguns outcomes podem exigir horizonte maior que um
Project de build (WI-GA-01, watch item encaminhado à DR-12). Se necessário, o
Project faz handoff formal da medição para Operation/Evolution, sem declarar o
deployment causalmente fechado; não é exceção automática
(`tasks/campo/implantacao/testar-encerramento.md`).

---

## Referência rápida

| Camada     | Organiza                               | Fecha por                         |
| ---------- | -------------------------------------- | --------------------------------- |
| Macro      | trabalho administrativo e comercial    | stage administrativo              |
| Deployment | causalidade da transformação, por loop | outcome, falsificação ou abandono |

---

## Relacionados

- [Loop operacional](loop-operacional.md) — o lifecycle por baixo do macro
- [Cobertura institucional](cobertura-institucional.md) — prontidão por loop
  (DC-GA-075)
