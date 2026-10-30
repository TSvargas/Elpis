---
id: testar-outcome
version: v3
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao]
effect: read
integrations: []
argument-hint: "[loop e o resultado que se quer declarar]"
---

# Testar outcome

Aplica o Outcome Gate (PG-GA-04-07) antes de declarar resultado: confere a
cadeia de atribuição e compara o resultado com o threshold acordado antes do
build.

Origem: PG-GA-04-07, DC-GA-083, DC-GA-084, DC-GA-089, MAP-GA-04-G, F-GA-04-17,
F-GA-04-18 e F-GA-04-26, em `~/Palantir/conversao/dr-04.md`.

Linguagem: outcome e adoption são CANDIDATO no Léxico; baseline, threshold e
attribution são termos da fonte.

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

O resultado é comparado com o threshold acordado; não se redefine sucesso
depois de observar o resultado. Claims financeiros de alta consequência exigem
evidência proporcionalmente mais forte (regra do gate). Testimonial não
substitui before/after (DC-GA-089).

Regras locais, não da fonte:

- Baseline ou threshold com data posterior ao live, ou ao build no caso do
  threshold, tira os elos 1 e 2: o veredito é EVIDÊNCIA INSUFICIENTE.
- A exceção de baseline do `testar-prontidao-live` abre o live, não o
  outcome: sem baseline, o elo 1 falta e o veredito é EVIDÊNCIA INSUFICIENTE.
  Como julgar esse caso é tensão da fonte (PG-GA-04-05 × PG-GA-04-07), levada
  ao Nobel; observação da conversão.
- Elo 4 usa o veredito do `testar-adoption`; sem ADOTADO, outcome não se
  atribui à capability.
- VALIDADO quando o resultado alcança o threshold com a cadeia completa;
  FALSIFICADO quando a cadeia está completa e o resultado fica abaixo;
  EVIDÊNCIA INSUFICIENTE quando falta elo. `Explicitly Abandoned` é decisão de
  quem tem authority, não veredito deste gate (DC-GA-084).
- Attribution confidence vem declarada com o motivo; não se escolhe nível para
  fechar o cartão. Claim econômico de alta consequência com confidence baixa ou
  sem motivo dá EVIDÊNCIA INSUFICIENTE, mesmo acima do threshold (a evidência
  cresce com a consequência).
- Candidato a script, depois da primeira execução manual conferida: ordem das
  datas (baseline e threshold antes do live) e comparação numérica com o
  threshold.
- VALIDADO aqui não publica nada. Levar o outcome a uma peça externa (site,
  proposta, caso) passa pela `testar-peca` (PG-GC-09-02, DR-09), com baseline,
  período, critério, validação do cliente e limites da atribuição
  (DC-GC-09-009) e a autorização do cliente.

## Critérios de aceite

- [ ] Os nove elos têm evidência ou estão marcados como falta.
- [ ] O threshold usado é o acordado antes do build.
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
Veredito: VALIDADO | FALSIFICADO | EVIDÊNCIA INSUFICIENTE (elos que faltam)
Learning para o fechamento: ...
```

## Falhas conhecidas

| Falha                                     | Resposta                                |
| ----------------------------------------- | --------------------------------------- |
| "O cliente adorou"                        | Testimonial; não é evidência de outcome |
| Threshold ajustado depois de ver o número | Usa o acordado; o novo não vale         |
| Melhora no mesmo período de outra causa   | Confounder declarado; confidence menor  |
| Baseline reconstruída depois do live      | Elo 1 falta; EVIDÊNCIA INSUFICIENTE     |
