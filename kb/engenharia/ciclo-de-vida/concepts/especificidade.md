# Especificidade

> **Propósito**: quando a diferença de um cliente é valor e quando é dívida: a
> taxonomia de specificity e a Maintainable Specificity, sem fork e sem
> universalização forçada.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-06.md`, F-GA-06-10, F-GA-06-11,
> F-GA-06-26, MC-06-002, MC-06-006, DC-GA-122, DC-GA-134, DC-GA-135 e
> MAP-GA-06-G (Gate A, fechada em 01-10-2026)
>
> **Validado em**: 24-10-2026

---

## Visão geral

Specificity legítima é informação: semantics, Operational Workflow
diferenciado, authority topology, constraints únicos e external bindings podem
ser valor, não dívida (F-GA-06-10). Technical debt é specificity sem razão
causal: só existe quando duplicação, assumption ou friction não representa
diferença externa, invariant de domínio ou realidade institucional
(F-GA-06-11). O alvo não é customizar tudo: é preservar particularidade real
sobre contracts compartilhados (F-GA-06-26).

Linguagem: maintainable customization é TRADUZIDO como Maintainable
Specificity; customer-specific artifact é CANDIDATO; "core" na fonte é
TRADUZIDO como Shared Mechanism · Shared Capability · Domain Pattern e aparece
só citado.

---

## O conceito

### Os dois mecanismos

- **MC-06-002 · Maintainable Customization** (ADAPTAR · REFINAR): convertido
  em Maintainable Specificity; as diferenças de cliente e de domínio ficam
  explícitas sobre shared contracts, sem forks arbitrários e sem obrigação de
  universalizar meaning.
- **MC-06-006 · Specificity Preservation** (CONVERTER · REFINAR): specificity
  legítima não é removida por default; é classificada e mantida onde produz
  meaning, authority ou diferenciação real.

### DC-GA-122 · Legitimate Specificity Taxonomy

**ADAPTAR · ADICIONAR.** Classificar a specificity como `Accidental/Repetitive
· Necessary Integration · Domain-Reusable · Institution-Specific Legitimate ·
Technical Debt`.

### MAP-GA-06-G · Specificity Taxonomy (reproduzido da fonte)

```text
A · ACCIDENTAL / REPETITIVE
missing abstraction → promotion candidate

B · NECESSARY INTEGRATION
external difference → local binding on shared mechanism

C · DOMAIN-REUSABLE
real invariant in problem/domain → domain pattern candidate

D · INSTITUTION-SPECIFIC LEGITIMATE
semantics · authority · workflow · constraints → preserve

E · TECHNICAL DEBT
no real causal difference → remove/refactor
```

As letras A–E desta taxonomia não são as classes A–E da Codifiability
Frontier da DR-05 (`kb/campo/funcoes/concepts/codificabilidade.md`):
observação da conversão, para que uma não seja lida pela outra.

### DC-GA-134 · Maintainable Specificity

**ADAPTAR · ADICIONAR.** Princípio Orison: preservar diferenças reais sobre
shared contracts com stewardship explícito; evitar fork e evitar
universalização forçada.

### DC-GA-135 · Whole-customer fork

**DESCARTAR.** Razão: destrói leverage e compatibility sem necessidade causal.
Premissa de reabertura: só isolamento, regulação ou runtime realmente
independente justificar boundary própria.

---

## Referência rápida

| Classe | Sinal                             | Destino                    |
| ------ | --------------------------------- | -------------------------- |
| A      | repetição por abstração que falta | promotion candidate        |
| B      | diferença do sistema externo      | binding local sobre shared |
| C      | invariant real do domínio         | domain pattern candidate   |
| D      | semantics, authority, constraints | preservar                  |
| E      | nenhuma diferença causal          | remover ou refatorar       |

I/O/C/R da fonte, Maintainable Specificity: input shared contracts + realidade
local; output diferenciação do cliente sem fork; custo stewardship
customer-specific; retorno esperado valor local + leverage shared.

---

## Relacionados

- [Escopos](escopos.md) — onde cada classe vive
- [Produtização](produtizacao.md) — o que acontece com a classe A e a C
- `kb/campo/funcoes/concepts/promocao-seletiva.md` — specificity legítima
  permanece local (DC-GA-103)
