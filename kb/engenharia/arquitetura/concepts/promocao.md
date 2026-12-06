# Promoção

> **Propósito**: quando uma solução nascida de um problema interno ou de campo
> pode virar capability reutilizável, e o que precisa ficar registrado antes
> de promovê-la.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-02.md`, MC-02-001, MC-02-006,
> MAP-GA-02-E, DC-GA-035, DC-GA-045, F-GA-02-11, F-GA-02-12, F-GA-02-21 e
> PG-GA-02-02 (Gate A, fechada em 28-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

A DR-02 trata dois caminhos até uma capability reutilizável: o problema interno
e o problema de campo. O primeiro tem prova no caso Apollo; o segundo é direção
válida, mas não automática: a promoção exige recurrence, invariant, abstração e
lifecycle ownership, não simples repetição (F-GA-02-12).

Linguagem: capability é NÃO TRADUZIDO e fica em inglês; não é a "capacidade"
da camada de criação da Elpis, que é outro conceito. Promotion é TRADUZIDO no
Léxico (Selective Promotion, adjudicado nas DR-05/06); reuse, lifecycle
ownership e shared product capability são CANDIDATO; "core" aparece como texto da
fonte (termo aposentado); Productization é TRADUZIDO.

---

## O conceito

### Internal Problem → Reusable Capability

Apollo prova o mecanismo: resolver um problema interno real, abstrair o
invariant e testar se a mesma abstração atende mais de um alvo; a infraestrutura
Apollo em si não transfere (F-GA-02-11). Problemas internos da Orison e da
Umbrella podem gerar capabilities reutilizáveis, e o discriminante mínimo é: a
abstração serve pelo menos dois alvos sem depender da particularidade do
primeiro? Se não, continua tooling interno (MC-02-006 · CONVERTER/ADICIONAR).

Solução interna só vira candidate shared capability quando invariant e
multi-target estão demonstrados; uso interno sozinho não é Productization
(DC-GA-035 · CONVERTER/ADICIONAR).

### MAP-GA-02-E · Internal Problem → Reusable Capability (reproduzido da fonte)

```text
INTERNAL RECURRING PROBLEM
→ local tool / solution
→ resolve bem o problema original?
→ invariant separável?
→ abstração admite segundo alvo?
   ├─ NÃO → internal tooling
   └─ SIM → candidate reusable capability
            ↓
       lifecycle owner + maintenance decision
            ↓
       reuse / possible commercial offering
```

### Field Problem → Reusable Capability

O mecanismo entra como `Field Signal → Repeated Pattern → Invariant →
Abstraction → Product Decision → Shared Ownership quando justificável`; o Road
Paving de 09-2026 é precursor útil, mas a promoção automática por repetição sai
(MC-02-001 · ADAPTAR/REFINAR). Status epistemológico: hipótese operacional
forte, sem instância Palantir Classe A auditável. Os primeiros deployments da
Orison funcionam como teste n=1→n>1: nenhum artifact local é promovido por
narrativa, e cada promoção registra recurrence, invariant, segundo contexto ou
alvo e lifecycle owner.

Field→Core continua hipótese operacional forte, não fato provado por repetição
narrativa (F-GA-02-21). A Orison preserva a direção causal sem tratá-la como
fato já provado (DC-GA-045 · ADAPTAR/REFINAR). Obrigação de evidência: os
primeiros deployments registram local artifact → recurrence/invariant →
tentativa de reuse em segundo contexto → decisão de promotion ou recusa → custo
de manutenção. O teste valida a eficácia do mecanismo; não altera sua
disposição.

### PG-GA-02-02 · Internal Capability Promotion Gate

O problema interno é real e recorrente? A solução local funciona? Qual parte é
invariant? A abstração funciona para pelo menos um segundo alvo? Quem assume
versioning, compatibility e maintenance? Sem multi-target ou owner, é tooling
interno, não shared product capability. Execução na fase 1 de
`tasks/engenharia/ciclo-de-vida/testar-promocao.md`, que também prepara o
registro de campo de MC-02-001 e DC-GA-045; o gate final de lifecycle da DR-06
é a fase 3.

### Na Elpis

Em 10-2026 a Elpis promove material de outras filebases registrando origem,
escopo de validade e teste em `artefatos/registro-de-ativos.md` (a diretriz de
criação veio do repositório anterior em 19-10-2026). Por decisão do Nobel em 20-10-2026, a
evidência de promoção, inclusive a recusa, entra nesse mesmo registro, com os
campos de MC-02-001 e DC-GA-045.

---

## Referência rápida

| Origem  | Pergunta decisiva                       | Sem resposta         |
| ------- | --------------------------------------- | -------------------- |
| Interna | Serve um segundo alvo? Quem mantém?     | Tooling interno      |
| Campo   | Invariant e reuse em segundo contexto?  | Artifact fica local  |
| Ambas   | Há lifecycle owner?                     | Não promove          |

I/O/C/R da fonte, Internal Capability Promotion: input problema interno +
solução comprovada; output candidate reusable capability; custo abstração e
manutenção futura; retorno esperado redução de custo interno e possível
leverage externo.

---

## Relacionados

- [Tipo e ciclo de vida](tipo-e-ciclo-de-vida.md) — o eixo de reuso
- `kb/conselho/doutrina/concepts/software-e-trabalho-humano.md` — field
  learning como output, promoção não automática (DC-GA-018)
