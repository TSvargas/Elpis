# Arquitetura transversal

> **Propósito**: o Gate A lido como uma arquitetura só, da seleção ao
> aprendizado: o mapa mestre do Closure Check, os dois lifecycles acoplados e
> onde cada etapa roda na Elpis.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/closure-check.md`, MAP-GA-CC-A e
> MAP-GA-CC-B (Closure Check aprovado em 01-10-2026)
>
> **Validado em**: 25-10-2026

---

## Visão geral

O Closure Check testou as DR-00.1 a 06 como uma única arquitetura, não como
sete documentos corretos isoladamente, e aprovou o Gate A com quatro correções
de integração, sem reabrir nenhuma unidade. O mapa mestre abaixo é o resultado:
seleção, first loop, representação, prontidão, runtime, adoption, outcome e os
três ramos depois dele. Veredito e testes em
[invariantes-transversais.md](invariantes-transversais.md).

Linguagem: adoption, outcome, State, production e lifecycle ownership são
CANDIDATO; Admissibility é NÃO TRADUZIDO; workflow vai qualificado.

---

## O conceito

### MAP-GA-CC-A · Arquitetura transversal do Gate A (reproduzido da fonte)

```text
MARKET PRIOR
        ↓
ADMISSIBILITY · slot aberto / sem critério ativo
        ↓
PROBLEM FIT
        ↓
ACCOUNT VIABILITY
        ↓
ACCOUNT LEVERAGE
        ↓
FIRST LOOP CONTRACT
problem · operator · measured baseline · success threshold
        ↓
INSTITUTIONAL COVERAGE
sponsor · operational owner · data/semantic authority · operator
        ↓
ACCESS / BINDINGS
        ↓
MINIMUM OPERATIONAL REPRESENTATION / STATE
        ↓
LOGIC / ACTION PATH / AUTHORITY VALIDATED
        ↓
PRODUCTION READINESS
        ↓
FIRST LOOP LIVE
        ↓
RUNTIME LOOP
State → Function/Logic → Proposal → Authority → Operational Action
  ↑                                                   ↓
  └── Reconciled State ← Reconciliation ← Mutation / Writeback
        ↓ repeated real use
ADOPTION
        ↓
OUTCOME
        ↓
FEEDBACK
   ┌───────────────┬──────────────────┐
   ↓               ↓                  ↓
SUSTAIN          DEEPEN             LEARN
reconciliation   next problem       field learning
semantic         next loop          local artifact
revalidation         ↓                  ↓
technical        Selection          reuse signal
stewardship      re-entry                ↓
operational                         invariant?
health                                  ↓
   ↓                            domain/shared candidate
Runtime Loop                            ↓
                                 lifecycle economic gate
                            consolidated lifecycle vs N-copy cost
                                        ↓
                                promote / keep specific
                                        ↓
                              capability for future loops

OUTCOME + FEEDBACK + LEARNING
        └────────→ doctrine falsification / review
```

Leitura da fonte: depois do outcome há três ramos independentes. SUSTAIN mantém
o loop verdadeiro e operacional; DEEPEN escolhe o próximo problema na conta;
LEARN transfere aprendizado e pode gerar Productization. Productization não é
pré-condição do account deepening, e crescimento não substitui stewardship.

### MAP-GA-CC-B · Dois lifecycles acoplados (reproduzido da fonte)

```text
DEPLOYMENT LIFECYCLE
Problem → First Loop → Live → Adoption → Outcome → Operation / Expansion

                         ↕ Field Learning

ARTIFACT LIFECYCLE
Local → Reuse → Invariant → Domain/Shared Candidate
→ Lifecycle Decision → Maintain / Evolve / Deprecate
```

---

## Na Elpis

Leitura da conversão, não da fonte: a etapa do mapa e o gate que a cobre.

- **Market Prior até Account Leverage:** `avaliar-problema-conta`, com o slot
  de Admissibility vazio.
- **Da seleção ao First Loop, no percurso pago privado (DR-07):**
  `testar-pre-venda`, `testar-fechamento` e `testar-viabilidade`, este antes
  do build; `testar-canal` na demanda e `revisar-conta` na relação.
- **First Loop Contract:** `testar-first-loop`.
- **Institutional Coverage:** `testar-atores`.
- **Access / Bindings:** `testar-prontidao-build` e `classificar-artifact`.
- **Representation / State mínimos:** `testar-admissao-object` e
  `testar-state-contract`.
- **Logic, Action path e Authority:** `testar-function-action`,
  `testar-action-contract`, `testar-authority` e
  `testar-mudanca-operacional`.
- **Production Readiness:** `testar-prontidao-live`.
- **Runtime loop e Reconciliation:** `testar-reconciliacao`.
- **Adoption e Outcome:** `testar-adoption` e `testar-outcome`.
- **SUSTAIN:** `testar-reconciliacao`, `testar-revalidacao`, o stewardship
  da `classificar-artifact`, `testar-encerramento` e
  `testar-operacao-cliente`.
- **DEEPEN:** `avaliar-problema-conta` e de novo `testar-first-loop`.
- **LEARN:** `testar-aprendizado` e `testar-promocao`.
- **Doctrine falsification / review:** `testar-doutrina` e `tratar-excecao`.

A saúde operacional do SUSTAIN não tem gate na fonte nem task na Elpis. A
condução está em `kb/campo/implantacao/patterns/conduzir-implantacao.md`; os
dois lifecycles, em `kb/campo/implantacao/` e `kb/engenharia/ciclo-de-vida/`.

---

## Relacionados

- [Loop causal](loop-causal.md) — a versão constitucional do mapa
- [Invariantes transversais](invariantes-transversais.md) — veredito e testes
