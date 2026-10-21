<!--
  MOLDE DE TASK — v2

  Destino: tasks/{topico}/{verbo-objeto}.md — kebab-case; o id é o nome do
  arquivo, único na Elpis; tópico e subtópico de artefatos/topicos.yaml.
  O agente dono referencia a task por path em `dependencies.tasks`.
  Crie uma task quando a ação se repete e tem resultado verificável; ação única ou
  exploratória não vira task. Classificação: artefatos/diretriz-de-criacao.md.
  Princípios: artefatos/README.md.
  Validação: python3 scripts/engenharia/validar-ativos.py.
  Remova este comentário e as seções que não se aplicam.
-->
---
id: {verbo-objeto}
version: v1
subtopico: {subtopico}  # de artefatos/topicos.yaml; omita se o tópico ainda não tem um para a task
agents: [{agente}]      # dono primeiro; informativo, não restringe acesso
requires_tasks: []      # tasks que precisam ter rodado antes desta, por path
kb_domains: []
effect: read            # read: lê, calcula, propõe | write: muda estado fora do próprio artefato
integrations: []        # ids de artefatos/contracts/INTEGRATION_CONTRACTS.yaml que a task chama
argument-hint: "[{entrada}]"
---

# {Verbo objeto, em linguagem natural}

{Uma ou duas frases: o resultado que a task produz e para quê.}

## Entradas

| Entrada | Origem                          | Obrigatória |
| ------- | ------------------------------- | ----------- |
| {nome}  | {operador, agente, KB, sistema} | {sim/não}   |

## Pré-condições

- {O que precisa ser verdade antes, e o que fazer se não for: parar e reportar,
  ou seguir com ressalva.}
- {Com `effect: write`: a autorização exigida antes da primeira mutação e o
  registro feito antes de escrever.}

## Execução

{O que precisa ser feito. Passos numerados só quando a ordem ou o método é regra
de negócio; caso contrário, deixe o como ao agente.}

## Critérios de aceite

- [ ] {Resultado verificável que encerra a task}

## Saída

{O que é produzido, onde é gravado e em que formato. Formato fixo só se outro
ativo o consome.}

## Falhas conhecidas

| Falha      | Resposta      |
| ---------- | ------------- |
| {situação} | {o que fazer} |
