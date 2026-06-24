# DEFINE: {Nome do Processo}

> {Uma frase: o que este processo resolve e para quem.}

---

<!-- =========================================================================
     COMO USAR ESTE MOLDE
     =========================================================================
     1. Copie para workflows/{departamento}/define/DEFINE_{processo}.md
     2. Preencha cada seção substituindo os placeholders {}
     3. Calcule o Clarity Score Breakdown antes de avançar
     4. GATE: Clarity Score < 12/15 → NÃO execute o workflow associado.
              Abra Open Questions e elicite clarificação antes.
     5. Quando atingir ≥ 12/15, atualize o Status para "Pronto para Execução"
        e atualize o campo Clarity Score no Metadata.

     RELAÇÃO COM O WORKFLOW:
     O workflow referencia este arquivo via define_ref:
       define_ref: "workflows/{departamento}/define/DEFINE_{processo}.md"
     O agente orquestrador CARREGA este documento completo antes do primeiro
     step — garantindo que Acceptance Tests, Constraints e Integrações estejam
     disponíveis em contexto durante toda a execução.
     ========================================================================= -->

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `{NOME_DO_PROCESSO}` |
| **Data** | {YYYY-MM-DD} |
| **Autor** | {nome ou @agente} |
| **Status** | `{Rascunho \| Em Progresso \| Precisa Clarificação \| Pronto para Execução}` |
| **Clarity Score** | {X}/15 |
| **Departamento** | `{tatico \| aquisicao \| projetos \| controladoria \| connections}` |
| **Workflow associado** | `workflows/{departamento}/{processo}.yaml` |

<!-- para cross-dept: workflows/x/{processo}.yaml -->

---

## Problem Statement

{1-2 frases descrevendo o problema ou processo. Seja específico sobre QUEM tem o problema e QUAL o impacto quando o processo falha ou não existe.}

> Exemplo: "A equipe de Aquisição não tem um processo formal para qualificar leads antes de investir tempo em proposta — resultando em ciclos de venda longos com prospects sem fit."

---

## Target Users

Quem executa ou é afetado por este processo:

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| {Usuário 1} | {Papel na operação} | {O que os frustra hoje} |
| {Usuário 2} | {Papel na operação} | {O que os frustra hoje} |

> Usuário pode ser Nobel, um agente específico, ou um colaborador externo.

---

## Goals

O que o processo deve alcançar, em ordem de prioridade:

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | {Objetivo crítico — o processo falha sem isso} |
| **MUST** | {Outro objetivo não-negociável} |
| **SHOULD** | {Importante, mas existe workaround se não tiver} |
| **COULD** | {Desejável, é o primeiro a cortar se houver restrição de tempo} |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

Como saberemos que o processo está funcionando. Todo critério deve ter número:

- [ ] {Métrica 1 — ex: "100% dos leads passam por qualificação antes de proposta"}
- [ ] {Métrica 2 — ex: "Tempo médio de execução do processo < 2 horas"}
- [ ] {Métrica 3 — ex: "Taxa de retrabalho pós-handoff < 10%"}

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

Cenários concretos que validam a conclusão do processo. Devem ser testáveis:

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | {Caminho feliz — fluxo normal completo} | {Estado inicial} | {Ação ou evento} | {Resultado esperado e verificável} |
| AT-002 | {Caso de erro — o que acontece quando algo falha} | {Estado inicial} | {Ação ou evento} | {Como o processo lida com o erro} |
| AT-003 | {Caso de borda — situação atípica mas válida} | {Estado inicial} | {Ação ou evento} | {Resultado esperado} |

> AT-001 é obrigatório. AT-002 e AT-003 são altamente recomendados.
> O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

O que este processo explicitamente NÃO faz. Previne scope creep durante a execução:

- {Item 1 — ex: "Não inclui negociação de contrato (processo separado)"}
- {Item 2 — ex: "Não cobre leads de canais orgânicos, apenas outbound"}
- {Item 3 — ex: "Não automatiza envio de e-mail — apenas gera o rascunho"}

---

## Constraints

Limites que o processo deve respeitar:

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Técnica | {ex: "Deve usar o CRM existente (HubSpot)"} | {ex: "Outputs precisam ser campos do HubSpot, não arquivos externos"} |
| Tempo | {ex: "Processo deve completar em < 24h úteis"} | {ex: "Steps síncronos devem ter timeout configurado"} |
| Recurso | {ex: "Sem orçamento para ferramentas novas"} | {ex: "Usar apenas integrações já contratadas"} |

---

## Technical Context

Contexto que o agente orquestrador precisa para executar corretamente. Esta seção é a entrada direta para a fase de execução:

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | {pasta ou sistema onde outputs são gravados} | {ex: "Notion > Banco de Leads > {ano}"} |
| **KB Domains relevantes** | {domínios de kb/ que os agentes devem consultar} | {ex: "kb/aquisicao/, kb/processos-orison/"} |
| **Impacto em sistemas externos** | {Nenhum \| Leitura \| Leitura e Escrita \| TBD} | {ex: "Escreve no HubSpot e no Notion"} |

**Por que esta seção importa:**
- **Localização** → o agente grava outputs no lugar certo desde o primeiro step
- **KB Domains** → o agente consulta os padrões corretos antes de executar
- **Sistemas externos** → previne execuções que escrevem em lugar errado ou falham por falta de acesso

---

## Current State

<!-- =========================================================================
     SEÇÃO OPCIONAL — incluir APENAS em DEFINEs de ATUALIZAÇÃO.
     OMITA inteiramente em DEFINEs de criação (não há estado anterior a ler).
     =========================================================================
     Como ler o snapshot do ativo que JÁ EXISTE, ANTES de consultar a fonte.
     O snapshot é o que torna possível o delta — sem ele, atualização vira recriação. -->

| Aspecto | Onde ler | O que extrair |
|---------|----------|---------------|
| **Versão atual** | {path do ativo / `_index.yaml`} | {vN, confidence calibrado, estrutura existente} |
| **Unidades atuais** | {arquivos / campos} | {o que existe hoje e deve ser comparado com a fonte} |

---

## Delta Policy

<!-- SEÇÃO OPCIONAL — incluir APENAS em DEFINEs de ATUALIZAÇÃO. OMITA em criação.
     Regra de classificação de cada unidade do ativo durante a atualização. -->

Cada unidade do ativo é classificada em uma de três categorias:

- **NOVO** (entra) — presente na fonte atualizada, ausente na versão atual.
- **OBSOLETO** (sai) — contradito pela fonte atualizada (saída explícita, nunca por omissão).
- **PERMANECE** (preserva) — ainda válido; mantém o confidence já calibrado da versão anterior.

> **Preservação por silêncio:** ausência de uma unidade na fonte ≠ remoção. Só sai o que é contradito.

---

## Integrações e Dependências

<!-- Esta seção é OPCIONAL. Preencha quando o processo envolve sistemas externos,
     APIs de terceiros, dados de fontes externas ou dependências de outros processos.
     Omita se o processo é inteiramente interno e sem dependências externas.

     NOTA: Esta seção é a adaptação Orison do "Data Contract" do AgentSpec.
     O foco aqui é B2B — integrações de negócio, não pipelines de dados. -->

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| {ex: HubSpot CRM} | {ex: CRM externo} | {ex: Leitura de leads, escrita de status} | {ex: 99.9% uptime, API REST} |
| {ex: Notion} | {ex: Repositório interno} | {ex: Escrita de registros} | {ex: Sync manual, sem SLA formal} |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| {ex: Captura de Lead} | {ex: Processo upstream} | {ex: Lead qualificado com score} | {ex: Este processo não pode iniciar} |
| {ex: x-closing-faturamento} | {ex: Processo downstream} | {ex: Recebe dados financeiros} | {ex: Handoff bloqueado} |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| {ex: lead_id} | {ex: HubSpot} | {ex: string UUID} | {ex: Sim} |
| {ex: contexto_reuniao} | {ex: Notion} | {ex: texto livre} | {ex: Não} |

---

## Assumptions

Premissas que, se inválidas, invalidam o design do processo. Valide antes de executar:

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | {ex: "O CRM tem todos os dados de contato do lead"} | {ex: "Step de qualificação falhará por dados incompletos"} | [ ] |
| A-002 | {ex: "Nobel revisa outputs diariamente"} | {ex: "Steps com gate humano ficarão travados"} | [ ] |
| A-003 | {ex: "Leads chegam em volume < 20/semana"} | {ex: "Precisará de paralelização dos steps"} | [ ] |

> Valide as premissas críticas (A-001, A-002) ANTES de executar o workflow pela primeira vez.
> Premissas não validadas = riscos ativos.

---

## Clarity Score Breakdown

<!-- =========================================================================
     O GATE DO DEFINE
     =========================================================================
     Pontue cada elemento de 0 a 3. Some os 5 elementos.
     MÍNIMO PARA AVANÇAR: 12/15.

     Se total < 12: NÃO execute o workflow.
     → Identifique os elementos com nota 0 ou 1.
     → Abra perguntas em Open Questions abaixo.
     → Elicite clarificação com Nobel antes de prosseguir.

     Escala:
       0 = ausente (seção vazia ou não preenchida)
       1 = vago ou incompleto (falta número, falta especificidade)
       2 = claro mas faltam detalhes (estrutura boa, um gap relevante)
       3 = cristalino e acionável (sem ambiguidade, pronto para execução)

     Por que este gate existe:
     Workflows executados sobre DEFINEs ambíguos produzem outputs que precisam
     ser refeitos. O Clarity Score é o mecanismo que torna a definição
     determinística — alinhado com o framework I/O/C/R da Orison (todo processo
     deve ter Input, Output, Custo e Retorno claros antes de executar).
     ========================================================================= -->

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | {0–3} | {Por que esta nota — o que está claro ou faltando} |
| **Target Users** | {0–3} | {Por que esta nota} |
| **Goals** | {0–3} | {Por que esta nota} |
| **Success Criteria** | {0–3} | {Por que esta nota} |
| **Scope** | {0–3} | {Por que esta nota — cobre Out of Scope + Constraints} |
| **Total** | **{X}/15** | |

**Decisão:**
- [ ] **≥ 12/15 — Pronto para execução.** Atualize Status no Metadata para "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.** Veja Open Questions abaixo. Não execute o workflow até resolver.

---

## Open Questions

{Liste aqui as perguntas que impedem o Clarity Score de atingir 12/15, ou qualquer ambiguidade relevante que surgiu durante o preenchimento.}

{Se não há questões abertas, escreva: "Nenhuma — pronto para execução."}

> Formato sugerido:
> - **Q1:** {pergunta específica} → responsável: {Nobel / @agente}
> - **Q2:** {pergunta específica} → responsável: {Nobel / @agente}

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | {YYYY-MM-DD} | {autor} | Versão inicial |

---

## Next Step

**Pronto para:** executar `workflows/{departamento}/{processo}.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma".
