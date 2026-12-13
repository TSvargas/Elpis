# Evidência e confiança

> **Propósito**: separar o que o artefato mostra, o que a análise deduz e o que
> ainda não se sabe.
>
> **Confiança**: 0.95
>
> **Fonte**: `references/evidence-workflows.md` da skill
> `reverse-engineer-anything` v42 (rea-agents 6.7.0); pacote real exportado e
> conferido em 13-12-2026
>
> **Validado em**: 13-12-2026

---

## Visão geral

Cada operação do REA devolve um registro de evidência com identidade própria. O
valor de um achado está em apontar para o registro certo e em dizer o limite
dele. Um relatório sem isso é opinião sobre um programa.

---

## O conceito

### Três campos decidem o peso

| Campo | Valores | Pergunta que responde |
| ----- | ------- | --------------------- |
| `confidence` | `observed`, `derived`, `inferred` | Foi visto, deduzido ou suposto? |
| `authority` | `shipped-artifact`, `controlled-replay`, `historical-reference`, `external-service`, `analyst-inference` | De onde vem? |
| `coverage` e `limitations` | `complete`, `partial`, `unknown` e texto | O que ficou fora? |

`shipped-artifact` prova o que está no arquivo. Só `controlled-replay` prova o que
aconteceu ao executar. Nenhum dos dois prova intenção.

### Identidade verificável

O `evidence_id` é `ev_` mais o SHA-256 do JSON canônico do registro, sem o próprio
`evidence_id` e sem `name` e `local_path` do `subject`. Por isso:

- mudar qualquer campo do registro quebra o ID;
- renomear ou mover o alvo não quebra;
- `scripts/engenharia/conferir-evidencia.py` refaz a conta sem depender do REA.

O ID garante integridade do registro. Não garante que a interpretação escrita no
relatório está certa, nem quem produziu o pacote.

### Incógnita é resultado

Pergunta sem resposta vira registro próprio, com a autoridade e o ambiente que a
resolveriam. Fechar uma incógnita como verificada exige evidência `observed`. Uma
lista vazia de incógnitas numa análise parcial é sinal de omissão.

---

## Referência rápida

| Afirmação | Evidência mínima |
| --------- | ---------------- |
| "O app contém o endpoint X" | `shipped-artifact` com a localização |
| "O app chama o endpoint X ao abrir" | `controlled-replay` do cenário de abertura |
| "A versão nova removeu Y" | Comparação com cobertura completa nos dois lados |
| "As duas versões se comportam igual" | Cenários iguais nas duas; vale só para eles |

---

## Errado vs correto

**Errado:** "O painel consulta `/api/estado` a cada atualização."

**Correto:** "O código do painel tem um `fetch` para `/api/estado` (`app.js:2054`,
`derived`, cobertura parcial). Em execução: não observado, incógnita aberta."

---

## Relacionados

- [Autorização do alvo](autorizacao-do-alvo.md)
- [Investigar funcionalidade](../patterns/investigar-funcionalidade.md)
