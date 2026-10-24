# Lifecycle ownership · {artifact}

Cartão da DR-06 (PG-GA-06-02, PG-GA-06-06, DC-GA-123 a 125, MC-06-008,
MC-06-009, GP-GA-039, GP-GA-042). Preenchido pela fase 3 da
`tasks/engenharia/ciclo-de-vida/testar-promocao.md`, também na recusa e no
stop state. Um por decisão de lifecycle. A forma é local; testa a GP-GA-039 e
a GP-GA-042 sem encerrá-las.

## Decisão

- Artifact: {nome} · classificação: {cartão de classificação, entrada}
- Origem: {interna · campo} · trace PG-GA-05-06: {path · NÃO SE APLICA}
- Fase 2 (Domain Pattern): {NÃO SE APLICA · PASSA · NÃO PASSA · SEM
  EVIDÊNCIA · NÃO AVALIADA}
- Fase 3: {avaliada · NÃO AVALIADA, bloqueio na fase {n}}; seção não
  alcançada fica NÃO AVALIADA, sem resposta inventada
- Decisão proposta: {PRODUCTIZE/PROMOTE, escopo domain · shared universal |
  STOP STATE: local · packaged · domain-specific | SEM EVIDÊNCIA}
- Segundo contexto: {testado, tipo · plausível, não testado → Nobel}
- Owner aceitou por escrito: {papel · DD-MM-AAAA · NÃO}
- Aprovação do Nobel: {DD-MM-AAAA · PENDENTE}

## Lifecycle Ownership (PG-GA-06-02)

| Pergunta                     | Papel que assume | Evidência |
| ---------------------------- | ---------------- | --------- |
| Quem define o contract?      | {…}              | {…}       |
| Quem versiona?               | {…}              | {…}       |
| Quem corrige bugs?           | {…}              | {…}       |
| Quem mantém compatibility?   | {…}              | {…}       |
| Quem faz security hardening? | {…}              | {…}       |
| Quem suporta os deployments? | {…}              | {…}       |
| Quem migra?                  | {…}              | {…}       |
| Quem depreca?                | {…}              | {…}       |
| Quem paga o custo futuro?    | {…}              | {…}       |

Sem owner explícito → reuse ou package, não productization (regra do gate).
"A Elpis" ou "o sistema" não é owner (regra local).

## Contrafactual (PG-GA-06-06)

- Obrigações atuais (N cópias sob stewardship da Orison): {uma por linha:
  contexto, path, steward, divergência}
- Custo estimado do lifecycle consolidado: {contract, versioning,
  compatibility, support, security, migration, deprecation}
- Comparação: {a obrigação consolidada custa menos ou dá capability
  materialmente maior? Reduz a liability total? A diferença paga migration,
  compatibility, support e deprecation?}

A estimativa de custo (pergunta 5 do PG-GA-06-06) é obrigatória, em número
quando houver dado. O que falta até a DR-12 é o threshold de decisão, não a
estimativa. Centralizar nunca se compara a custo zero.

## Maintenance footprint (stop state)

- O que continua mantido: {artifact e cópias}
- Por quem e em quantas cópias: {…}
- Gatilho para reavaliar: {nova cópia, divergência, custo observado}

## Proveniência do cartão

- Fontes consultadas: {paths, registros}
- Preenchido por / em: {quem} · {DD-MM-AAAA}
- Dados fictícios: {NÃO · SIM, quais}
