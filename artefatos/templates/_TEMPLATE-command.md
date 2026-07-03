# _TEMPLATE-command.md
#
# Molde canônico para slash commands da Orison.
#
# TRÊS VARIANTES — escolha antes de copiar:
#
#   Variante A — Command Operacional
#   Use quando o command executa uma operação com lógica PRÓPRIA (invoca agente,
#   task ou workflow, ou executa inline) e precisa documentar Process/Output/Gate.
#   Exemplo: /aquisicao:prospectar, /tatico:status.
#
#   Variante B — Command de Ativação (Shim de AGENTE)
#   Use quando o command serve apenas para expor um AGENTE via `/`.
#   É um redirecionador mínimo — o agente é a source-of-truth.
#   Exemplo: /connections:ark, /tatico:estrategista.
#
#   Variante C — Ativação-com-Ponto-de-Entrada (forma CANÔNICA para WORKFLOW ou TASK)
#   Use quando o command torna um WORKFLOW ou uma TASK um ponto-de-entrada invocável.
#   Ativa o agente CONDUTOR e o aponta a UM alvo nomeado (workflow .yaml OU task .md, por path).
#   A lógica vive no alvo (workflow/DEFINE ou task) — o command é mínimo por design.
#   Exemplo: /connections:criar-agente (workflow), /aquisicao:qualificar (task).
#
#   REGRA DE ESCOLHA: A e B são para AGENTES (B = shim puro; A = lógica própria).
#   C é para ponto-de-entrada WORKFLOW ou TASK — é a forma canônica, não "mais uma variante".
#
# PATH OBRIGATÓRIO:
#   Commands DEVEM viver em .claude/commands/ para serem reconhecidos pelo Claude Code.
#   NÃO há resolução por path relativo (diferente de tasks e workflows).
#   Este arquivo de molde fica em artefatos/templates/ — fora de .claude/commands/ —
#   portanto NÃO é registrado como comando. É apenas referência.
#
# CODEX:
#   Não crie prompts Codex manualmente a partir deste molde. O command Claude é a
#   fonte canônica; depois de criar/alterar commands, tasks ou workflows, rode:
#     node .codex/tools/convert-claude-commands.cjs
#     node .codex/tools/audit-codex-parity.cjs
#   O prompt resultante vive em .codex/prompts/{namespace-com-hifens}.md e é
#   invocado como /prompts:{namespace-com-hifens} quando CODEX_HOME=$(pwd)/.codex.
#
# NAMESPACE VIA SUBPASTA:
#   .claude/commands/{departamento}/{verbo}.md  →  /{departamento}:{verbo}
#   Exemplos:
#     .claude/commands/aquisicao/prospectar.md  →  /aquisicao:prospectar
#     .claude/commands/tatico/elpisark.md       →  /tatico:elpisark
#     .claude/commands/projetos/onboarding.md   →  /projetos:onboarding
#
# `/` vs `*`:
#   /comando  = interface pública, invocada pelo usuário no Claude Code
#   *operacao = sub-operação interna de um agente já ativo (convenção do agente)
#   Este molde cobre apenas o `/`. O `*` é documentado no arquivo do próprio agente.
#
# TRÊS GATES ORTOGONAIS (não há sobreposição):
#   1. Clarity Score (DEFINE)  — "o problema está bem definido?" — gate de entrada
#   2. Pre-flight (Agente)     — "o agente tem contexto suficiente?" — gate de ativação
#   3. Quality Gate (Command)  — "o output está correto?" — gate de saída
#   Um command pode ter os três ativos. Cada um protege uma dimensão diferente.
#   O Quality Gate deste molde é o gate (3) — valida o OUTPUT produzido pelo command.

---

<!-- =========================================================================
     VARIANTE A — COMMAND OPERACIONAL
     Copie daqui até a linha "FIM VARIANTE A" para criar um command operacional.
     Renomeie o arquivo para .claude/commands/{departamento}/{verbo}.md
     ========================================================================= -->

---
name: {verbo}
description: "{1 linha descrevendo o que este command faz — aparece no discovery do Claude Code}"
---

# {Nome Legível do Command}

> {1 frase expandida: o que faz, para quem, quando usar.}

---

## Usage

```
/{departamento}:{verbo} [<argumento>] [--flag]
```

---

## Examples

```bash
# Caso mais comum
/{departamento}:{verbo} "{argumento típico}"

# Com argumento de arquivo
/{departamento}:{verbo} workflows/{departamento}/define/DEFINE_{processo}.md

# Com flag opcional
/{departamento}:{verbo} "{argumento}" --{flag}
```

> Exemplos B2B Orison: `/aquisicao:prospectar "empresa XYZ, 200 funcionários, setor financeiro"`,
> `/projetos:onboarding workflows/projetos/define/DEFINE_onboarding-cliente.md`,
> `/tatico:status --resumido`

---

## O Que Este Command Faz

1. {Primeira ação — o que inicia}
2. {Segunda ação — o que processa}
3. {Terceira ação — o que produz}
4. {Quarta ação — se houver handoff ou próximo passo}

---

## Process

<!-- Este é o coração do command operacional.
     Documente o que executar, em ordem, com referências explícitas.
     Escolha o padrão de invocação adequado para cada step:

     → Delegar a agente:
        Invoque @{agente} passando {contexto}.
        ou: Leia .claude/agents/{depto}-{papel}.md e siga as activation-instructions.

     → Executar task:
        Leia e siga tasks/{nome-da-task}.md com os seguintes inputs: {inputs}.

     → Executar workflow:
        Carregue workflows/{departamento}/{processo}.yaml.
        Verifique que o DEFINE em define_ref existe e tem Clarity Score ≥ 12/15.
        Execute a sequência declarada no workflow.

     → Inline (sem delegação):
        Execute diretamente com ferramentas: Glob, Grep, Read, Bash.
        Use quando a operação é simples e não justifica um agente ou task separado.
-->

### Step 1: {Nome do Step}

```
{instrução ou pseudocódigo}

# Exemplos de referência a outros moldes:
Leia .claude/agents/{depto}-{papel}.md e ative o agente.
Leia e siga tasks/{nome}.md com input: {argumento}.
Carregue workflows/{departamento}/{processo}.yaml e execute.
Read(workflows/{departamento}/define/DEFINE_{processo}.md)  # para commands que consomem DEFINE
```

### Step 2: {Nome do Step}

```
{instrução ou pseudocódigo}
```

### Step 3: {Nome do Step} (se aplicável)

```
{instrução ou pseudocódigo}
```

---

## Output

| Artefato | Localização |
|----------|-------------|
| {Nome do artefato principal} | `{path onde é gravado}` |
| {Artefato secundário, se houver} | `{path}` |

**Próximo:** `/{departamento}:{próximo-verbo}` — {por quê esse é o próximo passo natural}

> Omita "Próximo" se este command não tem continuação natural.

---

## Quality Gate

<!-- Gate de saída: valida o OUTPUT produzido por este command.
     Distinto do Clarity Score (gate do DEFINE — "o problema está bem definido?")
     e do Pre-flight do Agente (gate do agente — "o agente tem contexto?").
     Este gate responde: "o que foi produzido está correto e completo?" -->

Antes de marcar este command como concluído, verifique:

```
[ ] {Critério 1 — ex: "Artefato principal gravado no path correto"}
[ ] {Critério 2 — ex: "Todos os campos obrigatórios preenchidos"}
[ ] {Critério 3 — ex: "Nenhum placeholder {} remanescente no output"}
[ ] {Critério 4 — ex: "Handoff para próximo step documentado, se aplicável"}
```

---

## Referências

- **Agente:** `.claude/agents/{depto}-{papel}.md` *(se este command delega para agente)*
- **Task:** `tasks/{nome}.md` *(se este command executa task)*
- **Workflow:** `workflows/{departamento}/{processo}.yaml` *(se este command dispara workflow)*
- **DEFINE:** `workflows/{departamento}/define/DEFINE_{processo}.md` *(se este command requer DEFINE como entrada)*
- **Command anterior:** `/{departamento}:{verbo-anterior}` *(se faz parte de uma cadeia)*
- **Command seguinte:** `/{departamento}:{verbo-seguinte}` *(se faz parte de uma cadeia)*

<!-- FIM VARIANTE A -->

---
---

<!-- =========================================================================
     VARIANTE B — COMMAND DE ATIVAÇÃO (SHIM)
     Copie daqui até o fim do arquivo para expor um agente como `/comando`.
     Renomeie para .claude/commands/{departamento}/{agente}.md
     O agente em .claude/agents/ é a source-of-truth — este arquivo é só o botão.
     ========================================================================= -->

---
name: {agente}
description: "Ativa o {AgentName} — {papel em 1 linha}"
---

# {AgentName}

Ativa o {AgentName} — {descrição do papel em 1 linha}.

> Use este command para iniciar uma sessão com o agente {AgentName}.
> Toda a lógica, persona e comandos do agente estão definidos no arquivo canônico abaixo.

---

## Ativação

Leia `.claude/agents/{depto}-{papel}.md` em sua totalidade e siga as
`activation-instructions` definidas no arquivo.

---

<!-- Mantenha o shim com no máximo estas seções.
     NÃO adicione lógica, Process ou Quality Gate aqui — tudo isso está no agente.
     Se precisar de mais do que "leia e ative", use a Variante A. -->

<!-- FIM VARIANTE B -->

---
---

<!-- =========================================================================
     VARIANTE C — ATIVAÇÃO-COM-PONTO-DE-ENTRADA (forma CANÔNICA p/ workflow OU task)
     Copie daqui até o fim do arquivo para tornar um workflow OU uma task invocável por `/`.
     Renomeie para .claude/commands/{departamento}/{verbo}.md
     O alvo (workflow .yaml + DEFINE, ou task .md) é a source-of-truth — este arquivo só
     ativa o agente condutor e o aponta ao alvo. Mínimo por design.
     ========================================================================= -->

---
name: {verbo}
description: "{1 linha: conduz o processo X — ativa o {agente condutor} para executar o {workflow OU task} {nome}}"
---

# {Nome Legível do Processo}

Ativa o {agente condutor} como **condutor** do {workflow OU task} de {processo}: {1 frase do que o alvo entrega}.

> Use quando for {gatilho de uso}. A lógica vive no alvo (workflow ou task) e no agente condutor — este command apenas os conecta.

---

## Ativação

1. Leia `.claude/agents/{agente-condutor}.md` em sua totalidade e ative-o como agente condutor.
2. Carregue o ALVO e conduza (use APENAS UMA das duas formas — o command aponta a um único alvo):
   - **Workflow:** `workflows/{departamento}/{processo}.yaml` — conduza a sequência declarada nele.
     Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/{departamento}/define/DEFINE_{processo}.md`) existe e tem Clarity Score ≥ 12/15 — gate de entrada.
   - **Task:** `tasks/{departamento}/{verbo-objeto}.md` — leia e execute, respeitando o flag `elicit:` e os Critérios de Aceite da task.
3. Siga os modos de execução e gates definidos no alvo. **Não reproduza a lógica do alvo aqui** — a fonte é o `.yaml` (workflow) ou o `.md` (task).

---

## Referências

- **Agente condutor:** `.claude/agents/{agente-condutor}.md`
- **Alvo (workflow OU task):** `workflows/{departamento}/{processo}.yaml` *ou* `tasks/{departamento}/{verbo-objeto}.md`
- **DEFINE:** `workflows/{departamento}/define/DEFINE_{processo}.md` *(apenas se o alvo for workflow)*
- **Command gêmeo:** `/{departamento}:{verbo-irmão}` *(se este processo tem par — ex: criar-agente ↔ criar-kb)*

<!-- Mantenha a Variante C com no máximo estas seções.
     NÃO adicione Process/Output/Quality Gate — esses vivem no workflow/DEFINE ou na task.
     Se o command precisa de lógica própria além de "ativar + apontar", use a Variante A. -->

<!-- FIM VARIANTE C -->
