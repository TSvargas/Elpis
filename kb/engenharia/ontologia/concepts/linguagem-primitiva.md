# Linguagem primitiva

> **Propósito**: as primitivas mínimas da Ontology Orison, a identidade
> estável que as sustenta e a regra de modelar por loop, não pela empresa
> inteira.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, DC-GA-049, DC-GA-050, DC-GA-066,
> DC-GA-068, MC-03-001, F-GA-03-04, F-GA-03-05, F-GA-03-18, F-GA-03-21,
> F-GA-03-22 e PG-GA-03-01 (Gate A, fechada em 29-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A Orison passa a ter uma linguagem mínima para representar realidade operacional
e uma regra de crescimento: só se modela o que um loop observável de decisão e
Action precisa.

Linguagem: Object, Object Type, Property, Link e State são CANDIDATO no Léxico
e aparecem aqui como linguagem de análise; não usar "objeto" para qualquer
registro interno da Orison. Function e Action são TRADUZIDO. "primitive" é NÃO
TRADUZIDO; aqui se diz primitiva da linguagem. `Connections` vai qualificado.

---

## O conceito

### Primitive Language v0

Linguagem mínima (DC-GA-049 · CONVERTER/ADICIONAR):
`Object Type · Object · Property · Link · State · Function ·
Action-Mutation-Writeback · Authority Contract · History/Feedback · Lifecycle`.

Object Type ≠ Object: schema e classificação ficam separados da instância
operacional (F-GA-03-04).

### Identidade estável

Sem chave estável não há relação confiável entre edits, links, history e
reconciliação (F-GA-03-05). Todo Object operacional precisa de identidade
estável suficiente ao seu lifecycle, reusando a disciplina de upsert por chave
da Elpis e das idempotency keys da Controladoria (DC-GA-050 ·
CONVERTER/REFINAR). Constraint preservada para a implementação pós-Gate: na
Ontology em código, a identidade de Object ou Resource usa ID imutável próprio; filename e
título são labels mutáveis.

### Estado tipado, não o backend da Palantir

A Orison precisa de estado operacional tipado capaz de combinar fatos vindos de
source, estado derivado e estado local autorizado. Converte-se a função, não o
backend: OSv2, Funnel, materializations e a arquitetura de indexação não entram
como requisito (MC-03-001 · ADAPTAR/ADICIONAR).

### Crescer por loop

A Ontology cresce por loop, não pela empresa inteira: modelar primeiro o mínimo
de um loop observável de Function, decisão e Action; expandir sem loop produz
taxonomy debt (F-GA-03-21). Digital twin completo não é requisito; a
representação basta quando serve às decisões e Actions escolhidas (F-GA-03-22).
Modelar a empresa inteira de antemão é DESCARTAR (DC-GA-066), razão em
[abertos-na-origem.md](../abertos-na-origem.md). A DR-04 torna isso regra
operacional do deployment: modelar só os Object Types, Properties e Links do
first loop e expandir por failure ou pelo próximo loop (F-GA-04-04, DC-GA-073;
`kb/campo/implantacao/concepts/first-loop.md`).

### PG-GA-03-01 · Object Admission Gate

Antes de criar um Object Type: qual loop precisa dessa representação; que
entidade ou evento real ela representa; que chave permanece estável; que
Properties o loop precisa e quais são só curiosidade; que Links mudam decisão ou
Action; quem tem legitimidade semântica para validar o significado. Sem loop ou
semantic owner, não modelar ainda. Execução em
`tasks/engenharia/ontologia/testar-admissao-object.md`, cartão em
`artefatos/templates/ontologia/object-type.md`.

### Connections·Relações vira candidato a Link tipado

Relações entre Objects, departamentos e processos podem virar Links tipados; o
antigo mapa 360 vira possível input sem virar camada chamada Connections
(F-GA-03-18). Preserva-se o conteúdo causal do mapa como relações entre Objects
quando útil, não `Connections` como camada (DC-GA-068 · ADAPTAR/REFINAR;
HP-GA-018 em [abertos-na-origem.md](../abertos-na-origem.md)).

---

## Referência rápida

| Pergunta de admissão       | Sem resposta             |
| -------------------------- | ------------------------ |
| Que loop precisa?          | Não modelar ainda        |
| Que chave é estável?       | Sem state confiável      |
| Que Properties o loop usa? | Curiosidade fica de fora |
| Quem é o semantic owner?   | Não modelar ainda        |

I/O/C/R da fonte, Typed Operational State: input sources + semântica +
identidade; output contexto persistente e consultável; custo modelagem e
manutenção semântica; retorno esperado menos reconstrução de contexto e decisões
consistentes.

---

## Relacionados

- [Estado e fonte](estado-e-fonte.md) — State Contract por Property
- [Protocolo](protocolo.md) — onde as primitivas entram no loop
