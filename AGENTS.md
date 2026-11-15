# Elpis — instruções do repositório

A Elpis é o sistema operacional agêntico da Orison: módulo único, sem divisão
departamental. Este arquivo é a instrução canônica para Claude Code e Codex;
`.claude/CLAUDE.md` apenas o importa. Para a arquitetura completa, leia
`ARCHITECTURE.md`. Este arquivo comanda comportamento de sessão — não descreve.

## Hierarquia funcional e handoff

A ordem de execução é mecanismos determinísticos existentes, Workers para
unidades definidas e Chiefs para plano, revisão e coordenação. Human participa
em qualquer camada quando o contrato reservar uma decisão ou quando for preciso
mudar objetivo, autorização ou rota. Verificação acompanha todas as camadas.

Worker/Chief é papel de execução, separado de modelo, autoridade e permissões.
Sol/Sonnet podem atuar como Chiefs delimitados; Astra/Opus em julgamento mais
difícil. Modelo/esforço seguem natureza e assertividade; usage só desempata
rotas elegíveis. Falta de cota não autoriza baixar qualidade.

Use a política global em `~/dotfiles/docs/execution-hierarchy.md` e o
transporte `~/dotfiles/docs/handoff.md`. Handoff declara contexto mínimo,
escopo, restrições, modelo/esforço, gate e condição de devolução. Quem conduz
coleta e aceita ou devolve; processo concluído não é entrega aceita.
Worker não delega. Subagentes nativos permanecem negados.

Os gates e limites deste projeto prevalecem sobre defaults operacionais.
O novo protocolo não amplia escrita externa, acesso a dados ou authority.
No comando, PAPEL significa worker ou chief; Human não é executor automático.
Workers restritos (agy) não recebem material confidencial ou estratégico nem
acesso ao diretório que o contém. Human não precisa reconfirmar ação já autorizada.

## Arc e pieces

A política de arc e pieces está em `~/dotfiles/docs/execution-hierarchy.md`.
A retro de arc deste projeto gera piece com alvo em ativo daqui; a mudança
segue a camada de criação e os gates locais. `registrar-aprendizado-piloto`
continua válido para evidência do piloto.

## Cadeia de comando documental

O Nobel lê só `founder/` e a resposta final do Chief; política e modelo do
cartão em `~/dotfiles/docs/execution-hierarchy.md`. Camadas aqui: `founder/`
(Human); `AGENTS.md`, `ARCHITECTURE.md`, `kb/`, `workflows/`, `artefatos/` e
`.claude/agents/`, `tasks/` e commands (Chief: o Chief executa e entrega a
Worker por handoff, conforme o contexto); `scripts/` e `.codex/tools/`
(Mecanismo). Capturas de QA, renders e
relatórios de execução não entram no git.

## Estado atual

Nova base em construção desde a tag `crafting-a-new-age` (19-10-2026): ativos
organizados por tópico e populados a partir do Programa Palantir, uma unidade
por vez (seção "Conversão Palantir"). Existe a camada de criação (agente
`arquiteto-ativos`, tasks `classificar-ativo` e `criar-*`, workflow
`criar-capacidade`). Não presumir ativos que não existem: o inventário sai de
`python3 scripts/engenharia/validar-ativos.py --listar`, e `kb/_index.yaml` é o
registry de KBs. O legado anterior à reforma é recuperável pela tag
`base-pre-reforma`. O Gate A está convertido (DR-00.1 a 06 e Closure Check,
25-10-2026); o mapa mestre, etapa por etapa com a task que a cobre, está em
`kb/conselho/constituicao/concepts/arquitetura-transversal.md`. O Bloco II
começou com a DR-07 (29-10-2026, `comercial/venda`) e seguiu para a DR-09
(30-10-2026, `comercial/design`) e para a DR-10 (02-11-2026,
`conselho/competencia-decisoria`, sem agente próprio). A DR-08 não será
convertida por ora (Nobel, 02-11-2026): o gate que torna B2G viável na Orison
está distante, e ela fica no Notion e em `~/Palantir` para conversão futura. A
próxima unidade é a DR-11, das mais importantes do programa, com cuidado
adicional na ficha, na construção e na revisão.

## Orison Ontology

A Ontology da Orison e dos clientes será construída em código, a partir do
piloto em `~/Palantir/piloto` (decisão do Nobel, 09-11-2026); não há vault. Nas
fontes do Programa Palantir, "OrisonOS" designa essa camada de conhecimento:
leia como Ontology em código. Ela detém organizational knowledge/control
authority; Elpis detém executable asset/runtime authority. Elpis não recebe
autoridade institucional por executar lógica.

Future Bridge, Action substrate e Object Model: **NOT IMPLEMENTED**. Function
não concede mutation authority; Action será o boundary governado. Separar Agent
identity de Execution Principal e Permission de Decision Authority. Direct
writes de engineering autorizados passam por Git, diff, validators e ratificação
humana quando exigida; não são Ontology Actions.

No campo, a Elpis é o subset sistemático do Field System (DC-GA-092): nenhum
agente ocupa access, meaning, authority ou adoption do cliente (DC-GA-097), e
integração externa só roda com credential ceiling DENTRO (DC-GA-098). A Orison
mantém tecnicamente a representação customer-specific por default, sem
authority sobre o meaning dela (DC-GA-119); todo artifact se classifica por
papel × escopo × lifecycle, nunca pelo lugar (DC-GA-113).

## Núcleo e AIOX

A `elpis-core`, núcleo nativo da Elpis, será construída na conversão do Gate A.
O AIOX saiu do repositório em 19-10-2026; a instância preservada em
`~/AIOX/.aiox-core` serve só para extrair padrões (avaliação em
`artefatos/ativos/avaliacao-aiox.md`). Não reinstalar o AIOX nem copiar ativos
dele para cá.

A inteligência Orison é definível: `kb/`, `tasks/`, `workflows/`, `scripts/`,
`artefatos/`, `.claude/agents/{papel}.md`, `.claude/commands/` e
`.claude/skills/{nome}/`.

## Criação de ativos

O que cada peça precisa ser (KB, script, task, workflow, agente) é decidido por
`artefatos/diretriz-de-criacao.md`. Ativo novo nasce por `/wf:criar-capacidade`
ou pelas tasks `criar-*` do `arquiteto-ativos`, e só está pronto com
`python3 scripts/engenharia/validar-ativos.py` em 0 erro e entrada em
`artefatos/registro-de-ativos.md`. Material promovido de outra filebase registra
origem, escopo de validade e teste, com a evidência de `tasks/engenharia/ciclo-de-vida/testar-promocao.md`;
material de cliente não vai a Worker restrito.

Script primeiro (decisão do Nobel em 21-10-2026): o que um script resolve, um
script resolve. Cálculo, comparação, validação, leitura de volta e reconciliação
técnica rodam em código; o modelo prepara o ambiente, roda o script e trata a
exceção, e o operador decide o que é dele. Vale para os ativos e para a sessão.

Moldes v3: task `write` declara o Action Contract da escrita e todo agente
declara o envelope de authority; o validador exige as duas seções.

O `README.md` lista os ativos por agente, os handoffs entre workflows, as KBs e
os scripts num bloco gerado
por `scripts/engenharia/sincronizar-commands.py`; o command de cada agente
embute as capacidades dele, que o agente lista ao ser chamado sem pedido. Os
dois se atualizam no fechamento de toda capacidade e não se editam à mão.

## Abstração de CLIs

Organize capacidades pela função natural da Orison, não pelo fornecedor
(decisão do Nobel, 08-11-2026). Deployment técnico em `engenharia/deployment`
usa Vercel e Netlify como adaptadores; não substitui `campo/implantacao`.
Outras CLIs entram na função correspondente, sem agente por marca.

Use `/wf:abstrair-cli`, do `arquiteto-ativos`: inventário, ficha aprovada,
criação nativa e encerramento. Dossiês são temporários, em
`artefatos/temporarios/<id>/`; após incorporação e validação, a limpeza por
manifesto é automática e já autorizada. Não apagar contratos, moldes,
registros duráveis, dados de cliente ou material ainda em uso.

## Tópicos

KBs, tasks, workflows e scripts vivem numa pasta de tópico, registrada em
`artefatos/topicos.yaml`: `conselho`, `comercial`, `campo` e `engenharia`.
Tópico não é departamento: agrupa ativos por função no loop do Gate A
(MAP-GA-CC-A) para navegação, não concede autoridade, não define dono e não
substitui as quatro lentes (DC-GA-003). Agentes e commands não têm tópico.
Tópico novo ou renomeado é decisão do Nobel; o validador recusa pasta fora do
registro.

Dentro do tópico, o subtópico (mesmo registro) separa por função e é uma pasta:
`kb/{topico}/{subtopico}/`, `tasks/{topico}/{subtopico}/` e
`workflows/{topico}/{subtopico}/`, com o id do domínio de KB igual ao do
subtópico. A pasta é a fonte; não há campo no frontmatter. Ids e commands não
mudam com ele. Subtópico nasce com a unidade que fixa a fronteira dele
(F-GA-02-18) e é decisão do Nobel; até lá o ativo fica na pasta do tópico.

## Conversão Palantir

O conhecimento do Programa Palantir (`~/Palantir`) entra na Elpis uma unidade
por vez (DR ou Closure Check), na sequência do programa, pela camada de criação.

- O Gate fechado governa o conteúdo: nenhum ID novo, nenhuma reclassificação,
  nenhuma lacuna preenchida por inferência, nenhuma pendência encerrada.
  Inconsistência vira observação sobre a origem.
- Cada unidade tem um mapa em `artefatos/conversao/{unidade}.md`: uma linha por
  ID e handoff, com o destino na Elpis (path a partir da raiz) e o canon futuro
  na Ontology em código. Um ID pode ir para vários destinos.
- Por unidade: ficha aprovada pelo Nobel, construção, cobertura
  (`tasks/engenharia/conversao/verificar-cobertura.md`, 0 erro), revisão adversarial de fidelidade pelo
  Codex, registro de ativos, commit e a linha "Implementação na Elpis" no
  `~/Palantir/README.md`. Termos do Léxico (`~/Palantir/fontes/lexico/`)
  CANDIDATO ou NÃO TRADUZIDO vêm marcados onde aparecem; `workflow` sempre
  qualificado.
- A KB guarda a fonte Palantir. O canon ratificado na Ontology em código entra como
  referência separada, e a destilação é revisada contra ele no delta.
- Pendência recebida não é pendência resolvida: só a adjudicação que cita o ID a
  encerra.
- O corpus é material estratégico: não vai a Worker restrito.
- Mapas de conversão e ferramentas de conversão são intermediários: saem quando
  a conversão terminar.
- Exceção: `comercial/design` saiu da conversão em 07-11-2026 (decisão do
  Nobel). A fonte dele é o Orison Design System v4.7, com o `DESIGN.md`
  copiado em `kb/comercial/design/references/` e conferido por
  `scripts/comercial/sincronizar-design-system.py`; não reintroduzir ali a
  DR-09 nem as referências da Palantir.

## Onde cada ativo vive

| Ativo          | Path                                                                                  | Observação                                                                      |
| -------------- | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Knowledge Base | `kb/{topico}/{subtopico}/`                                                            | On-demand; consultar `kb/_index.yaml` antes de abrir arquivos                   |
| Agente         | `.claude/agents/{papel}.md`                                                           | Flat: subpastas não são escaneadas. Projeção Codex em `.codex/agents/`          |
| Task           | `tasks/{topico}/[{subtopico}/]{verbo-objeto}.md`                                      | Referenciada por path completo em `dependencies.tasks`                          |
| Workflow       | `workflows/{topico}/[{subtopico}/]{processo}.yaml`                                    | Declarativo, conduzido por agente                                               |
| DEFINE         | `workflows/{topico}/[{subtopico}/]define/{processo}.md`                               | Par do workflow, mesma pasta e id, referenciado via `define_ref`                |
| Command        | `.claude/commands/{agente,wf}/{id}.md`                                           | Gerado por `scripts/engenharia/sincronizar-commands.py`; avulso em `{verbo}.md` |
| Script         | `scripts/{topico}/{verbo-objeto}.py`                                                  | Chamado por task; `python3` com biblioteca padrão e `python3-yaml`              |
| Skill          | `.claude/skills/{nome}/SKILL.md`                                                      | Spec agentskills.io                                                             |
| Tópicos        | `artefatos/topicos.yaml`                                                              | Registro dos tópicos e subtópicos                                               |
| Contrato       | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`                                         | Regras comuns, estado e handoffs entre workflows                                |
| Integração     | `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`                                      | Registro de MCP, CLI e API que as tasks declaram em `integrations`              |
| Conversão      | `artefatos/conversao/{unidade}.md`                                                    | Mapa de destino de cada unidade Palantir; intermediário                         |
| Índice         | `README.md` (bloco `ativos:inicio`…`ativos:fim`)                                      | Ativos por agente, KBs e scripts; gerado, não editar à mão                      |
| Moldes         | `artefatos/templates/` · `kb/_template/` · `tasks/_template/` · `workflows/template/` | Templates de construção, não ativos                                             |

## Convenções

- Arquivos e identificadores em kebab-case; o `id` de um ativo é o nome do
  arquivo sem extensão e é único na Elpis inteira, para manter referências inequívocas entre agentes e workflows.
- Nenhum prefixo, pasta, namespace ou campo por departamento da Orison. A área
  de negócio, quando importa, aparece no conteúdo do ativo.
- Todo ativo nasce de um molde e nasce v1. Atualizar é operação de delta: ler o
  estado atual antes de consultar a fonte, corrigir só o obsoleto, preservar o
  válido. Git é o histórico.
- Ground truth por referência: o ativo cita a fonte (sistema de origem) e destila; nunca copia verbatim.
- Agente declara `kb_domains` inexistente → registrar em `pending_domains` no
  `kb/_index.yaml`. Nunca fingir que uma KB pendente existe.
- Persona do agente inline no `.md`. Integração consumida é documentada no corpo
  do agente (seção "Integrações") e declarada na task (`integrations`);
  `mcp_servers` no frontmatter é ignorado.
- Commands gerados existem só para agentes e workflows (`/agente:`, `/wf:`).
  Tasks são citadas por path, sem command próprio.
- Tasks e passos de workflow declaram `executor`: mecanismo, worker, chief ou human.
  Worker/chief exigem `perfil`: rapido, padrao, profundo ou macro.
  `mecanismo` aponta para script existente que resolve a unidade ou verifica seu gate.
  Critérios: `~/dotfiles/docs/execution-hierarchy.md`, "Chain of command por ativo de codebase".
- Datas em DD-MM-AAAA (19-10-2026) no texto. Nome de arquivo e campo de máquina
  (frontmatter, YAML, JSON) ficam em AAAA-MM-DD, que ordena.

## KB — estrutura por domínio

```
kb/{topico}/{subtopico}/
├── index.md            # porta de entrada
├── quick-reference.md  # ≤ 100 linhas
├── concepts/           # um arquivo por conceito, ≤ 150 linhas
└── patterns/           # um arquivo por padrão, ≤ 200 linhas
```

Os limites são lei: forçam economia de contexto por chamada de agente.

## Segredos

- Manipular só o nome da variável (`ASAAS_API_KEY`) ou o placeholder
  `${ASAAS_API_KEY}`; nunca ler, imprimir, registrar, pedir ou validar o valor.
  A existência da referência não prova autenticação.
- Segredos ficam no Bitwarden e entram só no processo que precisa, via
  `secret-run`. Agentes não leem environment nem credential store para descobrir
  valores.
- Configs de MCP e arquivos versionados usam só referências `${VAR}`; valor
  literal é proibido, inclusive como workaround temporário.
- MCP local novo exige executável já instalado, com versão e origem conhecidas;
  runners dinâmicos (`npx`, `npm exec`, `pnpm dlx`, `yarn dlx`, `bunx`) são
  proibidos.

## Codex

- Este `AGENTS.md` é carregado nativamente. `.codex/config.toml` não fixa
  modelo: vale a config global.
- `.codex/agents/*.toml` são gerados de `.claude/agents/*.md` por
  `node .codex/tools/convert-claude-agents.cjs`, rodado no fechamento de toda
  capacidade que cria ou altera agente.
- Commands vivem no Claude Code, a interface da Elpis; o Codex entra por
  handoff do Chief condutor (`handoff --para codex --papel PAPEL --modelo ID --esforco NIVEL`).
- RTK no Codex é best-effort: prefixar comandos de shell com `rtk`.
