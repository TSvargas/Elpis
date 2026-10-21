# Adoption

> **Propósito**: o que conta como adoption num deployment — mudança de rotina
> observável, provada por uso real repetido no Operational Workflow — e o gate
> que separa uso real de training, checklist ou capability só disponível.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-16, MC-04-006,
> DC-GA-082 e PG-GA-04-06 (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Adoption é mudança de rotina observável. Training, trust, usability e fit com
incentivos e rituais são inputs; uso real repetido é a evidência (F-GA-04-16).
Production não prova adoption, e adoption não prova outcome: são fronteiras
separadas (F-GA-04-02).

Linguagem: adoption, operator e production são CANDIDATO; capability é NÃO
TRADUZIDO; workflow vai qualificado (Operational Workflow, o processo real do
cliente).

---

## O conceito

### Production → Adoption

Production capability só vira deployment adotado por uso real repetido no
Operational Workflow. Training é input, não prova de adoption (MC-04-006 ·
CONVERTER/ADICIONAR).

### O que é "adotado"

"Adotado" exige uso real repetido no Operational Workflow por um período ou
contexto suficiente; training, completion e checklist não bastam (DC-GA-082 ·
CONVERTER/ADICIONAR). Em 09-2026 não havia definição operacional de "adotado"
(GP-GA-027, [abertos-na-origem.md](../abertos-na-origem.md)).

### PG-GA-04-06 · Adoption Gate

Adoption exige evidência de uso em operação real:

1. quem usa?
2. em qual Operational Workflow?
3. com que frequência ou evento?
4. por quanto tempo ou quantas ocorrências?
5. existe workaround paralelo que neutraliza a capability?
6. o comportamento ou a decisão realmente mudou?

Training concluído ≠ adoption. Execução em
`tasks/campo/implantacao/testar-adoption.md`.

### Declarar antes, provar depois

O First Loop Contract declara antes do build qual adoption evidence vai contar
(DC-GA-072). O cartão `artefatos/templates/implantacao/adoption-evidence.md`
registra as seis respostas ao longo do período; a forma do cartão é regra local
da Elpis, ancorada em DC-GA-082 e GP-GA-027. O marco `Adopted` do Time Model
(DC-GA-085) depende desse registro.

### O que fica para a DR-05

A DR-05 volta à adoption pelo lado de quem a possui: a mudança de comportamento
é do cliente, e a Orison facilita, treina, mede e ajusta. Entra na conversão
dela, uma unidade por vez. Desde a DR-04, o operator já é função do cliente
(F-GA-04-27).

---

## Referência rápida

| Pergunta             | Evidência que responde                         |
| -------------------- | ---------------------------------------------- |
| Quem usa             | operator nomeado, do lado do cliente           |
| Em qual workflow     | o Operational Workflow real, não o Execution   |
| Frequência ou evento | registro de uso por ocorrência                 |
| Duração              | período ou número de ocorrências               |
| Workaround paralelo  | caminho antigo em uso que neutraliza o novo    |
| Mudança real         | decisão ou comportamento diferente do baseline |

I/O/C/R da fonte, Adoption: input capability live + fit com operator e
Operational Workflow; output uso de rotina; custo training, trust, iteração e
mudança; retorno esperado a capability passa a influenciar comportamento.

---

## Relacionados

- [Production](production.md) — o gate que vem antes
- [Outcome](outcome.md) — o que adoption ainda não prova
- [Ação operacional](acao-operacional.md) — Operational × Execution Workflow
