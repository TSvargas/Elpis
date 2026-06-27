# Codex Prompt Compatibility

These prompts are flattened shims generated from `.claude/commands/`.

Codex documentation currently recommends skills over custom prompts for
shared workflows. These files are kept for compatibility when running with:

```bash
CODEX_HOME=$(pwd)/.codex codex
```

Prefer `.agents/skills/` for workflows that should be discovered by normal
repo-scoped Codex sessions.
