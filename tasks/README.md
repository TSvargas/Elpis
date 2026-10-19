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

Tasks Orison vivem fora da engine, então o agente as declara por path completo;
tasks da engine AIOX usam só o nome:

```yaml
dependencies:
  tasks:
    - tasks/qualificar-lead.md   # Orison — path relativo à raiz
    - execute-checklist.md       # engine — resolvido em .aiox-core/development/tasks/
```

`dependencies.tasks` (no agente) lista capacidades; `requires_tasks` (na task)
lista pré-requisitos de execução.

## Task e DEFINE

A task carrega só os próprios critérios de aceite. Problema, objetivos, Clarity
Score e contexto de negócio ficam no DEFINE do workflow que a usa.

## Criando uma task

Copie `_template/_TEMPLATE-task.md` para `tasks/{verbo-objeto}.md`, preencha
seguindo os princípios de `artefatos/README.md` e remova o que não se aplica. Só
ganha `/command` a task que é gesto de rotina do operador.
