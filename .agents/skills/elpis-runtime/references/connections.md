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
| Connection lifecycle | `criar-connection` |
| Update | `atualizar-agente`, `atualizar-kb`, `atualizar-task`, `atualizar-workflow` |
| Routing | `roteamento` |

All current files live in `workflows/connections/` with paired DEFINE files in `workflows/connections/define/`.

## Conducting Connections Workflows

1. Activate `elpisArk` as conductor.
2. Read `.claude/agents/elpisArk.md` or `.codex/agents/elpisArk.toml` when spawning a Codex subagent.
3. Read the workflow YAML and its DEFINE.
4. Confirm Clarity Score >= 12/15.
5. Execute steps exactly as declared.
6. For creation workflows that add agents, commands, tasks, or workflows, regenerate Codex surfaces and run `.codex/tools/audit-codex-parity.cjs` before completion.
7. For asset updates, read the current asset before consulting the evolved source.
8. For KB creation, reconcile `pending_domains` in `kb/_index.yaml`.

## Connection Lifecycle

`criar-connection` is the public macro for a new governed Connection. It uses
the N0 inventory produced or referenced by `avaliar-connection`, then routes to
CLI, MCP, managed bridge, wrapper, blocked/pending, or a terminal maintenance
handoff. It never scans twice merely to represent workflow sequencing.

Plan is not execute. CLI/MCP addition and standard validation can plan without
authorization; execute requires a fresh exact `plan_ref`, explicit approval and
TOCTOU. Login/OAuth and managed bridge are operator actions. Resume artifacts
are ephemeral (`persistence: none`) and do not create a state store.

After `validar-connection standard` with `lifecycle_context=create`, the macro
may call `assimilar-connection initial` only with an integral capability catalog,
validation summary and bounded asset scope. Ark handoffs remain `proposed` and
require a later authorization. Update/removal are independent maintenance routes
and are never executed inside the create path.

## Codex Creation Parity

- `criar-agente` creates the Claude agent/command first, then derives `.codex/agents/*.toml`, `*-agent` prompt, command mirror, and command prompt.
- `criar-task` always derives `/prompts:{depto}-{task}-task`; only `ponto-de-entrada` creates a Claude command and command prompt.
- `criar-workflow` always derives `/prompts:{depto-ou-x}-{workflow}`; only `ponto-de-entrada` creates a Claude command and command prompt.
- Derived Codex prompts do not change the district decision. Internal assets remain internal in Claude Code even when a direct Codex prompt exists for parity/audit.

## When Other Departments Need Assets

If `aquisicao`, `projetos`, `controladoria`, or a new `tatico` flow needs a missing agent/task/workflow/KB, do not fake the missing runtime. Route to the appropriate `connections-criar-*` workflow and create the asset from Notion-backed source.
