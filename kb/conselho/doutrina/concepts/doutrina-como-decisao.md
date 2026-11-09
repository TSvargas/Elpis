# Doutrina como sistema de decisão

> **Propósito**: quando um princípio é doutrina da Orison, como testá-lo e como
> tratar a exceção sem reescrevê-lo em silêncio.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-01.md`, DC-GA-010, DC-GA-023, F-GA-01-01,
> F-GA-01-13, GP-GA-004, PG-GA-01-02 e PG-GA-01-03 (Gate A, fechada em
> 26-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

A DR-01 não transfere a missão, a estrutura jurídica nem a tolerância financeira
da Palantir. Transfere uma arquitetura: a doutrina deve selecionar problemas e
contas, orientar alocação de recursos, restringir comportamento e aprender com
resultado. Doutrina que não muda decisão é narrativa.

---

## O conceito

### Só é doutrina o que muda decisão

Um princípio da Orison só é doutrina se alterar uma classe de decisões
observáveis; slogan sem consequência de decisão não entra na constituição
operacional (DC-GA-010 · CONVERTER/ADICIONAR). Um princípio é constitucional se
puder alterar seleção, alocação, arquitetura, recusa, prioridade ou horizonte
(F-GA-01-01).

O Doctrine Reality Test (PG-GA-01-02) pergunta, para cada princípio: que decisão
ele altera; que alternativa proíbe ou torna menos provável; que recurso ou custo
a Orison aceita por ele; que evidência o falsifica ou exige reabri-lo; e como se
saberá depois que ele deixou de governar comportamento. Sem respostas concretas,
o princípio é narrativa ou posicionamento, não doutrina operacional. Toda
doutrina admitida carrega sua própria condição de falsificação ou revisão. Task:
`tasks/conselho/doutrina/testar-doutrina.md`.

### Exceção explícita, não deriva

Founder discretion pode existir; o que não pode é uma exceção reescrever a
doutrina em silêncio e depois ser tratada como se sempre tivesse sido regra
(F-GA-01-13). O Founder pode autorizar exceção, que precisa ser explícita, ter
rationale e não alterar a doutrina; reincidência força a revisão do princípio
(DC-GA-023 · ADAPTAR/ADICIONAR). Em 09-2026 não havia mecanismo leve para
registrar exceção sem reescrever a constituição (GP-GA-004).

O Doctrine Exception Gate (PG-GA-01-03), diante de uma decisão material que
viola um princípio: identifica o princípio; registra a exceção e o rationale;
registra quem tem authority para a exceção; trata a decisão como exceção, não
como nova regra; e reabre o princípio se a exceção se repetir ou revelar
premissa errada. Task: `tasks/conselho/doutrina/tratar-excecao.md`. A DR-10
manda usar este gate, o trace de promoção e o Action Contract existentes como
memória de decisão, sem estrutura paralela, até a DR-11 consolidar
(DC-GC-10-015 · ADAPTAR · REFINAR, `kb/conselho/competencia-decisoria/`).

A implementação mínima na fonte era "decisão explícita no Notion; nenhum
committee, votação ou estrutura adicional". O Notion deixou de ser fonte da
verdade; por decisão do Nobel em 20-10-2026, o registro fica provisoriamente em
`artefatos/decisoes-doutrina.md`, até a Ontology em código recebê-lo. Continua sem
committee nem votação.

---

## Referência rápida

| Situação                                | Faça                                      |
| --------------------------------------- | ----------------------------------------- |
| Princípio novo ou declarado             | `/task:testar-doutrina`                   |
| Decisão material contraria um princípio | `/task:tratar-excecao`                    |
| A mesma exceção aparece de novo         | Reabrir o princípio, não empilhar exceção |

I/O/C/R da fonte para a exceção doutrinária: input decisão incompatível com
princípio; output exceção explícita ou revisão da doutrina; custo pequeno
overhead documental; retorno esperado evitar deriva silenciosa e preservar
rastreabilidade.

---

## Errado vs correto

**Errado:**

```text
Abrir uma exceção e, na próxima vez, citá-la como se fosse a regra.
```

**Correto:**

```text
Exceção registrada com princípio, rationale e quem autorizou; na segunda
ocorrência, o princípio é reaberto.
```

---

## Relacionados

- [Teoria da empresa](teoria-da-empresa.md)
- [Horizonte longo](horizonte-longo.md)
- `kb/conselho/constituicao/concepts/gates-constitucionais.md`
