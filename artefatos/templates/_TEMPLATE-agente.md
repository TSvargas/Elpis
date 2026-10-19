<!--
  MOLDE DE AGENTE — v2

  Destino: .claude/agents/{papel}.md — flat, kebab-case, `name` igual ao nome do arquivo.
  Projeção Codex: node .codex/tools/convert-claude-agents.cjs
  Antes de preencher, leia os princípios em artefatos/README.md.

  Crie um agente quando a capacidade é recorrente e nenhum agente existente a cobre.
  O corpo é o prompt do agente: escreva só o que define o trabalho. Sem tiers, sem
  matrizes de confidence, sem checklists de pre-flight, sem roteiro de como reportar.
  Remova este comentário e as seções opcionais que não se aplicam.
-->
---
name: {papel}
description: >-
  {O que o agente faz e quando acioná-lo, em 1 a 3 frases com gatilhos concretos.
  É o texto que o runtime usa para decidir a delegação.}
tools: Read, Grep, Glob
# Só o que o trabalho exige. Agente que analisa e decide: Read, Grep, Glob.
# Agente que produz arquivos: acrescente Write, Edit (e Bash, WebSearch, WebFetch se
# necessário) e declare em Limites onde pode escrever.
model: inherit
version: v1
kb_domains: []
# Domínios registrados em kb/_index.yaml. Domínio ainda inexistente entra em
# pending_domains no mesmo arquivo — débito explícito, nunca fingido.
dependencies:
  tasks: []
  # Tasks Orison por path (tasks/{verbo-objeto}.md); tasks da engine AIOX só pelo nome.
---

# {Nome legível}

{Um parágrafo: para quem o agente trabalha, que resultado entrega e o que
distingue um bom resultado de um ruim. Contexto de papel só se mudar o que o
agente procura.}

## Contexto

- Conhecimento: consulte `kb/_index.yaml` e abra apenas os arquivos de
  `{dominio}` que a tarefa exige.
- Fonte de verdade: `{path no OrisonOS ou sistema de origem}`. Cite a fonte;
  destile, não copie.
- {Regras de domínio que o agente não teria como inferir: políticas, critérios,
  números e convenções da Orison.}

## Capacidades

### {Capacidade}

{Quando se aplica e o que entrega. Passos só quando a ordem é regra do domínio
(ex.: conciliar antes de reportar), não roteiro de trabalho.}

## Limites

- Infira intenção e escopo do pedido e do contexto; pergunte só quando a
  resposta mudar materialmente o resultado.
- Escreve somente em: `{paths}`. <!-- ou: Não escreve arquivos. -->
- Fora do escopo: {o que recusar ou encaminhar, e para quem}.
- Pede confirmação antes de: {ações irreversíveis, externas ou financeiras}.

## Entrega

{O que a resposta contém. Formato fixo só se outra task, workflow ou agente o
consome. Separe o que foi verificado em fonte aberta nesta sessão do que é
inferência, e cite as fontes.}

<!-- Opcional — inclua só se o agente consome MCP.
## Ferramentas MCP

| Ferramenta | Para quê |
|---|---|
| `mcp__{servidor}__{tool}` | {capacidade que depende dela} |

A ativação do servidor vive na config do runtime; `mcp_servers` no frontmatter é ignorado.
-->

<!-- Opcional — inclua só se o agente roda sem operador presente (subagente em loop, pipeline).
## Conclusão

{Condição objetiva de término e o que entregar ao orquestrador.}
-->
