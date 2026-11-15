---
id: testar-operacao-cliente
version: v2
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [funcoes, implantacao, ciclo-de-vida]
effect: read
integrations: []
argument-hint: "[loop adotado, quem opera hoje e o que se quer passar ao cliente]"
---

# Testar operação pelo cliente

Aplica o Customer Enablement Gate (PG-GA-05-05) a um loop live e adotado: diz
se o cliente tem ownership operacional suficiente para reduzir a operação
conduzida pela Orison, propõe o estado de Operating Maturity e lista o que
continua sob stewardship técnico da Orison.

Origem: PG-GA-05-05, DC-GA-105, DC-GA-106, DC-GA-112, MC-05-007, MAP-GA-05-G,
F-GA-05-21, F-GA-05-22 e F-GA-05-25, em `~/Palantir/conversao/dr-05.md`;
DC-GA-119, DC-GA-136, PG-GA-06-03 e CT-GA-035, em
`~/Palantir/conversao/dr-06.md`.

Linguagem: self-sufficiency é TRADUZIDO como Client Operational Ownership;
operator e lifecycle ownership são CANDIDATO; capability é NÃO TRADUZIDO;
workflow vai qualificado. "platform" é REJEITADO no Léxico e aparece só no
nome do estado `ORISON-PLATFORM-SUPPORTED`, citado da fonte.

## Entradas

| Entrada                                                 | Origem           | Obrigatória |
| ------------------------------------------------------- | ---------------- | ----------- |
| First Loop Contract, Actor Coverage e Adoption Evidence | deployment       | sim         |
| Quem opera hoje e o que se quer passar ao cliente       | Nobel ou cliente | sim         |
| Runbook, observability e caminho de escalation          | deployment       | não         |
| Veredito da `testar-adoption` para o loop               | deployment       | sim         |
| Cartão de classificação de artifacts do loop            | deployment       | não         |

## Pré-condições

- `kb/campo/funcoes/concepts/operacao-pelo-cliente.md` e
  `kb/engenharia/ciclo-de-vida/concepts/ownership-e-stewardship.md` lidos
  nesta sessão.
- O veredito da `testar-adoption` para o loop foi lido; sem ADOTADO, vale o
  modo diagnóstico das regras locais.
- Material de cliente fica onde está e não vai a Worker restrito (agy).

## Execução

Responda às seis perguntas do gate, com a evidência de cada resposta:

1. Client owner/operator entende o Operational Workflow?
2. Authority permanece claramente no cliente?
3. Runbook/observability/escalation são suficientes?
4. Routine operations funcionam sem intervenção contínua de pessoa Orison
   específica?
5. Semantic revalidation e change path estão conhecidos?
6. Quais responsabilidades técnicas customer-specific continuam sob
   stewardship da Orison conforme a boundary Founder já decidida e a
   formalização da DR-06?

Self-sufficiency = ownership suficiente para operar; não zero support e não
transferência automática de schema, Functions e Actions (regra do gate).
Estados possíveis: `ORISON-LED → JOINT → CLIENT-OPERATED →
ORISON-PLATFORM-SUPPORTED`; não são cronograma obrigatório nem promessa
universal, e `CLIENT-OPERATED` não transfere a manutenção técnica da
representação (DC-GA-106). Dependência permanente de uma pessoa específica para
explicar, operar ou consertar o loop indica knowledge, automation ou handoff
incompleto, salvo trabalho tácito ou de relacionamento legitimamente contínuo
(F-GA-05-22).

Operar e manter são direitos diferentes: o cliente pode operar o loop com a
Orison mantendo a representação (CT-GA-035, DC-GA-119). Transferir o
stewardship técnico ao cliente exige exceção explícita e capability real
(PG-GA-06-03); a Ontology mantida pelo cliente por default foi descartada
(DC-GA-136), e a premissa de reabertura é cliente excepcionalmente maduro que
demonstre capacidade e benefício econômico.

Regras locais, não da fonte:

- O estado proposto é o mais alto cujas condições as respostas sustentam com
  evidência; o estado é proposta, e a mudança de operação é decisão do cliente
  com a Orison. Nenhum estado é meta.
- A pergunta 6 lista as responsabilidades pela decisão do Founder, que a
  DR-06 formalizou (DC-GA-112, DC-GA-119: schema, Functions, Actions e
  artifacts relacionados da representação customer-specific), com as
  respostas do Customer-Specific Stewardship Gate (PG-GA-06-03) que a
  `classificar-artifact` deu para esses artifacts. Escopo, SLA e preço do
  stewardship seguem com a DR-12.
- A pergunta 4 nomeia a pessoa da Orison de quem a rotina ainda depende, se
  houver, e diz se a dependência é legítima (tácita ou de relacionamento) ou
  lacuna de knowledge, automation ou handoff.
- Sem veredito ADOTADO da `testar-adoption`, a task roda em modo diagnóstico:
  registra o estado atual observado e as faltas, e a redução da operação
  conduzida pela Orison fica bloqueada. O limite da proposta é ORISON-LED, o
  que não prova que a operação atual seja ORISON-LED.
- Leitura local, não da fonte: ORISON-PLATFORM-SUPPORTED exige, além do que
  sustenta CLIENT-OPERATED, evidência de capabilities compartilhadas que a
  Orison já mantém e das quais o loop depende; suporte técnico sozinho não
  basta para inferi-lo.
- No loop interno, a Orison é a instituição-alvo; o gate testa se a rotina
  roda sem depender da sessão que a construiu.

## Critérios de aceite

- [ ] As seis perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O estado proposto é um dos quatro, com as condições que o sustentam.
- [ ] A pergunta 6 lista o que fica com a Orison, e CLIENT-OPERATED não aparece
      como transferência de manutenção técnica.

## Saída

Na resposta, neste formato:

```text
Loop: ... · Estado atual observado: ... · Modo: normal | diagnóstico (sem ADOTADO)
1 Entende o Operational Workflow: ... · 2 Authority no cliente: ...
3 Runbook / observability / escalation: ...
4 Rotina sem pessoa Orison específica: sim | não (de quem; legítima | lacuna) |
  SEM EVIDÊNCIA
5 Revalidação semântica e change path: ...
6 Fica sob stewardship técnico da Orison: ...
Estado proposto: ORISON-LED | JOINT | CLIENT-OPERATED | ORISON-PLATFORM-SUPPORTED
Falta para o próximo estado: ...
```

## Falhas conhecidas

| Falha                                  | Resposta                                    |
| -------------------------------------- | ------------------------------------------- |
| "Cliente autônomo = Orison sai"        | Self-sufficiency não é zero support         |
| CLIENT-OPERATED inclui manter o schema | Manutenção técnica fica com a Orison        |
| Estado como cronograma do contrato     | Maturity model possível, não promessa       |
| Só o Nobel sabe consertar o loop       | Pergunta 4: lacuna, salvo trabalho legítimo |
| Cliente quer assumir a Ontology        | Exceção explícita e capability real         |
