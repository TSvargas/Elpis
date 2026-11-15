<!--
  MOLDE DE TASK — v3

  Destino: tasks/{topico}/{subtopico}/{verbo-objeto}.md (sem subtópico no
  tópico: tasks/{topico}/{verbo-objeto}.md) — kebab-case; o id é o nome do
  arquivo, único na Elpis; tópico e subtópico de artefatos/topicos.yaml.
  O agente dono referencia a task por path em `dependencies.tasks`; não há command.
  Executor e perfil: seção "Chain of command por ativo de codebase" de
  ~/dotfiles/docs/execution-hierarchy.md. Mecanismo exige o path do script;
  remova perfil quando executor for mecanismo ou human.
  Crie uma task quando a ação se repete e tem resultado verificável; ação única ou
  exploratória não vira task. Classificação: artefatos/diretriz-de-criacao.md.
  Princípios: artefatos/README.md.
  Validação: python3 scripts/engenharia/validar-ativos.py.
  Unidade NOVO: acrescente artifact-classification no frontmatter, com
  role, scope e lifecycle pelo cartão dos três eixos. Legado fica por grupo;
  o campo não concede autoridade. Regra de 08-11-2026 na diretriz.
  Remova este comentário e as seções que não se aplicam.
-->
---
id: {verbo-objeto}
version: v1
executor: worker       # mecanismo | worker | chief | human
perfil: padrao          # só worker/chief: rapido | padrao | profundo | macro
# mecanismo: scripts/{topico}/{verbo-objeto}.py # arquivo existente da unidade ou gate
agents: [{agente}]      # dono primeiro; informativo, não restringe acesso
requires_tasks: []      # tasks que precisam ter rodado antes desta, por path
kb_domains: []
effect: read            # read: lê, calcula, propõe | write: muda estado fora do próprio artefato
integrations: []        # ids de artefatos/contracts/INTEGRATION_CONTRACTS.yaml que a task chama
---

# {Verbo objeto, em linguagem natural}

{Uma ou duas frases: o resultado que a task produz e para quê.}

## Entradas

| Entrada | Origem                          | Obrigatória |
| ------- | ------------------------------- | ----------- |
| {nome}  | {operador, agente, KB, sistema} | {sim/não}   |

## Pré-condições

- {O que precisa ser verdade antes, e o que fazer se não for: parar e reportar,
  ou seguir com ressalva.}
- {Com `effect: write`: a autorização exigida antes da primeira mutação e o
  registro feito antes de escrever.}

## Action Contract

<!-- Só com `effect: write`, e então obrigatória; task `read` não tem esta
  seção. É o Action Contract Gate (PG-GA-03-04) aplicado à escrita da task;
  Entradas e Pré-condições são as seções acima. Nenhuma escrita da Elpis é
  Ontology Action enquanto o Action substrate não existe, e a Natureza qualifica
  o nome. Tier pela reversibilidade × alcance; sem evidência, NÃO DEFINIDO.
  Writeback externo sobe +1 tier, salvo justificativa. Um item por campo; a
  continuação é indentada, sem linha vazia antes. Regras completas em
  tasks/engenharia/ontologia/testar-action-contract.md. -->

- **Natureza:** {escrita de engenharia (Git, diff, validador) | escrita externa
  (integração)}
- **Alvo e mudança:** {o que muda, de → para}
- **Execution principal:** {quem responde pela execução: o Nobel pela sessão,
  uma service identity, uma automação; a identidade do agente não é principal}
- **Right exigido:** {EXECUTE, sob que aprovação}
- **Risk tier:** {LOW | MEDIUM | HIGH | NÃO DEFINIDO}: {reversibilidade} ×
  {alcance}
- **Writeback externo:** {não | sim, +1 tier | sim, sem +1: justificativa}
- **Execução pelo tier:** {LOW delegada + audit | MEDIUM agente propõe, humano
  aprova | HIGH humano decide e executa, salvo delegação explícita}
- **Side effects:** {o que muda além do alvo}
- **Postcondition:** {o que se observa depois, e como}
- **Audit:** {o que fica registrado e onde}
- **Reconciliação:** {o script que lê as duas pontas e compara; o que fazer se
  divergir}

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

{O que precisa ser feito. Passo determinístico já feito à mão roda por script, e
a Execução diz qual rodar e como tratar a exceção (diretriz, "Script primeiro").
Passos numerados só quando a ordem ou o método é regra de negócio; caso
contrário, deixe o como ao agente.}

## Critérios de aceite

- [ ] {Resultado verificável que encerra a task}

## Saída

{O que é produzido, onde é gravado e em que formato. Formato fixo só se outro
ativo o consome.}

## Falhas conhecidas

| Falha      | Resposta      |
| ---------- | ------------- |
| {situação} | {o que fazer} |
