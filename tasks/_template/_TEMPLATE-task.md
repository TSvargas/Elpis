<!--
  MOLDE DE TASK — v2

  Destino: tasks/{verbo-objeto}.md — kebab-case; o id é o nome do arquivo.
  Agentes referenciam a task por path em `dependencies.tasks`.
  Crie uma task quando a ação se repete e tem resultado verificável; ação única ou
  exploratória não vira task. Princípios: artefatos/README.md.
  Remova este comentário e as seções que não se aplicam.
-->
---
id: {verbo-objeto}
version: v1
agents: [{agente}]      # quem costuma executar; informativo, não restringe acesso
requires_tasks: []      # tasks que precisam ter rodado antes desta
kb_domains: []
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
