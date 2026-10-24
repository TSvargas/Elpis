# Dois ciclos

> **Propósito**: por que `Product → Integration → Project` não é um lifecycle
> causal único: o Deployment Lifecycle e o Artifact Lifecycle correm juntos, o
> macro fica como organização administrativa, e o Project pode fechar sem
> deixar artifact órfão.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-06.md`, F-GA-06-18 a 22, DC-GA-128 a
> 133, MAP-GA-06-D, MAP-GA-06-F e PG-GA-06-07 (Gate A, fechada em 01-10-2026)
>
> **Validado em**: 24-10-2026

---

## Visão geral

O macro pode sobreviver para organizar e criar, mas o sistema real tem dois
lifecycles simultâneos (diagrama da Executive adjudication em
[index](../index.md)); o Project pode terminar, e o stewardship técnico não
termina junto. Project lifecycle e Artifact lifecycle
são diferentes (F-GA-06-18). O Product lifecycle recebe signal do campo o tempo
todo: não é etapa única antes de Integration (F-GA-06-19). Integration é a
instanciação do first loop, não "toda customização" (F-GA-06-20). Project é
envelope de execução, não categoria de ownership: o que nasce nele pode ficar
local, virar Domain Pattern ou Shared Capability (F-GA-06-21). Depois do
outcome, representation, integrations, Actions e logic podem exigir
maintenance, semantic revalidation e change: Operação/Evolução é lifecycle
persistente (F-GA-06-22).

Linguagem: product é CANDIDATO e aqui é o stage do macro; Integration é o
stage (TRADUZIDO); adoption e outcome são CANDIDATO; capability é NÃO
TRADUZIDO.

---

## O conceito

### Dual Lifecycle

- **DC-GA-133 · Dual Lifecycle Architecture** (CONVERTER · ADICIONAR):
  separar Deployment Lifecycle de Artifact Lifecycle; o field learning liga os
  dois.

### MAP-GA-06-D · Dual Lifecycles (reproduzido da fonte)

```text
DEPLOYMENT LIFECYCLE
First Loop
→ Integration / Instantiation
→ Project / Build
→ Live
→ Adoption
→ Outcome
→ Operation / Expansion

                  ↕ field learning

ARTIFACT LIFECYCLE
Local Artifact
→ Reuse Signal
→ Invariant
→ Package / Domain Pattern
→ Promotion Candidate
→ Shared Lifecycle when justified
→ Maintain / Evolve / Deprecate
```

### O macro redefinido

- **DC-GA-128** (ADAPTAR · REFINAR): `Product → Integration → Project`
  sobrevive só como macro administrativo e de criação; não é arquitetura
  causal nem taxonomia de ownership. Cada stage tem definição estreita, e o
  Deployment Lifecycle da DR-04 atravessa o macro.
- **DC-GA-129 · Product stage** (ADAPTAR · REFINAR): organiza offerings, shared
  capabilities e domain patterns disponíveis para instanciação; não é "a
  plataforma inteira" nem prova de shared ownership.
- **DC-GA-130 · Integration stage** (ADAPTAR · REFINAR): resolve a prontidão
  do first loop, os bindings de fonte e externos, o setup semântico e de fonte,
  as dependências de authority e access e a instanciação mínima do cliente.
- **DC-GA-131 · Project stage** (ADAPTAR · REFINAR): executa o Deployment
  Lifecycle (build, validate, live, adoption, outcome, learning); o artifact
  não herda classe de lifecycle por ter nascido no Project.
- **DC-GA-132 · Project closure ≠ Stewardship closure** (CONVERTER ·
  ADICIONAR): depois do Project, os artifacts técnicos customer-specific seguem
  em operation e evolution conforme o stewardship contract.

### MAP-GA-06-F · Product → Integration → Project · Final Verdict (reproduzido da fonte)

```text
PRODUCT
available shared capabilities + domain patterns + offering package
        ↓
INTEGRATION
first-loop readiness + bindings + customer instantiation
        ↓
PROJECT
deployment execution through adoption/outcome/learning
        ↓
OPERATION / EVOLUTION
persistent technical stewardship + semantic revalidation + next loops
```

Nota da fonte: Operation/Evolution é lifecycle persistente, não
necessariamente novo departamento ou stage.

### PG-GA-06-07 · Project Closure / Stewardship Handoff

Antes de encerrar o Project:

1. Outcome e learning do deployment fechados conforme a DR-04?
2. Todos os artifacts classificados nos três eixos?
3. Os artifacts customer-specific têm technical steward?
4. As decisões de promoção shared/domain estão registradas?
5. Bindings, runbooks e caminhos de reconciliation têm owner?
6. O caminho de operation e evolution está explícito?

O Project pode fechar; artifact órfão não (regra do gate). Execução em
`tasks/campo/implantacao/testar-encerramento.md`. Tensões CT-GA-031 e CT-GA-034
e hipóteses HP-GA-034 e HP-GA-035 em [abertos](../abertos-na-origem.md).

Observação da conversão: DC-GA-090, HP-GA-022, 023 e 027 (DR-04) seguem
abertos; a DR-06 trata os temas em DC-GA-128 a 132 sem citar os IDs. O
horizonte de outcome maior que o Project (WI-GA-01) entra com o Closure Check.

---

## Referência rápida

| Stage do macro | Faz                                       | Não é                     |
| -------------- | ----------------------------------------- | ------------------------- |
| Product        | organiza o que está disponível            | prova de shared ownership |
| Integration    | instancia o first loop                    | toda customização         |
| Project        | executa o Deployment Lifecycle            | categoria de ownership    |
| Operation      | stewardship, revalidação e próximos loops | stage obrigatório         |

I/O/C/R da fonte, Dual Lifecycle: input deployment + artifacts; output
fechamento e handoff claros; custo overhead pequeno de tracking; retorno
esperado o Project fecha sem abandonar obrigações futuras.

---

## Relacionados

- `kb/campo/implantacao/concepts/macro-e-implantacao.md` — o macro na DR-04
- `kb/campo/implantacao/concepts/loop-operacional.md` — o Deployment Lifecycle
- [Produtização](produtizacao.md) — o Artifact Lifecycle até a promoção
