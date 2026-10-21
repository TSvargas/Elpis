---
id: criar-task
version: v1
agents: [arquiteto-de-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
argument-hint: "[verbo-objeto e o que a task entrega]"
---

# Criar task

Cria ou atualiza uma task a partir do molde e a liga ao agente dono.

## Entradas

| Entrada                                 | Origem         | Obrigatória |
| --------------------------------------- | -------------- | ----------- |
| Nome verbo-objeto e resultado           | ficha ou Nobel | sim         |
| Agente dono                             | ficha          | sim         |
| Efeito, integrações, KB e tasks prévias | ficha          | sim         |

## Pré-condições

- A unidade passa nas quatro condições de task da diretriz. Se falhar em alguma,
  o destino é `criar-workflow`.
- Escrita em ativo governado: dentro de `criar-capacidade`, a ficha aprovada
  autoriza; fora dele, confirme com o Nobel. Task avulsa só com dono existente:
  agente novo exige `criar-capacidade`.

## Execução

1. Copie `tasks/_template/_TEMPLATE-task.md` para
   `tasks/{topico}/{subtopico}/{id}.md` (ou `tasks/{topico}/{id}.md`, se a ficha
   não indicar subtópico) e apague o comentário de instrução e as seções que não
   se aplicam.
2. Frontmatter: `id` igual ao arquivo, `version: v1`, `agents` com o dono
   primeiro, `requires_tasks` por path, `kb_domains` registrados ou pendentes,
   `effect`, `integrations` e `argument-hint`.
3. Corpo pelos princípios dos moldes (`artefatos/README.md`): o que define o
   trabalho, regras de domínio que o executor não inferiria, critérios de aceite
   verificáveis. Passo numerado só quando a ordem é regra.
4. `effect: write`: Pré-condições dizem a autorização exigida antes da primeira
   mutação e o registro feito antes de escrever; a Execução lê de volta o que
   escreveu e, em falha, lê o sistema antes de qualquer nova tentativa.
5. Com integração: nomeie as tools ou comandos, o destino do resultado e, se o
   outro runtime não tem a integração, o arquivo exportado que ele usa. A
   integração precisa estar em `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`.
6. Acrescente o path em `dependencies.tasks` do agente dono e, se o agente
   descreve capacidades, cite a task na capacidade certa.
7. Fora de `criar-capacidade`, rode
   `python3 scripts/engenharia/sincronizar-commands.py` e
   `python3 scripts/engenharia/validar-ativos.py`; dentro dele, o fechamento
   roda.

## Critérios de aceite

- [ ] Seções Execução, Critérios de aceite e Saída presentes; Pré-condições em
      task de escrita.
- [ ] Agente dono com a task em `dependencies.tasks`.
- [ ] Validador sem erro na task (no fechamento, quando dentro da capacidade).

## Saída

`tasks/{topico}/{subtopico}/{id}.md`, o agente dono atualizado e
`.claude/commands/task/{id}.md`.

## Falhas conhecidas

| Falha                               | Resposta                               |
| ----------------------------------- | -------------------------------------- |
| A task precisa de aprovação no meio | É workflow: `criar-workflow`           |
| Critério de aceite não verificável  | Reescreva até haver artefato ou estado |
| Integração fora do registro         | Registre antes, pela capacidade        |
