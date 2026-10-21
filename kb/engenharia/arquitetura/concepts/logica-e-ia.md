# Lógica e IA

> **Propósito**: onde a IA entra na arquitetura da Orison: como lógica sobre
> contexto governado, ao lado de rules, Functions e models, sem criar
> authority nem uma segunda stack.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-02.md`, MC-02-004, DC-GA-041, F-GA-02-08
> e CT-GA-010 (Gate A, fechada em 28-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

IA é capability integrada, não um novo universo arquitetural (F-GA-02-08). O
equivalente causal do AIP da Palantir, para a Orison, é IA operando sobre a
representação, as permissions e a authority, as tools e Actions e o feedback que
já existem, não uma segunda stack paralela.

Linguagem: agent e capability são NÃO TRADUZIDO e aparecem como termos da
fonte; agent, aqui, não é o agente da Elpis (o Léxico registra a contaminação
reversa). Function, Action e Authority são TRADUZIDO; Permission é CANDIDATO
(Permission ≠ authority).

---

## O conceito

### IA como lógica sobre contexto governado

IA e agents entram como capability de logic e execução sobre contexto
governado e não criam authority (MC-02-004 · CONVERTER/REFINAR). O envelope
concreto fica para as DR-03/13.

Agents e LLMs operam sobre representation/state e Actions governadas; não são
fonte de verdade nem authority (DC-GA-041 · CONVERTER/REFINAR).

### Logic é plural

Na etapa Logic/AI do MAP-GA-02-A cabem rules, Functions, models, agents e
inference. Em 09-2026 o modelo da Orison concentrava cognição em LLM; a
arquitetura Palantir e a DR-03 exigem também rules, Functions, lógica
determinística, models e authority (CT-GA-010, contradição registrada em
[abertos-na-origem.md](../abertos-na-origem.md)).

### Na Elpis

Em 10-2026 a Elpis já registra, no `AGENTS.md` e no `ARCHITECTURE.md`, que
Function não concede mutation authority, que Agent identity é separada de
Execution Principal e que Permission é separada de Decision Authority. A
DC-GA-041 é coerente com esse registro; a DR-02 não o adjudica.

---

## Referência rápida

| Pergunta                         | Resposta da DR-02                       |
| -------------------------------- | --------------------------------------- |
| IA é uma camada ou stack nova?   | Não; capability integrada (F-GA-02-08)  |
| Agent pode ser fonte de verdade? | Não (DC-GA-041)                         |
| Agent cria authority?            | Não (MC-02-004)                         |
| Lógica é só LLM?                 | Não; rules, Functions, models também    |
| Onde fica o envelope concreto?   | DR-03/13                                |

---

## Relacionados

- [Loop funcional](loop-funcional.md) — a etapa Logic/AI no loop
- [Sistema convergente](sistema-convergente.md) — por que IA não vira stack
  paralela
