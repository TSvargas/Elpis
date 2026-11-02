---
id: testar-indisponibilidade
version: v1
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [competencia-decisoria, implantacao, ontologia]
effect: read
integrations: []
argument-hint: "[loop antes do go-live e as Actions que ele executa]"
---

# Testar indisponibilidade do Founder

Aplica o Founder Unavailability Gate (PG-GC-10-03) a um loop antes do go-live:
diz, por Action, se o efeito pode esperar, continua dentro de delegação já
válida ou exige escalar, quem recebe incident se o Founder não responde e se
houve tabletop. Avalia o desenho de continuidade; não cria campo no Action
Contract nem promete cobertura (DC-GC-10-020 · CONVERTER · MANTER).

Origem: PG-GC-10-03, MAP-GC-10-C, DC-GC-10-009, DC-GC-10-010, DC-GC-10-012,
DC-GC-10-016 e F-GC-10-09, em `~/Palantir/conversao/dr-10.md`.

Linguagem: outcome é CANDIDATO no Léxico; Action é TRADUZIDO.

## Entradas

| Entrada                                         | Origem     | Obrigatória |
| ----------------------------------------------- | ---------- | ----------- |
| First Loop Contract e as Actions do loop        | deployment | sim         |
| Action Contracts e delegações vigentes          | deployment | sim         |
| Contingência: pessoa ou processo, custo, limite | Nobel      | não         |

## Pré-condições

- `kb/conselho/competencia-decisoria/concepts/indisponibilidade.md` lido
  nesta sessão.
- Roda antes do go-live, ao lado do `testar-prontidao-live`; os dois gates
  entregam resultados separados.

## Execução

Responda às seis perguntas do PG-GC-10-03, com a evidência de cada uma:

1. Quais loops de SUSTAIN exigem continuidade e quais podem esperar?
2. O modo `pause | continue_within_delegation | escalate` está definido por
   Action no contrato?
3. O modo de continuação é autorizado e protegido por credencial com scope
   adequado?
4. Quem recebe incident e faz a triagem se o Founder não responde?
5. Qual o custo, o limite e o tempo do fallback, e o que ocorre nas exceções?
6. Houve tabletop antes do go-live? Não afirmar resiliência sem teste.

Falha do gate: prometer SUSTAIN ou 24x7 que a Orison não consiga sustentar. Na
ausência do Founder, nenhuma nova autorização é presumida; a execução existente
segue só conforme compromisso e delegação; incident ou mismatch levam a
registro, contenção e fallback autorizado (MAP-GC-10-C). Pausa universal está
descartada (DC-GC-10-010 · DESCARTAR · N/A).

Regras locais, não da fonte:

- Pergunta 2: `unavailability_mode` é campo candidato (DC-GC-10-009 · ADAPTAR ·
  ADICIONAR, candidato, DR-13). O Action Contract atual não o tem; a resposta
  registra o modo pretendido por Action como desenho e marca PENDÊNCIA DR-13,
  sem reprovar o contrato.
- Pergunta 3 usa o credential ceiling da DC-GA-098: continuação com credencial
  acima do scope da Action é achado bloqueante.
- Pergunta 4: "a Elpis avisa" não é triagem; triagem é pessoa ou processo
  nomeado (DC-GC-10-016 · ADAPTAR · ADICIONAR, candidato). Sem ninguém, a
  resposta é SEM CONTINGÊNCIA, e as Actions de alta criticidade não podem ficar
  em `continue_within_delegation`.
- Pergunta 5: horas com a tarifa interna provisória da DR-07, até a DR-12.
- Pergunta 6 sem tabletop: o veredito não passa de AJUSTAR.

## Critérios de aceite

- [ ] Cada Action do loop tem modo pretendido ou está marcada sem modo.
- [ ] Nenhuma autorização presumida para a ausência.
- [ ] Nenhuma promessa de 24x7 sem capacidade e teste.
- [ ] Cada resposta diz se aplica regra vigente herdada, critério candidato ou
      pendência futura.

## Saída

Na resposta, neste formato:

```text
Loop: ... · go-live previsto: ...
1 Continuidade: exigem ... · podem esperar ...
2 Modo por Action (CANDIDATO, DR-13): Action ... → pause | continue | escalate
3 Credencial no scope: sim | não (Action, excesso)
4 Incident e triagem: quem | SEM CONTINGÊNCIA
5 Fallback: custo ... h (provisório) · limite ... · tempo ... · exceções ...
6 Tabletop: feito em ... (resultado) | NÃO FEITO
Regra vigente: ... · Candidato: ... · Pendência futura: ...
Veredito: CONTINUIDADE DESENHADA | AJUSTAR (perguntas) | NÃO SUSTENTÁVEL (o que a Orison prometeria sem poder cumprir)
```

## Falhas conhecidas

| Falha                                    | Resposta                              |
| ---------------------------------------- | ------------------------------------- |
| "Se eu sumir, pausa tudo"                | Pausa universal descartada            |
| A Elpis decide no lugar do Founder       | Nenhuma autorização presumida         |
| "Temos 24x7" sem pessoa nem teste        | NÃO SUSTENTÁVEL                       |
| Campo `unavailability_mode` exigido agora | Candidato da DR-13; pendência        |
