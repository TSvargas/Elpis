# Codex Prompt Compatibility

These prompts are flattened shims generated from `.claude/commands/`,
`workflows/`, and `tasks/`.

Codex documentation currently recommends skills over custom prompts for shared
workflows. Codex invokes custom prompts as `/prompts:<name>`, not as native
Claude-style namespaces like `/connections:<name>`. These files are kept for
compatibility when running with:

```bash
CODEX_HOME=$(pwd)/.codex codex
```

Prefer `.agents/skills/elpis-runtime/` for Elpis workflows in this repository.
