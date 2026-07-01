---
---

# MCP Secrets — Convenção de Segurança (Elpis / Ubuntu 26.04)

## Mecanismo adotado

MCPs não-bridge da Elpis usam **variável de ambiente do usuário + `${VAR}` no `~/.claude.json`**.

O Claude Code expande `${VAR}` lendo do ambiente do processo (herdado do shell zsh).
A chave nunca fica em texto plano no `~/.claude.json`.

## Onde vivem os segredos

`~/.config/elpis/mcp-secrets.env` (chmod 600), linhas `export VAR="<chave>"`,
carregado via `source` no `~/.zshenv` (lido por todo shell zsh).

## Servidores configurados (path: /home/nobelhenrique/Orison/Elpis)

| Servidor | Pacote | Env Var |
|----------|--------|---------|
| `asaas` | `npx @codespar/mcp-asaas` | `ASAAS_API_KEY` |
| `calcom` | `npx @calcom/cal-mcp@latest` | `CAL_API_KEY` |

(No Linux o `calcom` roda `npx` direto — sem o `cmd /c` do Windows.)

## O que NÃO entra aqui

MCPs bridge (Notion, Gmail, Google Calendar, etc.) são gerenciados pela UI web do Claude.ai — fora da config local.

## Replicar em outra máquina

1. Setar as variáveis em `~/.config/elpis/mcp-secrets.env` (operador, nunca o agente), uma por linha:
   ```bash
   export ASAAS_API_KEY="<chave>"
   export CAL_API_KEY="<chave>"
   ```
   Aplicar `chmod 600 ~/.config/elpis/mcp-secrets.env`.
2. Garantir o `source ~/.config/elpis/mcp-secrets.env` no `~/.zshenv`.
3. Adicionar os `mcpServers` ao `~/.claude.json` no path do projeto com referências `${VAR}`.
4. `source ~/.zshenv` + reabrir o Claude Code (necessário para herdar as novas env vars).

## Regra de adição de novos MCPs

Ao adicionar um novo MCP não-bridge:
- A chave vai em `export NOME_VAR="<chave>"` no `~/.config/elpis/mcp-secrets.env` (executado pelo operador, nunca pelo agente); `chmod 600`.
- O `env` no `~/.claude.json` usa `"NOME_VAR": "${NOME_VAR}"`.
- Nunca escrever o valor real em arquivo versionado.

## Limitação conhecida

O arquivo `~/.config/elpis/mcp-secrets.env` é texto plano protegido por `chmod 600` — não é vault.
É uma melhoria sobre ter a chave no `~/.claude.json`, mas não equivale a um cofre criptografado.
`pass`/`gpg` ou o keyring do sistema seria o próximo nível, sem mudar a estrutura desta convenção.
