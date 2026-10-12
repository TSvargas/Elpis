# Elpis — camada Codex

Projeção Codex da Elpis. A instrução canônica do repositório é `../AGENTS.md`,
lida nativamente pelo Codex e importada pelo Claude Code.

## Arquivos nativos

| Path | Papel |
|---|---|
| `../AGENTS.md` | Instrução canônica do repositório |
| `config.toml` | Config de projeto, carregada quando o repo é trusted. Não fixa modelo |
| `hooks.json` | Registro de hooks do Codex |
| `agents/*.toml` | Subagentes gerados de `.claude/agents/*.md` |

## Espelhos e compatibilidade

| Path | Papel |
|---|---|
| `rules/` | Espelho de `.claude/rules/` |
| `skills/` | Espelho de `.claude/skills/` |
| `hooks/` | Espelho dos scripts de `.claude/hooks/` |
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

## Pendente

Invocar commands no Codex com `/command`, como no Claude Code. A solução
substitui os shims de `prompts/` e o conversor de commands.
