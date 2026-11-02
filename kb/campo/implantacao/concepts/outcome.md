# Outcome

> **Propósito**: como um deployment prova resultado — baseline medida antes,
> threshold acordado ex ante, cadeia mínima de atribuição — e por que outcome
> faz parte da definição de completion, não do testimonial.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-17, F-GA-04-18,
> F-GA-04-26, MC-04-007, DC-GA-083, DC-GA-089, MAP-GA-04-G e PG-GA-04-07
> (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Um Project pode encerrar o build, mas o deployment loop só fecha quando o
outcome é observado ou a hipótese é falsificada (F-GA-04-18). Outcome precisa de
uma cadeia mínima de atribuição: baseline → intervention → adoption/use →
changed behavior/action → metric after → period → confounders e attribution
confidence (F-GA-04-17).

Linguagem: outcome e adoption são CANDIDATO; baseline, threshold e attribution
não têm entrada no Léxico e ficam como termos da fonte.

---

## O conceito

### Baseline é asset irreversível

O estado anterior precisa ser medido e registrado antes do First Loop Live.
Depois da intervenção, a baseline retroativa perde força causal e pode ser
impossível de reconstruir (F-GA-04-26). O success criterion é ex ante pelo mesmo
motivo ([first-loop.md](first-loop.md), F-GA-04-25).

### Outcome Evidence v0

Registrar `baseline medida ex ante → intervention → adoption/use → changed
behavior/action → after metric → time window → success threshold → confounders
→ attribution confidence` (DC-GA-083 · ADAPTAR/ADICIONAR). O cartão está em
`artefatos/templates/implantacao/outcome-evidence.md`.

### MAP-GA-04-G · Outcome Evidence v0 (reproduzido da fonte, em linhas)

```text
BASELINE · measured before live  +  SUCCESS THRESHOLD · agreed ex ante
→ INTERVENTION
→ REAL USE / ADOPTION
→ CHANGED BEHAVIOR / ACTION
→ AFTER METRIC
→ TIME WINDOW
→ CONFOUNDERS / COUNTERFACTUAL QUALITY
→ ATTRIBUTION CONFIDENCE
```

### Outcome antes de testimonial

Elogio do cliente não substitui evidência de before/after; o rigor da atribuição
cresce com a consequência e com o claim econômico (DC-GA-089 ·
CONVERTER/REFINAR).

### Resultado e feedback no lifecycle

Resultado e feedback entram como partes do lifecycle. O mecanismo de field
learning → core continua na DR-05; aqui se captura o learning local suficiente
para rework e expansão (MC-04-007 · CONVERTER/REFINAR). O fechamento do loop
está em [loop-operacional.md](loop-operacional.md) (DC-GA-084).

### PG-GA-04-07 · Outcome Gate

Antes de declarar resultado: baseline medida antes do live; success
criterion/threshold definido ex ante; intervention; evidência de adoption/use;
changed behavior/action; metric after; time window; confounders e
counterfactual quality; attribution confidence. O resultado é comparado com o
threshold acordado; não se redefine sucesso depois de observar o resultado.
Claims financeiros de alta consequência exigem evidência proporcionalmente mais
forte. Execução em `tasks/campo/implantacao/testar-outcome.md`.

### Pendência recebida

A DR-00.1 deixou o padrão de atribuição e o momento em que o outcome encerra ou
expande um deployment para depois (HP-GA-004). A DR-04 trata o tema em
DC-GA-083, DC-GA-084 e HP-GA-026 sem citar o ID, que segue aberto na KB
`constituicao`.

A DR-10 reafirma: a Orison mede e organiza; o cliente valida outcome, semantic
meaning e adoption (DC-GC-10-007 · CONVERTER · MANTER). A `testar-outcome`
separa o parecer técnico da validação do cliente
(`kb/conselho/competencia-decisoria/`).

---

## Referência rápida

| Elo da cadeia          | Falha típica                             |
| ---------------------- | ---------------------------------------- |
| baseline               | medida depois do live, ou reconstruída   |
| threshold              | definido depois de ver o resultado       |
| adoption/use           | presumido a partir de production         |
| changed behavior       | uso sem decisão diferente                |
| time window            | curta demais para o efeito               |
| confounders            | ignorados; atribuição total à capability |
| attribution confidence | omitida ou implícita                     |

I/O/C/R da fonte, Outcome Evidence: input baseline + intervention + uso +
métrica; output resultado com confidence explícita; custo instrumentation e
tempo de observação; retorno esperado prova de valor, learning e decisão de
expandir ou parar.

---

## Relacionados

- [Adoption](adoption.md) — o elo de uso que a cadeia exige
- [First loop](first-loop.md) — o threshold acordado antes do build
- [Loop operacional](loop-operacional.md) — Validated, Falsified ou Abandoned
