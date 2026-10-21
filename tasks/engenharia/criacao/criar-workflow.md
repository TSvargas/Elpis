---
id: criar-workflow
version: v1
agents: [arquiteto-de-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
argument-hint: "[processo e o que entrega]"
---

# Criar workflow

Cria ou atualiza um workflow e o seu DEFINE, com gates verificáveis em todo
step.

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

## Execução

1. DEFINE primeiro: copie `workflows/template/define/_TEMPLATE-define.md` para
   `workflows/{topico}/{subtopico}/define/{id}.md` (sem subtópico na ficha:
   `workflows/{topico}/define/{id}.md`). Pontue o Clarity Score com honestidade.
   Abaixo de 12/15, pare e leve as perguntas abertas ao Nobel.
2. Copie `workflows/template/_TEMPLATE-workflow.yaml` para
   `workflows/{topico}/{subtopico}/{id}.yaml`, na mesma pasta do DEFINE. Não
   repita no YAML nada que está no DEFINE.
3. Todo step tem `agent`, `task` (ou `inline: true` com `does`), saídas, um
   `gate` que se confere e `on_fail`. O gate se lê sozinho, como um item de
   checklist.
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
