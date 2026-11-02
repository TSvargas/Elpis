# Competência decisória · referência rápida

> **Fonte**: `~/Palantir/conversao/dr-10.md` (Bloco II, FECHADA em 29-10-2026;
> captura de 29-10-2026). Eixo A · Eixo B como na fonte.
>
> **Validado em**: 02-11-2026

Linguagem: outcome e adoption são CANDIDATO no Léxico; Echo, Delta e Dev
(REJEITADO) aparecem só citando a Palantir.

## Decisões DC-GC-10

| DC  | Nome curto                               | A · B                  |
| --- | ---------------------------------------- | ---------------------- |
| 001 | Decision Rights List First               | CONVERTER · ADICIONAR  |
| 002 | Function ≠ Executor ≠ Authority          | CONVERTER · REFINAR    |
| 003 | Gate A DC-GA-056 Preserved               | CONVERTER · MANTER     |
| 004 | Release ≠ Action                         | CONVERTER · ADICIONAR  |
| 005 | Impact-Based Risk Inheritance            | ADAPTAR · ADICIONAR *  |
| 006 | Independent Check, Not Universal Dual    | ADAPTAR · REFINAR      |
| 007 | Outcome Validated by Client              | CONVERTER · MANTER     |
| 008 | Paid-First Boundary Remains              | CONVERTER · MANTER     |
| 009 | Unavailability Mode by Action            | ADAPTAR · ADICIONAR *  |
| 010 | No Universal Pause                       | DESCARTAR · N/A        |
| 011 | Release Divergence Liability             | ADAPTAR · REFINAR      |
| 012 | SUSTAIN Requires Owner and Capacity      | CONVERTER · REFINAR    |
| 013 | Productization Is an Explicit Promotion  | CONVERTER · MANTER     |
| 014 | No Echo/Delta/Dev Org Chart              | DESCARTAR · N/A        |
| 015 | Reasoned Exception and Decision Memory   | ADAPTAR · REFINAR      |
| 016 | Escalation / Founder Fallback            | ADAPTAR · ADICIONAR *  |
| 017 | Admissibility Remains Open               | CONVERTER · MANTER     |
| 018 | B2G Still Deferred                       | ADIAR · N/A            |
| 019 | Rights Are Not Tool Access               | CONVERTER · MANTER     |
| 020 | No Canon Edits Before Gate B             | CONVERTER · MANTER     |

\* candidato na fonte. Onde cada uma está: 001, 002, 006, 017 e 019 em
`competencia-e-execucao`; 003 a 005 em `release-e-action`; 009, 010, 012 e 016
em `indisponibilidade`; 011 e 012 em `divergencia-de-versoes`; 007, 008 e 013
em `ownership-e-outcome`; 014, 015, 018 e 020 em `organizacao-sem-organograma`.

## Gates e onde rodam

| Gate                                    | Task                          |
| --------------------------------------- | ----------------------------- |
| PG-GC-10-01 Material Decision           | `testar-decisao-material`     |
| PG-GC-10-02 Release vs Action           | `testar-release-action`       |
| PG-GC-10-03 Founder Unavailability      | `testar-indisponibilidade`    |
| PG-GC-10-04 Ownership and Outcome       | repartido: `testar-atores`,   |
|                                         | `testar-outcome`,             |
|                                         | `testar-adoption`,            |
|                                         | `testar-promocao`             |
| PG-GC-10-05 Version and Stewardship     | `testar-divergencia-versoes`  |

## Mapas

- **MAP-GC-10-A:** sete perguntas por decisão material (decisão, competência,
  executor, verificador, registro, ausência, sustentação).
- **MAP-GC-10-B:** Artifact Lifecycle × Operational Action Lifecycle; herança
  de tier só quando o release altera Actions.
- **MAP-GC-10-C:** pausar, continuar dentro da delegação ou escalar, por
  Action, antes do go-live.
- **MAP-GC-10-D:** versão suportada × janela do cliente; congelar gera N
  versões e custo.

## Findings em uma linha

01 overlap sem árbitro (GP-10-001) · 02 estrutura formal ≠ delegação · 03
promover cria owner e custo · 04 release ≠ Action · 05 principal do cliente
legitima · 06 Founder não absorve o cliente · 07 autoaprovação é falha · 08 duas
chaves por risco · 09 ausência pede política ex ante · 10 versão congelada é
passivo · 11 paid-first continua · 12 "flat" esconde fila.

## Limites

- Nada aqui implanta política, contrato ou campo obrigatório (DC-GC-10-020).
- `unavailability_mode` e herança de tier: candidatos da DR-13.
- Preço, horas e capacidade: DR-12. Memória de decisão: DR-11.
- DR-08 fechada na origem, conversão pendente por decisão do Nobel; dependência
  preservada por referência.
