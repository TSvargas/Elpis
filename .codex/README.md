# Elpis — camada Codex

Projeção Codex da Elpis. A instrução canônica do repositório é `../AGENTS.md`,
lida nativamente pelo Codex e importada pelo Claude Code.

## Arquivos nativos

| Path | Papel |
|---|---|
| `../AGENTS.md` | Instrução canônica do repositório |
| `config.toml` | Config de projeto, carregada quando o repo é trusted. Não fixa modelo |
| `agents/*.toml` | Subagentes gerados de `.claude/agents/*.md` |

## Espelhos e compatibilidade

| Path | Papel |
|---|---|
| `skills/` | Espelho de `.claude/skills/` |
| `commands/` | Espelho de `.claude/commands/`; não é path de descoberta do Codex |
| `prompts/` | Shims legados `/prompts:*`; exigem `CODEX_HOME=$(pwd)/.codex` |
| `tools/` | Conversores e auditoria de paridade |

## Regeneração

Depois de alterar agentes ou commands em `.claude/`:

```bash
node .codex/tools/convert-claude-agents.cjs
node .codex/tools/convert-claude-commands.cjs
node .codex/tools/audit-codex-parity.cjs
```

## Commands

Os commands vivem no Claude Code, a interface da Elpis; o Codex entra por despacho
do Claude (`despachar --para codex`, ver `~/dotfiles/docs/despacho.md`). Os shims de
`prompts/` são legados.
