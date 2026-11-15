---
id: criar-workflow
version: v3
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/validar-ativos.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
---

# Criar workflow

Cria ou atualiza um workflow e o seu DEFINE, com gates verificáveis em todo
step. Workflow aqui é o ativo da Elpis, Execution Workflow no Léxico; o
processo do cliente é o Operational Workflow.

## Entradas

| Entrada                       | Origem         | Obrigatória |
| ----------------------------- | -------------- | ----------- |
| Processo e resultado esperado | ficha ou Nobel | sim         |
| Agente condutor               | ficha          | sim         |
| Tasks dos steps               | ficha          | sim         |

## Pré-condições

- A unidade passa no critério de workflow da diretriz.
- As tasks dos steps existem ou estão na mesma ficha; faltando alguma fora da
  ficha, crie antes por `criar-task`.
- Escrita em ativo governado: dentro de `criar-capacidade`, a ficha aprovada
  autoriza; fora dele, confirme com o Nobel.

## Action Contract

- **Natureza:** escrita de engenharia (Git, diff, validador)
- **Alvo e mudança:** o workflow e o DEFINE em
  `workflows/{topico}/[{subtopico}/]`, de ausentes ou vigentes para a versão
  nova
- **Execution principal:** o Nobel, pela sessão que carrega o
  `arquiteto-ativos`
- **Right exigido:** EXECUTE, sob a ficha aprovada ou a confirmação do Nobel
  (Pré-condições)
- **Risk tier:** LOW no caso estreito: reversível pelo Git × alcance estreito
  (um processo interno, sem terceiro); mudança em gate, contrato compartilhado ou
  ativo com vários consumidores reavalia o tier na ficha
- **Writeback externo:** não; nada sai do repositório
- **Execução pelo tier:** LOW admite delegada + audit; a Elpis pede mais, a
  ficha aprovada (regra local)
- **Side effects:** `dependencies.workflows` do condutor, o command
  `/wf:{id}`, o índice do `README.md` e, com handoff, o contrato em
  `WORKFLOW_CONTRACTS.yaml`
- **Postcondition:** workflow e DEFINE na mesma pasta, Clarity Score de pelo
  menos 12/15, todo step com `gate` e `on_fail`
- **Audit:** diff e commit no Git; entrada no registro de ativos no fechamento
- **Reconciliação:** `validar-ativos.py` (steps, DEFINE, handoffs × contratos)
  e `sincronizar-commands.py --verificar`; diferença se corrige antes do commit

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. DEFINE primeiro: copie `workflows/template/define/_TEMPLATE-define.md` para
   `workflows/{topico}/{subtopico}/define/{id}.md` (sem subtópico na ficha:
   `workflows/{topico}/define/{id}.md`). Pontue o Clarity Score com honestidade.
   Abaixo de 12/15, pare e leve as perguntas abertas ao Nobel.
2. Copie `workflows/template/_TEMPLATE-workflow.yaml` para
   `workflows/{topico}/{subtopico}/{id}.yaml`, na mesma pasta do DEFINE. Não
   repita no YAML nada que está no DEFINE.
3. Todo step tem `agent`, `task` (ou `inline: true` com `does`), saídas, um
   `gate` que se confere, `on_fail` e `executor`. Worker/chief exigem `perfil`;
   declare `mecanismo` com path existente quando houver script da unidade ou
   do gate, pelos critérios da diretriz e da seção global "Chain of command
   por ativo de codebase". O gate se lê sozinho, como um item de checklist.
4. Step que escreve fora da Elpis tem autorização explícita antes da primeira
   mutação e nunca usa `retry`: reconcilia lendo o sistema antes.
5. `mode: interactive` em workflow novo e em todo workflow que escreve fora da
   Elpis. `autonomous` só para processo consolidado, com `completion.condition`
   objetiva.
6. Estado para retomada em `workflows/.estado/{id}.md` (ou no registro de
   auditoria do próprio processo, se ele já existe).
7. Handoff para outro workflow: declare em `handoffs` e registre o contrato em
   `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`.
8. Acrescente o path em `dependencies.workflows` do agente condutor.
9. Fora de `criar-capacidade`, rode
   `python3 scripts/engenharia/sincronizar-commands.py` e
   `python3 scripts/engenharia/validar-ativos.py`; dentro dele, o fechamento
   roda.

## Critérios de aceite

- [ ] DEFINE com Clarity Score de pelo menos 12/15.
- [ ] Todo step com `gate` verificável e `on_fail`.
- [ ] Condutor com o workflow em `dependencies.workflows`.
- [ ] Command `/wf:{id}` gerado e validador sem erro (no fechamento, quando
      dentro da capacidade).

## Saída

`workflows/{topico}/{subtopico}/{id}.yaml`, o DEFINE em `define/` ao lado, o condutor
atualizado e `.claude/commands/wf/{id}.md`.

## Falhas conhecidas

| Falha                        | Resposta                         |
| ---------------------------- | -------------------------------- |
| Clarity Score abaixo de 12   | Pare; perguntas abertas ao Nobel |
| Um step só, sem checkpoint   | É task: `criar-task`             |
| Step sem task que o contenha | Use `inline` com `does` curto    |
