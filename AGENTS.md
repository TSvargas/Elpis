# Elpis — instruções do repositório

A Elpis é o sistema operacional agêntico da Orison: módulo único, sem divisão
departamental. `AGENTS.md` é canônico para Claude Code e Codex;
`.claude/CLAUDE.md` apenas o importa. Consulte `ARCHITECTURE.md` ao analisar
arquitetura e paths.

## Execução e camadas

Siga `~/dotfiles/docs/execution-hierarchy.md` e `~/dotfiles/docs/handoff.md` ao
executar handoffs. Modelo/esforço seguem natureza e assertividade; usage só
desempata rotas elegíveis. Sol/Sonnet podem ser Chiefs delimitados; Astra/Opus
atendem julgamento mais difícil. Handoff declara contexto mínimo, escopo,
restrições, modelo/esforço, gate e condição de devolução. Gates e limites locais
prevalecem sobre defaults operacionais; o protocolo não amplia escrita externa,
acesso a dados ou authority. Human não é executor automático.

Camadas: `founder/` (Human); `AGENTS.md`, `ARCHITECTURE.md`, `kb/`, `tasks/`,
`workflows/`, `artefatos/`, `.claude/agents/` e commands (Chief, que executa e
entrega a Worker por handoff conforme o contexto); `scripts/` e `.codex/tools/`
(Mecanismo). Capturas de QA, renders e relatórios de execução não entram no git.
A retro de arc gera piece com alvo em ativo daqui, pela camada de criação e
gates locais. `registrar-aprendizado-piloto` permanece válido para evidência do
piloto.

Script primeiro, nos ativos e na sessão: cálculo, comparação, validação, leitura
de volta e reconciliação técnica rodam em código. O modelo prepara o ambiente,
roda o script e trata exceções; o operador decide o que é dele.

## Autoridade e Ontology

A Ontology da Orison e dos clientes nasce em código a partir de
`~/Palantir/piloto`; não há vault. Nas fontes Palantir, leia "OrisonOS" como
Ontology em código. A Ontology detém organizational knowledge/control authority;
a Elpis detém executable asset/runtime authority, sem autoridade institucional
por executar lógica. Future Bridge, Action substrate e Object Model: **NOT
IMPLEMENTED**. Function não concede mutation authority; Action será o boundary
governado. Separe Agent identity de Execution Principal e Permission de Decision
Authority. Direct writes de engineering autorizados passam por Git, diff,
validators e ratificação humana quando exigida; não são Ontology Actions.

A Elpis é o subset sistemático do Field System (DC-GA-092). Nenhum agente ocupa
access, meaning, authority ou adoption do cliente (DC-GA-097). Integração
externa só roda com credential ceiling DENTRO (DC-GA-098). A Orison mantém
tecnicamente a representação customer-specific por default, sem authority sobre
seu meaning (DC-GA-119). Classifique todo artifact por papel × escopo ×
lifecycle, nunca pelo lugar (DC-GA-113).

Não reinstale AIOX nem copie seus ativos para cá. `~/AIOX/.aiox-core` serve só
para extrair padrões; consulte `artefatos/ativos/avaliacao-aiox.md` nesse caso.

## Criação e atualização de ativos

Ao criar ou atualizar, leia `artefatos/diretriz-de-criacao.md`. Ativo novo nasce
por `/wf:criar-capacidade` ou pelas tasks `criar-*` do `arquiteto-ativos`, de um
molde e em v1. Só está pronto com `python3 scripts/engenharia/validar-ativos.py`
em 0 erro e entrada em `artefatos/registro-de-ativos.md`. Promoção de outra
filebase registra origem, escopo de validade e teste, com evidência de
`tasks/engenharia/ciclo-de-vida/testar-promocao.md`.

Atualize por delta: leia o estado atual antes da fonte, corrija só o obsoleto e
preserve o válido. O ativo cita a fonte (sistema de origem) e destila; nunca
copia verbatim. Task `write` declara Action Contract da escrita; todo agente
declara envelope de authority.

O inventário sai de `python3 scripts/engenharia/validar-ativos.py --listar`; não
presuma ativos existentes. Consulte `kb/_index.yaml` antes de abrir KBs.
`kb_domains` inexistente entra em `pending_domains` nesse índice; não trate KB
pendente como existente.

No fechamento de toda capacidade, rode
`scripts/engenharia/sincronizar-commands.py` para atualizar commands e o bloco
`ativos:inicio`…`ativos:fim` do `README.md`; não edite os gerados à mão. O
command embute as capacidades do agente, que as lista ao ser chamado sem pedido.
Se criar ou alterar agente, rode também
`node .codex/tools/convert-claude-agents.cjs` para gerar `.codex/agents/*.toml`.
Depois do sincronizar, `node .codex/tools/convert-claude-commands.cjs` espelha
os commands em `.codex/commands`; sem ele, o recibo acusa o espelho sem mudança.

## Abstração de CLIs

Organize capacidades pela função natural da Orison, sem agente por marca.
Deployment técnico em `engenharia/deployment` usa Vercel e Netlify como
adaptadores; não substitui `campo/implantacao`. Use `/wf:abstrair-cli`, do
`arquiteto-ativos`: inventário, ficha aprovada, criação nativa e encerramento.
Cada rodada atualiza a entrada do software e a fila em
`artefatos/tech-stack.yaml`, o mapa de softwares por área. Dossiês ficam em
`artefatos/temporarios/<id>/`; após incorporação e validação, a limpeza por
manifesto é automática e autorizada. Não apague contratos, moldes, registros
duráveis, dados de cliente ou material ainda em uso. Consulte a seção "Retenção
de abstrações de CLI" de `artefatos/diretriz-de-criacao.md` ao encerrar.

## Tópicos e convenções

KBs, tasks, workflows e scripts vivem em tópico registrado em
`artefatos/topicos.yaml`. Tópico agrupa por função no loop do Gate A
(MAP-GA-CC-A); não é departamento, não concede autoridade, não define dono nem
substitui as quatro lentes (DC-GA-003). Agentes e commands não têm tópico.
Tópico novo ou renomeado é decisão do Nobel.

Subtópico separa por função, no mesmo registro, como pasta em
`kb/{topico}/{subtopico}/`, `tasks/{topico}/{subtopico}/` e
`workflows/{topico}/{subtopico}/`. O id do domínio de KB é o do subtópico. A
pasta é a fonte, sem campo no frontmatter; ids e commands não mudam. Subtópico
nasce com a unidade que fixa sua fronteira (F-GA-02-18), por decisão do Nobel;
até lá, o ativo fica na pasta do tópico.

O `id` é o nome do arquivo sem extensão, único na Elpis inteira. Nenhum prefixo,
pasta, namespace ou campo por departamento da Orison; área de negócio fica no
conteúdo. Datas no texto usam DD-MM-AAAA; em nomes de arquivo e campos de
máquina (frontmatter, YAML, JSON), AAAA-MM-DD.

Agentes ficam flat em `.claude/agents/{papel}.md`; subpastas não são escaneadas.
Persona fica inline no `.md`. Integração consumida consta na seção "Integrações"
do agente e em `integrations` da task; `mcp_servers` no frontmatter é ignorado.
Tasks usam path completo em `dependencies.tasks`, sem command próprio. Commands
gerados só existem para agentes e workflows (`/agente:`, `/wf:`). DEFINE fica na
pasta `define/` do workflow, com o mesmo id, ligado por `define_ref`. Workflows
são declarativos, conduzidos por agente.

Tasks e passos de workflow declaram `executor`: mecanismo, worker, chief ou
human. Worker/chief exigem `perfil`: rapido, padrao, profundo ou macro.
`mecanismo` aponta para script existente que resolve a unidade ou verifica seu
gate. Critérios em `~/dotfiles/docs/execution-hierarchy.md`, seção "Chain of
command por ativo de codebase".

Scripts chamados por task usam `python3`, biblioteca padrão e `python3-yaml`.
Skills vivem em `.claude/skills/{nome}/SKILL.md`, conforme agentskills.io.
Moldes ficam em `artefatos/templates/`, `kb/_template/`, `tasks/_template/` e
`workflows/template/`. Contratos de estado e handoffs ficam em
`artefatos/contracts/WORKFLOW_CONTRACTS.yaml`; integrações MCP, CLI e API, em
`artefatos/contracts/INTEGRATION_CONTRACTS.yaml`.

Cada KB tem `index.md` como entrada, `quick-reference.md` com ≤ 100 linhas,
`concepts/` com um arquivo por conceito de ≤ 150 linhas e `patterns/` com um
arquivo por padrão de ≤ 200 linhas. Esses limites são obrigatórios.

## Conversão Palantir

Converta `~/Palantir` uma unidade (DR ou Closure Check) por vez, na sequência do
programa, pela camada de criação. A DR-08 fica adiada por decisão do Nobel: o
gate B2G está distante; a fonte fica no Notion e em `~/Palantir` para conversão
futura. A próxima unidade é DR-11, com cuidado adicional na ficha, construção e
revisão. Mapa mestre:
`kb/conselho/constituicao/concepts/arquitetura-transversal.md`.

O Gate fechado governa: nenhum ID novo, reclassificação, lacuna preenchida por
inferência ou pendência encerrada. Inconsistência vira observação sobre a
origem. Cada unidade tem mapa em `artefatos/conversao/{unidade}.md`: uma linha
por ID e handoff, destino na Elpis relativo à raiz e canon futuro na Ontology em
código. Um ID pode ter vários destinos.

Por unidade: ficha aprovada pelo Nobel, construção, cobertura por
`tasks/engenharia/conversao/verificar-cobertura.md` com 0 erro, revisão
adversarial de fidelidade pelo Codex, registro de ativos, commit e linha
"Implementação na Elpis" em `~/Palantir/README.md`. Marque termos do Léxico
(`~/Palantir/fontes/lexico/`) CANDIDATO ou NÃO TRADUZIDO onde aparecem;
qualifique sempre `workflow`.

A KB guarda a fonte Palantir; canon ratificado na Ontology em código entra como
referência separada. Revise a destilação contra esse canon no delta. Só
adjudicação que cita o ID encerra pendência recebida. O corpus é estratégico e
não vai a Worker restrito. Mapas e ferramentas de conversão são intermediários:
saem ao fim da conversão.

Exceção decidida pelo Nobel: `comercial/design` tem como fonte os Design
Systems do catálogo `~/Orison/Tatico/marketplace-design/catalog.json` (padrão
institucional `orison`), com cada `DESIGN.md` copiado em
`kb/comercial/design/references/systems/` e conferido por
`scripts/comercial/sincronizar-design-system.py --todos`. Versões, só no
catálogo. Não reintroduza ali DR-09 nem referências Palantir.

## Segredos e runtimes

A existência de referência a segredo não prova autenticação. Não leia
environment nem credential store para descobrir valores. Configs de MCP e
arquivos versionados usam só referências `${VAR}`; literal é proibido, inclusive
como workaround temporário. MCP local novo exige executável já instalado, com
versão e origem conhecidas; runners dinâmicos (`npx`, `npm exec`, `pnpm dlx`,
`yarn dlx`, `bunx`) são proibidos.

`.codex/config.toml` não fixa modelo: herda a config global. Commands vivem no
Claude Code, interface da Elpis; Codex entra por handoff do Chief condutor. No
Codex, prefixe comandos de shell com `rtk` em best-effort.
