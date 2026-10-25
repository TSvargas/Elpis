# Promoção seletiva

> **Propósito**: como um aprendizado ou artifact local pode, seletivamente,
> virar capability compartilhada: reuse, Productization e promotion como
> coisas diferentes, o Promotion Candidate Gate e o trace Field→Core.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-05.md`, F-GA-05-09 a 13, F-GA-05-23,
> DC-GA-101 a 103, DC-GA-108, DC-GA-111, MC-05-005, MC-05-006, MAP-GA-05-F,
> PG-GA-05-04 e PG-GA-05-06 (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Campo gera signal; promotion exige pattern selection e não tem garantia. Até a
DR-06, resposta positiva no gate produz **promotion candidate**, não shared
core automático; o lifecycle owner é o gate final, que a DR-06 fechou.

Linguagem: promotion é TRADUZIDO (Selective Promotion); Productization é
TRADUZIDO (consolidação de obrigações); core é TRADUZIDO como Shared Mechanism
· Shared Capability · Domain Pattern, conforme o escopo, e aparece aqui só
citado; reuse, lifecycle ownership e shared product capability são CANDIDATO;
capability é NÃO TRADUZIDO.

---

## O conceito

### Três obrigações diferentes

Productization é uma terceira função, distinta de delivery: resolver
localmente e manter uma capability compartilhada são obligations diferentes
(F-GA-05-09). Reuse ≠ Productization ≠ Core Promotion: um artifact pode ser
copiado entre clientes sem que a Orison assuma contract, versioning,
compatibility, support ou roadmap (F-GA-05-10). Field→Core é seletivo
(F-GA-05-11) e continua epistemicamente incompleto: não há trace público
Classe A customer-field→core na DR-05, e a Orison registra os próprios traces
desde os primeiros deployments (F-GA-05-12). Productization reduz repetição,
não specificity legítima: semantics, local rules, approval topology,
credentials e differentiated Operational Workflow podem permanecer específicos por design
(F-GA-05-13). Cada promoção centraliza também maintenance, compatibility,
documentation, support e deprecation; a DR-06 fecha ownership (F-GA-05-23).

- **DC-GA-101 · Reuse ≠ Productization ≠ Promotion** (CONVERTER · REFINAR):
  reuso mede consumo; Productization implica abstraction, interface e
  lifecycle; promotion implica mudança de ownership ou reach.
- **DC-GA-102 · Promotion Candidate Gate v0** (ADAPTAR · ADICIONAR): artifact
  só vira candidate shared capability com recurrence, invariant separável,
  abstraction útil, segundo contexto plausível ou testado e leverage
  suficiente. A DR-06 adiciona lifecycle owner como gate final.
- **DC-GA-103 · Specificity legítima permanece local** (CONVERTER · REFINAR):
  semantics, thresholds, approval topology, credentials, unique integrations e
  differentiated Operational Workflow não são dívida só por serem específicos.
- **DC-GA-108 · Field→Core exige traces Orison próprios** (ADAPTAR ·
  ADICIONAR): os primeiros deployments registram promotion ou recusa e a
  razão; não se herda como fato uma taxa de field→core que a evidência pública
  Palantir não quantifica.
- **DC-GA-111 · Universal Product Council / promotion ceremony**: ADIAR.
  Gatilho: promotion decisions simultâneas ou contestadas começarem a gerar
  inconsistency, maintenance debt ou ownership conflict.

### Os dois mecanismos

- **MC-05-005 · Pattern Selection** (ADAPTAR · ADICIONAR): product review
  seletiva vira gate mínimo: repeat? invariant? abstractable? leverage?
  second-context reuse? future obligation? Sem resposta suficiente, permanece
  local ou domain pattern.
- **MC-05-006 · Local→Core Promotion** (ADAPTAR · REFINAR): preservar a
  direção field→shared capability sem pipeline universal fictício; a Orison
  cria traces `local artifact → recurrence → invariant → reuse test →
  ownership decision`. A DR-06 fecha `core/shared` e lifecycle owner.

### MAP-GA-05-F · Field → Shared Candidate (reproduzido da fonte)

```text
FIELD SIGNAL / LOCAL ARTIFACT
        ↓
REPEAT?
 ├─ no → local learning/artifact
 └─ yes
      ↓
INVARIANT SEPARABLE?
 ├─ no → legitimate specificity
 └─ yes
      ↓
ABSTRACTABLE WITHOUT LOSING MEANING?
 ├─ no → domain/customer pattern
 └─ yes
      ↓
SECOND CONTEXT / REUSE TEST?
 ├─ fail → stay local/domain
 └─ pass
      ↓
LEVERAGE PAYS FUTURE OBLIGATION?
 ├─ no → reuse without central promotion
 └─ yes → PROMOTION CANDIDATE
             ↓
        DR-06 · lifecycle owner
```

### PG-GA-05-04 · Promotion Candidate Gate

1. O pattern ocorreu novamente?
2. Qual invariant permanece ao remover customer-specific context?
3. A abstraction preserva meaning correto?
4. Existe segundo contexto real/plausível para teste?
5. O reuse reduz effort/aumenta capability materialmente?
6. Que future obligation nasce se centralizarmos?
7. Vale assumir essa obrigação?

Regra do gate na fonte: até a DR-06, resposta positiva produz promotion
candidate, não shared core automático; o gate final veio com a DR-06.

### PG-GA-05-06 · Field→Core Evidence Gate

Cada promotion ou recusa material registra: origem do signal; local artifact;
recurrence evidence; invariant proposto; reuse/second-context test; decisão
`promote / keep local / domain pattern / reject`; razão; lifecycle owner
quando houver promotion. Esse trace é a evidência Orison que falta
publicamente na Palantir.

Na Elpis, os dois gates são a fase 1 de
`tasks/engenharia/ciclo-de-vida/testar-promocao.md`; o gate final da DR-06
(DC-GA-124, PG-GA-06-06) é a fase 3, e o trace vai para o registro de ativos
(decisões do Nobel de 20-10, 21-10 e 24-10-2026).

---

## Referência rápida

I/O/C/R da fonte, Productization: input repeated invariant + reuse evidence;
output shared capability/lifecycle; custo future maintenance, compatibility e
support; retorno esperado deployment leverage cross-client.

Tensões, hipótese e lacunas (CT-GA-026, CT-GA-028, HP-GA-033, GP-GA-034,
GP-GA-037) em [abertos-na-origem](../abertos-na-origem.md).

---

## Relacionados

- `kb/engenharia/arquitetura/concepts/promocao.md` — promoção de origem
  interna e a cadeia de evidência da DR-02
- [Aprendizado de campo](aprendizado-de-campo.md) — de onde vem o signal
- [Codificabilidade](codificabilidade.md) — o que é codificável antes de ser
  compartilhável
