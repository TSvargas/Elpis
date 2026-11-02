# Ownership e stewardship

> **Propósito**: por que ownership não é um direito só, e por que a Orison
> mantém tecnicamente a representação customer-specific sem tomar a
> authority do cliente: a Ownership Stack e o Customer-Specific Stewardship
> Gate.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-06.md`, F-GA-06-04 a 06, DC-GA-115,
> DC-GA-119, DC-GA-136, MAP-GA-06-B e PG-GA-06-03 (Gate A, fechada em
> 01-10-2026)
>
> **Validado em**: 24-10-2026

---

## Visão geral

Ownership não é singular: semantic authority, operational authority, technical
stewardship, source-system ownership e shared product ownership podem
pertencer a atores diferentes (F-GA-06-04). Customer-specific não significa
customer-maintained: a especificidade pode pertencer semanticamente ao cliente
enquanto a Orison mantém tecnicamente a representação (F-GA-06-05). Esse
stewardship técnico é parte do valor recorrente: schema, Functions, Actions e
representation artifacts podem ficar Orison-maintained sem transferir semantic
authority (F-GA-06-06).

Linguagem: operator e lifecycle ownership são CANDIDATO; capability é NÃO
TRADUZIDO, termo da fonte; Function, Action e Ontology são TRADUZIDO; O&M é
TRADUZIDO como Sustain (Technical Stewardship + Semantic Revalidation).

---

## O conceito

### DC-GA-115 · Ownership Stack

**ADAPTAR · ADICIONAR.** Separar `Semantic Authority · Operational Authority ·
Technical Stewardship · External/System Ownership · Shared Product Lifecycle`.

### MAP-GA-06-B · Ownership Stack (reproduzido da fonte)

```text
SEMANTIC AUTHORITY
client semantic owner

OPERATIONAL AUTHORITY
client sponsor / operational owner / operator rights

TECHNICAL STEWARDSHIP · customer-specific
Orison by default
schema · Functions · Actions · representation artifacts

SHARED PRODUCT LIFECYCLE
Orison
contracts · versioning · compatibility · support · deprecation

EXTERNAL SYSTEM LIFECYCLE
client/vendor/system owner
endpoint · credentials · external behavior
```

### DC-GA-119 · Customer-specific Technical Stewardship

**ADAPTAR · ADICIONAR.** Formaliza a decisão do Founder: semantic e
operational authority permanecem com o cliente; o technical stewardship da
representação customer-specific permanece com a Orison por default, incluindo
schema, Functions, Actions e artifacts relacionados. Exceções precisam ser
deliberadas.

A DR-10 acrescenta que SUSTAIN exige owner e capacidade nomeados para incidente,
manutenção, compatibilidade, semântica e SLA, com as horas Founder na DR-12
(DC-GC-10-012 · CONVERTER · REFINAR); a economia da divergência de versões está
em `kb/conselho/competencia-decisoria/concepts/divergencia-de-versoes.md`.

Observação da conversão: a decisão do Founder chegou da DR-05 como input
vinculante (DC-GA-112, em `kb/campo/funcoes/concepts/operacao-pelo-cliente.md`);
a DR-06 a formaliza sem citar o ID.

### DC-GA-136 · Customer-maintained Ontology by default

**DESCARTAR.** Razão: contradiz a decisão do Founder e a economia de PME, e
recria no cliente um maintenance burden especializado. Premissa de reabertura:
cliente excepcionalmente maduro exigir e demonstrar capacidade e benefício
econômico para assumir o stewardship técnico.

### PG-GA-06-03 · Customer-Specific Stewardship Gate

Para representation artifact customer-specific:

1. O cliente mantém semantic authority?
2. A Orison mantém technical stewardship por default?
3. Credential e authority boundaries continuam respeitadas?
4. A mudança exige semantic revalidation?
5. Os external bindings têm owner claro?
6. Que obrigação de support e evolution entra na recorrência?

Transferir stewardship técnico ao cliente exige exceção explícita e
capability real (regra do gate). Execução em
`tasks/engenharia/ciclo-de-vida/classificar-artifact.md`, quando o escopo é
Customer Instantiation, e na pergunta 6 de
`tasks/campo/funcoes/testar-operacao-cliente.md`.

### Operar não é manter

Client-operated e Orison-maintained representation não se contradizem:
operation e authority são direitos diferentes de technical stewardship
(CT-GA-035). O cliente pode operar o loop, com a Orison mantendo a
representação.

---

## Referência rápida

| Direito                  | Default                 | Não implica               |
| ------------------------ | ----------------------- | ------------------------- |
| Semantic authority       | cliente                 | manter a representação    |
| Operational authority    | cliente                 | manter a representação    |
| Technical stewardship    | Orison                  | authority sobre o meaning |
| Shared product lifecycle | Orison                  | ownership do cliente      |
| External system          | cliente, vendor ou dono | lifecycle da Orison       |

I/O/C/R da fonte, Customer-specific Stewardship: input semantics do cliente +
sistema técnico Orison; output representação mantida sem exigir um time de
Ontology no cliente; custo obrigação técnica recorrente; retorno esperado
retention, continuity e outcome sustentado.

O Closure Check torna explícito, no canon transversal, que manter tecnicamente
não concede semantic nem operational authority (DC-GA-143 · CONVERTER ·
ADICIONAR).

---

## Relacionados

- [Três eixos](tres-eixos.md) — o eixo C dentro da classificação
- [Binding externo](binding-externo.md) — o external system lifecycle
- `kb/engenharia/ontologia/concepts/authority.md` — authority e credential
  ceiling (DC-GA-098)
- `kb/campo/funcoes/concepts/operacao-pelo-cliente.md` — operar não transfere
  a manutenção técnica (DC-GA-106)
