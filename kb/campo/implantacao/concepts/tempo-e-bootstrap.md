# Tempo e bootstrap

> **Propósito**: por que bootstrap reutilizável não comprime o deployment
> inteiro, que relógio cada promessa de prazo precisa nomear e quais marcos
> instrumentar desde o primeiro loop.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-08, F-GA-04-21,
> F-GA-04-23, F-GA-04-24, MC-04-008, DC-GA-077, DC-GA-085, DC-GA-086 e
> MAP-GA-04-F (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Bootstrap Capability é reutilizável; o tempo decorrido do deployment não.
Templates, repos e scripts reduzem o T-bootstrap, mas não devem ser vendidos
internamente como compressão automática de T-adoption ou T-outcome
(F-GA-04-08).

Linguagem: installation, adoption e outcome são CANDIDATO; capability é NÃO
TRADUZIDO; Productization é TRADUZIDO (DR-06). Bootstrap e os T-\* não têm
entrada no Léxico e ficam como termos da fonte.

---

## O conceito

### Bootstrap Capability

Repo cloning, skeletons, MCP setup, Command Center e templates são capabilities
compartilhadas para reduzir o T-bootstrap; nunca usar essa redução como proxy
de T-deployment ou outcome (DC-GA-077 · CONVERTER/REFINAR). Bootstrap, tooling
e connectors podem comprimir partes do lifecycle; não converter a magnitude
Palantir nem presumir que todo residual humano desaparece. Promotion e ownership
fecham nas DR-05 e 06 (MC-04-008 · ADAPTAR/REFINAR).

Na Elpis, em 10-2026: os cartões do Template v0 da DR-03 e os desta DR são
candidatos a Bootstrap Capability. O bootstrap da Ontology de cada cliente
começa nesses espaços vazios; nenhum deles encurta adoption ou outcome.

### O bottleneck migra

Quanto mais a Umbrella comprime o build, mais a parcela residual tende a se
concentrar em access, meaning, authority, trust e adoption (F-GA-04-21).

### O estado inicial do cliente é causal

Um cliente com APIs, data quality, owner claro e rotina madura pode avançar
muito mais rápido que um cliente sem foundation, mesmo usando a mesma Orison
(F-GA-04-24).

### Toda promessa nomeia o relógio

"Entregamos em X dias" é epistemicamente inválido se não disser `bootstrap`,
`first production`, `adoption` ou `outcome` (F-GA-04-23). Qualquer promessa de
X dias diz o milestone; é proibido equiparar isso a outcome sem evidência
(DC-GA-086 · CONVERTER/REFINAR). A tensão com a entrega em 3 a 10 dias está em
CT-GA-022 ([abertos-na-origem.md](../abertos-na-origem.md)).

### Time Model v0

Preservar a teoria `T-install/access/integration/model/build/production/
adoption/outcome`, mas instrumentar inicialmente só cinco marcos: `Start →
Foundation Ready → First Loop Live → Adopted → Outcome Observed` (DC-GA-085 ·
ADAPTAR/ADICIONAR). O First Loop Contract registra os cinco marcos.

### MAP-GA-04-F · Time Model v0 (reproduzido da fonte, em linhas)

```text
THEORY / DIAGNOSTIC CLOCKS
T-install · T-access · T-integration · T-model · T-build · T-production
· T-adoption · T-outcome

INITIAL INSTRUMENTATION
START → FOUNDATION READY → FIRST LOOP LIVE → ADOPTED → OUTCOME OBSERVED
```

---

## Referência rápida

| Promessa               | Relógio que precisa nomear |
| ---------------------- | -------------------------- |
| "ambiente pronto em X" | bootstrap                  |
| "no ar em X"           | first production / live    |
| "em uso em X"          | adoption                   |
| "resultado em X"       | outcome, com evidência     |

I/O/C/R da fonte, Bootstrap Capability: input templates, repos e tooling;
output foundation pronta; custo manutenção dos templates; retorno esperado
menor T-bootstrap repetitivo.

---

## Relacionados

- [Três sistemas](tres-sistemas.md) — onde o residual se concentra
- [Loop operacional](loop-operacional.md) — os marcos no lifecycle
- `artefatos/templates/ontologia/README.md` — Template v0 da DR-03
