# Economia da conta

> **Propósito**: como medir se uma conta e um loop valem a capacidade escassa do
> Founder: margem antes do Founder, custo-sombra da hora, contribuição econômica
> e contribuição por hora, sem contar o custo duas vezes.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-07.md`, MC-GC-07-09, F-GC-07-08,
> F-GC-07-16, CT-GC-07-08, DC-GC-07-016, DC-GC-07-017, DC-GC-07-024, MAP-GC-07-D
> e o I/O/Cost/Return mínimo (Bloco II, fechada após revisão Founder + Opus;
> captura de 18-10-2026)
>
> **Validado em**: 29-10-2026

---

## Visão geral

Toda descoberta, proposta, trabalho de campo e SUSTAIN consome o mesmo recurso
escasso: a hora do Founder (F-GC-07-16). Uma conta que parece rentável em caixa
pode consumir todas as horas futuras de sustain (CT-GC-07-08). Por isso a hora
Founder recebe um custo de referência interno, e a alocação olha a contribuição
econômica e a contribuição por hora, lado a lado. Expand e Scale da Palantir
ensinam economia de relação, não financiamento com perdas (F-GC-07-08): observar
a contribuição por conta e por loop, o custo de sustain e o custo incremental do
próximo loop.

Tarifa interna, capacidade-limite e thresholds são da DR-12. A DR-07 fixa a
forma do cálculo, não os números.

Linguagem: outcome, adoption, mock demo e implementation são CANDIDATO; O&M é
TRADUZIDO como Sustain; Account é TRADUZIDO (unidade comercial).

---

## O conceito

### MC-GC-07-09 · Founder-Scarce Account Economics (ADAPTAR · ADICIONAR)

Entradas: lead source, caixa recebido, custos não-Founder, horas Founder por
etapa (descoberta, closing, build ou campo, SUSTAIN, DEEPEN) e a tarifa de
referência interna. Saída: contribuição econômica e contribuição por hora
Founder, para priorizar segundo a capacidade escassa.

Os horizontes ficam separados: custo realizado de um lado, projeção do
stewardship recorrente do outro; caixa não é receita nem lucro; a carteira de
SUSTAIN impõe teto de capacidade mesmo sem expansão. Acquire, Expand e Scale são
lentes econômicas, não estágios novos de CRM.

### MAP-GC-07-D · Founder-Scarce Economic Relationship (reproduzido da fonte)

```text
ACQUIRE · effort de origem, diagnosis, closing e HORAS FOUNDER
  ↓
PAID VIABILITY CHECK · cash recebido + baseline + rota contratual
  ↓
FIRST LOOP · só build viável, scope real e preço protegido
  ↓
SUSTAIN · recurring cash/revenue - costs - custo-hora Founder
   ├─ DEEPEN · contribuição incremental × capacidade adicional
   └─ LEARN · leverage de manutenção sob DR-06

margem pré-Founder = receita alocável - custos não-Founder
custo-sombra Founder = horas Founder × tarifa interna/h
contribuição econômica = margem pré-Founder - custo-sombra Founder
contribuição por hora de capacidade = margem pré-Founder / horas Founder
comparar com tarifa interna; NÃO contar horas/custo duas vezes
```

Separar realizado de projetado e caixa de receita. A projeção de horas de
SUSTAIN limita quantas contas novas cabem.

Regras do cálculo, pela fonte: o custo Founder entra uma vez só (na contribuição
econômica, como custo-sombra; a contribuição por hora usa a margem pré-Founder);
com zero horas Founder, a métrica por hora não se aplica.

### As decisões

- **DC-GC-07-016 · Account Economics per Founder Hour** (ADAPTAR · ADICIONAR):
  tracking mínimo, por conta e por loop, de esforço de aquisição, caixa upfront,
  margem de implantação, burden recorrente, expansão e horas Founder × custo de
  referência interno. Alocação pela contribuição econômica e pela produtividade
  por hora Founder, inclusive o teto da carteira de SUSTAIN.
- **DC-GC-07-024 · Founder Hour Reference Cost** (ADAPTAR · ADICIONAR): toda
  hora Founder recebe a tarifa interna de referência, inclusive discovery,
  closing, campo ou build e stewardship contínuo; a margem por conta convive com
  a contribuição por hora escassa.
- **DC-GC-07-017 · Acquire/Expand/Scale as Diagnostic, Not CRM Stages** (ADAPTAR
  · ADICIONAR): ver contribuição e maturação; não importar cortes monetários nem
  prometer anos financiados em prejuízo.

### I/O/Cost/Return mínimo (fonte)

- **Prospection:** lista × mensagem × horas → conversas com atores relevantes ·
  custo trabalho e tools · retorno: descoberta de conta qualificada; conversão
  local desconhecida.
- **Diagnostic:** discovery humana × problema → hipótese de first loop · tempo
  do Founder · proposta paga correta, não outcome.
- **Mock demo:** asset reutilizável × dados sintéticos → possibilidade
  ilustrativa · horas de build e apresentação · hipótese de conversão, não prova
  operacional.
- **Closing:** scope × preço × buyer × termos → contrato assinado e caixa
  inicial · tempo de negociação · deployment financiado.
- **Implementation:** access do cliente e authority acordada → primeiro loop
  live · build, humano e infra · outcome adotado, validado ou falsificado.
- **SUSTAIN:** operação e stewardship → loop vivo e verdadeiro · manutenção e
  suporte mensais · contribuição recorrente e continuidade observada.
- **DEEPEN:** novo problema viável → novo first loop pago · discovery e build ·
  contribuição incremental.
- **LEARN:** field signals → conhecimento registrado ou promotion candidate ·
  abstração e lifecycle futuro · menos manutenção de N cópias, só se
  justificado.

---

## Na Elpis

Leitura da conversão, não da fonte. O registro por conta e por loop é o cartão
`artefatos/templates/venda/account-economics.md`; a revisão periódica roda em
`tasks/comercial/venda/revisar-conta.md` (PG-GC-07-05). Até a DR-12, a tarifa
interna é um valor que o Nobel declara como provisório (regra local). A conta
roda em `scripts/comercial/calcular-contribuicao.py`, que o condutor executa e o
`revisor-comercial` confere, criado depois de um ensaio manual conferido com
números fictícios (decisão do Nobel em 29-10-2026): o script calcula e confere a
consistência, não escolhe tarifa, não reconhece receita nem decide alocação.

---

## Referência rápida

| Número                 | Fórmula                                   |
| ---------------------- | ----------------------------------------- |
| Margem pré-Founder     | receita alocável − custos não-Founder     |
| Custo-sombra Founder   | horas Founder × tarifa interna/h          |
| Contribuição econômica | margem pré-Founder − custo-sombra Founder |
| Contribuição por hora  | margem pré-Founder ÷ horas Founder        |
| Horas Founder = 0      | por hora NÃO SE APLICA                    |

---

## Relacionados

- [Sustain, deepen e learn](sustain-deepen-learn.md) — o teto da carteira
- [Paid-first e viabilidade](paid-first.md) — upfront não é lucro
- `kb/conselho/doutrina/concepts/expansao-em-dois-eixos.md` — expansão
