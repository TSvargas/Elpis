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
| `../.agents/skills/*/SKILL.md` | Repo-scoped skills discovered natively by Codex. |

## Compatibility Mirrors

| Path | Purpose |
|---|---|
| `commands/` | Full mirror of `.claude/commands/`. Not a native Codex project command path. |
| `prompts/` | Flattened custom prompts for `CODEX_HOME=$(pwd)/.codex` sessions. Custom prompts are deprecated upstream; prefer skills. |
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
```

For skills, keep `.claude/skills/`, `.codex/skills/`, and `.agents/skills/`
in sync until Elpis has a single source-of-truth installer for both runtimes.
