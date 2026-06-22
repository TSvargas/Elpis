# Backlog Notion — Referência Rápida

> **Atualizado**: 2026-06-21 · **Versão**: v1 (semente rasa)

---

## A tabela de IDs (âncoras-semente)

| Página | ID | Departamento | Tipo |
|--------|----|--------------|------|
| DNA-Orison | `33e78d0d-0859-807e-96cc-c1049e935ffc` | Tático | Voz / posicionamento / metodologia |
| Tático | `32c78d0d-0859-80d1-a489-d07f1fcc5fd1` | Tático | Planejamento / Estratégia |
| Aquisição | `32c78d0d-0859-8099-8aab-fed2f049e7a0` | Aquisição | Geração / conversão de leads |
| Projetos | `32c78d0d-0859-804a-ac2a-f96d4410ccb0` | Projetos | Entrega / soluções |
| Controladoria | `32c78d0d-0859-8068-9209-d08027385bf8` | Controladoria | Contábil / Financeiro |
| Elpis | `36178d0d-0859-8089-957f-d75a0ad42c24` | connections | O OS agêntico |

---

## Decisões frequentes

| Situação | Decisão padrão | Exceção |
|----------|----------------|---------|
| Preciso consultar uma página listada | `notion-fetch` pelo ID acima | — |
| Página não está no mapa | Pedir o ID / escalar — não varrer | — |
| Achei um ID novo num workflow | Adicionar ao [mapa](patterns/mapa-de-ids.md) + atualizar `validated` | Crescimento event-driven |

---

## Não faça

- ❌ `notion-search` aberto para "descobrir" uma página — viola consulta dirigida
- ❌ Varrer o workspace para preencher o mapa — cresce event-driven + manual
- ❌ Copiar o conteúdo do Notion verbatim — destilar com fidelidade semântica
- ❌ Tratar a ausência de uma página como "não existe" — o mapa é raso por desenho (v1)

---

## Links rápidos

- [Mapa de IDs](patterns/mapa-de-ids.md) — a tabela completa e como expandir
- [Consulta dirigida por ID](concepts/consulta-dirigida-por-id.md) — a regra de não-varredura
