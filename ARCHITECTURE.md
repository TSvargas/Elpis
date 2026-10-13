# ARCHITECTURE.md — Elpis

> Mapa de topo da Elpis: o que ela é, como está organizada e onde cada peça vive. Este documento aponta — não duplica. O detalhe de cada ativo está no molde ou na fonte canônica responsável.

---

## 1. Visão Geral

A **Elpis** é o sistema operacional agêntico da Orison: o plano de lógica e execução onde vivem agentes, KBs, tasks, workflows e commands. É um módulo único, sem divisão departamental — a Orison é um organismo único e os ativos se organizam por capacidade, não por departamento.

```
elpis-core (núcleo nativo) + Moldes Orison (anatomia cognitiva) + Conhecimento governado (OrisonOS) = Elpis
```

| Camada | Origem | Papel |
|---|---|---|
| Núcleo | `elpis-core` (a construir na conversão do Gate A) | Motor e toolchain da Orison (MAP-GA-03-G): identidade, contracts, execução, reconciliação, audit e lifecycle |
| Espelho de padrões | AIOX 5.4.1 (SynkraAI, MIT) | Fonte dos padrões extraídos para a `elpis-core`; descartado depois |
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

## 3. Inteligência, núcleo e espelho AIOX

| Camada | Componentes | Natureza |
|---|---|---|
| **Inteligência** | KBs, agentes, tasks, skills, workflows, commands, moldes | Definível do zero por Nobel |
| **elpis-core** | Motor e toolchain nativos da Orison | A construir na conversão; padrões extraídos do AIOX (`artefatos/ativos/avaliacao-aiox.md`) |
| **Espelho AIOX** | `.aiox-core/` e suas projeções em `.claude/` e `.codex/` | Não editar; descartado quando a `elpis-core` existir |

**Por que não editar o espelho:** os paths do runtime do AIOX são hardcoded (ex.: `process.cwd() + '/.aiox-core/development/{type}/{name}'`). Mover ou modificar arquivos quebra o framework silenciosamente, e os agentes de desenvolvimento ainda dependem dele até a `elpis-core` existir.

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

## 6. Espelho AIOX

Avaliado em 13/10/2026 (`artefatos/ativos/avaliacao-aiox.md`): framework de desenvolvimento de software orientado a stories. Nenhuma responsabilidade do motor da DR-03 está implementada por inteiro, e o runtime de execução tem semântica permissiva (sucesso simulado, gates que aprovam por default, falhas contadas como sucesso). Nada é usado como está: o AIOX é a fonte dos padrões que a `elpis-core` reescreve — ciclo de vida de ativos, registro e impacto, risco e aprovação, guardas técnicas, execução declarativa, retomada, proveniência e aprendizado de campo.

**Agentes AIOX mantidos:** `aiox-architect`, `aiox-dev`, `aiox-qa`, `aiox-devops` — disponíveis para desenvolvimento de software até a `elpis-core` existir. As personas `pm`, `po`, `sm`, `analyst`, `ux-design-expert`, `data-engineer`, `aiox-master` e `squad-creator` permanecem no espelho, sem projeção.

### Hooks

| Hook | Evento | Registro atual |
|---|---|---|
| `enforce-git-push-authority.cjs` | PreToolUse:Bash — bloqueia `git push` / `gh pr` fora do @devops | Só no frontmatter dos agentes AIOX no Claude Code. Nenhum hook registrado no Codex |

**Decisão de 08/06/2026, estendida ao Codex em 12/10/2026:** a autoridade de push opera por julgamento humano (operador único). Nenhuma sessão principal registra o hook; o push é feito pelo operador (lazygit).

### MCP

A ativação de MCP vive na config do runtime (`~/.claude.json`, config do Codex), com segredos só por referência `${VAR}` — convenção na seção "Segredos" do `AGENTS.md`. O consumo é documentado no corpo do agente (seção "Ferramentas MCP"); `mcp_servers` no frontmatter é ignorado pelo runtime. Tasks acessam MCP via prefixo `mcp__*` como qualquer tool.

---

## 7. Mapa de Paths

| Elemento | Path | Status |
|---|---|---|
| Knowledge Bases | `kb/{dominio}/` + `kb/_index.yaml` | 🟢 Definível |
| Agentes Orison | `.claude/agents/{papel}.md` (flat) | 🟢 Definível |
| Agentes AIOX | `.claude/agents/aiox-*.md` · `.aiox-core/development/agents/` | 🔒 Espelho |
| Ativação AIOX | `.claude/commands/AIOX/agents/` · `.claude/skills/AIOX/agents/` | 🔒 Espelho |
| Tasks Orison | `tasks/{verbo-objeto}.md` | 🟢 Definível |
| Workflows Orison | `workflows/{processo}.yaml` | 🟢 Definível |
| DEFINE | `workflows/define/{processo}.md` | 🟢 Definível |
| Commands Orison | `.claude/commands/{verbo}.md` | 🟢 Definível |
| Skills Orison | `.claude/skills/{nome}/SKILL.md` | 🟢 Definível |
| Moldes | `artefatos/templates/` · `kb/_template/` · `tasks/_template/` · `workflows/template/` | 🟢 Definível |
| Contrato de workflows | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml` | 🟢 Definível |
| Artefatos | `artefatos/` (templates, contracts, ativos, arquivo) | 🟢 Definível |
| Hooks AIOX | `.claude/hooks/` | 🔒 Espelho |
| Hooks (registro Claude) | `.claude/settings.json` (versionado) · `.claude/settings.local.json` (local) | — |
| Projeção Codex | `.codex/` (ver §8) | 🟡 Derivada |
| Espelho AIOX | `.aiox-core/` | 🔒 Espelho |
| elpis-core | A definir na conversão (atribuição física, DC-GA-145) | 🟢 Definível |

---

## 8. Codex

| Superfície | Papel |
|---|---|
| `AGENTS.md` | Instrução canônica do repositório, lida nativamente pelo Codex; `.claude/CLAUDE.md` a importa |
| `.codex/config.toml` | Config de projeto, sem fixar modelo (herda a config global) |
| `.codex/agents/*.toml` | Subagentes gerados de `.claude/agents/*.md` por `.codex/tools/convert-claude-agents.cjs` |
| `.codex/skills/`, `.codex/commands/` | Espelhos de `.claude/` para auditoria |
| Hooks | Nenhum registrado |
| `.codex/prompts/` | Shims legados `/prompts:*`; exigem `CODEX_HOME=$(pwd)/.codex` |

**Commands:** o Claude Code é a interface da Elpis e os commands vivem nele; o Codex entra por despacho do Claude (`despachar --para codex`, ver `~/dotfiles/docs/despacho.md`). Os shims de `.codex/prompts/` são legados.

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
| AIOX como espelho de padrões; núcleo nativo `elpis-core` (13/10/2026) | O AIOX é framework de desenvolvimento orientado a stories, sem as responsabilidades do motor da DR-03 e com runtime permissivo; os padrões são extraídos e reescritos, e o AIOX é descartado depois |
| Sem regras em `.claude/rules/` (13/10/2026) | Regras sempre carregadas eram compensação para modelos antigos e custavam ~5 mil tokens por sessão com instruções de desenvolvimento, uma delas contrária à política de segredos; as convenções vivem no `AGENTS.md` |
| Módulo único, sem divisão departamental (12/10/2026) | A Orison é organismo único; estrutura por departamento criava silos e nomenclatura rígida |
| `AGENTS.md` canônico, `CLAUDE.md` importa (12/10/2026) | Uma fonte de instrução para Claude Code e Codex; elimina o gerador de espelho |
| Codex herda o modelo global (12/10/2026) | Fixar modelo no projeto sobrepunha a config global e envelhecia a cada release |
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
| Núcleo | `elpis-core` a construir; AIOX 5.4.1 como espelho de padrões |
| Agentes | Somente os 4 AIOX de desenvolvimento |
| KBs, tasks, workflows, commands Orison | Nenhum — reconstrução pendente |
| Moldes | Existentes; em revisão |

**Próximas fases:**

1. Conversão do Gate A (`~/Palantir/plano-conversao-umbrella.md`): moldes v3, meta-workflows, KBs, agentes, tasks, workflows e DEFINEs.
2. Construção da `elpis-core` com os padrões extraídos do AIOX.
3. Descarte do AIOX quando a `elpis-core` cobrir o que os agentes de desenvolvimento usam.

---

## 12. RTK (Rust Token Killer)

Ambiente do operador, não engine: proxy CLI global que comprime a saída de comandos de shell (~60-90%) antes de entrar no contexto. No Claude Code, hook `PreToolUse` global e automático; no Codex, best-effort com prefixo `rtk`. Instalação e config fora do repo. `rtk gain` mostra a economia; `rtk proxy <cmd>` roda sem compressão. A reescrita `git push` → `rtk git push` preserva o padrão que `enforce-git-push-authority` casa.

---

*Reconstrução — atualizado em 13/10/2026*
