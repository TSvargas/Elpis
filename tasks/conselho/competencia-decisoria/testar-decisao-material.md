---
id: testar-decisao-material
version: v1
agents: [revisor-doutrina]
requires_tasks: []
kb_domains: [competencia-decisoria, ontologia]
effect: read
integrations: []
argument-hint: "[decisão material: objeto, risco, quem propõe e em que domínio]"
---

# Testar decisão material

Aplica o Material Decision Gate (PG-GC-10-01) a uma decisão material e diz de
quem é a competência, quem executa, quem verifica, como se registra e o que
acontece na ausência do owner, preenchendo o cartão de decisão material como
desenho. Avalia o desenho; não nomeia owner, não concede direito e não aprova a
decisão (DC-GC-10-020).

Origem: PG-GC-10-01, MAP-GC-10-A, DC-GC-10-001, DC-GC-10-002, DC-GC-10-006,
DC-GC-10-017, DC-GC-10-019, F-GC-10-05, F-GC-10-06, F-GC-10-07, F-GC-10-08 e
F-GC-10-12, em `~/Palantir/conversao/dr-10.md`.

Linguagem: outcome, adoption e Audit são CANDIDATO no Léxico; authority é
TRADUZIDO.

## Entradas

| Entrada                                         | Origem           | Obrigatória |
| ----------------------------------------------- | ---------------- | ----------- |
| A decisão: objeto, problema e consequência      | Nobel ou agente  | sim         |
| Contrato, Authority Contract ou critério vigente | deployment, conta | não         |
| Risk tier da Action envolvida                   | `testar-action-contract` | não  |

## Pré-condições

- `kb/conselho/competencia-decisoria/concepts/competencia-e-execucao.md` e o
  cartão `artefatos/templates/competencia-decisoria/decisao-material.md` lidos
  nesta sessão.
- Decisão que envolve Action: o tier vem do Action Contract; esta task não o
  recalcula. Sem tier, a pergunta 3 fica NÃO DEFINIDO.

## Execução

Responda às sete perguntas do PG-GC-10-01, com a evidência de cada uma:

1. É decisão da Orison, do cliente ou de terceiro?
2. Existe owner legítimo e executor designado sem confundir funções?
3. Qual contrato, critério ou versão, direito de decisão e risk tier?
4. Precisa de verificação independente? Quem, segundo a competência real?
5. Qual output, audit e rationale? Como registrar exceção ou recusa?
6. O owner está disponível? Há fallback válido?
7. Qual o custo de execução e de SUSTAIN ao Founder?

Falha do gate: presumir aprovação pela Elpis ou pelo Founder no domínio do
cliente. Função, executor e authority são distintos (DC-GC-10-002 · CONVERTER ·
REFINAR); acesso ou escrita via Elpis não cria APPROVE, ADMIN nem autoridade do
cliente (DC-GC-10-019 · CONVERTER · MANTER). Verificação independente decorre de
risco e competência, não de toda alteração (DC-GC-10-006 · ADAPTAR · REFINAR,
F-GC-10-08). Decisão de aceitar ou recusar cliente se classifica sem preencher o
slot ADMISSIBILITY (DC-GC-10-017 · CONVERTER · MANTER).

Regras locais, não da fonte:

- Pergunta 1 com resposta "cliente": as perguntas 2 e 4 só registram quem o
  cliente indicou, com evidência; a Orison não preenche competência do cliente.
- Founder como executor e único aprovador de alteração que exige segregação é
  achado bloqueante na pergunta 4 (F-GC-10-07).
- Pergunta 6 consulta o modo de indisponibilidade, se a decisão envolver Action
  em loop live (`testar-indisponibilidade`); a falta é pendência, não
  reprovação.
- Pergunta 7: horas estimadas com a tarifa interna provisória da DR-07, marcada
  provisória até a DR-12.
- Exceção à doutrina vai à `tasks/conselho/doutrina/tratar-excecao.md`
  (DC-GC-10-015 · ADAPTAR · REFINAR); esta task só aponta.

## Critérios de aceite

- [ ] As sete perguntas respondidas com evidência ou marcadas SEM EVIDÊNCIA.
- [ ] Competência do cliente não aparece como da Orison nem da Elpis.
- [ ] Cada resposta diz se aplica regra vigente herdada, critério candidato ou
      pendência futura.
- [ ] Cartão proposto, sem owner nomeado por inferência.

## Saída

Na resposta, neste formato, seguido do cartão proposto:

```text
Decisão: ... · Objeto: ... · Consequência: ...
1 Domínio: ORISON | CLIENTE | TERCEIRO · evidência ...
2 Owner: ... · Executor: ... · funções confundidas: não | sim (quais)
3 Contrato/critério: ... · direito: ... · tier: ... | NÃO DEFINIDO
4 Verificação independente: EXIGIDA (quem, por quê) | NÃO EXIGIDA (por quê)
5 Output, audit, rationale: ... · exceção/recusa: ...
6 Owner disponível: ... · fallback: ... | PENDÊNCIA (DR-13)
7 Custo ao Founder: ... h (provisório) · SUSTAIN: ...
Regra vigente: ... · Candidato: ... · Pendência futura: ...
Veredito: PRONTA | AJUSTAR (perguntas) | NÃO PRESUMIR (competência do cliente ou terceiro sem evidência)
```

## Falhas conhecidas

| Falha                                     | Resposta                              |
| ----------------------------------------- | ------------------------------------- |
| "A Elpis tem acesso, então pode aprovar"  | Acesso não é right (DC-GC-10-019)     |
| Founder executa e aprova mudança de alto  | Verificador independente              |
| risco que exige segregação                | (DC-GC-10-006)                        |
| Dupla aprovação em toda alteração         | Não: só por risco e competência       |
| Owner do cliente presumido                | NÃO PRESUMIR; levar ao cliente        |
| Cartão tratado como registro oficial      | Desenho analítico (DC-GC-10-020 · CONVERTER · MANTER)      |
