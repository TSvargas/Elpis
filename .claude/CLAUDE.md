# Elpis — Instruções Operacionais

A Elpis é o sistema operacional agêntico da Orison. Módulo único AIOX customizado em `/home/nobelhenrique/Orison/Elpis/` — não quatro instâncias separadas, um único módulo onde o departamento é dimensão de organização.

**Para a arquitetura completa:** leia `ARCHITECTURE.md` na raiz. Este arquivo comanda comportamento de sessão — não descreve.

---

## Regra de Ouro — Fronteiras de Engine

```
🔒 INTOCÁVEL — Engine AIOX
   .aiox-core/
   .claude/commands/AIOX/
   .claude/skills/AIOX/
   .claude/hooks/

🟢 DEFINÍVEL — Inteligência Orison
   kb/          tasks/       workflows/
   artefatos/   .claude/agents/{conteúdo}
   .claude/commands/{depto}/   .claude/skills/{nome}/
```

Paths da engine são hardcoded no runtime. Mover ou renomear qualquer coisa em `.aiox-core/` quebra o framework silenciosamente — sem erro explícito. Em caso de dúvida sobre um path, consultar a tabela "Mapa de Paths" no `ARCHITECTURE.md`.

---

## Fluxo Agêntico — Onde Cada Artefato Vive

| Artefato | Path | Observação |
|---|---|---|
| Knowledge Base | `kb/{dominio}/` | On-demand. `kb/_index.yaml` é o registry. |
| Agentes | `.claude/agents/{depto}-{papel}.md` | Flat apenas — subpastas não escaneadas. |
| Tasks | `tasks/{depto}/{verbo-objeto}.md` | Path completo em `dependencies.tasks`. Departamento é folder. |
| Skills | `.claude/skills/{nome}/SKILL.md` | Spec canônica agentskills.io. Sem prefixo departamental. |
| Workflows | `workflows/{depto}/{processo}.yaml` ou `workflows/x/{processo}.yaml` | Declarativos, agente-guiados. Departamento é folder. |
| DEFINE | `workflows/{depto}/define/DEFINE_{processo}.md` | Par com workflow, lado a lado em `define/`. Referenciado via `define_ref`. |
| Commands | `.claude/commands/{depto}/{verbo}.md` | Qualquer `.md` ali vira slash command. |
| Contratos | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml` | Documento constitucional de fases e handoffs. |
| Moldes | `artefatos/templates/` · `kb/_template/` · `tasks/_template/` · `workflows/template/` | Templates de construção — não artefatos ativos. |

---

## Convenção de Nomenclatura

**Departamentos:** `tatico` · `aquisicao` · `projetos` · `controladoria` · `connections`

`connections` = agentes e workflows que servem múltiplos departamentos (substitui `cross-cutting`).

| Artefato | Padrão | Exemplo |
|---|---|---|
| Agente | `{depto}-{papel}.md` | `aquisicao-prospector.md` |
| Task | `tasks/{depto}/{verbo-objeto}.md` | `tasks/aquisicao/qualificar-lead.md` |
| Command | namespace `{depto}:{verbo}` | `/aquisicao:prospectar` |
| Workflow intra-dept | `workflows/{depto}/{processo}.yaml` | `workflows/aquisicao/pipeline-outbound.yaml` |
| Workflow cross-dept | `workflows/x/{processo}.yaml` | `workflows/x/closing.yaml` |
| Contract | `{workflow}.contract.yaml` | `x-closing.contract.yaml` |
| Domínio KB | `kb/{dominio-kebab}/` | `kb/metodologia-orison/` |
| Concept / Pattern | `{nome-kebab}.md` (sem prefixo) | `concepts/icp-definition.md` |

---

## Regras de Agentes

- Agentes vivem **flat** em `.claude/agents/` — subpastas não são escaneadas pelo Claude Code.
- Prefixo departamental **obrigatório** no nome do arquivo.
- Persona completa **inline** no `.md` — sem shim ou skill separada para agentes Orison.
- Override local-first: `name:` idêntico ao canônico AIOX sobrescreve a versão da engine sem tocar `.aiox-core/`.
- MCP consumido: documentar no **corpo** do agente (seção "Ferramentas MCP"), não no frontmatter (`mcp_servers` no frontmatter é ignorado pelo runtime).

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

O **Notion da Orison** é a fonte de conteúdo e decisões arquiteturais. O código implementa o que o Notion define. Ao criar agentes, KBs ou workflows, o conteúdo vem do Notion — não se inventa domínio sem base lá.

---

## Regras Importadas

@.claude/rules/agent-authority.md
@.claude/rules/agent-handoff.md
@.claude/rules/handoff-consolidation.md
@.claude/rules/workflow-execution.md
@.claude/rules/tool-examples.md
@.claude/rules/mcp-usage.md
@.claude/rules/mcp-secrets.md
