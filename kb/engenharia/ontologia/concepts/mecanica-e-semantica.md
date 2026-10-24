# Mecânica e semântica

> **Propósito**: a fronteira central da DR-03: o que a Orison padroniza
> (mecânica do protocolo, engine e toolchain) e o que pertence a cada
> instituição (significados, regras, limites, authority).
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, executive adjudication,
> MAP-GA-03-B, DC-GA-048, F-GA-03-03 e F-GA-03-23 (Gate A, fechada em
> 29-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A maior decisão da DR-03 é separar mecânica compartilhável de semântica
institucional. Nas palavras da fonte: não se tenta generalizar a realidade dos
diferentes clientes; abstraem-se os mecanismos que permitem representar
realidades diferentes.

Linguagem: Object, Property, Link, State, Audit e lifecycle ownership são
CANDIDATO; "Operational Workflow" e "Execution Workflow" são as duas formas
qualificadas de workflow. O MAP fala em "Client / Orison semantics": a semântica
da própria Orison segue a mesma regra.

---

## O conceito

### Shared mechanics × local semantics

A mecânica de Object, Link, Function e Action pode ser reutilizável; o
significado de Cliente, Pedido, Aprovação, Readiness, limites e exceções
pertence à instituição concreta (F-GA-03-03). A Orison padroniza engine e
toolchain e preserva por instituição os significados de Objects, regras,
thresholds, authority, exceções e source bindings (DC-GA-048 ·
CONVERTER/ADICIONAR).

### MAP-GA-03-B · Shared Engine × Client Semantics (reproduzido da fonte)

```text
SHARED ONTOLOGY PROTOCOL
Object · Property · Link · State
Function · Action · Authority
History/Feedback · Lifecycle
          ↓ implemented by
SHARED ENGINE / TOOLCHAIN
identity · read · traverse · validate
function execution · action gating
mutation · reconciliation · audit · lifecycle
          ×
CLIENT / ORISON SEMANTICS
entities · definitions · properties · links
source mappings · rules · thresholds
Action definitions · authority map
Operational Workflows · Execution Workflows
exceptions · external systems
```

Regra da fonte: generalizar mechanics; não generalizar artificialmente a
realidade.

### A toolchain é o que padronizar cedo

O que mais vale padronizar cedo é como criar, inspecionar, validar, alterar,
testar, aprovar, executar, observar e evoluir uma representação, não as
semantics dos clientes (F-GA-03-23). Os verbos estão no MAP-GA-03-G
([engine-e-toolchain.md](engine-e-toolchain.md)).

### Dependência legítima, sem lock-in artificial

A Ontology pode criar embeddedness legítima por profundidade operacional; não
deve criar dependência ocultando dado ou significado, nem dificultar a saída de
propósito (CT-GA-017, em [abertos-na-origem.md](../abertos-na-origem.md)). O
Simplicity Gate da DR descarta "artificial lock-in como objetivo". O empacotamento
e o ownership da semântica de cada cliente ficam para a DR-06 (GP-GA-021), que
os trata nos escopos e no stewardship customer-specific
(`kb/engenharia/ciclo-de-vida/concepts/escopos.md`).

---

## Referência rápida

| Padroniza (mecânica)                  | Preserva por instituição (semântica) |
| ------------------------------------- | ------------------------------------ |
| Protocolo: Object, Link, Action ...   | Entidades e definições               |
| Engine: identity, read, gating, audit | Regras, thresholds, exceções         |
| Toolchain: criar, validar, observar   | Authority map e source bindings      |

I/O/C/R da fonte, Engine/Toolchain template: input invariantes do protocolo;
output forma repetível de construir e evoluir ontologies; custo design inicial e
tooling progressivo; retorno esperado reuso entre clientes sem impor semantics
iguais.

---

## Relacionados

- [Engine e toolchain](engine-e-toolchain.md) — o Template v0 (DC-GA-067)
- [Authority](authority.md) — quem legitima a semântica
- `kb/engenharia/arquitetura/concepts/composicao-vertical.md` — shared ×
  domain × customer na DR-02
