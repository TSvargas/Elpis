# Estado e fonte

> **Propósito**: por que o estado operacional não é a fonte de verdade
> universal e o que cada estado material precisa declarar no State Contract.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, DC-GA-051, DC-GA-058, F-GA-03-06,
> F-GA-03-07, F-GA-03-20, F-GA-03-24 e PG-GA-03-02 (Gate A, fechada em
> 29-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A representação não é o source system: o estado operacional pode compor dados
externos, estado indexado ou derivado e decisões ou edits locais. Por isso cada
campo relevante precisa de provenance e ownership claros (F-GA-03-06).

Linguagem: State, Property, Provenance e write-back são CANDIDATO no Léxico.
"State Contract" é contract técnico, não o Contract jurídico.

---

## O conceito

### Fonte de verdade granular

A fonte de verdade é granular, não monolítica: uma instituição pode ter uma
fonte authoritative para pagamento, outra para contrato e uma representação
derivada para decisão. "Notion é o source of truth" serve como
regra documental, não como modelo operacional universal (F-GA-03-07). Cada
state ou Property relevante define ownership e provenance; canon documental e
estado operacional são conceitos diferentes (DC-GA-051 · CONVERTER/REFINAR;
CT-GA-012 em [abertos-na-origem.md](../abertos-na-origem.md)).

### Dois donos: dado e significado

Reconciliação técnica não detecta semantic drift: realidade e representação
podem seguir consistentes enquanto o significado institucional mudou. Data
owner ou source authority e semantic owner são direitos de decisão distintos, e
state ou meaning materiais precisam de gatilhos de revalidação semântica
(F-GA-03-24).

### State Contract v0

Para state material, registrar (DC-GA-058 · ADAPTAR/ADICIONAR):
identity/key; definição semântica; source(s); **data/source owner**; **semantic
owner**; authoritative source quando aplicável; freshness esperada; read path;
write target e owner; provenance; regra de reconciliação técnica; e **gatilhos
de semantic revalidation**.

O Contrato de Campos da Controladoria, com owner, source e regra de write por
Property, já era proto-ownership de estado e deve informar o State Contract
geral (F-GA-03-20). Em 09-2026 não havia template geral de
identity/source/provenance/freshness/write/reconciliation (GP-GA-015).

### PG-GA-03-02 · State Contract Gate

Para cada Property ou State material: o que significa; quem é o semantic owner;
de onde vem o dado; quem ou qual sistema é data/source authority em conflito
factual; que freshness é necessária; quem pode escrever; onde a mudança deve
pousar; como divergência técnica será detectada e reconciliada; que eventos
exigem revalidação semântica mesmo sem divergência técnica. Execução em
`tasks/engenharia/ontologia/testar-state-contract.md`, cartão em
`artefatos/templates/ontologia/state-contract.md`.

### Na Orison

Em 09-2026, a Controladoria (`Financeiro`) tinha fatos atômicos, agregados,
relações, sources externos, lógica derivada, ownership por campo, campos
proibidos de write, idempotência por payment id, Quality Gates e conciliação com
o Asaas: um positive control de que a Ontology não precisa nascer abstrata
(Ground Truth da DR). Esse desenho vivia no Notion, que deixou de ser fonte da
verdade. A HP-GA-020 propõe validar o State Contract primeiro em loops com
Asaas, Cal e CRM (hipótese, em
[abertos-na-origem.md](../abertos-na-origem.md)).

---

## Referência rápida

| Campo do State Contract | Pergunta                           |
| ----------------------- | ---------------------------------- |
| semantic owner          | Quem legitima o significado?       |
| data/source owner       | Quem decide em conflito factual?   |
| freshness               | Quão atual precisa estar?          |
| write target            | Onde a mudança pousa?              |
| reconciliação técnica   | Como a divergência é detectada?    |
| revalidação semântica   | Que eventos reabrem o significado? |

---

## Relacionados

- [Reconciliação](reconciliacao.md) — técnica e semântica
- [Linguagem primitiva](linguagem-primitiva.md) — identidade e admissão
