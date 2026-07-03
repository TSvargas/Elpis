# Connections

Use this reference for the `connections` department.

## Role

`connections` is not the whole runtime. It is the meta-department that builds and maintains Elpis intelligence:

- create agents, KBs, tasks, workflows
- update agents, KBs, tasks, workflows
- route ambiguous demands through `elpisArk`
- govern authority and handoff decisions
- catalog created/updated assets

## Current Workflows

| Axis | Workflows |
|---|---|
| Creation | `criar-agente`, `criar-kb`, `criar-task`, `criar-workflow` |
| Update | `atualizar-agente`, `atualizar-kb`, `atualizar-task`, `atualizar-workflow` |
| Routing | `roteamento` |

All current files live in `workflows/connections/` with paired DEFINE files in `workflows/connections/define/`.

## Conducting Connections Workflows

1. Activate `elpisArk` as conductor.
2. Read `.claude/agents/elpisArk.md` or `.codex/agents/elpisArk.toml` when spawning a Codex subagent.
3. Read the workflow YAML and its DEFINE.
4. Confirm Clarity Score >= 12/15.
5. Execute steps exactly as declared.
6. For asset updates, read the current asset before consulting the evolved source.
7. For KB creation, reconcile `pending_domains` in `kb/_index.yaml`.

## When Other Departments Need Assets

If `aquisicao`, `projetos`, `controladoria`, or a new `tatico` flow needs a missing agent/task/workflow/KB, do not fake the missing runtime. Route to the appropriate `connections-criar-*` workflow and create the asset from Notion-backed source.
