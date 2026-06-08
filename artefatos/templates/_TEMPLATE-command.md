# _TEMPLATE-command.md
#
# Molde canônico para slash commands da Orison.
#
# DUAS VARIANTES — escolha antes de copiar:
#
#   Variante A — Command Operacional
#   Use quando o command executa uma operação (invoca agente, task ou workflow,
#   ou executa inline). Exemplo: /aquisicao:prospectar, /tatico:status.
#
#   Variante B — Command de Ativação (Shim)
#   Use quando o command serve apenas para expor um agente via `/`.
#   É um redirecionador mínimo — o agente é a source-of-truth.
#   Exemplo: /tatico:elpisark, /projetos:pm.
#
# PATH OBRIGATÓRIO:
#   Commands DEVEM viver em .claude/commands/ para serem reconhecidos pelo Claude Code.
#   NÃO há resolução por path relativo (diferente de tasks e workflows).
#   Este arquivo de molde fica em artefatos/templates/ — fora de .claude/commands/ —
#   portanto NÃO é registrado como comando. É apenas referência.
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
/{departamento}:{verbo} workflows/define/DEFINE_{PROCESSO}.md

# Com flag opcional
/{departamento}:{verbo} "{argumento}" --{flag}
```

> Exemplos B2B Orison: `/aquisicao:prospectar "empresa XYZ, 200 funcionários, setor financeiro"`,
> `/projetos:onboarding workflows/define/DEFINE_ONBOARDING_CLIENTE.md`,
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
        ou: Leia .claude/agents/{categoria}/{agente}.md e siga as activation-instructions.

     → Executar task:
        Leia e siga tasks/{nome-da-task}.md com os seguintes inputs: {inputs}.

     → Executar workflow:
        Carregue workflows/{nome}.yaml.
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
Leia .claude/agents/{categoria}/{agente}.md e ative o agente.
Leia e siga tasks/{nome}.md com input: {argumento}.
Carregue workflows/{departamento}-{processo}.yaml e execute.
Read(workflows/define/DEFINE_{PROCESSO}.md)  # para commands que consomem DEFINE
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

- **Agente:** `.claude/agents/{categoria}/{agente}.md` *(se este command delega para agente)*
- **Task:** `tasks/{nome}.md` *(se este command executa task)*
- **Workflow:** `workflows/{departamento}-{processo}.yaml` *(se este command dispara workflow)*
- **DEFINE:** `workflows/define/DEFINE_{PROCESSO}.md` *(se este command requer DEFINE como entrada)*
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

Leia `.claude/agents/{categoria}/{agente}.md` em sua totalidade e siga as
`activation-instructions` definidas no arquivo.

---

<!-- Mantenha o shim com no máximo estas seções.
     NÃO adicione lógica, Process ou Quality Gate aqui — tudo isso está no agente.
     Se precisar de mais do que "leia e ative", use a Variante A. -->

<!-- FIM VARIANTE B -->
