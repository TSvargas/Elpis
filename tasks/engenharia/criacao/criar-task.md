---
id: criar-task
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

## Action Contract

- **Natureza:** escrita de engenharia (Git, diff, validador)
- **Alvo e mudança:** `tasks/{topico}/[{subtopico}/]{id}.md`, de ausente ou
  vigente para a versão nova
- **Execution principal:** o Nobel, pela sessão que carrega o
  `arquiteto-ativos`
- **Right exigido:** EXECUTE, sob a ficha aprovada ou a confirmação do Nobel
  (Pré-condições)
- **Risk tier:** LOW no caso estreito: reversível pelo Git × alcance estreito
  (uma task interna, sem terceiro); mudança em gate, contrato compartilhado ou
  ativo com vários consumidores reavalia o tier na ficha
- **Writeback externo:** não; nada sai do repositório
- **Execução pelo tier:** LOW admite delegada + audit; a Elpis pede mais, a
  ficha aprovada (regra local)
- **Side effects:** `dependencies.tasks` do agente dono, o menu de capacidades
  do agente e o índice do `README.md`
- **Postcondition:** a task está no inventário e referenciada por path pelo
  dono, no menu de capacidades e no índice
- **Audit:** diff e commit no Git; entrada no registro de ativos no fechamento
- **Reconciliação:** `validar-ativos.py` (task × dono × referências) e
  `sincronizar-commands.py --verificar` (commands e índice); diferença se
  corrige antes do commit

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Copie `tasks/_template/_TEMPLATE-task.md` para
   `tasks/{topico}/{subtopico}/{id}.md` (ou `tasks/{topico}/{id}.md`, se a ficha
   não indicar subtópico) e apague o comentário de instrução e as seções que não
   se aplicam.
2. Frontmatter: `id` igual ao arquivo, `version: v1`, `agents` com o dono
   primeiro, `requires_tasks` por path, `kb_domains` registrados ou pendentes,
   `effect`, `integrations` e `executor`; worker/chief exigem `perfil`. Declare
   `mecanismo` com path existente quando houver script da unidade ou do gate,
   pelos critérios da diretriz e da seção global "Chain of command por ativo
   de codebase". Task não tem `argument-hint` nem command próprio.
3. Corpo pelos princípios dos moldes (`artefatos/README.md`): o que define o
   trabalho, regras de domínio que o executor não inferiria, critérios de aceite
   verificáveis. Passo numerado só quando a ordem é regra. Passo determinístico
   já feito à mão roda por script (`criar-script`), e a Execução diz qual rodar
   e como tratar a exceção (diretriz, "Script primeiro").
4. `effect: write`: Pré-condições dizem a autorização exigida antes da primeira
   mutação e o registro feito antes de escrever; a Execução lê de volta o que
   escreveu e, em falha, lê o sistema antes de qualquer nova tentativa. A seção
   Action Contract tem os onze campos do molde, com o tier pela reversibilidade
   × alcance e a reconciliação feita por script sempre que houver um.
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

- [ ] Seções Execução, Critérios de aceite e Saída presentes; em task de
      escrita, também Entradas, Pré-condições e Action Contract.
- [ ] Agente dono com a task em `dependencies.tasks`.
- [ ] Validador sem erro na task (no fechamento, quando dentro da capacidade).

## Saída

`tasks/{topico}/{subtopico}/{id}.md`, o agente dono atualizado, seu menu de
capacidades e o índice do `README.md`.

## Falhas conhecidas

| Falha                               | Resposta                               |
| ----------------------------------- | -------------------------------------- |
| A task precisa de aprovação no meio | É workflow: `criar-workflow`           |
| Critério de aceite não verificável  | Reescreva até haver artefato ou estado |
| Integração fora do registro         | Registre antes, pela capacidade        |
