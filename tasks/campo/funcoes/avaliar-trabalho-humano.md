---
id: avaliar-trabalho-humano
version: v2
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [doutrina, funcoes]
effect: read
integrations: []
argument-hint: "[atividade humana repetida num deployment ou na operação]"
---

# Avaliar trabalho humano

Aplica o Human Work Accumulation Test (PG-GA-01-04) e, nas partes candidatas, o
Codifiability Gate (PG-GA-05-02) a uma atividade humana: diz, parte por parte,
o que é trabalho humano legítimo que permanece, o que é candidate signal e em
que classe da Codifiability Frontier ele cai.

Origem: PG-GA-01-04, DC-GA-017, F-GA-01-09 e MAP-GA-01-D, em
`~/Palantir/conversao/dr-01.md`; PG-GA-05-02, DC-GA-095, DC-GA-096,
MAP-GA-05-D e F-GA-05-14 a 16, em `~/Palantir/conversao/dr-05.md`.

Linguagem: adoption é CANDIDATO no Léxico; evals é NÃO TRADUZIDO e não é
Quality Gate; AI FDE é CANDIDATO e não prova redução de staffing.

## Entradas

| Entrada                                     | Origem          | Obrigatória |
| ------------------------------------------- | --------------- | ----------- |
| Atividade humana e onde ela acontece        | Nobel ou agente | sim         |
| Quantas vezes se repetiu e com que variação | registros       | não         |

## Pré-condições

- `kb/conselho/doutrina/concepts/software-e-trabalho-humano.md` e
  `kb/campo/funcoes/concepts/codificabilidade.md` lidos nesta sessão.
- Material de cliente fica onde está e não vai a Worker restrito (agy).

## Execução

Decomponha a atividade e avalie cada parte nomeada. A mesma atividade pode ter
uma parte que permanece humana (a aprovação, por exemplo) e outra candidata (a
preparação). Os dois gates rodam juntos por decisão do Nobel em 21-10-2026 e
entregam resultados separados.

### 1. Human Work Accumulation Test (PG-GA-01-04)

1. Esta atividade humana resolve access, meaning, authority, trust, judgment ou
   adoption?
2. Há parte repetível ou invariante?
3. Essa parte pode ser formalizada sem perder legitimidade ou contexto?
4. Se sim, vira candidate signal para as DR-05/06; se não, permanece trabalho
   humano local legítimo.

O objetivo não é zero humanos, e repetição sozinha não promove nada.

### 2. Codifiability Gate (PG-GA-05-02)

Só nas partes com CANDIDATE SIGNAL no teste anterior:

1. Inputs e outputs são observáveis?
2. Meaning/contract é suficientemente estável?
3. Success/failure pode ser testado?
4. Exige institutional authority ou relationship/tacit judgment?
5. Automatizar reduz custo sem apagar context/legitimacy?

Se 1–3 sim e 4 não → candidate A/B. Se 4 sim → manter human/institution-led e
usar tooling como assistência (regra do gate). Classifique a parte na
Codifiability Frontier (DC-GA-095): A CODIFIABLE, B ASSISTIBLE, C CONTEXTUAL,
D AUTHORITY-DEPENDENT, E RELATIONAL/TACIT. Direção: empurrar A/B para o
sistema; assistir C sem apagar context; D/E permanecem human/institution-led
salvo delegation legítima (MAP-GA-05-D).

Regras locais, não da fonte:

- Por parte, quatro resultados separados: o do PG-GA-01-04, o do PG-GA-05-02,
  a classe e o encaminhamento. Os nomes dos resultados são locais.
- Sem evidência para o Codifiability Gate, o resultado do primeiro teste se
  mantém e o segundo fica SEM EVIDÊNCIA.
- Candidate A/B é candidata, não aprovação de automação. Na Elpis, a parte A
  segue a regra "script primeiro" da diretriz de criação, depois do primeiro
  passo à mão conferido.
- A pergunta 5 (custo) não muda a classe técnica, mas governa o
  encaminhamento: resposta negativa ou sem evidência não sustenta
  implementação, e a parte fica "retida: custo não demonstrado".
- Classe C tem encaminhamento próprio: assistência contextual, sem apagar o
  context. Sem evidência para classificar, a classe é NÃO DETERMINADA; não
  force uma classe para completar a saída.
- D ou E com delegação: diga quem delegou, em que função e com que evidência;
  sem isso, a parte permanece human/institution-led.
- Nenhuma parte de authority ou meaning do cliente vai para o sistema sem dizer
  como a legitimidade se preserva.

## Critérios de aceite

- [ ] Cada parte nomeada tem o resultado do PG-GA-01-04: CANDIDATE SIGNAL,
      PERMANECE HUMANO ou SEM EVIDÊNCIA, com o motivo.
- [ ] Cada parte candidata tem o resultado do PG-GA-05-02 (CANDIDATE A/B,
      HUMAN/INSTITUTION-LED COM ASSISTÊNCIA ou SEM EVIDÊNCIA) e a classe A–E
      ou NÃO DETERMINADA.
- [ ] Nenhuma parte D/E foi para o sistema sem delegação legítima registrada.

## Saída

Na resposta, neste formato:

```text
Atividade: ...
Parte: {nome da parte}   (uma por parte)
  PG-GA-01-04
    1 Resolve: access | meaning | authority | trust | judgment | adoption | nenhum
    2 Parte repetível: ...
    3 Formalizável sem perder legitimidade: sim | não — por quê
    Resultado: CANDIDATE SIGNAL | PERMANECE HUMANO | SEM EVIDÊNCIA
  PG-GA-05-02 (só se CANDIDATE SIGNAL)
    1 Observável: ... · 2 Estável: ... · 3 Testável: ...
    4 Exige authority ou relação: ... · 5 Reduz custo sem apagar context: ...
    Resultado: CANDIDATE A/B | HUMAN/INSTITUTION-LED COM ASSISTÊNCIA | SEM EVIDÊNCIA
  Classe: A | B | C | D | E (delegação: quem, evidência) | NÃO DETERMINADA
  Encaminhamento: script ou tooling | assistência | assistência contextual (C) |
    permanece humano ou institucional | retida: custo não demonstrado
```

## Falhas conhecidas

| Falha                                  | Resposta                                   |
| -------------------------------------- | ------------------------------------------ |
| "Repetiu dez vezes, vamos automatizar" | Repetição não basta; avalie invariante     |
| Atividade é a aprovação do cliente     | Authority do cliente permanece humana      |
| Parte invariante clara e sem contexto  | CANDIDATE SIGNAL; promoção é outra decisão |
| Classe A tomada como aprovação         | É candidata; script depois do passo à mão  |
| "Automatizar reduz headcount"          | DC-GA-107: mede leverage, não headcount    |
