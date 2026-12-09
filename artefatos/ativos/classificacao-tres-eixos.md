# Classificação de artifacts · ativos internos da Elpis

Cartão `artefatos/templates/ciclo-de-vida/artifact-classification.md` preenchido
à mão para os próprios ativos da Elpis: o primeiro caso real do Artifact
Classification Gate (PG-GA-06-01), com o Integration Boundary Gate (PG-GA-06-04)
onde há ligação com lifecycle externo. Decisão do Nobel em 24-10-2026:
classificar agora, por grupo e com evidência; o campo por ativo no frontmatter
fica adiado (gatilho na diretriz de criação). Nenhum ativo é representação
customer-specific, então o PG-GA-06-03 não se aplica a nenhum grupo.

## Contexto

- Contexto: ativos internos, repositório da Elpis no workspace antigo
  (Umbrella), que saiu da máquina (commit da DR-06)
- Classificado por / em: Claude Code, sessão do Nobel · 24-10-2026

Leitura comum a todos os grupos: o execution principal é o Nobel; a identidade
de um agente não é principal (DC-GA-057). "Mantém" nomeia o papel que faz a
manutenção por delta, pela camada de criação, dentro dessa sessão.

## Artifacts

### 1 · Conhecimento

- Paths: `kb/` (dez domínios), `kb/_index.yaml`
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: o Nobel, Founder que aprovou o Gate A; o canon ratificado
  será da Ontology em código
- Operational authority: o Nobel
- Mantém tecnicamente: `arquiteto-ativos` (`criar-kb`)
- Absorve incompatibilidade e external change: `arquiteto-ativos`, no delta
  contra a fonte e, depois, contra o canon
- Decide deprecation: o Nobel
- Specificity: SEM RESPOSTA — duplicação, abstração ausente e dívida não
  examinadas nesta classificação
- Binding: NÃO SE APLICA
- Evidência: `source` e `canon: pendente` em `kb/_index.yaml`; seções "Orison
  Ontology" e "Conversão Palantir" do `AGENTS.md`

### 2 · Gates de leitura, agentes revisores e cartões

- Paths: tasks com `effect: read` em `tasks/conselho/`, `tasks/comercial/`,
  `tasks/campo/`, `tasks/engenharia/{arquitetura,ontologia,ciclo-de-vida}/`;
  `.claude/agents/{revisor-doutrina,revisor-arquitetura,revisor-implantacao,ontologista,revisor-comercial,revisor-design}.md`;
  `artefatos/templates/{ontologia,implantacao,ciclo-de-vida,venda,design,competencia-decisoria}/`;
  o script de cálculo que um gate chama (`scripts/comercial/`)
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: o Nobel
- Operational authority: o Nobel, que carrega o agente na sessão
- Mantém tecnicamente: `arquiteto-ativos` (`criar-task`, `criar-agente`)
- Absorve incompatibilidade e external change: `arquiteto-ativos` e o validador
- Decide deprecation: o Nobel
- Specificity: SEM RESPOSTA — duplicação, abstração ausente e dívida não
  examinadas nesta classificação
- Binding: NÃO SE APLICA ao conteúdo; o formato do arquivo de agente pertence à
  ligação com o runtime (grupo 8)
- Evidência: envelopes de authority dos agentes (rights READ · PROPOSE);
  `effect: read` no frontmatter; regras 6 dos READMEs dos cartões: o cartão
  preenchido de um cliente pertence ao deployment e é Customer Instantiation,
  não este grupo

### 3 · Camada de criação e registros de engenharia

- Paths: `.claude/agents/arquiteto-ativos.md`, `tasks/elpis/criacao/`,
  `workflows/elpis/criacao/`, `scripts/engenharia/` (exceto a cobertura,
  grupo 6), os moldes (`kb/_template/`, `tasks/_template/`,
  `workflows/template/`, `artefatos/templates/_TEMPLATE-*`),
  `artefatos/diretriz-de-criacao.md`, `artefatos/contracts/`,
  `artefatos/topicos.yaml`, `artefatos/registro-de-ativos.md`, `AGENTS.md`,
  `ARCHITECTURE.md`, `README.md`
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: o Nobel (tópicos, regras, aprovação de ativos)
- Operational authority: o Nobel
- Mantém tecnicamente: `arquiteto-ativos`, lifecycle owner declarado da diretriz
  (decisão de 20-10-2026)
- Absorve incompatibilidade e external change: `arquiteto-ativos`, com o
  validador e os testes
- Decide deprecation: o Nobel
- Specificity: SEM RESPOSTA — a divergência com a cópia do repositório anterior (abaixo)
  não foi examinada; pode ser A, D ou E
- Binding: NÃO SE APLICA
- Evidência: linha "Lifecycle owner" da diretriz; entrada de 19-10-2026 do
  registro de ativos (promoção da camada de criação)
- Observação: a camada nasceu em `<repositório-anterior>` e foi promovida em 19-10-2026. A
  cópia anterior segue lá (`<repositório-anterior>/artefatos/diretriz-de-criacao.md`,
  `<repositório-anterior>/tasks/criar-*.md`, só nomes conferidos) e divergiu da da Elpis.
  São duas obrigações paralelas sob a mesma Orison (F-GA-06-28, MC-06-009).
  Decisão do Nobel em 25-10-2026: as duas seguem em paralelo, porque o contexto
  do repositório anterior é outro

### 4 · Registros provisórios de decisão

- Paths: `artefatos/decisoes-doutrina.md` e o caderno de decisões de design,
  removido (o histórico fica no git)
- Eixo A · B · C: Representation/State · Temporary/Deployment-specific ·
  Temporary Deployment Owner
- Semantic authority: o Nobel, que aprova cada entrada
- Operational authority: o Nobel
- Mantém tecnicamente: a conversa principal grava, com o APPROVE do Nobel
- Absorve incompatibilidade e external change: SEM RESPOSTA até a migração
- Decide deprecation: o Nobel, ao migrar o registro para a Ontology em código
- Specificity: NÃO SE APLICA — registro único, sem cópia nem variante
- Binding: NÃO SE APLICA
- Evidência: cabeçalho do registro ("abrigar o registro aqui até a migração", decisão
  de 20-10-2026). O registro guarda decisões institucionais, que pertencem à
  authority de conhecimento da Ontology em código
  (`AGENTS.md`); por isso o papel é Representation/State e o escopo,
  temporário. O caderno de design (30-10-2026) entra pelo mesmo motivo: o
  próprio arquivo diz que não é canon e que a decisão ratificada vai à
  Ontology em código

### 5 · Gates que preparam entradas do registro

- Paths: `tasks/conselho/doutrina/tratar-excecao.md`,
  `tasks/conselho/doutrina/testar-aposta.md` (`effect: write`)
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: o Nobel
- Operational authority: o Nobel; a gravação depende do APPROVE dele
- Mantém tecnicamente: `arquiteto-ativos` (`criar-task`)
- Absorve incompatibilidade e external change: `arquiteto-ativos`; a migração do
  registro muda o alvo da escrita, não aposenta as tasks
- Decide deprecation: o Nobel
- Specificity: SEM RESPOSTA — não examinada nesta classificação
- Binding: NÃO SE APLICA
- Evidência: Action Contract de cada task, com o registro como alvo da escrita;
  os gates (PG-GA-01-03, PG-GA-01-05) valem além do registro provisório

### 6 · Conversão Palantir

- Paths: `artefatos/conversao/`, `tasks/engenharia/conversao/`,
  `scripts/engenharia/verificar-cobertura.py`
- Eixo A · B · C: Tooling/Deployment · Temporary/Deployment-specific · Temporary
  Deployment Owner
- Semantic authority: o Nobel
- Operational authority: o Nobel
- Mantém tecnicamente: `arquiteto-ativos`
- Absorve incompatibilidade e external change: `arquiteto-ativos`
- Decide deprecation: o Nobel; a saída já está decidida para o fim da conversão
- Specificity: SEM RESPOSTA — não examinada nesta classificação
- Binding: NÃO SE APLICA
- Evidência: `AGENTS.md`, "Mapas de conversão e ferramentas de conversão são
  intermediários: saem quando a conversão terminar"; subtópico `conversao` em
  `artefatos/topicos.yaml`

### 7 · Notas de extração do AIOX

- Paths: a avaliação do AIOX e a nota do padrão SYNAPSE, ambas removidas (o
  histórico fica no git)
- Eixo A · B · C: Tooling/Deployment · Temporary/Deployment-specific · Temporary
  Deployment Owner
- Semantic authority: o Nobel
- Operational authority: NÃO SE APLICA
- Mantém tecnicamente: `arquiteto-ativos`
- Absorve incompatibilidade e external change: NÃO SE APLICA; a instância
  AIOX saiu da máquina, e a fonte disponível é o histórico do git
- Decide deprecation: o Nobel, quando a `elpis-core` absorver os padrões
- Specificity: NÃO SE APLICA — duas notas de assuntos distintos, sem cópia nem
  variante
- Binding: NÃO É BINDING; as notas citam a instância, não se ligam a ela
- Evidência: seção "Núcleo e AIOX" do `AGENTS.md` ("serve só para extrair
  padrões")

### 8 · Ligações com os runtimes (Claude Code e Codex)

- Paths (por aspecto do binding, DC-GA-120): superfícies que o runtime lê
  (`.claude/commands/`, `.claude/settings.json`, `.claude/CLAUDE.md`,
  `.codex/agents/`, `.codex/config.toml` e o formato dos arquivos de agente:
  pasta plana, campos do frontmatter); mapping (`.codex/tools/convert-*.cjs` e o
  gerador `scripts/engenharia/sincronizar-commands.py`, do grupo 3);
  reconciliação (`.codex/tools/audit-codex-parity.cjs`)
- Eixo A · B · C: Access/Integration · External Binding · External/System Owner,
  para o runtime; o mapping e a reconciliação seguem com o binding steward
- Semantic authority: o Nobel, sobre o conteúdo projetado
- Operational authority: o Nobel
- Mantém tecnicamente: `arquiteto-ativos` (geradores, conversores e auditoria de
  paridade)
- Absorve incompatibilidade e external change: `arquiteto-ativos`, quando o
  runtime muda
- Decide deprecation: o Nobel; o comportamento do runtime é do fornecedor
- Specificity: B · necessary integration — binding local sobre conteúdo
  compartilhado; o conversor existe porque os dois runtimes leem formatos
  diferentes
- Binding (PG-GA-06-04): É BINDING. (1) liga a Elpis a runtimes com lifecycle
  próprio; (2) Claude Code e Codex existem e mudam separadamente; (3) config e
  autenticação são de cada runtime; (4) falha atravessa a boundary, e a
  reconciliação é a auditoria de paridade. Dono do sistema externo: Anthropic
  (Claude Code) e OpenAI (Codex). Binding steward: `arquiteto-ativos`.
  Credencial: a da sessão do principal, nenhuma no repositório
- Evidência: seção "Codex" do `AGENTS.md`; tabela "Onde cada ativo vive" ("Flat:
  subpastas não são escaneadas", mudança externa já absorvida);
  `.codex/README.md`, "Arquivos nativos"

### 8b · Espelhos e shims fora da descoberta

- Paths: `.codex/commands/`, `.codex/skills/`
- Eixo A · B · C: Tooling/Deployment · SEM RESPOSTA · SEM RESPOSTA
- Semantic authority: o Nobel, sobre o conteúdo espelhado
- Operational authority: o Nobel
- Mantém tecnicamente: `arquiteto-ativos`, pelos conversores que os geram
- Absorve incompatibilidade e external change: SEM RESPOSTA
- Decide deprecation: o Nobel; os shims `/prompts:*` saíram em 09-11-2026
- Specificity: SEM RESPOSTA — não examinada nesta classificação
- Binding (PG-GA-06-04): SEM EVIDÊNCIA de consumo pelo runtime: o
  `.codex/README.md` diz que `commands/` não é path de descoberta, e que
  `skills/` é espelho
- Evidência: `.codex/README.md`, "Espelhos e compatibilidade"

### 9 · Skills de terceiros

- Paths: `.claude/skills/mcp-builder/`, `.claude/skills/skill-creator/`. O
  artifact classificado é a cópia local; a skill de origem tem o lifecycle da
  autora, e o espelho em `.codex/skills/` está no grupo 8b
- Eixo A · B · C: Tooling/Deployment · SEM RESPOSTA · SEM RESPOSTA
- Semantic authority: na origem, Anthropic, autora, sob a licença de cada skill;
  sobre a adoção e a adaptação da cópia local, SEM RESPOSTA
- Operational authority: o Nobel
- Mantém tecnicamente: SEM RESPOSTA — não há quem atualize a cópia
- Absorve incompatibilidade e external change: SEM RESPOSTA
- Decide deprecation: o Nobel
- Specificity: SEM RESPOSTA — não examinada nesta classificação
- Binding: NÃO É BINDING; é cópia empacotada, sem ligação viva com a origem
- Evidência: `LICENSE.txt` de cada skill; registro de ativos de 19-10-2026
  ("skills da Anthropic que vieram no mesmo pacote")
- Observação: o uso compartilhado não demonstra escopo, e ninguém assumiu o
  lifecycle da cópia; por isso os eixos B e C ficam sem resposta. É packaged
  reuse de terceiro sem maintenance footprint explícito (MC-06-009). Decisão do
  Nobel em 25-10-2026: ficam como estão

### 10 · Operação de deployment técnico

- Paths: `.claude/agents/operador-deploy.md`, `tasks/engenharia/deployment/`
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: Nobel, sobre a capacidade técnica da Orison
- Operational authority: Nobel ou principal delegado no binding concreto
- Mantém tecnicamente: `arquiteto-ativos`, pelas tasks nativas de criação
- Absorve incompatibilidade e external change: `arquiteto-ativos`, com revisão
  dos adaptadores e limites de operação
- Decide deprecation: Nobel
- Specificity: A — mecanismo comum de deployment; diferenças de fornecedor ficam
  nas referências, sem separar agente por marca
- Binding: NÃO É BINDING; os contratos de conta ficam nas entradas abaixo
- Evidência: ficha aprovada e nomenclatura corrigida pelo Nobel em 08-11-2026;
  agente, tasks e KB de deployment. Unidade NOVO aciona a classificação
  individual em `artifact-classification`; os grupos anteriores permanecem
- Observação: KB no grupo 1; abstração e limpeza no grupo 3; projeções do agente
  no grupo 8. Deployment técnico não ocupa os gates de campo

### 11 · Bindings pendentes de serviços

- Paths: `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`, entradas
  `vercel-deployment`, `netlify-deployment`, `apollo-outbound` e
  `calcom-agendamento` e `meta-inbound-orison`
- Eixo A · B · C: Access/Integration · External Binding · SEM RESPOSTA
- Semantic authority: Nobel sobre adoção; autoridade contratual da conta ainda
  não comprovada
- Operational authority: SEM RESPOSTA — depende de conta e delegação
- Mantém tecnicamente: SEM RESPOSTA — binding steward ainda não confirmado
- Absorve incompatibilidade e external change: SEM RESPOSTA para o binding;
  `arquiteto-ativos` mantém apenas os ativos internos
- Decide deprecation: Nobel sobre o registro interno; conta depende do titular
- Specificity: SEM RESPOSTA — não existe instância de conta validada
- Binding: É BINDING; dono do sistema externo: fornecedor Vercel/Netlify/Apollo/Cal.com/Meta,
  titular da conta PENDENTE; binding steward: PENDENTE
- Evidência: instalação local e ajuda versionada, sem comprovação de conta,
  ownership, autenticação ou alcance de credencial; ceiling PENDENTE bloqueia
  chamadas externas. Registro declarativo não significa binding operacional

### 12 · Outbound operacional

- Paths: `.claude/agents/operador-outbound.md`, `tasks/comercial/outbound/`
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: Nobel, decisão 1A de 09-11-2026
- Operational authority: Nobel ou principal delegado no binding comprovado
- Mantém tecnicamente: arquiteto-ativos pelas tasks de criação
- Absorve incompatibilidade e external change: arquiteto-ativos nos adaptadores
- Decide deprecation: Nobel
- Specificity: A — função comercial comum, sem agente por fornecedor
- Binding: NÃO É BINDING; contrato Apollo classificado no grupo 11
- Evidência: ficha aprovada; três tasks, envelope e KB; ceiling ainda PENDENTE
- Observação: KB no grupo 1; cálculo e avaliação de planos no grupo 3;
  PLANOS_SERVICOS.yaml é contrato documental mantido, não telemetria nem saldo

### 13 · Agendamento comercial

- Paths: `.claude/agents/operador-agenda.md`, `tasks/comercial/agendamento/`
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: Nobel, decisão 1A de 09-11-2026
- Operational authority: Nobel ou principal delegado no binding comprovado
- Mantém tecnicamente: arquiteto-ativos pelas tasks nativas de criação
- Absorve incompatibilidade e external change: arquiteto-ativos nos adaptadores
- Decide deprecation: Nobel
- Specificity: A — função comercial; fornecedor é adaptador
- Binding: NÃO É BINDING; contrato Cal.com no grupo 11
- Evidência: ficha 1A e substituição 2A aprovadas; KB, três tasks e envelope;
  conta não validada, ceiling PENDENTE. KB no grupo 1 e projeção no grupo 8.

### 14 · Inbound operacional

- Paths: `.claude/agents/operador-inbound.md`, `tasks/comercial/inbound/`,
  `workflows/comercial/inbound/`
- Eixo A · B · C: Tooling/Deployment · Shared Orison Mechanism · Orison Shared
  Lifecycle
- Semantic authority: Nobel, ficha e nomenclatura de 10-11-2026
- Operational authority: Nobel, sem delegação de conta implícita
- Mantém tecnicamente: arquiteto-ativos pelas tasks nativas de criação
- Absorve incompatibilidade e external change: arquiteto-ativos nos ativos
- Decide deprecation: Nobel
- Specificity: A — tooling interno de aquisição, adaptador separado do papel
- Binding: NÃO É BINDING; Meta declarativo pendente no grupo 11
- Evidência: ficha aprovada; ajuda local, sem BM ou operação remota. Inspiração
  no repositório anterior não é promoção de regra de cliente nem Domain Pattern validado.
- Observação: KB grupo 1, projeções grupo 8; outbound renomeia grupo 12 sem
  ampliar escopo a envio ou CRM.

## Decisões de lifecycle ligadas

| Artifact | Cartão de lifecycle ownership | Decisão                                  |
| -------- | ----------------------------- | ---------------------------------------- |
| 3        | nenhum                        | promoção de 19-10-2026, anterior à DR-06 |

## O que a classificação mostrou

Os ativos não são uniformes: há um registro temporário com papel de
Representation/State (4), dois grupos temporários (6 e 7), uma ligação viva com
runtimes externos (8), espelhos sem consumo demonstrado (8b) e três pontos com
cópia paralela ou sem mantenedor (3, 9 e o husky). O Nobel decidiu os três em
25-10-2026: a cópia do repositório anterior segue em paralelo, as skills ficam como estão,
e o husky saiu do repositório (`package.json`, `package-lock.json`, `.husky/`, o
`node_modules` local e o `core.hooksPath` do Git). A specificity ficou sem exame
na maior parte dos grupos: duplicação, abstração ausente e dívida pedem leitura
do conteúdo, que esta classificação não fez.

## Proveniência do cartão

- Fontes consultadas: `git ls-files`, `AGENTS.md`,
  `artefatos/diretriz-de-criacao.md`, `artefatos/registro-de-ativos.md`,
  `artefatos/decisoes-doutrina.md`, `kb/_index.yaml`, `.codex/README.md`,
  `.husky/pre-commit` (antes da remoção), nomes de arquivo em `<repositório-anterior>/`
- Dados fictícios: NÃO
