---
id: tratar-excecao-doutrina
version: v2
agents: [revisor-de-doutrina]
requires_tasks: []
kb_domains: [doutrina]
effect: write
integrations: []
argument-hint: "[decisão material e o princípio que ela contraria]"
---

# Tratar exceção doutrinária

Aplica o Doctrine Exception Gate (PG-GA-01-03) a uma decisão material que
contraria um princípio: prepara a exceção explícita e, se a exceção se repete,
pede a reabertura do princípio.

Origem: PG-GA-01-03, DC-GA-023, F-GA-01-13 e GP-GA-004, em
`~/Palantir/conversao/dr-01.md`.

## Entradas

| Entrada               | Origem          | Obrigatória |
| --------------------- | --------------- | ----------- |
| Decisão material      | Nobel ou agente | sim         |
| Princípio contrariado | Nobel ou agente | sim         |
| Rationale da exceção  | Nobel           | sim         |

## Pré-condições

- `kb/conselho/doutrina/concepts/doutrina-como-decisao.md` e
  `artefatos/decisoes-doutrina.md` lidos nesta sessão.
- Escrita: só no registro `artefatos/decisoes-doutrina.md`, depois que o Nobel
  aprovar o texto da entrada. A gravação acontece na conversa principal; como
  subagente, o revisor entrega a entrada pronta e não grava.

## Action Contract

- **Natureza:** escrita de engenharia (Git, diff, validador)
- **Alvo e mudança:** a seção Exceções de `artefatos/decisoes-doutrina.md`, que
  ganha uma entrada no fim
- **Execution principal:** o Nobel, pela conversa principal; o revisor não
  grava
- **Right exigido:** EXECUTE da conversa principal, depois do APPROVE do Nobel
  sobre o texto
- **Risk tier:** MEDIUM: reversibilidade parcial (registro append-only, que se
  corrige com nova entrada) × alcance estreito (um registro interno)
- **Writeback externo:** não; nada sai do repositório
- **Execução pelo tier:** MEDIUM: o revisor propõe a entrada, o Nobel aprova, a
  conversa principal grava
- **Side effects:** nenhum; reincidência vira pedido de reabertura, não escrita
- **Postcondition:** a entrada está no fim da seção, igual ao texto aprovado
- **Audit:** a própria entrada, com princípio, rationale e authority, e o
  commit no Git
- **Reconciliação:** `git diff` do registro contra o texto aprovado; diferença
  se corrige antes do commit

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Identifique explicitamente o princípio (ID da doutrina ou texto).
2. Registre a exceção e o rationale.
3. Registre quem tem authority para a exceção.
4. Trate a decisão como exceção, não como nova regra automática.
5. Procure no registro ocorrências anteriores. Regra local: o recorte é o
   princípio violado; liste todas as exceções anteriores a ele. Se a exceção se
   repete ou revela premissa errada, o princípio é reaberto: diga isso e
   encaminhe ao Nobel, em vez de empilhar outra exceção.

Sem rationale, a entrada fica incompleta: devolva pedindo o rationale ao Nobel e
não grave.

Implementação mínima: a entrada no registro, sem committee, votação ou estrutura
adicional.

## Critérios de aceite

- [ ] Princípio, exceção, rationale e authority estão na entrada.
- [ ] A busca por ocorrências anteriores foi feita e está na entrada.
- [ ] Reincidência virou pedido de reabertura, não nova exceção.
- [ ] Nada foi gravado sem a aprovação do Nobel.

## Saída

A entrada no formato de `artefatos/decisoes-doutrina.md`, na resposta; depois da
aprovação, acrescentada ao fim da seção Exceções do registro.

## Falhas conhecidas

| Falha                               | Resposta                                    |
| ----------------------------------- | ------------------------------------------- |
| Exceção sem princípio identificado  | Pare e identifique o princípio antes        |
| Segunda ocorrência da mesma exceção | Pedido de reabertura do princípio ao Nobel  |
| Pedido para gravar sem aprovação    | Não grava; entrega a entrada para aprovação |
