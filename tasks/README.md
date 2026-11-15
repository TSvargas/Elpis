# tasks/ — tasks Orison

Uma task é uma ação repetível com resultado verificável: entradas,
pré-condições, execução, critérios de aceite e saída. Agentes executam tasks;
workflows as encadeiam.

## Convenção

```
tasks/{topico}/{subtopico}/{verbo-objeto}.md
tasks/{topico}/{verbo-objeto}.md             # tópico ainda sem subtópico
```

Tópico e subtópico registrados em `artefatos/topicos.yaml`, kebab-case, verbo no
infinitivo e objeto específico (`qualificar-lead.md`, `reconciliar-receita.md`).
O `id` é o nome do arquivo e é único na Elpis, inclusive entre tópicos e
subtópicos. Tópico não é departamento.

## Referência pelo agente

O agente dono declara a task por path completo:

```yaml
dependencies:
  tasks:
    - tasks/comercial/qualificar-lead.md
```

`dependencies.tasks` (no agente) lista capacidades; `requires_tasks` (na task)
lista pré-requisitos de execução. Toda task declara `effect` (`read` ou `write`)
e as `integrations` que chama. Task `write` tem as seções Entradas, Pré-condições
e Action Contract (moldes v3); task `read` não tem Action Contract.

## Task e DEFINE

A task carrega só os próprios critérios de aceite. Problema, objetivos, Clarity
Score e contexto de negócio ficam no DEFINE do workflow que a usa.

## Criando uma task

Pela task `tasks/engenharia/criacao/criar-task.md` (ou pelo workflow
`criar-capacidade`): copie `_template/_TEMPLATE-task.md` para
`tasks/{topico}/{subtopico}/{verbo-objeto}.md`, preencha seguindo os princípios de
`artefatos/README.md` e remova o que não se aplica. Declare `executor`,
`perfil` para worker/chief e `mecanismo` quando houver script da unidade ou do
gate. Tasks são referenciadas por path pelos agentes e workflows; não geram
command. O gerador atualiza suas referências nos menus e no índice.
