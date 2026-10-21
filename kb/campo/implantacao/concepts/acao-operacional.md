# Ação operacional

> **Propósito**: como uma recommendation chega a quem muda o estado real: a
> ação operacional autorizada, que pode ou não ser uma Action técnica, e a
> mudança mínima de Operational Workflow que o outcome exige.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-11 a F-GA-04-14,
> MC-04-005, DC-GA-078, DC-GA-079, DC-GA-080, MAP-GA-04-E e PG-GA-04-04 (Gate
> A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Orison Action ≠ operational action. Uma Action técnica é uma implementação
possível; a transformation também fecha por um humano autorizado que recebe a
recommendation e muda o mundo por um processo institucional externo
(F-GA-04-11).

Linguagem: Action é TRADUZIDO (mutação técnica governada, DR-03); workflow vai
sempre qualificado: Operational Workflow é o processo real do cliente, Execution
Workflow é a orquestração digital da Elpis e da Umbrella. capability é NÃO
TRADUZIDO.

---

## O conceito

### Output precisa alcançar authority

Dashboard, app ou recommendation só contribui causalmente se chega a um ator ou
mecanismo capaz de mudar o estado relevante (F-GA-04-12). O requisito é ação
operacional legítima, não necessariamente uma Action técnica; o contract do
deployment declara quem ou que mecanismo realmente muda o estado (MC-04-005 ·
CONVERTER/ADICIONAR).

### Operational action path obrigatório

Todo first loop declara como a recommendation ou proposal alcança o ator ou
mecanismo com authority para mudar o estado; Action técnica é opcional
(DC-GA-078 · CONVERTER/ADICIONAR).

### MAP-GA-04-E · Operational Action (reproduzido da fonte)

```text
LOGIC / RECOMMENDATION
        ↓
AUTHORIZED OPERATIONAL ACTION
   ├─ technical Action executed by system
   ├─ human approves → system executes
   └─ human acts through institutional/external process
        ↓
REAL STATE CHANGE
```

### Operational Workflow ≠ Execution Workflow

Adoption ocorre no Operational Workflow real. A Umbrella pode executar ou
assistir partes dele, mas o Execution Workflow não substitui automaticamente a
rotina humana (F-GA-04-13). Cada Execution Workflow relevante declara que
partes do Operational Workflow observa, recomenda, executa ou deixa humanas, e
qual authority envelope governa cada transição (DC-GA-080 ·
CONVERTER/ADICIONAR).

Na Elpis, por decisão do Nobel em 21-10-2026: a obrigação de mapping já vale
para todo Execution Workflow relevante; a mudança no molde de workflow fica
ADIADA até o primeiro que observar, recomendar ou executar parte de um
Operational Workflow, interno ou de cliente. Em 10-2026 nenhum workflow da Elpis
faz isso.

### Fidelidade ao Operational Workflow não é conservação

Preservar uma rotina existente é desejável quando ela funciona; se o processo
atual causa o problema, mudar o Operational Workflow com autorização é parte
legítima do deployment (F-GA-04-14). A regra antiga de conservação deixa de ser
absoluta e vira Minimum Necessary Operational Change: preservar o Operational Workflow
quando não bloqueia o outcome e alterar só os passos causalmente necessários,
sob owner e authority explícitos (DC-GA-079 · ADAPTAR/SUBSTITUIR).

### PG-GA-04-04 · Minimum Necessary Operational Change

1. O Operational Workflow atual já permite produzir outcome com a capability? Sim,
   preservar; não, localizar o passo causal que bloqueia.
2. Qual é a menor mudança operacional necessária?
3. Quem possui authority para aprová-la?
4. Como a adoption será observada?

Evitar tanto o redesign por entusiasmo quanto conservar processo ruim por
princípio. Execução em `tasks/campo/implantacao/testar-mudanca-operacional.md`.

### Pendências recebidas

A DR-04 trata a mudança do Operational Workflow (DC-GA-079, CT-GA-020) sem
citar HP-GA-002 nem CT-GA-001, ambas da DR-00.1 (a DR-01 encaminhou CT-GA-001
à DR-04), que seguem abertas na KB `constituicao`.

---

## Referência rápida

| Caminho até o estado real             | Quem muda o estado             |
| ------------------------------------- | ------------------------------ |
| Action técnica executada pelo sistema | o sistema, sob Action Contract |
| Humano aprova, sistema executa        | o sistema, depois do APPROVE   |
| Humano age por processo institucional | o humano autorizado            |

Quando há Action técnica, os gates da DR-03 valem (`testar-action-contract`,
`testar-authority`).

---

## Relacionados

- [Adoption](adoption.md) — o uso no Operational Workflow
- `kb/engenharia/ontologia/concepts/function-e-action.md` — Function → Action
  e o Action Contract
- `kb/engenharia/ontologia/concepts/engine-e-toolchain.md` — Operational × Execution Workflow nas duas
  identidades (DC-GA-070)
