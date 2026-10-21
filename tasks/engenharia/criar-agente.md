---
id: criar-agente
version: v1
subtopico: criacao
agents: [arquiteto-de-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
argument-hint: "[papel e as tasks e workflows que ele assume]"
---

# Criar agente

Cria ou atualiza o agente dono de tasks e workflows, com limites de escrita e de
autoridade explícitos.

## Entradas

| Entrada                            | Origem         | Obrigatória |
| ---------------------------------- | -------------- | ----------- |
| Papel                              | ficha ou Nobel | sim         |
| Tasks e workflows de que será dono | ficha          | sim         |
| Domínios de KB e integrações       | ficha          | sim         |

## Pré-condições

- O critério de agente da diretriz vale: três ou mais tasks ou workflows
  recorrentes do mesmo papel, ou uma responsabilidade com limite próprio.
- As tasks e workflows existem ou estão na mesma ficha.
- Escrita em ativo governado: agente novo só dentro de `criar-capacidade`, com a
  ficha aprovada; atualização avulsa, com confirmação do Nobel.

## Execução

1. Copie `artefatos/templates/_TEMPLATE-agente.md` para
   `.claude/agents/{papel}.md`. `name` igual ao arquivo; sem `name` ou sem
   `description` o Claude Code ignora o agente em silêncio.
2. `description` com gatilhos concretos: é o que decide a delegação.
3. `tools` mínimo. Integração: agente que só lê lista as tools de leitura pelo
   nome completo; só o agente com autoridade de escrita recebe o prefixo
   inteiro. Pelo command, o agente roda na conversa principal e `tools` não é
   aplicado: a barreira real são as permissões e os hooks.
4. `kb_domains` registrados em `kb/_index.yaml` ou declarados em
   `pending_domains`; `dependencies.tasks` e `dependencies.workflows` com os
   paths.
5. Corpo pelo molde: para quem trabalha e o que distingue bom de ruim, contexto,
   capacidades apontando para as tasks e workflows, limites (onde escreve, o que
   pede confirmação, o que encaminha a outro agente), entrega e a seção
   Integrações quando houver.
6. Se o agente é o principal consumidor de um domínio, preencha `primary_agent`
   em `kb/_index.yaml` e o "Uso por agente" do `index.md`.
7. Projeção Codex: `node .codex/tools/convert-claude-agents.cjs` e confira o
   `.codex/agents/{papel}.toml` gerado (descrição completa, sem `>-` literal).
8. Fora de `criar-capacidade`, rode
   `python3 scripts/engenharia/sincronizar-commands.py` e
   `python3 scripts/engenharia/validar-ativos.py`; dentro dele, o fechamento
   roda.

## Critérios de aceite

- [ ] Cada capacidade do corpo aponta para uma task ou workflow existente.
- [ ] Limites dizem onde escreve e o que exige confirmação.
- [ ] Command `/agente:{papel}` e projeção Codex gerados; validador sem erro.

## Saída

`.claude/agents/{papel}.md`, `.codex/agents/{papel}.toml`,
`.claude/commands/agente/{papel}.md` e, se alterado, `kb/_index.yaml`.

## Falhas conhecidas

| Falha                                  | Resposta                                          |
| -------------------------------------- | ------------------------------------------------- |
| Papel com uma task só                  | Não é agente: a task fica com outro dono          |
| Agente novo não aparece para delegação | Confira `name` e `description`; reinicie a sessão |
| Persona sem tasks                      | Não é agente: volte à classificação               |
