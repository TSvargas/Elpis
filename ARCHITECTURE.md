# ARCHITECTURE.md — Elpis

> Mapa de topo da Elpis: o que ela é, como está organizada e onde cada peça
> vive. Este documento aponta — não duplica. O detalhe de cada ativo está no
> molde ou na fonte canônica responsável.

---

## 1. Visão Geral

A **Elpis** é o sistema operacional agêntico da Orison: o plano de lógica e
execução onde vivem agentes, KBs, tasks, workflows e commands. É um módulo
único, organizado em quatro tópicos funcionais tirados do loop do Gate A
(Conselho, Comercial, Campo, Engenharia; §3). Os tópicos não reproduzem os
departamentos da Orison: a Orison é um organismo único, e a pasta de um ativo
serve à navegação, não à autoridade.

```
elpis-core (núcleo nativo) + Moldes Orison (anatomia cognitiva) + Conhecimento governado (OrisonOS) = Elpis
```

### Camada: Núcleo

**Origem:** `elpis-core` (a construir na conversão do Gate A)

**Papel:** Motor e toolchain da Orison (MAP-GA-03-G): identidade, contracts,
execução, reconciliação, audit e lifecycle

### Camada: Inteligência

**Origem:** Moldes Orison (`artefatos/templates/`, `*/_template/`)

**Papel:** Anatomia de agentes, KBs, tasks, workflows e commands

### Camada: Conteúdo

**Origem:** OrisonOS

**Papel:** Domínio real — metodologia, decisões, conhecimento organizacional

**Propósito:** transformar conhecimento organizacional governado em ativos
executáveis. A Elpis é a oficina; o entregável para clientes é o produto. O
harness nunca sai do ambiente Orison.

**Estado (outubro de 2026):** nova base em construção, marcada pela tag git
`crafting-a-new-age` (19-10-2026). A Elpis está sendo populada com o
conhecimento do Programa Palantir, uma unidade por vez, pela camada de criação
(`artefatos/diretriz-de-criacao.md`,
`workflows/engenharia/criacao/criar-capacidade.yaml`). O legado anterior à reforma é
recuperável pela tag `base-pre-reforma`.

---

## 2. Orison Ontology — arquitetura de responsabilidades

A Orison Ontology atravessa Umbrella no sentido amplo de Data + Logic + Action +
Security / Governance. A Canonical Ontology Language vive no OrisonOS, em
`../OrisonOS/_system/ontology/ONTOLOGY_CONSTITUTION.md` e
`ONTOLOGY_LANGUAGE.md`; não duplicar o registry nesta Elpis.

OrisonOS detém organizational knowledge/control authority e é o primary semantic
/ knowledge / governed local-state plane. Elpis detém executable asset/runtime
authority e atua como agentic logic and execution plane. Isso define
responsabilidades, não filesystem rígido: Functions locais podem existir no
OrisonOS e state executivo na Elpis. Elpis não recebe autoridade institucional
sobre OrisonOS por executar lógica.

Future Bridge: **NOT IMPLEMENTED**. Action substrate: **NOT IMPLEMENTED**.
Object Model e integração ontológica da Elpis ainda não implementados. Function
não concede mutation authority; Action será o boundary governado. Separar Agent
identity de Execution Principal e Permission de Decision Authority. Toolchain
não é authority.

Direct writes de engineering explicitamente autorizados são transitórios,
sujeitos a Git, diff, validators, quality gates e ratificação humana quando
exigida; não são Ontology Actions operacionais. Dois repositórios, duas
autoridades, um vocabulário ontológico canônico.

No campo, a Elpis é o subset sistemático do Field System (DC-GA-092,
MC-05-008, MAP-GA-05-C): formaliza, constrói, executa, testa, monitora,
documenta e acumula. Access, meaning legitimacy, authority e adoption
pertencem ao cliente (DC-GA-097), e nenhum agente da Elpis ocupa essas
funções. A credencial que uma integração usa não tem scope maior que a
authority delegada (DC-GA-098): o registro de integrações declara o ceiling e
o validador recusa task que use integração com ceiling VIOLADO. Destilação em
`kb/campo/funcoes/`.

Cada artifact, na Elpis ou num deployment, se classifica por papel
arquitetural × escopo semântico × lifecycle/stewardship (DC-GA-113,
MAP-GA-06-A), e nenhum eixo decide os outros. A Orison mantém tecnicamente a
representação customer-specific por default, enquanto semantic e operational
authority ficam com o cliente (DC-GA-119); o Project pode fechar, e esse
stewardship continua (DC-GA-132). Promover a shared ou domain é consolidar
obrigações que a Orison já mantém em cópias paralelas, com lifecycle owner
(DC-GA-123, DC-GA-124). Destilação em `kb/engenharia/ciclo-de-vida/`; a
classificação dos próprios ativos da Elpis está em
`artefatos/ativos/classificacao-tres-eixos.md`.

---

## 3. Inteligência e núcleo

### Camada: **Inteligência**

**Componentes:** KBs, agentes, tasks, skills, workflows, commands, moldes

**Natureza:** Definível do zero por Nobel

### Camada: **elpis-core**

**Componentes:** Motor e toolchain nativos da Orison

**Natureza:** A construir na conversão; padrões a extrair da instância AIOX
preservada fora do repositório (§6)

### Tópicos

KBs, tasks, workflows e scripts vivem numa pasta de tópico, registrada em
`artefatos/topicos.yaml`. A divisão segue o loop mestre do Gate A (MAP-GA-CC-A),
decidida pelo Nobel em 19-10-2026 e ajustável em tempo real:

```text
CONSELHO     por que e quanto · doutrina, doutrina da seleção, economia
COMERCIAL    qual conta · aquisição, operação da Selection Function
CAMPO        o loop com o cliente · deployment, adoption, outcome, sustain
ENGENHARIA   a máquina · representação, engine, toolchain, Productization
```

#### Tópico: Conselho

**Fontes Palantir:** DR-00.1 (constituição), DR-01 (doutrina e Selection
Function como doutrina), DR-10 (competência decisória: decisões e as suas
autoridades, não cargos); depois DR-12. A DR-09 passou a Comercial por decisão
do Nobel em 30-10-2026; a definição de categoria (DC-GA-024) continua na
doutrina

**Subtópicos:** `constituicao`, `doutrina`, `competencia-decisoria` (DR-10,
sem agente próprio: os gates rodam com `revisor-doutrina`, `ontologista`,
`revisor-implantacao` e `revisor-arquitetura`)

**Integrações previstas:** Asaas (financeiro)

#### Tópico: Comercial

**Fontes:** DR-07 (aquisição e conversão comercial) e o Orison Design System
v4.7 (`design`, que saiu da conversão Palantir em 07-11-2026 por decisão do
Nobel); a DR-08 não será convertida por ora (Nobel, 02-11-2026): o gate que
torna B2G viável está distante, e ela fica no Notion e em `~/Palantir` para
conversão futura

**Subtópicos:** `venda` (DR-07) e `design` (design, apresentação e narrativa:
a norma do DS v4.7, copiada do repositório do DS, e as regras de evidência da
Orison).
Demanda e contratação pública (DR-08) nascem como irmãos quando a fronteira
for fixada. As bases comerciais externas, com The Behaviour Ops Manual à
frente de Full Sales System e Predictable Revenue, têm a porta em
`kb/comercial/venda/index.md`

**Integrações previstas:** Apollo; Meta Ads no padrão validado na Bluesmart;
Asaas para conferir o caixa recebido, depois da separação de credenciais

#### Tópico: Campo

**Fontes Palantir:** DR-04 (deployment lifecycle), DR-05 (Field System e
aprendizado de campo)

**Subtópicos:** `implantacao` (DR-04), `funcoes` (DR-05)

**Integrações previstas:** Trello e canais com a equipe do cliente

#### Tópico: Engenharia

**Fontes Palantir:** DR-02, DR-03, DR-06 (arquitetura funcional, Ontology
Engine, Productization, Learn) e a camada de criação; depois DR-11 e DR-13

**Subtópicos:** `criacao`, `arquitetura` (DR-02), `ontologia` (DR-03),
`ciclo-de-vida` (DR-06), `conversao` (intermediário)

**Integrações previstas:** Obsidian, GitHub, Supabase

**Regras:**

- Tópico não é departamento: não concede autoridade nem define dono, e todo
  mecanismo continua passando pelas quatro lentes (DC-GA-003, PG-GA-00.1-03). Um
  agente pode ser dono de ativos em vários tópicos.
- A seleção se divide: a doutrina da Selection Function (vetos não compensáveis,
  Admissibility, horizonte) fica em Conselho; a operação sobre uma conta fica em
  Comercial, sempre referenciando a doutrina.
- A camada de criação fica em Engenharia como toolchain compartilhada; atende
  todos os tópicos.
- Agentes ficam flat (o runtime não escaneia subpastas) e commands não levam o
  tópico: mudar um ativo de tópico não muda a interface pública. Por isso o id é
  único na Elpis inteira.
- O estado de execução dos workflows fica em `workflows/.estado/`, sem tópico.
- Subtópico separa por função dentro do tópico, no mesmo registro, e é pasta em
  `kb/`, `tasks/` e `workflows/`: a pasta é a fonte, sem campo no frontmatter.
  Nasce com a unidade que fixa a fronteira dele (F-GA-02-18; a DR-02 adia
  nomear layers antes da DR-03/06); Comercial e Campo ainda não têm. Handoff
  entre tópicos é campo do workflow e contrato, não pasta.

---

## 4. Fluxo Agêntico

```
KB → Agentes → Tasks → Scripts → Skills → Workflows → Commands
```

### Elo: **KB**

**O que é:** Memória operacional por domínio, carregada on-demand

**Conexão com o próximo:** Agente declara `kb_domains` e consulta
`kb/_index.yaml` antes de abrir arquivos

### Elo: **Agente**

**O que é:** Executor especializado com cognição embutida

**Conexão com o próximo:** Declara `dependencies.tasks` por path e carrega
skills por matching semântico

### Elo: **Task**

**O que é:** O que fazer — passos executáveis com critérios de aceite

**Conexão com o próximo:** Tasks compõem as fases de um workflow

### Elo: **Script**

**O que é:** Código determinístico que a task chama; a base da cadeia (script
primeiro, decisão do Nobel em 21-10-2026)

**Conexão com o próximo:** A task prepara a entrada, roda o script e trata a
exceção; o que o script resolve não volta ao modelo

### Elo: **Skill**

**O que é:** Como pensar/agir — capacidade reutilizável na sessão

**Conexão com o próximo:** Qualquer agente carrega; workflows documentam em
`skill_context` (informativo)

### Elo: **Workflow**

**O que é:** Sequência declarativa de tasks com handoffs formais, conduzida por
agente. No Léxico do programa é um Execution Workflow (orquestração digital da
Elpis); o Operational Workflow é o processo do cliente, onde a adoção é julgada

**Conexão com o próximo:** Commands disparam workflows

### Elo: **Command**

**O que é:** Interface pública estável, gerada a partir do ativo
(`/agente:{papel}`, `/wf:{processo}`, `/task:{id}`)

**Conexão com o próximo:** Gate de saída valida o output

**Ciclo de vida do ativo:** criar → usar → atualizar → depreciar. Atualizar ≠
recriar: ler o estado atual antes de consultar a fonte, corrigir só o delta e
preservar o que continua válido.

**Três gates ortogonais:** Clarity Score (entrada — problema bem definido?) ·
Pre-flight (ativação — o agente tem contexto?) · Quality Gate (saída — o output
está correto?).

---

## 5. Moldes

Todo ativo Orison nasce do preenchimento de um molde. Os moldes estão em revisão
para os modelos atuais (Opus 5.5, GPT-6 Astra): menos andaime, mais critério.

Moldes v3 (21-10-2026) trazem a DR-03 para os ativos que mudam estado: task
`write` declara o Action Contract da escrita (PG-GA-03-04), qualificado pela
Natureza, porque escrita da Elpis não é Ontology Action; todo agente declara o
envelope de authority (DC-GA-054 a 057).

| Molde                   | Path                                                                      |
| ----------------------- | ------------------------------------------------------------------------- |
| KB                      | `kb/_template/` + `kb/_index.yaml` (registry, limits, `confidence_scale`) |
| Agente                  | `artefatos/templates/_TEMPLATE-agente.md`                                 |
| Task                    | `tasks/_template/_TEMPLATE-task.md`                                       |
| Workflow                | `workflows/template/_TEMPLATE-workflow.yaml`                              |
| DEFINE                  | `workflows/template/define/_TEMPLATE-define.md`                           |
| Command                 | `artefatos/templates/_TEMPLATE-command.md`                                |
| Contrato de workflows   | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`                             |
| Registro de integrações | `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`                          |
| Template v0 da Ontology | `artefatos/templates/ontologia/` (cartões dos contracts técnicos, DR-03)  |
| Cartões da implantação  | `artefatos/templates/implantacao/` (cartões do loop, DR-04 e DR-05)       |

Qual molde usar, em que ordem e com que regras é decidido por
`artefatos/diretriz-de-criacao.md`. A camada de criação aplica a diretriz:
agente `arquiteto-ativos`, tasks `classificar-ativo` e `criar-*`, workflow
`criar-capacidade`. A verificação é feita por
`scripts/engenharia/validar-ativos.py`; os commands são gerados por
`scripts/engenharia/sincronizar-commands.py`; cada capacidade fica em
`artefatos/registro-de-ativos.md`.

**Skills** não têm molde: seguem a spec agentskills.io (`name` + `description`
no frontmatter, corpo Markdown) e vivem em `.claude/skills/{nome}/`.

**Distinção skill vs task:** task = o que fazer (executa e termina, acoplada ao
agente via `dependencies`). Skill = como pensar/agir (persiste na sessão,
carregada por matching semântico).

---

## 6. Referência AIOX e MCP

### Referência AIOX

Avaliado em 13-10-2026 (`artefatos/ativos/avaliacao-aiox.md`): framework de
desenvolvimento de software orientado a stories. Nenhuma responsabilidade do
motor da DR-03 está implementada por inteiro, e o runtime de execução tem
semântica permissiva (sucesso simulado, gates que aprovam por default, falhas
contadas como sucesso). Nada é usado como está: o AIOX é a fonte dos padrões que
a `elpis-core` reescreve — ciclo de vida de ativos, registro e impacto, risco e
aprovação, guardas técnicas, execução declarativa, retomada, proveniência e
aprendizado de campo.

Removido da Elpis em 19-10-2026, com os agentes de desenvolvimento, o hook de
push, as skills e as projeções. A instância fica em `~/AIOX/.aiox-core`, fora do
repositório, para extração de padrões; os caminhos citados na avaliação
referem-se a ela.

### MCP

A ativação de MCP vive na config do runtime (`~/.claude.json`, config do Codex),
com segredos só por referência `${VAR}` — convenção na seção "Segredos" do
`AGENTS.md`. O consumo é documentado no corpo do agente (seção "Integrações");
`mcp_servers` no frontmatter é ignorado pelo runtime. Tasks acessam MCP via
prefixo `mcp__*` como qualquer tool e declaram a integração em `integrations`,
com id registrado em `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`. As sete
peças de uma integração estão na diretriz de criação.

---

## 7. Mapa de Paths

### Elemento: Knowledge Bases

**Path:** `kb/{topico}/{subtopico}/` + `kb/_index.yaml`

**Status:** 🟢 Definível

### Elemento: Índice de ativos

**Path:** `README.md`, bloco entre `ativos:inicio` e `ativos:fim`, gerado por
`scripts/engenharia/sincronizar-commands.py` (ativos por agente, handoffs, KBs e
scripts por tópico)

**Status:** 🟡 Derivada

### Elemento: Tópicos

**Path:** `artefatos/topicos.yaml` (registro dos tópicos e subtópicos, §3)

**Status:** 🟢 Definível

### Elemento: Agentes Orison

**Path:** `.claude/agents/{papel}.md` (flat)

**Status:** 🟢 Definível

### Elemento: Tasks Orison

**Path:** `tasks/{topico}/[{subtopico}/]{verbo-objeto}.md`

**Status:** 🟢 Definível

### Elemento: Workflows Orison

**Path:** `workflows/{topico}/[{subtopico}/]{processo}.yaml`

**Status:** 🟢 Definível

### Elemento: DEFINE

**Path:** `workflows/{topico}/[{subtopico}/]define/{processo}.md`

**Status:** 🟢 Definível

### Elemento: Commands Orison

**Path:** `.claude/commands/{agente,wf,task}/{id}.md` (gerados por
`scripts/engenharia/sincronizar-commands.py`, sem tópico) ·
`.claude/commands/{verbo}.md` (avulsos)

**Status:** 🟢 Definível

### Elemento: Scripts Orison

**Path:** `scripts/{topico}/{verbo-objeto}.py` · testes em
`scripts/{topico}/testes/`

**Status:** 🟢 Definível

### Elemento: Mapas de conversão Palantir

**Path:** `artefatos/conversao/{unidade}.md` (intermediários; saem quando a
conversão terminar)

**Status:** 🟡 Transitório

### Elemento: Skills Orison

**Path:** `.claude/skills/{nome}/SKILL.md`

**Status:** 🟢 Definível

### Elemento: Moldes

**Path:** `artefatos/templates/` · `kb/_template/` · `tasks/_template/` ·
`workflows/template/`

**Status:** 🟢 Definível

### Elemento: Contrato de workflows

**Path:** `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`

**Status:** 🟢 Definível

### Elemento: Registro de integrações

**Path:** `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`

**Status:** 🟢 Definível

### Elemento: Estado de workflows

**Path:** `workflows/.estado/{processo}.md` (fora do versionamento)

**Status:** 🟡 Runtime

### Elemento: Artefatos

**Path:** `artefatos/` (diretriz de criação, registro de ativos, templates,
contracts, ativos, arquivo)

**Status:** 🟢 Definível

### Elemento: Hooks (registro Claude)

**Path:** `.claude/settings.json` (versionado) · `.claude/settings.local.json`
(local)

**Status:** —

### Elemento: Projeção Codex

**Path:** `.codex/` (ver §8)

**Status:** 🟡 Derivada

### Elemento: elpis-core

**Path:** A definir na conversão (atribuição física, DC-GA-145)

**Status:** 🟢 Definível

---

## 8. Codex

### Superfície: `AGENTS.md`

**Papel:** Instrução canônica do repositório, lida nativamente pelo Codex;
`.claude/CLAUDE.md` a importa

### Superfície: `.codex/config.toml`

**Papel:** Config de projeto, sem fixar modelo (herda a config global)

### Superfície: `.codex/agents/*.toml`

**Papel:** Subagentes gerados de `.claude/agents/*.md` por
`.codex/tools/convert-claude-agents.cjs`

### Superfície: `.codex/skills/`, `.codex/commands/`

**Papel:** Espelhos de `.claude/` para auditoria

### Superfície: Hooks

**Papel:** Nenhum registrado

### Superfície: `.codex/prompts/`

**Papel:** Shims legados `/prompts:*`; exigem `CODEX_HOME=$(pwd)/.codex`

**Commands:** o Claude Code é a interface da Elpis e os commands vivem nele; o
Codex entra por despacho do Claude (`despachar --para codex`, ver
`~/dotfiles/docs/despacho.md`). Os shims de `.codex/prompts/` são legados.

---

## 9. Convenção de Nomenclatura

**Princípio:** o path diz o que o ativo é, que tipo tem e em que tópico mora,
sem precisar abri-lo. Arquivos e identificadores em kebab-case; o `id` de um
ativo é o nome do arquivo sem extensão e é único na Elpis inteira.

**Tópico, não departamento:** a pasta intermediária é o tópico funcional (§3).
Nenhum prefixo, pasta, namespace ou campo de frontmatter por departamento da
Orison; quando a área de negócio importa, ela aparece no conteúdo do ativo.

| Artefato   | Convenção                                               | Exemplo                                                   |
| ---------- | ------------------------------------------------------- | --------------------------------------------------------- |
| Agente     | `.claude/agents/{papel}.md`                             | `arquiteto-ativos.md`                                     |
| Domínio KB | `kb/{topico}/{subtopico}/`                              | `kb/conselho/constituicao/`                               |
| Concept    | `concepts/{nome}.md`                                    | `concepts/loop-causal.md`                                 |
| Pattern    | `patterns/{nome}.md`                                    | `patterns/{nome}.md`                                      |
| Task       | `tasks/{topico}/[{subtopico}/]{verbo-objeto}.md`        | `tasks/engenharia/criacao/criar-kb.md`                    |
| Workflow   | `workflows/{topico}/[{subtopico}/]{processo}.yaml`      | `workflows/engenharia/criacao/criar-capacidade.yaml`      |
| DEFINE     | `workflows/{topico}/[{subtopico}/]define/{processo}.md` | `workflows/engenharia/criacao/define/criar-capacidade.md` |
| Command    | `.claude/commands/{agente,wf,task}/{id}.md`             | `/wf:criar-capacidade`                                    |
| Script     | `scripts/{topico}/{verbo-objeto}.py`                    | `scripts/engenharia/validar-ativos.py`                    |

---

## 10. Decisões Arquiteturais Registradas

### Decisão: AIOX como espelho de padrões; núcleo nativo `elpis-core` (13-10-2026)

**Rationale:** O AIOX é framework de desenvolvimento orientado a stories, sem as
responsabilidades do motor da DR-03 e com runtime permissivo; os padrões são
extraídos e reescritos, e o AIOX é descartado depois

### Decisão: Sem regras em `.claude/rules/` (13-10-2026)

**Rationale:** Regras sempre carregadas eram compensação para modelos antigos e
custavam ~5 mil tokens por sessão com instruções de desenvolvimento, uma delas
contrária à política de segredos; as convenções vivem no `AGENTS.md`

### Decisão: Tópicos funcionais do Gate A (19-10-2026)

**Rationale:** Decisão do Nobel para a nova Elpis, com volume de ativos maior
que o da Bluesmart. Conselho, Comercial, Campo e Engenharia seguem o loop mestre
do Gate A (MAP-GA-CC-A), não as áreas da Orison. Tópico agrupa para navegação e
não concede autoridade (DC-GA-003, DC-GA-110); commands e agentes ficam sem
tópico. Revisado pelo Codex em 19-10-2026. Refina a decisão de 12-10-2026
"Módulo único, sem divisão departamental": a Elpis continua um módulo único e
sem departamentos

### Decisão: Subtópicos como pasta, KB igual ao subtópico (20-10-2026, revista em 21-10-2026)

**Rationale:** Pedido do Nobel para separar por função dentro de cada tópico.
Em 20-10-2026 o subtópico entrou como campo, com a pasta adiada até uma pasta de
tópico passar de 12 ativos do mesmo tipo ou o Nobel relatar atrito. Em
21-10-2026 os dois gatilhos ocorreram (Engenharia com 18 tasks), e a pasta
substituiu o campo em tasks e workflows; ids e commands não mudaram. Subtópico
só nasce com a unidade que fixa a fronteira (F-GA-02-18). Pasta por handoff
entre tópicos foi recusada: um workflow pertence a um tópico, e o handoff já é
campo (`handoffs`) com contrato em `WORKFLOW_CONTRACTS.yaml`

### Decisão: Índice de ativos no README e greeting com capacidades (20-10-2026)

**Rationale:** Padrão validado na Bluesmart, pedido do Nobel. O README lista os
ativos por agente, as KBs e os scripts num bloco gerado; o command de cada
agente embute as capacidades, que o agente lista ao ser chamado sem pedido. O
índice fica no README, não aqui: este documento é o mapa estável e aponta, e o
índice muda a cada ativo

### Decisão: Conversão Palantir uma unidade por vez (19-10-2026)

**Rationale:** Decisão do Nobel: DR-00.1 como piloto e depois uma DR por vez, na
sequência do programa, pela camada de criação. Cada unidade tem mapa de destino
com cobertura total dos IDs e revisão adversarial do Codex; o corpus não vai a
estagiário. A fonte Palantir fica na KB, e o canon ratificado no OrisonOS entra
como referência separada, revisada no delta

### Decisão: `AGENTS.md` canônico, `CLAUDE.md` importa (12-10-2026)

**Rationale:** Uma fonte de instrução para Claude Code e Codex; elimina o
gerador de espelho

### Decisão: Codex herda o modelo global (12-10-2026)

**Rationale:** Fixar modelo no projeto sobrepunha a config global e envelhecia a
cada release

### Decisão: Workflows declarativos agente-guiados

**Rationale:** O motor JS do AIOX não roda em sandbox restrito; declarativo é
mais resiliente e legível

### Decisão: Elicitação como conteúdo do prompt

**Rationale:** O motor JS de elicitação do AIOX é scaffolding de CLI, não
acionável em runtime

### Decisão: MCP via config + `${VAR}`; segredos no Bitwarden via `secret-run`

**Rationale:** `mcp_servers` no frontmatter é ignorado; valor de segredo nunca
em texto

### Decisão: Ground truth por referência, destilado

**Rationale:** O ativo referencia a fonte (OrisonOS ou sistema de origem) e
destila; nunca copia verbatim

### Decisão: AIOX removido da Elpis (19-10-2026)

**Rationale:** Sem uso na população nem nos agentes atuais; a instância
preservada em `~/AIOX` basta para extrair padrões quando a `elpis-core` for
construída. Saíram `.aiox-core/`, os agentes `aiox-*`, o hook de push (o push
segue com o operador, pelo lazygit), as skills e as projeções em `.claude/` e
`.codex/`

### Decisão: SYNAPSE AIOX removido, padrão extraído (12-10-2026)

**Rationale:** Injetaria a constituição AIOX de desenvolvimento a cada prompt; o
valor está na injeção condicional por gatilho
(`artefatos/ativos/padrao-synapse.md`)

### Decisão: Skills sem molde

**Rationale:** A spec agentskills.io é suficiente

### Decisão: Commands gerados por tipo de ativo (19-10-2026)

**Rationale:** Validado na Bluesmart (18-10-2026 e 19-10-2026). Todo agente,
workflow e task tem command (`/agente:{papel}`, `/wf:{processo}`, `/task:{id}`),
decisão do Nobel; o namespace por tipo organiza o menu. Substitui a decisão
anterior de command só para gesto de rotina

### Decisão: Diretriz e camada de criação promovidas da Bluesmart (19-10-2026)

**Rationale:** A escada task → workflow, o agente como dono, a ordem de criação
e a validação por script foram construídas e usadas num cliente real, com
revisão adversarial do Codex. A promoção retirou Meta Ads, espelho Trello e
paths do cliente, e acolheu o parecer do Codex de 19-10-2026 (validação do
conjunto no fechamento, gates obrigatórios, proveniência por unidade)

### Decisão: Datas em DD-MM-AAAA no texto (19-10-2026)

**Rationale:** Padrão adotado na Bluesmart a pedido do Nobel. Nome de arquivo e
campo de máquina ficam em AAAA-MM-DD, que ordena

### Decisão: Versionamento por substituição

**Rationale:** Ativo nasce v1; atualização ocupa o mesmo path; git é o histórico

### Decisão: Harness nunca sai do ambiente Orison

**Rationale:** Cliente recebe a solução, não a oficina

---

## 11. Estado Atual & Próximas Fases

| Camada             | Estado                                                     |
| ------------------ | ---------------------------------------------------------- |
| Núcleo             | `elpis-core` a construir; padrões AIOX em `~/AIOX`         |
| Tópicos            | 4 tópicos (19-10-2026); subtópicos como pasta (21-10-2026) |
| Camada de criação  | Pronta, em `engenharia`: diretriz, `criar-*`, validador    |
| Conversão Palantir | Gate A em 25-10-2026; DR-07 em 29-10-2026; Bloco II segue  |
| Moldes             | 19-10-2026; cartões da DR-03 e moldes v3 em 21-10-2026     |
| Costura OrisonOS   | Só leitura por filesystem; física adiada (DC-GA-145)       |

**Próximas fases:**

1. Conversão do Gate A, uma unidade por vez: DR-00.1 (piloto), DR-01 a DR-06 e
   Closure Check, concluída em 25-10-2026. Os moldes v3 incorporaram os
   cartões da DR-03 (Action Contract nas tasks que escrevem, authority
   envelope nos agentes); o Three-Axis Model entrou com a DR-06 como
   classificação por grupo dos ativos, com o campo por ativo adiado até o
   primeiro ativo fora do seu grupo (decisão do Nobel em 24-10-2026). O Closure
   validou a conversão como uma arquitetura só
   (`artefatos/conversao/closure-check.md`) e deu o mapa mestre
   (`kb/conselho/constituicao/concepts/arquitetura-transversal.md`).
2. Costura com o OrisonOS, na sequência decidida em 21-10-2026: aplicação
   documental do protocolo num loop interno; DR-04 a 06 e Closure; revisão do
   delta do II-A (`artefatos/conversao/delta-orisonos-ii-a.md`) no vault; e o
   desenho físico da DC-GA-145. A Elpis é a toolchain que constrói e atualiza o
   OrisonOS, testando bridge e credential ceiling na prática; até lá, lê o vault
   pelo sistema de arquivos e não escreve nele.
3. Bloco II, uma unidade por vez: a DR-07 entrou em 29-10-2026
   (`comercial/venda`, `revisor-comercial`) e a DR-09 em 30-10-2026
   (`comercial/design`, `revisor-design`, com as fontes de design reunidas e o
   terreno da revisão de marca) e a DR-10 em 02-11-2026
   (`conselho/competencia-decisoria`, gates nos agentes existentes, PG-GC-10-04
   repartido); a DR-08 não será convertida por ora, porque o gate que torna B2G
   viável está distante (Nobel, 02-11-2026); seguem a DR-11, com cuidado
   adicional, e as DR-12 a 14, ainda não iniciadas na origem, as pesquisas
   (`~/Palantir/pesquisas/`; as bases comerciais externas, fora do corpus
   Palantir) e os adiamentos de ambiente de `~/Palantir/conversao-umbrella.md`.
4. Construção da `elpis-core` com os padrões extraídos da instância AIOX em
   `~/AIOX`; passa pelo `testar-camada` quando começar.
5. Promoção ao OrisonOS quando o vault ratificar o canon: referência separada e
   revisão do delta em cada KB convertida.

---

## 12. RTK (Rust Token Killer)

Ambiente do operador, não engine: proxy CLI global que comprime a saída de
comandos de shell (~60-90%) antes de entrar no contexto. No Claude Code, hook
`PreToolUse` global e automático; no Codex, best-effort com prefixo `rtk`.
Instalação e config fora do repo. `rtk gain` mostra a economia;
`rtk proxy <cmd>` roda sem compressão.

---

_Reconstrução — atualizado em 19-10-2026_
