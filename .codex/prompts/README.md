# Codex — prompts de compatibilidade (legado)

Shims gerados de `.claude/agents/`, `.claude/commands/`, `workflows/` e `tasks/`
por `.codex/tools/convert-*.cjs`. O Codex os invoca como `/prompts:<nome>`
somente quando iniciado com `CODEX_HOME=$(pwd)/.codex`. Custom prompts estão
descontinuados no Codex em favor de skills; esta camada será substituída
quando os commands Codex forem resolvidos.

| Fonte | Prompt |
|---|---|
| `.claude/agents/{agente}.md` | `/prompts:{agente}-agent` |
| `.claude/commands/{path}.md` | `/prompts:{path-com-hifens}` |
| `workflows/{processo}.yaml` | `/prompts:{processo}` |
| `tasks/{task}.md` | `/prompts:{task}-task` |

Depois de regenerar, rode `node .codex/tools/audit-codex-parity.cjs`.
