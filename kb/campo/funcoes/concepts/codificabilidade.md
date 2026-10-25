# Codificabilidade

> **Propósito**: a Codifiability Frontier A–E, que diz quanto de cada trabalho
> de campo pode ir para o sistema, e o princípio econômico da DR-05:
> codificar o suficientemente entendido, não remover humanos.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-05.md`, F-GA-05-14 a 16, DC-GA-095,
> DC-GA-096, DC-GA-107, MAP-GA-05-D e PG-GA-05-02 (Gate A, fechada em
> 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

O objetivo econômico não é remover humanos. É codificar sistematicamente o que
estiver suficientemente entendido, para que humanos se concentrem em
realidade, legitimidade, ambiguidade e judgment (executive adjudication).

Linguagem: evals é NÃO TRADUZIDO e não é Quality Gate; AI FDE é CANDIDATO e não
serve de prova de redução de staffing; outcome é CANDIDATO.

---

## O conceito

### Fronteira, não dicotomia

Codifiability tem fronteira: há trabalho altamente codificável, assistível,
contextual, authority-dependent e relational/tacit (F-GA-05-14). Productization
desloca trabalho humano: reduz horas em artifacts repetitivos e libera judgment
para problemas novos ou ambíguos; não há base para assumir redução automática de
headcount (F-GA-05-15). AI e agents (NÃO TRADUZIDO; não são os agentes da Elpis)
codificam um subset real do field work: build, debug, testing, documentation,
modeling assistance e inspection são compressíveis; institutional legitimacy não
(F-GA-05-16).

- **DC-GA-095 · Codifiability Frontier v0** (ADAPTAR · ADICIONAR): classificar
  trabalho como `CODIFIABLE · ASSISTIBLE · CONTEXTUAL · AUTHORITY-DEPENDENT ·
  RELATIONAL/TACIT`; automation depth segue a classe e a evidência.
- **DC-GA-096 · Maximizar codificação, não substituição humana** (ADAPTAR ·
  REFINAR): remover repetição onde semantics e contract são suficientemente
  estáveis; manter humanos onde contexto, legitimacy, judgment e relationship
  criam valor causal.
- **DC-GA-107 · Productization mede leverage, não headcount removal** (ADAPTAR
  · ADICIONAR): observar effort por artifact, T-build/debug, client autonomy e
  deployment capacity per human unit; staffing effect permanece empírico.

### MAP-GA-05-D · Codifiability Frontier (reproduzido da fonte)

```text
A · CODIFIABLE
boilerplate · scaffolding · transforms · tests · docs · routine debug
        ↓
B · ASSISTIBLE
architecture assistance · data diagnosis · integration triage · evals
        ↓
C · CONTEXTUAL
problem decomposition · Ontology design · exceptions · workflow design
        ↓
D · AUTHORITY-DEPENDENT
access · production approval · credentials · process rights · high-risk Action
        ↓
E · RELATIONAL / TACIT
trust · negotiation · conflict · tacit elicitation · accountability
```

Direção: empurrar A/B para o sistema; assistir C sem apagar context; D/E
permanecem human/institution-led salvo delegation legítima.

### PG-GA-05-02 · Codifiability Gate

Para uma atividade humana recorrente:

1. Inputs e outputs são observáveis?
2. Meaning/contract é suficientemente estável?
3. Success/failure pode ser testado?
4. Exige institutional authority ou relationship/tacit judgment?
5. Automatizar reduz custo sem apagar context/legitimacy?

Se 1–3 sim e 4 não → candidate A/B. Se 4 sim → manter human/institution-led e
usar tooling como assistência. Execução em
`tasks/campo/funcoes/avaliar-trabalho-humano.md`, depois do Human Work
Accumulation Test da DR-01 (PG-GA-01-04), com os resultados dos dois gates
separados (decisão do Nobel em 21-10-2026).

### Na Elpis

Leitura local, não da fonte: a regra "script primeiro" da
`artefatos/diretriz-de-criacao.md` (decisão do Nobel em 21-10-2026) é coerente
com a direção do MAP-GA-05-D: o que é classe A vai para script, o modelo
assiste B e C, e D/E ficam com quem tem a authority ou a relação. A regra não
adjudica nada da DR-05.

---

## Referência rápida

| Classe | Destino                                |
| ------ | -------------------------------------- |
| A      | sistema (script, template, teste)      |
| B      | sistema assistindo humano              |
| C      | humano assistido, sem apagar context   |
| D      | instituição, salvo delegation legítima |
| E      | humano, salvo delegation legítima      |

I/O/C/R da fonte, Codification: input repeated understood work; output
automation, tooling ou template; custo design + maintenance; retorno esperado
menor human effort e maior consistency.

Tensões e hipótese (CT-GA-029, CT-GA-030, HP-GA-028) e a lacuna GP-GA-032 em
[abertos-na-origem](../abertos-na-origem.md).

---

## Relacionados

- `kb/conselho/doutrina/concepts/software-e-trabalho-humano.md` — o Human Work
  Accumulation Test que vem antes
- [Cliente, humano e sistema](cliente-humano-sistema.md) — o que nunca vai
  para o sistema
- [Promoção seletiva](promocao-seletiva.md) — quando o codificado vira
  capability compartilhada
