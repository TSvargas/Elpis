# Invariantes transversais

> **Propósito**: o que o Closure Check provou valer em todo o Gate A, o
> veredito dos oito testes transversais e, para cada invariante, o ativo da
> Elpis que o sustenta ou a falta.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/closure-check.md`, verdict, invariantes
> transversais e testes transversais (Closure Check aprovado em 01-10-2026)
>
> **Validado em**: 25-10-2026

---

## Visão geral

Veredito da fonte: PASS, Gate A aprovado com quatro correções materiais de
integração, sem reabrir unidade: a bifurcação depois do outcome, o refinamento
econômico de Productization, a reclassificação da boundary Ontology em código/Umbrella e
Reconciliation com SUSTAIN de volta ao mapa mestre (CT-GA-038 a 041, em
[abertos-na-origem.md](../abertos-na-origem.md)). Não se achou authority ou
ownership órfão estrutural, "platform" ou camada Palantir importada sem
problema Orison, necessidade de Ontology da empresa inteira, contradição entre
authority do cliente e stewardship técnico da Orison, contradição entre
Vertical = composition e o macro, dependência de deployment sem humanos, nem
promoção automática field→core.

Linguagem: adoption, outcome, production e Object são CANDIDATO; capability é
NÃO TRADUZIDO; workflow vai qualificado.

---

## O conceito

### Os oito testes

1. **Causal continuity:** PASS, corrigido para os três ramos.
2. **Authority continuity:** PASS; teorema "Technical Stewardship never
   implies Semantic or Operational Authority".
3. **Ownership continuity:** PASS; o PG-GA-06-07 bloqueia Project sem
   stewardship explícito.
4. **Learning continuity:** PASS.
5. **Simplicity / complexity budget:** PASS.
6. **Epistemic integrity:** PASS; Field→Core segue empiricamente incompleto.
7. **Implementation separation:** PASS; nada de Ontology em código, Umbrella, IAM ou
   tooling foi implementado pelo Gate.
8. **Lexical integrity:** PASS arquitetural; a consolidação do Léxico vem logo
   depois do Gate.

### Os 14 invariantes e onde a Elpis os sustenta

"Na Elpis" é leitura da conversão, não da fonte.

1. **Loop, Account e Contract são unidades diferentes** (causal, comercial,
   jurídica). Na Elpis: `concepts/tres-unidades.md`, `avaliar-problema-conta`.
2. **Market Prior orienta a busca; Problem × Account governa a alocação.** Na
   Elpis: `avaliar-problema-conta`.
3. **Representation ≠ Logic ≠ Authority ≠ Action**; capability técnica não cria
   legitimacy. Na Elpis: `testar-function-action`, `testar-authority`; o
   validador exige Action Contract em toda task `write`.
4. **O cliente detém a legitimidade institucional.** Na Elpis: `testar-atores`
   barra função órfã; `AGENTS.md` (DC-GA-097).
5. **Stewardship técnico da Orison ≠ authority do cliente** (DC-GA-143). Na
   Elpis: `classificar-artifact` (PG-GA-06-03), `testar-operacao-cliente`.
6. **Production ≠ Adoption ≠ Outcome.** Na Elpis: `testar-prontidao-live`,
   `testar-adoption`, `testar-outcome`.
7. **Baseline e success threshold são ex ante.** Na Elpis:
   `testar-first-loop`, `testar-prontidao-live`, `testar-outcome`; no percurso
   pago, `testar-viabilidade` (DR-07).
8. **Operational Workflow ≠ Execution Workflow.** Na Elpis: a regra de
   qualificar `workflow`; o mapping entre os dois espera o primeiro Execution
   Workflow que toque um Operational Workflow (DC-GA-080).
9. **Shared Mechanics × Institutional Semantics.** Na Elpis:
   `kb/engenharia/ontologia/concepts/mecanica-e-semantica.md` e
   `kb/engenharia/ciclo-de-vida/concepts/escopos.md`.
10. **Artifact Type ≠ Semantic Scope ≠ Lifecycle**; ownership declarado, não
    inferido. Na Elpis: `classificar-artifact` e
    `artefatos/ativos/classificacao-tres-eixos.md`.
11. **Specificity legítima é informação.** Na Elpis: passo 4 da
    `classificar-artifact`; `testar-promocao` (DC-GA-103).
12. **Field Learning é output; Productization é decisão.** Na Elpis:
    `testar-aprendizado`, `testar-promocao`.
13. **Project closure ≠ stewardship closure.** Na Elpis:
    `testar-encerramento`.
14. **Complexidade precisa de problema pagador**; os gatilhos dos ADIAR são
    constitucionais. Na Elpis: `testar-simplicidade`, os ADIAR com gatilho nos
    `abertos-na-origem` e na diretriz de criação.

### Adjudicação final (reproduzido da fonte)

O organismo único em que as sete DRs convergem, e o que o sustenta:

```text
SELECTION
→ FIRST LOOP
→ REPRESENTATION
→ PRODUCTION READINESS
→ RUNTIME: LOGIC → AUTHORITY → ACTION → RECONCILIATION → STATE
→ ADOPTION
→ OUTCOME
   ├─→ SUSTAIN · stewardship / revalidation / operational health
   ├─→ DEEPEN · next problem / next loop
   └─→ LEARN · field learning → selective abstraction / productization
→ FUTURE DEPLOYMENTS
```

```text
CLIENT INSTITUTIONAL AUTHORITY
×
ORISON TECHNICAL STEWARDSHIP
×
SHARED MECHANICS
×
INSTITUTIONAL SEMANTICS
×
EXPLICIT LIFECYCLE OWNERSHIP
```

Faltas que a conversão registra, sem as preencher: a saúde operacional do
SUSTAIN não tem gate na fonte; o invariante 8 só ganha forma executável com o
primeiro Execution Workflow.

---

## Referência rápida

| Pergunta                                     | Invariante |
| -------------------------------------------- | ---------- |
| A Orison pode decidir pelo cliente?          | 4 e 5      |
| Está em produção, então foi adotado?         | 6          |
| Usaram em vários lugares, então promove?     | 11 e 12    |
| O Project acabou, a manutenção acaba?        | 13         |
| Precisamos disso agora?                      | 14         |

---

## Relacionados

- [Arquitetura transversal](arquitetura-transversal.md) — o mapa mestre
- [Gates constitucionais](gates-constitucionais.md) — o Simplicity Gate
- `kb/engenharia/ciclo-de-vida/` — stewardship, specificity e promoção
