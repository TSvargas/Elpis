# Paid-first e viabilidade

> **Propósito**: por que a Orison recebe antes do trabalho operacional
> customer-specific, o que o pagamento não compra e o checkpoint pós-caixa e
> pré-build que impede construir um loop inviável só porque houve pagamento.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-07.md`, MC-GC-07-04, MC-GC-07-05,
> F-GC-07-02, F-GC-07-05 a 07, F-GC-07-15, CT-GC-07-01, CT-GC-07-05,
> CT-GC-07-07, DC-GC-07-005, DC-GC-07-006, DC-GC-07-011, DC-GC-07-022,
> DC-GC-07-023, PG-GC-07-03 e PG-GC-07-04 (Bloco II, fechada após revisão
> Founder + Opus; captura de 18-10-2026)
>
> **Validado em**: 29-10-2026

---

## Visão geral

A Palantir financia a prova antes da receita; a Orison não tem esse capital nem
economics comprovados (F-GC-07-03). Converte o contrário: contrato e parcela
inicial recebida antes de qualquer trabalho operacional customer-specific. O
pagamento protege o caixa, mas chega antes dos dados reais e não prova que o
loop é viável (F-GC-07-15). A frase econômica da fonte: a Orison vende o
compromisso de transformar e sustentar um decision/action loop; recebe antes do
trabalho operacional, mas a execução depende de um checkpoint pós-acesso e
pré-build com fallback contratual explícito.

Linguagem: paid-first é TRADUZIDO (Paid-First: contrato e caixa antes do
trabalho operacional customer-specific); outcome e adoption são CANDIDATO;
time-to-value é NÃO TRADUZIDO e não entra.

---

## O conceito

### Antes do caixa

- **CT-GC-07-01 · Palantir dados antes do contrato × Founder paid-first:** a
  pré-venda não usa production credentials nem integration do cliente; contrato
  e upfront vêm antes do trabalho específico; exceção só deliberada e
  contratada.
- **DC-GC-07-005 · Data-before-contract NÃO é invariante** (DESCARTAR · N/A):
  não exigir integração, dados reais ou credenciais do cliente antes do closing.
  Razão: é custo de piloto subsidiado, dependente de capital. Reabertura:
  experimento excepcional formalmente financiado ou com ROI positivo, com
  consentimento e acesso legítimo.
- **F-GC-07-02:** o acesso pré-venda é ao problema e aos decisores; o acesso
  operacional a dados e credenciais é outro direito. Não forçar integration para
  qualificar interesse.
- **MC-GC-07-05 · Evidence → Economic Proposal / Closing** (ADAPTAR ·
  ADICIONAR): situação anterior, problem statement, operador, decisão ou ação e
  valor plausível viram a proposta do First Loop, com success threshold a
  confirmar ex ante. A receita só fica próxima com economic buyer, sponsor,
  scope validado, capacidade de pagar e procurement adequado; a proposta não
  reivindica outcome já medido.
- **F-GC-07-05:** o closing exige um objeto econômico explícito: problema,
  primeira decisão ou ação, sponsor, operador, boundary de implantação,
  deliverables e preço. Não vender catálogo de verticais genéricas.

### O caixa

- **DC-GC-07-006 · Paid-First Default** (ADAPTAR · REFINAR): trabalho
  operacional customer-specific só começa depois de instrumento comercial válido
  e do recebimento de parcela inicial majoritária ou substancial, com exceção
  deliberada e aprovada. Preço, percentual e período são da DR-12. É preferência
  do Founder, não mecânica Palantir inferida.
- **F-GC-07-06:** o cash gate precede o custo específico de deployment. Contrato
  assinado sem recebimento não equivale a caixa disponível.
- **F-GC-07-07 · Pagamento upfront não compra semantic authority:** o cliente
  continua obrigado a conceder access, semantic validation, operational
  authority e adoption; a Orison responde por delivery e technical stewardship.
- **CT-GC-07-05 · Upfront cash × outcome ainda não provado:** o pagamento
  financia operação e compromisso, nunca autoriza prometer métricas não
  demonstradas; sucesso e baseline se definem ex ante na execução.
- **DC-GC-07-022 · Upfront is not Proven Profit** (CONVERTER · REFINAR): o
  recebimento protege caixa; contribuição exige entregar sem exceder custos.
  Horas Founder e SUSTAIN são valorados, não escondidos na margem nominal
  ([economia da conta](economia-da-conta.md)).

### O checkpoint pós-caixa e pré-build

- **MC-GC-07-04 · Paid-First Commitment with Viability Checkpoint** (ADAPTAR ·
  REFINAR): antes do caixa existem hipótese e critério ou fórmula de sucesso
  acordados; depois do acesso mede-se a baseline e fixa-se, com o cliente, um
  threshold concreto relativo a ela, antes do build e do First Loop Live. Se
  dados ou loop não sustentarem a entrega, parar e aplicar o redirecionamento ou
  o crédito das condições pré-assinadas; não improvisar compromisso unilateral
  de reembolso. Falha: assinatura, fatura ou recebimento tratados como prova de
  viabilidade, ou build feito apesar da inviabilidade constatada.
- **DC-GC-07-011 · Closing + Feasibility Boundary** (ADAPTAR · ADICIONAR):
  proposta e contrato antecipam scope, cash terms, success logic e fallback; o
  caixa recebido habilita access e checkpoint, não o build automático. Baseline
  e threshold relativo são ratificados pela autoridade do cliente antes de
  construir.
- **DC-GC-07-023 · Post-Cash Viability Checkpoint** (ADAPTAR · ADICIONAR): entre
  caixa e acesso e o build, medir a baseline, confirmar dados, acesso e
  authority, validar a viabilidade operacional e fixar com o cliente o threshold
  relativo à baseline. O contrato define antes a fórmula de sucesso e o que
  acontece se for inviável: redirecionar o First Loop ou converter o valor em
  crédito contratualmente definido. Nem build por obrigação de honrar o caixa,
  nem decisão unilateral sobre o valor recebido.
- **CT-GC-07-07 · Cash received × viability not yet observed:** pagamento não
  obriga a construir loop inviável; baseline, threshold relativo e fallback
  definidos antes de cobrar. O PG-GC-07-03 separa as duas coisas: antes de
  cobrar, a fórmula e o método da baseline; a medição, depois do acesso.
- **F-GC-07-15 · Proteção simétrica pós-pagamento:** contrato e caixa antecedem
  acesso e baseline, e o checkpoint pode contradizer a dor declarada; a proposta
  prevê sucesso relativo à baseline e saída por redirecionamento ou crédito.

Gates: o PG-GC-07-04 e a parte "antes de assinar ou cobrar" do PG-GC-07-03 em
`tasks/comercial/venda/testar-fechamento.md`; a parte "após o caixa, antes do
build", em `tasks/comercial/venda/testar-viabilidade.md`.

---

## Na Elpis

Leitura da conversão, não da fonte. No percurso pago privado, baseline medida e
threshold relativo ratificado são condição do VIÁVEL, antes do build; a exceção
de baseline da DR-04 (PG-GA-04-05) não dispensa este checkpoint. O valor e quem
o ratificou entram no First Loop Contract
(`artefatos/templates/implantacao/first-loop-contract.md`), e o First Loop Gate
continua antes da cobertura e do build. A exceção deliberada ao paid-first vai à
`tratar-excecao`, com o Nobel aprovando. CAIXA RECEBIDO se prova pelo
recebimento confirmado, registrado à mão no cartão
`artefatos/templates/venda/paid-handoff.md` até a integração com o Asaas passar
pela separação de credenciais (DC-GA-098).

---

## Referência rápida

| Fato              | Prova                                | Não prova                       |
| ----------------- | ------------------------------------ | ------------------------------- |
| Contrato assinado | instrumento comercial válido         | caixa, viabilidade              |
| Fatura emitida    | cobrança feita                       | caixa                           |
| Caixa recebido    | parcela inicial disponível           | viabilidade, authority, outcome |
| Checkpoint VIÁVEL | baseline, dados e threshold relativo | adoption, outcome               |

---

## Relacionados

- [Percurso comercial](percurso-comercial.md) — MAP-GC-07-A e os relógios
- [Economia da conta](economia-da-conta.md) — caixa ≠ receita ≠ contribuição
- `kb/campo/implantacao/concepts/first-loop.md` — o First Loop Contract
