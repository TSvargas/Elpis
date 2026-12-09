---
id: criar-agente
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/validar-ativos.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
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

## Action Contract

- **Natureza:** escrita de engenharia (Git, diff, validador)
- **Alvo e mudança:** `.claude/agents/{papel}.md`, de ausente ou vigente para a
  versão nova
- **Execution principal:** o Nobel, pela sessão que carrega o
  `arquiteto-ativos`
- **Right exigido:** EXECUTE, depois do APPROVE do Nobel (ficha ou
  confirmação)
- **Risk tier:** MEDIUM: reversível pelo Git × alcance amplo (muda o papel em
  toda sessão que o carrega, nos dois runtimes); é piso, não teto, e a ficha
  reavalia mudança de authority ou de scope
- **Writeback externo:** não; nada sai do repositório
- **Execução pelo tier:** MEDIUM: o arquiteto propõe na ficha, o Nobel aprova,
  a sessão executa
- **Side effects:** projeção `.codex/agents/{papel}.toml`, o command
  `/agente:{papel}`, o índice do `README.md` e, se houver, `primary_agent` em
  `kb/_index.yaml`
- **Postcondition:** o agente aparece para delegação, com envelope de authority
  e capacidades que apontam para ativos existentes
- **Audit:** diff e commit no Git; entrada no registro de ativos no fechamento
- **Reconciliação:** `validar-ativos.py`, `sincronizar-commands.py
  --verificar` e `node .codex/tools/audit-codex-parity.cjs`; diferença se
  corrige antes do commit

Linguagem: write-back e Audit são CANDIDATO no Léxico.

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
   capacidades apontando para as tasks e workflows, envelope de authority,
   limites (o que pede confirmação, o que encaminha a outro agente), entrega e a
   seção Integrações quando houver.
6. Envelope de authority: legitimidade, execution principal, rights, scope,
   credencial e ceiling. O principal é quem responde pela execução, não o
   agente. O ceiling compara o que a credencial alcança com o scope; `tools`
   restrito é barreira da interface, não reduz a credencial. VIOLADO se
   declara, com as barreiras que existem fora do agente em cada modo
   (subagente e command).
7. Se o agente é o principal consumidor de um domínio, preencha `primary_agent`
   em `kb/_index.yaml` e o "Uso por agente" do `index.md`.
8. Projeção Codex: `node .codex/tools/convert-claude-agents.cjs` e confira o
   `.codex/agents/{papel}.toml` gerado (descrição completa, sem `>-` literal).
9. Fora de `criar-capacidade`, rode
   `python3 scripts/engenharia/sincronizar-commands.py` e
   `python3 scripts/engenharia/validar-ativos.py`; dentro dele, o fechamento
   roda.

## Critérios de aceite

- [ ] Cada capacidade do corpo aponta para uma task ou workflow existente.
- [ ] Envelope de authority com os seis campos e as barreiras de cada modo;
      Limites dizem o que exige confirmação.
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
