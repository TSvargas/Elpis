# Codex Compatibility

Use this reference when the user asks about slash commands, prompts, skills, agents, or MCP behavior in Codex.

## Surfaces

| Need | Codex surface | Path |
|---|---|---|
| Durable repo runtime behavior | Skill | `.agents/skills/elpis-runtime/` |
| Backward-compatible slash prompt | Custom prompt | `.codex/prompts/*.md` |
| Spawnable custom subagent | Agent TOML | `.codex/agents/*.toml` |
| Audit mirror of Claude commands | Mirror only | `.codex/commands/` |
| Claude primary commands | Claude Code command | `.claude/commands/{depto}/{verbo}.md` |
| Parity audit | Script | `.codex/tools/audit-codex-parity.cjs` |

## Slash Translation

Claude Code:

```text
/connections:criar-agente
/tatico:estrategista
```

Codex compatibility prompts:

```text
/prompts:connections-criar-agente
/prompts:tatico-estrategista
/prompts:tatico-estrategista-agent
```

Codex only sees these prompts when launched with:

```bash
CODEX_HOME=$(pwd)/.codex codex
```

For durable behavior, prefer `$elpis-runtime` or `/skills`.

## MCP Boundary

The current architecture says Claude Code is the primary MCP-aware runtime. Codex should not assume the same Claude bridge MCP tools are available. When a workflow needs Notion or another external source:

1. Prefer local KB/registry first.
2. Use available Codex apps/connectors/tools only if the current session exposes them.
3. If the source is required and unavailable, stop with an explicit blocker instead of inventing content.

## Regeneration

After creating or editing Claude agents, Claude commands, Orison tasks, or Orison workflows:

```bash
node .codex/tools/convert-claude-agents.cjs
node .codex/tools/convert-claude-commands.cjs
node .codex/tools/build-agents-md.cjs
```

`convert-claude-commands.cjs` mirrors `.claude/commands/` and emits prompt shims for commands, workflows, and tasks across all departments.
`convert-claude-agents.cjs` emits `.codex/agents/*.toml` plus `/prompts:{agent}-agent` direct activation shims for every `.claude/agents/*.md` file.

Creation workflows under `workflows/connections/` must run this regeneration as part of their completion gate. Do not hand-author Codex prompt shims unless repairing a generated file; derive them from the canonical Claude/Orison artifact and validate with the audit script.

Validate the full Codex layer with:

```bash
node .codex/tools/audit-codex-parity.cjs
```
