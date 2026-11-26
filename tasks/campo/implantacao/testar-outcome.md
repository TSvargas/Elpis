---
id: testar-outcome
version: v7
executor: chief
perfil: padrao
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao, competencia-decisoria]
effect: read
integrations: []
---

# Testar outcome

Aplica o Outcome Gate (PG-GA-04-07) antes de declarar resultado: confere a
cadeia de atribuição e compara o resultado com o threshold acordado antes do
build.

Origem: PG-GA-04-07, DC-GA-083, DC-GA-084, DC-GA-089, MAP-GA-04-G, F-GA-04-17,
F-GA-04-18 e F-GA-04-26, em `~/Palantir/conversao/dr-04.md`; PG-GC-10-04 (itens
2 e 3), DC-GC-10-007, DC-GC-10-008 e F-GC-10-11, em
`~/Palantir/conversao/dr-10.md`.

Linguagem: outcome e adoption são CANDIDATO no Léxico; capability é NÃO
TRADUZIDO; baseline, threshold e attribution são termos da fonte.

## Entradas

| Entrada                                         | Origem     | Obrigatória |
| ----------------------------------------------- | ---------- | ----------- |
| Cartão Outcome Evidence, antes e depois do live | deployment | sim         |
| Veredito do `testar-adoption`                   | deployment | sim         |
| First Loop Contract (threshold e horizonte)     | deployment | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/outcome.md` e o cartão
  `artefatos/templates/implantacao/outcome-evidence.md` lidos nesta sessão.

## Execução

Antes de declarar resultado, confira cada elo, com a evidência:

1. baseline **medida antes do live**;
2. success criterion/threshold **definido ex ante**;
3. intervention;
4. evidência de adoption/use;
5. changed behavior/action;
6. metric after;
7. time window;
8. confounders e counterfactual quality;
9. attribution confidence.

**Elo 6 e claim econômico (regra local, 25-11-2026).** Com os snapshots de valor
do `checkpoint` e do `resultado`, o condutor roda a reconciliação, que este
papel só confere:

```sh
python3 scripts/comercial/calcular-valor-problema.py reconciliar CHECKPOINT RESULTADO
```

| Saída da reconciliação | Uso no gate                                         |
| ---------------------- | --------------------------------------------------- |
| Variação total         | insumo; nunca sozinha no claim econômico            |
| efeito da métrica      | base do claim econômico, demais fatores na baseline |
| Restante               | parte devida às demais variáveis                    |
| Comparação com limiar  | numérica, com a ordem das datas contra o live       |

O claim econômico usa o efeito da métrica, nunca só a variação total. A saída é
insumo, não veredito: attribution confidence, confundidores e a validação do
cliente continuam valendo.

Linha de horas reconcilia em horas; o efeito da métrica em horas é claim
separado do efeito em reais, nunca somado a ele.

O resultado é comparado com o threshold acordado; não se redefine sucesso depois
de observar o resultado. Claims financeiros de alta consequência exigem
evidência proporcionalmente mais forte (regra do gate). Testimonial não
substitui before/after (DC-GA-089).

Regras locais, não da fonte:

- Baseline ou threshold com data posterior ao live, ou ao build no caso do
  threshold, tira os elos 1 e 2: o veredito é EVIDÊNCIA INSUFICIENTE.
- A exceção de baseline do `testar-prontidao-live` abre o live, não o outcome:
  sem baseline, o elo 1 falta e o veredito é EVIDÊNCIA INSUFICIENTE. Como julgar
  esse caso é tensão da fonte (PG-GA-04-05 × PG-GA-04-07), levada ao Nobel;
  observação da conversão.
- Elo 4 usa o veredito do `testar-adoption`; sem ADOTADO, outcome não se atribui
  à capability.
- VALIDADO quando o resultado alcança o threshold com a cadeia completa;
  FALSIFICADO quando a cadeia está completa e o resultado fica abaixo; EVIDÊNCIA
  INSUFICIENTE quando falta elo. `Explicitly Abandoned` é decisão de quem tem
  authority, não veredito deste gate (DC-GA-084).
- Attribution confidence vem declarada com o motivo; não se escolhe nível para
  fechar o cartão. Claim econômico de alta consequência com confidence baixa ou
  sem motivo dá EVIDÊNCIA INSUFICIENTE, mesmo acima do threshold (a evidência
  cresce com a consequência).
- A comparação numérica com o threshold e a ordem das datas contra o live rodam
  na reconciliação de `calcular-valor-problema.py`; a conferência de threshold
  "antes do build" segue manual.
- VALIDADO aqui não publica nada. Levar o outcome a uma peça externa (site,
  proposta, caso) passa pela `testar-peca` (`kb/comercial/design/`), com
  baseline, período, critério, validação do cliente e limites da atribuição e a
  autorização do cliente.

### PG-GC-10-04 · itens 2 e 3 (DR-10)

O Ownership and Outcome Gate da DR-10 roda repartido
(`kb/conselho/competencia-decisoria/concepts/ownership-e-outcome.md`). Aqui
rodam os itens 2 e 3, cada um com resultado próprio:

2. Baseline e success logic foram pactuados; threshold real confirmado após
   access?
3. A Orison distingue medir de validar outcome?

A Orison mede e organiza; o cliente valida outcome, semantic meaning e adoption
(DC-GC-10-007 · CONVERTER · MANTER, DC-GA-097). Contrato e caixa vêm antes dos
dados; baseline real e threshold relativo se confirmam após o acesso e antes do
build, com fallback pactuado (DC-GC-10-008 · CONVERTER · MANTER, F-GC-10-11,
DC-GC-07-023).

Regras locais, não da fonte:

- Item 2 consome a evidência do checkpoint de viabilidade (`testar-viabilidade`)
  e do First Loop Contract; não refaz o checkpoint.
- Item 3 pergunta se a competência é respeitada: SIM quando a Orison só mede e
  organiza e a validação fica com o cliente; NÃO quando a Orison, a Elpis ou o
  Builder se apresentam como quem valida. O estado da validação do cliente é
  outro campo: o veredito VALIDADO desta task é **parecer técnico da Elpis**
  sobre a cadeia e o threshold, e outcome validado é o que o cliente valida, com
  quem e quando. Sem essa validação, o campo fica PENDENTE DO CLIENTE, o
  fechamento não é `Outcome Validated` e nenhuma peça ou relatório chama o
  resultado de outcome validado.
- O item 2 fica NÃO AVALIADO antes de haver resultado a declarar.

## Critérios de aceite

- [ ] Os nove elos têm evidência ou estão marcados como falta.
- [ ] O cartão Outcome Evidence traz o veredito técnico e a validação do cliente
      em campos separados.
- [ ] O threshold usado é o acordado antes do build.
- [ ] Os itens 2 e 3 do PG-GC-10-04 têm resultado próprio, e a validação do
      cliente aparece separada do parecer técnico.
- [ ] O veredito é VALIDADO, FALSIFICADO ou EVIDÊNCIA INSUFICIENTE, com o
      learning para o fechamento do First Loop Contract.

## Saída

Na resposta, neste formato:

```text
Loop: ...
Baseline: valor ... em ... (antes do live: sim | não) · Threshold: valor ... acordado em ...
Elos 3 a 9: ok | falta (evidência)
Resultado × threshold: ... × ...
Attribution confidence: ... (por quê)
Veredito técnico: VALIDADO | FALSIFICADO | EVIDÊNCIA INSUFICIENTE (elos que faltam)
Validação do cliente: pessoa · função · data | PENDENTE DO CLIENTE
PG-GC-10-04 · item 2 · baseline, success logic e threshold pós-access: SIM | NÃO | NÃO AVALIADO
PG-GC-10-04 · item 3 · medir ≠ validar respeitado: SIM | NÃO (quem se apresentou como validador)
Learning para o fechamento: ...
```

## Falhas conhecidas

| Falha                                     | Resposta                                |
| ----------------------------------------- | --------------------------------------- |
| "O cliente adorou"                        | Testimonial; não é evidência de outcome |
| Threshold ajustado depois de ver o número | Usa o acordado; o novo não vale         |
| Melhora no mesmo período de outra causa   | Confounder declarado; confidence menor  |
| Baseline reconstruída depois do live      | Elo 1 falta; EVIDÊNCIA INSUFICIENTE     |
