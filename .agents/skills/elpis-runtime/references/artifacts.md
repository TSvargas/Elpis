# Artifacts

Use this reference when resolving concrete Elpis files.

## Discovery Formulas

| Artifact | Formula | Notes |
|---|---|---|
| Agent | `.claude/agents/{depto}-{papel}.md` and `.codex/agents/{depto}-{papel}.toml` | Agents are flat; orchestrators use `elpis{Name}` |
| Agent prompt | `.codex/prompts/{agente-lowercase}-agent.md` | Direct Codex prompt shim for in-thread agent activation |
| Command | `.claude/commands/{depto}/{verbo}.md` | Claude Code syntax is `/{depto}:{verbo}` |
| Codex prompt | `.codex/prompts/{depto}-{verbo}.md` | Codex syntax is `/prompts:{depto}-{verbo}` |
| Task | `tasks/{depto}/{verbo-objeto}.md` | Referenced by full path |
| Workflow | `workflows/{depto}/{processo}.yaml` | Logical `id:` keeps department prefix |
| Cross workflow | `workflows/x/{processo}.yaml` | Use for formal cross-department flows |
| DEFINE | `workflows/{depto}/define/DEFINE_{processo}.md` | Paired with workflow through `define_ref` |
| KB | `kb/{dominio}/` | Registered in `kb/_index.yaml` |
| Native Codex skill | `.agents/skills/{nome}/SKILL.md` | Repo-scoped Codex surface |

## Current Active Custom Assets

| Type | Active assets |
|---|---|
| Agents | `elpisArk`, `tatico-estrategista` |
| KBs | `roteamento`, `metodologia-orison`, `backlog-notion` |
| Tasks | `tasks/connections/rotear-demanda.md`, `tasks/connections/catalogar-ativo.md` |
| Workflows | Creation/update/routing workflows under `workflows/connections/` |
| Commands/prompts | `connections/*`, `tatico/estrategista`, AIOX and Synapse mirrors, plus generated `*-agent`, `*-task`, and workflow prompts |

## Execution Rules

- Path carries location; `id:` carries logical identity.
- Department prefix stays in logical IDs (`connections-criar-kb`) but not in filenames (`workflows/connections/criar-kb.yaml`).
- Do not open all KB files upfront. Start with `kb/_index.yaml`, then the domain index, then the specific concept or pattern.
- Do not turn every task/workflow into a public Claude command. The district decision controls Claude entrypoints.
- Codex prompts for tasks/workflows are derived parity surfaces; they do not change whether the asset is internal or public in Claude Code.
