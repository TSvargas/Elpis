# Produtização

> **Propósito**: quando um artifact deixa de ser local e passa a um lifecycle
> domain ou shared: Productization como consolidação de obrigações, o
> contrafactual de N cópias e os gates de lifecycle ownership e de promoção
> final.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-06.md`, F-GA-06-14 a 17, F-GA-06-23,
> F-GA-06-27, F-GA-06-28, MC-06-007 a 009, DC-GA-123 a 125, DC-GA-127,
> DC-GA-137, DC-GA-138, MAP-GA-06-E, PG-GA-06-02 e PG-GA-06-06 (Gate A,
> fechada em 01-10-2026)
>
> **Validado em**: 24-10-2026

---

## Visão geral

Packaged reuse não prova productization: template, package ou versão pode
circular sem lifecycle central completo (F-GA-06-14). Promotion é transição de
ownership, não cópia: o evento econômico é mudar quem absorve o custo futuro
(F-GA-06-16). Productization pode falhar mesmo com reuse alto, se o invariant
não está estável ou se a obrigação futura excede o leverage (F-GA-06-17).
Centralizar cria liability (F-GA-06-27), e na Orison não centralizar também
cria: com o stewardship customer-specific da Orison por default (DC-GA-119),
reuse local ou packaged pode gerar N cópias divergentes mantidas pela própria
Orison. O contrafactual é um lifecycle shared/domain contra N obrigações
paralelas, não centralizar contra custo zero (F-GA-06-28).

Linguagem: Productization ("consolidação de obrigações") e promotion
(Selective Promotion) são TRADUZIDO; reuse, packaged reuse, lifecycle
ownership e product (qualificado) são CANDIDATO; capability é NÃO TRADUZIDO.

---

## O conceito

### Obrigação, não cópia

- **DC-GA-123 · Productization = Obligation Consolidation** (CONVERTER ·
  ADICIONAR): o stewardship customer-specific já cria obrigação futura.
  Productization ocorre quando a Orison consolida várias obrigações
  customer-specific sob um contract e um lifecycle domain/shared comum,
  assumindo versioning, maintenance, compatibility, support, security,
  migration e deprecation, quando isso supera manter as N obrigações em
  paralelo.
- **MC-06-007 · Local→Shared Productization** (ADAPTAR · REFINAR): o
  Promotion Candidate da DR-05 ganha gate final de lifecycle; só se promove
  quando a Orison assume explicitamente as obrigações futuras e o leverage paga
  o passivo.
- **MC-06-008 · Product Ownership Transfer** (ADAPTAR · ADICIONAR): não copiar
  a RACI desconhecida da Palantir; criar decisão Orison explícita de
  `technical lifecycle owner`, separada de semantic authority.
- **MC-06-009 · Packaged Reuse** (CONVERTER · ADICIONAR): permitir reuse,
  versioning e templates sem obrigar shared ownership; packaging é ferramenta,
  não disposition. Na Orison, o packaged reuse carrega o seu maintenance
  footprint, porque as cópias podem continuar sob stewardship da Orison.
- **DC-GA-125 · Packaged Reuse as Stop State** (CONVERTER · ADICIONAR): o
  artifact pode ficar packaged/reusable sem promoção central; é estado
  legítimo.
- **DC-GA-127 · Road Paving substituído por Selective Promotion** (ADAPTAR ·
  SUBSTITUIR): repetição cria signal; o gate de invariant, reuse e lifecycle
  decide o destino. Repetição → candidate; decisão de lifecycle → promotion
  (F-GA-06-23).

Observação sobre a origem: F-GA-06-15 ainda diz que Productization nasce
quando a Orison "aceita future obligation", como o registro de fechamento
("Future Obligation Acceptance"). O Closure Check refinou a DC-GA-123 e o
PG-GA-06-06 (CT-GA-039, DC-GA-142), e a versão pós-Closure traz os dois
refinados; os textos ficam como a fonte os declara.

### PG-GA-06-02 · Lifecycle Ownership Gate

Antes de declarar algo productized ou shared: quem define o contract? Quem
versiona? Quem corrige bugs? Quem mantém compatibility? Quem faz security
hardening? Quem suporta os deployments existentes? Quem migra? Quem depreca?
Quem paga o custo futuro? Sem owner explícito → reuse ou package, não
productization (regra do gate).

### DC-GA-124 · Promotion Final Gate

**ADAPTAR · ADICIONAR.** O Promotion Candidate da DR-05 vira capability shared
ou domain só com lifecycle owner explícito e vantagem econômica ou
operacional sobre manter N cópias customer-specific divergentes sob
stewardship da Orison. A comparação é `central lifecycle cost` contra
`distributed maintenance liability`.

### MAP-GA-06-E · Productization Decision (reproduzido da fonte)

```text
PROMOTION CANDIDATE
        ↓
stable invariant?
        ↓
second-context evidence?
        ↓
shared/domain contract definable?
        ↓
future obligation explicit?
        ↓
COMPARE FUTURE COSTS
shared/domain lifecycle
vs
N divergent customer-specific copies under Orison stewardship
        ↓
centralization lowers total liability / increases capability?
   ├─ NO → keep local / packaged / domain-specific
   └─ YES → assign lifecycle owner → PRODUCTIZE / PROMOTE
```

### PG-GA-06-06 · Final Promotion Gate

Depois do PG-GA-05-04: (1) evidência de invariant e reuse suficiente? (2)
scope final domain ou shared universal? (3) contract e compatibility boundary
claros? (4) lifecycle owner nomeado? (5) custo do lifecycle shared/domain
estimado? (6) a obrigação consolidada custa menos, ou produz capability
materialmente maior, que as N obrigações paralelas já mantidas? (7) a
centralização reduz a maintenance liability total, aumenta capability ou os
dois? (8) a diferença paga migration, compatibility, support e deprecation
adicionais? Se não, o artifact fica no stop state apropriado. Packaged reuse
não é "barato por default" na Orison: o maintenance footprint fica explícito.

Os dois gates são a fase 3 de
`tasks/engenharia/ciclo-de-vida/testar-promocao.md`.

---

## Referência rápida

I/O/C/R da fonte, Productization: input invariant + evidência de reuse; output
lifecycle shared/domain; custo liability de maintenance, compatibility e
support; retorno esperado menor esforço marginal ou capability maior. Nota
econômica da fonte: o retorno não se mede contra custo zero, e sim contra
manter N cópias divergentes; a promoção é favorável quando reduz a liability
total ou aumenta capability mais do que custam migration, compatibility,
support e deprecation. Thresholds numéricos são da DR-12 (WI-GA-02).

ADIAR: Product Council/RFC (DC-GA-137) e "platform" de packaging (DC-GA-138);
gatilhos e tensões CT-GA-033 e CT-GA-037 em [abertos](../abertos-na-origem.md).

---

## Relacionados

- `kb/campo/funcoes/concepts/promocao-seletiva.md` — o Promotion Candidate
  Gate e o trace Field→Core (DR-05)
- `kb/engenharia/arquitetura/concepts/promocao.md` — origem interna (DR-02)
- [Escopos](escopos.md) — o Domain Pattern Gate
