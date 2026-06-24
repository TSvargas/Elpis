<!--
  MOLDE DE TASK ORISON — v1.0
  ═══════════════════════════════════════════════════════════════════════════════

  LOCALIZAÇÃO DO MOLDE
  Este arquivo vive em tasks/_template/ — o prefixo _ e o subdiretório
  garantem que não seja confundido com uma task real.

  LOCALIZAÇÃO DA TASK REAL
  Uma task criada a partir deste molde vai para:
    tasks/{departamento}/{verbo-objeto}.md

  REFERÊNCIA PELO AGENTE
  No frontmatter do agente, referenciar com path completo:
    dependencies:
      tasks:
        - tasks/{departamento}/{verbo-objeto}.md
  Diferente de tasks da engine (que usam só o nome), tasks Orison exigem
  o path relativo da raiz porque vivem fora de .aiox-core/development/tasks/.

  COLISÃO DE NOME RESOLVIDA — `dependencies.tasks` (agente) vs `requires_tasks` (task):
  • AGENTE → `dependencies.tasks` = CAPACIDADES (tasks que o agente sabe executar)
  • TASK   → `requires_tasks`     = PRÉ-REQUISITOS (tasks que rodam ANTES desta)
  Nomes distintos = semânticas distintas. A task NÃO usa o bloco `dependencies`.

  QUANDO CRIAR UMA TASK
  - A ação é repetível (ocorre 2+ vezes em contextos similares)
  - A ação tem passos bem definidos e resultado verificável
  - Um agente precisa executá-la de forma consistente e auditável
  Não crie task para ação única ou exploratória — use conversa direta.

  NAMING CONVENTION
  {departamento}/{verbo-objeto}.md
  Departamentos válidos: tatico | aquisicao | projetos | controladoria | connections
  Verbo no infinitivo: qualificar, mapear, auditar, gerar, validar
  Objeto específico: lead, pipeline, relatorio, proposta, contrato

  ELICITATION FLAG
  elicit: true  → task requer interação antes de executar. O agente deve
                  fazer as perguntas definidas em Passos de Implementação
                  ANTES de prosseguir. Conecta com a seção "Elicitação de
                  Contexto" do molde de Agente: o agente define as perguntas;
                  a task sinaliza que elas são obrigatórias.
  elicit: false → task pode executar de forma autônoma com os inputs declarados.

  ACCEPTANCE CRITERIA — REGRA DE DILUIÇÃO
  Esta seção é a única referência ao DEFINE que a task carrega.
  Coloque aqui apenas o checklist pass/fail de conclusão.
  Clarity Score, NFRs e contexto estratégico ficam no Workflow, não aqui.
  ═══════════════════════════════════════════════════════════════════════════════
-->

---
# ─── TASK DEFINITION ─────────────────────────────────────────────────────────

```yaml
task: {camelCaseNomeDaTask}()
# Exemplo: qualificarLead(), mapearRequisitos(), auditarPipeline()
# assinatura invocável — a forma de arquivo é {depto}-{verbo-objeto} (kebab) no Metadata

responsavel: {nome-do-agente}
# Agente principal responsável. Campo informacional — não restringe acesso.
# Qualquer agente que listar esta task em dependencies pode executá-la.

departamento: {tatico|aquisicao|projetos|controladoria|connections}

atomic_layer: {Organism|Infrastructure|Config}
# Organism     → tarefa de negócio completa (maioria das tasks Orison)
# Infrastructure → tarefa de infraestrutura/sistema
# Config       → tarefa de configuração ou setup

elicit: false
# true  → requer interação antes de executar (ver Passos de Implementação)
# false → executa autonomamente com os inputs declarados

# ─── INPUTS ───────────────────────────────────────────────────────────────────

inputs:
  - campo: {nome-do-campo}
    tipo: string|object|boolean|array
    origem: {User Input|Agente|KB|Sistema}
    obrigatorio: true|false
    descricao: {O que é este campo}
    validacao: {Regra de validação — ex: "não vazio, kebab-case"}

  - campo: {outro-campo}
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: {O que é este campo}
    validacao: {Regra ou "sem restrição"}

# ─── OUTPUTS ──────────────────────────────────────────────────────────────────

outputs:
  - campo: {nome-do-output}
    tipo: string|object|boolean|file
    destino: {Arquivo|Memória|Console|Agente}
    persistido: true|false
    descricao: {O que é produzido}

  - campo: {outro-output}
    tipo: boolean
    destino: Return value
    persistido: false
    descricao: Sucesso ou falha da task
```

---

## Pre-Conditions

O que deve ser verdade **antes** de executar. Items com `blocker: true` interrompem
a execução se não atendidos.

```yaml
pre-conditions:
  - [ ] {Condição que deve ser verdade antes de iniciar}
    blocker: true
    validacao: {Como verificar esta condição}
    error_message: "{Mensagem clara se a condição falhar}"

  - [ ] {Segunda condição, se aplicável}
    blocker: false
    validacao: {Como verificar}
    error_message: "{Aviso — não bloqueia, mas deve ser resolvido}"
```

---

## Post-Conditions

O que deve ser verdade **depois** de executar com sucesso.

```yaml
post-conditions:
  - [ ] {O que deve existir ou ser verdade após conclusão}
    blocker: true
    validacao: {Como verificar}
    error_message: "{Mensagem se a condição não for atendida}"

  - [ ] {Segunda condição de conclusão}
    blocker: true
    validacao: {Como verificar}
    error_message: "{Mensagem de erro}"
```

---

## Critérios de Aceite

Checklist pass/fail que define quando a task está **concluída**. Esta é a
referência leve ao DEFINE — apenas os critérios de conclusão verificáveis.
Não inclua NFRs, Clarity Score ou contexto estratégico aqui.

```yaml
acceptance-criteria:
  - [ ] {Resultado verificável que indica conclusão}
    blocker: true
    validacao: {Como testar ou confirmar}
    error_message: "{Critério não atendido: o que está faltando}"

  - [ ] {Segundo critério de aceite}
    blocker: true
    validacao: {Como confirmar}
    error_message: "{Critério não atendido}"

  - [ ] {Terceiro critério — use quantos o domínio exigir}
    blocker: false
    validacao: {Como confirmar}
    error_message: "{Aviso — desejável mas não bloqueante}"
```

---

## Passos de Implementação

<!--
  Se elicit: true, inicie com a seção de Elicitação antes dos passos de execução.
  Se elicit: false, vá direto para os passos numerados.
-->

<!--
  ─── ELICITAÇÃO (incluir apenas se elicit: true) ─────────────────────────────

  ### Elicitação Obrigatória

  Fazer estas perguntas ANTES de executar. Conecta com a seção "Elicitação de
  Contexto" do agente que invoca esta task.

  ```
  ELICIT: {Título da Coleta}

  {Pergunta 1 — binária ou de escolha, nunca aberta demais}
  → {Opção A | Opção B | Opção C}

  {Pergunta 2 — reduz ambiguidade real que muda a execução}
  → _______________

  {Pergunta 3, se necessária}
  → _______________
  ```

  Critério de suficiência: {quando as respostas são suficientes para prosseguir}
  ─────────────────────────────────────────────────────────────────────────────
-->

### Passo 1: {Nome do Primeiro Passo}

{Descrição do que fazer neste passo. Seja específico sobre entradas esperadas,
ferramentas a usar e output do passo.}

```
{Exemplo de comando, query ou formato — se aplicável}
```

**Saída esperada:** {O que o passo produz}

### Passo 2: {Nome do Segundo Passo}

{Descrição detalhada.}

**Condição:** {Se este passo é condicional — ex: "executar apenas se X"}

**Saída esperada:** {O que o passo produz}

### Passo 3: {Nome do Terceiro Passo}

{Descrição. Continue adicionando passos conforme a complexidade da task.}

**Saída esperada:** {O que o passo produz}

<!--
  Regras para bons passos:
  - Cada passo deve ter output verificável
  - Passos devem ser sequenciais e sem ambiguidade
  - Indicar se o passo é condicional (depende de resultado anterior)
  - Mínimo: 3 passos. Sem limite máximo — tasks complexas têm mais.
  - Um passo pode referenciar uma ferramenta MCP (`mcp__{servidor}__{tool}`) como qualquer outra — desde que o servidor esteja registrado no `~/.claude.json` da instância.
-->

---

## Error Handling

**Estratégia:** `retry` | `abort`
<!-- retry → tenta novamente até MAX_RETRIES antes de falhar -->
<!-- abort → falha imediatamente, não retenta -->

**Erros comuns:**

| Erro | Causa | Resolução |
|------|-------|-----------|
| {Nome do erro} | {O que causa este erro} | {Como resolver — ação concreta} |
| {Segundo erro} | {Causa} | {Resolução} |
| {Terceiro erro, se aplicável} | {Causa} | {Resolução} |

---

## Metadata

```yaml
task: {departamento}-{verbo-objeto}
version: v1
# Maturidade da task. vN — v1 = base consciente, expandível. Git é o histórico.
# Forma `vN` consistente entre os 4 moldes de ativo (Agente, KB, Task, Workflow).

agents:
  - {nome-do-agente-primario}
  # Liste todos os agentes que usam esta task

requires_tasks: []
# Tasks que devem rodar ANTES desta (PRÉ-REQUISITOS de execução).
# Nome distinto do `dependencies.tasks` do agente (que lista CAPACIDADES).
requires_kb: []
# Domínios KB que esta task consulta, se houver.

tags:
  - {tag-1}
  - {tag-2}
  # Tags para categorização: ex: qualificacao, relatorio, auditoria, integracao

created_at: {YYYY-MM-DD}
updated_at: {YYYY-MM-DD}
```
