# DEFINE: Atualização de KB

> Define como o elpisArk atualiza um domínio de Knowledge Base que JÁ EXISTE — lendo o estado atual ANTES de consultar a fonte atualizada Notion-first ou aplicar fallback técnico explícito, determinando o delta (entra/sai/permanece), aplicando a v2 no lugar da v1 (substituição versionada) e incrementando a versão. Atualizar não é recriar: é cirúrgico e preserva o que a versão anterior tinha de bom.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `atualizar-kb` |
| **Data** | 2026-06-22 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/atualizar-kb.yaml` |

---

## Problem Statement

A Elpis sabe criar KBs, mas não tinha como atualizá-las. Quando a fonte de verdade de um domínio evolui (ex: o DNA-Orison ganha material novo no Notion, ou uma fonte técnica repo-native muda), a única opção seria recriar a KB do zero — destruindo o que a versão anterior tinha de bom: confidence calibrado, conceitos ainda válidos, estrutura testada. Recriar por cima é caro, perde sinal, e trata uma evolução incremental como se fosse criação. O impacto: ou as KBs estagnam na v1, ou são recriadas perdendo o histórico de calibração. Falta um processo cirúrgico que parta do ativo existente e aplique só o delta. Este workflow inaugura o eixo de ATUALIZAÇÃO do ciclo de vida (criar → usar → atualizar → depreciar).

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual KB atualizar e fornece a fonte evoluída | Sem processo, atualizar é recriar — perde o que estava calibrado |
| elpisArk | Orquestrador-raiz (metade developer) | Sem o eixo de atualização, só sabe criar do zero |
| Agentes consumidores | Resolvem KB-first em runtime | Ficam presos à v1 ou recebem uma v2 que perdeu conceitos válidos |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Ler o estado atual da KB (estrutura, conteúdo, confidence por arquivo) ANTES de consultar a fonte |
| **MUST** | Usar Notion-first quando houver fonte canônica, ou fallback técnico explícito quando a KB for repo-native e Notion não for fonte suficiente |
| **MUST** | Determinar o delta: o que é NOVO (entra), o que ficou OBSOLETO (sai), o que PERMANECE válido (preserva, com confidence) |
| **MUST** | Aplicar a v2 no MESMO path (substituição versionada — sem coexistência de versões; git preserva o histórico) |
| **MUST** | Incrementar a versão em TODOS os arquivos do domínio + no `_index.yaml` (consistência total) |
| **SHOULD** | Preservar o confidence do conteúdo que permaneceu; reatribuir só onde o conteúdo mudou |
| **SHOULD** | Respeitar os limits do molde de KB na v2 (quick-ref ≤100, concept ≤150, pattern ≤200) |
| **COULD** | Apresentar o delta para aprovação antes de aplicar (modo interactive) |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% das atualizações leem o estado atual ANTES de consultar a fonte (ordem obrigatória)
- [ ] 0 conteúdos válidos descartados por silêncio da fonte (só sai o que a fonte CONTRADIZ)
- [ ] 100% do confidence preservado onde o conteúdo permaneceu inalterado
- [ ] 0 arquivos do domínio citando a versão antiga após o incremento (consistência v_n+1)

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — fonte evoluída | `metodologia-orison` v1 existe e o DNA-Orison ganhou material novo | O elpisArk conduz o workflow | Lê v1 → consulta fonte → delta (novo/obsoleto/permanece) → aplica v2 no mesmo path → incrementa v1→v2 em arquivos + `_index.yaml` |
| AT-002 | Preservação por silêncio | Um concept da v1 não é mencionado na fonte atualizada (nem contradito) | O elpisArk determina o delta (step 4) | O concept PERMANECE (não sai por omissão); confidence preservado |
| AT-003 | Domínio inexistente | O domínio informado não está no `_index.yaml` | O elpisArk valida (step 1) | Reporta que não é atualização e aponta `connections-criar-kb` — não cria por aqui |
| AT-004 | Fonte indisponível | O ID dirigido da fonte atualizada não retorna | O elpisArk consulta (step 3) | Reporta a falha e pede decisão — a v1 permanece intacta, não inventa a v2 |
| AT-005 | Fallback técnico válido | A KB existente é técnica/repo-native e mudou no repo/discovery | O elpisArk conduz a atualização | Lê v_n → lista fontes técnicas disponíveis/ausentes → declara por que Notion não é fonte adequada → determina delta com fatos/inferências separados |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não cria KB do zero (isso é `connections-criar-kb`) — atualizar pressupõe um ativo existente
- Não mantém coexistência de versões (v1 e v2 lado a lado) — a v2 substitui; o histórico vive no git
- Não escreve conteúdo de KB no Notion; lê a fonte atualizada quando Notion é fonte. A catalogação no inventário Notion é espelho best-effort do ativo local.
- Não deprecia nem arquiva o domínio (isso é o eixo de depreciação, futuro)
- Não embute command (KB não é invocável — como no `connections-criar-kb`)

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Processo | Ler o estado atual PRECEDE consultar a fonte | Inverter a ordem vira "recriar por cima" e destrói o que a v1 tinha de bom |
| Processo | Sai só o que a fonte CONTRADIZ, não o que ela omite | Silêncio da fonte ≠ obsolescência — preserva por padrão |
| Técnica | Substituição versionada no mesmo path | Sem coexistência; o git é o mecanismo de histórico/rollback |
| Técnica | Consulta ao Notion dirigida por ID, nunca busca aberta | O step 3 usa o ID da fonte; sem varredura |
| Técnica | Fallback técnico é exceção, não conveniência | Só para KB técnica, operacional ou engine-adjacent sem fonte Notion canônica suficiente |
| Técnica | Limits de linha são lei (do `_index.yaml`) | Conteúdo novo que excede vai para arquivo adicional, não infla |
| Técnica | Fidelidade semântica obrigatória | A v2 destila a fonte; copiar verbatim é violação |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `kb/{domínio}/` — mesmo path da v1 (substituição) | A v2 ocupa o lugar; sem `-v2` no nome nem subpasta de versão |
| **KB Domains relevantes** | `kb/_template/` (molde) + `kb/_index.yaml` (registry + limits + confidence_scale + version) | O `_index.yaml` guarda o `version` por domínio (criado no eixo de criação) |
| **Fonte de verdade (Notion-first)** | ID dirigido — a fonte ATUALIZADA do domínio (ex: DNA-Orison `33e78d0d-0859-807e-96cc-c1049e935ffc`) | Resolução de ID via `kb/backlog-notion`; sem varredura |
| **Fonte técnica (fallback)** | Repo, discovery, configs, workflows, hooks, scripts, MCPs, CLIs, logs ou auditorias | Exceção para KB técnica/repo-native sem Notion canônico suficiente |
| **Impacto em sistemas externos** | Leitura de fonte + catalogação best-effort | Não escreve conteúdo da KB no Notion; só espelha versão no inventário quando possível |

**Por que esta seção importa:**
- **Ordem ler→consultar** → o snapshot do estado atual é o que permite o delta; sem ele não há atualização, só recriação
- **Substituição versionada** → mesma localização + git como histórico mantém a KB resolvível e o passado recuperável
- **`version` no `_index.yaml`** → o incremento é a marca formal de que a KB evoluiu (v1 → v2)

> **Nota sobre o delta (o coração da atualização):** a operação de 3 partes — (1) ler estado atual, (2) consultar fonte, (3) determinar delta — é a fronteira entre atualização e criação. A criação tem só a parte (2). A atualização existe para preservar: o delta classifica cada unidade em NOVO/OBSOLETO/PERMANECE, e PERMANECE leva junto o confidence já calibrado. Sem o passo (1) antes do (2), o agente não tem com o que comparar e acaba recriando.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Fonte de verdade Orison | Leitura por ID dirigido (fonte atualizada) | Sem SLA formal; se a leitura falha, pedir decisão (AT-004) — a v1 permanece intacta |
| Repo/discovery | Fonte técnica excepcional | Leitura local/auditoria, com path/linha quando possível | Usar só quando Notion não é fonte canônica suficiente |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| Criar KB | Upstream | A KB v1 que este workflow atualiza | Sem ela, não há o que atualizar (cai em AT-003) |
| `backlog-notion` (KB) | Lateral | Resolve ID→página da fonte atualizada | Sem ela, o ID fica hardcoded na consulta |
| Depreciar KB (futuro) | Downstream | Encerra o ciclo de vida quando o domínio não serve mais | Sem ele, KBs obsoletas não têm saída formal |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| dominio | User Input | kebab-case (domínio existente no `_index.yaml`) | Sim |
| source_mode | User Input / Workflow | `notion_source` (default) ou `technical_fallback` | Sim |
| notion_source_id | User Input | UUID(s) do Notion (fonte atualizada) | Sim em `notion_source` |
| technical_sources | User Input / Workflow | paths, comandos, discovery, logs, auditorias | Sim em `technical_fallback` |
| technical_sources_absent | User Input / Workflow | lista do que não existe ou não foi encontrado | Sim em `technical_fallback` |
| notion_unsuitable_reason | User Input / Workflow | justificativa curta | Sim em `technical_fallback` |
| motivacao | User Input | texto livre — o que mudou / por que atualizar | Não |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | O domínio a atualizar já existe no `_index.yaml` com `version` registrado | A leitura do estado atual não acha a base de comparação | [x] |
| A-002 | O silêncio da fonte sobre um item não significa que ele ficou obsoleto | Conteúdo válido seria apagado por omissão | [x] |
| A-003 | O git é mecanismo suficiente de histórico/rollback (sem coexistência de versões) | Perde-se a v1 se o git não tiver o commit anterior | [x] |
| A-004 | O `version` por domínio existe no `_index.yaml` (criado no eixo de criação) | O incremento não tem campo onde escrever | [x] |

> Premissas não validadas = riscos ativos.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto cristalinos (recriar destrói calibração; KBs estagnam) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; ordem ler→consultar e delta são MUST |
| **Success Criteria** | 3 | Quatro critérios numéricos (100/0/100/0) |
| **Scope** | 2 | Out of Scope e Constraints claros; gap menor — eixo de depreciação ainda não existe (downstream) |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execução.

> A execução real (Fase B) aguarda a `metodologia-orison` v2 ter material real no Notion (fim da semana). Esta rodada entrega só o par workflow + DEFINE; não executa.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-22 | @elpisArk | Versão inicial — atualização de KB por delta, substituição versionada, inaugura o eixo de atualização |

---

## Next Step

**Pronto para:** executar `workflows/connections/atualizar-kb.yaml` (Fase B — quando a fonte tiver material novo)

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma". ✅ Ambas atendidas. Execução adiada deliberadamente para o fim da semana.
