# tasks/ — tasks Orison

Uma task é uma ação repetível com resultado verificável: entradas,
pré-condições, execução, critérios de aceite e saída. Agentes executam tasks;
workflows as encadeiam.

## Convenção

```
tasks/{topico}/{verbo-objeto}.md
```

Um nível de tópico (registrado em `artefatos/topicos.yaml`), kebab-case, verbo
no infinitivo e objeto específico (`qualificar-lead.md`,
`reconciliar-receita.md`). O `id` é o nome do arquivo e é único na Elpis: o
command `/task:{id}` não leva o tópico. Tópico não é departamento. O subtópico
vai no campo `subtopico` do frontmatter, não no path.

## Referência pelo agente

O agente dono declara a task por path completo:

```yaml
dependencies:
  tasks:
    - tasks/comercial/qualificar-lead.md
```

`dependencies.tasks` (no agente) lista capacidades; `requires_tasks` (na task)
lista pré-requisitos de execução. Toda task declara `effect` (`read` ou `write`)
e as `integrations` que chama.

## Task e DEFINE

A task carrega só os próprios critérios de aceite. Problema, objetivos, Clarity
Score e contexto de negócio ficam no DEFINE do workflow que a usa.

## Criando uma task

Pela task `tasks/engenharia/criar-task.md` (ou pelo workflow
`criar-capacidade`): copie `_template/_TEMPLATE-task.md` para
`tasks/{topico}/{verbo-objeto}.md`, preencha seguindo os princípios de
`artefatos/README.md` e remova o que não se aplica. O command `/task:{id}` é
gerado por `scripts/engenharia/sincronizar-commands.py`.
