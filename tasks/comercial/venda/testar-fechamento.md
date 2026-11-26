---
id: testar-fechamento
version: v6
executor: chief
perfil: padrao
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [venda]
effect: read
integrations: []
---

# Testar fechamento

Aplica o Closing Economic Gate (PG-GC-07-04) e a parte "antes de assinar ou
cobrar" do Paid Handoff & Post-Cash Viability Gate (PG-GC-07-03) a uma proposta
ou contrato: diz se o instrumento carrega o objeto econômico, a fórmula de
sucesso, o método da baseline e o fallback de inviabilidade antes do pagamento,
e se o caixa inicial foi de fato recebido. É o closing comercial; o encerramento
do Project é a `testar-encerramento`.

Origem: PG-GC-07-04, PG-GC-07-03 (antes de assinar ou cobrar), MC-GC-07-04,
MC-GC-07-05, DC-GC-07-006, DC-GC-07-011, DC-GC-07-012, DC-GC-07-022, F-GC-07-05,
F-GC-07-06, F-GC-07-07, F-GC-07-15, CT-GC-07-05 e CT-GC-07-07, em
`~/Palantir/conversao/dr-07.md`; item 4 do gate da demo, em
`kb/comercial/design/concepts/estagio-de-evidencia.md`.

Linguagem: paid-first é TRADUZIDO; contrato é TRADUZIDO (unidade jurídica);
outcome é CANDIDATO.

## Entradas

| Entrada                                  | Origem           | Obrigatória |
| ---------------------------------------- | ---------------- | ----------- |
| Proposta ou minuta do contrato           | Nobel            | sim         |
| Saída da `testar-pre-venda`              | resposta, cartão | sim         |
| Estado do recebimento da parcela inicial | Nobel            | não         |
| Cartão `paid-handoff` da oportunidade    | cartão           | não         |

## Pré-condições

- `kb/comercial/venda/concepts/paid-first.md` lido nesta sessão.
- Contrato e dados financeiros do cliente ficam onde estão e não vão a Worker
  restrito (agy). Valores de credencial nunca entram na resposta.

## Execução

**Parte A · PG-GC-07-03, o que o contrato registra antes de assinar ou cobrar.**
Responda a cada item com a evidência no instrumento:

1. First Loop proposto e escopo preliminar; sponsor; operador ouvido ou risco
   documentado; condições de acesso e colaboração.
2. Fórmula ou critério de sucesso e método para medir a baseline. O valor final
   do threshold se fixa relativo à baseline real depois do acesso, por validação
   da autoridade do cliente, sempre antes do build e do First Loop Live; isso
   preserva o success criterion ex ante da DR-04 sem inventar número antes dos
   dados.
   - Regra local (25-11-2026): o critério de sucesso é a métrica da cadeia,
     relativo à baseline; a conversão em reais e a em horas da equipe não são
     critério de sucesso.
   - Quando houver estimativa da
     `tasks/comercial/valor-do-problema/estimar-valor-problema.md`, use o bloco
     "Para proposta e contrato" para preencher a métrica, o método da baseline e
     os confundidores no §2 do `paid-handoff`.
   - O condutor pactua a janela comparável e a registra no §2 do `paid-handoff`.
   - Quando houver estimativa, inclua o valor do problema na proposta com base e
     faixa juntas, rótulo e data, e, quando a cadeia tiver linha de horas, as
     horas da equipe ao lado, em horas, com a valoração marcada "não é caixa".
     Reais e horas nunca se somam. Bloqueie a proposta que apresenta só o
     máximo, soma reais e horas ou trata a estimativa como outcome, baseline ou
     garantia (MC-GC-07-05, CT-GC-07-05).
   - Peça externa com esse valor passa pela `testar-peca`.
3. Fallback de inviabilidade: se dados faltarem, premissas econômicas forem
   falseadas ou o loop for inviável, parar o build e aplicar a opção
   pré-pactuada (redirecionar o First Loop com escopo e authority revisados, ou
   converter em crédito contratual), com elegibilidade, valor, prazo e limites
   no instrumento. Sem reembolso automático presumido nem retenção unilateral.
4. Pagamento inicial substancial ou majoritário, prazo, owner do checkpoint,
   boundary de technical stewardship e responsabilidades institucionais.

**Parte B · PG-GC-07-04, Closing Economic Gate.** Três marcos comerciais:
CONTATO → PROPOSTA → CAIXA RECEBIDO.

1. Comprador, sponsor e operador ouvido (ou risco documentado) identificados.
2. Scope, exclusions, success logic preliminar, método relativo à baseline e
   fallback de inviabilidade antes do pagamento.
3. Preço, implantação, recorrência, infraestrutura e horas Founder estimadas;
   não prometer margem sem custo humano.
4. Contrato válido e caixa inicial efetivamente recebido. Signed, Invoiced e
   T-qualified são fatos auxiliares, não relógios.
5. O handoff para Projetos atribui owner ao viability checkpoint; o caixa libera
   acesso e checkpoint, não o build automático.

A task vale para a venda privada: procurement público não adota o upfront como
regra sem análise de legalidade e ciclo de empenho (handoff da DR-07 à DR-08).

Delivery da DR-04: Start · Foundation Ready · First Loop Live · Adopted ·
Outcome Observed; relógio extra só se uma falha observada justificar. O
pagamento não compra semantic authority (F-GC-07-07) nem autoriza prometer
métrica não demonstrada (CT-GC-07-05). Tarifa, percentual e parâmetros são da
DR-12; a cláusula final não se implementa neste gate.

Demo que pede dado, credencial ou engenharia real do cliente (item 4 do gate da
demo, encaminhado pela `testar-mock`) exige antes instrumento válido, caixa,
aprovação e acesso: esta task confere instrumento e caixa. Sessão com dado real
é o checkpoint da DR-07, não prova grátis de pré-venda.

Regras locais, não da fonte:

- Cada execução termina num veredito, sem esperar o pagamento dentro dela. Na
  proposta, rodam a Parte A e os itens 1 a 3 e 5 da Parte B, e o veredito é PODE
  ASSINAR E COBRAR ou BLOQUEADO. Depois do recebimento, a task roda de novo só
  para o item 4, e o veredito é FECHADO COM CAIXA ou BLOQUEADO. Os resultados
  dos dois gates ficam separados na saída.
- CAIXA RECEBIDO só com o recebimento confirmado; contrato assinado ou fatura
  emitida deixam o item 4 em NÃO (F-GC-07-06). Até a integração com o Asaas
  passar pela separação de credenciais, a confirmação é do Nobel, registrada no
  cartão `paid-handoff`.
- Trabalho customer-specific antes do CAIXA RECEBIDO é exceção ao paid-first
  (DC-GC-07-006): `tratar-excecao`, com o Nobel aprovando.
- O veredito é proposta; negociar e assinar são do Nobel com o cliente.

## Critérios de aceite

- [ ] Os quatro itens da Parte A e os cinco da Parte B respondidos, com a
      cláusula ou a evidência.
- [ ] O item 4 da Parte B só diz SIM com recebimento confirmado.
- [ ] Nenhum threshold numérico inventado antes da baseline.

## Saída

Na resposta, neste formato:

```text
Oportunidade: ... · Instrumento: proposta | contrato
PG-GC-07-03 (antes de assinar)
  1 First Loop, sponsor, operador, acesso: ...
  2 Fórmula de sucesso e método da baseline: ... | AUSENTE
  3 Fallback: REDIRECIONAR | CRÉDITO | AMBOS — limites ... | AUSENTE
  4 Pagamento inicial, owner do checkpoint, stewardship: ...
PG-GC-07-04
  1 Buyer, sponsor, operador: ...
  2 Scope, exclusions, fallback antes do pagamento: ...
  3 Preço e horas Founder estimadas: ...
  4 Contrato e caixa recebido: SIM | NÃO (assinado | faturado | pendente)
  5 Owner do checkpoint no handoff: ...
Marcos: CONTATO dd-mm-aaaa · PROPOSTA dd-mm-aaaa · CAIXA RECEBIDO dd-mm-aaaa | pendente
Veredito: PODE ASSINAR E COBRAR | FECHADO COM CAIXA → testar-viabilidade | BLOQUEADO ({itens})
```

## Falhas conhecidas

| Falha                                              | Resposta                                       |
| -------------------------------------------------- | ---------------------------------------------- |
| "Assinou, pode começar"                            | Item B4; sem recebimento não há caixa          |
| Threshold numérico na proposta                     | Item A2; fórmula agora, valor após a baseline  |
| Fallback "a combinar"                              | Item A3; sem fallback no instrumento, bloqueia |
| Preço sem horas Founder                            | Item B3; margem sem custo humano não vale      |
| "Pagou, então constrói"                            | Item B5; caixa libera checkpoint, não build    |
| Estimativa como resultado garantido ou só o máximo | Item A2; BLOQUEADO                             |
