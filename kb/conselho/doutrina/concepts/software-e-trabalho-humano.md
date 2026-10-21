# Software e trabalho humano

> **Propósito**: o que o trabalho humano faz que o sistema não substitui, quando
> sua parte repetível deve virar código, e como o deployment gera aprendizado.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-01.md`, MAP-GA-01-D, DC-GA-017, DC-GA-018,
> MC-01-002 e PG-GA-01-04 (Gate A, fechada em 26-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

O objetivo não é zero humanos: é reduzir repetição sem destruir contexto
legítimo. Trabalho humano descobre contexto, valida meaning, constrói confiança,
exerce judgment e conduz adoption; o problema econômico é a repetição não
acumulada quando a parte invariável poderia ser codificada (F-GA-01-09).

Linguagem: adoption, outcome, reuse, product e lifecycle ownership são CANDIDATO
no Léxico; "capability" é NÃO TRADUZIDO e aparece só como texto da fonte.

---

## O conceito

### MAP-GA-01-D · Software × Humano (reproduzido da fonte)

```text
REALIDADE ESPECÍFICA
→ humano / cliente fornece contexto, meaning, authority, judgment
→ sistema formaliza e executa o que for codificável
→ outcome
→ learning
→ invariant recorrente?
   ├─ não → permanece específico
   └─ sim → candidato a reuse / productization
```

### Trabalho humano deve acumular quando possível

Trabalho humano continua legítimo em discovery, meaning, authority, trust,
judgment e adoption; sua parte repetível ou invariante deve ser candidata a
codificação ou reuse (DC-GA-017 · CONVERTER/REFINAR). O Human Work Accumulation
Test (PG-GA-01-04) pergunta se a atividade resolve access, meaning, authority,
trust, judgment ou adoption; se há parte repetível ou invariante; e se essa
parte pode ser formalizada sem perder legitimidade ou contexto. Se sim, vira
candidate signal para as DR-05/06; se não, permanece trabalho humano local
legítimo. Task: `tasks/campo/funcoes/avaliar-trabalho-humano.md`, que desde a
DR-05 aplica em seguida o Codifiability Gate (PG-GA-05-02) às partes
candidatas (`kb/campo/funcoes/concepts/codificabilidade.md`).

### Field learning é output do deployment

Todo deployment pode gerar outcome local e learning signal; promoção para
"shared capability" não é automática, e as DR-05/06 a governam (DC-GA-018 ·
CONVERTER/REFINAR). O Field-to-Product Loop entra: o deployment produz outcome
local e informação potencialmente reutilizável, separando specificity legítima
de invariante (MC-01-002 · CONVERTER/REFINAR).

Em 09-2026, Road Paving já tentava transformar particularidade repetida em
molde: a direção é correta, mas a promoção precisa ser seletiva e depender de
invariance + lifecycle ownership, não do número de repetições (F-GA-01-10).
Repetição sozinha não justifica promoção (CT-GA-005, adjudicação nas DR-05/06).
A formulação "Done-For-You = cliente não opera" pode ser absoluta demais diante
do residual humano e institucional (CT-GA-004, adjudicação na DR-05). A DR-05
trata os dois temas sem citar os IDs, que seguem abertos
(`kb/campo/funcoes/abertos-na-origem.md`).

I/O/C/R da fonte para Field→Product: input deployment learning; output candidate
invariant / "reusable capability"; custo abstração e manutenção futura; retorno
esperado menor repetição e maior leverage cross-client.

---

## Referência rápida

| Atividade humana                                    | Tratamento                     |
| --------------------------------------------------- | ------------------------------ |
| Parte que dá contexto, meaning, authority, judgment | Permanece humana               |
| Tem parte repetível e formalizável                  | Candidate signal para DR-05/06 |
| Formalizar perderia legitimidade                    | Permanece trabalho local       |
| Repetiu N vezes                                     | Ainda não é promoção           |

---

## Errado vs correto

**Errado:**

```text
Automatizar tudo que um humano faz no deployment, inclusive quem aprova.
```

**Correto:**

```text
Codificar a parte invariável; manter humanos onde dão contexto, meaning,
authority, judgment ou adoption.
```

---

## Relacionados

- [Teoria da empresa](teoria-da-empresa.md)
- [Expansão em dois eixos](expansao-em-dois-eixos.md)
