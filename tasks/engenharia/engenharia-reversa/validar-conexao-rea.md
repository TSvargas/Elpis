---
id: validar-conexao-rea
version: v1
executor: mecanismo
mecanismo: scripts/engenharia/conferir-rea.py
agents: [operador-engenharia-reversa]
requires_tasks: []
kb_domains: [engenharia-reversa]
effect: read
integrations: [rea-local]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão com o REA

Confere se o REA instalado é a versão do binding `rea-local`, se responde e que
rotas de análise existem nesta máquina.

Origem: resposta real de `binary_session` do rea-agents 6.7.0 em 13-12-2026;
efeitos e falhas em `kb/engenharia/engenharia-reversa/references/rea.md`.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Rotas que a investigação precisa | `delimitar-alvo` ou pedido | não |

## Execução

1. Rodar `python3 scripts/engenharia/conferir-rea.py --exigir ROTA`, com uma ou
   mais rotas. Sem alvo definido, rodar sem `--exigir`.
2. Conferir se as tools `mcp__rea__` estão na sessão. O script prova o servidor
   instalado; não prova que o cliente desta sessão está ligado a ele. Sem tools,
   pedir ao operador que ligue o REA pelo `/mcp`.
3. Código 1 por versão: parar. Versão nova só entra com revisão do binding.
   Código 1 por rota: devolver o motor ausente e o que ele habilitaria.
   Código 2: devolver a mensagem literal.

Nunca instalar, atualizar ou configurar motor nesta task, nem usar `npx`.

## Critérios de aceite

- [ ] Versão instalada igual à do binding, ou divergência devolvida.
- [ ] Cada rota pedida marcada como disponível ou com o motivo da ausência.
- [ ] Presença das tools na sessão informada em separado.

## Saída

Versão, rotas pedidas com disponibilidade, motores ausentes que importam para o
alvo e estado das tools na sessão. Sem despejar o JSON inteiro.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| Script passa e a sessão não tem as tools | REA desligado ou registrado em outra pasta; `/mcp` e sessão nova |
| `No module named 'yaml'` | Falta PyYAML no `python3`; a instalação é decisão do operador |
| `rea doctor` sai com 1 e o script passa | Esperado: o doctor cobra clientes e motores não usados |
