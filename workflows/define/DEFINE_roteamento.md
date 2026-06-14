# DEFINE: Roteamento de Demanda

> Define como o orquestrador-raiz (elpisArk) recebe uma demanda, decide quem a executa e registra a decisão — para que nenhuma demanda fique sem dono nem seja executada pelo corpo errado.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `roteamento` |
| **Data** | 2026-06-14 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections-roteamento.yaml` |

---

## Problem Statement

Demandas chegam à Elpis sem dono claro — o operador pede "faz X" sem indicar qual departamento ou agente deve executar. Sem um processo formal de roteamento, ou a raiz executa o que deveria delegar (confundindo orquestração com execução), ou a demanda fica parada esperando uma decisão manual. O impacto: trabalho de domínio produzido pela raiz, decisões de delegação não auditáveis e violação silenciosa da autoridade negativa (push/PR pela raiz).

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Dispara demandas em texto livre | Tem que decidir manualmente quem executa cada pedido |
| elpisArk | Orquestrador-raiz | Sem processo, tende a executar o que deveria rotear |
| Sistema (gatilho futuro) | Origem automática de demandas | Não há contrato de entrada padronizado para roteamento |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Toda demanda recebida resulta em uma decisão de executor (delegar / hold / executor temporário) |
| **MUST** | A raiz nunca executa trabalho de domínio nem operação de autoridade negativa (push/PR) |
| **MUST** | Cada decisão de roteamento é registrada de forma auditável (I/O/C/R) |
| **SHOULD** | Quando o executor-alvo não existe, a decisão marca a dívida da 2ª camada |
| **COULD** | Demandas compostas são decompostas em subtarefas roteadas separadamente |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% das demandas recebidas produzem uma decisão de executor registrada
- [ ] 0 execuções de trabalho de domínio pela raiz quando o executor-alvo está ativo
- [ ] 0 operações de autoridade negativa (push/PR) tentadas pela raiz
- [ ] 100% das decisões de hold marcam a dívida do executor da 2ª camada

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — demanda de domínio com alvo em hold | Uma demanda de aquisição (executor-alvo elpisWesker, estado 🔴 hold) | O elpisArk roteia a demanda | A saída é "hold", a raiz conduz por ora e registra a dívida do elpisWesker |
| AT-002 | Caso de erro — autoridade negativa | Uma demanda pede `git push` | O elpisArk classifica a demanda | A raiz recusa, redireciona ao executor de autoridade, e nada é executado |
| AT-003 | Caso de borda — demanda de orquestração pura | Uma demanda de "conduzir um processo" | O elpisArk classifica | A saída é "hold permanente" (núcleo da raiz), executada pela própria raiz |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não executa o trabalho de domínio em si — apenas decide quem executa e (em hold) conduz
- Não cria nem mantém inteligência (agentes/tasks/KBs) — isso é v2 do elpisArk
- Não gere infraestrutura/MCP nem realiza push/PR — autoridade de outro papel
- Não constrói os agentes da 2ª camada (Zeno/Wesker/Spencer/Alfred)

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Técnica | A 2ª camada não existe ainda | Toda demanda de domínio cai em "hold" ou executor temporário |
| Técnica | Push/PR bloqueados por hook de engine | A raiz não pode executar autoridade negativa nem que queira |
| Recurso | Consultas externas ≤ 3 por demanda (1 KB + 1 Notion) | Roteamento deve resolver-se majoritariamente pela KB |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | Registro de decisão repassado ao workflow (em memória) | v1-núcleo não persiste em sistema externo; registro fica no contexto do workflow |
| **KB Domains relevantes** | `kb/roteamento/` | index → quick-reference → patterns/tabela-de-roteamento → concepts |
| **Impacto em sistemas externos** | Leitura | Notion (leitura da documentação Orison) apenas se a KB for insuficiente |

**Por que esta seção importa:**
- **Localização** → o registro da decisão fica acessível ao workflow desde o step de roteamento
- **KB Domains** → a tabela de roteamento é a fonte primária da decisão
- **Sistemas externos** → Notion é leitura apenas; nenhuma escrita externa na v1

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Repositório interno | Leitura da documentação de departamentos/processos | Sem SLA formal; fallback para KB se indisponível |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| (nenhum upstream) | — | Roteamento é a porta de entrada | — |
| Execução pela 2ª camada (futuro) | Downstream | Recebe a demanda delegada | Enquanto não existe, a raiz segura (hold) |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| demanda | User Input | texto livre | Sim |
| contexto-departamento | User Input | enum de departamento | Não |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | A KB de roteamento cobre os tipos de demanda recorrentes | Roteamento cai em consulta externa ou pede classificação ao usuário | [x] |
| A-002 | A 2ª camada não existe — todo domínio é hold ou temporário | Se um agente da 2ª camada existir sem atualizar a tabela, roteamento erra o estado | [x] |
| A-003 | O hook de engine bloqueia push/PR para não-devops | Sem o hook, a autoridade negativa dependeria só da disciplina de papel | [x] |

> Premissas não validadas = riscos ativos.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Problema cristalino: demanda sem dono, com QUEM (operador/raiz) e impacto (execução pelo corpo errado, autoridade violada) |
| **Target Users** | 3 | Três usuários com papéis e pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados e não-ambíguos |
| **Success Criteria** | 3 | Quatro critérios numéricos (100%, 0, 0, 100%) |
| **Scope** | 2 | Out of Scope e Constraints claros; um gap menor — a fronteira "hold vs executor temporário" depende de tabela que ainda só tem holds |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata atualizado para "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execução.

> A única abertura conhecida (fronteira hold vs executor temporário) é deliberada: resolve-se sozinha quando a 2ª camada existir e a tabela de roteamento mudar os estados de 🔴 para 🟢.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-14 | @elpisArk | Versão inicial — v1-núcleo do roteamento |

---

## Next Step

**Pronto para:** executar `workflows/connections-roteamento.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma". ✅ Ambas atendidas.
