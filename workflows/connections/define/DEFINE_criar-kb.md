# DEFINE: Criação de KB

> Define como o elpisArk cria um domínio de Knowledge Base Orison — usando Notion-first quando há fonte canônica, ou fallback técnico explícito para KBs repo-native sem fonte Notion suficiente, registrando no `_index.yaml` e resolvendo o débito de `pending_domains` quando a KB salda uma pendência aberta.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-kb` |
| **Data** | 2026-06-16 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/criar-kb.yaml` |

---

## Problem Statement

A Elpis precisa de Knowledge Bases reais para que os agentes resolvam conhecimento KB-first em runtime. Hoje, ou a KB não existe (agentes nascem com débito em `pending_domains:`), ou seria construída à mão — sem garantia de aderência ao molde (limits de linha, estrutura index/quick-reference/concepts/patterns), sem ancoragem na fonte correta, e sem fechar o ciclo do débito que o workflow de criação de agente abriu. O impacto: KBs inconsistentes, conhecimento inventado em vez de destilado, e débitos de KB que nunca são saldados.

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual KB criar e fornece a fonte | Criar KB à mão é lento e foge do molde |
| elpisArk | Orquestrador-raiz (metade developer) | Sem processo, a KB não destila a fonte nem fecha o débito |
| Agentes consumidores | Resolvem KB-first em runtime | Sem a KB, caem em fallback externo ou ficam com referência pendente |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Gerar um domínio KB completo no formato do molde (index, quick-reference, concepts, patterns) respeitando os limits |
| **MUST** | O conteúdo é destilado da fonte correta: Notion por ID dirigido (default) ou fallback técnico repo/discovery quando não há fonte Notion canônica suficiente |
| **MUST** | Registrar o domínio no `kb/_index.yaml` com confidence por arquivo (confidence_scale aplicada) |
| **MUST** | Resolver o débito: se o domínio está em `pending_domains:`, removê-lo e confirmar que o(s) agente(s) que o declararam agora têm KB real |
| **SHOULD** | Cada arquivo respeita o limite de linhas (quick-reference ≤100, concept ≤150, pattern ≤200) |
| **COULD** | Múltiplos concepts/patterns quando o domínio exige profundidade |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% dos arquivos da KB dentro dos limits do molde (quick-ref ≤100, concept ≤150, pattern ≤200)
- [ ] 0 cópias verbatim da fonte no conteúdo da KB
- [ ] 100% dos arquivos registrados no `_index.yaml` com confidence atribuído
- [ ] Débito saldado: 0 entradas remanescentes em `pending_domains:` para o domínio criado (quando havia)
- [ ] 100% dos fallbacks técnicos declaram por que Notion não é fonte adequada e citam evidência repo/discovery por path/linha quando possível

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — KB que salda débito | `metodologia-orison` está em `pending_domains:`, declarada por tatico-estrategista | O elpisArk conduz o workflow | Gera a KB no molde, registra no `_index.yaml`, e remove a entrada de `pending_domains:` |
| AT-002 | KB nova sem débito prévio | Um domínio que nenhum agente declarou ainda | O elpisArk cria a KB | Registra no `_index.yaml`; `pending_domains:` não muda (nada a saldar) |
| AT-003 | Fonte Notion indisponível | O ID dirigido não retorna | O elpisArk consulta (step 2) | Reporta a falha de fonte e pede decisão — não inventa o conteúdo da KB |
| AT-004 | Fallback técnico válido | A KB é técnica/repo-native e não há fonte Notion canônica suficiente | O elpisArk conduz preflight agressivo | Declara ausência de Notion source, lista fontes técnicas disponíveis/ausentes, separa fatos de inferências e gera a KB com evidência por path/linha |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não escreve conteúdo de KB no Notion; a fonte Notion, quando usada, é leitura. A catalogação no inventário Notion é espelho best-effort do ativo local, não fonte técnica primária.
- Não cria o agente que consome a KB (workflow separado, já existente)
- Não cria tasks — fora do escopo
- Não valida a KB em runtime — apenas gera e registra; o agente testa ao consumir

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Técnica | Consulta ao Notion é tool call DIRIGIDA por ID, nunca busca aberta | O step 2 usa IDs conhecidos; sem varredura de workspace |
| Técnica | Fallback técnico é exceção, não conveniência | Só para KB técnica, operacional ou engine-adjacent sem fonte Notion canônica suficiente |
| Técnica | Limits de linha são lei (do `_index.yaml`) | Conteúdo que excede vai para concept/pattern adicional, não infla o arquivo |
| Técnica | Fidelidade semântica obrigatória | A KB destila a fonte; copiar verbatim é violação |
| Recurso | Assimetria leitura/escrita | Lê a fonte correta; catalogação Notion é espelho/inventário best-effort, não fonte da KB |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `kb/{domínio}/` — index, quick-reference, concepts/, patterns/ | Estrutura fixa do molde de KB |
| **KB Domains relevantes** | `kb/_template/` (molde) + `kb/_index.yaml` (registry + limits + confidence_scale) | O `_index.yaml` é a fonte única de limits e escala |
| **Fonte de verdade (Notion-first)** | IDs dirigidos por domínio — ex: DNA-Orison `33e78d0d-0859-807e-96cc-c1049e935ffc` | Default para KBs de domínio/negócio |
| **Fonte técnica (fallback)** | Repo, discovery, configs, workflows, hooks, scripts, MCPs, CLIs, logs ou auditorias | Exceção para KB técnica/repo-native sem Notion canônico suficiente |
| **Impacto em sistemas externos** | Leitura de fonte + catalogação best-effort | Não escreve conteúdo da KB no Notion; só espelha o ativo no inventário quando possível |

**Por que esta seção importa:**
- **Localização** → a KB é gravada na estrutura que o runtime espera resolver
- **Fonte correta** → o conteúdo nasce ancorado na documentação Orison real ou em evidência técnica repo/discovery, não inventado
- **`_index.yaml`** → limits e confidence_scale vêm de lá; a KB referencia, não redefine

> **Nota sobre o ciclo do débito:** o workflow de criação de agente ABRE o débito (agente nasce antes da KB → `pending_domains:`). Este workflow FECHA o débito (cria a KB → remove de `pending_domains:`). Os dois são gêmeos: criar-agente e criar-kb são as duas metades do ciclo agente↔KB.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Fonte de verdade Orison e espelho de inventário | Leitura por ID dirigido; catalogação best-effort do ativo | Sem SLA formal; se a leitura obrigatória falha, pedir decisão (AT-003) |
| Repo/discovery | Fonte técnica excepcional | Leitura local/auditoria, com path/linha quando possível | Usar só quando Notion não é fonte canônica suficiente |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| Criar agente | Upstream | Abre o débito de `pending_domains:` que este workflow salda | Sem ele, não há débito a fechar (mas a KB ainda pode ser criada — AT-002) |
| `backlog-notion` (KB) | Lateral | Mapa ID→página para resolver consultas dirigidas | Enquanto não existe, IDs ficam hardcoded por consulta |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| dominio | User Input | kebab-case | Sim |
| escopo | User Input | texto livre — o que a KB cobre | Sim |
| source_mode | User Input / Workflow | `notion_source` (default) ou `technical_fallback` | Sim |
| notion_source_id | User Input / Workflow | UUID(s) do Notion | Sim em `notion_source` |
| technical_sources | User Input / Workflow | paths, comandos, discovery, logs, auditorias | Sim em `technical_fallback` |
| technical_sources_absent | User Input / Workflow | lista do que não existe ou não foi encontrado | Sim em `technical_fallback` |
| notion_unsuitable_reason | User Input / Workflow | justificativa curta | Sim em `technical_fallback` |
| agentes_consumidores | User Input | lista de nomes de agente | Não |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | A fonte Notion contém o conteúdo do domínio a destilar | A KB nasce vazia ou inventada | [x] |
| A-002 | O `_index.yaml` é a fonte única de limits e confidence_scale | A KB pode violar limites sem perceber | [x] |
| A-003 | Um domínio em `pending_domains:` corresponde a um agente que o declarou | A resolução de débito não acha o agente a reconciliar | [x] |
| A-004 | Algumas KBs técnicas têm fonte primária real no repo/discovery, não no Notion | Sem fallback, KBs repo-native seriam rejeitadas ou forçadas a Notion falso | [x] |

> Premissas não validadas = riscos ativos.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto cristalinos (KB inconsistente, conteúdo inventado, débito eterno) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; resolução de débito é MUST |
| **Success Criteria** | 3 | Quatro critérios numéricos (100/0/100/0) |
| **Scope** | 2 | Out of Scope e Constraints claros; gap menor — resolução de IDs depende de `backlog-notion` que esta rodada ainda vai criar |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execução.

> A abertura conhecida (consulta por ID hardcoded em vez de via `backlog-notion`) resolve-se nesta própria rodada: a KB `backlog-notion` é um dos dois domínios a criar, e passa a ser o mapa de resolução de IDs.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-16 | @elpisArk | Versão inicial — criação de KB com ground-truth Notion e resolução de débito |

---

## Next Step

**Pronto para:** executar `workflows/connections/criar-kb.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma". ✅ Ambas atendidas.
