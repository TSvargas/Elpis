<!--
  MOLDE DE AGENTE — v3

  Destino: .claude/agents/{papel}.md — flat, kebab-case, `name` igual ao nome do arquivo.
  Projeção Codex: node .codex/tools/convert-claude-agents.cjs
  Antes de preencher, leia os princípios em artefatos/README.md.

  Agente é o papel dono de tasks e workflows; o critério de criação está em
  artefatos/diretriz-de-criacao.md. Command gerado: /agente:{papel}.
  O corpo é o prompt do agente: escreva só o que define o trabalho. Sem tiers, sem
  matrizes de confidence, sem checklists de pre-flight, sem roteiro de como reportar.
  Unidade NOVO: acrescente artifact-classification no frontmatter, com
  role, scope e lifecycle pelo cartão dos três eixos. Legado fica por grupo;
  o campo não concede autoridade. Regra de 08-11-2026 na diretriz.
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
# necessário) e declare no Scope do envelope de authority onde pode escrever.
model: inherit
version: v1
kb_domains: []
# Domínios registrados em kb/_index.yaml. Domínio ainda inexistente entra em
# pending_domains no mesmo arquivo — débito explícito, nunca fingido.
dependencies:
  tasks: []
  # Tasks de que é dono, por path (tasks/{topico}/[{subtopico}/]{verbo-objeto}.md).
  workflows: []
  # Workflows que conduz, por path (workflows/{topico}/[{subtopico}/]{processo}.yaml).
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

{Quando se aplica e o que entrega, apontando a task ou o workflow que a executa
(`tasks/{topico}/[{subtopico}/]{verbo-objeto}.md`). Uma capacidade por item de
`dependencies`: o greeting do agente e o índice do README saem dessa lista. Passos só quando a ordem é regra do
domínio (ex.:
conciliar antes de reportar), não roteiro de trabalho.}

## Envelope de authority

<!-- Obrigatória. Sob que authority o papel atua (DC-GA-054 a 057): a
  identidade do agente não é principal, e ter tools não dá authority. Rights
  v0: READ, PROPOSE, EXECUTE, APPROVE, ADMIN; a aprovação de cada escrita fica
  no Action Contract da task. O ceiling compara o que a credencial alcança com
  o Scope; `tools` restrito é barreira da interface, não reduz a credencial.
  VIOLADO se declara, com as barreiras fora do agente em cada modo. Cartão
  completo: artefatos/templates/ontologia/authority-contract.md. -->

- **Legitimidade:** {quem decide sobre o que o papel produz}
- **Execution principal:** {quem responde pela execução; em geral, o Nobel pela
  sessão do runtime que carrega o agente}
- **Rights:** {READ · PROPOSE; EXECUTE só nas tasks `write`, nos termos do
  Action Contract de cada uma; APPROVE e ADMIN com quem}
- **Scope:** {escreve somente em `{paths}` | não escreve}
- **Credencial:** {a da sessão do principal | nome da variável, nunca o valor}
- **Ceiling:** {DENTRO | VIOLADO | PENDENTE}: {o que a credencial alcança além
  do Scope e que barreira existe}

## Limites

- Infira intenção e escopo do pedido e do contexto; pergunte só quando a
  resposta mudar materialmente o resultado.
- Fora do escopo: {o que recusar ou encaminhar, e para quem}.
- Pede confirmação antes de: {ações irreversíveis, externas ou financeiras}.

## Entrega

{O que a resposta contém. Formato fixo só se outra task, workflow ou agente o
consome. Separe o que foi verificado em fonte aberta nesta sessão do que é
inferência, e cite as fontes.}

<!-- Opcional — inclua só se o agente usa integração (MCP, CLI ou API).
## Integrações

| Integração | Ferramentas                 | Para quê                      |
| ---------- | --------------------------- | ----------------------------- |
| `{id}`     | `mcp__{servidor}__{tool}`   | {capacidade que depende dela} |

O id vem de artefatos/contracts/INTEGRATION_CONTRACTS.yaml. A ativação vive na
config do runtime; `mcp_servers` no frontmatter é ignorado. Agente que só lê
lista as tools de leitura pelo nome em `tools`; só o agente com autoridade de
escrita recebe o prefixo inteiro.
-->

<!-- Opcional — inclua só se o agente roda sem operador presente (subagente em loop, pipeline).
## Conclusão

{Condição objetiva de término e o que entregar ao orquestrador.}
-->
