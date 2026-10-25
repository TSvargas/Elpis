# Cobertura institucional

> **Propósito**: as quatro funções institucionais que um deployment precisa ter
> cobertas, sempre do lado do cliente, e por que fechar contrato, conectar e ter
> acesso são coisas diferentes.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, F-GA-04-05, F-GA-04-06,
> F-GA-04-07, F-GA-04-27, MC-04-002, DC-GA-074, DC-GA-075, MAP-GA-04-C,
> PG-GA-04-02 e PG-GA-04-03 (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Quatro funções institucionais precisam estar cobertas, não quatro cargos:
sponsorship, operational ownership, data/semantic legitimacy e operator
validation/adoption. Numa PME, uma pessoa pode cobrir várias (F-GA-04-05).

Linguagem: operator e adoption são CANDIDATO; integration é TRADUZIDO como
stage do macro (Integration), distinto da "integração" da Elpis, o registro de
MCP, CLI e API que o Léxico chamaria de External Binding.

---

## O conceito

### As funções pertencem ao cliente

Sponsorship, Operational Ownership, Data/Semantic Authority e Operator são
funções da instituição transformada. A Orison pode elicitar, formalizar,
aconselhar e construir; não pode ocupar essas funções e depois validar a
própria representação, authority ou adoption (F-GA-04-27).

### MAP-GA-04-C · Actor Coverage Map (reproduzido da fonte, em linhas)

```text
SPONSORSHIP              legitima iniciativa / priority / resources
OPERATIONAL OWNERSHIP    define aceitabilidade, prioridade e mudança no processo
DATA + SEMANTIC AUTHORITY legitima acesso, meaning, definitions e exceptions
OPERATOR                 valida usabilidade e incorpora a capability à rotina
```

Uma pessoa do cliente pode cobrir várias funções; nenhuma função crítica pode
ficar órfã, e a Orison não ocupa nenhuma das quatro em nome do cliente.
capability é NÃO TRADUZIDO.

### Actor Coverage v0

Exigir cobertura funcional de `Sponsor · Operational Owner · Data/Semantic
Authority · Operator`, sem exigir quatro pessoas distintas; as quatro funções
pertencem ao cliente ou à instituição-alvo (DC-GA-074 · ADAPTAR/ADICIONAR). O
cartão está em `artefatos/templates/implantacao/actor-coverage.md`.

### Quatro authorities que não se implicam

Authority to buy ≠ access ≠ semantic authority ≠ workflow authority (sobre o
Operational Workflow): fechar contrato não desbloqueia dados, meaning nem
mudança operacional (F-GA-04-06). Connector técnico ≠ direito de conectar:
tooling comprime setup, mas credentials, consent, network, data ownership e
access continuam dependentes da instituição (F-GA-04-07). A Integration preserva
onboarding e access, separando connector e tooling do direito institucional;
contract assinado é necessário comercialmente, não suficiente operacionalmente
(MC-04-002 · CONVERTER/REFINAR).

### Prontidão do loop, não da conta inteira

O gate binário atual da Integration é preservado só para as dependências do loop
que vai entrar em build; não exigir de antemão acessos, meanings ou PRDs de
loops futuros (DC-GA-075 · ADAPTAR/REFINAR).

### PG-GA-04-02 · Actor Coverage Gate

Antes de build: sponsorship coberto? operational ownership coberto?
data/semantic authority coberta? operator identificado? A cobertura pode ser
uma pessoa do cliente em vários papéis; função órfã é blocker explícito. A
Orison facilita discovery, formaliza meaning, constrói artifacts e aconselha;
não substitui Sponsor, Operational Owner, Data/Semantic Authority nem Operator.
Execução em `tasks/campo/implantacao/testar-atores.md`.

### PG-GA-04-03 · Integration Readiness Gate

Para o loop atual: contract ou commercial authority resolvida quando aplicável;
pessoas e owners necessários disponíveis; access e credentials mínimos; data
readiness mínima; semantic owner identificado; escopo ou PRD do first loop
suficiente; blockers conhecidos que impedem o build resolvidos. Não exigir todos
os acessos, definitions e requisitos de loops futuros da conta inteira.
Execução em `tasks/campo/implantacao/testar-prontidao-build.md`.

---

## Referência rápida

| Função                  | Legitima                              |
| ----------------------- | ------------------------------------- |
| Sponsor                 | iniciativa, prioridade, recursos      |
| Operational Owner       | aceitabilidade e mudança no processo  |
| Data/Semantic Authority | acesso, meaning, definitions, exceção |
| Operator                | usabilidade e incorporação à rotina   |

I/O/C/R da fonte, Actor Coverage: input stakeholders + decision rights; output
cobertura de legitimacy, access, meaning e adoption; custo coordenação humana;
retorno esperado menos blockers institucionais ocultos.

---

## Relacionados

- [Representação e lógica](representacao-e-logica.md) — o semantic owner que
  valida meaning
- `kb/engenharia/ontologia/concepts/authority.md` — authority como contract
  composto (DR-03)
