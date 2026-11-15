---
id: revisar-conta
version: v1
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [venda, implantacao]
effect: read
integrations: []
argument-hint: "[conta com loop adotado: cartão account-economics, First Loop Contract e horas do período]"
---

# Revisar conta

Aplica o SUSTAIN / DEEPEN / LEARN Account Review (PG-GC-07-05) a uma conta com
loop adotado: diz se as obrigações de SUSTAIN continuam verdadeiras e custeadas,
quanto resta de capacidade Founder na carteira, se há DEEPEN que mereça nova
seleção e que padrões merecem o gate de promoção.

Origem: PG-GC-07-05, MC-GC-07-06, MC-GC-07-07, MC-GC-07-08, MC-GC-07-09,
DC-GC-07-013, DC-GC-07-014, DC-GC-07-015, DC-GC-07-016, DC-GC-07-017,
DC-GC-07-022, DC-GC-07-024, F-GC-07-08, F-GC-07-12, F-GC-07-13, F-GC-07-16,
CT-GC-07-06, CT-GC-07-08 e MAP-GC-07-D, em `~/Palantir/conversao/dr-07.md`.

Linguagem: O&M é TRADUZIDO como Sustain; outcome, adoption e reuse são
CANDIDATO.

## Entradas

| Entrada                                         | Origem          | Obrigatória |
| ----------------------------------------------- | --------------- | ----------- |
| Cartão `account-economics` da conta, atualizado | cartão          | sim         |
| First Loop Contract e evidências de cada loop   | cartões do loop | sim         |
| Horas Founder do período, por etapa             | Nobel           | sim         |
| Recebimentos e custos não-Founder do período    | Nobel           | sim         |
| Saída do script de contribuição, com o comando  | condutor        | sim         |

## Pré-condições

- `kb/comercial/venda/concepts/sustain-deepen-learn.md` e `economia-da-conta.md`
  lidos nesta sessão.
- Dados financeiros e de cliente ficam onde estão e não vão a Worker restrito (agy).

## Execução

Responda às seis perguntas do PG-GC-07-05, com a evidência de cada uma:

1. SUSTAIN: reconciliation, semantic revalidation, usage e adoption e technical
   stewardship continuam verdadeiros?
2. As horas Founder do sustain mensal, inclusive revalidação semântica e
   relações humanas, foram registradas? Qual é a capacidade remanescente da
   carteira?
3. Recebimento ou receita, custos não-Founder, contribuição econômica líquida e
   contribuição por hora Founder foram registrados sem dupla contagem?
4. DEEPEN: há problema novo, sponsor e operador do loop novo identificados e
   economics incrementais? Falta de qualquer um é a falha do MC-GC-07-07; não
   precisam ser pessoas novas nem distintas. A conta ou o loop novo não
   compromete as obrigações de SUSTAIN existentes?
5. LEARN: quais padrões ou traces merecem o Promotion Candidate Gate das
   DR-05/06? Reuse real é distinto de retórica de cross-sell.
6. Renewal, contraction e mudanças de semântica têm responsável e entram no
   custo recorrente?

Regra do gate: SUSTAIN independe de expansão; DEEPEN independe de productização.
Tarifa e thresholds são da DR-12. A conta da pergunta 3 segue o MAP-GC-07-D:
margem pré-Founder = receita alocável − custos não-Founder; custo-sombra = horas
Founder × tarifa interna; contribuição econômica = margem pré-Founder −
custo-sombra; contribuição por hora = margem pré-Founder ÷ horas Founder; zero
horas, por hora NÃO SE APLICA; realizado e projetado separados; caixa ≠ receita.
A conta roda em script, e quem roda é o condutor (o Nobel ou a sessão que ele
designa), por loop, horizonte e período, com
`python3 scripts/comercial/calcular-contribuicao.py --horizonte {realizado|projetado} --periodo {período} --receita {R$} --custos {R$} --tarifa {R$/h} --horas {etapa}={h}`
(uma `--horas` por etapa: originacao, descoberta, closing, checkpoint, build,
sustain, deepen); o condutor registra no cartão as entradas e a saída. Este
papel só lê: confere que a saída registrada corresponde às entradas do mesmo
loop, horizonte e período, e que o comando é o do script. Saída ausente, erro do
script ou entradas de períodos diferentes deixam a pergunta 3 SEM EVIDÊNCIA.

Regras locais, não da fonte:

- O ritmo da revisão é do Nobel; a primeira roda no Adopted do primeiro loop da
  conta. Ela observa custos e obrigações; não antecipa prova de outcome nem
  elegibilidade de prova social (DC-GC-07-019).
- Até a DR-12, a tarifa interna é o valor declarado pelo Nobel como provisório,
  anotado no cartão; sem valor declarado, a pergunta 3 fica SEM EVIDÊNCIA.
- Pergunta 1 com NÃO aponta a obrigação que deixou de ser verdadeira e vai ao
  `revisor-implantacao` (revalidação, reconciliation, operação pelo cliente);
  não é o gate de saúde operacional, que segue sem fonte.
- DEEPEN com resposta SIM volta à `avaliar-problema-conta` com o par novo
  (DC-GC-07-014); LEARN segue pela `testar-aprendizado`.

## Critérios de aceite

- [ ] As seis perguntas respondidas, com evidência ou SEM EVIDÊNCIA.
- [ ] A conta da pergunta 3 mostra os quatro números e não conta o custo Founder
      duas vezes.
- [ ] DEEPEN e LEARN encaminhados à task certa, sem upsell nem promoção
      automática.

## Saída

Na resposta, neste formato:

```text
Conta: ... · Período: ... · Loops adotados: ...
1 SUSTAIN verdadeiro: SIM | NÃO ({obrigação}) | SEM EVIDÊNCIA
2 Horas Founder no sustain: ... h/mês · capacidade remanescente: ...
3 Margem pré-Founder ... · custo-sombra ... · contribuição ... · por hora ... (realizado | projetado)
4 DEEPEN: candidato {problema} → avaliar-problema-conta | nenhum | compromete SUSTAIN
5 LEARN: {padrões} → testar-aprendizado | nenhum
6 Renewal, contraction, semântica: responsável ... | SEM RESPONSÁVEL
Leitura: SUSTAIN CUSTEADO | SUSTAIN SUBCUSTEADO | CARTEIRA NO TETO | ...
```

## Falhas conhecidas

| Falha                                    | Resposta                                |
| ---------------------------------------- | --------------------------------------- |
| Contrato longo como prova de valor       | Pergunta 1; obrigação real, não duração |
| Margem nominal sem horas Founder         | Pergunta 3; custo-sombra obrigatório    |
| Hora Founder na margem e no custo-sombra | Dupla contagem; recalcule               |
| "Conhecemos a conta, vendemos mais um"   | DEEPEN é nova seleção (DC-GC-07-014)    |
| Reuse de mock como padrão a promover     | Não é segundo contexto (MC-GC-07-08)    |
