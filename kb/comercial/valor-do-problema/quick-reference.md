# Valor do problema — referência rápida

> **Atualizado**: 25-11-2026
>
> **Fonte**: cartão 1A e decisões 1A e 2A do Nobel em 25-11-2026; MC-GC-07-02,
> MC-GC-07-05, DC-GC-07-005, F-GA-04-26 e DC-GA-089.

---

## Forma canônica

```text
valor de cada linha = volume × incidência × impacto   (fatores não negativos)
base = produto no provável · mínimo e máximo = produto dos extremos
sensibilidade = oscilação de cada fator, com os demais no provável
```

A maior oscilação é a primeira pergunta do follow-up e a primeira medição da
baseline. Tudo pontual imprime "sem faixa".

---

## Procedências e rótulos

A linha herda a **procedência** mais fraca dos seus fatores.

| Procedência (fraca → forte) | Rótulo da linha                        |
| --------------------------- | -------------------------------------- |
| `assumida`                  | HIPÓTESE                               |
| `referencia` (com fonte)    | HIPÓTESE                               |
| `declarada` (a conta disse) | ESTIMATIVA DECLARADA                   |
| `medida` (com janela)       | BASELINE MEDIDA ou MEDIÇÃO APÓS O LIVE |

- Anualização e benefício são sempre PROJEÇÃO.
- Antes do contrato e do caixa, o máximo é `declarada` (DC-GC-07-005).
- Número sugerido pela Orison e só confirmado mantém a procedência de origem.
- Nenhum rótulo é outcome.

---

## Classes

| Classe  | O que é                     | Regra                 |
| ------- | --------------------------- | --------------------- |
| `perda` | perda corrente e recorrente | é o valor do problema |
| `horas` | horas valoradas             | não é caixa           |

As classes não se somam entre si. Subtotal por classe supõe cadeias sem custo em
comum. A parte evitável só aparece como benefício, com `reducao`.

## Momentos

| Momento             | Comando                    | Permite alegar                      |
| ------------------- | -------------------------- | ----------------------------------- |
| Pré-reunião         | `hipoteses`                | Hipóteses e perguntas, sem reais    |
| Pós-reunião         | `esqueleto` e `calcular`   | ESTIMATIVA DECLARADA ou HIPÓTESE    |
| Proposta e contrato | bloco do `calcular`        | Métrica relativa à baseline         |
| Checkpoint          | `calcular` e `reconciliar` | BASELINE MEDIDA e calibração        |
| Resultado           | `reconciliar`              | Variação, efeito da métrica, limiar |

---

## Comandos

```sh
python3 scripts/comercial/calcular-valor-problema.py hipoteses --cnae CODIGO [--cnae ...] [--area AREA] [--sintoma TEXTO] [--json]
python3 scripts/comercial/calcular-valor-problema.py esqueleto --cadeia ID [--cadeia ...] --conta NOME --momento {pos-reuniao|checkpoint|resultado} [--data AAAA-MM-DD]
python3 scripts/comercial/calcular-valor-problema.py calcular SNAPSHOT [--json]
python3 scripts/comercial/calcular-valor-problema.py reconciliar ANTES DEPOIS [--json]
```

O snapshot fica em `~/.local/share/orison/valor/`, 0600, fora do git. `calcular`
usa a definição congelada no snapshot e avisa quando difere do catálogo.

---

## Faça

- Peça faixa, com procedência e fonte sem trecho da transcrição.
- Cite base e faixa juntas, com rótulo e data.
- Passe valor em peça externa pela `testar-peca`.
- Leia linhas SEM EVIDÊNCIA como lacunas.

## Não faça

- ❌ Apresentar HIPÓTESE como número da conta.
- ❌ Mostrar só o máximo.
- ❌ Usar a estimativa como baseline (F-GA-04-26) ou outcome (DC-GA-089).
- ❌ Somar classes.
- ❌ Definir preço, captura ou threshold com este cálculo.

Método em `concepts/cadeia-causal-de-valor.md`; catálogo em
`references/cadeias-causais.yaml`. Linguagem: outcome e operator são CANDIDATO
no Léxico; baseline e threshold são termos da fonte.
