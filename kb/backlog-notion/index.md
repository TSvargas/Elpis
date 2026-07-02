# Backlog Notion

> **Propósito**: O mapa de resolução do Notion da Orison — página → ID → departamento → tipo de conteúdo. Permite consulta dirigida por ID, nunca por varredura.
> **Validado em**: 2026-06-21
> **Versão**: v1 — semente rasa. Nasce com as 6 âncoras conhecidas. Cresce event-driven (workflow precisa de ID novo) + população manual de Nobel. NÃO obtida por varredura do workspace.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo | O que cobre |
|---------|-------------|
| [concepts/consulta-dirigida-por-id.md](concepts/consulta-dirigida-por-id.md) | Por que consultar o Notion sempre por ID conhecido — e como o mapa cresce |

### Padrões (< 200 linhas cada)

| Arquivo | O que cobre |
|---------|-------------|
| [patterns/mapa-de-ids.md](patterns/mapa-de-ids.md) | A tabela de IDs (as 6 âncoras-semente) e como adicionar uma nova |
| [patterns/databases-inventario.md](patterns/databases-inventario.md) | Os 5 data source IDs das databases de inventário (escrita/espelho) e suas colunas |

### Referência rápida

| Arquivo | O que cobre |
|---------|-------------|
| [quick-reference.md](quick-reference.md) | Cheat sheet — a tabela de IDs condensada e a regra de não-varredura |

---

## Conceitos-chave do domínio

| Conceito | Descrição em uma linha |
|----------|------------------------|
| **Consulta dirigida por ID** | Toda leitura do Notion parte de um ID conhecido — nunca busca aberta |
| **Semente rasa (v1)** | O mapa nasce com as âncoras conhecidas, não com o workspace inteiro |
| **Crescimento event-driven + manual** | Cresce quando um workflow precisa, ou quando Nobel popula — nunca por varredura |
| **Fidelidade semântica** | O conteúdo da fonte é destilado, não copiado; o ID fica como referência |

---

## Ordem de carregamento

| Nível | Arquivos | Quando usar |
|-------|----------|-------------|
| **Básico** | `quick-reference.md` | Resolver o ID de uma página antes de `notion-fetch` |
| **Intermediário** | `patterns/mapa-de-ids.md` | Tabela completa + como adicionar âncora |
| **Avançado** | `concepts/consulta-dirigida-por-id.md` | Entender a regra de não-varredura e o crescimento |

---

## Uso por agente

| Agente | Arquivos primários | Quando carrega este domínio |
|--------|-------------------|-----------------------------|
| `elpisArk` | `patterns/mapa-de-ids.md` | Ao conduzir workflow developer que consulta o Notion (ex: criar-kb) |
| Qualquer agente | `quick-reference.md` | Antes de um `notion-fetch` — para resolver o ID dirigido |

---

## Dependências externas

- Nenhuma KB interna. É a base que outras KBs usam para resolver a fonte de verdade (ex: [metodologia-orison](../metodologia-orison/index.md) resolve o DNA-Orison por este mapa).
