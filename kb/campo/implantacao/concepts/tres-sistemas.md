# Três sistemas

> **Propósito**: os três planos diagnósticos — técnico, institucional e humano —
> que explicam um deployment e classificam cada blocker e cada rework.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-22, DC-GA-087 e
> MAP-GA-04-B (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Técnico, Institucional e Humano são planos diagnósticos sobrepostos; nenhum é
departamento novo (F-GA-04-22).

Linguagem: os três nomes são da fonte e não têm entrada no Léxico. Não são
tópicos nem departamentos da Orison.

---

## O conceito

### MAP-GA-04-B · Three Systems (reproduzido da fonte)

```text
INSTITUTIONAL
sponsor · data rights · semantic legitimacy
process authority · approvals · accountability

HUMAN
problem understanding · tacit knowledge · trust
training · usability · routine change · feedback

TECHNICAL
environment · access mechanics · data · representation
logic · Action · release · reliability · reconciliation
```

Regra da fonte: productization pode comprimir muito o Technical; não elimina o
Institutional nem o Human.

### Three-System Diagnostic

Todo blocker ou rework deve ser classificável como `Technical · Institutional ·
Human`, podendo ter mais de uma causa (DC-GA-087 · CONVERTER/ADICIONAR). O
First Loop Contract registra cada blocker com a classificação.

---

## Referência rápida

| Sinal                                              | Sistema       |
| -------------------------------------------------- | ------------- |
| credencial negada, owner ausente, aprovação        | Institutional |
| rotina não muda, desconfiança, conhecimento tácito | Human         |
| conexão quebrada, dado ruim, falha de release      | Technical     |

Exemplos de leitura local, não da fonte; um blocker pode cair em mais de um.

---

## Relacionados

- [Tempo e bootstrap](tempo-e-bootstrap.md) — o bottleneck que migra
- [Cobertura institucional](cobertura-institucional.md) — o plano
  institucional em funções
