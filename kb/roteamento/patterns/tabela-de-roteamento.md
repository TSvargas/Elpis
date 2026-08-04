# Tabela de Roteamento

> **Propósito**: Mapeamento operacional demanda→executor sob o modelo dos 5 pilares. Dois eixos: demanda de **domínio** → agente departamental (Execução); demanda de **função de orquestração** → orquestrador de 2ª camada, por função.
> **Confiança**: 0.85 — ancorado na doutrina ratificada (Notion "Elpis Connections") + estrutura departamental Orison; `elpisSpencer` ativo e demais pilares ainda sujeitos aos estados abaixo
> **Validado em**: 2026-08-04

---

## Quando usar

- Toda vez que a raiz recebe uma demanda e precisa identificar o executor-alvo
- Quando a [quick-reference](../quick-reference.md) não resolve o caso por ser ambíguo
- Antes de registrar uma decisão de delegação (a tabela fornece alvo + estado)

---

## O modelo — dois eixos

O antigo modelo (departamento → 1 orquestrador-chefe) está **obsoleto**. O correto separa **função** de **departamento**, com duas perguntas ortogonais:

1. É demanda de **domínio** (produzir um entregável) ou de **função de orquestração** (rotear/conectar/governar/lembrar/projetar)?
2. Domínio → **agente departamental** (Camada Execução). Função → **orquestrador de 2ª camada** (Camada Orquestração), escolhido pela **função**, não pelo departamento.

> Modelo completo dos 5 pilares e dos dois eixos: [camada-de-orquestração](../concepts/camada-de-orquestracao.md).

---

## Eixo 1 — Demanda de domínio → agente departamental (Execução)

| Departamento | Agente departamental | Estado atual |
|--------------|----------------------|--------------|
| tatico | `tatico-estrategista` | 🟢 ativo |
| aquisicao | (a criar) | 🔴 não existe → **hold** (raiz executa) |
| projetos | (a criar) | 🔴 não existe → **hold** (raiz executa) |
| controladoria | (a criar) | 🔴 não existe → **hold** (raiz executa); push via `@devops`, lifecycle de Connections via `elpisSpencer` |

O antigo mapeamento "projetos → `elpisSpencer`" era resíduo do modelo 1-por-departamento e foi **removido**: os departamentos são servidos por agentes departamentais de Execução, não pelos pilares de orquestração.

---

## Eixo 2 — Demanda de função de orquestração → orquestrador de 2ª camada

| Função | Pilar | Orquestrador | Estado atual |
|--------|-------|--------------|--------------|
| Roteamento + ciclo de vida dos ativos | rotear | `elpisArk` (a própria raiz) | 🟢 ativo — núcleo permanente |
| Tooling, economia, CLI/MCP, higiene de runtime/engine | conectar | `elpisSpencer` | 🟢 ativo — owner funcional do lifecycle de Connections; mudanças de inteligência continuam conduzidas pelo `elpisArk` |
| Qualidade, drift, maturidade da inteligência | governar | `elpisWesker` | 🔴 não existe → **hold**; `@qa` cobre a auditoria |
| Memória, inventário, catalogação | lembrar | `elpisAlfred` | 🔴 não existe → **hold**; sessão-topo executa a `catalogar-ativo` |
| Entregáveis, destilação, projeção externa | projetar | `elpisZeno` | 🔴 não existe → **hold** (raiz executa) |

<!-- PONTO DE MIGRAÇÃO FUTURA:
     O mecanismo é o mesmo do modelo antigo — quando um pilar nasce, trocar a coluna
     "Estado atual" de 🔴 hold para 🟢 ativo e o roteamento passa a delegar de fato,
     SEM mudar o mecanismo, só o alvo. O `elpisSpencer` governa tooling/MCP/runtime, mas
     NÃO a autoridade de git: push é do Nobel (hook), commit é da sessão executora,
     `@devops` é engine. Nenhum orquestrador herda autoridade sobre o estado publicado
     do repo — ver [regra de autoridade](../concepts/regra-de-autoridade.md). -->

### Colisão `connections` resolvida

O Ark e os demais pilares são **todos** `connections` e **não competem**: o Ark é o **root router** (função *rotear*) — decide **para onde** a demanda vai; Spencer/Wesker/Alfred/Zeno são **orquestradores escopados por função**. O Ark roteia **para** eles (quando vivos) ou segura em hold. Não há mais uma "linha connections" única disputada.

---

## Sequência de decisão

1. A demanda é de **domínio** ou de **função de orquestração**?
2. **Domínio** → identificar o departamento → agente departamental (Eixo 1).
   **Função** → identificar a função → orquestrador de 2ª camada (Eixo 2).
3. Ler o estado atual do alvo.
   - 🟢 ativo → **delegar**.
   - 🔴 não existe → checar executor temporário (AIOX): há → usar, marcando temporário; não há → **hold** (a raiz executa e marca dívida da 2ª camada).
4. Registrar a decisão (alvo, eixo, estado, saída) — auditável por I/O/C/R.

---

## Configuração / Parâmetros

| Parâmetro | Padrão | Descrição |
|-----------|--------|-----------|
| `estado-alvo` | `hold` | Estado de cada executor; vira `ativo` quando o agente é construído |
| `executor-temporario` | `none` | Agente AIOX que cobre a lacuna até a migração (ex: `@qa` para *governar*, sessão-topo para *lembrar*) |

---

## Exemplo de uso

Demanda recebida: *"Adiciona o MCP do Asaas e ajusta o CLI-first pra essa rotina."*

1. Não é entregável de domínio — é **função de orquestração**: tooling/MCP/CLI.
2. Função → *conectar* → `elpisSpencer` (Eixo 2).
3. Estado → 🟢 ativo; `elpisSpencer` assume o lifecycle funcional da Connection.
4. Como Asaas é somente candidato legado documentado, a migração começa em `avaliar-connection`; nenhuma forma `npx`, package direto, binário ou versão desejada é presumida.
5. `elpisArk` conduz apenas eventual mudança de inteligência; `@devops` entra somente se houver infraestrutura AIOX/Docker aplicável.
6. Registro: `{demanda: add-mcp-asaas, eixo: função/conectar, alvo: elpisSpencer, estado: ativo, saida: avaliar-connection}`.

---

## Ver também

- [Camada de orquestração — 5 pilares](../concepts/camada-de-orquestracao.md)
- [Decisão de delegação](../concepts/decisao-de-delegacao.md)
- [Regra de autoridade](../concepts/regra-de-autoridade.md)
