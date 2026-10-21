<!--
  MOLDE DE COMMAND — v2

  Commands de ativo não se escrevem à mão:
  scripts/engenharia/sincronizar-commands.py gera
  /agente:{papel}, /wf:{processo} e /task:{id} para todo ativo,
  em .claude/commands/{agente,wf,task}/. Este molde serve ao command avulso, escrito à
  mão em .claude/commands/{verbo}.md → /{verbo} (kebab-case), que o gerador preserva.
  Só vira command avulso o gesto de rotina do operador sem ativo que o contenha.
  Codex: pendente (ARCHITECTURE.md §8). Princípios: artefatos/README.md.

  Duas formas — mantenha uma e apague a outra:
    A. Ponto de entrada: aciona um agente, workflow ou task. A lógica vive no alvo.
    B. Operacional: lógica própria e curta, sem alvo que a contenha.
  O nome do command vem do arquivo; o corpo é o prompt e recebe a entrada em $ARGUMENTS.
-->

<!-- ═════ A. PONTO DE ENTRADA ═════ -->
---
description: {o que o command faz, em uma linha — aparece no menu /}
argument-hint: "[{argumento}]"
---

{Uma frase: o que este command entrega.}

Leia
`{.claude/agents/{papel}.md | workflows/{topico}/[{subtopico}/]{processo}.yaml | tasks/{topico}/[{subtopico}/]{verbo-objeto}.md}`
por inteiro e execute-o com a entrada: $ARGUMENTS
<!-- Se o alvo for workflow, acrescente: -->
Antes do primeiro step, confirme que o DEFINE em `define_ref` tem Clarity Score
≥ 12/15.

<!-- ═════ B. OPERACIONAL ═════ -->
---
description: {o que o command faz, em uma linha}
argument-hint: "[{argumento}]"
# allowed-tools: {opcional — restrinja quando o command precisa de poucas tools}
---

{Objetivo em uma ou duas frases, aplicado à entrada: $ARGUMENTS}

## Contexto

{O que o command precisa saber e onde está: arquivos, KB, fonte de verdade.}

## Execução

{O que fazer. Passos só quando a ordem é regra.}

## Entrega

{O que produzir, onde gravar e como verificar que está correto.}
