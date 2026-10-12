@../AGENTS.md

## Claude Code

- `.claude/rules/` é carregado automaticamente pelo runtime; regras com `paths:` só entram quando o arquivo correspondente está em jogo.
- RTK está ativo globalmente (hook `PreToolUse` em `~/.claude/settings.json`): todo comando Bash é reescrito para `rtk <cmd>` sem invocação manual.
