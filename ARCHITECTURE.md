# ARCHITECTURE.md — Elpis

> Mapa de topo da Elpis: o que ela é, como está organizada e onde cada peça
> vive. Este documento aponta — não duplica. O detalhe de cada ativo está no
> molde ou na fonte canônica responsável.

---

## 1. Visão Geral

A **Elpis** é o sistema operacional agêntico da Orison: o plano de lógica e
execução onde vivem agentes, KBs, tasks, workflows e commands. É um módulo
único, sem divisão departamental — a Orison é um organismo único e os ativos se
organizam por capacidade, não por departamento.

```
elpis-core (núcleo nativo) + Moldes Orison (anatomia cognitiva) + Conhecimento governado (OrisonOS) = Elpis
```

### Camada: Núcleo

**Origem:** `elpis-core` (a construir na conversão do Gate A)

**Papel:** Motor e toolchain da Orison (MAP-GA-03-G): identidade, contracts,
execução, reconciliação, audit e lifecycle

### Camada: Espelho de padrões

**Origem:** AIOX 5.4.1 (SynkraAI, MIT)

**Papel:** Fonte dos padrões extraídos para a `elpis-core`; descartado depois

### Camada: Inteligência

**Origem:** Moldes Orison (`artefatos/templates/`, `*/_template/`)

**Papel:** Anatomia de agentes, KBs, tasks, workflows e commands

### Camada: Conteúdo

**Origem:** OrisonOS

**Papel:** Domínio real — metodologia, decisões, conhecimento organizacional

**Propósito:** transformar conhecimento organizacional governado em ativos
executáveis. A Elpis é a oficina; o entregável para clientes é o produto. O
harness nunca sai do ambiente Orison.

**Estado (outubro de 2026):** base em reconstrução. Os ativos de inteligência
anteriores foram removidos; a Elpis está sendo populada sobre os moldes, pela
camada de criação (`artefatos/diretriz-de-criacao.md`,
`workflows/criar-capacidade.yaml`), a partir de outras filebases e do material
teórico do Programa Palantir. O legado é recuperável pela tag git
`base-pre-reforma`.

---

## 2. Orison Ontology — arquitetura de responsabilidades

A Orison Ontology atravessa Umbrella no sentido amplo de Data + Logic + Action +
Security / Governance. A Canonical Ontology Language vive no OrisonOS, em
`../OrisonOS/_system/ontology/ONTOLOGY_CONSTITUTION.md` e
`ONTOLOGY_LANGUAGE.md`; não duplicar o registry nesta Elpis.

OrisonOS detém organizational knowledge/control authority e é o primary semantic
/ knowledge / governed local-state plane. Elpis detém executable asset/runtime
authority e atua como agentic logic and execution plane. Isso define
responsabilidades, não filesystem rígido: Functions locais podem existir no
OrisonOS e state executivo na Elpis. Elpis não recebe autoridade institucional
sobre OrisonOS por executar lógica.

Future Bridge: **NOT IMPLEMENTED**. Action substrate: **NOT IMPLEMENTED**.
Object Model e integração ontológica da Elpis ainda não implementados. Function
não concede mutation authority; Action será o boundary governado. Separar Agent
identity de Execution Principal e Permission de Decision Authority. Toolchain
não é authority.

Direct writes de engineering explicitamente autorizados são transitórios,
sujeitos a Git, diff, validators, quality gates e ratificação humana quando
exigida; não são Ontology Actions operacionais. Dois repositórios, duas
autoridades, um vocabulário ontológico canônico.

---

## 3. Inteligência, núcleo e espelho AIOX

### Camada: **Inteligência**

**Componentes:** KBs, agentes, tasks, skills, workflows, commands, moldes

**Natureza:** Definível do zero por Nobel

### Camada: **elpis-core**

**Componentes:** Motor e toolchain nativos da Orison

**Natureza:** A construir na conversão; padrões extraídos do AIOX
(`artefatos/ativos/avaliacao-aiox.md`)

### Camada: **Espelho AIOX**

**Componentes:** `.aiox-core/` e suas projeções em `.claude/` e `.codex/`

**Natureza:** Não editar; descartado quando a `elpis-core` existir

**Por que não editar o espelho:** os paths do runtime do AIOX são hardcoded
(ex.: `process.cwd() + '/.aiox-core/development/{type}/{name}'`). Mover ou
modificar arquivos quebra o framework silenciosamente, e os agentes de
desenvolvimento ainda dependem dele até a `elpis-core` existir.

---

## 4. Fluxo Agêntico

```
KB → Agentes → Tasks → Skills → Workflows → Commands
```

### Elo: **KB**

**O que é:** Memória operacional por domínio, carregada on-demand

**Conexão com o próximo:** Agente declara `kb_domains` e consulta
`kb/_index.yaml` antes de abrir arquivos

### Elo: **Agente**

**O que é:** Executor especializado com cognição embutida

**Conexão com o próximo:** Declara `dependencies.tasks` por path e carrega
skills por matching semântico

### Elo: **Task**

**O que é:** O que fazer — passos executáveis com critérios de aceite

**Conexão com o próximo:** Tasks compõem as fases de um workflow

### Elo: **Skill**

**O que é:** Como pensar/agir — capacidade reutilizável na sessão

**Conexão com o próximo:** Qualquer agente carrega; workflows documentam em
`skill_context` (informativo)

### Elo: **Workflow**

**O que é:** Sequência declarativa de tasks com handoffs formais, conduzida por
agente

**Conexão com o próximo:** Commands disparam workflows

### Elo: **Command**

**O que é:** Interface pública estável, gerada a partir do ativo
(`/agente:{papel}`, `/wf:{processo}`, `/task:{id}`)

**Conexão com o próximo:** Gate de saída valida o output

**Ciclo de vida do ativo:** criar → usar → atualizar → depreciar. Atualizar ≠
recriar: ler o estado atual antes de consultar a fonte, corrigir só o delta e
preservar o que continua válido.

**Três gates ortogonais:** Clarity Score (entrada — problema bem definido?) ·
Pre-flight (ativação — o agente tem contexto?) · Quality Gate (saída — o output
está correto?).

---

## 5. Moldes

Todo ativo Orison nasce do preenchimento de um molde. Os moldes estão em revisão
para os modelos atuais (Opus 5.5, GPT-6 Astra): menos andaime, mais critério.

| Molde                   | Path                                                                      |
| ----------------------- | ------------------------------------------------------------------------- |
| KB                      | `kb/_template/` + `kb/_index.yaml` (registry, limits, `confidence_scale`) |
| Agente                  | `artefatos/templates/_TEMPLATE-agente.md`                                 |
| Task                    | `tasks/_template/_TEMPLATE-task.md`                                       |
| Workflow                | `workflows/template/_TEMPLATE-workflow.yaml`                              |
| DEFINE                  | `workflows/template/define/_TEMPLATE-define.md`                           |
| Command                 | `artefatos/templates/_TEMPLATE-command.md`                                |
| Contrato de workflows   | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`                             |
| Registro de integrações | `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`                          |

Qual molde usar, em que ordem e com que regras é decidido por
`artefatos/diretriz-de-criacao.md`. A camada de criação aplica a diretriz:
agente `arquiteto-de-ativos`, tasks `classificar-ativo` e `criar-*`, workflow
`criar-capacidade`. A verificação é feita por `scripts/validar-ativos.py`; os
commands são gerados por `scripts/sincronizar-commands.py`; cada capacidade fica
em `artefatos/registro-de-ativos.md`.

**Skills** não têm molde: seguem a spec agentskills.io (`name` + `description`
no frontmatter, corpo Markdown). `.claude/skills/{nome}/` são capacidades;
`.claude/skills/AIOX/agents/{id}/` são personas AIOX empacotadas, não
capacidades.

**Distinção skill vs task:** task = o que fazer (executa e termina, acoplada ao
agente via `dependencies`). Skill = como pensar/agir (persiste na sessão,
carregada por matching semântico).

---

## 6. Espelho AIOX

Avaliado em 13-10-2026 (`artefatos/ativos/avaliacao-aiox.md`): framework de
desenvolvimento de software orientado a stories. Nenhuma responsabilidade do
motor da DR-03 está implementada por inteiro, e o runtime de execução tem
semântica permissiva (sucesso simulado, gates que aprovam por default, falhas
contadas como sucesso). Nada é usado como está: o AIOX é a fonte dos padrões que
a `elpis-core` reescreve — ciclo de vida de ativos, registro e impacto, risco e
aprovação, guardas técnicas, execução declarativa, retomada, proveniência e
aprendizado de campo.

**Agentes AIOX mantidos:** `aiox-architect`, `aiox-dev`, `aiox-qa`,
`aiox-devops` — disponíveis para desenvolvimento de software até a `elpis-core`
existir. As personas `pm`, `po`, `sm`, `analyst`, `ux-design-expert`,
`data-engineer`, `aiox-master` e `squad-creator` permanecem no espelho, sem
projeção.

### Hooks

#### Hook: `enforce-git-push-authority.cjs`

**Evento:** PreToolUse:Bash — bloqueia `git push` / `gh pr` fora do @devops

**Registro atual:** Só no frontmatter dos agentes AIOX no Claude Code. Nenhum
hook registrado no Codex

**Decisão de 08-06-2026, estendida ao Codex em 12-10-2026:** a autoridade de
push opera por julgamento humano (operador único). Nenhuma sessão principal
registra o hook; o push é feito pelo operador (lazygit).

### MCP

A ativação de MCP vive na config do runtime (`~/.claude.json`, config do Codex),
com segredos só por referência `${VAR}` — convenção na seção "Segredos" do
`AGENTS.md`. O consumo é documentado no corpo do agente (seção "Integrações");
`mcp_servers` no frontmatter é ignorado pelo runtime. Tasks acessam MCP via
prefixo `mcp__*` como qualquer tool e declaram a integração em `integrations`,
com id registrado em `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`. As sete
peças de uma integração estão na diretriz de criação.

---

## 7. Mapa de Paths

### Elemento: Knowledge Bases

**Path:** `kb/{dominio}/` + `kb/_index.yaml`

**Status:** 🟢 Definível

### Elemento: Agentes Orison

**Path:** `.claude/agents/{papel}.md` (flat)

**Status:** 🟢 Definível

### Elemento: Agentes AIOX

**Path:** `.claude/agents/aiox-*.md` · `.aiox-core/development/agents/`

**Status:** 🔒 Espelho

### Elemento: Ativação AIOX

**Path:** `.claude/commands/AIOX/agents/` · `.claude/skills/AIOX/agents/`

**Status:** 🔒 Espelho

### Elemento: Tasks Orison

**Path:** `tasks/{verbo-objeto}.md`

**Status:** 🟢 Definível

### Elemento: Workflows Orison

**Path:** `workflows/{processo}.yaml`

**Status:** 🟢 Definível

### Elemento: DEFINE

**Path:** `workflows/define/{processo}.md`

**Status:** 🟢 Definível

### Elemento: Commands Orison

**Path:** `.claude/commands/{agente,wf,task}/{id}.md` (gerados por
`scripts/sincronizar-commands.py`) · `.claude/commands/{verbo}.md` (avulsos)

**Status:** 🟢 Definível

### Elemento: Scripts Orison

**Path:** `scripts/{verbo-objeto}.py` · testes em `scripts/testes/`

**Status:** 🟢 Definível

### Elemento: Skills Orison

**Path:** `.claude/skills/{nome}/SKILL.md`

**Status:** 🟢 Definível

### Elemento: Moldes

**Path:** `artefatos/templates/` · `kb/_template/` · `tasks/_template/` ·
`workflows/template/`

**Status:** 🟢 Definível

### Elemento: Contrato de workflows

**Path:** `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`

**Status:** 🟢 Definível

### Elemento: Registro de integrações

**Path:** `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`

**Status:** 🟢 Definível

### Elemento: Estado de workflows

**Path:** `workflows/.estado/{processo}.md` (fora do versionamento)

**Status:** 🟡 Runtime

### Elemento: Artefatos

**Path:** `artefatos/` (diretriz de criação, registro de ativos, templates,
contracts, ativos, arquivo)

**Status:** 🟢 Definível

### Elemento: Hooks AIOX

**Path:** `.claude/hooks/`

**Status:** 🔒 Espelho

### Elemento: Hooks (registro Claude)

**Path:** `.claude/settings.json` (versionado) · `.claude/settings.local.json`
(local)

**Status:** —

### Elemento: Projeção Codex

**Path:** `.codex/` (ver §8)

**Status:** 🟡 Derivada

### Elemento: Espelho AIOX

**Path:** `.aiox-core/`

**Status:** 🔒 Espelho

### Elemento: elpis-core

**Path:** A definir na conversão (atribuição física, DC-GA-145)

**Status:** 🟢 Definível

---

## 8. Codex

### Superfície: `AGENTS.md`

**Papel:** Instrução canônica do repositório, lida nativamente pelo Codex;
`.claude/CLAUDE.md` a importa

### Superfície: `.codex/config.toml`

**Papel:** Config de projeto, sem fixar modelo (herda a config global)

### Superfície: `.codex/agents/*.toml`

**Papel:** Subagentes gerados de `.claude/agents/*.md` por
`.codex/tools/convert-claude-agents.cjs`

### Superfície: `.codex/skills/`, `.codex/commands/`

**Papel:** Espelhos de `.claude/` para auditoria

### Superfície: Hooks

**Papel:** Nenhum registrado

### Superfície: `.codex/prompts/`

**Papel:** Shims legados `/prompts:*`; exigem `CODEX_HOME=$(pwd)/.codex`

**Commands:** o Claude Code é a interface da Elpis e os commands vivem nele; o
Codex entra por despacho do Claude (`despachar --para codex`, ver
`~/dotfiles/docs/despacho.md`). Os shims de `.codex/prompts/` são legados.

---

## 9. Convenção de Nomenclatura

**Princípio:** o path diz o que o ativo é e que tipo tem, sem precisar abri-lo.
Arquivos e identificadores em kebab-case; o `id` de um ativo é o nome do arquivo
sem extensão.

**Sem divisão departamental:** nenhum prefixo, pasta, namespace ou campo de
frontmatter por departamento. Quando a área de negócio importa, ela aparece no
conteúdo do ativo (escopo, capacidade, gatilhos), não na estrutura.

| Artefato          | Convenção                                   | Exemplo                       |
| ----------------- | ------------------------------------------- | ----------------------------- |
| Agente            | `.claude/agents/{papel}.md`                 | `prospector.md`               |
| Domínio KB        | `kb/{dominio}/`                             | `kb/metodologia/`             |
| Concept / Pattern | `concepts/{nome}.md` · `patterns/{nome}.md` | `concepts/icp.md`             |
| Task              | `tasks/{verbo-objeto}.md`                   | `tasks/qualificar-lead.md`    |
| Workflow          | `workflows/{processo}.yaml`                 | `workflows/closing.yaml`      |
| DEFINE            | `workflows/define/{processo}.md`            | `workflows/define/closing.md` |
| Command           | `.claude/commands/{agente,wf,task}/{id}.md` | `/wf:criar-capacidade`        |
| Script            | `scripts/{verbo-objeto}.py`                 | `scripts/validar-ativos.py`   |

---

## 10. Decisões Arquiteturais Registradas

### Decisão: AIOX como espelho de padrões; núcleo nativo `elpis-core` (13-10-2026)

**Rationale:** O AIOX é framework de desenvolvimento orientado a stories, sem as
responsabilidades do motor da DR-03 e com runtime permissivo; os padrões são
extraídos e reescritos, e o AIOX é descartado depois

### Decisão: Sem regras em `.claude/rules/` (13-10-2026)

**Rationale:** Regras sempre carregadas eram compensação para modelos antigos e
custavam ~5 mil tokens por sessão com instruções de desenvolvimento, uma delas
contrária à política de segredos; as convenções vivem no `AGENTS.md`

### Decisão: Módulo único, sem divisão departamental (12-10-2026)

**Rationale:** A Orison é organismo único; estrutura por departamento criava
silos e nomenclatura rígida

### Decisão: `AGENTS.md` canônico, `CLAUDE.md` importa (12-10-2026)

**Rationale:** Uma fonte de instrução para Claude Code e Codex; elimina o
gerador de espelho

### Decisão: Codex herda o modelo global (12-10-2026)

**Rationale:** Fixar modelo no projeto sobrepunha a config global e envelhecia a
cada release

### Decisão: Time AIOX reduzido a architect, dev, qa e devops (12-10-2026)

**Rationale:** Cerimônia de stories (pm/po/sm) é custo alto para operador único

### Decisão: Workflows declarativos agente-guiados

**Rationale:** O motor JS do AIOX não roda em sandbox restrito; declarativo é
mais resiliente e legível

### Decisão: Elicitação como conteúdo do prompt

**Rationale:** O motor JS de elicitação do AIOX é scaffolding de CLI, não
acionável em runtime

### Decisão: MCP via config + `${VAR}`; segredos no Bitwarden via `secret-run`

**Rationale:** `mcp_servers` no frontmatter é ignorado; valor de segredo nunca
em texto

### Decisão: Ground truth por referência, destilado

**Rationale:** O ativo referencia a fonte (OrisonOS ou sistema de origem) e
destila; nunca copia verbatim

### Decisão: Hook de push fora das sessões principais (08-06-2026; Codex em 12-10-2026)

**Rationale:** Operador único; registrá-lo bloquearia todo push sem
`AIOX_ACTIVE_AGENT=devops`

### Decisão: SYNAPSE AIOX removido, padrão extraído (12-10-2026)

**Rationale:** Injetaria a constituição AIOX de desenvolvimento a cada prompt; o
valor está na injeção condicional por gatilho
(`artefatos/ativos/padrao-synapse.md`)

### Decisão: Skills sem molde

**Rationale:** A spec agentskills.io é suficiente

### Decisão: Commands gerados por tipo de ativo (19-10-2026)

**Rationale:** Validado na Bluesmart (18-10-2026 e 19-10-2026).
`/agente:{papel}` e `/wf:{processo}` sempre; `/task:{id}` só para task com
`command: true`, gesto de rotina do operador. O namespace por tipo protege o
menu sem esconder os pontos de entrada; o command de agente sem pedido lista o
que ele sabe fazer. Substitui a decisão anterior de command só para gesto de
rotina

### Decisão: Diretriz e camada de criação promovidas da Bluesmart (19-10-2026)

**Rationale:** A escada task → workflow, o agente como dono, a ordem de criação
e a validação por script foram construídas e usadas num cliente real, com
revisão adversarial do Codex. A promoção retirou Meta Ads, espelho Trello e
paths do cliente, e acolheu o parecer do Codex de 19-10-2026 (validação do
conjunto no fechamento, gates obrigatórios, proveniência por unidade)

### Decisão: Datas em DD-MM-AAAA no texto (19-10-2026)

**Rationale:** Padrão adotado na Bluesmart a pedido do Nobel. Nome de arquivo e
campo de máquina ficam em AAAA-MM-DD, que ordena

### Decisão: Versionamento por substituição

**Rationale:** Ativo nasce v1; atualização ocupa o mesmo path; git é o histórico

### Decisão: Harness nunca sai do ambiente Orison

**Rationale:** Cliente recebe a solução, não a oficina

---

## 11. Estado Atual & Próximas Fases

| Camada                                 | Estado                                                       |
| -------------------------------------- | ------------------------------------------------------------ |
| Núcleo                                 | `elpis-core` a construir; AIOX 5.4.1 como espelho de padrões |
| Agentes                                | 4 AIOX de desenvolvimento e `arquiteto-de-ativos`            |
| Camada de criação                      | Pronta: diretriz, `criar-*`, `criar-capacidade`, validador   |
| KBs, tasks, workflows, commands Orison | Só os da camada de criação — população pendente              |
| Moldes                                 | Atualizados em 19-10-2026; contratos do Gate A pendentes     |

**Próximas fases:**

1. População da Elpis a partir de outras filebases, por `/wf:criar-capacidade`.
2. Conversão do Gate A (`~/Palantir/conversao-umbrella.md`): moldes v3 com os
   contratos (Function/Action, authority envelope), KBs, agentes, tasks,
   workflows e DEFINEs.
3. Construção da `elpis-core` com os padrões extraídos do AIOX.
4. Descarte do AIOX quando a `elpis-core` cobrir o que os agentes de
   desenvolvimento usam.

---

## 12. RTK (Rust Token Killer)

Ambiente do operador, não engine: proxy CLI global que comprime a saída de
comandos de shell (~60-90%) antes de entrar no contexto. No Claude Code, hook
`PreToolUse` global e automático; no Codex, best-effort com prefixo `rtk`.
Instalação e config fora do repo. `rtk gain` mostra a economia;
`rtk proxy <cmd>` roda sem compressão. A reescrita `git push` → `rtk git push`
preserva o padrão que `enforce-git-push-authority` casa.

---

_Reconstrução — atualizado em 19-10-2026_
