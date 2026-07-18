# DEFINE: Auditoria Token Economy

> Define o workflow publico que executa a auditoria read-only da Token Economy,
> acionando a task interna `auditar-economia-tokens` sem duplicar sua logica.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `auditar-token-economy` |
| **Data** | 2026-07-09 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 15/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/auditar-token-economy.yaml` |

---

## Problem Statement

Nobel precisa acionar a auditoria da Token Economy como rotina publica da Elpis
sem transformar a task interna em command direto. Sem um workflow ponto de
entrada, a execucao fica acessivel apenas como prompt/task direta no Codex ou
por instrucao manual, o que dificulta repeticao, quality gate e futura
catalogacao operacional.

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel | Operador unico da Orison | Precisa auditar economia de tokens por command estavel |
| elpisArk | Orquestrador-raiz | Precisa acionar a task interna sem duplicar sua logica |
| elpisSpencer | Owner futuro | Precisara herdar um ponto de entrada governado para Token Economy |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Criar workflow ponto de entrada `auditar-token-economy` para acionar a task interna |
| **MUST** | Preservar execucao normal read-only, sem escrita local ou externa |
| **MUST** | Garantir cadeia `command -> workflow -> task -> KB` |
| **MUST** | Validar output contract da task: resumo, matriz, fatos, inferencias, riscos, I/O/C/R, quality gate e recomendacoes |
| **SHOULD** | Normalizar defaults seguros para escopo, superficies, profundidade e baseline |
| **COULD** | Registrar recomendacao de proximo passo sem automatizar alteracoes |

---

## Success Criteria

- [ ] 100% das execucoes chamam `tasks/connections/auditar-economia-tokens.md`.
- [ ] 0 arquivos alterados durante a execucao normal do workflow.
- [ ] 100% dos relatorios aprovados contem matriz das 13 superficies, salvo escopo explicito menor.
- [ ] 100% dos relatorios aprovados separam fato provado de inferencia.
- [ ] 100% dos relatorios aprovados usam evidencia por path/linha quando possivel.
- [ ] 0 chamadas MCP/Notion por default durante a execucao.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz | Task e KB existem; inputs ausentes | O workflow executa com defaults | Chama a task com `escopo=token-economy`, `superficies_alvo=all`, `profundidade_task=normal`, `baseline_ref=current` |
| AT-002 | Escopo menor | Usuario informa subconjunto de superficies | O workflow normaliza inputs | A task recebe o subconjunto e o gate aceita cobertura menor explicitamente declarada |
| AT-003 | Escrita detectada | Algum step altera arquivo ou tenta commit/push/install | O gate avalia read-only | Workflow interrompe e reporta violacao |
| AT-004 | MCP/Notion indevido | Execucao tenta usar MCP/Notion por conveniencia | O gate avalia ferramentas | Workflow bloqueia e exige KB/local |
| AT-005 | Task ausente | Path da task interna nao existe | Preflight executa | Workflow faz halt sem fallback |
| AT-006 | Alias depreciado | Usuario informa `profundidade=standard` | O workflow normaliza inputs | Execucao continua e a task recebe `profundidade=normal` |
| AT-007 | Profundidade invalida | Usuario informa valor fora do enum aceito | O gate valida inputs | Workflow faz halt sem chamar a task |

---

## Out of Scope

- Nao cria nem altera a task `auditar-economia-tokens`.
- Nao altera a KB `token-economy`.
- Nao cria script, hook ou agente.
- Nao executa catalogacao Notion durante a auditoria.
- Nao aplica automaticamente recomendacoes do relatorio.

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Arquitetural | Command deve apontar ao workflow, nao diretamente a task | Workflow preserva a interface publica e task continua interna |
| Operacional | Execucao normal e read-only | Steps nao podem editar, criar, deletar, commitar, pushar ou instalar |
| Fonte | KB local `token-economy` e fonte primaria | Notion nao e fonte de conteudo deste fluxo |
| Ferramentas | MCP/Notion proibido por default na execucao | Chamadas externas so aparecem como excecao justificada no relatorio |
| Escopo | Workflow nao duplica a logica da task | Workflow apenas valida/defaulta inputs, chama task e fecha gate |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `workflows/connections/auditar-token-economy.yaml`, `.claude/commands/connections/auditar-token-economy.md` | Workflow e command ponto de entrada |
| **Task chamada** | `tasks/connections/auditar-economia-tokens.md` | Task interna, read-only |
| **KB Domains relevantes** | `kb/token-economy/` | Fonte primaria da auditoria |
| **Impacto em sistemas externos** | Nenhum na execucao normal | Notion so e espelho/inventario na criacao do ativo |

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion | Espelho/inventario | Catalogacao do workflow/command durante criacao do ativo | Best-effort; falha nao faz rollback local |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| `auditar-economia-tokens` | Task interna | Auditoria read-only e relatorio | Workflow nao executa |
| `token-economy` | KB | Fonte tecnica primaria | Workflow nao executa |
| `convert-claude-commands.cjs` | Script de paridade | Mirror/prompt Codex derivados | Commit de construcao nao passa gate |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| escopo | User Input | string; default `token-economy` | Nao |
| superficies_alvo | User Input | `all` ou lista de superficies | Nao |
| profundidade | User Input | `rapida`, `normal`, `profunda`; default `normal`; alias depreciado `standard` | Nao |
| baseline_ref | User Input | commit, branch, data ou `current` | Nao |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | A task interna existe e permanece read-only | Workflow nao pode cumprir o objetivo | [x] |
| A-002 | A KB `token-economy` existe e e fonte primaria | Auditoria ficaria sem base local | [x] |
| A-003 | `normal` e o default canonico; `standard` mapeia temporariamente para `normal` sem semantica distinta | Chamadas publicas antigas podem exigir compatibilidade transitoria | [x] |
| A-004 | Command Variante C e o formato correto para ponto de entrada | Namespace publico ficaria poluido ou inconsistente | [x] |

---

## Politica de Depreciacao — profundidade

```yaml
input: profundidade
canonical_values:
  - rapida
  - normal
  - profunda
default: normal
deprecated_alias:
  value: standard
  maps_to: normal
  semantic_difference: none
  owner: "@elpisArk"
  future_owner: elpisSpencer
  compatibility_reason: public workflow previously defaulted to standard
runtime_guidance: documentary
```

O alias continua aceito sem bloquear ou alterar o resultado tecnico. A
orientacao permanece documental porque o workflow v1 nao possui superficie de
diagnostico runtime nao bloqueante e seu output contract nao deve ser ampliado.

### Gate de remocao futura

`standard` so pode ser removido em rodada separada quando todos os itens forem
verdadeiros:

- [ ] Nobel confirmou que nao distribuiu nem depende de chamadas externas com `profundidade=standard`.
- [ ] Busca integral no repo continua sem consumidores versionados do alias.
- [ ] O command foi executado com `profundidade=normal` no Claude Code.
- [ ] O command foi executado com `profundidade=normal` no Codex.
- [ ] Ambos os testes preservaram contrato e outputs.
- [ ] Uma rodada explicita de remocao foi aprovada.

Nao remover por data, idade ou numero de commits.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Problema, impacto e cadeia desejada estao explicitos |
| **Target Users** | 3 | Nobel, elpisArk e owner futuro identificados |
| **Goals** | 3 | MUST/SHOULD/COULD cobrem cadeia, read-only e output |
| **Success Criteria** | 3 | Criterios numericos e verificaveis |
| **Scope** | 3 | Out of Scope e Constraints delimitam task, KB, Notion e escrita |
| **Total** | **15/15** | |

**Decisão:**
- [x] **>= 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execucao.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.1 | 2026-07-18 | @elpisArk | Default canonico `normal`; `standard` depreciado com gate de remocao |
| 1.0 | 2026-07-09 | @elpisArk | Versao inicial do DEFINE para workflow publico de auditoria Token Economy |

---

## Next Step

**Pronto para:** executar `workflows/connections/auditar-token-economy.yaml`
