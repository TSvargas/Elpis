---
---

# MCP Secrets — Convenção de Segurança (05-elpis)

## Mecanismo adotado

MCPs não-bridge da Elpis usam **Windows User Environment Variable + `${VAR}` no `~/.claude.json`**.

O Claude Code expande `${NOME_VAR}` lendo do ambiente do processo que iniciou o Claude Code.
A chave nunca fica em texto plano no `~/.claude.json`.

## Servidores configurados (path: C:/Users/nobel/orison/05-elpis)

| Servidor | Pacote | Env Var |
|----------|--------|---------|
| `asaas` | `npx @codespar/mcp-asaas` | `ASAAS_API_KEY` |
| `calcom` | `cmd /c npx @calcom/cal-mcp@latest` | `CAL_API_KEY` |

## O que NÃO entra aqui

MCPs bridge (Notion, Gmail, Google Calendar, etc.) são gerenciados pela UI web do Claude.ai — fora da config local.

## Replicar em outra máquina

1. Setar as variáveis de ambiente no nível do usuário Windows:
   ```powershell
   setx ASAAS_API_KEY "<chave>"
   setx CAL_API_KEY "<chave>"
   ```
2. Adicionar os `mcpServers` ao `~/.claude.json` no path do projeto com referências `${VAR}`.
3. Fechar e reabrir o Claude Code (necessário para herdar as novas env vars).

## Regra de adição de novos MCPs

Ao adicionar um novo MCP não-bridge:
- A chave vai em `setx NOME_VAR "<chave>"` (executado pelo operador, nunca pelo agente)
- O `env` no `~/.claude.json` usa `"NOME_VAR": "${NOME_VAR}"`
- Nunca escrever o valor real em arquivo nenhum

## Limitação conhecida

A variável fica no registro do Windows (HKCU\Environment) em texto plano — não criptografada.
É uma melhoria sobre ter a chave no `~/.claude.json`, mas não equivale a um vault.
O Windows Credential Manager (via `tengu_windows_credman`) oferecerá criptografia DPAPI
quando a feature flag for ativada pelo Anthropic — sem mudança de estrutura necessária.
