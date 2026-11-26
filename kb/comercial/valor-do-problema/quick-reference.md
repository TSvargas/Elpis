# Valor do problema — referência rápida

> **Atualizado**: 25-11-2026
>
> **Fonte**: cartão 1A, decisões 1A e 2A e pedido do Nobel de 25-11-2026;
> MC-GC-07-02, MC-GC-07-05, DC-GC-07-005, F-GA-04-26 e DC-GA-089.

---

## Forma canônica

```text
valor de cada linha = volume × incidência × impacto   (fatores não negativos)
base = produto no provável · mínimo e máximo = produto dos extremos
sensibilidade = oscilação de cada fator, com os demais no provável
```

Tudo pontual imprime "sem faixa".

---

## Procedências e rótulos

A linha herda a **procedência** mais fraca dos seus fatores.

| Procedência (fraca → forte) | Rótulo da linha                        |
| --------------------------- | -------------------------------------- |
| `assumida`                  | HIPÓTESE                               |
| `referencia` (com fonte)    | HIPÓTESE                               |
| `declarada` (a conta disse) | ESTIMATIVA DECLARADA                   |
| `medida` (com janela)       | BASELINE MEDIDA ou MEDIÇÃO APÓS O LIVE |

Anualização e benefício são sempre PROJEÇÃO. Nenhum rótulo é outcome.

---

## Comandos

```sh
python3 scripts/comercial/calcular-valor-problema.py hipoteses --cnae CODIGO [--cnae ...] [--area AREA] [--sintoma TEXTO] [--todas] [--json]
python3 scripts/comercial/calcular-valor-problema.py esqueleto --cadeia ID [--cadeia ...] --conta NOME --momento {pos-reuniao|checkpoint|resultado} [--data AAAA-MM-DD]
python3 scripts/comercial/calcular-valor-problema.py calcular SNAPSHOT [--json]
python3 scripts/comercial/calcular-valor-problema.py reconciliar ANTES DEPOIS [--json]
```

`hipoteses` mostra a triagem de cada cadeia e as perguntas da primeira de cada
área. `--area` e `--sintoma` detalham as cadeias exibidas. `--todas` mostra
todas inteiras, sem o limite do roteiro. O CNAE principal vai primeiro. O
snapshot fica em `~/.local/share/orison/valor/`, 0600, fora do git; `calcular`
usa a definição congelada e avisa quando difere do catálogo.

## Saída de horas

```text
{linha} [horas] por mês: base {h} h · mínimo {h} h · máximo {h} h
  Valoração em reais, não é caixa ({variavel}) por mês: base {r} · mínimo {r} · máximo {r}
  Valoração em reais: SEM EVIDÊNCIA (faltam: {variavel})
```

A valoração sai numa das duas formas. Projeção, rótulo e subtotal de horas ficam
separados dos reais. Na linha de horas, o custo por hora vai em `valoracao`,
fora dos fatores.

---

## Regras de derivação (pós-reunião)

Derive pelo mínimo e registre a derivação em comentário ao lado da variável.

| O que a conta disse     | No snapshot                                                  |
| ----------------------- | ------------------------------------------------------------ |
| Valor por semana        | × 52 ÷ 12 para o mês                                         |
| Só a faixa              | provável no ponto médio, com essa nota                       |
| "Mil e pouco"           | follow-up; o extremo fica no número dito                     |
| Contagem de eventos     | `contagem` na linha, com faixa ou valor, procedência e fonte |
| Total em reais ou horas | `declarado` na linha; fatores faltantes viram follow-up      |
| Falantes em conflito    | provável de quem observa de perto; o outro é extremo         |
| Instante da fala        | minuto = parte inteira dos segundos ÷ 60                     |
| Duas filas iguais       | ids diferentes, com `catalogo: {id da cadeia}`               |
| Hora extra paga         | linha `perda`: fatores das horas, fração e custo extra       |
| Problema da Orison      | `nomeado_por: orison` na cadeia                              |

---

## Faça e não faça

Peça faixa, cite base e faixa juntas, com rótulo e data, passe valor em peça
externa pela `testar-peca` e leia linha SEM EVIDÊNCIA como lacuna.

- ❌ Apresentar HIPÓTESE como número da conta.
- ❌ Mostrar só o máximo.
- ❌ Usar a estimativa como baseline (F-GA-04-26) ou outcome (DC-GA-089).
- ❌ Somar classes, nem reais com horas.
- ❌ Definir preço, captura ou threshold com este cálculo.

Método em `concepts/cadeia-causal-de-valor.md`; catálogo em
`references/cadeias-causais.yaml`. Linguagem: outcome e operator são CANDIDATO
no Léxico; baseline e threshold são termos da fonte.
