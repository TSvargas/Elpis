# ARCHITECTURE.md — Elpis

> Mapa de topo da Elpis: o que ela é, como está organizada e onde cada peça vive. Este documento aponta — não duplica. O detalhe de cada ativo está no molde ou na fonte canônica responsável.

---

## 1. Visão Geral

A **Elpis** é o sistema operacional agêntico da Orison: o plano de lógica e execução onde vivem agentes, KBs, tasks, workflows e commands. É um módulo único, sem divisão departamental — a Orison é um organismo único e os ativos se organizam por capacidade, não por departamento.

```
AIOX (engine) + Moldes Orison (anatomia cognitiva) + Conhecimento governado (OrisonOS) = Elpis
```

| Camada | Origem | Papel |
|---|---|---|
| Engine | AIOX 5.4.1 (SynkraAI, MIT) | Ativação de agentes, time de desenvolvimento, hooks, constituição |
| Inteligência | Moldes Orison (`artefatos/templates/`, `*/_template/`) | Anatomia de agentes, KBs, tasks, workflows e commands |
| Conteúdo | OrisonOS | Domínio real — metodologia, decisões, conhecimento organizacional |

**Propósito:** transformar conhecimento organizacional governado em ativos executáveis. A Elpis é a oficina; o entregável para clientes é o produto. O harness nunca sai do ambiente Orison.

**Estado (2026-10):** base em reconstrução. Os ativos de inteligência anteriores foram removidos e serão refeitos sobre os moldes, a partir do material teórico do Programa Palantir. O legado é recuperável pela tag git `base-pre-reforma`.

---

## 2. Orison Ontology — arquitetura de responsabilidades

A Orison Ontology atravessa Umbrella no sentido amplo de Data + Logic + Action + Security / Governance. A Canonical Ontology Language vive no OrisonOS, em `../OrisonOS/_system/ontology/ONTOLOGY_CONSTITUTION.md` e `ONTOLOGY_LANGUAGE.md`; não duplicar o registry nesta Elpis.

OrisonOS detém organizational knowledge/control authority e é o primary semantic / knowledge / governed local-state plane. Elpis detém executable asset/runtime authority e atua como agentic logic and execution plane. Isso define responsabilidades, não filesystem rígido: Functions locais podem existir no OrisonOS e state executivo na Elpis. Elpis não recebe autoridade institucional sobre OrisonOS por executar lógica.

Future Bridge: **NOT IMPLEMENTED**. Action substrate: **NOT IMPLEMENTED**. Object Model e integração ontológica da Elpis ainda não implementados. Function não concede mutation authority; Action será o boundary governado. Separar Agent identity de Execution Principal e Permission de Decision Authority. Toolchain não é authority.

Direct writes de engineering explicitamente autorizados são transitórios, sujeitos a Git, diff, validators, quality gates e ratificação humana quando exigida; não são Ontology Actions operacionais. Dois repositórios, duas autoridades, um vocabulário ontológico canônico.

---

## 3. Inteligência vs Engine

| Camada | Componentes | Natureza |
|---|---|---|
| **Inteligência** | KBs, agentes, tasks, skills, workflows, commands, moldes | Definível do zero por Nobel |
| **Engine** | `.aiox-core/` e suas projeções em `.claude/` e `.codex/` | Intocável — entregue como o AIOX distribui |

**Por que a engine não se abre:** os paths do runtime são hardcoded (ex.: `process.cwd() + '/.aiox-core/development/{type}/{name}'`). Mover, renomear ou modificar arquivos da engine quebra o framework silenciosamente.

**Regra de Ouro:** `.aiox-core/`, `.claude/commands/AIOX/`, `.claude/skills/AIOX/`, `.claude/hooks/` e `.claude/rules/` (com espelhos em `.codex/`) são Engine — exceto `.claude/rules/mcp-secrets.md`, convenção Orison — obedece, não mexe. `kb/`, `tasks/`, `workflows/`, `artefatos/` e o conteúdo dos agentes Orison em `.claude/agents/` são Inteligência.

**Local-first override:** um agente em `.claude/agents/` com `name:` idêntico ao canônico AIOX sobrescreve a versão da engine sem tocá-la.

**Upgrade da engine:** sincronizar `.aiox-core/` a partir de uma release AIOX limpa, preservando `core-config.yaml`, e conferir contra `install-manifest.yaml`. As projeções AIOX sem customização Orison são atualizadas a partir da mesma release.

---

## 4. Fluxo Agêntico

```
KB → Agentes → Tasks → Skills → Workflows → Commands
```

| Elo | O que é | Conexão com o próximo |
|---|---|---|
| **KB** | Memória operacional por domínio, carregada on-demand | Agente declara `kb_domains` e consulta `kb/_index.yaml` antes de abrir arquivos |
| **Agente** | Executor especializado com cognição embutida | Declara `dependencies.tasks` por path e carrega skills por matching semântico |
| **Task** | O que fazer — passos executáveis com critérios de aceite | Tasks compõem as fases de um workflow |
| **Skill** | Como pensar/agir — capacidade reutilizável na sessão | Qualquer agente carrega; workflows documentam em `skill_context` (informativo) |
| **Workflow** | Sequência declarativa de tasks com handoffs formais, conduzida por agente | Commands disparam workflows |
| **Command** | Interface pública estável (`/verbo`) | Gate de saída valida o output |

**Ciclo de vida do ativo:** criar → usar → atualizar → depreciar. Atualizar ≠ recriar: ler o estado atual antes de consultar a fonte, corrigir só o delta e preservar o que continua válido.

**Três gates ortogonais:** Clarity Score (entrada — problema bem definido?) · Pre-flight (ativação — o agente tem contexto?) · Quality Gate (saída — o output está correto?).

---

## 5. Moldes

Todo ativo Orison nasce do preenchimento de um molde. Os moldes estão em revisão para os modelos atuais (Opus 5.5, GPT-6 Astra): menos andaime, mais critério.

| Molde | Path |
|---|---|
| KB | `kb/_template/` + `kb/_index.yaml` (registry, limits, `confidence_scale`) |
| Agente | `artefatos/templates/_TEMPLATE-agente.md` |
| Task | `tasks/_template/_TEMPLATE-task.md` |
| Workflow | `workflows/template/_TEMPLATE-workflow.yaml` |
| DEFINE | `workflows/template/define/_TEMPLATE-define.md` |
| Command | `artefatos/templates/_TEMPLATE-command.md` |
| Contrato de workflows | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml` |

**Skills** não têm molde: seguem a spec agentskills.io (`name` + `description` no frontmatter, corpo Markdown). `.claude/skills/{nome}/` são capacidades; `.claude/skills/AIOX/agents/{id}/` são personas AIOX empacotadas, não capacidades.

**Distinção skill vs task:** task = o que fazer (executa e termina, acoplada ao agente via `dependencies`). Skill = como pensar/agir (persiste na sessão, carregada por matching semântico).

---

## 6. Engine em uso

O AIOX entrega muito mais do que a Elpis usa. O que de fato participa da operação:

| Peça | Uso |
|---|---|
| `development/agents`, `tasks`, `templates`, `checklists`, `workflows` | Material dos agentes AIOX mantidos |
| `product/templates` e `checklists` | PRD, arquitetura, story, checklists de release |
| `constitution.md` | Princípios dos agentes AIOX (Art. II: push/PR exclusivos do @devops) |
| `core/synapse` | Motor de injeção de contexto por prompt — sem projeção na Elpis; o padrão extraído está em `artefatos/ativos/padrao-synapse.md` |
| `core/permissions` | Guards de path, prompt e ssrf (disponíveis, não ligados) |

O restante (CLI, instalador, sync de IDE, diagnóstico, monitor, workflow-intelligence) é maquinaria do próprio AIOX e não participa da sessão. Avaliação detalhada pendente.

**Agentes AIOX mantidos:** `aiox-architect`, `aiox-dev`, `aiox-qa`, `aiox-devops` — o time de desenvolvimento de software. As personas `pm`, `po`, `sm`, `analyst`, `ux-design-expert`, `data-engineer`, `aiox-master` e `squad-creator` permanecem na engine, sem projeção.

### Hooks

| Hook | Evento | Registro atual |
|---|---|---|
| `enforce-git-push-authority.cjs` | PreToolUse:Bash — bloqueia `git push` / `gh pr` fora do @devops | Só no frontmatter dos agentes AIOX no Claude Code. Nenhum hook registrado no Codex |

**Decisão de 08/06/2026, estendida ao Codex em 12/10/2026:** a autoridade de push opera por julgamento humano (operador único). Nenhuma sessão principal registra o hook; o push é feito pelo operador (lazygit).

### MCP

A ativação de MCP vive na config do runtime (`~/.claude.json`, config do Codex), com segredos só por referência `${VAR}` — convenção em `.claude/rules/mcp-secrets.md`. O consumo é documentado no corpo do agente (seção "Ferramentas MCP"); `mcp_servers` no frontmatter é ignorado pelo runtime. Tasks acessam MCP via prefixo `mcp__*` como qualquer tool.

---

## 7. Mapa de Paths

| Elemento | Path | Status |
|---|---|---|
| Knowledge Bases | `kb/{dominio}/` + `kb/_index.yaml` | 🟢 Definível |
| Agentes Orison | `.claude/agents/{papel}.md` (flat) | 🟢 Definível |
| Agentes AIOX | `.claude/agents/aiox-*.md` · `.aiox-core/development/agents/` | 🔒 Engine |
| Ativação AIOX | `.claude/commands/AIOX/agents/` · `.claude/skills/AIOX/agents/` | 🔒 Engine |
| Tasks Orison | `tasks/{verbo-objeto}.md` | 🟢 Definível |
| Workflows Orison | `workflows/{processo}.yaml` | 🟢 Definível |
| DEFINE | `workflows/define/{processo}.md` | 🟢 Definível |
| Commands Orison | `.claude/commands/{verbo}.md` | 🟢 Definível |
| Skills Orison | `.claude/skills/{nome}/SKILL.md` | 🟢 Definível |
| Moldes | `artefatos/templates/` · `kb/_template/` · `tasks/_template/` · `workflows/template/` | 🟢 Definível |
| Contrato de workflows | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml` | 🟢 Definível |
| Artefatos | `artefatos/` (templates, contracts, ativos, arquivo) | 🟢 Definível |
| Hooks e regras AIOX | `.claude/hooks/` · `.claude/rules/` (exceto `mcp-secrets.md`) | 🔒 Engine |
| Hooks (registro Claude) | `.claude/settings.json` (versionado) · `.claude/settings.local.json` (local) | — |
| Projeção Codex | `.codex/` (ver §8) | 🟡 Derivada |
| Engine | `.aiox-core/` | 🔒 Engine |

---

## 8. Codex

| Superfície | Papel |
|---|---|
| `AGENTS.md` | Instrução canônica do repositório, lida nativamente pelo Codex; `.claude/CLAUDE.md` a importa |
| `.codex/config.toml` | Config de projeto, sem fixar modelo (herda a config global) |
| `.codex/agents/*.toml` | Subagentes gerados de `.claude/agents/*.md` por `.codex/tools/convert-claude-agents.cjs` |
| `.codex/rules/`, `.codex/skills/`, `.codex/commands/` | Espelhos de `.claude/` para auditoria |
| Hooks | Nenhum registrado |
| `.codex/prompts/` | Shims legados `/prompts:*`; exigem `CODEX_HOME=$(pwd)/.codex` |

**Pendente:** invocar commands no Codex com `/command`, como no Claude Code. A solução substitui os shims de `.codex/prompts/` e os conversores de commands.

---

## 9. Convenção de Nomenclatura

**Princípio:** o path diz o que o ativo é e que tipo tem, sem precisar abri-lo. Arquivos e identificadores em kebab-case; o `id` de um ativo é o nome do arquivo sem extensão.

**Sem divisão departamental:** nenhum prefixo, pasta, namespace ou campo de frontmatter por departamento. Quando a área de negócio importa, ela aparece no conteúdo do ativo (escopo, capacidade, gatilhos), não na estrutura.

| Artefato | Convenção | Exemplo |
|---|---|---|
| Agente | `.claude/agents/{papel}.md` | `prospector.md` |
| Domínio KB | `kb/{dominio}/` | `kb/metodologia/` |
| Concept / Pattern | `concepts/{nome}.md` · `patterns/{nome}.md` | `concepts/icp.md` |
| Task | `tasks/{verbo-objeto}.md` | `tasks/qualificar-lead.md` |
| Workflow | `workflows/{processo}.yaml` | `workflows/closing.yaml` |
| DEFINE | `workflows/define/{processo}.md` | `workflows/define/closing.md` |
| Command | `.claude/commands/{verbo}.md` → `/{verbo}` | `/criar-agente` |

---

## 10. Decisões Arquiteturais Registradas

| Decisão | Rationale |
|---|---|
| Engine intocável | Paths hardcoded no runtime; mover quebra silenciosamente |
| Módulo único, sem divisão departamental (12/10/2026) | A Orison é organismo único; estrutura por departamento criava silos e nomenclatura rígida |
| `AGENTS.md` canônico, `CLAUDE.md` importa (12/10/2026) | Uma fonte de instrução para Claude Code e Codex; elimina o gerador de espelho |
| Codex herda o modelo global (12/10/2026) | Fixar modelo no projeto sobrepunha a config global e envelhecia a cada release |
| Upgrade da engine por sync de release (12/10/2026) | Engine sem customização; o manifest prova integridade |
| Time AIOX reduzido a architect, dev, qa e devops (12/10/2026) | Cerimônia de stories (pm/po/sm) é custo alto para operador único |
| Workflows declarativos agente-guiados | O motor JS do AIOX não roda em sandbox restrito; declarativo é mais resiliente e legível |
| Elicitação como conteúdo do prompt | O motor JS de elicitação do AIOX é scaffolding de CLI, não acionável em runtime |
| MCP via config + `${VAR}`; segredos no Bitwarden via `secret-run` | `mcp_servers` no frontmatter é ignorado; valor de segredo nunca em texto |
| Ground truth por referência, destilado | O ativo referencia a fonte (OrisonOS ou sistema de origem) e destila; nunca copia verbatim |
| Hook de push fora das sessões principais (08/06/2026; Codex em 12/10/2026) | Operador único; registrá-lo bloquearia todo push sem `AIOX_ACTIVE_AGENT=devops` |
| SYNAPSE AIOX removido, padrão extraído (12/10/2026) | Injetaria a constituição AIOX de desenvolvimento a cada prompt; o valor está na injeção condicional por gatilho (`artefatos/ativos/padrao-synapse.md`) |
| Skills sem molde | A spec agentskills.io é suficiente |
| Só vira `/command` o gesto de rotina do operador | Protege o namespace público; ativos internos são conduzidos por agentes |
| Versionamento por substituição | Ativo nasce v1; atualização ocupa o mesmo path; git é o histórico |
| Harness nunca sai do ambiente Orison | Cliente recebe a solução, não a oficina |

---

## 11. Estado Atual & Próximas Fases

| Camada | Estado |
|---|---|
| Engine | AIOX 5.4.1, íntegra contra o manifest |
| Agentes | Somente os 4 AIOX de desenvolvimento |
| KBs, tasks, workflows, commands Orison | Nenhum — reconstrução pendente |
| Moldes | Existentes; em revisão |

**Próximas fases:**

1. Revisão dos moldes para Opus 5.5 e GPT-6 Astra.
2. Commands no Codex com `/command`.
3. Avaliação da maquinaria AIOX não usada.
4. Repopulação de agentes, KBs, tasks e workflows a partir do material Palantir, incluindo a maquinaria de criação e atualização de ativos.

---

## 12. RTK (Rust Token Killer)

Ambiente do operador, não engine: proxy CLI global que comprime a saída de comandos de shell (~60-90%) antes de entrar no contexto. No Claude Code, hook `PreToolUse` global e automático; no Codex, best-effort com prefixo `rtk`. Instalação e config fora do repo. `rtk gain` mostra a economia; `rtk proxy <cmd>` roda sem compressão. A reescrita `git push` → `rtk git push` preserva o padrão que `enforce-git-push-authority` casa.

---

*Reconstrução — atualizado em 12/10/2026*
