# Loop operacional

> **Propósito**: o que a Orison entrega num deployment — um decision/action
> loop legitimado, adotado e fechado por outcome observável — e o lifecycle
> mínimo que o governa, do first loop ao feedback.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, Executive adjudication,
> F-GA-04-01, F-GA-04-02, F-GA-04-19, DC-GA-071, DC-GA-084 e MAP-GA-04-A
> (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A DR-04 redefine o objeto entregue pela Orison. Não é software instalado, PRD
concluído nem "sistema rodando": é um decision/action loop institucionalmente
legitimado, operacionalmente adotado e fechado por outcome observável de antes e
depois (Executive adjudication).

Linguagem: deployment é TRADUZIDO (implantação; termo Orison "Operational Loop
· First Loop"); adoption, outcome, production, installation e implementation
são CANDIDATO; agents e environment, no mapa reproduzido, são NÃO TRADUZIDO, e
agents não é o agente da Elpis.

---

## O conceito

### Deployment é um loop legitimado

A unidade causal de Projetos é um decision/action loop que chega a adoption e
outcome, não "software entregue" (DC-GA-071 · CONVERTER/ADICIONAR).

### Quatro fronteiras que não se fundem

Runtime, repo, harness, connectors ou ambiente prontos só tornam a construção
possível; não demonstram transformation (F-GA-04-01: installation/bootstrap ≠
deployment). Implementation, production, adoption e outcome ficam separados em
qualquer modelo de deployment da Orison (F-GA-04-02).

### Organização do trabalho ≠ causalidade

A macroestrutura `Product → Integration → Project` está carregando duas coisas:
organização administrativa e comercial, e causalidade de deployment. A DR exige
separá-las (Executive adjudication); a hipótese de convivência das duas está em
[macro-e-implantacao.md](macro-e-implantacao.md).

### MAP-GA-04-A · Deployment Lifecycle Orison v0 (reproduzido da fonte, em linhas)

```text
0 · FIRST LOOP                 problem · decision · operator · before/after · actionability
1 · INSTITUTIONAL COVERAGE     sponsor · operational owner · data/semantic authority · operator
2 · ACCESS / FOUNDATION        environment · credentials · sources · people · minimum data readiness
3 · OPERATIONAL REPRESENTATION minimal Objects · Properties · Links · State
                               semantic validation + source/state contracts
4 · LOGIC / PROPOSAL           rules · Functions · models · agents
5 · AUTHORITY / OPERATIONAL ACTION
                               technical Action and/or authorized human/institutional path
6 · PRODUCTION READINESS       test · reliability · reconciliation · observability · operator readiness
7 · FIRST LOOP LIVE            capability participates in real operation
8 · ADOPTION                   repeated use + routine incorporation
9 · OUTCOME                    measured change + attribution confidence
10 · FEEDBACK / REWORK / EXPANSION
                               semantic correction · logic/action tuning · next loop · learning signal
```

É o maior output da DR. capability é NÃO TRADUZIDO.

### Feedback começa durante a implantação

Rejections, semantic corrections, Action failures, adoption friction e outcomes
alimentam rework durante o deployment, não depois do projeto (F-GA-04-19).
Regra local: o First Loop Contract
(`artefatos/templates/implantacao/first-loop-contract.md`) registra esse
feedback enquanto o loop roda.

### Como o loop fecha

"Sistema rodando" pode encerrar o milestone de build ou production; o
deployment loop só fecha por `Outcome Validated`, `Hypothesis Falsified` ou
`Explicitly Abandoned`, sempre com learning registrado. Validated e Falsified
são julgados contra o success criterion definido antes do live, não por
interpretação posterior (DC-GA-084 · ADAPTAR/SUBSTITUIR).

### Observação da conversão: o Closure Check

O Closure Check, ainda não convertido, entra como referência separada. O mapa
mestre dele separa runtime e deployment e devolve a reconciliação ao runtime
(CT-GA-041, DC-GA-146). Depois do outcome, abre três branches independentes,
SUSTAIN, DEEPEN e LEARN (DC-GA-141, DC-GA-147), e registra que o horizonte do
outcome pode exceder o Project (WI-GA-01). O lifecycle da DR-04 não deve ser
lido como se expansão e aprendizado esgotassem a continuidade operacional.

---

## Referência rápida

Leitura local da Elpis, não da fonte: onde cada etapa encontra um gate.

| Etapa                 | Gate e task                                        |
| --------------------- | -------------------------------------------------- |
| 0 First Loop          | PG-GA-04-01 · `testar-first-loop`                  |
| 1 Coverage            | PG-GA-04-02 · `testar-atores`                      |
| 2 Access / Foundation | PG-GA-04-03 · `testar-prontidao-build`             |
| 3 Representation      | gates da DR-03 no `ontologista`; PG-GA-04-08       |
| 4 Logic / Proposal    | `testar-function-action` (DR-03)                   |
| 5 Operational Action  | PG-GA-04-04 · `testar-mudanca-operacional`         |
| 6 Production Ready    | PG-GA-04-05 · `testar-prontidao-live`              |
| 8 Adoption            | PG-GA-04-06 · `testar-adoption`                    |
| 9 Outcome             | PG-GA-04-07 · `testar-outcome`                     |
| 10 Feedback           | First Loop Contract: feedback, rework e fechamento |

A condução manual, etapa por etapa, está em
[conduzir-implantacao.md](../patterns/conduzir-implantacao.md).

---

## Relacionados

- [First loop](first-loop.md) — a etapa 0 e o contract do loop
- [Outcome](outcome.md) — a evidência que fecha o loop
- `kb/conselho/constituicao/` — o loop causal que o deployment fecha
