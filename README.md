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
| Criar camada ou módulo de topo           | `/task:testar-nova-camada`          |
| Reaproveitar ou criar um nome            | `/task:testar-nome-fronteira`       |
| Promover material de outra filebase      | `/task:testar-promocao`             |
| Modelar uma peça da Ontology de um loop  | `/task:testar-admissao-object`      |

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

- `/wf:criar-capacidade` — Criar capacidade · Engenharia › Criação de ativos
- `/task:classificar-ativo` — Classificar ativo · Engenharia › Criação de ativos
- `/task:criar-kb` — Criar KB · Engenharia › Criação de ativos
- `/task:criar-script` — Criar script · Engenharia › Criação de ativos
- `/task:criar-task` — Criar task · Engenharia › Criação de ativos
- `/task:criar-workflow` — Criar workflow · Engenharia › Criação de ativos
- `/task:criar-agente` — Criar agente · Engenharia › Criação de ativos
- `/task:verificar-cobertura` — Verificar cobertura · Engenharia › Conversão Palantir

### Revisor de arquitetura — `/agente:revisor-de-arquitetura`

- `/task:testar-nova-camada` — Testar nova camada · Engenharia › Arquitetura
- `/task:testar-promocao` — Testar promoção · Engenharia › Arquitetura
- `/task:testar-composicao-vertical` — Testar composição vertical · Engenharia › Arquitetura
- `/task:testar-nome-fronteira` — Testar nome e fronteira · Engenharia › Arquitetura
- `/task:testar-admissao-object` — Testar admissão de Object Type · Engenharia › Ontology
- `/task:testar-state-contract` — Testar State Contract · Engenharia › Ontology
- `/task:testar-function-action` — Testar Function ou Action · Engenharia › Ontology
- `/task:testar-action-contract` — Testar Action Contract · Engenharia › Ontology
- `/task:testar-authority` — Testar authority · Engenharia › Ontology
- `/task:testar-reconciliacao` — Testar reconciliação · Engenharia › Ontology
- `/task:testar-mudanca-ontology` — Testar mudança na Ontology · Engenharia › Ontology

### Revisor de doutrina — `/agente:revisor-de-doutrina`

- `/task:testar-simplicidade` — Testar simplicidade · Conselho › Constituição
- `/task:verificar-completude` — Verificar completude · Conselho › Constituição
- `/task:testar-afirmacao-estrutural` — Testar afirmação estrutural · Conselho › Constituição
- `/task:avaliar-problema-conta` — Avaliar problema e conta · Comercial
- `/task:testar-doutrina` — Testar doutrina · Conselho › Doutrina
- `/task:tratar-excecao-doutrina` — Tratar exceção doutrinária · Conselho › Doutrina
- `/task:testar-aposta-longa` — Testar aposta longa · Conselho › Doutrina
- `/task:avaliar-trabalho-humano` — Avaliar trabalho humano · Campo

## Handoffs

Nenhum handoff entre Execution Workflows declarado.

## Conhecimento

### Conselho

- `kb/conselho/constituicao/` — Constituição
- `kb/conselho/doutrina/` — Doutrina

### Engenharia

- `kb/engenharia/arquitetura/` — Arquitetura
- `kb/engenharia/ontologia/` — Ontology

## Scripts

### Engenharia

- `scripts/engenharia/sincronizar-commands.py` — Gera commands e índice de ativos; preserva manuais e verifica pendências.
- `scripts/engenharia/validar-ativos.py` — Valida contratos e referências dos ativos Orison; --listar mostra inventário.
- `scripts/engenharia/verificar-cobertura.py` — Confere IDs, handoffs e destinos de um mapa de conversão Palantir.

<!-- ativos:fim -->
