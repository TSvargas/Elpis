# Release e Action

> **Propósito**: por que mudança de artifact (release) e execução de Action são
> dois objetos com lifecycles e decisores diferentes, onde nasce o risk tier e
> quando um release herda, como critério candidato, o tier das Actions que ele
> altera.
>
> **Confiança**: 0.75
>
> **Fonte**: `~/Palantir/conversao/dr-10.md`, MAP-GC-10-B, F-GC-10-04,
> DC-GC-10-003, DC-GC-10-004, DC-GC-10-005 e PG-GC-10-02 (Bloco II, FECHADA em
> 29-10-2026 por aprovação Founder com adversarial Opus incorporado; captura de
> 29-10-2026)
>
> **Validado em**: 02-11-2026

---

## Visão geral

A Orison decide quando uma versão está pronta; o cliente decide a entrada
quando o ambiente e os direitos dele o exigem. O risk tier nasce na Action, não
no artifact. Um release só sobe de cuidado quando altera Actions: então a
revisão da mudança assume o maior tier relevante entre as Actions materialmente
afetadas. Esse critério é derivado da adjudicação da DR-10, candidato, com
especificação na DR-13.

Linguagem: Audit e write-back são CANDIDATO no Léxico; Action e authority são
TRADUZIDO (DR-03).

---

## O conceito

### MAP-GC-10-B · Release artifact vs Operational Action

```txt
ARTIFACT LIFECYCLE                     OPERATIONAL ACTION LIFECYCLE
mudança de Function / schema / app     proposal, principal e Action Contract
→ teste / compatibilidade             → tier reversibilidade × alcance
→ Orison declara versão "pronta"       → autoridade legítima do cliente
→ cliente define janela de entrada    → execução/writeback sob direitos
→ rollback/observação                 → reconciliação e audit
   │                                      ▲
   └── se release ALTERA Action(s) ───────┘
        avaliar maior tier das Actions materialmente afetadas
        e ajustar validação, deploy, owner, janela e rollback
```

A herança de tier no release é critério derivado da adjudicação, não norma
expressa prévia. Não se aplica a qualquer alteração por reflexo nem impõe duas
aprovações humanas universais: a segunda chave decorre de competência e
independência já exigidas pelo Authority Contract, pelo risco e pelo controle
de mudança. Se o Founder for executor e aprovador, verificar se há competente
independente (cliente ou terceiro legítimo) quando a alteração exige
segregação.

### O finding

- **F-GC-10-04:** release e Action são dois objetos; o risk tier nasce na
  Action; a exposição do release às Actions afetadas é extensão condicional.

### As decisões

- **DC-GC-10-003 · Gate A DC-GA-056 Preserved** (CONVERTER · MANTER): baixo
  risco admite execução delegada + audit; médio exige proposta e aprovação
  humana; alto concentra análise e recomendação na IA e decisão e execução
  humanas, ressalvada delegação futura explícita. A fonte frisa: isto já é a
  DC-GA-056, não criação da DR-10; não inventar política nova na Elpis.
- **DC-GC-10-004 · Release ≠ Action** (CONVERTER · ADICIONAR): separar o
  lifecycle técnico do artifact da execução da Action; a Orison decide
  "pronto", o cliente decide a ativação quando o ambiente ou os direitos dele
  exigem.
- **DC-GC-10-005 · Impact-Based Risk Inheritance** (ADAPTAR · ADICIONAR,
  candidato): release que altera Actions assume, para a revisão da mudança, o
  maior tier relevante entre as Actions materialmente afetadas; não atribuir
  risk tier arbitrário a todo artifact. Especificação na DR-13.

### PG-GC-10-02 · Release vs Action Gate

Seis perguntas, resumidas: é mudança em artifact ou execução de Action; no
release, quais Actions, semantics e bindings são de fato afetados; qual o maior
tier materialmente relevante das Actions atingidas (critério candidato); quem
decide "pronto" e quem legitima a janela e a entrada; há testes, rollback ou
reconciliation e verificador independente quando exigido; há risco de
divergência de versão e suporte pago ou contratado. Falha: não usar um simples
deploy como autorização de writeback do cliente. Execução em
`tasks/conselho/competencia-decisoria/testar-release-action.md`.

---

## Na Elpis

Leitura da conversão, não da fonte:

- O diagrama resume "cliente define janela"; a DC-GC-10-004 condiciona a
  ativação ao ambiente e aos direitos envolvidos. Mudança interna que não toca o
  ambiente nem os direitos do cliente não passa a depender de aprovação dele.
- O Action Contract do Template v0
  (`artefatos/templates/ontologia/action-contract.md`) não ganha campo de
  release nem de herança de tier: o critério é candidato da DR-13 e se valida no
  Gate B (DC-GC-10-020).
- O tier de cada Action continua a ser fixado no desenho, pela
  `testar-action-contract`; o release o consulta, não o recalcula.

---

## Referência rápida

| Pergunta                                       | Resposta                     |
| ---------------------------------------------- | ---------------------------- |
| Deploy autoriza writeback do cliente?          | Não (falha do PG-GC-10-02)   |
| Todo artifact recebe risk tier?                | Não (DC-GC-10-005)           |
| Release que altera Action de tier alto?        | Revisão no maior tier,       |
|                                                | critério candidato           |
| Quem declara a versão pronta?                  | A Orison                     |
| Quem decide a entrada no ambiente do cliente?  | O cliente, quando os direitos |
|                                                | dele exigem                  |

---

## Relacionados

- [Divergência de versões](divergencia-de-versoes.md) — o cliente que congela
- `kb/engenharia/ontologia/concepts/function-e-action.md` — Action Contract v0
- `kb/engenharia/ciclo-de-vida/concepts/dois-ciclos.md` — Artifact Lifecycle
