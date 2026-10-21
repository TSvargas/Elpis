---
id: testar-action-contract
version: v1
subtopico: ontologia
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [ontologia]
effect: read
integrations: []
argument-hint: "[Action proposta: o que muda, onde e por quem]"
---

# Testar Action Contract

Aplica o Action Contract Gate (PG-GA-03-04) a uma Action material, preenche o
cartão de Action Contract com o risk tier e diz se ela pode entrar em produção
ou o que falta.

Origem: PG-GA-03-04, DC-GA-053, DC-GA-056, MAP-GA-03-E, F-GA-03-12 e
F-GA-03-19, em `~/Palantir/conversao/dr-03.md`.

Linguagem: Action é TRADUZIDO (mutação técnica governada); write-back e Audit
são CANDIDATO; agent é NÃO TRADUZIDO. "Action Contract" é contract técnico.

## Entradas

| Entrada                                     | Origem          | Obrigatória |
| ------------------------------------------- | --------------- | ----------- |
| A Action: o que muda, em que sistema        | Nobel ou agente | sim         |
| Quem executa e sob que identidade           | Nobel ou agente | não         |
| Cartões de State e Authority já preenchidos | deployment      | não         |

## Pré-condições

- `kb/engenharia/ontologia/concepts/function-e-action.md` lido nesta sessão.
- Cartão `artefatos/templates/ontologia/action-contract.md` aberto.
- A operação já foi classificada como Action (`testar-function-action`).

## Execução

Confira cada item do gate, com a evidência:

1. target e mudança de estado esperada;
2. inputs e preconditions;
3. execution principal;
4. right ou authority exigida;
5. **risk tier definido no design, por reversibilidade × alcance**;
6. writeback externo: **+1 tier por padrão**, salvo justificativa explícita;
7. side effects declarados;
8. postcondition esperada;
9. audit proporcional ao risco;
10. caminho de falha e reconciliação.

Nenhuma Action material entra em produção sem os dez (regra do gate). O tier
decide a execução (DC-GA-056, MAP-GA-03-E): LOW, execução delegada + audit;
MEDIUM, agent propõe, humano aprova, sistema executa; HIGH, agent analisa e
recomenda, humano decide e executa, salvo delegação explícita posterior, que o
cartão registra com quem a deu e a evidência.

Regras locais, não da fonte:

- PRONTA PARA PRODUÇÃO diz que o contract está completo, não autoriza executar;
  a execução depende do Authority Contract e de quem aprova pelo tier. Faltando
  item, o veredito é INCOMPLETA, com a lista.
- Sem evidência de reversibilidade ou de alcance, o tier fica NÃO DEFINIDO e o
  veredito é INCOMPLETA; não escolha um nível para fechar o cartão. Envolver
  dinheiro não basta para HIGH: money-out é saída de dinheiro demonstrada.
- O +1 do writeback sobre um tier-base HIGH mantém HIGH; registre que o +1 foi
  aplicado.
- Material de cliente fica onde está.

## Critérios de aceite

- [ ] Os dez itens têm resposta com evidência ou estão marcados sem resposta.
- [ ] O tier mostra reversibilidade, alcance e o +1 de writeback, ou a
      justificativa para não subir, ou está NÃO DEFINIDO com o que falta.
- [ ] Em HIGH, quem executa é humano, ou a delegação explícita está
      registrada.
- [ ] O veredito é PRONTA PARA PRODUÇÃO ou INCOMPLETA, e o cartão está
      preenchido.

## Saída

Na resposta, neste formato, seguido do cartão preenchido:

```text
Action: ...
1–10: item → resposta com evidência
Tier: reversibilidade ... × alcance ... = ... ; writeback +1? ... ; final: LOW | MEDIUM | HIGH | NÃO DEFINIDO
Execução pelo tier: delegada | agent propõe e humano aprova | humano decide e executa (delegação explícita: ...)
Veredito: PRONTA PARA PRODUÇÃO | INCOMPLETA — o que falta
```

## Falhas conhecidas

| Falha                                | Resposta                                 |
| ------------------------------------ | ---------------------------------------- |
| Tier escolhido depois de pronta      | O tier nasce no desenho                  |
| Writeback sem +1 e sem justificativa | Suba um tier ou justifique               |
| "A API devolve 200, então deu certo" | Postcondition se observa nas duas pontas |
| Money-out tratado como LOW           | Irreversível e sensível: HIGH            |
| Principal é "o agente"               | Identidade de agente não é principal     |
