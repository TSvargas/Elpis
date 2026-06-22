# Consulta Dirigida por ID

> **Propósito**: Por que a Elpis consulta o Notion sempre por ID conhecido, nunca por varredura aberta — e como o mapa de IDs cresce.
> **Confiança**: 0.80 — derivado da convenção de ground-truth dos workflows developer; princípio sólido, sem validação de fonte primária
> **Validado em**: 2026-06-21

---

## Visão geral

O Notion da Orison é a fonte de conteúdo e decisões. Mas o workspace é grande e a varredura aberta é cara e imprecisa. A regra: **toda consulta ao Notion parte de um ID conhecido**. O `backlog-notion` é o mapa que torna isso possível — página → ID → departamento → tipo de conteúdo.

---

## O conceito

A consulta dirigida tem três propriedades:

| Propriedade | O que significa |
|-------------|-----------------|
| **Dirigida por ID** | Um agente resolve o ID no mapa e faz `notion-fetch` direto. Nunca `notion-search` aberto para "descobrir" a página. |
| **Fidelidade semântica** | O conteúdo é destilado, não copiado verbatim. O ID fica como referência da fonte. |
| **Crescimento event-driven + manual** | O mapa nasce raso com âncoras conhecidas. Cresce quando um workflow precisa de um ID novo (event-driven) ou quando Nobel o popula manualmente. **Nunca por varredura do workspace.** |

**Por que não varrer:** varredura gasta tool calls, traz ruído e quebra a assimetria leitura/escrita (a Elpis lê o Notion, mas não cataloga sozinha). Catalogar é rodada deliberada, separada.

---

## Referência rápida

| Entrada / Condição | Saída / Resultado | Observação |
|--------------------|-------------------|------------|
| Preciso de uma página já no mapa | `notion-fetch` pelo ID | Caminho normal |
| Preciso de página que não está no mapa | Pedir o ID / escalar — não varrer | Crescimento event-driven |
| Tentação de `notion-search` para achar a página | Não fazer | Viola consulta dirigida |
| Encontrei um ID novo durante um workflow | Adicionar ao [mapa de IDs](../patterns/mapa-de-ids.md) | Event-driven |

---

## Errado vs correto

**Errado:**

```
Preciso da metodologia → notion-search "metodologia orison" →
abrir o primeiro resultado que parecer certo.
```

**Correto:**

```
Preciso da metodologia → resolver no mapa: DNA-Orison →
33e78d0d-0859-807e-96cc-c1049e935ffc → notion-fetch por esse ID.
```

---

## Relacionados

- [Mapa de IDs](../patterns/mapa-de-ids.md)
