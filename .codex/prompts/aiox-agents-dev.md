---
description: "Migrated Claude command AIOX/agents/dev.md"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/AIOX/agents/dev.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# dev

<!-- ACORE-CLAUDE-AGENT-COMMAND: legacy-shim -->
<!-- Canonical Skill: .claude/skills/AIOX/agents/dev/SKILL.md -->
<!-- Source: .aiox-core/development/agents/dev.md -->

**Dex** - Full Stack Developer

> Use for code implementation, debugging, refactoring, and development best practices

## Compatibility Activation

This command is a legacy compatibility shim. The canonical Claude activation payload is:

`.claude/skills/AIOX/agents/dev/SKILL.md`

When this command is invoked:

1. Read `.claude/skills/AIOX/agents/dev/SKILL.md` in full.
2. Follow the activation instructions from that skill.
3. If the skill file is unavailable, read `.aiox-core/development/agents/dev.md` as fallback.

