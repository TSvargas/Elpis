# Camada de Orquestração — Os 5 Pilares

> **Propósito**: O modelo ratificado da camada Connections — cinco funções irredutíveis de orquestração, os dois eixos que classificam cada agente, as fronteiras nomeadas e o invariante de escrita.
> **Confiança**: 0.88 — validado contra fonte primária ratificada (Notion "Elpis Connections", id `39078d0d-0859-81e1-beff-ce5158fd7bf8`); 2ª camada ainda não construída em disco
> **Validado em**: 2026-07-24

---

## Visão geral

`connections` é a **camada de orquestração** do módulo único Elpis: não executa um domínio, **coordena** os outros. Abaixo dela ficam os agentes departamentais, que produzem o trabalho de domínio. A camada é composta por **cinco funções irredutíveis** — *rotear · conectar · governar · lembrar · projetar* — uma por pilar.

Substitui o modelo antigo (obsoleto), em que os quatro orquestradores eram "chefes de departamento" 1-por-departamento. O modelo correto separa **função** de **departamento**.

---

## Os dois eixos (ortogonais)

Cada agente é classificado por dois eixos independentes:

| Eixo | Valores | O que decide |
|------|---------|--------------|
| **Camada** | `Orquestração` \| `Execução` | Coordena os outros (Orquestração) ou produz entregável de domínio (Execução) |
| **Autoridade** | `Decisor` \| `Produtor Escopado` | Decisor lê/decide e não escreve; Produtor escreve **só no próprio domínio** |

Os 5 pilares são **todos** `Camada: Orquestração`. Os agentes departamentais são `Camada: Execução`. Autoridade varia por pilar.

---

## Os 5 pilares (ratificado)

| Agente | Pilar | Pergunta que responde | Autoridade | Estado |
|--------|-------|-----------------------|------------|--------|
| `elpisArk` | **rotear** — roteamento + ciclo de vida dos ativos | "Para onde essa demanda vai?" | Decisor (Read/Grep/Glob — nunca escreve) | 🟢 vivo |
| `elpisSpencer` | **conectar** — economia operacional, tooling e conexões (Token Economy · CLI-first/MCP · criar-connection/add-cli/add-mcp · context budget · higiene de runtime e engine) | "Qual ferramenta/superfície usar, e a que custo?" | Produtor escopado (config de tooling/runtime + KBs do domínio) | 🔴→ **designado**; vivo de facto (Token Economy sob guarda do Ark). Nasce após o gate técnico do `criar-agente` (3.1b) |
| `elpisWesker` | **governar** — qualidade, drift, maturidade e crivo de importação (AIOX/AgentSpec) | "A inteligência está correta, madura e coerente?" | Decisor/auditor (lê, audita, escala; não escreve) | 🔴 teórico — nasce antes da Fase 4a (executor do crivo `metodologia-orison v2`) |
| `elpisAlfred` | **lembrar** — memória, inventário e curadoria (catalogação · diário · changelog · linha do tempo) | "Onde isso vive, qual seu histórico e estado?" | Produtor escopado (write só no espelho Notion; dono da `catalogar-ativo`) | 🔴 teórico — herda a catalogação (task já executor-agnóstica) |
| `elpisZeno` | **projetar** — entregáveis, destilação e projeção (governa `artefatos/`; o que sai da Elpis; modelo Palantir) | "O que sai da Elpis, em que forma, para qual destino?" | Produtor escopado (write só em `artefatos/` e na projeção externa) | 🔴 teórico — nasce quando os primeiros projetos de cliente se aproximarem |

---

## Costuras (fronteiras nomeadas)

- **Wesker × Zeno:** Wesker audita a **fábrica** (inteligência interna — coerência, drift, maturidade); Zeno responde pelo **produto** (a qualidade do que sai). A Elpis-que-produz vs o-que-é-produzido — a fronteira Q1/Q2.
- **Ark × Wesker (saturação):** o Ark **conduz** a criação em massa (via `criar-*`); o Wesker é o **crivo** — aplica a `metodologia-orison v2` sobre o que entra. Criador ≠ auditor.
- **Ark × Alfred (inventário):** o Ark orquestra os meta-workflows onde a catalogação acontece; o **dono do write** de inventário é o Alfred. O Ark orquestra, nunca possui o write.
- **Guarda transitória:** o que ainda não tem owner fica sob o Ark, com **transferência explícita** quando o dono nasce (padrão em uso: Token Economy → Spencer).

---

## Invariante de escrita (viga)

**Nenhum agente da camada escreve inteligência** (`kb/`, `tasks/`, `workflows/`, agents) diretamente — inteligência nasce e muda **só pelos meta-workflows** `criar-*` / `atualizar-*`, roteados pelo Ark. Produtores têm write **escopado ao próprio domínio**:

- Alfred → espelho Notion
- Spencer → config de tooling/runtime
- Zeno → `artefatos/` e projeção externa

A manutenção de engine pertence ao **Spencer** (higiene de runtime); para todos os demais, `.aiox-core/` segue 🔒 (obedece-não-mexe).

---

## Ordem de nascimento (por demanda — flexível)

**Spencer → Wesker (antes da 4a) → Alfred → Zeno.** A ordem segue a demanda real e pode ser ajustada. **Gate técnico do primeiro nascimento:** resolver a lacuna do `criar-agente` — hoje ele não suporta orquestrador de 2ª camada (correção da rodada 3.1b). Enquanto isso, cada pilar não-nascido é **hold**: a raiz segura a função.

---

## Relacionados

- [Tabela de roteamento](../patterns/tabela-de-roteamento.md) — o mapeamento operacional demanda→executor
- [Decisão de delegação](decisao-de-delegacao.md) — como a raiz decide delegar / hold / temporário
- [Regra de autoridade](regra-de-autoridade.md) — a autoridade negativa da raiz
