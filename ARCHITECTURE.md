# ARCHITECTURE.md — Elpis

> Mapa de topo da Elpis. Leia este documento para entender o que a Elpis é, como está organizada, e onde cada peça vive. O detalhe deve ser consultado na fonte canônica responsável ou no molde; referências Notion descrevem dependências legadas quando indicado. Este documento aponta — não duplica.

---

## 1. Visão Geral

A **Elpis** é o sistema operacional agêntico da Orison. Um único módulo AIOX — não quatro instâncias separadas por departamento — onde o departamento é uma **dimensão de organização**, não uma fronteira física.

**A equação:**

```
AIOX (engine) + Padrões AgentSpec (refinamento cognitivo) + Conhecimento organizacional governado (domínio Orison; runtime ainda acoplado ao Notion) = Elpis
```

| Camada | Origem | Papel |
|---|---|---|
| Engine | AIOX (SynkraAI) | Runtime de ativação, resolução de paths, orquestração de sessão |
| Inteligência | Padrões AgentSpec | Anatomia cognitiva dos agentes, KB estruturada, contratos de workflow |
| Conteúdo | OrisonOS (autoridade organizacional futura); Notion (dependência legada atual) | Domínio real — metodologia, papéis, processos, bases de conhecimento |

**Propósito:** transformar conhecimento organizacional governado em agentes, KBs, tasks, workflows e comandos operacionais — com a mecânica da engine AIOX e a qualidade cognitiva do AgentSpec. A Elpis é a oficina. Os entregáveis para clientes são o produto.

**Root do módulo único:** o repository root da working copy da Elpis.

---

## Orison Ontology — Umbrella responsibility architecture

A Orison Ontology atravessa Umbrella no sentido amplo de Data + Logic + Action + Security / Governance. Canonical Ontology Language vive no OrisonOS, em `../OrisonOS/_system/ontology/ONTOLOGY_CONSTITUTION.md` e `ONTOLOGY_LANGUAGE.md`; não duplicar o registry nesta Elpis.

OrisonOS detém organizational knowledge/control authority e é o primary semantic / knowledge / governed local-state plane. Elpis detém executable asset/runtime authority e atua como agentic logic and execution plane. Isso define responsabilidades, não filesystem rígido: Functions locais podem existir no OrisonOS e state executivo na Elpis. Elpis não recebe autoridade institucional sobre OrisonOS por executar lógica.

Notion não é organizational SSOT da arquitetura futura. Assets de runtime ainda acoplados ao Notion são migration debt existente; este rebase documental não os migra, reescreve ou torna integrados ao OrisonOS. Conteúdo legado continua vinculado à fonte de origem até ratificação específica.

Future Bridge: **NOT IMPLEMENTED**. Action substrate: **NOT IMPLEMENTED**. Object Model e integração ontológica da Elpis ainda não implementados. Function não concede mutation authority; Action será o boundary governado. Separar Agent identity de Execution Principal e Permission de Decision Authority. Toolchain não é authority.

Direct writes de engineering explicitamente autorizados continuam transitórios, sujeitos a Git, diff, validators, quality gates e ratificação humana quando exigida; não são Ontology Actions operacionais. Dois repositórios, duas autoridades, um vocabulário ontológico canônico.

## 2. Princípio Arquitetural — Inteligência vs Engine

Esta separação governa toda decisão de construção e operação da Elpis.

| Camada | Fonte | Componentes | Natureza |
|---|---|---|---|
| **Inteligência** | Padrões AgentSpec | KBs, Agentes, Tasks, Skills, Workflows, Commands | Moldável, definível do zero por Nobel |
| **Engine** | AIOX (full) | Scripts, Hooks, MCPs, CLIs | Intocável — entrega como está, superior na sua função |

**Por que a engine fica obscura:** os paths do runtime são hardcoded (ex: `process.cwd() + '/.aiox-core/development/{type}/{name}'`). Mover, renomear ou modificar qualquer arquivo da engine quebra o framework silenciosamente. O nome "aiox" permanece na camada que não se abre; o nome "elpis" aparece naturalmente nos agentes, KBs e workflows definíveis.

**Local-first override:** a mecânica que sela as duas camadas. Um agente em `.claude/agents/` com `name:` idêntico ao canônico AIOX sobrescreve a versão da engine sem tocar nela. É assim que se adapta qualquer agente AIOX para o contexto Orison.

**Regra de Ouro:** tudo que começa com `.aiox-core/` ou vive em `.claude/{commands,skills,hooks}/AIOX/` é Engine — obedece, não mexe. Tudo em `kb/`, `tasks/`, `workflows/`, `artefatos/`, e o *conteúdo* dos agentes em `.claude/agents/` é Inteligência — definível com padrão AgentSpec.

---

## 3. O Fluxo Agêntico

A cadeia completa de inteligência Orison:

```
KB → Agentes → Tasks → Skills → Workflows → Commands
```

Cada elo:

| Elo | O que é | Conexão com o próximo |
|---|---|---|
| **KB** | Memória operacional por domínio. Carregada on-demand pelo agente antes de executar. | Agente declara `kb_domains: [...]` e consulta `_index.yaml` antes de abrir arquivos |
| **Agentes** | Executor especializado com cognição embutida (KB-first, confidence-scored, escalation-aware, quality-gated). | Agente declara `dependencies.tasks: [path]` e carrega skills via matching semântico |
| **Tasks** | O que fazer — passo a passo executável com critérios de aceite e gate de qualidade. | Tasks compõem as fases de um Workflow |
| **Skills** | Como pensar/agir — capacidade reutilizável que persiste na sessão e modifica comportamento. | Qualquer agente pode carregar; Workflows documentam no campo `skill_context` (informativo) |
| **Workflows** | Sequência declarativa de tasks com handoffs formais entre agentes. Conduzido pelo agente orquestrador. | Commands disparam ou orquestram Workflows |
| **Commands** | Interface pública estável (`/departamento:verbo`). Invoca agente, task ou workflow via prosa no Process. | Gate de saída (Quality Gate embutido) valida o output |

**A diluição da metodologia AgentSpec:** o AgentSpec organiza trabalho em 5 fases (BRAINSTORM→DEFINE→DESIGN→BUILD→SHIP). A Elpis não adota essas fases como estágios formais — dilui cada função dentro do fluxo agêntico:

| Fase AgentSpec | Onde foi diluída |
|---|---|
| BRAINSTORM | KB + Agentes (elicitação determinística, Camadas 1 e 2) |
| DEFINE | Tasks (referência leve: critérios de aceite) + Workflows (referência total: Clarity Score ≥ 12/15, Given/When/Then) |
| DESIGN | Workflows (o desenho da sequência é o próprio workflow) |
| BUILD | Tasks + Agentes (execução real) |
| SHIP | Commands + Quality Gates (dispara, entrega, valida) |

**O ciclo de vida do ativo.** Cada ativo de inteligência (agente, KB, task, workflow) não nasce e congela — percorre um ciclo: **criar → usar → atualizar → depreciar**. O fluxo agêntico acima descreve a *anatomia* dos elos; o ciclo de vida descreve sua *trajetória no tempo*. Os eixos que operam esse ciclo são descritos em §5.

---

## 4. Camada de Inteligência — Os 6 Moldes

O kit de inteligência está completo. Todo componente Orison nasce via preenchimento de molde — não construção do zero.

### Molde 1 — KB Domain Template ✅

**Path:** `kb/_template/` + `kb/_index.yaml`

Cada domínio KB tem: `index.md` (porta de entrada com Quick Navigation), `quick-reference.md` (cheat sheet ≤100 linhas), `concepts/` (arquivos ≤150 linhas), `patterns/` (arquivos ≤200 linhas). Limits são lei — força economia cognitiva. O `_index.yaml` centraliza o registry e a `confidence_scale` (rubrica de 4 faixas de 0.95 a <0.70) — source único; agentes consultam antes de abrir qualquer arquivo.

**Decisão-chave:** carregamento on-demand, nunca upfront. "Validação de fonte" generalizada: Notion ou MCP, não banco de dados (adaptação B2B).

### Molde 2 — Agent Template ✅

**Path:** `artefatos/templates/_TEMPLATE-agente.md`

Agente Orison = um único arquivo `.md` em `.claude/agents/{depto}-{papel}.md`, persona completa inline, sem shim ou skill separada. 12 seções com tier mínimo marcado. Tier System T1 (utilitário, ~80-150 linhas) / T2 (especialista, ~150-350) / T3 (especialista de plataforma, ~350-600).

**Decisão-chave — Elicitação determinística:** duas camadas. Camada 1 (T1+): perguntas numeradas guiadas por mini-rubrica (forma/necessidade/impacto) + par contrastante. Camada 2 (T2+): reflexiva pós-output. O pré-flight check inclui "elicitação concluída" como pré-condição mecânica. O motor JS de elicitação do AIOX é scaffolding CLI, não acionável em runtime — elicitação é conteúdo escrito no prompt, não conexão com engine.

MCP: declarado no *corpo* do agente (seção "Ferramentas MCP" opcional), não no frontmatter — `mcp_servers` no frontmatter é ignorado pelo runtime.

### Molde 3 — Task Template ✅

**Path:** `tasks/_template/_TEMPLATE-task.md` (folder `tasks/` na raiz)

Anatomia simplificada do AIOX: Task Definition (camelCase, responsável, departamento, atomic_layer, `elicit: true/false`, inputs, outputs) + Pre/Post-Conditions + Critérios de Aceite + Passos + Error Handling + Metadata. Seções removidas deliberadamente: Scripts/Tools com paths Node.js, Constitutional Gates, Performance com token_usage, Handoff (fica no Workflow).

**Decisão-chave:** tasks Orison vivem em `tasks/` (fora da engine). O agente referencia o path completo `tasks/{depto}/{verbo-objeto}.md` em `dependencies.tasks` — sem override automático, sem ACL. O folder departamental é organizacional, não fronteira de acesso.

A diluição do DEFINE na task: `Critérios de Aceite` = referência leve (checklist pass/fail). Clarity Score, Given/When/Then e Technical Context ficam no Workflow.

### Molde 4 — Workflow Template ✅

**Path:** `workflows/template/_TEMPLATE-workflow.yaml` (folder `workflows/` na raiz)

YAML com: workflow metadata + `define_ref` (referência ao DEFINE, nunca inline) + execution_modes (yolo/interactive/preflight) + `sequence[]` (step com id, phase, agent, task path, `skill_context` informativo, inputs, outputs, gate, next, on_failure) + `cross_department` (seção opcional) + completion + error_handling + resume.

**Três decisões travadas:** DEFINE por referência (não inline); `skill_context` informativo, não executivo (skills entram via agente); `cross_department` como seção opcional no mesmo molde (workflow cross-dept = workflow normal + seção preenchida). Modelo agente-guiado: o agente conduz o YAML passo a passo — não depende do motor JS do AIOX para executar.

O `WORKFLOW_CONTRACTS.yaml` em `artefatos/contracts/` é documento constitucional com 6 seções: phases, agent_resolution, status_transitions, quality_gates.global (Clarity Score ≥ 12), anti_patterns, cross_department (incluindo o handoff-exemplo x-closing-faturamento Aquisição→Controladoria).

### Molde 5 — DEFINE Template ✅

**Path:** `workflows/template/define/_TEMPLATE-define.md` (DEFINEs reais em `workflows/{depto}/define/DEFINE_{processo}.md`)

Par com o Workflow — ciclos de vida acoplados. 15 seções: Metadata (com Clarity Score + workflow associado), Problem Statement, Target Users, Goals (MUST/SHOULD/COULD), Success Criteria, Acceptance Tests (Given/When/Then), Out of Scope, Constraints, Technical Context, **Integrações e Dependências** (renomeação Orison do "Data Contract", B2B), Assumptions, Clarity Score Breakdown, Open Questions, Revision History, Next Step.

**Decisão-chave:** Clarity Score Breakdown = gate quantificado. 5 elementos pontuados 0-3 (Problem, Users, Goals, Success, Scope). Mínimo 12/15 para avançar; abaixo, bloqueia e abre elicitação de clarificação. Alinha com I/O/C/R.

### Molde 6 — Command Template ✅

**Path:** `artefatos/templates/_TEMPLATE-command.md`

Commands vivem em `.claude/commands/{departamento}/{verbo}.md` — qualquer `.md` ali vira slash command; subpasta gera namespace `{departamento}:{verbo}`. Frontmatter é opcional. O molde fica em `artefatos/templates/` para não virar command-fantasma.

No Codex, commands não são descobertos em `.claude/commands/` nem em `.codex/commands/`. A superfície compatível é derivada: `.codex/tools/convert-claude-commands.cjs` espelha o command em `.codex/commands/` para auditoria e gera o prompt invocável em `.codex/prompts/{namespace-com-hifens}.md`, usado como `/prompts:{namespace-com-hifens}` quando `CODEX_HOME=$(pwd)/.codex`.

**Três variantes** — duas para AGENTES, uma para ponto de entrada WORKFLOW/TASK:

- **Variante A — Operacional:** frontmatter + Usage + Examples + Process com 4 padrões de invocação (delegar agente / executar task / executar workflow / inline) + Output + Quality Gate + Referências. Para commands com lógica própria.
- **Variante B — Shim de Ativação:** 4 linhas — lê o `.claude/agents/{nome}.md` e segue as activation-instructions. Expõe um AGENTE via `/`.
- **Variante C — Ativação-com-Ponto-de-Entrada:** a forma **canônica** para tornar um WORKFLOW ou TASK um ponto de entrada invocável. Ativa o agente *condutor* e o aponta a um alvo nomeado (workflow `.yaml` ou task `.md`, por path), confirmando os gates relevantes. A lógica vive no workflow/DEFINE ou na task — o command é mínimo por design. É o que torna `/connections:criar-agente`, `/connections:criar-kb`, `/connections:criar-task` e `/connections:criar-workflow` invocáveis.

**Três gates ortogonais sem sobreposição:** Clarity Score (gate de entrada — "problema bem definido?") · Pre-flight (gate de ativação — "agente tem contexto?") · Quality Gate (gate de saída — "output correto?").

`/` é interface pública; `*` é sub-operação interna de agente complexo já ativo (convenção do agente, não tipo de arquivo).

### Skills — Spec Canônica, Sem Molde

**Path:** `.claude/skills/{nome-da-skill}/SKILL.md` para Claude Code; `.agents/skills/{nome-da-skill}/SKILL.md` para skills nativas repo-scoped do Codex.

Skills seguem a spec canônica do agentskills.io (frontmatter YAML com `name` + `description` obrigatórios, corpo Markdown, subdiretórios opcionais). Não há molde Orison — criar molde sobre algo tão minimalista seria over-engineering. Uniformidade garantida pelo padrão aberto: funciona em Claude Web, Claude Code e Codex (portabilidade nativa).

Skills Orison ficam em `.claude/skills/` no nível raiz, fora do subfolder `AIOX/` (sem prefixo departamental — skills são transversais). Sem `skills/` na raiz porque a descoberta do Claude Code já espera `.claude/skills/`.

No Codex, a skill canônica do harness é `.agents/skills/elpis-runtime/`. Ela não substitui agentes, tasks ou workflows; ela ensina o Codex a resolver a gramática inteira da Elpis: departamentos, agentes, commands, prompts, tasks, workflows, DEFINEs, KBs e limites de engine. `connections` aparece nela como departamento meta-operacional — não como contêiner de toda a Elpis. A skill antiga `.agents/skills/elpis-connections-runtime/` permanece apenas como alias de compatibilidade e aponta para `elpis-runtime`.

**Distinção skill vs task:** Task = o que fazer (executa e termina, acoplada ao agente via `dependencies`). Skill = como pensar/agir (persiste na sessão, modifica comportamento, carregada por matching semântico). São elos distintos no fluxo — não compartilham item.

**Desambiguação no AIOX:** `.claude/skills/{nome}/SKILL.md` são skills-capacidade genuínas. `.claude/skills/AIOX/agents/{id}/SKILL.md` são personas-de-agente empacotadas (o mecanismo que permite `/AIOX:agents:dev`) — não são capacidades.

---

## 5. Capacidades Operacionais — a Elpis construída

Os 6 moldes são o *kit*. Esta seção descreve o que já foi **construído** com eles: a maquinaria que cria, atualiza e orquestra a inteligência Orison. Tudo aqui existe no disco.

### 5.1 Os dois eixos — Criação e Atualização

A metade *developer* da Elpis (workflows que constroem inteligência, conduzidos pelo elpisArk) opera em dois eixos, todos em `workflows/connections/`:

| Eixo | Workflows | O que fazem |
|---|---|---|
| **Criação** | `criar-agente` · `criar-kb` · `criar-task` · `criar-workflow` | Partem do zero. Elicitam, destilam a fonte, validam contra o molde, geram o ativo. |
| **Atualização** | `atualizar-kb` · `atualizar-agente` · `atualizar-task` · `atualizar-workflow` | Partem de um ativo que JÁ EXISTE. Operação cirúrgica: leem o estado atual, determinam o delta, corrigem só o obsoleto, preservam o resto. |
| **Roteamento** | `roteamento` | Eixo transversal: o elpisArk decide quem executa cada demanda (interno, não é eixo de construção). |

**Criar não é atualizar.** A criação tem uma fonte e gera do zero. A atualização tem *duas* fontes — o estado atual (snapshot) e a fonte evoluída — e produz o **delta** (o que entra, o que sai, o que permanece). Ler o estado atual **antes** de consultar a fonte é obrigatório: sem isso, atualizar vira recriar e destrói o que a versão anterior tinha de bom.

### 5.2 Ciclo de vida do ativo

```
criar  →  usar  →  atualizar  →  depreciar
  ✓        ✓          ✓            (pendente)
```

Os eixos de **criação** e **atualização** estão construídos. O eixo de **depreciação** (encerrar formalmente um ativo que não serve mais) ainda não existe — é a próxima fronteira do ciclo. "Usar" é o runtime: o agente resolve KB-first e executa.

### 5.3 Ground truth no runtime legado via Notion

Os assets atuais ainda consultam o Notion sob as regras abaixo. Esse acoplamento é migration debt, não organizational SSOT da arquitetura futura; a integração ao OrisonOS não foi implementada:

- **Consulta dirigida por ID:** os workflows fazem `notion-fetch` por um ID conhecido, nunca busca aberta no workspace. O mapa página→ID vive na KB `backlog-notion`.
- **Fidelidade semântica:** o conteúdo é **destilado**, não copiado verbatim. O ativo referencia a fonte por ID; não transcreve. Copiar verbatim é violação.

A assimetria leitura/escrita é deliberada: os workflows **leem** o Notion livremente; **escrever** no Notion (catalogação) é rodada separada e explícita.

### 5.4 Versionamento e débito de KB

- **Versionamento:** cada KB carrega um `version` no `_index.yaml`. Um ativo nasce **v1** (base consciente, expandível). Versão é propriedade de maturidade — não é débito. A atualização incrementa (v1→v2) por **substituição versionada**: a v2 ocupa o mesmo path da v1; o git é o histórico/rollback (sem coexistência de versões).
- **Débito de KB (`pending_domains`):** quando um agente nasce declarando um `kb_domains` que ainda não existe, o débito é registrado em `pending_domains:` no `_index.yaml` — explícito, nunca fingido. Criar a KB **salda** o débito (sai de `pending_domains`).
- **Reconciliação:** quando o estado de uma dependência muda e a narrativa de um agente fica obsoleta (ex: a KB que ele dizia "pendente" passou a existir), o modo *reconciliação* do `atualizar-agente` alinha a narrativa ao estado real — fonte de verdade é o `_index.yaml`, não o Notion.

### 5.5 Distrito — ponto de entrada vs interno

Nem todo ativo é invocável pelo usuário. Na criação de tasks e workflows, a elicitação pergunta o **distrito**:

- **Ponto de entrada** (uso diário): ganha um command na **Variante C** — vira `/{depto}:{verbo}` invocável.
- **Interno** (conduzido pelo elpisArk/sistema como parte de operação maior): **sem command**.

O distrito protege o namespace de `/`: só vira comando Claude o que é gesto de rotina do operador. A camada Codex é derivada separadamente: tasks e workflows internos ainda podem ganhar `/prompts:*` para paridade e operação direta no Codex, mas isso **não** os promove a command público no Claude Code.

### 5.6 A Cadeia de Orquestração

O elpisArk é a raiz: roteia demandas, governa autoridade, delega. Abaixo dele, uma 2ª camada de orquestradores por função (parcialmente ativa), e abaixo destes os agentes departamentais que executam o trabalho de domínio.

```text
┌────────────────────────────────────────────────────────────────────────┐
│              CADEIA DE ORQUESTRAÇÃO DA ELPIS                              │
│   ── linha sólida = ✓ ativo no disco   ┄┄ tracejado = planejado          │
├────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│                       ┌──────────────────┐                               │
│                       │   elpisArk   ✓   │  RAIZ — orquestrador (T3)     │
│                       └─────────┬────────┘                               │
│                                 │  roteia · governa · delega             │
│         ┌───────────────┬───────┴───────┬───────────────┐               │
│         ╎               ╎               │               ╎               │
│   ┌┄┄┄┄┄┴┄┄┄┄┐   ┌┄┄┄┄┄┴┄┄┄┄┄┐  ┌─────┴─────┐  ┌┄┄┄┄┄┴┄┄┄┄┄┐         │
│   ┊ elpisZeno┊   ┊elpisWesker┊  │elpisSpencer│  ┊elpisAlfred┊  2ª CAMADA│
│   ┊ Projetar ┊   ┊ Governar  ┊  │ Conectar ✓ │  ┊ Lembrar  ┊  por função│
│   └┄┄┄┄┄┬┄┄┄┄┘   └┄┄┄┄┄┄┄┄┄┄┄┘  └───────────┘  └┄┄┄┄┄┄┄┄┄┄┄┘         │
│         │ (hold apenas nas funções cujos pilares ainda não nasceram)     │
│         ▼                                                                │
│   ┌──────────────────┐   ┌┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┐                   │
│   │tatico-           │   ┊ agentes de Aquisição,      ┊  AGENTES         │
│   │estrategista  ✓   │   ┊ Projetos, Controladoria    ┊  DEPARTAMENTAIS  │
│   │      (T2)        │   └┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┘  (planejados)     │
│   └──────────────────┘                                                   │
│                                                                          │
│   Ativos: elpisArk · elpisSpencer · tatico-estrategista.                 │
│   Atualizar o mapa = trocar tracejado por sólido quando um agente nasce. │
└────────────────────────────────────────────────────────────────────────┘
```

Enquanto um pilar da 2ª camada não existe, a raiz segura ("hold") somente essa função. A regra de decisão completa (delegar / hold / executor temporário) vive na KB `roteamento`.

---

## 6. Camada de Engine

A engine fica como o AIOX entrega. Não se reinventa o que já é superior.

### Scripts 🔒

Scripts ativos distribuídos em quatro locais (`.aiox-core/scripts/` é legacy — só shims e migração):

| Local | O que contém |
|---|---|
| `.aiox-core/development/scripts/` | Greeting, workflow nav, story ops, squad tools |
| `.aiox-core/infrastructure/scripts/` | Git, QA loop, codebase analysis, validators |
| `.aiox-core/core/orchestration/` | Agent invoker, workflow executor, session state |
| `.aiox-core/core/session/` | Context loader, context detector |
| `.aiox-core/core/config/` | Config cache, loader, resolver |

**Pontos de contato com a Inteligência:**

- **Boot de agente** (`@agente` invocado): `activation-runtime.js` → `unified-activation-pipeline.js` em 4 fases tiered (crítica 80ms / high / best-effort / sequencial). Fase crítica carrega `agent-config-loader.js` ← lê `.aiox-core/data/agent-config-requirements.yaml`. Produz: greeting string + context object.
- **Sessão/estado:** persistido em `.aiox/session-state.yaml` (workflow-executor) e `.aiox-core/.session/current-session.json` (command-execution-hook). Base do "resume where you left off".
- **Workflow runtime:** `workflow-executor.js` lê o YAML → `executor-assignment.js` (resolve agente por fase) → `terminal-spawner.js` (spawna terminal isolado por fase) → `agent-invoker.js` (invoca o agente via task path). **Nota:** o `terminal-spawner` não funciona em sandbox restrito — mas os workflows Orison são declarativos agente-guiados, que continuam intactos. Resiliência por design.
- **Task→Story:** `story-manager.js` + `story-update-hook.js` detectam mudança de status no `.md` e sincronizam com ClickUp via MCP global. *(Maquinaria AIOX — não acionada na Elpis. ClickUp é resíduo do AIOX; Notion permanece dependência do runtime legado.)*
- **Dados que a Inteligência alimenta indiretamente:** `workflow-patterns.yaml` e `.aiox/handoffs/`.

Fica obscuro: estrutura interna do `greeting-builder.js`, squad tools (só `@aiox-master` modo framework), `approval-workflow.js`, `diagnostics/health-dashboard/`, scripts de migração one-time já executados.

### Hooks 🔒

Hooks interceptam o fluxo automaticamente em eventos, sem invocação explícita. Dos 9 documentados no README do AIOX, apenas 2 foram materializados nesta instalação:

| Hook | Evento | Função | Bloqueante? | Status |
|---|---|---|---|---|
| `enforce-git-push-authority.cjs` | PreToolUse:Bash | Detecta `git push` / `gh pr create` / `gh pr merge`; bloqueia se agente ativo não for @devops (via env var `AIOX_ACTIVE_AGENT`) | SIM (deny) | **Inativo** — bug de path no `settings.local.json` (espaço fantasma em `05- elpis`). Decisão: manter assim conscientemente. |
| `synapse-engine.cjs` | UserPromptSubmit | Lê o prompt, processa pelo SynapseEngine, injeta `<synapse-rules>` como contexto adicional | NÃO (silent exit em erro) | **Neutro hoje** — `.synapse/` não existe; sai silenciosamente. Será útil quando domínios `.synapse/` forem criados. |

**Decisão sobre o hook de push (08/06/2026):** deixar inativo conscientemente. Corrigir o path sozinho transformaria um hook quebrado (que não protege nada) em um hook que bloqueia tudo (exige `AIOX_ACTIVE_AGENT=devops`, que não é setado no fluxo atual). Autoridade de push opera via julgamento humano (Nobel é o único operador). Revisitar quando o elpisArk e agentes de Projetos estiverem operando com autoridade diferenciada.

**Versionamento:** o código dos hooks viaja com o repo (`.claude/hooks/*.cjs` e `README.md` versionados). O registro que os ativa (`.claude/settings.local.json`) **não viaja** — `.gitignore`. Ao replicar a Elpis, os hooks precisam ser re-registrados manualmente.

### MCPs e CLIs 🔒

O estado operacional de uma configuração MCP não é Source of Truth deste
documento. Presença, autenticação e operação são sempre provadas pelo lifecycle
de Connections; documentação histórica não autoriza afirmar que uma entrada
continua configurada ou funcional.

**Taxonomia de superfícies MCP:**

| Superfície | Instalação local | Configuração local | Governança |
|---|---|---|---|
| MCP local por processo | Executável direto instalado e versão exata provada | Target Claude/Codex injetado | `elpisSpencer` |
| MCP remoto | `not_applicable` | Endpoint fixo aprovado | `elpisSpencer` |
| Managed bridge | `not_applicable` | `not_applicable` | Externo; handoff `operator-ui` |
| Plugin que expõe MCP | Contrato próprio do plugin | Distinto de MCP e bridge | Avaliação por superfície |

`npx`, `npm exec`, `pnpm dlx`, `yarn dlx` e `bunx` são dynamic runners
proibidos para MCP local novo. Dependência ausente segue para `adicionar-cli`;
instalação existente sem prova exata segue para `decisao-humana`. Evidência
exata válida pode ter outra origem governada: não precisa ter sido produzida
necessariamente por `adicionar-cli`.

**Lifecycle governado:**

```text
entrada natural -> avaliar-connection -> consumir inventario N0 da avaliacao
-> decisao CLI/MCP/managed bridge/wrapper -> plan -> approval -> execute
-> autenticacao do operador quando necessaria -> validar-connection standard/create
-> assimilar-connection initial -> handoffs propostos para elpisArk -> terminal
```

O `elpisSpencer` é owner funcional desse lifecycle. O `elpisArk` conduz
mudanças de inteligência e meta-workflows. DevOps conserva ownership apenas de
infraestrutura AIOX/Docker aplicável; não é owner automático de uma Connection
Orison.

`atualizar-connection` e `remover-connection` sao rotas independentes de
manutencao. O macro de criacao pode emitir handoff proposto para elas, mas
termina sem executa-las. Plan e execute sao fases distintas; login/OAuth e
managed bridge pausam para o operador. A continuidade usa refs efemeras e
freshness checks, nao um state store do lifecycle.

**CLIs:**

| CLI | Papel | MCP |
|---|---|---|
| Claude Code | Motor primário — sessões interativas, agentes, hooks, workflows | MCP nativo (lê mcpServers + bridge) |
| Codex | Runtime secundário/fallback — especialmente útil para precisão, revisão e operação local via skills | Não herda automaticamente a bridge MCP do Claude; usa tools/apps/MCPs expostos na sessão Codex |

**Como a Inteligência consome MCP:** depende do mundo:

- **Mundo AIOX (Docker Gateway):** binding agente→MCP via `tool-registry.yaml` (campo `mcp_server:` por ferramenta). Tool Mesh de 3 tiers (Tier 1 nativo, Tier 2 deferred, Tier 3 via tool_search). ADR-3: MCPs fora de blocos PTC/batch.
- **Mundo Orison:** MCP local, MCP remoto, managed bridge e plugin são superfícies distintas. O consumo é documentado no *corpo* do agente (seção "Ferramentas MCP" opcional); `mcp_servers` no frontmatter continua ignorado pelo runtime.

Tasks não chamam MCP direto no YAML — acessam via prefixo `mcp__*` como qualquer tool, em ambos os mundos.

**Codex na prática:** o Codex não deve presumir acesso aos MCPs bridge do Claude.ai. A resolução correta é KB-first e arquivo-first; se um workflow exigir Notion ou outra fonte externa, o Codex usa apenas connectors/tools/MCPs explicitamente disponíveis na sessão atual. Se a fonte for obrigatória e indisponível, o runtime deve bloquear explicitamente em vez de inventar conteúdo.

**As 6 tasks AIOX/Docker de MCP (exclusivas @devops nesse escopo):**

| Task | O que faz |
|---|---|
| `*setup-mcp-docker` | Setup inicial: Docker Desktop 4.50+, gateway HTTP, presets |
| `*search-mcp` | Busca no catálogo Docker com elicitação interativa |
| `*add-mcp` | Adiciona servidor: busca → credentials → habilita → documenta → notifica restart |
| `*list-mcps` | Lista servidores e ferramentas habilitadas |
| `*remove-mcp` | Remove servidor com confirmação |
| `*mcp-workflow` | Cria Code Mode workflows JS no sandbox Docker (~98.7% economia de tokens) |

As orientações AIOX/Docker acima não governam o lifecycle Orison. Regras atuais
em `.claude/rules/` e `.codex/rules/` prevalecem quando houver instrução legada
divergente em `.aiox-core/`; a engine não é modificada.

**Candidatos legados documentados:** Asaas (`npx @codespar/mcp-asaas`, ref
`ASAAS_API_KEY`) e Cal.com (`npx @calcom/cal-mcp@latest`, ref `CAL_API_KEY`)
são apenas formas históricas conhecidas. O estado real é `unverified`. Quando
observada, a configuração dinâmica é `configured` e
`legacy_dynamic_runner`, com autenticação/operação `unverified` e
`update_candidate=true`. A migração volta primeiro para
`avaliar-connection`; package direto, binário e versão desejada não são
inferidos.

**Segurança:** o operador gerencia os valores. Configs e documentação usam
somente nomes/referências `${VAR}`. A convenção plaintext atual em
`~/.config/elpis/mcp-secrets.env` exige `chmod 600`, não equivale a vault e
nunca autoriza o agente a ler o valor. Token literal é proibido inclusive como
workaround Docker. Contrato completo em `.claude/rules/mcp-secrets.md`.

---

## 7. Mapa de Paths

Tabela consolidada. Para cada elemento: onde vive, status, e nota.

| Elemento | Path | Status | Nota |
|---|---|---|---|
| Knowledge Bases | `kb/{dominio}/` | 🟢 DEFINÍVEL | Criado do zero, padrão AgentSpec. Não existe no AIOX. |
| `_index.yaml` KB | `kb/_index.yaml` | 🟢 DEFINÍVEL | Registry + limits + confidence_scale + version + pending_domains. |
| Agentes (descoberta) | `.claude/agents/{depto}-{papel}.md` | 🟡 HÍBRIDO | Conteúdo definível; mecânica de ativação é engine. Flat apenas. |
| Agentes AIOX canônicos | `.aiox-core/development/agents/` | 🔒 INTOCÁVEL | Fonte canônica. Override via local-first. |
| Cadeia de ativação AIOX | `.claude/commands/AIOX/agents/` · `.claude/skills/AIOX/agents/` | 🔒 INTOCÁVEL | Shims e skills compiladas. |
| Tasks Orison | `tasks/{depto}/{verbo-objeto}.md` | 🟢 DEFINÍVEL | Fora da engine. Departamento é folder. Referenciadas por path completo. |
| Tasks canônicas AIOX | `.aiox-core/development/tasks/` | 🔒 INTOCÁVEL | Referenciadas por nome simples (resolução automática). |
| Workflows Orison | `workflows/{depto}/{processo}.yaml` · `workflows/x/{processo}.yaml` | 🟡 HÍBRIDO | YAML declarativo; agente conduz. Engine não executa automaticamente. |
| Workflows canônicos AIOX | `.aiox-core/development/workflows/` | 🔒 INTOCÁVEL | Hardcoded no motor. |
| DEFINE | `workflows/{depto}/define/DEFINE_{processo}.md` | 🟢 DEFINÍVEL | Par com Workflow, lado a lado em `define/`. Referenciado via `define_ref`. |
| WORKFLOW_CONTRACTS | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml` | 🟢 DEFINÍVEL | Documento constitucional de fases e handoffs. |
| Skills Orison | `.claude/skills/{nome}/SKILL.md` | 🟢 DEFINÍVEL | Spec canônica agentskills.io. Sem prefixo departamental. |
| Skills Codex nativas | `.agents/skills/{nome}/SKILL.md` | 🟢 DEFINÍVEL | Path oficial repo-scoped do Codex. `elpis-runtime` é a skill canônica do harness; `elpis-connections-runtime` é alias legado. |
| Skills espelho Codex | `.codex/skills/{nome}/SKILL.md` | 🟡 HÍBRIDO | Espelho de `.claude/skills/` para auditoria/packaging; não é o path repo-scoped nativo do Codex. |
| Skills AIOX (personas) | `.claude/skills/AIOX/agents/{id}/SKILL.md` | 🔒 INTOCÁVEL | Personas compiladas para `/AIOX:agents:*`. |
| Commands Orison | `.claude/commands/{depto}/{verbo}.md` | 🟡 HÍBRIDO | Conteúdo definível; mecânica de comando é engine. |
| Commands Codex mirror | `.codex/commands/{depto}/{verbo}.md` | 🟡 HÍBRIDO | Espelho auditável de `.claude/commands/`; não é path de discovery nativo do Codex. |
| Prompts Codex compat | `.codex/prompts/{depto}-{verbo}.md` e shims derivados | 🟡 HÍBRIDO | Slash compatível via `/prompts:{nome}` quando `CODEX_HOME=$(pwd)/.codex`. Gerados de commands, workflows e tasks. |
| Commands AIOX | `.claude/commands/AIOX/` | 🔒 INTOCÁVEL | Shims e scripts da engine. |
| Templates de workflow | `workflows/template/` (workflow + `define/`) | 🟢 DEFINÍVEL | Molde de workflow + molde de DEFINE, mesma convenção. |
| Templates Orison (agente/command) | `artefatos/templates/` | 🟢 DEFINÍVEL | Moldes de agente e command. |
| Templates canônicos AIOX | `.aiox-core/development/templates/` | 🔒 INTOCÁVEL | Extend-only. |
| Scripts (engine) | `.aiox-core/core/orchestration/` · `.aiox-core/development/scripts/` · `.aiox-core/infrastructure/scripts/` | 🔒 INTOCÁVEL | Runtime. Não se toca. |
| Hooks (código) | `.claude/hooks/*.cjs` | 🔒 INTOCÁVEL | Código engine versionado. |
| Hooks (registro) | `.claude/settings.local.json` | 🔒 INTOCÁVEL | Não versionado — precisa re-registro ao replicar. |
| Config MCP local | `~/.claude.json` (seção path `Elpis`) | 🔒 INTOCÁVEL | Não viaja com o repo. Keys via `${VAR}`. |
| Quality Gates (mecânica) | `.aiox-core/core/quality-gates/` · `.aiox-core/development/checklists/` | 🔒 INTOCÁVEL | Engine. |
| Quality Gates (critério) | Embutidos em commands e agentes Orison | 🟢 DEFINÍVEL | Critério quantificado Orison (Clarity Score, confidence threshold). |
| Artefatos | `artefatos/` (templates/, contracts/, ativos/, arquivo/) | 🟢 DEFINÍVEL | Camada de artefatos vivos do processo operacional. |
| Engine core | `.aiox-core/` (inteiro) | 🔒 INTOCÁVEL | Nunca mover, renomear ou modificar. |

---

## 8. Pontos de Contato Engine ↔ Inteligência

Como as duas camadas se tocam — a "solda":

**Boot de agente**
Quando `@agente` é invocado, o `unified-activation-pipeline.js` percorre 4 fases tiered. A fase crítica lê `agent-config-requirements.yaml` e produz o contexto. O arquivo `.md` do agente (Inteligência) é lido pelo Claude Code; a engine processa a ativação.

**Resolução de task/workflow**
O `agent-invoker.js` busca tasks por nome em `.aiox-core/development/tasks/` primeiro, depois pelo path relativo. Tasks Orison em `tasks/` são encontradas pelo path explícito declarado no agente. Workflows Orison são lidos pelo agente orquestrador diretamente do YAML — sem dependência do motor de workflow da engine.

**Consumo de MCP**
A ativação do MCP vive em `~/.claude.json` (Engine). O consumo — quais tools usar, como tratar a resposta — é documentado no corpo do agente (Inteligência). O binding via `tool-registry.yaml` conecta os dois lados.

**Runtime Codex**
Codex não executa nativamente os namespaces Claude-style `/{depto}:{verbo}`. A solda Codex tem quatro camadas:

1. `.agents/skills/elpis-runtime/` — skill nativa e canônica do harness. Resolve departamentos, agentes, tasks, workflows, commands e prompts sem duplicar a lógica dos artefatos.
2. `.codex/agents/*.toml` — subagentes Codex migrados de `.claude/agents/*.md`, usados apenas quando a sessão pede delegação/subagent explicitamente.
3. `.codex/prompts/*-agent.md` — shims de ativação direta de agentes no thread atual, gerados por `.codex/tools/convert-claude-agents.cjs` a partir de `.claude/agents/*.md`.
4. `.codex/prompts/*.md` — shims de compatibilidade invocados como `/prompts:{nome}`. O conversor `.codex/tools/convert-claude-commands.cjs` gera prompts a partir de `.claude/commands/`, `workflows/` e `tasks/` para todos os departamentos, não apenas `connections`.

Regra de arquitetura: `connections` é departamento meta-operacional, não runtime inteiro. Outros departamentos funcionam pela mesma gramática: `.claude/commands/{depto}/`, `tasks/{depto}/`, `workflows/{depto}/`, `workflows/{depto}/define/`, agentes flat `{depto}-{papel}` e prompts Codex achatados `{depto}-{verbo}`.

**Modo de uso diário no Codex**

A experiência no Codex não tenta reproduzir 1:1 a malha de slash commands do Claude Code. O ponto de entrada diário é a skill canônica:

```text
$elpis-runtime
```

ou o seletor:

```text
/skills → elpis-runtime
```

O operador chama a Elpis como harness e descreve a intenção em linguagem natural. Exemplos:

```text
$elpis-runtime criar um agente de aquisição para prospecção outbound
$elpis-runtime usar o tatico-estrategista para priorizar as iniciativas do trimestre
$elpis-runtime atualizar a KB metodologia-orison a partir da fonte Notion
$elpis-runtime conduzir o workflow connections-criar-workflow
```

O `elpis-runtime` resolve o departamento, decide se deve usar um agente ativo, um workflow, uma task, ou se precisa rotear via `connections` para criar um ativo que ainda não existe. Portanto, ele é o **entrypoint operacional da Elpis no Codex**, enquanto os artefatos continuam separados e canônicos no disco.

Os prompts `/prompts:*` existem como ponte para memória muscular de slash command e para entrada direta em pontos conhecidos:

```text
/prompts:elpisark-agent
/prompts:tatico-estrategista-agent
/prompts:connections-criar-agente
/prompts:connections-criar-kb
/prompts:tatico-estrategista
/prompts:connections-rotear-demanda-task
/prompts:connections-atualizar-kb
```

Eles exigem `CODEX_HOME=$(pwd)/.codex` e são compatibilidade, não a arquitetura principal. A distinção prática é:

- `*-agent` ativa a persona/agente no thread atual; se a demanda pedir delegação, use também o subagent nativo `.codex/agents/{agente}.toml`.
- comandos, tasks e workflows entram como prompts diretos para carregar o artefato canônico correspondente e conduzir a execução.
- quando existir tanto um command quanto um agent para o mesmo conceito, o command preserva o gesto público do operador e `*-agent` preserva a ativação direta da persona.

Se uma skill nova ou atualizada não aparecer no seletor `/skills` ou no autocomplete de `$`, iniciar uma nova conversa, reiniciar a sessão Codex, ou recarregar a extensão IDE força a redescoberta. O alias `$elpis-connections-runtime` permanece funcional, mas deve redirecionar mentalmente para `$elpis-runtime`.

**Contrato de paridade Codex**

Para o operador, o contrato confirmado é:

| Artefato fonte | Superfície Codex |
|---|---|
| `.claude/commands/{path}.md` | `.codex/commands/{path}.md` + `/prompts:{path-com-hifens}` |
| `.claude/agents/{agente}.md` | `.codex/agents/{agente}.toml` + `/prompts:{agente-lowercase}-agent` |
| `tasks/{depto}/{task}.md` | `/prompts:{depto}-{task}-task` |
| `workflows/{depto}/{workflow}.yaml` | `/prompts:{depto}-{workflow}` |

Os meta-workflows de criação incorporam este passo como gate: depois de gerar o ativo canônico (e o command Claude quando o distrito pedir), eles rodam a regeneração Codex e só concluem se o auditor passar. Em manutenção manual, rode:

```bash
node .codex/tools/convert-claude-agents.cjs
node .codex/tools/convert-claude-commands.cjs
node .codex/tools/build-agents-md.cjs
node .codex/tools/audit-codex-parity.cjs
```

O auditor é o gate de confiança da camada Codex: se ele passa, todos os comandos, agentes, tasks e workflows disponíveis no runtime Claude/Elpis têm uma superfície Codex correspondente.

**Persistência de sessão**
`.aiox/session-state.yaml` persiste o estado do workflow executor entre sessões. `.aiox/handoffs/` persiste os handoffs entre agentes. Ambos são escritos pela engine, lidos potencialmente pelo agente orquestrador (Inteligência).

**Local-first override**
Um agente Orison em `.claude/agents/{nome}.md` com `name:` idêntico ao canônico AIOX sobrescreve o canônico em runtime. A engine resolve o agente local primeiro — sem tocar `.aiox-core/`. É o ponto de solda mais limpo: a Inteligência Orison entra na engine sem modificá-la.

---

## 9. Convenção de Nomenclatura

**Princípio único:** o path do arquivo deve dizer O QUE é, de QUAL domínio, e que TIPO — sem precisar abrir.

**Departamentos (folders):** `tatico` · `aquisicao` · `projetos` · `controladoria` · `connections`

`connections` substitui o antigo `cross-cutting` — agentes e workflows que servem múltiplos departamentos.

| Artefato | Convenção | Exemplo |
|---|---|---|
| Agente | `.claude/agents/{depto}-{papel}.md` (flat) | `aquisicao-prospector.md` · `tatico-estrategista.md` |
| Domínio KB | `kb/{dominio-kebab}/` | `kb/metodologia-orison/` · `kb/backlog-notion/` |
| Concept | `{conceito-kebab}.md` (sem prefixo) | `concepts/icp-definition.md` |
| Pattern | `{padrao-kebab}.md` (sem prefixo) | `patterns/cold-outbound-sequence.md` |
| Task | `tasks/{depto}/{verbo-objeto}.md` | `tasks/connections/rotear-demanda.md` |
| Command | `.claude/commands/{depto}/{verbo}.md` → `{depto}:{verbo}` | `/connections:criar-kb` |
| Workflow intra-dept | `workflows/{depto}/{processo}.yaml` | `workflows/connections/criar-agente.yaml` |
| Workflow cross-dept | `workflows/x/{processo}.yaml` | `workflows/x/closing.yaml` |
| DEFINE | `workflows/{depto}/define/DEFINE_{processo}.md` | `workflows/connections/define/DEFINE_criar-kb.md` |

**Departamento é folder, identidade não é path.** O departamento é o **folder** que contém o arquivo — o nome do arquivo não repete o prefixo (`workflows/connections/criar-kb.yaml`, não `connections-criar-kb.yaml`). Mas o **identificador lógico** dentro do artefato mantém o prefixo: o `id:` de um workflow é `connections-criar-kb`; o `task:` no Metadata de uma task é `connections-rotear-demanda`. Path mudou na reorganização; identidade lógica não. São coisas distintas — `id`/`task` é identidade, o folder é localização.

**Decisões de design:**

- Concepts e patterns sem prefixo de domínio: o folder `kb/{dominio}/concepts/` já dá contexto. Prefixo seria redundante. Funciona porque são lidos por path (folder dá contexto), diferente de agentes que são descobertos flat (precisam do prefixo no nome). A assimetria é proposital.
- Folder `workflows/x/` para cross-dept: torna os cruzamentos críticos visíveis na árvore. Os workflows que atravessam departamentos saltam aos olhos por viverem juntos sob `x/`.
- Skills sem prefixo departamental: skills são transversais — qualquer agente carrega. Distinção intencional vs tasks e agentes.

---

## 10. Decisões Arquiteturais Registradas

Decisões firmes que não se revisitam sem motivo explícito:

| Decisão | Rationale |
|---|---|
| Engine intocável (`.aiox-core/` e paths AIOX em `.claude/`) | Paths hardcoded no runtime. Mover quebra silenciosamente. |
| Módulo único (não 4 instâncias) | Orison é organismo único. Workflows cross-dept são primeira classe. Memória compartilhada > silos. |
| Workflows declarativos agente-guiados | Motor JS do AIOX não funciona em sandbox restrito. Declarativo é mais resiliente e legível. |
| Elicitação determinística como conteúdo do prompt | Motor JS de elicitação do AIOX é CLI scaffolding, não acionável em runtime. Elicitação rica = texto no prompt. |
| MCP via `~/.claude.json` + `${VAR}` (não frontmatter) | `mcp_servers` no frontmatter é ignorado pelo runtime (provado). Ativação só via config file. Chave nunca em texto plano. |
| Hook de push inativo por escolha (08/06/2026) | Corrigir sem setar env var bloquearia todos os pushes. Operador solo; risco inexistente no fluxo atual. Revisitar com multi-agente. |
| Skills sem molde Orison | Spec canônica do agentskills.io é minimalista e suficiente. Molde seria over-engineering. |
| Command shim simples para expor agentes via `/` | Investigação confirmou que o mecanismo nativo do Claude Code é mais direto que persona-como-skill do AIOX. |
| Departamento = folder (não prefixo no nome) | Estrutura por folder é navegável e escala; o `id:`/`task:` lógico mantém o prefixo (identidade ≠ path). |
| Variante C de command (ativação-com-ponto-de-entrada) | Forma canônica para tornar um workflow ou task ponto de entrada invocável no Claude Code: ativa o agente condutor e o aponta ao alvo. Distinta das Variantes A/B (que são para agentes). |
| Versionamento universal (`version` no `_index.yaml`) | Ativo nasce v1 (base consciente). Versão = maturidade, não débito. Atualização incrementa por substituição versionada; git é o histórico. |
| Ground truth via Notion na criação (runtime legado) | Consulta dirigida por ID (nunca busca aberta) + fidelidade semântica (destila, não copia). Conteúdo ancorado na fonte real, não inventado. |
| Ciclo de vida do ativo (criar→usar→atualizar→depreciar) | Ativo não congela. Atualizar ≠ recriar: lê o estado atual antes, preserva o válido, corrige o delta. |
| Distrito (ponto de entrada vs interno) | Só vira command Claude o que é gesto de rotina do operador. Prompts Codex derivados não mudam o distrito; são compatibilidade/auditoria. |
| Codex runtime por skill geral | A skill nativa é `elpis-runtime`, departamento-agnóstica. `connections` é só o meta-departamento de criação/atualização/roteamento; outros departamentos entram pela mesma gramática de artefatos. |
| Codex slash compatibility via prompts | Codex usa `/prompts:{nome}` para shims. Claude-style `/{depto}:{verbo}` permanece sintaxe do Claude Code. `.codex/commands/` é espelho, não discovery path; `audit-codex-parity.cjs` é o gate. |
| Harness nunca sai do ambiente Orison | Regra uniforme. Cliente recebe a solução (produto), não a oficina. Elimina decisão caso a caso. |
| Licença AIOX: MIT | Uso, modificação, distribuição, comercialização — todos permitidos. Manter aviso de copyright nos arquivos AIOX distribuídos. |

---

## 11. Estado Atual & Próximas Fases

**A fase de fundação está concluída.** Os 6 moldes existem, foram validados na prática, e a maquinaria que os opera (os dois eixos) está construída. A Elpis saiu da fundação e está em **operação/expansão**.

**O que existe hoje:**

| Camada | Construído |
|---|---|
| Agentes | `elpisArk` (raiz, T3) · `tatico-estrategista` (Tático, T2) |
| KBs | `roteamento` · `metodologia-orison` (v1) · `backlog-notion` (v1) |
| Workflows | 11 em `workflows/connections/` — criação de inteligência (4), criação de Connection (1), atualização (4), roteamento (1), auditoria (1) |
| Commands | `/connections:ark` · `/connections:criar-agente` · `/connections:criar-kb` · `/connections:criar-task` · `/connections:criar-workflow` · `/connections:criar-connection` · `/tatico:estrategista` |
| Codex Runtime | Uso diário: `$elpis-runtime` ou `/skills → elpis-runtime`. Compatibilidade: `$elpis-connections-runtime` (alias) · `/prompts:*` com `CODEX_HOME=$(pwd)/.codex` · `.codex/agents/*.toml` |
| Eixos | Criação ✓ · Atualização ✓ · Roteamento ✓ |

**Próximas fronteiras:**

- **Eixo de depreciação:** o ciclo de vida do ativo (§5.2) está completo exceto pela saída formal — encerrar/arquivar um ativo que não serve mais. É a próxima peça do ciclo.
- **População de conteúdo dos departamentos:** com a maquinaria de criação pronta, os departamentos (Aquisição, Projetos, Controladoria) ganham seus agentes, KBs, tasks e workflows — via workflows de criação e fonte institucional governada; o acoplamento atual ao Notion permanece migration debt. A 2ª camada de orquestradores (elpisZeno/Wesker/Spencer/Alfred) nasce quando o volume de cada departamento justificar.
- **Conteúdo real via fonte:** expandir `metodologia-orison` para v2 quando o Notion tiver mais material (exercita o eixo de atualização em caso real).

---

## 12. Tooling de Sessão — RTK (Rust Token Killer)

Camada de **ambiente do operador**, não da engine: RTK é um proxy CLI global que comprime a saída dos comandos de shell (~60-90% em test runners, `git`, `grep`, build) antes de ela entrar no contexto do agente. Vale para Claude Code (hook `PreToolUse` global, automático) e Codex (best-effort, via `~/.codex/RTK.md`).

- Instalação e config vivem **fora do repo** (`~/.local/bin/rtk`, `~/.config/rtk/`), escopo-usuário — a Elpis não versiona nem depende do RTK; é transparente e removível (`rtk init -g --uninstall`).
- `rtk gain` mostra a economia; `rtk proxy <cmd>` roda sem compressão para debug.
- Interação com a governança: a reescrita `git push` → `rtk git push` preserva o padrão que `enforce-git-push-authority` casa, então a exclusividade de `@devops` sobre push/PR (Constitution Art. II) continua intacta.

---

*Operação/expansão — atualizado em 07/07/2026*
*Fontes: estado real do repositório (discovery) · Moldes · Ativos de Engine · Convenção de Nomenclatura · Decisões registradas · Codex Manual oficial*
