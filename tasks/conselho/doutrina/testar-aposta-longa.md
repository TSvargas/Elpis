---
id: testar-aposta-longa
version: v2
agents: [revisor-de-doutrina]
requires_tasks: []
kb_domains: [doutrina]
effect: write
integrations: []
argument-hint: "[aposta que se quer sustentar e por que precisa de tempo]"
---

# Testar aposta longa

Aplica o Long-Horizon Bet Gate (PG-GA-01-05) a uma aposta que se quer sustentar
porque "precisa de tempo" e prepara o registro que a DC-GA-020 exige antes do
commitment.

Origem: PG-GA-01-05, DC-GA-020, F-GA-01-12, F-GA-01-17 e MC-01-006, em
`~/Palantir/conversao/dr-01.md`.

## Entradas

| Entrada                              | Origem          | Obrigatória |
| ------------------------------------ | --------------- | ----------- |
| Aposta, deployment ou iniciativa     | Nobel ou agente | sim         |
| Por que ela precisaria de mais tempo | Nobel ou agente | sim         |
| Orçamento disponível                 | Nobel           | não         |

## Pré-condições

- `kb/conselho/doutrina/concepts/horizonte-longo.md` e
  `artefatos/decisoes-doutrina.md` lidos nesta sessão.
- Escrita: só no registro `artefatos/decisoes-doutrina.md`, depois que o Nobel
  aprovar o texto da entrada. A gravação acontece na conversa principal; como
  subagente, o revisor entrega a entrada pronta e não grava.

## Action Contract

- **Natureza:** escrita de engenharia (Git, diff, validador)
- **Alvo e mudança:** a seção Apostas de horizonte longo de
  `artefatos/decisoes-doutrina.md`, que ganha uma entrada no fim
- **Execution principal:** o Nobel, pela conversa principal; o revisor não
  grava
- **Right exigido:** EXECUTE da conversa principal, depois do APPROVE do Nobel
  sobre o texto
- **Risk tier:** MEDIUM: reversibilidade parcial (registro append-only, que se
  corrige com nova entrada) × alcance estreito (um registro interno)
- **Writeback externo:** não; nada sai do repositório
- **Execução pelo tier:** MEDIUM: o revisor propõe a entrada, o Nobel aprova, a
  conversa principal grava
- **Side effects:** nenhum
- **Postcondition:** a entrada está no fim da seção, igual ao texto aprovado
- **Audit:** a própria entrada, com veredito e evidência, e o commit no Git
- **Reconciliação:** `git diff` do registro contra o texto aprovado; diferença
  se corrige antes do commit

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

Responda às cinco perguntas, com a evidência de cada resposta:

1. Qual hipótese ou outcome justifica o horizonte?
2. Qual orçamento máximo de tempo, capacidade e capital se aceita?
3. Que evidência intermediária justifica continuar?
4. **Que evidência ou condição encerra a aposta?**
5. Quando a decisão será revista?

Regra: founder control protege a empresa de short-termism externo; não protege
uma tese contra falsificação. Persistência sem condição de saída é falha, não
long-termism. Sem resposta à pergunta 4, o veredito é NÃO SUSTENTAR. O executor
não cria orçamento, condição ou data e os apresenta como compromisso: o que não
veio da entrada fica SEM RESPOSTA e pode ir como sugestão separada.

Linguagem: outcome é CANDIDATO no Léxico, termo do Gate sem tradução Orison
aprovada.

## Critérios de aceite

- [ ] As cinco perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O veredito é SUSTENTAR (com as cinco respostas) ou NÃO SUSTENTAR (com o
      que falta).
- [ ] Nada foi gravado sem a aprovação do Nobel.

## Saída

A entrada no formato de `artefatos/decisoes-doutrina.md`, na resposta, com o
veredito; depois da aprovação, acrescentada ao fim da seção Apostas de horizonte
longo do registro.

## Falhas conhecidas

| Falha                                | Resposta                                  |
| ------------------------------------ | ----------------------------------------- |
| "Precisa de mais tempo", sem prazo   | NÃO SUSTENTAR até haver condição de saída |
| Revisão marcada passou               | Releia a entrada e reabra a decisão       |
| Founder decide sustentar mesmo assim | Registre como exceção doutrinária         |
