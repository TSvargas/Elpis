---
id: testar-mudanca-operacional
version: v1
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao]
effect: read
integrations: []
argument-hint: "[loop e o Operational Workflow que ele toca]"
---

# Testar mudança operacional

Aplica o Minimum Necessary Operational Change (PG-GA-04-04) a um loop: diz se o
Operational Workflow atual se preserva ou qual é a menor mudança necessária,
quem a aprova e como a adoption será observada.

Origem: PG-GA-04-04, DC-GA-078, DC-GA-079, MC-04-005, MAP-GA-04-E e F-GA-04-11
a F-GA-04-14, em `~/Palantir/conversao/dr-04.md`.

Linguagem: workflow vai qualificado; aqui é o Operational Workflow do cliente.
Action é TRADUZIDO; adoption é CANDIDATO; capability é NÃO TRADUZIDO.

## Entradas

| Entrada                                 | Origem            | Obrigatória |
| --------------------------------------- | ----------------- | ----------- |
| First Loop Contract                     | deployment        | sim         |
| Descrição do Operational Workflow atual | operational owner | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/acao-operacional.md` lido nesta sessão.

## Execução

Responda às perguntas do gate, com a evidência:

1. O Operational Workflow atual já permite produzir outcome com a capability? Sim,
   preservar. Não, localizar o passo causal que bloqueia.
2. Qual é a menor mudança operacional necessária?
3. Quem possui authority para aprová-la?
4. Como a adoption será observada?

Evitar tanto o redesign por entusiasmo quanto conservar processo ruim por
princípio (regra do gate). Confira também o operational action path: como a
recommendation chega a quem tem authority para mudar o estado, pela Action
técnica ou por um humano autorizado (DC-GA-078, MAP-GA-04-E). Output que não
alcança authority não contribui causalmente (F-GA-04-12).

Regras locais, não da fonte:

- Quem aprova a mudança é função do cliente, em geral o operational owner;
  aprovação da Orison não vale.
- SEM AUTHORITY é mudança necessária sem aprovador. SEM CAMINHO é
  recomendação que não chega a um executor autorizado (caminho ausente,
  interrompido ou sem quem mude o estado), mesmo com aprovador nomeado.
- Com Action técnica no caminho, aponte os gates da DR-03
  (`testar-action-contract`, `testar-authority`) e não os reaplique.
- Quando um Execution Workflow da Elpis toca o Operational Workflow, liste o
  mapping da DC-GA-080 (observa, recomenda, executa, deixa humano) no First Loop
  Contract.

## Critérios de aceite

- [ ] As quatro perguntas têm resposta com evidência.
- [ ] O operational action path está declarado, com quem muda o estado.
- [ ] O veredito é PRESERVAR, MUDANÇA MÍNIMA, SEM AUTHORITY ou SEM CAMINHO.

## Saída

Na resposta, neste formato:

```text
Loop: ... · Operational Workflow: ...
1 Operational Workflow atual basta: sim | não (passo que bloqueia: ...)
2 Menor mudança: ...
3 Aprova: pessoa (função)
4 Adoption observada por: ...
Caminho até o estado real: Action técnica | humano aprova → sistema | humano por processo institucional
Veredito: PRESERVAR | MUDANÇA MÍNIMA | SEM AUTHORITY (sem aprovador) | SEM CAMINHO (não chega a quem muda o estado)
```

## Falhas conhecidas

| Falha                                     | Resposta                                |
| ----------------------------------------- | --------------------------------------- |
| Redesenhar o processo "aproveitando"      | Só o passo causal; o resto se preserva  |
| "Sem alterar a ordem do processo" sempre  | Conservação deixou de ser absoluta      |
| Recomendação sem destino com authority    | SEM CAMINHO; declare quem muda o estado |
| O Execution Workflow "substitui" a rotina | Adoption ocorre no Operational Workflow |
