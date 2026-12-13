# Elpis

Sistema operacional agêntico da Orison. As instruções dos agentes estão em
`AGENTS.md` e a arquitetura em `ARCHITECTURE.md`; este arquivo é o atalho para o
Nobel achar tudo rápido.

## Comece por aqui

| Quando                                        | Command                                                                                   |
| --------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Criar ou mudar um ativo                       | `/wf:criar-capacidade`                                                                    |
| Decidir que forma uma necessidade toma        | `tasks/elpis/criacao/classificar-ativo.md`                                           |
| Propor camada, agente ou mecanismo novo       | `tasks/conselho/constituicao/testar-simplicidade.md`                                      |
| Dar um mecanismo como completo                | `tasks/conselho/constituicao/verificar-completude.md`                                     |
| Levar uma afirmação arquitetural a canon      | `tasks/conselho/constituicao/testar-afirmacao.md`                                         |
| Criar camada ou módulo de topo                | `tasks/engenharia/arquitetura/testar-camada.md`                                           |
| Reaproveitar ou criar um nome                 | `tasks/engenharia/arquitetura/testar-nome.md`                                             |
| Classificar um artifact existente             | `tasks/engenharia/ciclo-de-vida/classificar-artifact.md`                                  |
| Promover material de outra filebase           | `tasks/engenharia/ciclo-de-vida/testar-promocao.md`                                       |
| Modelar uma peça da Ontology de um loop       | `tasks/engenharia/ontologia/testar-admissao-object.md`                                    |
| Delimitar o primeiro loop de um deployment    | `tasks/campo/implantacao/testar-first-loop.md`                                            |
| Declarar adoption ou resultado de um loop     | `tasks/campo/implantacao/testar-adoption.md`, `tasks/campo/implantacao/testar-outcome.md` |
| Decidir se uma atividade humana se automatiza | `tasks/campo/funcoes/avaliar-trabalho-humano.md`                                          |
| Registrar um aprendizado de campo             | `tasks/campo/funcoes/testar-aprendizado.md`                                               |
| Encerrar o Project de um deployment           | `tasks/campo/implantacao/testar-encerramento.md`                                          |

Agente por command (`/agente:{papel}`) entra na conversa com o contexto dele;
sem pedido, ele se apresenta e lista as próprias capacidades.

## Onde está cada coisa

- Como os ativos são criados: `artefatos/diretriz-de-criacao.md`; histórico de
  cada capacidade em `artefatos/registro-de-ativos.md`.
- Tópicos: `artefatos/topicos.yaml`.
- Conversão do Programa Palantir: mapa por unidade em `artefatos/conversao/`;
  fonte em `~/Palantir`.
- Design Systems: catálogo em `~/Orison/Tatico/marketplace-design/catalog.json`;
  Orison 4.9.0 (logo v3 e F17), cursor 1.1.0 (acentos laranja, azul e verde),
  conferidos em 28-11-2026. Normas em `kb/comercial/design/references/systems/`;
  consumo no código em
  `kb/engenharia/arquitetura/references/consumir-design-systems.md`. Tema do
  ambiente deriva dos tokens pelo dotfiles (`theme/temas.toml`).
- Registry de KBs: `kb/_index.yaml`. Integrações:
  `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`.
- Softwares por área (Tech Stack Orison): `artefatos/tech-stack.yaml`; planos em
  `artefatos/contracts/PLANOS_SERVICOS.yaml`.
- Inventário completo, com validação:
  `python3 scripts/engenharia/validar-ativos.py --listar`.

<!-- ativos:inicio — gerado por scripts/engenharia/sincronizar-commands.py; não edite à mão -->

## Ativos por agente

### Arquiteto de ativos — `/agente:arquiteto-ativos`

- `/wf:criar-capacidade` — Criar capacidade · Elpis › Criação de ativos
- `/wf:abstrair-cli` — Abstrair CLI · Elpis › Criação de ativos
- `tasks/elpis/criacao/avaliar-plano-servico.md` — Avaliar plano de serviço · Elpis › Criação de ativos
- `tasks/elpis/criacao/classificar-ativo.md` — Classificar ativo · Elpis › Criação de ativos
- `tasks/elpis/criacao/criar-kb.md` — Criar KB · Elpis › Criação de ativos
- `tasks/elpis/criacao/criar-script.md` — Criar script · Elpis › Criação de ativos
- `tasks/elpis/criacao/criar-task.md` — Criar task · Elpis › Criação de ativos
- `tasks/elpis/criacao/criar-workflow.md` — Criar workflow · Elpis › Criação de ativos
- `tasks/elpis/criacao/criar-agente.md` — Criar agente · Elpis › Criação de ativos
- `tasks/engenharia/conversao/verificar-cobertura.md` — Verificar cobertura · Engenharia › Conversão Palantir
- `tasks/elpis/criacao/registrar-aprendizado-piloto.md` — Registrar aprendizado do piloto · Elpis › Criação de ativos
- `tasks/elpis/criacao/ativar-binding.md` — Ativar binding · Elpis › Criação de ativos
- `tasks/elpis/criacao/encerrar-abstracao-cli.md` — Encerrar abstração de CLI · Elpis › Criação de ativos
- `tasks/elpis/criacao/abstrair-design-system.md` — Abstrair Design System · Elpis › Criação de ativos
- `tasks/elpis/criacao/abstrair-ativo-de-design.md` — Abstrair ativo de design · Elpis › Criação de ativos
- `tasks/comercial/design/montar-peca.md` — Montar peça · Comercial › Design, apresentação e narrativa
- `tasks/engenharia/seguranca/validar-injecao-de-binding.md` — Validar injeção de binding · Engenharia › Segurança · Bitwarden Secrets Manager — injeção por conta de máquina
- `tasks/engenharia/seguranca/validar-conexao-testes-aplicacoes.md` — Validar conexão de testes de aplicações · Engenharia › Segurança · TestSprite — testes de aplicações próprias

### Ontologista — `/agente:ontologista`

- `tasks/engenharia/ontologia/testar-admissao-object.md` — Testar admissão de Object Type · Engenharia › Ontology
- `tasks/engenharia/ontologia/testar-state-contract.md` — Testar State Contract · Engenharia › Ontology
- `tasks/engenharia/ontologia/testar-function-action.md` — Testar Function ou Action · Engenharia › Ontology
- `tasks/engenharia/ontologia/testar-action-contract.md` — Testar Action Contract · Engenharia › Ontology
- `tasks/engenharia/ontologia/testar-authority.md` — Testar authority · Engenharia › Ontology
- `tasks/engenharia/ontologia/testar-reconciliacao.md` — Testar reconciliação · Engenharia › Ontology
- `tasks/engenharia/ontologia/testar-mudanca-ontology.md` — Testar mudança na Ontology · Engenharia › Ontology
- `tasks/engenharia/ontologia/testar-revalidacao.md` — Testar revalidação semântica · Engenharia › Ontology
- `tasks/conselho/competencia-decisoria/testar-release-action.md` — Testar release × Action · Conselho › Competência decisória

### Operador de agenda — `/agente:operador-agenda`

- `tasks/comercial/agendamento/validar-conexao-agenda.md` — Validar conexão de agenda · Comercial › Agendamento · Cal.com — agendamento (operacional)
- `tasks/comercial/agendamento/consultar-disponibilidade.md` — Consultar disponibilidade · Comercial › Agendamento · Cal.com — agendamento (operacional)
- `tasks/comercial/agendamento/gerir-agendamento.md` — Gerir agendamento · Comercial › Agendamento · Cal.com — agendamento (operacional)

### Operador de Controladoria — `/agente:operador-controladoria`

- `tasks/controladoria/financeiro/validar-conexao-financeiro.md` — Validar conexão do Asaas · Controladoria › Financeiro · Asaas — financeiro e NFS-e
- `tasks/controladoria/financeiro/consultar-financeiro.md` — Consultar financeiro · Controladoria › Financeiro · Asaas — financeiro e NFS-e
- `tasks/controladoria/financeiro/operar-financeiro.md` — Operar financeiro sob concessão · Controladoria › Financeiro · Asaas — financeiro e NFS-e
- `tasks/controladoria/contratos/validar-conexao-contratos.md` — Validar conexão do Autentique · Controladoria › Contratos · Autentique — assinatura eletrônica
- `tasks/controladoria/contratos/consultar-contratos.md` — Consultar contratos · Controladoria › Contratos · Autentique — assinatura eletrônica
- `tasks/controladoria/contratos/operar-contratos.md` — Operar contratos sob concessão · Controladoria › Contratos · Autentique — assinatura eletrônica
- `tasks/controladoria/fiscal/atualizar-base-rtc.md` — Atualizar base normativa da Reforma Tributária (RTC) · Controladoria › Fiscal · Receita Federal RTC — base normativa e cálculo de CBS e IBS
- `tasks/controladoria/fiscal/simular-tributacao-rtc.md` — Consultar enquadramento e simular tributação RTC na NFS-e · Controladoria › Fiscal · Receita Federal RTC — base normativa e cálculo de CBS e IBS

### Operador de CRM — `/agente:operador-crm`

- `tasks/comercial/crm/validar-conexao-crm.md` — Validar conexão do CRM · Comercial › CRM · Notion — CRM comercial
- `tasks/comercial/crm/consultar-crm.md` — Consultar CRM · Comercial › CRM · Notion — CRM comercial
- `tasks/comercial/crm/registrar-crm.md` — Registrar CRM · Comercial › CRM · Notion — CRM comercial
- `tasks/comercial/reunioes/validar-conexao-reunioes.md` — Validar conexão de reuniões · Comercial › Reuniões · Fireflies — reuniões comerciais
- `tasks/comercial/reunioes/consultar-reunioes.md` — Consultar reuniões comerciais · Comercial › Reuniões · Fireflies — reuniões comerciais
- `tasks/comercial/crm/consultar-estado-de-envio.md` — Consultar estado de envio · Comercial › CRM · Resend — estado de envio da Orison
- `tasks/comercial/crm/validar-conexao-resend.md` — Validar conexão Resend · Comercial › CRM · Resend — estado de envio da Orison
- `tasks/comercial/crm/validar-conexao-caixa-comercial.md` — Validar conexão da caixa comercial · Comercial › CRM · Hostinger Mail API — caixa comercial da Orison
- `tasks/comercial/crm/consultar-caixa-comercial.md` — Consultar caixa comercial · Comercial › CRM · Hostinger Mail API — caixa comercial da Orison
- `tasks/comercial/crm/organizar-caixa-comercial.md` — Organizar caixa comercial · Comercial › CRM · Hostinger Mail API — caixa comercial da Orison
- `tasks/comercial/crm/enviar-mensagem-comercial.md` — Enviar mensagem comercial · Comercial › CRM · Hostinger Mail API — caixa comercial da Orison

### Operador de deploy — `/agente:operador-deploy`

- `tasks/engenharia/deployment/validar-conexao-deploy.md` — Validar conexão de deploy · Engenharia › Deployment técnico · Vercel — adaptador de deployment · Netlify — adaptador de deployment · Supabase — projeto Orison
- `tasks/engenharia/deployment/publicar-preview.md` — Publicar preview · Engenharia › Deployment técnico · Vercel — adaptador de deployment · Netlify — adaptador de deployment
- `tasks/engenharia/deployment/diagnosticar-deployment.md` — Diagnosticar deployment · Engenharia › Deployment técnico · Vercel — adaptador de deployment · Netlify — adaptador de deployment
- `tasks/engenharia/infraestrutura/validar-conexao-infraestrutura.md` — Validar conexão de infraestrutura · Engenharia › Infraestrutura · Hostinger — infraestrutura da conta própria · Cloudflare — borda da conta própria
- `tasks/engenharia/infraestrutura/configurar-vps.md` — Configurar VPS · Engenharia › Infraestrutura · Hostinger — infraestrutura da conta própria
- `tasks/engenharia/versionamento/validar-conexao-versionamento.md` — Validar conexão de versionamento · Engenharia › Versionamento · GitHub — versionamento da conta própria

### Operador de design 3D — `/agente:operador-design-3d`

- `tasks/engenharia/digitaltwin/projetar-cena-3d.md` — Projetar cena 3D · Engenharia › Digital Twin e interfaces 3D
- `tasks/engenharia/digitaltwin/construir-interface-3d.md` — Construir interface 3D · Engenharia › Digital Twin e interfaces 3D
- `tasks/engenharia/digitaltwin/otimizar-motor-3d.md` — Otimizar motor 3D · Engenharia › Digital Twin e interfaces 3D
- `tasks/engenharia/digitaltwin/auditar-interface-3d.md` — Auditar interface 3D · Engenharia › Digital Twin e interfaces 3D

### Operador de engenharia reversa — `/agente:operador-engenharia-reversa`

- `/wf:investigar-alvo` — Investigar alvo · Engenharia › Engenharia reversa
- `tasks/engenharia/engenharia-reversa/validar-conexao-rea.md` — Validar conexão com o REA · Engenharia › Engenharia reversa · REA — engenharia reversa local
- `tasks/engenharia/engenharia-reversa/delimitar-alvo.md` — Delimitar alvo · Engenharia › Engenharia reversa · REA — engenharia reversa local
- `tasks/engenharia/engenharia-reversa/analisar-artefato.md` — Analisar artefato · Engenharia › Engenharia reversa · REA — engenharia reversa local
- `tasks/engenharia/engenharia-reversa/observar-execucao.md` — Observar execução · Engenharia › Engenharia reversa · REA — engenharia reversa local
- `tasks/engenharia/engenharia-reversa/comparar-versoes.md` — Comparar versões · Engenharia › Engenharia reversa · REA — engenharia reversa local
- `tasks/engenharia/engenharia-reversa/consolidar-achados.md` — Consolidar achados · Engenharia › Engenharia reversa · REA — engenharia reversa local

### Operador de inbound — `/agente:operador-inbound`

- `/wf:operacao-inbound` — Operação de inbound · Comercial › Inbound
- `tasks/comercial/inbound/validar-conexao-inbound.md` — Validar conexão de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `tasks/comercial/inbound/analisar-desempenho-inbound.md` — Analisar desempenho de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `tasks/comercial/inbound/planejar-operacao-inbound.md` — Planejar operação de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `tasks/comercial/inbound/preparar-campanha-inbound.md` — Preparar campanha de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)
- `tasks/comercial/inbound/aplicar-operacao-inbound.md` — Aplicar operação de inbound · Comercial › Inbound · Meta Ads — inbound Orison (pendente)

### Operador de outbound — `/agente:operador-outbound`

- `tasks/comercial/outbound/montar-shortlist-outbound.md` — Montar shortlist de contas para outbound · Comercial › Outbound · Receita CNPJ e BrasilAPI — fontes públicas de cadastro · Overture Maps Places — base pública de lugares · Apify — Google Maps Scraper para descoberta complementar · Sites corporativos — leitura de contatos publicados · Notion — CRM comercial
- `tasks/comercial/outbound/pesquisar-conta-pre-reuniao.md` — Pesquisar conta antes da reunião · Comercial › Outbound · Receita CNPJ e BrasilAPI — fontes públicas de cadastro · Overture Maps Places — base pública de lugares · Sites corporativos — leitura de contatos publicados · Notion — CRM comercial · Apify — Google Maps Scraper para descoberta complementar · Google Places API (New) — localização comercial (pendente) · Apollo — adaptador de outbound (operacional)
- `tasks/comercial/outbound/validar-conexao-outbound.md` — Validar conexão de outbound · Comercial › Outbound · Apollo — adaptador de outbound (operacional)
- `tasks/comercial/outbound/pesquisar-prospects-outbound.md` — Pesquisar prospects de outbound · Comercial › Outbound · Apollo — adaptador de outbound (operacional)
- `tasks/comercial/outbound/enriquecer-prospects-outbound.md` — Enriquecer prospects de outbound · Comercial › Outbound · Apollo — adaptador de outbound (operacional)
- `tasks/comercial/outbound/atualizar-base-cnpj.md` — Atualizar base CNPJ · Comercial › Outbound · Receita CNPJ e BrasilAPI — fontes públicas de cadastro
- `tasks/comercial/outbound/buscar-empresas-cnpj.md` — Buscar empresas por cadastro CNPJ · Comercial › Outbound · Receita CNPJ e BrasilAPI — fontes públicas de cadastro
- `tasks/comercial/outbound/consultar-quadro-proprietario.md` — Consultar quadro proprietário · Comercial › Outbound · Receita CNPJ e BrasilAPI — fontes públicas de cadastro
- `tasks/comercial/outbound/validar-conexao-places.md` — Validar conexão Google Places · Comercial › Outbound · Google Places API (New) — localização comercial (pendente)
- `tasks/comercial/outbound/localizar-empresa-places.md` — Localizar empresa no Google Places · Comercial › Outbound · Google Places API (New) — localização comercial (pendente)

### Revisor de arquitetura — `/agente:revisor-arquitetura`

- `tasks/engenharia/arquitetura/testar-camada.md` — Testar nova camada · Engenharia › Arquitetura
- `tasks/engenharia/ciclo-de-vida/classificar-artifact.md` — Classificar artifact · Engenharia › Ciclo de vida
- `tasks/engenharia/ciclo-de-vida/testar-promocao.md` — Testar promoção · Engenharia › Ciclo de vida
- `tasks/engenharia/arquitetura/testar-vertical.md` — Testar composição vertical · Engenharia › Arquitetura
- `tasks/engenharia/arquitetura/testar-nome.md` — Testar nome e fronteira · Engenharia › Arquitetura
- `tasks/conselho/competencia-decisoria/testar-divergencia-versoes.md` — Testar divergência de versões · Conselho › Competência decisória

### Revisor comercial — `/agente:revisor-comercial`

- `tasks/comercial/venda/avaliar-problema-conta.md` — Avaliar problema e conta · Comercial › Venda
- `tasks/comercial/valor-do-problema/estimar-valor-problema.md` — Estimar valor do problema · Comercial › Valor do problema
- `tasks/comercial/venda/testar-pre-venda.md` — Testar pré-venda · Comercial › Venda
- `tasks/comercial/venda/testar-mock.md` — Testar mock · Comercial › Venda
- `tasks/comercial/venda/testar-fechamento.md` — Testar fechamento · Comercial › Venda
- `tasks/comercial/venda/testar-viabilidade.md` — Testar viabilidade · Comercial › Venda
- `tasks/comercial/venda/revisar-conta.md` — Revisar conta · Comercial › Venda
- `tasks/comercial/venda/testar-canal.md` — Testar canal · Comercial › Venda

### Revisor de design — `/agente:revisor-design`

- `tasks/comercial/design/testar-peca.md` — Testar peça · Comercial › Design, apresentação e narrativa
- `tasks/comercial/design/testar-interface.md` — Testar interface · Comercial › Design, apresentação e narrativa
- `tasks/comercial/design/testar-elemento-visual.md` — Testar elemento visual · Comercial › Design, apresentação e narrativa

### Revisor de doutrina — `/agente:revisor-doutrina`

- `tasks/conselho/constituicao/testar-simplicidade.md` — Testar simplicidade · Conselho › Constituição
- `tasks/conselho/constituicao/verificar-completude.md` — Verificar completude · Conselho › Constituição
- `tasks/conselho/constituicao/testar-afirmacao.md` — Testar afirmação estrutural · Conselho › Constituição
- `tasks/conselho/doutrina/testar-doutrina.md` — Testar doutrina · Conselho › Doutrina
- `tasks/conselho/doutrina/tratar-excecao.md` — Tratar exceção doutrinária · Conselho › Doutrina
- `tasks/conselho/doutrina/testar-aposta.md` — Testar aposta longa · Conselho › Doutrina
- `tasks/conselho/competencia-decisoria/testar-decisao-material.md` — Testar decisão material · Conselho › Competência decisória

### Revisor de implantação — `/agente:revisor-implantacao`

- `tasks/campo/implantacao/testar-first-loop.md` — Testar first loop · Campo › Implantação
- `tasks/campo/implantacao/testar-atores.md` — Testar cobertura de atores · Campo › Implantação
- `tasks/campo/implantacao/testar-prontidao-build.md` — Testar prontidão para build · Campo › Implantação
- `tasks/campo/implantacao/testar-mudanca-operacional.md` — Testar mudança operacional · Campo › Implantação
- `tasks/campo/implantacao/testar-prontidao-live.md` — Testar prontidão para live · Campo › Implantação
- `tasks/campo/implantacao/testar-adoption.md` — Testar adoption · Campo › Implantação
- `tasks/campo/implantacao/testar-outcome.md` — Testar outcome · Campo › Implantação
- `tasks/campo/implantacao/testar-encerramento.md` — Testar encerramento · Campo › Implantação
- `tasks/campo/funcoes/avaliar-trabalho-humano.md` — Avaliar trabalho humano · Campo › Funções de campo
- `tasks/campo/funcoes/testar-aprendizado.md` — Testar aprendizado · Campo › Funções de campo
- `tasks/campo/funcoes/testar-operacao-cliente.md` — Testar operação pelo cliente · Campo › Funções de campo
- `tasks/conselho/competencia-decisoria/testar-indisponibilidade.md` — Testar indisponibilidade do Founder · Conselho › Competência decisória

### Técnico Elpis — `/agente:tecnico-elpis`

- `/wf:manter-saude` — Manter a saúde da Elpis · Elpis › Saúde do harness
- `tasks/elpis/saude/jardinar-saude.md` — Jardinar a saúde da Elpis · Elpis › Saúde do harness

## Handoffs

- `/wf:abstrair-cli` · Elpis › Criação de ativos → `/wf:criar-capacidade` · Elpis › Criação de ativos — `HC-ABSTRAIR-CRIAR`

## Conhecimento

### Conselho

- `kb/conselho/constituicao/` — Constituição
- `kb/conselho/doutrina/` — Doutrina
- `kb/conselho/competencia-decisoria/` — Competência decisória

### Comercial

- `kb/comercial/inbound/` — Inbound
- `kb/comercial/agendamento/` — Agendamento
- `kb/comercial/crm/` — CRM comercial
- `kb/comercial/reunioes/` — Reuniões comerciais
- `kb/comercial/venda/` — Venda
- `kb/comercial/valor-do-problema/` — Valor do problema
- `kb/comercial/design/` — Design, apresentação e narrativa
- `kb/comercial/outbound/` — Outbound

### Campo

- `kb/campo/implantacao/` — Implantação
- `kb/campo/funcoes/` — Funções de campo

### Controladoria

- `kb/controladoria/financeiro/` — Asaas na Controladoria
- `kb/controladoria/contratos/` — Autentique na Controladoria
- `kb/controladoria/fiscal/` — Reforma Tributária (RTC) na Controladoria

### Engenharia

- `kb/engenharia/arquitetura/` — Arquitetura
- `kb/engenharia/ontologia/` — Ontology
- `kb/engenharia/ciclo-de-vida/` — Ciclo de vida
- `kb/engenharia/versionamento/` — Versionamento
- `kb/engenharia/infraestrutura/` — Infraestrutura
- `kb/engenharia/deployment/` — Deployment técnico
- `kb/engenharia/seguranca/` — Segurança
- `kb/engenharia/digitaltwin/` — Digital Twin e interfaces 3D
- `kb/engenharia/engenharia-reversa/` — Engenharia reversa

## Scripts

### Comercial

- `scripts/comercial/apify.py` — Descoberta complementar de estabelecimentos no Apify, com teto em USD.
- `scripts/comercial/caixa-comercial.py` — Lê e organiza uma caixa própria na origem https://api.mail.hostinger.com.
- `scripts/comercial/calcular-contribuicao.py` — Calcula a contribuição de uma conta ou loop pela fórmula do MAP-GC-07-D.
- `scripts/comercial/calcular-valor-problema.py` — Calcula o valor do problema por cadeia causal e reconcilia snapshots.
- `scripts/comercial/cnpj.py` — Inteligência comercial B2B e quadro proprietário de contas-alvo.
- `scripts/comercial/crm.py` — Lê e registra o CRM da Orison nos três data sources fixos do Notion.
- `scripts/comercial/locais.py` — Localiza uma conta B2B pela Places API (New), com máscaras e SKUs fixos.
- `scripts/comercial/lugares.py` — Publica e consulta um recorte local de Overture Maps Places.
- `scripts/comercial/prospeccao.py` — Monta shortlist e lista de ligação locais e registra contas no CRM por CNPJ.
- `scripts/comercial/resend.py` — Lê metadados do Resend no domínio aprovado, sem persistir conteúdo.
- `scripts/comercial/reunioes.py` — Lê reuniões próprias no Fireflies por queries fixas, sem persistir conteúdo.
- `scripts/comercial/sincronizar-design-system.py` — Confere ou atualiza as cópias dos DESIGN.md do catálogo de Design Systems na KB.
- `scripts/comercial/sites.py` — Lê a home e até duas páginas de contato de um site corporativo público.

### Controladoria

- `scripts/controladoria/asaas.py` — Consulta a conta própria no Asaas e executa cobranças, recorrência e NFS-e.
- `scripts/controladoria/autentique.py` — Consulta documentos e signatários e prepara envios por e-mail no Autentique.
- `scripts/controladoria/rtc.py` — Enquadramento e simulação de CBS e IBS da Reforma Tributária (RTC) na NFS-e.

### Engenharia

- `scripts/engenharia/calcular-valor-plano.py` — Calcula cenários de plano sem rede, credenciais ou mutação.
- `scripts/engenharia/checar-saude.py` — Checa a saúde da Elpis: estrutura, referências, frescor, contexto, memória e resíduos.
- `scripts/engenharia/conferir-classificacao.py` — Confere a completude de um cartão preenchido de classificação de artifacts.
- `scripts/engenharia/conferir-evidencia.py` — Confere um pacote de evidência do REA e o relatório que o cita.
- `scripts/engenharia/conferir-lexico.py` — Lista suspeitas lexicais para triagem humana, sem alterar arquivos.
- `scripts/engenharia/conferir-rea.py` — Confere a versão do REA e diz que rotas de análise funcionam nesta máquina.
- `scripts/engenharia/conferir-recibo.py` — Confere a integridade atual das unidades no recibo de uma ficha.
- `scripts/engenharia/elpis.py` — Comando único da Elpis: painel, saúde, validação, inventário, sincronização e diagnóstico.
- `scripts/engenharia/ensaiar-falhas.py` — Ensaia a matriz de falhas da linha de criação numa cópia da instância.
- `scripts/engenharia/identificar-alvo.py` — Identifica um alvo de engenharia reversa antes de qualquer ferramenta abri-lo.
- `scripts/engenharia/limpar-artefatos-temporarios.py` — Encerra um dossiê temporário após conferir destinos, registro e gates.
- `scripts/engenharia/registrar-aprendizado-piloto.py` — Registra aprendizado interno do piloto com proveniência conferida.
- `scripts/engenharia/rodar-canarios.py` — Roda o corpus de canários da linha e mede troca de modelo e retirada de componente.
- `scripts/engenharia/sincronizar-commands.py` — Gera commands e índice de ativos; preserva manuais e verifica pendências.
- `scripts/engenharia/supabase-deployment.py` — Consulta somente o projeto Supabase próprio identificado no atestado protegido.
- `scripts/engenharia/testes-aplicacoes.py` — Lê metadados TestSprite do workspace e projeto sintético atestados.
- `scripts/engenharia/validar-ativos.py` — Valida contratos e referências dos ativos Orison; --listar mostra inventário.
- `scripts/engenharia/verificar-cobertura.py` — Confere IDs, handoffs e destinos de um mapa de conversão Palantir.

<!-- ativos:fim -->
