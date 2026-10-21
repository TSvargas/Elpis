---
id: testar-reconciliacao
version: v1
subtopico: ontologia
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [ontologia]
effect: read
integrations: []
argument-hint: "[Action externa já desenhada ou executada, e o que se esperava dela]"
---

# Testar reconciliação

Aplica o Reconciliation Gate (PG-GA-03-06) a uma Action externa: confere se o
contract declara como observar e reconciliar, ou inspeciona a evidência depois
da execução e propõe o tratamento da divergência. Também verifica os gatilhos de
revalidação semântica.

Origem: PG-GA-03-06, DC-GA-059, MC-03-004, MAP-GA-03-F, F-GA-03-13, F-GA-03-14
e F-GA-03-24, em `~/Palantir/conversao/dr-03.md`.

Linguagem: write-back, State e Policy são CANDIDATO no Léxico; Action é
TRADUZIDO.

## Entradas

| Entrada                                    | Origem          | Obrigatória |
| ------------------------------------------ | --------------- | ----------- |
| A Action externa e seu Action Contract     | deployment      | sim         |
| Modo: desenho ou depois da execução        | Nobel ou agente | sim         |
| Evidência das duas pontas (se depois)      | sistemas, logs  | não         |
| State Contract com gatilhos de revalidação | deployment      | não         |

## Pré-condições

- `kb/engenharia/ontologia/concepts/reconciliacao.md` lido nesta sessão.
- Credencial só pelo nome; leitura de sistema externo só com autorização da
  task que a pediu.

## Execução

**Modo desenho.** Confirme que o Action Contract declara como observar o
sistema-alvo e a representação, qual é a postcondition esperada e o que fazer
se divergir (DC-GA-059). Sem isso, o veredito é NÃO DECLARADA.

**Modo depois da execução**, A · reconciliação técnica, com a evidência:

1. resultado real no sistema-alvo;
2. estado da representação;
3. comparação com a postcondition esperada;
4. marca `consistent`, `pending` ou `failed`;
5. tratamento proposto: reconciliar, compensar ou escalar, e para quem.

Só então a execução pode ser considerada tecnicamente fechada (regra do gate).

**Nos dois modos**, B · revalidação semântica: liste os gatilhos registrados no
State Contract (mudança de processo, regra, owner, policy, definição
operacional, exceção recorrente) e diga se algum ocorreu. Consistência técnica
não prova correção semântica.

Regras locais, não da fonte: esta task só lê. Ela não compensa, não altera
estado e não fecha a execução sem observar as duas pontas; compensar e fechar
exigem um executor autorizado por Action Contract próprio. Evidência de uma só
ponta dá `pending`, nunca `consistent`. Convenção das marcas (local):
`pending` é observação incompleta ou divergência ainda reconciliável;
`failed` é efeito esperado que não ocorreu ou divergência que a reconciliação
não resolve, e pede compensar ou escalar.

## Critérios de aceite

- [ ] O modo está declarado.
- [ ] Desenho: observação, postcondition e tratamento de divergência
      conferidos.
- [ ] Depois da execução: as duas pontas observadas ou marcadas como ausentes,
      e a marca é uma das três.
- [ ] A revalidação semântica tem gatilhos conferidos ou a marca SEM
      EVIDÊNCIA.

## Saída

Na resposta, neste formato:

```text
Action: ... · Modo: desenho | depois da execução
Desenho: observação ... · postcondition ... · se divergir ...
Técnica (só depois da execução): alvo ... · representação ... · esperado ... → consistent | pending | failed
Tratamento proposto: reconciliar | compensar | escalar para ...
Revalidação semântica: gatilhos ... · ocorreu algum? ...
Veredito: DECLARADA | NÃO DECLARADA (desenho) · FECHÁVEL | PENDENTE | DIVERGENTE (execução)
```

## Falhas conhecidas

| Falha                                   | Resposta                                   |
| --------------------------------------- | ------------------------------------------ |
| "A tool respondeu sucesso"              | Leia o sistema; a resposta não é a verdade |
| Só a representação foi conferida        | `pending` até observar o sistema-alvo      |
| Divergência corrigida pela própria task | Esta task só propõe; compensar é Action    |
| Dados batem, mas a regra mudou          | Revalidação semântica, não técnica         |
