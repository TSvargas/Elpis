# Elpis

Sistema operacional agêntico da Orison. As instruções dos agentes estão em
`AGENTS.md` e a arquitetura em `ARCHITECTURE.md`; este arquivo é o atalho para o
Nobel achar tudo rápido.

## Comece por aqui

| Quando                                   | Command                             |
| ---------------------------------------- | ----------------------------------- |
| Criar ou mudar um ativo                  | `/wf:criar-capacidade`              |
| Decidir que forma uma necessidade toma   | `/task:classificar-ativo`           |
| Propor camada, agente ou mecanismo novo  | `/task:testar-simplicidade`         |
| Dar um mecanismo como completo           | `/task:verificar-completude`        |
| Levar uma afirmação arquitetural a canon | `/task:testar-afirmacao-estrutural` |

Agente por command (`/agente:{papel}`) entra na conversa com o contexto dele;
sem pedido, ele se apresenta e lista as próprias capacidades.

## Onde está cada coisa

- Como os ativos são criados: `artefatos/diretriz-de-criacao.md`; histórico de
  cada capacidade em `artefatos/registro-de-ativos.md`.
- Tópicos: `artefatos/topicos.yaml`.
- Conversão do Programa Palantir: mapa por unidade em `artefatos/conversao/`;
  fonte em `~/Palantir`.
- Registry de KBs: `kb/_index.yaml`. Integrações:
  `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`.
- Inventário completo, com validação:
  `python3 scripts/engenharia/validar-ativos.py --listar`.

<!-- ativos:inicio — gerado por scripts/engenharia/sincronizar-commands.py; não edite à mão -->

## Ativos por agente

### Arquiteto de ativos — `/agente:arquiteto-de-ativos`

- `/wf:criar-capacidade` — Criar capacidade · Engenharia
- `/task:classificar-ativo` — Classificar ativo · Engenharia
- `/task:criar-kb` — Criar KB · Engenharia
- `/task:criar-script` — Criar script · Engenharia
- `/task:criar-task` — Criar task · Engenharia
- `/task:criar-workflow` — Criar workflow · Engenharia
- `/task:criar-agente` — Criar agente · Engenharia
- `/task:verificar-cobertura` — Verificar cobertura · Engenharia

### Revisor de doutrina — `/agente:revisor-de-doutrina`

- `/task:testar-simplicidade` — Testar simplicidade · Conselho
- `/task:verificar-completude` — Verificar completude · Conselho
- `/task:testar-afirmacao-estrutural` — Testar afirmação estrutural · Conselho
- `/task:avaliar-problema-conta` — Avaliar problema e conta · Comercial
- `/task:testar-doutrina` — Testar doutrina · Conselho
- `/task:tratar-excecao-doutrina` — Tratar exceção doutrinária · Conselho
- `/task:testar-aposta-longa` — Testar aposta longa · Conselho
- `/task:avaliar-trabalho-humano` — Avaliar trabalho humano · Campo

## Conhecimento

### Conselho

- `kb/conselho/constituicao/` — Constituição
- `kb/conselho/doutrina/` — Doutrina

## Scripts

### Engenharia

- `scripts/engenharia/sincronizar-commands.py` — Gera commands e índice de ativos; preserva manuais e verifica pendências.
- `scripts/engenharia/validar-ativos.py` — Valida contratos e referências dos ativos Orison; --listar mostra inventário.
- `scripts/engenharia/verificar-cobertura.py` — Confere IDs, handoffs e destinos de um mapa de conversão Palantir.

<!-- ativos:fim -->
