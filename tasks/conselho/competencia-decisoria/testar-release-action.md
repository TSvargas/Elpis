---
id: testar-release-action
version: v1
agents: [ontologista]
requires_tasks: []
kb_domains: [competencia-decisoria, ontologia, ciclo-de-vida]
effect: read
integrations: []
argument-hint: "[mudança proposta: artifact, Actions que toca e ambiente do cliente]"
---

# Testar release × Action

Aplica o Release vs Action Gate (PG-GC-10-02) a uma mudança: diz se é release
de artifact ou execução de Action, quais Actions o release afeta, quem decide
"pronto" e quem legitima a entrada, e se há teste, rollback e verificador
quando exigido. Avalia o desenho da mudança; não autoriza deploy nem writeback
(DC-GC-10-020 · CONVERTER · MANTER).

Origem: PG-GC-10-02, MAP-GC-10-B, DC-GC-10-003, DC-GC-10-004, DC-GC-10-005 e
F-GC-10-04, em `~/Palantir/conversao/dr-10.md`; DC-GA-056, em
`~/Palantir/conversao/dr-03.md`.

Linguagem: write-back e Audit são CANDIDATO no Léxico; Action e authority são
TRADUZIDO.

## Entradas

| Entrada                                          | Origem          | Obrigatória |
| ------------------------------------------------ | --------------- | ----------- |
| A mudança: artifact, versão e o que muda         | Nobel ou agente | sim         |
| Action Contracts das Actions tocadas, com o tier | deployment      | não         |
| Ambiente e direitos do cliente envolvidos        | deployment      | não         |

## Pré-condições

- `kb/conselho/competencia-decisoria/concepts/release-e-action.md` e
  `kb/engenharia/ontologia/concepts/function-e-action.md` lidos nesta sessão.
- O tier de cada Action vem do Action Contract (`testar-action-contract`); esta
  task não o recalcula.

## Execução

Responda às seis perguntas do PG-GC-10-02, com a evidência de cada uma:

1. É mudança em artifact ou execução de Action?
2. Em caso de release, quais Actions, semantics e bindings são efetivamente
   afetados?
3. Qual o maior tier materialmente relevante das Actions atingidas? (critério
   candidato)
4. Quem decide "pronto" e quem legitima a janela e a entrada?
5. Há testes, rollback ou reconciliation e verificador independente quando
   exigido?
6. Há risco de divergência de versão e suporte pago ou contratado?

Falha do gate: usar um simples deploy como autorização de writeback do cliente.
Execução de Action segue a DC-GA-056 sem mudança (DC-GC-10-003 · CONVERTER ·
MANTER): baixo risco delegado + audit; médio, proposta e aprovação humana; alto,
decisão e execução humanas, ressalvada delegação futura explícita. A Orison
decide "pronto"; o cliente decide a ativação quando o ambiente ou os direitos
dele exigem (DC-GC-10-004 · CONVERTER · ADICIONAR).

Regras locais, não da fonte:

- Pergunta 3 é critério candidato (DC-GC-10-005 · ADAPTAR · ADICIONAR,
  candidato, especificação na DR-13): a resposta informa o maior tier e marca
  CANDIDATO; não reprova a mudança por falta dele, e não se atribui tier a
  artifact que não altera Action.
- Pergunta 1 com resposta "execução de Action": o caso vai à
  `testar-action-contract` e à `testar-authority`; esta task responde só 1 e 4.
- Pergunta 4: mudança que não toca ambiente nem direitos do cliente não
  depende da aprovação dele (MAP-B × DC-GC-10-004, observação da conversão).
- Pergunta 5: verificador independente só quando risco, Authority Contract ou
  controle de mudança exigirem (DC-GC-10-006 · ADAPTAR · REFINAR); Founder
  executor e aprovador em mudança que exige segregação é achado bloqueante.
- Pergunta 6 abre a `testar-divergencia-versoes` quando o cliente puder
  congelar a versão.

## Critérios de aceite

- [ ] As seis perguntas respondidas com evidência ou marcadas SEM EVIDÊNCIA.
- [ ] Nenhum deploy aparece como autorização de writeback.
- [ ] O tier herdado vem marcado CANDIDATO; nenhum tier recalculado.
- [ ] Cada resposta diz se aplica regra vigente herdada, critério candidato ou
      pendência futura.

## Saída

Na resposta, neste formato:

```text
Mudança: ... · versão: ...
1 Natureza: RELEASE | EXECUÇÃO DE ACTION
2 Actions/semantics/bindings afetados: ... | NENHUM
3 Maior tier afetado (CANDIDATO, DR-13): ... | N/A
4 "Pronto": Orison (quem) · entrada: cliente (quem) | NÃO DEPENDE (por quê)
5 Testes: ... · rollback/reconciliation: ... · verificador: ... | NÃO EXIGIDO
6 Divergência de versão: não | sim → testar-divergencia-versoes
Regra vigente: ... · Candidato: ... · Pendência futura: ...
Veredito: SEGUE COMO RELEASE | AJUSTAR (perguntas) | É ACTION (vai ao ontologista)
```

## Falhas conhecidas

| Falha                                    | Resposta                              |
| ---------------------------------------- | ------------------------------------- |
| "Subiu em produção, pode escrever"       | Deploy não autoriza writeback         |
| Tier alto em todo artifact por cautela   | Não: só se altera Action              |
| Release interno esperando o cliente      | Só se tocar ambiente ou direitos dele |
| Duas aprovações em toda mudança          | Não: só por risco e competência       |
