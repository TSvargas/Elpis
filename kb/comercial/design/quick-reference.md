# Design · referência rápida

> **Fonte**: `~/Palantir/conversao/dr-09.md` (Bloco II, FECHADA em 29-10-2026;
> captura de 29-10-2026). Eixo A · Eixo B como na fonte.
>
> **Validado em**: 30-10-2026

## Decisões DC-GC-09

| DC  | Nome curto                          | A · B                 |
| --- | ----------------------------------- | --------------------- |
| 001 | Brand Baseline Revisable            | TESTAR · N/A          |
| 002 | Brand ≠ Operational Semantics       | CONVERTER · ADICIONAR |
| 003 | State Taxonomy                      | ADAPTAR · ADICIONAR   |
| 004 | Risk Tier Visibility                | CONVERTER · ADICIONAR |
| 005 | Evidence Stage Label                | CONVERTER · ADICIONAR |
| 006 | Mock Must Stay Honest               | CONVERTER · REFINAR   |
| 007 | Paid Real Session = DR-07           | ADAPTAR · REFINAR     |
| 008 | Reconciliation Proof                | ADAPTAR · ADICIONAR   |
| 009 | Outcome with Baseline               | CONVERTER · REFINAR   |
| 010 | Mobile Operator Adoption Gate       | ADAPTAR · ADICIONAR   |
| 011 | Motion for Feedback, not Theater    | ADAPTAR · REFINAR     |
| 012 | Brand Voice Internal/External       | ADAPTAR · REFINAR     |
| 013 | Decision-First Category Grammar     | ADAPTAR · REFINAR     |
| 014 | Documentary Claim Registry          | ADAPTAR · ADICIONAR   |
| 015 | Reference Factory Deferred          | ADIAR · N/A           |
| 016 | Large Design System Import          | DESCARTAR · N/A       |
| 017 | Palantir Motion and Visual Evidence | ADIAR · N/A           |
| 018 | No Founder-Persona Copy             | DESCARTAR · N/A       |
| 019 | Design is Adoption Cost             | CONVERTER · ADICIONAR |
| 020 | No Retroactive Canonization         | CONVERTER · MANTER    |

Onde cada uma está: 002 a 004 em `tres-camadas`; 005 a 007, 009, 014 e 015 em
`estagio-de-evidencia`; 008 e 009 em `command-center`; 010 em `operador-movel`;
011, 016, 017 e 019 em `custo-de-design`; 012 e 013 em `narrativa`; 001, 018 e
020 em `marca-revisavel`.

## Gates e onde rodam

| Gate                                   | Task                         |
| -------------------------------------- | ---------------------------- |
| PG-GC-09-01 Operational Semantic Layer | `testar-interface`           |
| PG-GC-09-02 Evidence/Claim             | `testar-peca`                |
| PG-GC-09-03 Mobile Operator Adoption   | `testar-interface`           |
| PG-GC-09-04 Demo and Paid Handoff      | `testar-mock` (itens 1–3, 6) |
| PG-GC-09-05 Simplicity/Capacity/Reuse  | `testar-elemento-visual`     |

Do PG-GC-09-04, o item 4 roda na `testar-fechamento` e o 5 na
`testar-viabilidade`. As tasks da DR-09 são do `revisor-design`; as três da
venda, do `revisor-comercial`.

## Mapas

- **MAP-GC-09-A:** marca · interface operacional · evidência, cada uma com a sua
  autoridade.
- **MAP-GC-09-B:** contato → incerteza → decisão real na língua do cliente →
  mecanismo e limites com etiqueta (CAPABILITY, MOCK, LIVE, ADOPTED, OUTCOME) →
  CTA compatível → proposta → DR-07 → build → outcome → referência consentida.
- **MAP-GC-09-C:** estado real e owner → baseline → proposta → approval → Action
  e writeback → reconciliation → state e adoção → outcome vs baseline → feedback
  e SUSTAIN, DEEPEN, LEARN.
- **MAP-GC-09-D:** marca externa, proposta e deck, mock, produto e operador
  móvel, material com resultado: cada contexto com o seu tratamento.

## Cinco regras de bolso

1. Cor de marca não classifica Action; estado e risco são eixos diferentes.
2. Toda peça diz o estágio da prova e o que não comprova, no mesmo lugar.
3. Outcome só com baseline, período, critério, validação e limite.
4. Operador e aparelho reais decidem se a tela serve; nenhum pixel novo agora.
5. Nada vira norma de marca antes do Gate B; o DS atual é baseline revisável. Em
   06-11-2026 o Nobel decidiu a revisão: o DS passou à v4.7
   (`artefatos/decisoes-design.md`); canon e Prova Real seguem pendentes.

## Findings

F-GC-09-01 a 03 em `tres-camadas`; 04 e 09 em `narrativa`; 05, 06 e 10 em
`estagio-de-evidencia`; 07 em `operador-movel`; 08 em `custo-de-design`.
Hipóteses HP-GC-09-001 a 007 e handoffs em `abertos-na-origem.md`.
