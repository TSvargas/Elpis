# Tipo e ciclo de vida

> **Propósito**: por que o que um artifact é e onde ele vive não diz quem o
> mantém nem quanto ele é reutilizado: dois eixos, não uma hierarquia.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-02.md`, DC-GA-034, MAP-GA-02-D e
> F-GA-02-14 (Gate A, fechada em 28-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

A hierarquia `Platform → Product → Module → Capability → Primitive →
Application → Workflow` não vira uma hierarquia única da Orison: tipo
arquitetural e lifecycle/reuse são eixos diferentes (F-GA-02-14). Em 09-2026
não havia separação formal entre o que um artifact é e quem o possui, mantém ou
reutiliza (GP-GA-009, em [abertos-na-origem.md](../abertos-na-origem.md)).

Linguagem: a hierarquia acima é texto da fonte, descartado como modelo único;
"platform" é REJEITADO, primitive, capability e application são NÃO TRADUZIDO,
product é CANDIDATO. Reuse e lifecycle ownership são CANDIDATO; o nome "Workflow"
da hierarquia não é qualificado na fonte.

---

## O conceito

### Dois eixos

No mínimo, separar Artifact Type/Architectural Location de Reuse/Lifecycle
Ownership; a DR-06 adiciona scope/semantics e fecha o modelo (DC-GA-034 ·
ADAPTAR/ADICIONAR). O modelo fechado é o Three-Axis da DR-06 (MAP-GA-06-A, em
`kb/engenharia/ciclo-de-vida/concepts/tres-eixos.md`).

### MAP-GA-02-D · Dois eixos para artifacts (reproduzido da fonte)

```text
EIXO 1 · WHAT / WHERE
artifact type + architectural location
ex.: connection · representation · logic · action · workflow · application · tooling

            ×

EIXO 2 · REUSE / LIFECYCLE
local → reusable → packaged/domain → shared ownership
```

Regra da fonte: artifact type não determina automaticamente productization
state. Scope/semantics e ownership detalhado são da DR-06.

---

## Referência rápida

| Pergunta                            | Eixo                  |
| ----------------------------------- | --------------------- |
| O que é e onde vive na arquitetura? | 1 · type / location   |
| Quem mantém e quanto é reutilizado? | 2 · reuse / lifecycle |
| O tipo decide o estado de reuso?    | Não (MAP-GA-02-D)     |

---

## Relacionados

- [Promoção](promocao.md) — como um artifact avança no eixo 2
- [Composição vertical](composicao-vertical.md) — shared × domain × customer
