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
`~/Orison/Engenharia/piloto`; não há vault. Nas fontes Palantir, leia "OrisonOS"
como Ontology em código. A Ontology detém organizational knowledge/control
authority; a Elpis detém executable asset/runtime authority, sem autoridade
institucional por executar lógica. Future Bridge, Action substrate e Object
Model: **NOT IMPLEMENTED**. Function não concede mutation authority; Action será
o boundary governado. Separe Agent identity de Execution Principal e Permission
de Decision Authority. Direct writes de engineering autorizados passam por Git,
diff, validators e ratificação humana quando exigida; não são Ontology Actions.

A Elpis é o subset sistemático do Field System (DC-GA-092). Nenhum agente ocupa
access, meaning, authority ou adoption do cliente (DC-GA-097). Integração
externa só roda com credential ceiling DENTRO (DC-GA-098). A Orison mantém
tecnicamente a representação customer-specific por default, sem authority sobre
seu meaning (DC-GA-119). Classifique todo artifact por papel × escopo ×
lifecycle, nunca pelo lugar (DC-GA-113).

Não reinstale AIOX nem copie seus ativos para cá.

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

Software novo entra por `/wf:abstrair-cli`, organizado pela função natural da
Orison, sem agente por marca. O mapa de softwares por área e a fila ficam em
`artefatos/tech-stack.yaml`; a retenção dos dossiês segue a seção "Retenção de
abstrações de CLI" da diretriz.

## Tópicos e convenções

KBs, tasks, workflows e scripts vivem em tópico registrado em
`artefatos/topicos.yaml`, com subtópico como pasta. Tópico agrupa por função no
loop do Gate A; não é departamento nem concede autoridade. Tópico ou subtópico
novo ou renomeado é decisão do Nobel. As regras de tópico, subtópico, agente,
task, workflow e command estão em `artefatos/diretriz-de-criacao.md`.

O `id` é o nome do arquivo sem extensão, único na Elpis inteira. Nenhum prefixo,
pasta, namespace ou campo por departamento da Orison; área de negócio fica no
conteúdo. Datas no texto usam DD-MM-AAAA; em nomes de arquivo e campos de
máquina (frontmatter, YAML, JSON), AAAA-MM-DD.

Onde fica cada coisa: agentes flat em `.claude/agents/{papel}.md` (subpastas não
são escaneadas); skills em `.claude/skills/{nome}/SKILL.md`; moldes em
`artefatos/templates/`, `kb/_template/`, `tasks/_template/` e
`workflows/template/`; contratos de estado e handoffs em
`artefatos/contracts/WORKFLOW_CONTRACTS.yaml`; integrações MCP, CLI e API em
`artefatos/contracts/INTEGRATION_CONTRACTS.yaml`.

## Conversão Palantir

A conversão de `~/Palantir` segue `artefatos/conversao/README.md`: sequência,
próxima unidade, gate por unidade e exceções. O corpus é estratégico e não vai a
Worker restrito.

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
