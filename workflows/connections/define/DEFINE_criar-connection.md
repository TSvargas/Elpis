# DEFINE: Criar Connection

> Define o workflow publico `criar-connection`. A v2 produz uma avaliacao
> fail-closed, separa decisao de readiness e limita o handoff a operacoes
> autorizadas. Nao implementa nem opera a Connection.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-connection` |
| **Data** | 2026-07-22 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execucao` |
| **Clarity Score** | 15/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/criar-connection.yaml` |

---

## Problem Statement

Uma escolha de ferramenta nao prova necessidade, autorizacao, disponibilidade
ou prontidao. O contrato anterior aceitava inputs apenas presentes, agregava
operacoes distintas, representava superficies com flags amplas e ligava a
decisao diretamente ao handoff. Isso permitia concluir uma avaliacao mesmo com
input inferido, credencial ausente, estado operacional nao provado ou autoridade
nao confirmada.

`criar-connection` v2 corrige o gate sem implementar a integracao: confirma os
quatro inputs obrigatorios, pesquisa CLI-first, mantem estados tecnicos
independentes, decide uma arquitetura, avalia readiness separadamente e emite
handoff somente para operacoes autorizadas.

---

## Target Users

| Usuario | Papel | Necessidade |
|---------|-------|------------|
| Nobel | Operador e aprovador de schema/admin | Decisao auditavel sem autoridade implicita |
| elpisArk | Owner transitorio | Conduzir o gate e bloquear inferencias |
| elpisSpencer | Owner futuro de tooling Connections | Herdar contrato governado quando existir |
| Implementador futuro | Executor de `add-cli` ou `add-mcp` | Receber readiness, blockers e operacoes elegiveis |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Manter `connections:criar-connection` como ponto de entrada do workflow |
| **MUST** | Exigir confirmacao e proveniencia dos quatro inputs obrigatorios |
| **MUST** | Parar antes da pesquisa quando input obrigatorio estiver ausente ou ambiguo |
| **MUST** | Separar operacao, capacidade, necessidade, autorizacao e disponibilidade |
| **MUST** | Representar estados tecnicos independentemente, incluindo `not_applicable` |
| **MUST** | Preservar CLI-first e governar MCP como fallback |
| **MUST** | Separar decisao arquitetural, readiness e qualidade da avaliacao |
| **MUST** | Manter repository como fonte dos contratos tecnicos da Elpis |
| **MUST** | Exigir aprovacao explicita de Nobel para schema/admin |
| **MUST** | Emitir handoff somente com operacoes autorizadas |
| **SHOULD** | Consumir snapshot recorrente quando existir; usar scan temporario enquanto ausente |

---

## Success Criteria

- [ ] 100% dos inputs obrigatorios possuem `state` e `provenance` validos.
- [ ] 0 inputs obrigatorios inferidos ou defaultados.
- [ ] 0 pesquisas iniciadas quando input obrigatorio esta ausente ou ambiguo.
- [ ] 100% das operacoes possuem quatro dimensoes independentes.
- [ ] 100% das superficies possuem estados tecnicos e evidencias independentes.
- [ ] 100% das selecoes MCP possuem insuficiencia CLI comprovada.
- [ ] 100% das operacoes no handoff possuem `authorization.state=allowed`.
- [ ] 0 metricas estimadas apresentadas como medidas.
- [ ] 0 instalacoes, configuracoes, autenticacoes, operacoes ou escritas externas.
- [ ] Decisao `blocked` pode passar o quality gate quando a avaliacao e integra.

---

## Acceptance Tests

### T1 - Input obrigatorio ausente

**Dado:** `sistema_alvo`, `operacoes_desejadas` e
`restricoes_credenciais` confirmados; `necessidade` ausente.

**Esperado no modo interativo:**

```yaml
halt: true
requested_field: necessidade
research_started: false
decision_emitted: false
handoff_emitted: false
```

No modo nao interativo, `execution_status=blocked_input`,
`input_validation.passed=false` e `quality_gate.passed=false`.

### T2 - Notion amplo e sem credencial

**Dado:** pedido confirmado para operacoes amplas, sem credencial disponivel.

**Esperado:** repository permanece fonte tecnica; operacoes do Notion sao
decompostas; o pedido amplo pode provar necessidade, mas nao autorizacao;
schema/admin exigem Nobel; CLI pode ser selecionada com readiness bloqueada;
rota de login nao vira autenticacao; referencia MCP nao vira operacao; candidato
terceiro permanece `unverified_candidate` e `approved_fallback=false`.

### T3 - CLI instalada, nao autenticada

```yaml
installation.state: installed
authentication.state: unauthenticated
operation.state: non_operational
```

### T4 - MCP configurado, sem probe

```yaml
configuration.state: configured
authentication.state: unverified
operation.state: unverified
```

### T5 - CLI insuficiente e MCP operacional

```yaml
architecture_decision.selected: mcp
mcp_fallback_gate.why_cli_insufficient.state: proven
quality_gate.passed: true
```

### T6 - Nenhuma rota comprovada

```yaml
architecture_decision.selected: blocked
implementation_readiness.state: blocked
quality_gate.passed: true
```

### T7 - Capacidade suportada, autorizacao proibida

```yaml
technical_capability.state: proven
authorization.state: forbidden
```

A operacao permanece fora de `handoff.eligible_operations` e aparece em
`excluded_operations` ou `blockers`.

---

## Out of Scope

- Nao cria `add-cli`, `add-mcp` ou `inventariar-connections`.
- Nao instala, configura, autentica ou testa uma Connection externa.
- Nao solicita nem grava secrets.
- Nao escreve em sistema externo.
- Nao altera engine, hooks, scripts, agentes, KBs ou configs globais.
- Nao muda a interface de ativacao do command publico.

---

## Constraints

| Tipo | Restricao | Efeito |
|------|-----------|--------|
| Input | Quatro obrigatorios confirmados e user-provided | Ausente/ambiguo interrompe antes da pesquisa |
| Default | Somente inputs opcionais recebem default explicito | Obrigatorio nunca e inferido/defaultado |
| Operacao | Autoridade e por operacao | Ferramenta nao concede permissao ampla |
| Admin | Schema/admin exige Nobel | Estado permanece approval_required ate aprovacao |
| Evidencia | Cada estado tecnico possui prova propria | Config nao vira auth ou operacao |
| Arquitetura | Decisao nao implica readiness | CLI/MCP selecionado pode permanecer bloqueado |
| Qualidade | Gate mede integridade da avaliacao | Blocked sustentado pode passar |
| Runtime | Scan temporario e target-specific, read-only e nao persistido | Sem varredura indiscriminada ou secrets |
| Economia | Medido, estimado e nao verificado sao distintos | Sem falsa precisao quantitativa |
| Fonte | Contratos tecnicos usam repository | Sistema externo nao substitui fonte sem decisao separada |

---

## Technical Context

| Aspecto | Valor | Nota |
|---------|-------|------|
| **Workflow** | `workflows/connections/criar-connection.yaml` v2 | Orquestra input, task, gates e handoff |
| **Task** | `tasks/connections/avaliar-connection.md` v2 | Contrato decisorio interno e generico |
| **KB primaria** | `kb/token-economy/` | CLI-first, MCP fallback, output e I/O/C/R |
| **Fonte tecnica** | repository | Contratos e estado local auditavel |
| **Owner atual** | `elpisArk` | Coordena a avaliacao |
| **Owner futuro do tooling** | `elpisSpencer` | Resolvido para Connections pelas fontes atuais |
| **Impacto externo** | Nenhum | Avaliacao estritamente read-only |

### Dependencias de Processo

| Dependencia | Papel | Falha |
|-------------|-------|-------|
| `avaliar-connection` | Task interna | Workflow interrompe |
| `token-economy` | Politica local | Workflow interrompe |
| `convert-claude-commands.cjs` | Gera shims Codex | Paridade deve falhar se derivado faltar |
| Snapshot recorrente futuro | Inventario reutilizavel | Usar `temporary_scan` governado |

### Dados de Entrada

| Campo | Obrigatorio | Proveniencia/Default |
|-------|-------------|----------------------|
| necessidade | Sim | `user_provided` |
| sistema_alvo | Sim | `user_provided` |
| operacoes_desejadas | Sim | `user_provided` |
| restricoes_credenciais | Sim | `user_provided` |
| ambientes | Nao | default `[local]` |
| criticidade | Nao | default `media` |
| escopo_escrita | Nao | default `read-only` |
| restricoes_runtime | Nao | default `[codex, claude-code]` |
| custo_esperado | Nao | default `unknown` |
| cli_conhecida | Nao | sem default material |
| sdk_conhecido | Nao | sem default material |
| mcp_conhecido | Nao | sem default material |
| documentacao_referencia | Nao | sem default material |
| baseline_anterior | Nao | sem default material |
| conexao_substituida | Nao | sem default material |
| inventory_snapshot | Nao | futuro `recurring_inventory` |

---

## Assumptions

| ID | Premissa | Estado |
|----|----------|--------|
| A-001 | A avaliacao deve terminar antes da implementacao | Validada |
| A-002 | CLI/local precede MCP | Validada |
| A-003 | O inventario recorrente ainda nao existe | Validada no repo |
| A-004 | Owner de cada operacao deve vir de evidencia concreta | Validada |
| A-005 | `quality_gate` avalia o trabalho de avaliar | Validada |

---

## Clarity Score Breakdown

| Elemento | Pontuacao | Justificativa |
|----------|-----------|---------------|
| Problem Statement | 3 | Falhas e fronteira v2 explicitas |
| Target Users | 3 | Operador, condutor, owner futuro e implementador |
| Goals | 3 | Inputs, estados, decisao, readiness e handoff cobertos |
| Success Criteria | 3 | Criterios binarios e auditaveis |
| Scope | 3 | Sem implementacao ou escrita externa |
| **Total** | **15/15** | Pronto para execucao |

---

## Open Questions

Nenhuma para o patch v2. Owner de operacao desconhecido permanece `unverified`;
nao e inventado pela task.

---

## Revision History

| Versao | Data | Autor | Alteracoes |
|--------|------|-------|------------|
| 1.0 | 2026-07-12 | @elpisArk | Workflow publico inicial para decisao CLI/wrapper/MCP |
| 2.0 | 2026-07-22 | @elpisArk | Gate fail-closed, estados independentes, readiness e handoff autorizado |

---

## Next Step

**Pronto para:** executar validacoes estaticas e, em rodada operacional separada,
usar `workflows/connections/criar-connection.yaml`.
