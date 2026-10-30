# First loop

> **Propósito**: como o primeiro deployment começa pequeno: o menor
> decision/action loop que ainda importa, com success criterion acordado antes
> do build e só a Ontology que esse loop exige.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-03, F-GA-04-04,
> F-GA-04-25, MC-04-001, DC-GA-072, DC-GA-073 e PG-GA-04-01 (Gate A, fechada em
> 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

O first loop é scope compressor: o primeiro deployment começa pelo menor
decision/action loop que ainda seja importante, observável, acessível e
acionável (F-GA-04-03). Empresa inteira, departamento inteiro ou dataset inteiro
não são escopo inicial.

Linguagem: First Loop é o termo Orison da entrada TRADUZIDA "implantação /
deployment"; operator e outcome são CANDIDATO; sponsor, operational owner,
threshold e baseline não têm entrada no Léxico e ficam como termos da fonte.

---

## O conceito

### Scope compression

O first loop é deliberadamente pequeno: decisão concreta, operator,
before/after observável, dados acessíveis e Action limitada (MC-04-001 ·
CONVERTER/ADICIONAR).

### First Loop Contract v0

Todo deployment começa nomeando: problem/decision; operator; before state;
desired state; necessary data; representação mínima; logic path; operational
action path; authority; adoption evidence; outcome metric e horizon; success
criterion/threshold acordado ex ante com sponsor ou operational owner (DC-GA-072
· CONVERTER/ADICIONAR). O cartão está em
`artefatos/templates/implantacao/first-loop-contract.md`. "Contract" aqui é
contract operacional do loop, não o Contract jurídico das três unidades.

### Success criterion é ex ante

Outcome metric sem threshold acordado antes do build permite interpretação
retroativa e enfraquece `Hypothesis Falsified`. Todo first loop declara qual
resultado mínimo conta como sucesso, em que horizonte e com concordância do
sponsor ou do operational owner (F-GA-04-25).

### A Ontology cresce pelo problema

Modelar só os Object Types, Properties e Links necessários ao first loop; a
empresa inteira não é escopo inicial (F-GA-04-04). Expandir por failure ou pelo
próximo loop (DC-GA-073 · CONVERTER/ADICIONAR). É regra operacional sobre a
DR-03; a admissão continua no gate do `ontologista`
(`tasks/engenharia/ontologia/testar-admissao-object.md`).

### PG-GA-04-01 · First Loop Gate

Um primeiro loop só entra em deployment se responder: qual decisão ou problema
concreto; quem é o operator; qual before state observável; qual mudança de
estado desejada; quais dados mínimos são acessíveis no horizonte; se existe
operational action plausível; qual outcome será observado e em que horizonte;
qual threshold mínimo conta como sucesso e foi acordado com sponsor ou
operational owner. Sem respostas suficientes, reduzir escopo ou recusar o loop.
Execução em `tasks/campo/implantacao/testar-first-loop.md`.

### Da seleção ao first loop

A DR-01 encaminhou à DR-04 o Problem Fit como first-use-case e deployment
scope. A Selection Function devolve o primeiro loop candidato
(`tasks/comercial/venda/avaliar-problema-conta.md`); o First Loop Gate o
delimita. São avaliações distintas e não se fundem. A ligação comercial →
deployment sem requalificar do zero foi handoff da DR-04 para a DR-07, recebido
em `kb/comercial/venda/`: no percurso pago, o checkpoint de viabilidade
(PG-GC-07-03) fixa o threshold relativo à baseline antes do build, e o First
Loop Gate reaproveita essa evidência.

---

## Referência rápida

| Campo do contract  | Pergunta do gate                         |
| ------------------ | ---------------------------------------- |
| problem / decision | 1 · decisão ou problema concreto         |
| operator           | 2 · quem usa                             |
| before state       | 3 · estado observável antes              |
| desired state      | 4 · mudança desejada                     |
| necessary data     | 5 · dados mínimos acessíveis             |
| operational action | 6 · caminho plausível até mudar o estado |
| outcome / horizon  | 7 · o que se observa e quando            |
| success threshold  | 8 · mínimo acordado ex ante              |

I/O/C/R da fonte, First Loop Compression: input problem + operator + access +
desired state; output bounded deployment target; custo discovery e recusa de
escopo amplo; retorno esperado prova mais rápida, menos espaço de busca, rework
mais claro.

---

## Relacionados

- [Loop operacional](loop-operacional.md) — o lifecycle inteiro
- [Outcome](outcome.md) — o threshold contra o qual o loop é julgado
- `kb/engenharia/ontologia/concepts/linguagem-primitiva.md` — admissão de
  Object Type
