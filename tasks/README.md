# tasks/ — tasks Orison

Uma task é uma ação repetível com resultado verificável: entradas,
pré-condições, execução, critérios de aceite e saída. Agentes executam tasks;
workflows as encadeiam.

## Convenção

```
tasks/{verbo-objeto}.md
```

Flat, kebab-case, verbo no infinitivo e objeto específico (`qualificar-lead.md`,
`reconciliar-receita.md`). O `id` é o nome do arquivo. Sem pastas ou prefixos
por departamento.

## Referência pelo agente

O agente dono declara a task por path completo:

```yaml
dependencies:
  tasks:
    - tasks/qualificar-lead.md
```

`dependencies.tasks` (no agente) lista capacidades; `requires_tasks` (na task)
lista pré-requisitos de execução. Toda task declara `effect` (`read` ou `write`)
e as `integrations` que chama.

## Task e DEFINE

A task carrega só os próprios critérios de aceite. Problema, objetivos, Clarity
Score e contexto de negócio ficam no DEFINE do workflow que a usa.

## Criando uma task

Pela task `tasks/criar-task.md` (ou pelo workflow `criar-capacidade`): copie
`_template/_TEMPLATE-task.md` para `tasks/{verbo-objeto}.md`, preencha seguindo
os princípios de `artefatos/README.md` e remova o que não se aplica. Só ganha
`/task:{id}` a task com `command: true`, gesto de rotina do operador; o command
é gerado por `scripts/sincronizar-commands.py`.
