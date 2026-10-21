# Production

> **Propósito**: o gate técnico-operacional antes do First Loop Live — o que
> precisa estar validado, testado e medido para a capability entrar em operação
> real com risco controlado — e por que ele não prova uso.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-15, DC-GA-081 e
> PG-GA-04-05 (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Production é gate técnico-operacional, não evidência de uso: build, test e
release podem estar corretos e ainda não existir adoption (F-GA-04-15).

Linguagem: production, adoption e outcome são CANDIDATO; capability é NÃO
TRADUZIDO; Action e authority são TRADUZIDO.

---

## O conceito

### Production Readiness v0

Antes da live operation: state e logic válidos; Action ou operational path
válido; authority confirmada; credential scope adequado; failure e
reconciliation path testado; observability mínima; acesso e training do
operator prontos; baseline medida e registrada antes da intervenção (DC-GA-081
· ADAPTAR/ADICIONAR).

### PG-GA-04-05 · Production Readiness Gate

Antes do `First Loop Live`:

1. representation/state validada;
2. logic/proposal validada;
3. operational action path testado;
4. authority/approval confirmados;
5. credential ceiling compatível;
6. risk tier e Action contract onde aplicável;
7. technical reconciliation e failure path testados;
8. observability mínima pronta;
9. operator com acesso, contexto e training necessários;
10. rollback ou containment proporcional ao risco;
11. baseline do outcome medida e registrada antes do First Loop Live.

Regra de irreversibilidade: sem baseline registrada, o loop não entra em live,
salvo decisão explícita de que o outcome não requer before/after, e isso consta
no First Loop Contract. Execução em
`tasks/campo/implantacao/testar-prontidao-live.md`.

### Quem atesta cada item

Regra local da Elpis, não da fonte: os itens 1 a 7 dependem das peças da
Ontology e dos contracts da DR-03 (State Contract, fronteira Function/Action,
Action Contract, authority, credential ceiling, reconciliação). O gate de Campo
confere se os pareceres do `ontologista` existem, bastam e estão atuais; não os
reaplica. A fronteira Function/Action não valida a lógica: o item 2 pede
evidência própria contra as regras do loop. No caminho humano autorizado, sem
Action técnica, o item 7 testa o caminho institucional e a falha dele. O semantic owner legitima meaning, e o ator autorizado legitima a
mudança operacional.

### O que o gate não substitui

Observação da conversão, sobre o Closure Check: production readiness confere o
desenho e os testes da reconciliação; a reconciliação contínua no runtime
continua obrigatória depois do live (DC-GA-146, referência separada).

A falta de um gate comum que cubra technical reliability, authority,
reconciliation e safe operation está registrada como GP-GA-026
([abertos-na-origem.md](../abertos-na-origem.md)).

---

## Referência rápida

| Item do gate                 | Parecer de quem                           |
| ---------------------------- | ----------------------------------------- |
| 1 representation/state       | `ontologista` e o semantic owner          |
| 2 logic/proposal             | validação contra regras e casos do loop   |
| 3 operational action path    | `testar-mudanca-operacional` e teste      |
| 4 authority/approval         | `ontologista` (authority)                 |
| 5 credential ceiling         | `ontologista` (authority)                 |
| 6 risk tier, Action contract | `ontologista` (Action Contract)           |
| 7 reconciliation             | `ontologista`, ou teste do caminho humano |
| 8 a 10                       | evidência técnica e do operator           |
| 11 baseline                  | `outcome-evidence`, antes do live         |

I/O/C/R da fonte, Production Readiness: input artefatos validados + authority +
testes; output capability live com risco controlado; custo test, observability e
reconciliation; retorno esperado menos falha em operação real.

---

## Relacionados

- [Adoption](adoption.md) — o que production não prova
- [Outcome](outcome.md) — a baseline medida antes do live
- `kb/engenharia/ontologia/concepts/authority.md` — credential ceiling
