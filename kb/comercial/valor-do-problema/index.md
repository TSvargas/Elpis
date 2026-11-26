# Valor do problema

> **Propósito**: estimar o valor do problema de uma conta por cadeia causal, com
> faixa, procedência e sensibilidade, pela mesma fórmula da pesquisa pré-reunião
> ao resultado.
>
> **Fonte**: cartão 1A e decisões 1A e 2A do Nobel em 25-11-2026; pedidos do
> Nobel em 25-11-2026; KBs `venda` (DR-07) e `implantacao` (DR-04) e prior de
> mercado da Nova Orison. Canon na Ontology em código: pendente.
>
> **Validado em**: 25-11-2026

---

## O que cobre e o que não cobre

Cobre a cadeia causal da decisão ao dinheiro e às horas da equipe, as variáveis
com faixa e procedência, os rótulos, as classes de valor, os momentos do
percurso, a reconciliação com baseline e resultado e o catálogo de cadeias:

- **Horas:** segunda via da mesma incidência, nunca somada aos reais.
- **Setores e áreas:** mapa de cinco setores, com triagem por cadeia.
- **Relato da conta:** total declarado e cadeia revelada, com rótulo e aviso.

Não cobre:

- **Preço e captura:** ficam fora, com a DR-12, conversão futura.
- **Threshold:** fixado no checkpoint e registrado no First Loop Contract; o
  `limiar` do snapshot é cópia.
- **Validação de outcome:** é da `testar-outcome`, com a validação do cliente.

A saída é evidência, não critério novo de veto nem score.

---

## Entradas

| Entrada               | Origem                                | Usada em                 |
| --------------------- | ------------------------------------- | ------------------------ |
| CNAE, área ou sintoma | cadastro, pesquisa, relato da conta   | `hipoteses`              |
| Cadeia do catálogo    | `references/cadeias-causais.yaml`     | `esqueleto`              |
| Snapshot preenchido   | condutor, em `~/.local/share/orison/` | `calcular` e reconciliar |
| Variáveis medidas     | conta, depois do acesso, com a janela | checkpoint e resultado   |

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                              | O que cobre                                    |
| ------------------------------------ | ---------------------------------------------- |
| `concepts/cadeia-causal-de-valor.md` | O método: cadeia, procedência, rótulo, limites |

### Padrões

Nenhum antes do primeiro uso: pattern é receita validada.

### Referências

| Arquivo                           | O que cobre                                     |
| --------------------------------- | ----------------------------------------------- |
| `quick-reference.md`              | Forma canônica, rótulos, comandos e derivação   |
| `references/cadeias-causais.yaml` | Catálogo de setores e cadeias, lido pelo script |

---

## Script e catálogo

- **Script:** `scripts/comercial/calcular-valor-problema.py`, somente leitura,
  com os subcomandos `hipoteses`, `esqueleto`, `calcular` e `reconciliar`. Quem
  roda é o condutor.
- **Catálogo:** `references/cadeias-causais.yaml`, com mapa de setores e áreas,
  origem e confiança por setor e por cadeia; `--catalogo` troca o arquivo.

---

## Consumidores

| Task                                                          | Uso                                    |
| ------------------------------------------------------------- | -------------------------------------- |
| `tasks/comercial/valor-do-problema/estimar-valor-problema.md` | Pré-reunião e pós-reunião              |
| `tasks/comercial/outbound/pesquisar-conta-pre-reuniao.md`     | Hipóteses e perguntas, sem reais       |
| `tasks/comercial/venda/avaliar-problema-conta.md`             | Evidência de Problem Fit e viabilidade |
| `tasks/comercial/venda/testar-pre-venda.md`                   | Evidência da consequência econômica    |
| `tasks/comercial/venda/testar-fechamento.md`                  | Critério de sucesso e proposta         |
| `tasks/comercial/venda/testar-viabilidade.md`                 | Baseline medida e calibração           |
| `tasks/campo/implantacao/testar-outcome.md`                   | Efeito da métrica no resultado         |

---

## Ordem de carregamento

| Nível             | Arquivos                             | Quando usar                     |
| ----------------- | ------------------------------------ | ------------------------------- |
| **Básico**        | `quick-reference.md`                 | Primeira consulta e comandos    |
| **Intermediário** | `concepts/cadeia-causal-de-valor.md` | Antes de estimar ou reconciliar |
| **Avançado**      | `references/cadeias-causais.yaml`    | Ao escolher cadeias e perguntar |

---

## Uso por agente

| Agente                | Arquivos primários          | Quando carrega                      |
| --------------------- | --------------------------- | ----------------------------------- |
| `revisor-comercial`   | quick-reference e o concept | Ao conferir a estimativa e os gates |
| `operador-outbound`   | quick-reference, pela task  | Na pesquisa pré-reunião             |
| `revisor-implantacao` | quick-reference, pela task  | Na `testar-outcome`                 |

---

## Dependências externas

- `kb/comercial/venda/` — descoberta consultiva, closing e checkpoint de
  viabilidade (DR-07).
- `kb/campo/implantacao/` — baseline, threshold e Outcome Gate (DR-04).
- `kb/conselho/doutrina/` — a Selection Function (MAP-GA-01-B).
- `~/Palantir/orison/comercial/market-prior.md` — prior de mercado da Nova
  Orison.

Linguagem: outcome e operator são CANDIDATO no Léxico; baseline e threshold são
termos da fonte.
