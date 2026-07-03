# Architecture

Use this reference when a request asks how Elpis works or where a runtime decision belongs.

## Operating Model

Elpis is one AIOX module, not separate departmental instances. Department is an organizing dimension, carried by folders and logical IDs.

The chain is:

```text
KB -> Agents -> Tasks -> Skills -> Workflows -> Commands
```

Each artifact keeps one job:

| Artifact | Runtime job |
|---|---|
| KB | Domain memory loaded on demand after checking `kb/_index.yaml` |
| Agent | Specialized executor or orchestrator with inline persona and KB policy |
| Task | Atomic executable instruction with acceptance criteria |
| Skill | Reusable capability or runtime guide |
| Workflow | Declarative sequence of tasks/agents with DEFINE gate |
| Command | Public entrypoint in Claude Code; compatibility prompt in Codex |

## Layers

| Layer | Paths | Rule |
|---|---|---|
| Engine | `.aiox-core/`, `.claude/commands/AIOX/`, `.claude/skills/AIOX/`, `.codex/hooks/` | Do not alter unless explicitly requested |
| Intelligence | `kb/`, `tasks/`, `workflows/`, `artefatos/`, `.claude/agents/`, `.codex/agents/`, `.agents/skills/` | Definable Orison layer |
| Codex mirrors | `.codex/commands/`, `.codex/prompts/`, `.codex/skills/` | Compatibility and audit layer |

## Workflow Execution

Workflows are declarative and agent-guided. The runtime sequence is:

1. Read the workflow YAML.
2. Read its `define_ref`.
3. Confirm Clarity Score >= 12/15.
4. Execute `sequence[]` steps using declared agents and tasks.
5. Apply gates, handoffs, error handling, and resume rules from YAML.

Do not depend on the AIOX JS workflow engine for Orison workflows; sandbox constraints make the declarative agent-guided mode the resilient path.

## Lifecycle

Every intelligence asset follows:

```text
criar -> usar -> atualizar -> depreciar
```

Creation starts at v1. Update is not recreation: read current state first, determine delta, preserve valid content, and replace only what changed. Deprecation is still a future axis.
