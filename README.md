# Elpis

Sistema operacional agêntico da Orison. As instruções dos agentes estão em
`AGENTS.md` e a arquitetura em `ARCHITECTURE.md`; este arquivo é o atalho para o
Nobel achar tudo rápido.

## Comece por aqui

| Quando                                        | Command                                         |
| --------------------------------------------- | ----------------------------------------------- |
| Criar ou mudar um ativo                       | `/wf:criar-capacidade`                          |
| Decidir que forma uma necessidade toma        | `/task:classificar-ativo`                       |
| Propor camada, agente ou mecanismo novo       | `/task:testar-simplicidade`                     |
| Dar um mecanismo como completo                | `/task:verificar-completude`                    |
| Levar uma afirmação arquitetural a canon      | `/task:testar-afirmacao`                        |
| Criar camada ou módulo de topo                | `/task:testar-camada`                           |
| Reaproveitar ou criar um nome                 | `/task:testar-nome`                             |
| Classificar um artifact existente             | `/task:classificar-artifact`                    |
| Promover material de outra filebase           | `/task:testar-promocao`                         |
| Modelar uma peça da Ontology de um loop       | `/task:testar-admissao-object`                  |
| Delimitar o primeiro loop de um deployment    | `/task:testar-first-loop`                       |
| Declarar adoption ou resultado de um loop     | `/task:testar-adoption`, `/task:testar-outcome` |
| Decidir se uma atividade humana se automatiza | `/task:avaliar-trabalho-humano`                 |
| Registrar um aprendizado de campo             | `/task:testar-aprendizado`                      |
| Encerrar o Project de um deployment           | `/task:testar-encerramento`                     |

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

### Arquiteto de ativos — `/agente:arquiteto-ativos`

- `/wf:criar-capacidade` — Criar capacidade · Engenharia › Criação de ativos
- `/wf:abstrair-cli` — Abstrair CLI · Engenharia › Criação de ativos
- `/task:avaliar-plano-servico` — Avaliar plano de serviço · Engenharia › Criação de ativos
- `/task:classificar-ativo` — Classificar ativo · Engenharia › Criação de ativos
- `/task:criar-kb` — Criar KB · Engenharia › Criação de ativos
- `/task:criar-script` — Criar script · Engenharia › Criação de ativos
- `/task:criar-task` — Criar task · Engenharia › Criação de ativos
- `/task:criar-workflow` — Criar workflow · Engenharia › Criação de ativos
- `/task:criar-agente` — Criar agente · Engenharia › Criação de ativos
- `/task:verificar-cobertura` — Verificar cobertura · Engenharia › Conversão Palantir
- `/task:registrar-aprendizado-piloto` — Registrar aprendizado do piloto · Engenharia › Criação de ativos
- `/task:encerrar-abstracao-cli` — Encerrar abstração de CLI · Engenharia › Criação de ativos

### Ontologista — `/agente:ontologista`

- `/task:testar-admissao-object` — Testar admissão de Object Type · Engenharia › Ontology
- `/task:testar-state-contract` — Testar State Contract · Engenharia › Ontology
- `/task:testar-function-action` — Testar Function ou Action · Engenharia › Ontology
- `/task:testar-action-contract` — Testar Action Contract · Engenharia › Ontology
- `/task:testar-authority` — Testar authority · Engenharia › Ontology
- `/task:testar-reconciliacao` — Testar reconciliação · Engenharia › Ontology
- `/task:testar-mudanca-ontology` — Testar mudança na Ontology · Engenharia › Ontology
- `/task:testar-revalidacao` — Testar revalidação semântica · Engenharia › Ontology
- `/task:testar-release-action` — Testar release × Action · Conselho › Competência decisória

### Operador de agenda — `/agente:operador-agenda`

- `/task:validar-conexao-agenda` — Validar conexão de agenda · Comercial › Agendamento · Cal.com — agendamento (conexão confirmada; ceiling pendente)
- `/task:consultar-disponibilidade` — Consultar disponibilidade · Comercial › Agendamento · Cal.com — agendamento (conexão confirmada; ceiling pendente)
- `/task:gerir-agendamento` — Gerir agendamento · Comercial › Agendamento · Cal.com — agendamento (conexão confirmada; ceiling pendente)

### Operador de deploy — `/agente:operador-deploy`

- `/task:validar-conexao-deploy` — Validar conexão de deploy · Engenharia › Deployment técnico · Vercel — adaptador de deployment (pendente) · Netlify — adaptador de deployment (pendente)
- `/task:publicar-preview` — Publicar preview · Engenharia › Deployment técnico · Vercel — adaptador de deployment (pendente) · Netlify — adaptador de deployment (pendente)
- `/task:diagnosticar-deployment` — Diagnosticar deployment · Engenharia › Deployment técnico · Vercel — adaptador de deployment (pendente) · Netlify — adaptador de deployment (pendente)

### Operador de inbound — `/agente:operador-inbound`

- `/wf:operacao-inbound` — Operação de inbound · Comercial › Inbound
- `/task:validar-conexao-inbound` — Validar conexão de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `/task:analisar-desempenho-inbound` — Analisar desempenho de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `/task:planejar-operacao-inbound` — Planejar operação de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `/task:preparar-campanha-inbound` — Preparar campanha de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `/task:aplicar-operacao-inbound` — Aplicar operação de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)

### Operador de outbound — `/agente:operador-outbound`

- `/task:validar-conexao-outbound` — Validar conexão de outbound · Comercial › Outbound · Apollo — adaptador de outbound (pendente)
- `/task:pesquisar-prospects-outbound` — Pesquisar prospects de outbound · Comercial › Outbound · Apollo — adaptador de outbound (pendente)
- `/task:enriquecer-prospects-outbound` — Enriquecer prospects de outbound · Comercial › Outbound · Apollo — adaptador de outbound (pendente)

### Revisor de arquitetura — `/agente:revisor-arquitetura`

- `/task:testar-camada` — Testar nova camada · Engenharia › Arquitetura
- `/task:classificar-artifact` — Classificar artifact · Engenharia › Ciclo de vida
- `/task:testar-promocao` — Testar promoção · Engenharia › Ciclo de vida
- `/task:testar-vertical` — Testar composição vertical · Engenharia › Arquitetura
- `/task:testar-nome` — Testar nome e fronteira · Engenharia › Arquitetura
- `/task:testar-divergencia-versoes` — Testar divergência de versões · Conselho › Competência decisória

### Revisor comercial — `/agente:revisor-comercial`

- `/task:avaliar-problema-conta` — Avaliar problema e conta · Comercial › Venda
- `/task:testar-pre-venda` — Testar pré-venda · Comercial › Venda
- `/task:testar-mock` — Testar mock · Comercial › Venda
- `/task:testar-fechamento` — Testar fechamento · Comercial › Venda
- `/task:testar-viabilidade` — Testar viabilidade · Comercial › Venda
- `/task:revisar-conta` — Revisar conta · Comercial › Venda
- `/task:testar-canal` — Testar canal · Comercial › Venda

### Revisor de design — `/agente:revisor-design`

- `/task:testar-peca` — Testar peça · Comercial › Design, apresentação e narrativa
- `/task:testar-interface` — Testar interface · Comercial › Design, apresentação e narrativa
- `/task:testar-elemento-visual` — Testar elemento visual · Comercial › Design, apresentação e narrativa

### Revisor de doutrina — `/agente:revisor-doutrina`

- `/task:testar-simplicidade` — Testar simplicidade · Conselho › Constituição
- `/task:verificar-completude` — Verificar completude · Conselho › Constituição
- `/task:testar-afirmacao` — Testar afirmação estrutural · Conselho › Constituição
- `/task:testar-doutrina` — Testar doutrina · Conselho › Doutrina
- `/task:tratar-excecao` — Tratar exceção doutrinária · Conselho › Doutrina
- `/task:testar-aposta` — Testar aposta longa · Conselho › Doutrina
- `/task:testar-decisao-material` — Testar decisão material · Conselho › Competência decisória

### Revisor de implantação — `/agente:revisor-implantacao`

- `/task:testar-first-loop` — Testar first loop · Campo › Implantação
- `/task:testar-atores` — Testar cobertura de atores · Campo › Implantação
- `/task:testar-prontidao-build` — Testar prontidão para build · Campo › Implantação
- `/task:testar-mudanca-operacional` — Testar mudança operacional · Campo › Implantação
- `/task:testar-prontidao-live` — Testar prontidão para live · Campo › Implantação
- `/task:testar-adoption` — Testar adoption · Campo › Implantação
- `/task:testar-outcome` — Testar outcome · Campo › Implantação
- `/task:testar-encerramento` — Testar encerramento · Campo › Implantação
- `/task:avaliar-trabalho-humano` — Avaliar trabalho humano · Campo › Funções de campo
- `/task:testar-aprendizado` — Testar aprendizado · Campo › Funções de campo
- `/task:testar-operacao-cliente` — Testar operação pelo cliente · Campo › Funções de campo
- `/task:testar-indisponibilidade` — Testar indisponibilidade do Founder · Conselho › Competência decisória

## Handoffs

- `/wf:abstrair-cli` · Engenharia › Criação de ativos → `/wf:criar-capacidade` · Engenharia › Criação de ativos — `HC-ABSTRAIR-CRIAR`

## Conhecimento

### Conselho

- `kb/conselho/constituicao/` — Constituição
- `kb/conselho/doutrina/` — Doutrina
- `kb/conselho/competencia-decisoria/` — Competência decisória

### Comercial

- `kb/comercial/inbound/` — Inbound
- `kb/comercial/agendamento/` — Agendamento
- `kb/comercial/venda/` — Venda
- `kb/comercial/design/` — Design, apresentação e narrativa
- `kb/comercial/outbound/` — Outbound

### Campo

- `kb/campo/implantacao/` — Implantação
- `kb/campo/funcoes/` — Funções de campo

### Engenharia

- `kb/engenharia/arquitetura/` — Arquitetura
- `kb/engenharia/ontologia/` — Ontology
- `kb/engenharia/ciclo-de-vida/` — Ciclo de vida
- `kb/engenharia/deployment/` — Deployment técnico

## Scripts

### Comercial

- `scripts/comercial/calcular-contribuicao.py` — Calcula a contribuição de uma conta ou loop pela fórmula do MAP-GC-07-D.
- `scripts/comercial/sincronizar-design-system.py` — Confere ou atualiza a cópia do DESIGN.md do Orison Design System na KB.

### Engenharia

- `scripts/engenharia/calcular-valor-plano.py` — Calcula cenários de plano sem rede, credenciais ou mutação.
- `scripts/engenharia/conferir-classificacao.py` — Confere a completude de um cartão preenchido de classificação de artifacts.
- `scripts/engenharia/conferir-lexico.py` — Lista suspeitas lexicais para triagem humana, sem alterar arquivos.
- `scripts/engenharia/limpar-artefatos-temporarios.py` — Encerra um dossiê temporário após conferir destinos, registro e gates.
- `scripts/engenharia/registrar-aprendizado-piloto.py` — Registra aprendizado interno do piloto com proveniência conferida.
- `scripts/engenharia/sincronizar-commands.py` — Gera commands e índice de ativos; preserva manuais e verifica pendências.
- `scripts/engenharia/validar-ativos.py` — Valida contratos e referências dos ativos Orison; --listar mostra inventário.
- `scripts/engenharia/verificar-cobertura.py` — Confere IDs, handoffs e destinos de um mapa de conversão Palantir.

<!-- ativos:fim -->
