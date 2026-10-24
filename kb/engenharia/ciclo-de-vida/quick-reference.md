# Ciclo de vida — referência rápida

> **Atualizado**: 24-10-2026
>
> **Fonte**: `~/Palantir/conversao/dr-06.md` (Gate A, fechada em 01-10-2026)

---

## Decisões da DR-06

- **DC-GA-113** (ADAPTAR/ADICIONAR) Three-Axis Artifact Model.
- **DC-GA-114** (CONVERTER/ADICIONAR) Artifact Type ≠ Productization State.
- **DC-GA-115** (ADAPTAR/ADICIONAR) Ownership Stack.
- **DC-GA-116** (CONVERTER/ADICIONAR) Shared Orison Mechanisms.
- **DC-GA-117** (ADAPTAR/ADICIONAR) Domain Pattern.
- **DC-GA-118** (ADAPTAR/ADICIONAR) Customer Instantiation Boundary.
- **DC-GA-119** (ADAPTAR/ADICIONAR) Customer-specific Technical Stewardship.
- **DC-GA-120** (CONVERTER/ADICIONAR) External Binding.
- **DC-GA-121** (CONVERTER/REFINAR) Configuration is Authoring Modality.
- **DC-GA-122** (ADAPTAR/ADICIONAR) Legitimate Specificity Taxonomy.
- **DC-GA-123** (CONVERTER/ADICIONAR) Productization = Obligation Consolidation.
- **DC-GA-124** (ADAPTAR/ADICIONAR) Promotion Final Gate.
- **DC-GA-125** (CONVERTER/ADICIONAR) Packaged Reuse as Stop State.
- **DC-GA-126** (CONVERTER/SUBSTITUIR) Vertical = Composition final.
- **DC-GA-127** (ADAPTAR/SUBSTITUIR) Road Paving → Selective Promotion.
- **DC-GA-128** (ADAPTAR/REFINAR) Product→Integration→Project só como macro.
- **DC-GA-129** (ADAPTAR/REFINAR) Product stage redefinido.
- **DC-GA-130** (ADAPTAR/REFINAR) Integration stage redefinido.
- **DC-GA-131** (ADAPTAR/REFINAR) Project stage redefinido.
- **DC-GA-132** (CONVERTER/ADICIONAR) Project closure ≠ Stewardship closure.
- **DC-GA-133** (CONVERTER/ADICIONAR) Dual Lifecycle Architecture.
- **DC-GA-134** (ADAPTAR/ADICIONAR) Maintainable Specificity.
- **DC-GA-135** (DESCARTAR) Whole-customer fork.
- **DC-GA-136** (DESCARTAR) Customer-maintained Ontology by default.
- **DC-GA-137** (ADIAR) Universal Product Council/RFC now.
- **DC-GA-138** (ADIAR) Full packaging/versioning "platform" now.
- **DC-GA-139** (CONVERTER/ADICIONAR) Interface as Domain Abstraction.
- **DC-GA-140** (ADIAR) Interface Tooling.

Linguagem: product, reuse, packaged reuse e lifecycle ownership são CANDIDATO;
capability é NÃO TRADUZIDO; core só citado.

---

## Gates e onde rodam

| Gate                                      | Task                                   |
| ----------------------------------------- | -------------------------------------- |
| PG-GA-06-01 Artifact Classification       | `classificar-artifact`                 |
| PG-GA-06-02 Lifecycle Ownership           | `testar-promocao`, fase 3              |
| PG-GA-06-03 Customer-Specific Stewardship | `classificar-artifact`, escopo cliente |
| PG-GA-06-04 Integration Boundary          | `classificar-artifact`, binding        |
| PG-GA-06-05 Domain Pattern                | `testar-promocao`, fase 2              |
| PG-GA-06-06 Final Promotion               | `testar-promocao`, fase 3              |
| PG-GA-06-07 Project Closure               | `testar-encerramento`                  |

---

## Decisões frequentes

| Situação                          | Faça                                        |
| --------------------------------- | ------------------------------------------- |
| "É uma Function, então é produto" | Tipo não decide escopo nem lifecycle        |
| Cliente opera o loop              | Stewardship técnico segue com a Orison      |
| Connector compartilhado           | Binding segue próprio: endpoint, credencial |
| Diferença do cliente              | Classe A–E antes de chamar de dívida        |
| Usado em vários clientes          | Reuse; promoção é decisão de lifecycle      |
| Promotion Candidate aprovado      | Gate final: owner e comparação com N cópias |
| Packaged reuse "sai barato"       | Explicite o maintenance footprint           |
| Project vai fechar                | Nenhum artifact sem steward                 |

---

## Simplicity Gate da DR-06

- **DESCARTAR**: hierarquia única de "platform"; `customer-specific = debt`;
  `reuse = productization`; Road Paving automático; Vertical como fork;
  manutenção técnica da representação pelo cliente médio por default.
- **ADIAR**: Product Council/RFC; "platform" de packaging e versioning;
  compatibility genérico; catálogo de domínios; SLA e preço (DR-12);
  organização de Productization (DR-10); naming final de Product.
- **AGORA**: Three-Axis; Ownership Stack; Maintainable Specificity; Domain
  Pattern; Integration Boundary; Selective Promotion; dual lifecycles.
- Listas completas em `abertos-na-origem.md` e na fonte.

---

## Não faça

- Classificar por filename, language, package ou stage de origem.
- Tomar stewardship técnico como authority sobre o meaning do cliente.
- Promover por reuse ou repetição, sem owner nem comparação com N cópias.
- Fechar Project com artifact customer-specific sem steward.
- Construir tooling de Interface antes do segundo contexto real.

---

Concepts em `concepts/`, abertos em `abertos-na-origem.md`, cartões em
`artefatos/templates/ciclo-de-vida/`, mapa em `artefatos/conversao/dr-06.md`.
