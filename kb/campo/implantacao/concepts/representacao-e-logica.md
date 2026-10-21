# Representação e lógica no deployment

> **Propósito**: como a representação e a lógica nascem num deployment:
> construção conjunta em que a Orison formaliza e o cliente legitima meaning,
> lógica reutilizável sem regra de negócio reutilizável, e meaning que precisa
> ser revalidado quando a instituição muda.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-09, F-GA-04-10,
> F-GA-04-20, MC-04-003, MC-04-004, DC-GA-076, DC-GA-088 e PG-GA-04-08 (Gate
> A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Este concept dá o contexto de deployment. Contracts, critérios de admissão e
julgamento das peças da Ontology ficam na KB `ontologia` (DR-03) e nas tasks do
`ontologista`.

Linguagem: SME é CANDIDATO; agents e capability são NÃO TRADUZIDO; Object,
Property e Link são CANDIDATO. Semantic owner, na DR-03, é o owner do
significado, separado do data/source owner.

---

## O conceito

### Construção conjunta assimétrica

A Orison e a Umbrella formalizam depressa; o semantic owner, o SME e o operator
do cliente legitimam meaning e corrigem exceções tácitas (F-GA-04-09). A Orison
formaliza e o semantic owner ou SME do cliente valida meaning; a revalidação
ocorre quando processo, regra, owner ou estrutura de exceção muda (MC-04-003 ·
CONVERTER/ADICIONAR).

### Lógica reutilizável ≠ regra de negócio reutilizável

Engine, Functions e infraestrutura de models podem ser compartilhados;
thresholds, constraints, decision rules e exception policy pertencem ao domínio
ou à instituição até prova de invariant (F-GA-04-10). A lógica precisa estar
ligada ao decision loop: infraestrutura reutilizável fica compartilhada, e as
constraints de negócio ficam contextualizadas (MC-04-004 · CONVERTER/REFINAR).

### PRD e Blueprint como living contract

O PRD ou Blueprint precisa bastar para iniciar o loop com boundaries claras, mas
pode evoluir por evidência ou descoberta semântica, com change control simples;
não finge completeness ex ante (DC-GA-076 · ADAPTAR/REFINAR). A tensão com o
PRD aprovado como completeness está em CT-GA-023
([abertos-na-origem.md](../abertos-na-origem.md)).

### Revalidação semântica é lifecycle institucional

Mesmo com dados sincronizados, mudança de processo, regra, owner ou definição
pode invalidar meaning; os gatilhos apontam para um semantic owner nomeado
(F-GA-04-20). No deployment, nomeie o semantic owner e os gatilhos: mudança de
process, rule, owner, policy ou definition, ou exceção recorrente, reabre a
validação (DC-GA-088 · CONVERTER/ADICIONAR).

### PG-GA-04-08 · Semantic Revalidation Gate

Reabrir meaning quando houver process change; policy, rule ou threshold change;
troca de semantic owner; mudança material de source ou data contract; exceção
recorrente que contradiz o model; feedback do operator indicando mismatch entre
model e realidade. O semantic owner valida; a Orison e a Umbrella formalizam a
atualização. Execução em `tasks/engenharia/ontologia/testar-revalidacao.md`, com
o `ontologista`, porque o que se reabre é o significado na Ontology.

### Ligação com a DR-03

A DR-03 encaminhou à DR-04 como a Ontology nasce num deployment, os gatilhos de
semantic revalidation e quem revalida o significado quando a instituição muda.
A DR-04 nomeia o semantic owner por deployment (DC-GA-074, DC-GA-088) sem citar
GP-GA-018, que segue aberta na KB `ontologia`.

---

## Referência rápida

| Quem              | Faz                                              |
| ----------------- | ------------------------------------------------ |
| Orison / Umbrella | formaliza representação e lógica                 |
| Semantic owner    | valida meaning e reabre quando um gatilho ocorre |
| SME, operator     | corrigem exceções tácitas e apontam mismatch     |

Gatilhos de revalidação (PG-GA-04-08): process · policy/rule/threshold ·
semantic owner · source/data contract · exceção recorrente · feedback do
operator.

---

## Relacionados

- [Cobertura institucional](cobertura-institucional.md) — a Data/Semantic
  Authority do cliente
- `kb/engenharia/ontologia/concepts/estado-e-fonte.md` — State Contract e os
  dois owners
- `kb/engenharia/ontologia/concepts/reconciliacao.md` — reconciliação técnica ×
  revalidação semântica
