# workflows/ — workflows Orison

Um workflow é uma sequência declarativa de steps (agente + task) com gates e
handoffs. Não há motor automático: o agente condutor (`conductor`) lê o YAML e
conduz os steps.

## Convenção

```
workflows/{topico}/{subtopico}/{processo}.yaml          # o workflow
workflows/{topico}/{subtopico}/define/{processo}.md     # o DEFINE, par obrigatório
```

Tópico e subtópico registrados em `artefatos/topicos.yaml` (tópico ainda sem
subtópico: sem a pasta do meio), kebab-case; o `id` é o nome do arquivo, único
na Elpis, e o DEFINE fica em `define/` na mesma pasta, com o mesmo id. O estado
de execução fica em `workflows/.estado/{processo}.md`, sem tópico. Handoff entre
tópicos não vira pasta: o workflow pertence a um tópico e declara o handoff.
Tópico não é departamento: um workflow que entrega a outro declara `handoffs`, e
o contrato vive em `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`, com
`from_workflow` e `to_workflow` iguais aos do handoff (o validador confere). O
índice do `README.md` lista todos os handoffs, gerado desse campo.

## DEFINE e gate de entrada

O DEFINE é a fonte única de problema, objetivos, testes de aceite, escopo e
restrições. O workflow o referencia em `define_ref` e não copia nada dele. Gate:
Clarity Score ≥ 12/15; abaixo disso o workflow não executa e as perguntas
abertas vão para Nobel.

## Modos

- `interactive` — checkpoint com o operador nos gates; padrão para workflows
  novos ou críticos.
- `autonomous` — sem checkpoints, para processos consolidados; exige
  `completion.condition` objetiva.

## Estado

O condutor grava o estado depois de cada step em `.estado/{processo}.md`, fora
do versionamento, para retomar de onde parou. Step que escreveu fora da Elpis
nunca usa `retry`: reconcilia lendo o sistema antes.

## Criando um workflow

Pela task `tasks/engenharia/criacao/criar-workflow.md` (ou pelo workflow
`criar-capacidade`):

1. Copie `template/define/_TEMPLATE-define.md` para `define/{processo}.md` e
   preencha até Clarity Score ≥ 12/15.
2. Copie `template/_TEMPLATE-workflow.yaml` para `{processo}.yaml`, declare o
   condutor e os steps, todos com `gate`, `on_fail` e `executor`. Worker/chief
   exigem `perfil`; `mecanismo`, quando usado, aponta para script existente
   da unidade ou do gate, pelos critérios da diretriz.
3. Se entregar a outro workflow, registre o contrato em
   `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`.
4. O command `/wf:{processo}` é gerado por
   `scripts/engenharia/sincronizar-commands.py`.

Princípios de escrita: `artefatos/README.md`.
