# DEFINE: Criação de Agente

> Define como o elpisArk cria um agente Orison invocável — de QUALQUER camada: **Execução** (`{depto}-{papel}`) ou **Orquestração** (`elpis{Nome}`, 2ª camada). Elicita requisitos pelos dois eixos ortogonais (`camada` governa nome e paths; `autoridade` governa tools), destila a fonte de verdade do Notion, valida contra o molde, gera o agente + seu command Claude (Variante B nos dois ramos) e deriva as superfícies Codex correspondentes, com débito de KB rastreado quando a KB ainda não existe.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-agente` |
| **Data** | 2026-06-15 (rev. 1.2 — 2026-07-25) |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 — recalculado em 2026-07-25 sobre o escopo real (dois ramos) |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/criar-agente.yaml` |

---

## Problem Statement

A Elpis precisa criar agentes operacionais reais (a 2ª camada e os especialistas de departamento), mas hoje isso seria feito à mão — sem garantia de aderência ao molde, sem ancoragem na fonte de verdade (a Voz e o posicionamento da Orison no Notion), e sem tratamento de dependências ausentes (um agente que declara uma KB que ainda não existe). O impacto: agentes inconsistentes, personas genéricas que não soam Orison, e referências quebradas a KBs inexistentes que falham silenciosamente em runtime.

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual agente criar e fornece requisitos | Criar agente à mão é lento e foge do molde |
| elpisArk | Orquestrador-raiz (metade developer) | Sem processo, a criação não destila a fonte nem trata KB ausente |
| Agentes futuros (consumidores) | Executores criados por este processo | Nascem com persona genérica ou referência KB quebrada |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Gerar dois arquivos canônicos Claude — agente + command — **ramificados por `camada`**, de modo que o agente nasça invocável no Claude Code:<br>· **Execução:** `.claude/agents/{depto}-{papel}.md` + `.claude/commands/{depto}/{papel}.md` → `/{depto}:{papel}`<br>· **Orquestração:** `.claude/agents/elpis{Nome}.md` + `.claude/commands/connections/{nome_curto}.md` → `/connections:{nome_curto}` |
| **MUST** | Elicitar os DOIS EIXOS ORTOGONAIS — `camada` (Orquestração\|Execução) e `autoridade` (Decisor\|Produtor Escopado) — e ramificar: `camada` governa nome e paths; `autoridade` governa `tools` |
| **MUST** | Regenerar as superfícies Codex derivadas: `.codex/agents/{agente}.toml`, `/prompts:{agente}-agent`, mirror `.codex/commands/{depto}/{papel}.md` e `/prompts:{depto}-{papel}` |
| **MUST** | A persona é destilada da fonte Notion (fidelidade semântica), referenciando o ID — nunca cópia verbatim |
| **MUST** | KBs declaradas e ausentes do `_index.yaml` são detectadas e registradas como débito (`pending_domains:`), sem falhar |
| **SHOULD** | O agente validado bate com o molde de Agente (tier, seções, frontmatter) |
| **COULD** | Registrar o ativo criado na página da Elpis no Notion (escrita deliberada ao final) |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% dos agentes criados têm o par Claude {agente + command} gerado (invocável no Claude Code)
- [ ] 100% dos agentes criados têm superfícies Codex derivadas e `audit-codex-parity` aprovado
- [ ] 0 cópias verbatim do texto-fonte do Notion na persona (fidelidade semântica)
- [ ] 100% das KBs declaradas-e-ausentes registradas em `pending_domains:`
- [ ] 0 referências KB quebradas que finjam existir (débito sempre explícito)
- [ ] 100% dos agentes nascem com `camada` e `autoridade` declaradas no frontmatter (0 agentes sem os dois eixos)
- [ ] 0 agentes com `tools` incoerentes com a `autoridade` declarada (Decisor com tool de escrita, ou Produtor sem nenhuma)
- [ ] 100% da coluna `Camada` do inventário vinda do CAMPO do agente (0 derivações por departamento em agente novo)
- [ ] 100% dos agentes nascem com o campo `dependencies.tasks:` **presente** no frontmatter (`[]` é válido; ausente não é)
- [ ] 0 tasks declaradas em `dependencies.tasks` que não existam em disco (declarar capacidade sobre task inexistente é fingir, não é débito)

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — agente com KB existente | Requisitos completos e `kb_domains` que existem no `_index.yaml` | O elpisArk conduz o workflow | Gera agente + command Claude, regenera TOML/prompt Codex, persona destilada da fonte, sem débito |
| AT-002 | Débito de KB — KB declarada não existe | `kb_domains: [metodologia-orison]` ausente do `_index.yaml` | O elpisArk valida (step 4) | Detecta a ausência, gera o agente mesmo assim, e registra `pending_domains:` — não falha |
| AT-003 | Fonte Notion indisponível | O ID dirigido do DNA-Orison não retorna | O elpisArk consulta (step 2) | Reporta a falha de fonte e pede decisão ao usuário — não inventa a Voz |
| AT-004 | Paridade Codex falha | Agente/command foram gerados, mas o prompt ou TOML Codex não aparece | O elpisArk roda o step de regeneração Codex | Bloqueia a conclusão até rodar conversores e `audit-codex-parity.cjs` com sucesso |
| AT-005 | Ramo Orquestração — orquestrador de 2ª camada | `camada: Orquestração`, `nome: Spencer`, `autoridade: Produtor Escopado`, tier T3 | O elpisArk conduz o workflow | Gera `.claude/agents/elpisSpencer.md` + `.claude/commands/connections/spencer.md` (Variante B); `departamento` forçado a `connections`; `Camada=Orquestração` no inventário |
| AT-006 | Contrato de entrada do ramo errado | `camada: Orquestração` sem `nome` (ou `camada: Execução` sem `papel`) | O elpisArk elicita (step 1) | O gate de elicitação REPROVA e pede o campo faltante — a falha ocorre no step 1, não vira laço no gate de nome |
| AT-007 | Incoerência tools × autoridade | `autoridade: Produtor Escopado` com `tools: [Read, Grep, Glob]` (nenhuma de escrita) — ou `Decisor` com `Write` | O elpisArk valida contra o molde (step 3) | REPROVA: autoridade declarada não bate com o conjunto de tools. É a única checagem mecânica de autoridade |
| AT-008 | Regressão do ramo Execução | `camada: Execução`, `departamento: tatico`, `papel: estrategista`, `autoridade: Decisor` | O elpisArk conduz o workflow | Comportamento IDÊNTICO ao anterior à ramificação: `.claude/agents/tatico-estrategista.md` + `.claude/commands/tatico/estrategista.md`, Variante B, `Camada=Execução` |
| AT-009 | `dependencies_tasks` ausente | Requisitos completos **sem** `dependencies_tasks` (qualquer ramo) | O elpisArk elicita (step 1) | O gate de elicitação **PASSA** — o campo é opcional. O agente é gerado com `dependencies: tasks: []`. Nenhuma regressão do ramo Execução |
| AT-010 | `dependencies_tasks` populado | `dependencies_tasks` com N paths de tasks que existem em disco | O elpisArk gera o agente (step 5) | O frontmatter sai com as N tasks sob `dependencies.tasks:`, cada uma em path relativo da raiz; 0 paths inexistentes |

> AT-001 é obrigatório. **AT-008 é o teste de regressão**: se o ramo Execução divergir do baseline em qualquer ponto, a ramificação regrediu. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- **Não cria os ARQUIVOS de task do agente** (isso é `connections-criar-task`). **Reconciliação (3.2b):** o molde tem `dependencies.tasks` no frontmatter real e o workflow agora **elicita** `dependencies_tasks` (opcional, default `[]`), então o agente nasce com o campo **preenchível** — vazio ou já apontando tasks que existem. Declarar ≠ criar: a restrição continua valendo para a criação dos arquivos, não para a declaração da capacidade.
- Não cria a KB que o agente declara (ex: `metodologia-orison`) — isso é o próximo workflow
- Não cria a KB `backlog-notion` (a generalização da consulta ao Notion por ID virá com ela)
- Não valida o agente em execução real — apenas gera e registra; o runtime testa depois
- **Não executa a cascata de nascimento de um orquestrador** — atualizar `kb/roteamento` (🔴→🟢), `ARCHITECTURE.md` e `departments.md` é rodada manual com checklist (3.2c). O workflow pare o agente; não reposiciona o mapa da 2ª camada em volta dele.
- **Não transfere titularidade de ativos ao agente criado.** Um orquestrador que nasce como owner **designado** de ativos já existentes NÃO os herda por nascer. A transferência toca quatro superfícies distintas — `responsavel:` no frontmatter das tasks · `metadata.owner` / `metadata.future_owner` nos workflows · a prosa de "owner transitório/designado" nas KBs · `primary_agent` em `kb/_index.yaml` — e é **rodada manual dedicada (3.2c)**, não efeito colateral do `criar-agente`. Enquanto não corre, a guarda transitória do owner atual permanece **válida e literal**: o repo continua dizendo a verdade. Criar o agente ≠ mover a propriedade.
- **Não impõe o escopo de write de um Produtor Escopado** — a fronteira (quais paths) é CONTRATO em prosa na Seção 5 do agente. Tools são lista plana; a única fronteira aplicada no runtime é hook de engine (🔒).

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Técnica | Consulta ao Notion é tool call DIRIGIDA por ID, nunca busca semântica aberta | O step 2 usa o ID hardcoded do DNA-Orison; sem varredura |
| Técnica | Fidelidade semântica obrigatória | A persona destila a Voz; copiar verbatim é violação |
| Técnica | `backlog-notion` ainda não existe | O ID do DNA-Orison fica hardcoded no workflow até a KB existir |
| Recurso | Assimetria leitura/escrita no Notion | Lê livremente; escreve só ao final (registro deliberado) |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | **Execução:** `.claude/agents/{depto}-{papel}.md` + `.claude/commands/{depto}/{papel}.md`<br>**Orquestração:** `.claude/agents/elpis{Nome}.md` + `.claude/commands/connections/{nome_curto}.md`<br>+ superfícies derivadas em `.codex/agents/`, `.codex/commands/` e `.codex/prompts/` | Agente flat nos DOIS ramos (subpastas não são escaneadas); command em subpasta de namespace; Codex é derivado por conversor, não editado à mão |
| **Variante do command** | **`B` nos dois ramos** — shim de ATIVAÇÃO de agente | O agente é a source-of-truth (persona inline). A Variante C é a forma canônica de ponto-de-entrada de **workflow ou task**, não de agente — inclusive orquestrador (`_TEMPLATE-command.md:23-24`). Evidência viva: `elpisArk` → `connections/ark.md` é Variante B pura |
| **Derivação de `nome_curto`** | `minúsculas(nome)` — só no ramo Orquestração; nasce em `validar-molde` | Vive no step de validação, e NÃO em `gerar-command`, de propósito: o gate de `gerar-command` precisa medir o path produzido contra referência que aquele step não escreveu (senão o gate é autorreferente e passa sempre) |
| **KB Domains relevantes** | `kb/roteamento/` (do elpisArk) | A KB do agente CRIADO pode não existir ainda — débito rastreado |
| **Fonte de verdade (Notion)** | DNA-Orison — ID `33e78d0d-0859-807e-96cc-c1049e935ffc` | Voz Orison (calculada, precisa, sóbria, inevitável, direta) + posicionamento. ID dirigido, hardcoded até `backlog-notion` existir |
| **Impacto em sistemas externos** | Leitura e Escrita | Lê DNA-Orison (step 2); escreve registro do ativo na página da Elpis; localmente regenera a camada Codex derivada |

**Por que esta seção importa:**
- **Localização** → os dois arquivos são gravados no lugar que os torna invocáveis
- **Codex derivado** → prompts e TOML nascem dos artefatos canônicos, preservando o Claude Code sem divergência manual
- **Fonte de verdade** → a persona nasce ancorada na Voz Orison real, não inventada
- **Sistemas externos** → a assimetria leitura-livre/escrita-deliberada previne escrita acidental no Notion

> **Nota sobre KB-first (criação vs runtime):** KB-first é regra de **runtime** — em execução, o agente consulta a KB antes de agir. Na **criação**, um agente pode nascer antes da sua KB existir; a dependência fica rastreada como débito em `pending_domains:`. Os dois momentos não se confundem.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Fonte de verdade Orison | Leitura do DNA-Orison (ID dirigido); escrita do registro do ativo | Sem SLA formal; se a leitura falha, pedir decisão (AT-003) |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| (nenhum upstream) | — | Criação é porta de entrada da metade developer | — |
| Criar KB (futuro) | Downstream | Resolverá o débito de `pending_domains:` | Enquanto não existe, a KB declarada fica pendente |
| Criar task (futuro) | Downstream | Dará capacidades ao agente criado | Agente nasce sem tasks Orison próprias |

### Dados de Entrada Esperados

**O contrato de entrada RAMIFICA por `camada`.** Campos comuns aos dois ramos:

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| camada | User Input | `Orquestração` \| `Execução` | Sim |
| autoridade | User Input | `Decisor` \| `Produtor Escopado` | Sim |
| tools | Derivado de `autoridade` | lista | Sim — **travado** em `[Read, Grep, Glob]` se Decisor; **elicitado** se Produtor Escopado |
| tier | User Input | T1\|T2\|T3 | Sim |
| model | Derivado de `tier` | `opus` se T3; senão default do molde (`sonnet`) | Sim — override explícito permitido, nunca elicitar às cegas |
| kb_domains | User Input | lista (pode conter KB ainda inexistente) | Não |
| dependencies_tasks | User Input | lista de paths de task (default `[]`) | Não — **fora do gate de elicitação** |
| notion_source_id | Workflow (hardcoded) | UUID do Notion | Sim |

> **`dependencies_tasks` é opcional por desenho.** O campo popula `dependencies.tasks:` no frontmatter — a declaração das capacidades do agente sobre tasks que **já existem**. Exigi-lo no gate regrediria o ramo Execução: o `tatico-estrategista` nasceu legitimamente com `tasks: []`. Ausente ou vazio → o arquivo sai com `tasks: []`; o campo sempre existe, o conteúdo é que varia.

**Ramo Execução** (agente departamental — produz entregável de domínio):

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| departamento | User Input | enum de departamento | Sim |
| papel | User Input | kebab-case | Sim |
| → `name` | Composto em `validar-molde` | `{depto}-{papel}` | — |

**Ramo Orquestração** (2ª camada — coordena, não produz domínio):

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| nome | User Input | CamelCase (ex: `Spencer`) | Sim |
| departamento | **Fixado pelo workflow** | sempre `connections` | Sim — não elicitar |
| → `name` | Composto em `validar-molde` | `elpis{Nome}` | — |
| → `nome_curto` | Derivado em `validar-molde` | `minúsculas(nome)` (ex: `spencer`) | — |

> O gate de elicitação exige os campos do ramo escolhido. Entrada incompleta reprova **no step 1**, onde `return_to elicitar` corrige pedindo o campo faltante — e não adiante, onde `return_to` com a mesma entrada viraria laço.

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | O ID `33e78d0d-...` do DNA-Orison contém a Voz e o posicionamento Orison | A persona destilada não soará Orison | [x] |
| A-002 | A KB declarada pelo agente pode não existir no momento da criação | Sem `pending_domains:`, a referência quebraria silenciosamente | [x] |
| A-003 | O molde de Agente é a fonte de validação estrutural | Sem ele, o agente pode fugir do padrão | [x] |

> Premissas não validadas = riscos ativos.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto cristalinos (inconsistência, persona genérica, KB quebrada) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; os dois mecanismos novos (destilação, débito) são MUST |
| **Success Criteria** | 3 | Oito critérios numéricos — os quatro originais + três dos dois eixos (camada/autoridade declaradas, coerência tools×autoridade, Camada por campo) |
| **Scope** | 2 | Out of Scope e Constraints claros, agora cobrindo os dois ramos; **duas deduções deliberadas e documentadas**: (a) a consulta Notion segue hardcoded até `backlog-notion` existir; (b) a cascata de nascimento de orquestrador (roteamento/ARCHITECTURE/departments) é manual, fora deste workflow |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

> **Recálculo de 2026-07-25 (rodada 3.1b).** O 14/15 anterior foi calculado sobre um escopo que
> não previa orquestrador. Recalculado sobre o escopo REAL (dois ramos), o total **permanece 14/15**
> — mas o número agora cobre um escopo maior, e a dedução de Scope mudou de conteúdo: antes era só
> o hardcode do Notion; agora são o hardcode **e** a cascata de nascimento manual. Nenhum elemento
> caiu: Goals e Success Criteria ganharam precisão (ramificação explícita, três critérios novos).
> Nota: o Problem Statement já citava "a 2ª camada" desde a v1.0 — a intenção sempre cobriu
> orquestrador; era a implementação que estava atrás. Por isso ele não sobe nem desce.

---

## Open Questions

Nenhuma — pronto para execução.

> A abertura original (consulta ao Notion hardcoded por ID em vez de via `backlog-notion`) é deliberada: resolve-se quando a KB `backlog-notion` existir e o step 2 passar a resolver o ID por ela.

> **Aberturas registradas na 3.1b — deliberadas, não bloqueiam:**
> 1. **Cascata de nascimento manual.** Quando um orquestrador nasce, `kb/roteamento` (🔴→🟢), `ARCHITECTURE.md` e `departments.md` precisam acompanhar. É rodada com checklist (3.2), fora deste workflow.
> 2. **Escopo de write não enforçável.** `tools` é lista plana; a fronteira por path de um Produtor Escopado é contrato em prosa. O gate confere apenas a coerência tools×autoridade — o que é verificável mecanicamente.
> 3. **Retrofit concluído, não automatizado.** `elpisArk` e `tatico-estrategista` ganharam `camada`/`autoridade` à mão nesta rodada. A task de catalogação tem fallback + pendência para qualquer agente legado que apareça sem os campos.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-15 | @elpisArk | Versão inicial — criação de agente com ground-truth Notion e débito de KB |
| 1.1 | 2026-07-03 | Codex | Acrescenta regeneração/auditoria das superfícies Codex derivadas sem alterar o contrato Claude Code |
| 1.2 | 2026-07-25 | @elpisArk | Suporte a orquestrador de 2ª camada: dois eixos ortogonais (`camada`/`autoridade`), contrato de entrada ramificado, 3 gates ramificados, check executável tools×autoridade, `Camada` explícita na catalogação. AT-005…AT-008 (inclui regressão). Clarity recalculado sobre o escopo real. Ramo Execução preservado |

---

## Next Step

**Pronto para:** executar `workflows/connections/criar-agente.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma". ✅ Ambas atendidas.
