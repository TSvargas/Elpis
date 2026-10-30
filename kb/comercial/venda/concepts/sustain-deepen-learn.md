# Sustain, deepen e learn

> **Propósito**: os três ramos da relação depois do outcome, lidos pela
> economia: SUSTAIN como receita condicionada a obrigação real, DEEPEN como nova
> seleção e LEARN separado de cross-sell.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-07.md`, MC-GC-07-06 a 08, F-GC-07-12,
> F-GC-07-13, CT-GC-07-06, DC-GC-07-013 a 015 e PG-GC-07-05 (Bloco II, fechada
> após revisão Founder + Opus; captura de 18-10-2026)
>
> **Validado em**: 29-10-2026

---

## Visão geral

O Closure Check pôs três ramos depois do outcome (SUSTAIN · DEEPEN · LEARN,
DC-GA-141 e DC-GA-147). A DR-07 os lê pela relação comercial e mantém a
independência entre eles: SUSTAIN independe de expansão; DEEPEN independe de
productização (regra do PG-GC-07-05). O primeiro loop pago e a expansão são
unidades comerciais separadas: o próximo loop precisa de nova seleção Problem ×
Account e de business case próprio, não de upsell compulsório (F-GC-07-12).

Linguagem: O&M é TRADUZIDO como Sustain (Technical Stewardship + Semantic
Revalidation); outcome, adoption, reuse e operator são CANDIDATO; workflow vai
qualificado.

---

## O conceito

### SUSTAIN

- **MC-GC-07-06 · SUSTAIN as Recurring Responsibility** (CONVERTER · REFINAR):
  loop adotado, representação viva e sinais de mudança pedem reconciliation,
  semantic revalidation, observability e manutenção técnica; o custo recorrente
  é real e o retorno é continuidade e valor percebido. Base: DC-GA-119 e o
  Closure Check. Falha: cobrar manutenção indistinta sem prova de manutenção da
  verdade operacional.
- **F-GC-07-13:** SUSTAIN é receita condicionada a obrigação real
  (reconciliation, semantic revalidation, customer-specific technical
  stewardship e operational health), não contrato que cobra por inércia.
- **DC-GC-07-013 · SUSTAIN as Economic Entitlement/Obligation** (CONVERTER ·
  REFINAR): a recorrência representa stewardship, reconciliation, revalidation e
  operational health mensuráveis; contrato longo não valida valor por si.

### DEEPEN

- **MC-GC-07-07 · DEEPEN by Next Paid Loop** (ADAPTAR · REFINAR): outcome e
  conhecimento da conta levam a um novo Problem × Account e a um novo First Loop
  Contract comercial; o custo só cai quando houver reuse real; o retorno é
  receita incremental. Falha: vender expansão sem sponsor, operador novo ou
  vantagem econômica.
- **DC-GC-07-014 · DEEPEN is New Selection** (ADAPTAR · REFINAR): o próximo loop
  dentro da conta tem Problem × Account e economic case próprios; reuse
  existente pode reduzir custo, não dispensa prova.
- **CT-GC-07-06 · Large-account expansion × PME brasileira:** DEEPEN exige
  segundo problema viável, capital ou autoridade e capacidade real; não
  pressupor o multiplicador Palantir.

### LEARN

- **MC-GC-07-08 · LEARN as Sales/Deployment Leverage** (CONVERTER · MANTER):
  discovery, exceções e field signal viram artifact ou learning, passam pelo
  gate de promoção seletiva e têm a manutenção futura comparada a N cópias; a
  repetição só cai quando validada. Falha: productizar demo mock sem evidência
  de segundo contexto.
- **DC-GC-07-015 · LEARN Does Not Equal Cross-Sell** (CONVERTER · MANTER):
  produto e reuse acontecem seletivamente, independentes do DEEPEN, sem promoção
  automática.

### PG-GC-07-05 · SUSTAIN / DEEPEN / LEARN Account Review

Seis perguntas, resumidas: as obrigações de SUSTAIN (reconciliation, semantic
revalidation, usage e adoption, technical stewardship) continuam verdadeiras; as
horas Founder do sustain mensal, inclusive revalidação e relações humanas, estão
registradas, e quanto resta de capacidade na carteira; recebimento ou receita,
custos não-Founder, contribuição econômica e por hora registrados sem dupla
contagem; DEEPEN tem problema novo, sponsor e operador do loop novo e economics
incrementais sem comprometer o SUSTAIN existente; LEARN tem padrões que merecem
o Promotion Candidate Gate das DR-05/06, com reuse real distinto de retórica de
cross-sell; renewal, contraction e mudanças de semântica têm responsável e
entram no custo recorrente. Execução em
`tasks/comercial/venda/revisar-conta.md`.

---

## Na Elpis

Leitura da conversão, não da fonte. Os ramos já tinham destino no Gate A: DEEPEN
volta à `avaliar-problema-conta` antes de virar loop (Closure Check); LEARN
segue pela `testar-aprendizado` e pela `testar-promocao`; SUSTAIN tem a seção
"Operação depois do live" do First Loop Contract. A revisão de conta pergunta se
as obrigações de SUSTAIN seguem verdadeiras e quanto custam; não é o gate de
saúde operacional que o Closure deixou sem fonte, e esse ADIAR local continua
com o mesmo gatilho.

---

## Referência rápida

| Ramo    | O que prova                       | O que não prova               |
| ------- | --------------------------------- | ----------------------------- |
| SUSTAIN | obrigação real mantida e custeada | valor por duração do contrato |
| DEEPEN  | nova seleção e caso econômico     | upsell por conhecer a conta   |
| LEARN   | padrão aprovado no gate seletivo  | cross-sell, reuse de mock     |

---

## Relacionados

- [Economia da conta](economia-da-conta.md) — horas de SUSTAIN e teto da
  carteira
- `kb/conselho/constituicao/concepts/arquitetura-transversal.md` — os três ramos
  no mapa mestre
- `kb/engenharia/ciclo-de-vida/concepts/produtizacao.md` — N cópias
