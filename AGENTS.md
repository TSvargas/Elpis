<!--
  Generated from .claude/CLAUDE.md for Codex.
  Canonical Claude runtime files stay in .claude/. Codex-native project
  configuration and Elpis skill mirrors live in .codex/,
  and this root AGENTS.md is the file Codex auto-loads for repository guidance.
-->
# Elpis - Instrucoes Operacionais para Codex

A Elpis é o sistema operacional agêntico da Orison. Módulo único AIOX customizado no repository root desta working copy — não quatro instâncias separadas, um único módulo onde o departamento é dimensão de organização.

**Para a arquitetura completa:** leia `ARCHITECTURE.md` na raiz. Este arquivo comanda comportamento de sessão — não descreve.

---

## Orison Ontology — Umbrella responsibility architecture

A Orison Ontology atravessa Umbrella no sentido amplo de Data + Logic + Action + Security / Governance. Canonical Ontology Language vive no OrisonOS, em `../OrisonOS/_system/ontology/ONTOLOGY_CONSTITUTION.md` e `ONTOLOGY_LANGUAGE.md`; não duplicar o registry nesta Elpis.

OrisonOS detém organizational knowledge/control authority e é o primary semantic / knowledge / governed local-state plane. Elpis detém executable asset/runtime authority e atua como agentic logic and execution plane. Isso define responsabilidades, não filesystem rígido: Functions locais podem existir no OrisonOS e state executivo na Elpis. Elpis não recebe autoridade institucional sobre OrisonOS por executar lógica.

Notion não é organizational SSOT da arquitetura futura. Assets de runtime ainda acoplados ao Notion são migration debt existente; este rebase documental não os migra, reescreve ou torna integrados ao OrisonOS. Conteúdo legado continua vinculado à fonte de origem até ratificação específica.

Future Bridge: **NOT IMPLEMENTED**. Action substrate: **NOT IMPLEMENTED**. Object Model e integração ontológica da Elpis ainda não implementados. Function não concede mutation authority; Action será o boundary governado. Separar Agent identity de Execution Principal e Permission de Decision Authority. Toolchain não é authority.

Direct writes de engineering explicitamente autorizados continuam transitórios, sujeitos a Git, diff, validators, quality gates e ratificação humana quando exigida; não são Ontology Actions operacionais. Dois repositórios, duas autoridades, um vocabulário ontológico canônico.

## Regra de Ouro — Fronteiras de Engine

```
🔒 INTOCÁVEL — Engine AIOX
   .aiox-core/
   .claude/commands/AIOX/ (engine primaria Claude; espelho em .codex/commands/AIOX/)
   .claude/skills/AIOX/ (engine primaria Claude; espelho em .codex/skills/AIOX/)
   .codex/hooks/ (espelho de .claude/hooks/)

🟢 DEFINÍVEL — Inteligência Orison
   kb/          tasks/       workflows/
   artefatos/   .claude/agents/{conteudo}   .codex/agents/{conteudo}
   .claude/commands/{depto}/   .codex/commands/{depto}/
   .codex/skills/{nome}/
```

Paths da engine são hardcoded no runtime. Mover ou renomear qualquer coisa em `.aiox-core/` quebra o framework silenciosamente — sem erro explícito. Em caso de dúvida sobre um path, consultar a tabela "Mapa de Paths" no `ARCHITECTURE.md`.

---

## Fluxo Agêntico — Onde Cada Artefato Vive

| Artefato | Path | Observação |
|---|---|---|
| Knowledge Base | `kb/{dominio}/` | On-demand. `kb/_index.yaml` é o registry. |
| Agentes | `.claude/agents/{depto}-{papel}.md` e `.codex/agents/{depto}-{papel}.toml` | Flat apenas — subpastas não escaneadas. |
| Tasks | `tasks/{depto}/{verbo-objeto}.md` | Path completo em `dependencies.tasks`. Departamento é folder. |
| Skills | `.codex/skills/{nome}/SKILL.md` | Espelho/auditoria das skills Claude. Sem prefixo departamental. |
| Codex Skills nativas | `.agents/skills/{nome}/SKILL.md` | Path oficial repo-scoped do Codex; `elpis-runtime` e a skill canônica do harness. |
| Workflows | `workflows/{depto}/{processo}.yaml` ou `workflows/x/{processo}.yaml` | Declarativos, agente-guiados. Departamento é folder. |
| DEFINE | `workflows/{depto}/define/DEFINE_{processo}.md` | Par com workflow, lado a lado em `define/`. Referenciado via `define_ref`. |
| Commands | `.codex/commands/{depto}/{verbo}.md` (espelho) e `.codex/prompts/{depto}-{verbo}.md` (compatibilidade CODEX_HOME) | No Codex, `.codex/commands/` e um espelho; prompts achatados em `.codex/prompts/` funcionam apenas quando `CODEX_HOME=$(pwd)/.codex`. |
| Contratos | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml` | Documento constitucional de fases e handoffs. |
| Moldes | `artefatos/templates/` · `kb/_template/` · `tasks/_template/` · `workflows/template/` | Templates de construção — não artefatos ativos. |

---

## Convenção de Nomenclatura

**Departamentos:** `tatico` · `aquisicao` · `projetos` · `controladoria` · `connections`

`connections` = agentes e workflows que servem múltiplos departamentos (substitui `cross-cutting`).

| Artefato | Padrão | Exemplo |
|---|---|---|
| Agente operacional | `{depto}-{papel}.md` | `aquisicao-prospector.md` · `tatico-estrategista.md` |
| Agente orquestrador | `elpis{Nome}.md` (classe à parte) | `elpisArk.md` |
| Task | `tasks/{depto}/{verbo-objeto}.md` | `tasks/connections/rotear-demanda.md` |
| Command | namespace `{depto}:{verbo}` | `/connections:criar-kb` |
| Workflow intra-dept | `workflows/{depto}/{processo}.yaml` | `workflows/connections/criar-agente.yaml` |
| Workflow cross-dept | `workflows/x/{processo}.yaml` | `workflows/x/closing.yaml` |
| Contract | `{workflow}.contract.yaml` | `x/closing.contract.yaml` |
| Domínio KB | `kb/{dominio-kebab}/` | `kb/metodologia-orison/` |
| Concept / Pattern | `{nome-kebab}.md` (sem prefixo) | `concepts/icp-definition.md` |

**`id` ≠ path.** O arquivo **não** leva prefixo de departamento — a pasta carrega o departamento (`workflows/connections/criar-agente.yaml`, não `connections-criar-agente.yaml`). Mas o **identificador lógico** dentro do artefato mantém o prefixo: o `id:` de um workflow é `connections-criar-agente`; o `task:` no Metadata de uma task é `connections-rotear-demanda`. Identidade ≠ localização.

---

## Regras de Agentes

- Agentes vivem **flat** em `.claude/agents/` — subpastas não são escaneadas pelo Claude Code.
- **Nome do arquivo por classe:** agente **operacional** = `{depto}-{papel}.md` (prefixo departamental obrigatório, ex: `tatico-estrategista.md`). Agente **orquestrador** = classe à parte, `elpis{Nome}.md` sem prefixo `{depto}-` (ex: `elpisArk.md`), com `departamento: connections` no frontmatter e invocado via `/connections:{nome}`.
- Persona completa **inline** no `.md` — sem shim ou skill separada para agentes Orison.
- Override local-first: `name:` idêntico ao canônico AIOX sobrescreve a versão da engine sem tocar `.aiox-core/`.
- MCP consumido: documentar no **corpo** do agente (seção "Ferramentas MCP"), não no frontmatter (`mcp_servers` no frontmatter é ignorado pelo runtime).

---

## Construindo Inteligência

Como acionar a maquinaria que cria e atualiza a inteligência Orison. *(Descrição completa dos eixos e do ciclo de vida: `ARCHITECTURE.md` §5 — aqui só o que FAZER.)*

**Os dois eixos — como acionar:**

- **Criar agente:** `/connections:criar-agente`. **Criar KB:** `/connections:criar-kb`. **Criar task:** `/connections:criar-task`. **Criar workflow:** `/connections:criar-workflow`. São commands diretos no Claude Code (Variante C — ativam o elpisArk apontando ao workflow). No Codex, use os equivalentes `/prompts:connections-criar-*` ou `$elpis-runtime`.
- **Atualizar KB, atualizar agente, atualizar task, atualizar workflow e rotear:** são conduzidos pelo elpisArk como parte de operação maior. Acione pedindo ao elpisArk (`/connections:ark`) ou via `$elpis-runtime`; no Codex os prompts derivados existem para compatibilidade/auditoria, não como redefinição de autoridade.

**Distrito (ao criar task ou workflow):** decidir se o ativo é **ponto de entrada** (uso diário → ganha command Claude Variante C → vira `/{depto}:{verbo}`) ou **interno** (conduzido pelo elpisArk → sem command Claude). Só vira `/` o que é gesto de rotina do operador. A camada Codex é derivada: tasks/workflows internos ainda podem ganhar `/prompts:*` para paridade e operação direta, sem virar command Claude.

**Ground-truth (runtime legado acoplado ao Notion; dívida de migração):**

- Consultar o Notion por **ID dirigido** — nunca busca aberta no workspace. O mapa página→ID vive na KB `backlog-notion`.
- **Destilar** a fonte semanticamente; **nunca copiar verbatim**. Referenciar a fonte pelo ID.
- Ler o Notion livremente; **escrever** no Notion (catalogação) é rodada separada e deliberada.

**Versionamento e débito:**

- Todo ativo nasce **v1** (base consciente, expandível). KBs registram `version` no `_index.yaml`. Atualizar incrementa por substituição versionada (v2 no lugar da v1; git é o histórico).
- Se um agente declara um `kb_domains` que **ainda não existe**, registrar o débito em `pending_domains:` no `_index.yaml` — **explícito, nunca fingido**. Criar a KB salda o débito (sai de `pending_domains`). Nunca fingir que uma KB pendente existe.

**Atualizar ≠ recriar:** ao atualizar um ativo, **ler o estado atual antes** de consultar a fonte; corrigir só o delta; preservar o que continua válido.

---

## Padrões de Artefatos

### Markdown
- ATX-style headers (`#`, `##`, `###`)
- Fenced code blocks com language identifier
- Tabelas alinhadas

### KB — Estrutura por Domínio
```
kb/{dominio}/
├── index.md            # porta de entrada (≤ sem limite, mas conciso)
├── quick-reference.md  # cheat sheet  ≤ 100 linhas  ← lei
├── concepts/           # um arquivo por conceito     ≤ 150 linhas  ← lei
└── patterns/           # um arquivo por padrão       ≤ 200 linhas  ← lei
```
Limits são lei — força economia cognitiva por call de agente. O `_index.yaml` tem a `confidence_scale`; agentes consultam o index antes de abrir qualquer arquivo.

---

## Source of Truth

A arquitetura futura atribui organizational knowledge/control authority ao **OrisonOS** e executable asset/runtime authority à **Elpis**. Notion permanece fonte legada para os assets ainda acoplados a ele; esse débito está preservado. Não inventar conteúdo, presumir migração ou inferir uma integração que ainda não existe. O contrato ontológico canônico é referenciado acima, sem duplicação local.

---

## Regras Importadas

@.codex/rules/agent-authority.md
@.codex/rules/agent-handoff.md
@.codex/rules/handoff-consolidation.md
@.codex/rules/workflow-execution.md
@.codex/rules/tool-examples.md
@.codex/rules/mcp-usage.md
@.codex/rules/mcp-secrets.md

> Nota: `workflow-execution.md` descreve os workflows da engine AIOX (SDC, QA Loop, Spec Pipeline, Brownfield). Os eixos operacionais **da Elpis** (criação/atualização connections) estão na seção "Construindo Inteligência" acima e em `ARCHITECTURE.md` §5.

---

## RTK — Compressão de Output (Rust Token Killer)

RTK está configurado para o **Codex** via `~/.codex/RTK.md` (referenciado no `AGENTS.md` global do Codex). Diferente do Claude Code (hook duro, automático), no Codex a economia é **best-effort**: prefixe comandos de shell com `rtk` — `rtk git status`, `rtk npm test`, `rtk grep ...` — para comprimir a saída (~60-90%) antes de entrar no contexto.

- `rtk gain` mostra a economia · `rtk proxy <cmd>` executa sem compressão (debug).
- Escopo global (escopo-usuário) — vale para esta e todas as codebases da Orison; sem config versionada no repo.
- **Governança preservada:** mesmo com `rtk`, `git push` / `gh pr create` / `gh pr merge` seguem exclusivos do `@devops` (Constitution Art. II).

---

## Codex Runtime Mapping

- `AGENTS.md` at repo root is the Codex entrypoint for durable project guidance.
- `.codex/config.toml` configures the project-scoped Codex session once the repo is trusted.
- `.codex/agents/*.toml` contains custom Codex subagents migrated from `.claude/agents/*.md`.
- `.codex/skills/` is a complete mirror of `.claude/skills/` for auditability and packaging.
- `.agents/skills/` contains native repo-scoped Codex skills that Codex can discover directly.
- `.codex/commands/` mirrors `.claude/commands/`; `.codex/prompts/` contains flattened compatibility prompts for agents, commands, tasks, and workflows in `CODEX_HOME=$(pwd)/.codex` sessions.
- `.codex/tools/audit-codex-parity.cjs` verifies that every Claude command/agent and every Orison task/workflow has its expected Codex surface.
- `.codex/hooks.json` registers Codex hooks. Hooks are loaded only after the project `.codex/` layer is trusted.

Codex does not execute Claude-only frontmatter fields. When an old instruction references a Claude-only feature, prefer the Codex-native equivalent above.
