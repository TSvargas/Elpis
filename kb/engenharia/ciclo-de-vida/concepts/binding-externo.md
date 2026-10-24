# Binding externo

> **Propósito**: o que é um External Binding e por que um connector
> compartilhado não torna o binding compartilhado: a fronteira de Integration
> que liga lifecycles independentes sem fundi-los.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-06.md`, F-GA-06-08, F-GA-06-09,
> MC-06-003, DC-GA-120 e PG-GA-06-04 (Gate A, fechada em 01-10-2026)
>
> **Validado em**: 24-10-2026

---

## Visão geral

Integration preserva lifecycles independentes: o connector ou framework pode
ser compartilhado, mas endpoint, credential, mapping, external contract e
failure behavior permanecem do binding (F-GA-06-08). Interoperability não
colapsa ownership: sincronizar duas representações ou dois sistemas não cria um
lifecycle único (F-GA-06-09).

Linguagem: integration é TRADUZIDO e vai sempre qualificado: Integration
(stage do macro), External Binding (artifact) ou camada Access/Integration.
Aqui o assunto é o artifact.

---

## O conceito

### Os dois registros

- **MC-06-003 · Integration Boundary** (CONVERTER · REFINAR): o integration
  binding liga lifecycles independentes. Mecanismos de integração
  compartilhados podem ser Orison-owned; endpoint, credential, mapping e
  contract concretos permanecem binding-specific.
- **DC-GA-120 · External Binding** (CONVERTER · ADICIONAR): endpoint,
  credential, mapping e external contract permanecem binding-specific mesmo
  quando o framework de connector é compartilhado.

### PG-GA-06-04 · Integration Boundary Gate

É Integration Binding se:

1. conecta lifecycles independentes;
2. o endpoint ou sistema externo continua existindo separadamente;
3. credentials e contracts externos permanecem próprios;
4. failure e reconciliation atravessam a boundary.

Shared connector ≠ shared binding (regra do gate). Execução em
`tasks/engenharia/ciclo-de-vida/classificar-artifact.md`, quando o papel é
Access/Integration ou o escopo é External Binding.

---

## Na Elpis

Leitura da conversão, não da fonte. Cada entrada de
`artefatos/contracts/INTEGRATION_CONTRACTS.yaml` é um binding: o id
`{sistema}-{conta}` já separa a conta, e a credencial entra só por nome de
variável. O servidor MCP ou o wrapper de CLI que a entrada usa pode ser
compartilhado entre bindings, como o connector da fonte. O scope da credencial
de cada binding segue o credential ceiling da DR-05 (DC-GA-098); security e
policies por classe de lifecycle são da DR-13.

---

## Referência rápida

| Peça                         | Compartilhável? | Dono do lifecycle           |
| ---------------------------- | --------------- | --------------------------- |
| Connector ou framework       | sim             | Orison ou fornecedor        |
| Endpoint e external behavior | não             | dono do sistema externo     |
| Credential                   | não             | binding (scope ≤ delegação) |
| Mapping e external contract  | não             | binding                     |
| Failure e reconciliation     | não             | atravessa a boundary        |

I/O/C/R da fonte, Integration Boundary: input lifecycle externo; output binding
controlado; custo manutenção contra mudança externa; retorno esperado
interoperability sem acoplamento falso.

---

## Relacionados

- [Ownership e stewardship](ownership-e-stewardship.md) — o external system
  lifecycle na Ownership Stack
- `kb/engenharia/ontologia/concepts/authority.md` — credential ceiling
- `kb/engenharia/ontologia/concepts/reconciliacao.md` — reconciliation de
  Action externa
