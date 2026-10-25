# Três eixos

> **Propósito**: classificar um artifact material sem confundir o que ele faz,
> de qual realidade ele depende e quem assume o futuro dele: o Three-Axis
> Artifact Model e o Artifact Classification Gate.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-06.md`, F-GA-06-01 a 03, F-GA-06-07,
> DC-GA-113, DC-GA-114, DC-GA-121, MAP-GA-06-A e PG-GA-06-01 (Gate A, fechada
> em 01-10-2026)
>
> **Validado em**: 24-10-2026

---

## Visão geral

Artifact type ≠ semantic scope ≠ lifecycle ownership. Um Object Type, uma
Function, uma Action, um Operational ou Execution Workflow, uma integration ou
uma application não é "produto" nem "projeto" pela aparência. A classificação
pede três eixos independentes (Executive adjudication).

Linguagem: product é CANDIDATO e vai sempre qualificado; Object Type, reuse,
lifecycle ownership, configuration e Policy são CANDIDATO; application é NÃO
TRADUZIDO; "workflow" na fonte vale para Operational e Execution Workflow.

---

## O conceito

### O tipo não decide nada sozinho

O tipo técnico não determina ownership: Object, Function, Action, workflow (a
fonte não qualifica), app ou connector pode existir em scopes e lifecycles
diferentes (F-GA-06-01). O estado de productization é ortogonal à arquitetura:
um artifact pode ser local, reused, packaged, domain-shared ou centrally
maintained sem mudar de tipo (F-GA-06-02). Por isso são necessários três eixos,
que separam "o que é", "para quem vale" e "quem paga o futuro" (F-GA-06-03).

- **DC-GA-113 · Three-Axis Artifact Model** (ADAPTAR · ADICIONAR): todo
  artifact material será classificável por `Architectural Role × Semantic
  Scope × Lifecycle/Stewardship`.
- **DC-GA-114 · Artifact Type ≠ Productization State** (CONVERTER ·
  ADICIONAR): o tipo técnico não autoriza inferir local, shared ou
  productized.

### MAP-GA-06-A · Three-Axis Artifact Model (reproduzido da fonte)

```text
AXIS A · ARCHITECTURAL ROLE
Access/Integration · Representation/State · Logic
Authority/Action · Application/Workflow · Tooling/Deployment

×

AXIS B · SEMANTIC SCOPE
Shared Orison Mechanism
Domain Pattern
Customer Instantiation
External Binding
Temporary/Deployment-specific

×

AXIS C · LIFECYCLE / STEWARDSHIP
Orison Shared Lifecycle
Orison Domain Lifecycle
Orison Customer-Specific Technical Stewardship
Customer Semantic/Operational Authority
External/System Owner
Temporary Deployment Owner
```

Regra da fonte: nenhum eixo determina automaticamente os outros.

### Configuração é modo de autoria

Configuration descreve como o artifact foi escrito, não a natureza econômica
dele: um campo configurável pode materializar threshold, policy ou authority
muito específicos do cliente (F-GA-06-07).

- **DC-GA-121 · Configuration is Authoring Modality** (CONVERTER · REFINAR):
  configuração não é lifecycle class; o valor configurado herda o semantic
  scope e a authority próprios.

A tensão entre configuração "leve" e lógica institucional pesada (CT-GA-036)
está em [abertos-na-origem](../abertos-na-origem.md).

### PG-GA-06-01 · Artifact Classification Gate

Para qualquer artifact material:

1. Qual Architectural Role ele cumpre?
2. Qual Semantic Scope ele carrega?
3. Quem possui semantic authority?
4. Quem possui operational authority, quando aplicável?
5. Quem mantém tecnicamente?
6. Quem absorve incompatibilidade e external change?
7. Quem decide deprecation?

Não classificar por filename, language, package ou stage de origem (regra do
gate). Execução em `tasks/engenharia/ciclo-de-vida/classificar-artifact.md`.

---

## Na Elpis

Leitura da conversão, não da fonte. Os ativos da Elpis (KBs, tasks,
Execution Workflows, scripts, agentes) também são artifacts, e não são
uniformes: a classificação por grupo, com evidência, está em
`artefatos/ativos/classificacao-tres-eixos.md`. A maior parte é
Tooling/Deployment, Shared Orison Mechanism e Orison Shared Lifecycle; há um
registro temporário com papel de Representation/State, grupos temporários,
uma ligação com os runtimes que é External Binding e cópias sem mantenedor.
O gatilho do campo por ativo está em `artefatos/diretriz-de-criacao.md`.

---

## Referência rápida

| Eixo | Pergunta                         | Não confundir com            |
| ---- | -------------------------------- | ---------------------------- |
| A    | O que o artifact faz no sistema? | onde nasceu ou como se chama |
| B    | De qual realidade ele depende?   | quanto é reutilizado         |
| C    | Quem assume contract e futuro?   | quem criou ou quem edita     |

I/O/C/R da fonte, Three-Axis Classification: input artifact + semantics +
context; output role, scope e stewardship explícitos; custo disciplina de
classificação; retorno esperado menos category error e orphan artifacts.

---

## Relacionados

- [Ownership e stewardship](ownership-e-stewardship.md) — o eixo C em rights
- [Escopos](escopos.md) — o eixo B: shared, domain, customer e binding
- `kb/engenharia/arquitetura/concepts/tipo-e-ciclo-de-vida.md` — os dois eixos
  da DR-02 (MAP-GA-02-D), que a DR-06 fecha
