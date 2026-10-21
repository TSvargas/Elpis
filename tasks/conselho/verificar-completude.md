---
id: verificar-completude
version: v1
subtopico: constituicao
agents: [revisor-de-doutrina]
requires_tasks: []
kb_domains: [constituicao]
effect: read
integrations: []
argument-hint: "[mecanismo, onde está descrito e escopo: desenho ou operação]"
---

# Verificar completude

Aplica o Completeness Check (PG-GA-00.1-03) a um mecanismo: localiza-o nas
quatro lentes e na cadeia do loop causal e lista o que falta para ele estar
completo.

Origem: PG-GA-00.1-03, MAP-GA-00.1-B, DC-GA-003, F-GA-00.1-07 (Authority),
F-GA-00.1-08 (Adoption) e F-GA-00.1-09 (Sustain), em
`~/Palantir/conversao/dr-00.1.md`.

## Entradas

| Entrada                                | Origem          | Obrigatória |
| -------------------------------------- | --------------- | ----------- |
| Mecanismo e onde está descrito         | Nobel ou agente | sim         |
| Escopo: desenho ou operação            | Nobel ou agente | sim         |
| Quem opera, aprova e mantém, se souber | Nobel ou agente | não         |

## Pré-condições

- `kb/conselho/constituicao/concepts/quatro-lentes.md`,
  `concepts/loop-causal.md` e a seção Linguagem do `index.md` lidos nesta
  sessão.
- Sem escopo declarado, pergunte. Desenho e operação dão vereditos diferentes.

## Execução

1. **Quatro lentes** (MAP-GA-00.1-B). Responda a cada uma com evidência:
   doutrina/seleção (por que este problema e esta instituição?);
   técnico-operacional (como a realidade vira representação, decisão e ação?);
   humano-organizacional (quem fornece access, meaning, authority, judgment e
   adoption?); econômico-institucional (que custo, retorno, risco, ownership e
   horizonte o sustentam?).
2. **Cadeia do loop**, quando aplicável: Representation → Logic/Proposal →
   Authority → Action → Mutation/Writeback → Reconciliation → State Change →
   Adoption → Outcome → Feedback → Sustain/Deepen/Learn. Para cada elo: presente
   (onde), não se aplica (por quê) ou ausente.
3. **Authority** à parte: quem legitima a execução e com que direito. Capacidade
   técnica de calcular ou propor não conta como legitimidade.

A fonte não define quando um elo é aplicável. Regra local: declare o critério de
cada "não se aplica"; na dúvida, trate o elo como aplicável e registre a dúvida.

No escopo de desenho, "presente" quer dizer previsto e descrito. No escopo de
operação, exige evidência de funcionamento; Adoption, Outcome e Sustain só com
uso real.

Linguagem: State, Adoption e Outcome são termos CANDIDATO no Léxico (termos do
Gate sem tradução Orison aprovada), usados aqui no sentido da fonte. Armadilhas
registradas no Léxico: adoption não é login, rollout nem licença ativa; outcome
não é claim do cliente; production não é adoption nem outcome.

## Critérios de aceite

- [ ] O escopo (desenho ou operação) está declarado.
- [ ] As quatro lentes têm resposta com evidência ou estão marcadas como lacuna.
- [ ] Todo elo da cadeia está classificado; "não se aplica" tem motivo.
- [ ] Authority está identificada ou marcada como lacuna, nunca presumida.
- [ ] Veredito: completo, ou incompleto com a lista de lacunas, no escopo
      declarado.

## Saída

Na resposta: o escopo, a tabela das lentes, a lista dos elos com classificação,
a linha de Authority e o veredito com as lacunas numeradas.

## Falhas conhecidas

| Falha                                     | Resposta                                    |
| ----------------------------------------- | ------------------------------------------- |
| "Funciona tecnicamente", sem mais nada    | Incompleto: só a lente técnica respondida   |
| Authority implícita no acesso do agente   | Lacuna: permissão não é autoridade          |
| Adoption confundida com estar em produção | Elo ausente até haver uso real na rotina    |
| Mecanismo interno, sem cliente envolvido  | Elos de cliente: "não se aplica" com motivo |
