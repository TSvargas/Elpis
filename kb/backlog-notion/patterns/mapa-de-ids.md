# Mapa de IDs do Notion

> **Propósito**: A tabela de resolução página Notion → ID → departamento → tipo de conteúdo. O coração do domínio `backlog-notion`.
> **Confiança**: 0.85 — as 6 âncoras são IDs confirmados do mapa do projeto (DNA-Orison validado por fetch nesta rodada); mapa intencionalmente raso (v1 semente)
> **Validado em**: 2026-06-21

---

## Quando usar

- Um agente precisa consultar o Notion e tem que resolver o ID da página
- Um workflow developer (criar-kb, criar-agente) precisa da fonte de verdade de um domínio
- Antes de qualquer `notion-fetch` — resolver o ID aqui primeiro

---

## Implementação

### A tabela de âncoras (v1 — semente)

| Página | ID | Departamento | Tipo de conteúdo |
|--------|----|--------------|--------------------|
| **DNA-Orison** | `33e78d0d-0859-807e-96cc-c1049e935ffc` | Tático | Voz, posicionamento, metodologia |
| **Tático** | `32c78d0d-0859-80d1-a489-d07f1fcc5fd1` | Tático | Planejamento / Estratégia |
| **Aquisição** | `32c78d0d-0859-8099-8aab-fed2f049e7a0` | Aquisição | Geração / conversão de leads |
| **Projetos** | `32c78d0d-0859-804a-ac2a-f96d4410ccb0` | Projetos | Entrega / soluções |
| **Controladoria** | `32c78d0d-0859-8068-9209-d08027385bf8` | Controladoria | Contábil / Financeiro |
| **Elpis** | `36178d0d-0859-8089-957f-d75a0ad42c24` | connections | O OS agêntico |

> **v1 rasa por desenho.** São as âncoras conhecidas — não o workspace inteiro. O mapa **não** foi obtido por varredura; cresce event-driven (workflow precisa de um ID novo) ou por população manual de Nobel.

### Como adicionar uma âncora nova

1. O ID surge naturalmente (um workflow precisou da página, ou Nobel forneceu)
2. Acrescentar uma linha à tabela: página, ID, departamento, tipo de conteúdo
3. Atualizar a `validated` do domínio em `kb/_index.yaml`
4. **Nunca** varrer o workspace para "preencher" o mapa

---

## Configuração / Parâmetros

| Parâmetro | Padrão | Descrição |
|-----------|--------|-----------|
| Modo de crescimento | event-driven + manual | Nunca por varredura automática |
| Profundidade | âncoras de topo | Páginas-raiz por departamento, não toda subpágina |

---

## Exemplo de uso

O workflow `connections-criar-kb` (B1) precisou destilar a metodologia Orison:

```
Domínio: metodologia-orison
Fonte: resolver no mapa → DNA-Orison → 33e78d0d-0859-807e-96cc-c1049e935ffc
Ação: notion-fetch por esse ID → destilar (fidelidade semântica)
```

A consulta foi dirigida pelo ID da tabela — sem busca aberta.

---

## Ver também

- [Consulta Dirigida por ID](../concepts/consulta-dirigida-por-id.md)
