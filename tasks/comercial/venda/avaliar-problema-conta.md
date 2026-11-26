---
id: avaliar-problema-conta
version: v5
executor: chief
perfil: padrao
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [doutrina, venda]
effect: read
integrations: []
---

# Avaliar problema e conta

Aplica o Selection Gate (PG-GA-01-01) a um par problema-conta e devolve
eligibility, prioridade e o primeiro loop candidato, ou o veto que tirou a
candidata.

Origem: PG-GA-01-01, MAP-GA-01-B, DC-GA-011, DC-GA-012, DC-GA-013, DC-GA-014,
DC-GA-025 e F-GA-01-06, em `~/Palantir/conversao/dr-01.md`; na operação
comercial, MC-GC-07-01 e DC-GC-07-014, em `~/Palantir/conversao/dr-07.md`.

## Entradas

| Entrada                               | Origem                                                        | Obrigatória |
| ------------------------------------- | ------------------------------------------------------------- | ----------- |
| Conta candidata e o que se sabe dela  | Nobel, pesquisa, CRM                                          | sim         |
| Problema operacional candidato        | Nobel, discovery                                              | sim         |
| Mercado ou segmento da conta          | Nobel, pesquisa                                               | não         |
| Saída da estimativa de valor, rótulos | `tasks/comercial/valor-do-problema/estimar-valor-problema.md` | não         |

## Pré-condições

- `kb/conselho/doutrina/concepts/selection-function.md` lido nesta sessão.
- O objeto avaliado é o par Problem × Account, não o segmento (DC-GA-011). Sem
  problema candidato, avalie só Market Prior e Account Viability e diga que
  Problem Fit ficou sem avaliação.

## Execução

Siga o gate na ordem; em cada veto, dê PASSA, NÃO PASSA ou SEM EVIDÊNCIA com a
evidência:

1. **Market Prior**: vale concentrar sourcing neste espaço? Veto: economia do
   mercado suporta ticket viável. Graduais: dor, dinâmica, acesso.
2. **Admissibility**: existe veto estrutural ativo? O slot está vazio
   (DC-GA-025); sem critério ativo, registre "slot vazio" e siga.
3. **Problem Fit**: o primeiro loop é consequente, acionável, observável e
   acessível? Os cinco vetos do MAP-GA-01-B; qualquer NÃO PASSA encerra.
4. **Account Viability**: sponsor ou operational ownership, capacidade de
   mudança e adoção e capacidade econômica suficientes? Qualquer NÃO PASSA
   encerra.
5. **Account Leverage**: entre contas viáveis, expansão interna, learning reuse
   e horizonte compatível. Só prioriza.
6. **First Loop**: nomeie a primeira decisão ou ação observável que será
   transformada.
7. **Nunca compensar veto com leverage.** Alto potencial de expansão não salva
   incapacidade institucional de mudar, porque o primeiro loop precisa acontecer
   de qualquer maneira (nota do Founder na fonte).

Regra local, não da fonte: SEM EVIDÊNCIA num veto não é PASSA nem NÃO PASSA; a
candidata fica pendente de discovery nesse veto, e a saída diz o que falta
descobrir. Só NÃO PASSA encerra a seleção; os vetos seguintes ficam NÃO
AVALIADO. A fonte não define o limiar de "suficiente": explicite o critério
usado em cada veto (no sponsor, por exemplo, presença, mandato e
disponibilidade) e, na dúvida, use SEM EVIDÊNCIA. Nota do Founder na fonte
(F-GA-01-06): separar os critérios que dá para analisar antes da primeira
reunião dos que só a discovery responde.

Regra local de 25-11-2026, não da fonte: a saída da `estimar-valor-problema`
entra, com o rótulo, como evidência da consequência (Problem Fit) e da
capacidade econômica (Account Viability), ao lado das condições da conta (caixa
e orçamento). Valor alto sem caixa não basta. O critério de "suficiente"
continua explícito em cada veto; a saída não cria critério novo de veto nem
score.

Regra importada da DR-14 (Parâmetros vigentes, item 3) e da instrução do Founder
de 13-11-2026, por decisão do Nobel de 25-11-2026, antes da conversão da DR-14:
em Account Viability, a capacidade econômica se julga pelo valor do problema
para a conta e pelas condições dela (caixa e orçamento), não pelo porte. Porte,
faturamento e capital social só ordenam contas na lista; não são evidência de
NÃO PASSA nem critério de "suficiente". Sem critério novo de veto nem score.

Linguagem: "função de seleção" é CANDIDATO no Léxico (multiplicativa: nunca
virar média); Admissibility é NÃO TRADUZIDO, termo da fonte; outcome, adoption e
reuse são CANDIDATO.

A operação comercial é da DR-07 (MC-GC-07-01, ADAPTAR/REFINAR): Market Prior
sugere mercado, VETO e GRADUAL ficam separados e o slot ADMISSIBILITY continua
aberto, sem veto por improviso; a falha é priorizar por setor, porte ou
interesse genérico em IA em vez de Problem × Account. ELEGÍVEL segue para a
pré-venda (`tasks/comercial/venda/testar-pre-venda.md`; condução em
`kb/comercial/venda/patterns/conduzir-venda.md`). A DR-07 não cria score dos
graduais; o WI-GA-03 do Closure Check segue como a fonte o declarou. No DEEPEN,
o novo par Problem × Account volta a esta task (Selection re-entry,
MAP-GA-CC-A): é nova seleção, com economic case próprio, e reuse pode reduzir
custo, não dispensa prova (DC-GC-07-014).

## Critérios de aceite

- [ ] Cada veto tem PASSA, NÃO PASSA, SEM EVIDÊNCIA ou NÃO AVALIADO (depois de
      um NÃO PASSA), com evidência e o critério de "suficiente" usado.
- [ ] Nenhum gradual compensou veto; não há média nem score sobre vetos.
- [ ] O veredito é um: elegível com prioridade, fora (com o veto), ou pendente
      de discovery (com os vetos sem evidência).
- [ ] Elegível nomeia o primeiro loop candidato.
- [ ] Nenhum NÃO PASSA em capacidade econômica fundado só em porte, faturamento
      ou capital social.

## Saída

Na resposta, neste formato:

```text
Par: {problema} × {conta}
Market Prior:      veto ... · graduais ...
Admissibility:     slot vazio | veto ativo ...
Problem Fit:       5 vetos ... · graduais ...
Account Viability: 3 vetos ...
Account Leverage:  graduais ...
Veredito: ELEGÍVEL (prioridade ...) | FORA (veto ...) | PENDENTE (discovery de ...)
Primeiro loop candidato: ...
```

## Falhas conhecidas

| Falha                                         | Resposta                                                                                    |
| --------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Segmento ótimo, conta sem sponsor             | FORA em Account Viability; segmento é só prior                                              |
| Pedido para "dar uma nota" à conta            | Score só sobre graduais e só com decisões reais que provem os pesos (HP-GA-007); vetos fora |
| Critério novo de exclusão sem constraint real | Não preenche Admissibility; leve ao Nobel                                                   |
| Expansão enorme, primeiro loop fraco          | Leverage não salva veto de Problem Fit                                                      |
