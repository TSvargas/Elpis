# Ownership e outcome

> **Propósito**: quem escolhe os owners do cliente, quem mede e quem valida o
> outcome, por que o paid-first da DR-07 continua e por que promover ao core
> cria owner de manutenção, com o Ownership and Outcome Gate repartido nas
> tasks do deployment e da promoção.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-10.md`, F-GC-10-03, F-GC-10-11,
> DC-GC-10-007, DC-GC-10-008, DC-GC-10-013 e PG-GC-10-04 (Bloco II, FECHADA em
> 29-10-2026 por aprovação Founder com adversarial Opus incorporado; captura de
> 29-10-2026)
>
> **Validado em**: 02-11-2026

---

## Visão geral

A Orison mede e organiza; o cliente valida outcome, semantic meaning e adoption.
Contrato e caixa vêm antes dos dados; baseline real e threshold concreto vêm
depois do acesso, com fallback pactuado. E todo artefato promovido ao core vira
passivo com owner e custo futuro, antes e depois da adoção.

Linguagem: outcome, adoption, operator e reuse são CANDIDATO no Léxico.

---

## O conceito

### Os findings

- **F-GC-10-03:** promover field → core cria owner de manutenção e custos
  futuros, antes e depois da adoção.
- **F-GC-10-11:** contrato + caixa antes de dados continuam DR-07; baseline
  real e threshold concreto após acesso; fallback pactuado.

### As decisões

- **DC-GC-10-007 · Outcome Validated by Client** (CONVERTER · MANTER): a Orison
  mede e organiza; o cliente valida outcome, semantic meaning e adoption
  (DC-GA-097).
- **DC-GC-10-008 · Paid-First Boundary Remains** (CONVERTER · MANTER): fórmula e
  fallback antes do contrato; caixa e acesso legítimo; baseline real e
  threshold relativo confirmados antes do build (DC-GC-07-023).
- **DC-GC-10-013 · Productization Is an Explicit Promotion** (CONVERTER ·
  MANTER): field signal não cria core, lifecycle owner nem rights de reuso; a
  cláusula de propriedade intelectual da DR-08 permanece.

### PG-GC-10-04 · Ownership and Outcome Gate

Seis perguntas, na ordem da fonte:

1. O cliente escolheu owner operacional e semântico e operator reais?
2. Baseline e success logic foram pactuados; threshold real confirmado após
   access?
3. A Orison distingue medir de validar outcome?
4. Adoção observada no operador? Go-live não equivale a outcome.
5. O artefato criado virou passivo? Quem manterá?
6. Pode reusar software ou pattern de maneira contratualmente lícita?

Falha: não declarar sucesso nem promoção ao core por preferência do Builder.

---

## Na Elpis

Leitura da conversão, não da fonte. O PG-GC-10-04 não ganhou task própria: as
perguntas caem em momentos e donos diferentes, e cada uma roda, com número,
evidência e resultado próprios do PG-GC-10-04, na task que já cobre o momento:

| Item | Task                                                | Momento              |
| ---- | --------------------------------------------------- | -------------------- |
| 1    | `tasks/campo/implantacao/testar-atores.md`          | antes do build       |
| 2, 3 | `tasks/campo/implantacao/testar-outcome.md`         | ao declarar outcome  |
| 4    | `tasks/campo/implantacao/testar-adoption.md`        | em First Loop Live   |
| 5, 6 | `tasks/engenharia/ciclo-de-vida/testar-promocao.md` | promoção; no         |
|      |                                                     | encerramento, com a  |
|      |                                                     | `testar-encerramento` |

Antes do momento correspondente, o item fica NÃO AVALIADO; não se exige adoption
observada antes do build. O resultado do gate inteiro é a leitura conjunta dos
seis itens.

- A `testar-outcome` separa o parecer técnico da Elpis (cadeia e threshold) da
  validação institucional do cliente (DC-GC-10-007): VALIDADO pela cadeia não é
  outcome validado pelo cliente.
- A cláusula de propriedade intelectual vem da DR-08 (DC-GC-08-010 e 011),
  fechada na origem; a conversão dela para a Elpis está pendente por decisão do
  Nobel, e a dependência fica preservada por referência.
- "Promotion Log", nome que a DC-GC-10-015 cita como existente, não é um
  arquivo da Elpis: o equivalente funcional é o trace de promoção ou recusa da
  `testar-promocao` e a entrada em `artefatos/registro-de-ativos.md`. Nenhum
  log novo foi criado para casar o nome.

---

## Referência rápida

| Pergunta                                       | Resposta                  |
| ---------------------------------------------- | ------------------------- |
| Quem valida o outcome?                         | O cliente (DC-GC-10-007)  |
| Go-live prova outcome?                         | Não (PG-GC-10-04, item 4) |
| Dados antes de contrato e caixa?               | Não (DC-GC-10-008)        |
| Sinal de campo cria core?                      | Não (DC-GC-10-013)        |
| Reusar pattern de um cliente noutro?           | Só se for lícito pelo     |
|                                                | contrato (item 6)         |

---

## Relacionados

- `kb/comercial/venda/concepts/paid-first.md` — o percurso pago da DR-07
- `kb/campo/implantacao/concepts/outcome.md` — a cadeia de atribuição
- `kb/engenharia/ciclo-de-vida/concepts/produtizacao.md` — promoção explícita
