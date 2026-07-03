# Elpis Codex Layer

This directory is the Codex-native companion to the existing Claude Code layer.
Claude remains the primary Elpis runtime; Codex is configured here as a secondary
LLM/runtime for tasks where it is more precise.

## Native Codex Files

| Path | Purpose |
|---|---|
| `../AGENTS.md` | Repo guidance auto-loaded by Codex. Generated from `.claude/CLAUDE.md`. |
| `config.toml` | Project-scoped Codex config. Loaded only after the repo is trusted. |
| `hooks.json` | Codex hook registration for SYNAPSE and Git/GitHub authority checks. |
| `agents/*.toml` | Custom Codex subagents migrated from `.claude/agents/*.md`. |
| `../.agents/skills/*/SKILL.md` | Native repo-scoped Codex skills. Codex scans this path from the workspace/repo root. |
| `skills/*/SKILL.md` | Elpis skill mirror kept inside the Codex layer for auditability and future packaging. |

## Compatibility Mirrors

| Path | Purpose |
|---|---|
| `commands/` | Full mirror of `.claude/commands/`. Not a native Codex project command path. |
| `prompts/` | Flattened custom prompts for `CODEX_HOME=$(pwd)/.codex` sessions. Custom prompts are deprecated upstream; prefer `.agents/skills`. |
| `rules/` | Full mirror of `.claude/rules/`, referenced by `AGENTS.md`. |
| `skills/` | Full mirror of `.claude/skills/` for auditability and future plugin packaging. |
| `hooks/` | Hook script mirror adapted to Codex hook registration. |
| `tools/` | Migration scripts used to regenerate Codex artifacts from `.claude/`. |

## Regeneration

Run these after changing Claude agents or commands:

```bash
node .codex/tools/convert-claude-agents.cjs
node .codex/tools/convert-claude-commands.cjs
node .codex/tools/build-agents-md.cjs
node .codex/tools/audit-codex-parity.cjs
```

`convert-claude-agents.cjs` emits two Codex surfaces for every Claude agent:
native subagent TOML in `.codex/agents/` and a direct activation prompt named
`/prompts:{agent}-agent`.

`convert-claude-commands.cjs` emits Codex compatibility prompts for
`.claude/commands/`, `workflows/`, and `tasks/`, so creation/update workflows
and internal tasks can be invoked through `/prompts:{generated-name}` when the
repo wrapper is used. Examples: `/prompts:connections-criar-agente`,
`/prompts:tatico-estrategista`, `/prompts:tatico-estrategista-agent`,
`/prompts:connections-rotear-demanda-task`, or future department prompts such
as `/prompts:aquisicao-qualificar-lead`.

`audit-codex-parity.cjs` is the confidence gate for this layer. It fails if any
Claude command, Claude agent, Orison task, or Orison workflow lacks its expected
Codex surface.

For skills, keep `.claude/skills/` and `.codex/skills/` in sync until Elpis has
a single source-of-truth installer for both runtimes.

Native Codex runtime behavior for the full Elpis harness lives in:

```text
.agents/skills/elpis-runtime/
├── SKILL.md
└── references/
    ├── architecture.md
    ├── artifacts.md
    ├── codex-compatibility.md
    ├── connections.md
    └── departments.md
```

`.agents/skills/elpis-connections-runtime/` remains as a compatibility alias
for earlier Connections-focused usage.

## Startup

To load the compatibility prompts that back slash-command discovery, start Codex
with this repo-specific wrapper:

```bash
./scripts/codex-elpis.sh
```

That wrapper exports `CODEX_HOME=$(pwd)/.codex` before launching Codex. Without
that, the flattened prompts in `.codex/prompts/` will not be visible to the
slash-command menu.

Codex invokes these compatibility shims as `/prompts:<name>`, for example
`/prompts:connections-criar-agente` or `/prompts:tatico-estrategista-agent`.
Claude-style namespaces such as `/connections:criar-agente` remain Claude Code
syntax; daily Codex use should start with `$elpis-runtime` or the `/skills`
selector, then use `/prompts:*` when a direct known entrypoint is useful.
