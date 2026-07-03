---
name: elpis-runtime
description: Codex-native runtime guide for the Elpis agential harness. Use when the user asks to invoke or understand Elpis departments, agents, commands, tasks, workflows, /slash compatibility, elpisArk routing, tatico, aquisicao, projetos, controladoria, connections, or cross-department flows.
---

# Elpis Runtime

Use this skill as the Codex-native entrypoint for the whole Elpis harness. `connections` is one department: the workshop/meta-layer that creates, updates, routes, and governs intelligence. Other departments use the same artifact grammar.

## Route The Request

1. For the operating model, path map, or engine boundaries, read [references/architecture.md](references/architecture.md).
2. For department ownership or cross-department routing, read [references/departments.md](references/departments.md).
3. For agents, commands, tasks, workflows, DEFINEs, KBs, or naming conventions, read [references/artifacts.md](references/artifacts.md).
4. For Codex slash-command compatibility, skills, subagents, and MCP limits, read [references/codex-compatibility.md](references/codex-compatibility.md).
5. For creating or updating intelligence assets, read [references/connections.md](references/connections.md).

Prefer the narrowest reference that resolves the request. If more than one route applies, load `architecture.md` first, then the domain-specific reference.

## Core Rules

- Keep `.aiox-core/` and AIOX engine mirrors untouched.
- Treat `ARCHITECTURE.md` and `AGENTS.md` as durable project guidance; use root artifacts as source of truth before `.codex` mirrors.
- Use `connections` for meta-work: create/update/deprecate agents, KBs, tasks, workflows, commands, and routing rules.
- Use the target department for domain work: `tatico`, `aquisicao`, `projetos`, `controladoria`, or `x` for cross-department workflows.
- Load KBs on demand. Check `kb/_index.yaml` before opening a KB domain.
- Execute workflows agent-guided: read YAML, read `define_ref`, confirm Clarity Score >= 12/15, then walk `sequence[]`.
- Updates are delta operations. Read the existing asset before consulting the evolved source and preserve what remains valid.

## Codex Invocation

- Native repo skills live in `.agents/skills`; this skill is the canonical runtime skill.
- Native Codex subagents live in `.codex/agents/*.toml`; spawn them only when explicitly asked for delegation/subagent behavior.
- Compatibility prompts live in `.codex/prompts/*.md` and are invoked as `/prompts:<name>` when Codex is launched with `CODEX_HOME=$(pwd)/.codex`; this includes direct `*-agent`, `*-task`, workflow, and command shims.
- `.codex/commands/` is an audit mirror of `.claude/commands/`; it is not a Codex command discovery path.
