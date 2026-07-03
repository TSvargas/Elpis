# DEFINE: Criação de Agente

> Define como o elpisArk cria um agente Orison invocável — elicitando requisitos, destilando a fonte de verdade do Notion, validando contra o molde, gerando o agente + seu command Claude e derivando as superfícies Codex correspondentes, com débito de KB rastreado quando a KB ainda não existe.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-agente` |
| **Data** | 2026-06-15 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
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
| **MUST** | Gerar dois arquivos canônicos Claude — `.claude/agents/{depto}-{papel}.md` + `.claude/commands/{depto}/{papel}.md` — agente nasce invocável no Claude Code |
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

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — agente com KB existente | Requisitos completos e `kb_domains` que existem no `_index.yaml` | O elpisArk conduz o workflow | Gera agente + command Claude, regenera TOML/prompt Codex, persona destilada da fonte, sem débito |
| AT-002 | Débito de KB — KB declarada não existe | `kb_domains: [metodologia-orison]` ausente do `_index.yaml` | O elpisArk valida (step 4) | Detecta a ausência, gera o agente mesmo assim, e registra `pending_domains:` — não falha |
| AT-003 | Fonte Notion indisponível | O ID dirigido do DNA-Orison não retorna | O elpisArk consulta (step 2) | Reporta a falha de fonte e pede decisão ao usuário — não inventa a Voz |
| AT-004 | Paridade Codex falha | Agente/command foram gerados, mas o prompt ou TOML Codex não aparece | O elpisArk roda o step de regeneração Codex | Bloqueia a conclusão até rodar conversores e `audit-codex-parity.cjs` com sucesso |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não cria tasks do agente (workflow separado, futuro)
- Não cria a KB que o agente declara (ex: `metodologia-orison`) — isso é o próximo workflow
- Não cria a KB `backlog-notion` (a generalização da consulta ao Notion por ID virá com ela)
- Não valida o agente em execução real — apenas gera e registra; o runtime testa depois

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
| **Localização dos artefatos** | `.claude/agents/{depto}-{papel}.md` + `.claude/commands/{depto}/{papel}.md` + superfícies derivadas em `.codex/agents/`, `.codex/commands/` e `.codex/prompts/` | Agente flat; command em subpasta de namespace; Codex é derivado por conversor, não editado à mão |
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

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| departamento | User Input | enum de departamento | Sim |
| papel | User Input | kebab-case | Sim |
| tier | User Input | T1\|T2\|T3 | Sim |
| kb_domains | User Input | lista (pode conter KB ainda inexistente) | Não |
| notion_source_id | Workflow (hardcoded) | UUID do Notion | Sim |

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
| **Success Criteria** | 3 | Quatro critérios numéricos (100/0/100/0) |
| **Scope** | 2 | Out of Scope e Constraints claros; gap menor — a generalização da consulta Notion depende de `backlog-notion` que ainda não existe (hardcode deliberado) |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execução.

> A única abertura conhecida (consulta ao Notion hardcoded por ID em vez de via `backlog-notion`) é deliberada: resolve-se quando a KB `backlog-notion` existir e o step 2 passar a resolver o ID por ela.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-15 | @elpisArk | Versão inicial — criação de agente com ground-truth Notion e débito de KB |
| 1.1 | 2026-07-03 | Codex | Acrescenta regeneração/auditoria das superfícies Codex derivadas sem alterar o contrato Claude Code |

---

## Next Step

**Pronto para:** executar `workflows/connections/criar-agente.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma". ✅ Ambas atendidas.
