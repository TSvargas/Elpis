# Roteamento

> **Propósito**: Como o orquestrador-raiz da Elpis decide quem executa cada demanda — delegar ao executor-alvo (agente departamental ou orquestrador de pilar), segurar ("hold") ou usar um agente AIOX como executor temporário.
> **Validado em**: 2026-07-24

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo | O que cobre |
|---------|-------------|
| [concepts/camada-de-orquestracao.md](concepts/camada-de-orquestracao.md) | Os 5 pilares da camada Connections, os dois eixos (Camada × Autoridade), costuras e invariante de escrita |
| [concepts/decisao-de-delegacao.md](concepts/decisao-de-delegacao.md) | O modelo de decisão: quando delegar, quando segurar, quando usar executor temporário |
| [concepts/regra-de-autoridade.md](concepts/regra-de-autoridade.md) | O que a raiz NÃO faz — push, execução de domínio — e por quê |

### Padrões (< 200 linhas cada)

| Arquivo | O que cobre |
|---------|-------------|
| [patterns/tabela-de-roteamento.md](patterns/tabela-de-roteamento.md) | A tabela demanda→executor, com estado atual (hold / AIOX temporário) e ponto de migração futura |

### Referência rápida

| Arquivo | O que cobre |
|---------|-------------|
| [quick-reference.md](quick-reference.md) | Cheat sheet — a tabela condensada e as restrições da raiz |

---

## Conceitos-chave do domínio

| Conceito | Descrição em uma linha |
|----------|------------------------|
| **Delegação por default** | A raiz roteia e governa; só executa diretamente o que é orquestração pura |
| **5 pilares (por função)** | rotear (`elpisArk`, vivo) · conectar (`elpisSpencer`, designado) · governar (`elpisWesker`) · lembrar (`elpisAlfred`) · projetar (`elpisZeno`) — orquestradores por **função**, não por departamento |
| **Dois eixos** | Camada (Orquestração \| Execução) × Autoridade (Decisor \| Produtor escopado) — classificam cada agente |
| **Hold** | Enquanto o executor-alvo não existe em disco, a raiz segura a função diretamente |
| **Executor temporário** | Um agente AIOX existente (@dev, @qa, @pm…) cobre a função até o pilar nascer |
| **Autoridade negativa** | Há operações que a raiz NUNCA faz (push, PR) — bloqueadas por hook de engine |

---

## Ordem de carregamento

| Nível | Arquivos | Quando usar |
|-------|----------|-------------|
| **Básico** | `quick-reference.md` | Toda demanda — primeira consulta antes de rotear |
| **Intermediário** | `concepts/decisao-de-delegacao.md` | Quando a quick-ref não resolve o caso |
| **Avançado** | `patterns/tabela-de-roteamento.md` | Quando precisa o mapeamento completo demanda→executor |

---

## Uso por agente

| Agente | Arquivos primários | Quando carrega este domínio |
|--------|-------------------|-----------------------------|
| `elpisArk` | `quick-reference.md`, `patterns/tabela-de-roteamento.md` | Em toda demanda recebida — antes de decidir o executor |

---

## Dependências externas

- Nenhuma dependência externa. A regra de autoridade negativa é reforçada pelo hook de engine (`.claude/hooks/enforce-git-push-authority.cjs`), fora do escopo desta KB.
