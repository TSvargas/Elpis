# Sistema de campo

> **Propósito**: o que substitui `Elpis = FDE`: o Field System, combinação de
> funções do cliente, do humano Orison, do sistema Orison e da Productization
> Function, e por que FDE vira função e não cargo.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-05.md`, F-GA-05-01 a 03, F-GA-05-24,
> DC-GA-091 a 093, DC-GA-109, DC-GA-110, MC-05-008, MAP-GA-05-A, MAP-GA-05-B e
> a executive adjudication (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A DR-05 elimina a equivalência `Elpis = FDE` da Ground Truth. O mecanismo
Palantir é maior: realidade e instituição do cliente, função de campo ou
consultiva, função de engenharia, função de Productization e o sistema
compartilhado. A Elpis/Umbrella pode absorver uma parcela crescente de
Engineering e Productization e assistir a função de campo (quanto, a HP-GA-028
manda medir), mas não possui por si só access,
semantic legitimacy, organizational authority, trust nem adoption.

Linguagem: FDE é TRADUZIDO no Léxico como Field System e aposentado como
vocabulário Orison; aparece aqui só citado. Deployment Strategist e FDSE/Delta
são REJEITADO. capability é NÃO TRADUZIDO; adoption é CANDIDATO;
Productization é TRADUZIDO (consolidação de obrigações); core é TRADUZIDO
como Shared Mechanism · Shared Capability · Domain Pattern, conforme o escopo,
e aparece só citado da fonte.

---

## O conceito

### FDE é função híbrida, não cargo

Na Palantir, field work combina delivery e aquisição de informação
operacional; a Orison converte a função, não títulos como FDE, DS ou Delta
(F-GA-05-01). Campo compra informação que o core não possui: problema real,
constraints institucionais, semantics e operator behavior (F-GA-05-02).
Nenhum actor Orison sozinho fecha o deployment: cliente, humano Orison e
sistema têm inputs e decision rights diferentes e não intercambiáveis
(F-GA-05-03).

- **DC-GA-091 · FDE vira função, não cargo** (ADAPTAR · ADICIONAR): a Orison
  não cria job title FDE por analogia; converte funções causais.
- **DC-GA-092 · `Elpis = FDE` é substituído** (ADAPTAR · SUBSTITUIR):
  `Field System = Client Institutional Functions + Orison Human + Orison
  System + Productization Function`. Elpis/Umbrella é subset sistemático.
- **DC-GA-093 · Three Functions v0** (CONVERTER · ADICIONAR): preservar
  `Consultative/Field · Engineering · Productization` como funções. Não
  implicam três departamentos nem três pessoas.

### MAP-GA-05-A · Field System Orison (reproduzido da fonte)

```text
CLIENT REALITY
problems · workflows · data · constraints · operators
        ↓
CLIENT INSTITUTIONAL FUNCTIONS
access · semantic legitimacy · authority · adoption
        ↕
ORISON HUMAN · CONSULTATIVE/FIELD
observe · ask · frame · negotiate · interpret · challenge
validate with client · facilitate change
        ↕
ORISON SYSTEM · ENGINEERING ASSISTANCE/EXECUTION
represent · integrate · formalize · build · test
execute delegated Actions · monitor · document · accumulate
        ↓
LOCAL OUTCOME + FIELD LEARNING
        ↓
PRODUCTIZATION FUNCTION
recognize pattern · separate invariant · test reuse
decide whether future lifecycle is worth centralizing
```

### MAP-GA-05-B · Three Functions (reproduzido da fonte)

```text
CONSULTATIVE / FIELD
problem · workflow · decision · data · user · adoption

ENGINEERING
representation · integration · logic · Action
production · reliability · reconciliation

PRODUCTIZATION
recurrence · invariant · abstraction · interface
reuse test · lifecycle decision · maintenance
```

Regra do mapa: functions ≠ departments ≠ headcount.

### MC-05-008 · AI-Assisted Field Work

ADAPTAR · SUBSTITUIR. Substituir a tese `Elpis = FDE` por `Elpis/Umbrella =
system component of the field/deployment function`. Ela comprime technical
build, reasoning assistance, execution, testing, monitoring, documentation e
learning capture; não substitui customer legitimacy nem todo judgment humano.

### Cargos e agentes não espelham a Palantir

First Orison hires não se derivam de job titles Palantir; staffing segue o
residual de trabalho observado depois da automação real, e a decisão é das
DR-10/12 (F-GA-05-24).

- **DC-GA-109 · Fixed FDE/DS/Product staffing model**: ADIAR. Gatilho: volume
  real de deployments revelar classes recorrentes de trabalho que não cabem
  economicamente no Founder/Umbrella atual; adjudicação organizacional na
  DR-10 e econômica na DR-12.
- **DC-GA-110 · Agent classes espelhando FDE/DS/Product**: DESCARTAR. Razão:
  job titles não são boundaries técnicas; criar agents por analogia
  cristalizaria uma org chart externa. Premissa de reabertura: uma função
  operacional estável exigir contract, tool e context próprios
  independentemente do nome humano.

Na Elpis, a DC-GA-110 entra no critério de agente da diretriz de criação; agent
é NÃO TRADUZIDO e não é o agente da Elpis, papel dono de tasks.

---

## Referência rápida

I/O/C/R da fonte:

- Field/Consultative Function: input client reality + ambiguity +
  stakeholders; output problem, meaning, constraints e adoption
  understanding; custo Founder/human time + relationship work; retorno
  esperado evita construir sistema correto para problema errado.
- Engineering Function: input validated context + protocol/toolchain; output
  representation, actions e live capability; custo build, debug e runtime
  effort; retorno esperado operational capability e reusable technical
  learning.

Tensão e hipóteses (CT-GA-024, HP-GA-029, HP-GA-030) em
[abertos-na-origem](../abertos-na-origem.md).

---

## Relacionados

- [Cliente, humano e sistema](cliente-humano-sistema.md) — a fronteira que a
  DR-05 adjudica
- [Codificabilidade](codificabilidade.md) — o que vai para o sistema
- `kb/engenharia/arquitetura/concepts/nomes-e-fronteiras.md` — `Elpis = FDE`
  como nome que a DR-02 encaminhou
