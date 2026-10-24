# Escopos

> **Propósito**: o eixo B na prática: o que é mecanismo compartilhado, o que é
> padrão de domínio, o que é instanciação do cliente, como uma Interface
> generaliza forma sem generalizar meaning, e a composição final da vertical.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-06.md`, F-GA-06-12, F-GA-06-13,
> F-GA-06-29, MC-06-001, MC-06-004, MC-06-005, MC-06-010, DC-GA-116 a 118,
> DC-GA-126, DC-GA-139, DC-GA-140, MAP-GA-06-C e PG-GA-06-05 (Gate A, fechada
> em 01-10-2026)
>
> **Validado em**: 24-10-2026

---

## Visão geral

Domain Pattern é uma classe útil entre o shared universal e o local do
cliente: invariants de um problema ou domínio podem ser mantidos pela Orison
sem virar assumption universal (F-GA-06-12). Interface abstrai forma, não
significado: a mesma Function ou o mesmo workflow (a fonte não qualifica) pode
operar sobre tipos concretos diferentes quando eles compartilham uma shape
operacional real; os Object Types concretos guardam semantics próprias, e
similaridade superficial não basta (F-GA-06-29).

Linguagem: core é TRADUZIDO como Shared Mechanism · Shared Capability ·
Domain Pattern e só aparece citado; offering, Object Type e Object são
CANDIDATO; application, primitive e capability são NÃO TRADUZIDO; "platform" é REJEITADO e
só aparece citado.

---

## O conceito

### Shared, domain e customer

- **DC-GA-116 · Shared Orison Mechanisms** (CONVERTER · ADICIONAR): mechanics
  universais são Orison-owned e mantidos como contracts e capabilities
  compartilhados.
- **DC-GA-117 · Domain Pattern** (ADAPTAR · ADICIONAR): invariant repetível
  dentro de uma classe de problema ou domínio pode ser Orison-maintained sem
  ser universal.
- **DC-GA-118 · Customer Instantiation Boundary** (ADAPTAR · ADICIONAR):
  semantics, thresholds, mappings, definições de Action, Operational Workflows
  diferenciados e regras locais podem ser legitimamente customer-specific.
- **MC-06-001 · Shared Primitive Leverage** (CONVERTER · REFINAR): preservar
  mecanismos reutilizáveis que não carregam semantics do cliente: maquinaria
  de identity e state, contracts de Action e Function, framework de
  connectors, toolchain, patterns de audit e reconciliation.
- **MC-06-004 · Domain Instantiation** (CONVERTER · REFINAR): as mechanics
  compartilhadas da Ontology recebem semantics de domínio e de cliente sem
  absorvê-las automaticamente na camada compartilhada.

### PG-GA-06-05 · Domain Pattern Gate

Antes de elevar um artifact do cliente a Domain Pattern:

1. Aparece em mais de uma instituição ou contexto do domínio?
2. O invariant sobrevive sem nomes, thresholds ou authority do cliente?
3. A abstraction reduz esforço ou aumenta capability?
4. Manter o domain contract é mais simples ou barato que manter N cópias
   divergentes sob stewardship da Orison?
5. Existe uma shape operacional comum que justificaria Interface sem colapsar
   meanings diferentes?
6. A liability futura é aceitável?

Execução na fase 2 de `tasks/engenharia/ciclo-de-vida/testar-promocao.md`.

### Interface / Shape

- **MC-06-010 · Interface / Shape Abstraction** (CONVERTER · ADICIONAR):
  interface como contrato de forma comum sobre tipos concretos diferentes. O
  exemplo da fonte: um workflow, sem qualificação na fonte, que opera sobre uma
  interface
  `Atendimento` implementada por tipos concretos distintos, desde que respondam
  às mesmas perguntas e Actions operacionais. Generalizar só a shape provada,
  nunca o meaning; implementação técnica adiada até trigger real.
- **DC-GA-139 · Interface as Domain Abstraction** (CONVERTER · ADICIONAR): um
  Domain Pattern pode expor uma Interface/Shape Contract com as properties,
  relations, Functions e Actions mínimas comuns a tipos concretos diferentes
  de clientes. A interface não tem semantic authority sobre os tipos
  concretos; só permite reuse quando a forma operacional coincide de fato.
- **DC-GA-140 · Interface Tooling**: ADIAR. Gatilho: um segundo cliente ou
  contexto do mesmo domínio ter Object Types concretos distintos que precisem
  responder às mesmas perguntas, Functions ou workflows (sem qualificação na
  fonte) sem reescrita. O teste deve provar shape comum sem forçar meaning
  comum.

### Vertical = composição, versão final

A vertical fecha como composição: shared mechanisms + domain patterns +
instanciação do cliente + bindings + workflows (Operational Workflows, no
MAP-GA-06-C); não é "platform" independente (F-GA-06-13).

- **MC-06-005 · Application Composition** (CONVERTER · REFINAR): applications
  e workflows customer-specific (a fonte não qualifica) podem ser composição
  de shared mechanisms sem fork do "core".
- **DC-GA-126 · Vertical = Composition final** (CONVERTER · SUBSTITUIR):
  substitui definitivamente `Vertical = Foundry temático / mini-platform` por
  `Shared Mechanisms + Domain Pattern + Customer Instantiation + External
  Bindings + Applications/Workflows`.

### MAP-GA-06-C · Vertical / Offering Composition (reproduzido da fonte)

```text
SHARED ORISON MECHANISMS
        +
DOMAIN PATTERNS
        +
CUSTOMER INSTANTIATION
semantics · rules · Actions · authority config
        +
EXTERNAL BINDINGS
        +
APPLICATIONS / OPERATIONAL WORKFLOWS
        ↓
VERTICAL / OFFERING / CUSTOMER OPERATIONAL SYSTEM
```

Regra da fonte: a vertical organiza uma composition; não cria novo "core". Ela
fecha os nomes que o MAP-GA-02-C deixou provisórios
(`kb/engenharia/arquitetura/concepts/composicao-vertical.md`). A tensão com a
Forja atual (CT-GA-032) está em [abertos-na-origem](../abertos-na-origem.md).

---

## Referência rápida

| Escopo                  | Quem mantém              | Vale para              |
| ----------------------- | ------------------------ | ---------------------- |
| Shared Orison Mechanism | Orison, lifecycle shared | todos os clientes      |
| Domain Pattern          | Orison, lifecycle domain | uma classe de problema |
| Customer Instantiation  | Orison (stewardship)     | um cliente             |
| External Binding        | binding-specific         | um sistema e uma conta |

---

## Relacionados

- [Especificidade](especificidade.md) — de onde vem cada escopo
- [Binding externo](binding-externo.md) — o escopo External Binding
- [Produtização](produtizacao.md) — como um artifact muda de escopo
- `kb/engenharia/ontologia/concepts/mecanica-e-semantica.md` — shared
  mechanics × semantics na Ontology (DR-03)
