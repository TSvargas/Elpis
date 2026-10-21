---
id: testar-authority
version: v4
agents: [ontologista]
requires_tasks: []
kb_domains: [ontologia]
effect: read
integrations: []
argument-hint: "[Action ou escopo, e quem quer executá-la]"
---

# Testar authority

Aplica o Authority Gate (PG-GA-03-05) a uma Action ou escopo, preenche o cartão
de Authority Contract e diz se a authority é suficiente ou se há só permission
técnica.

Origem: PG-GA-03-05, DC-GA-054 a 057, MAP-GA-03-D, MC-03-002, MC-03-008,
F-GA-03-09 a 11 e o handoff de credential ceiling para a DR-05, em
`~/Palantir/conversao/dr-03.md`; credential ceiling em F-GA-05-17 e
DC-GA-098, em `~/Palantir/conversao/dr-05.md`.

Linguagem: authority é TRADUZIDO (Authority Stack); Permission, Policy, Object
e Property são CANDIDATO; agent é NÃO TRADUZIDO e não é o agente da Elpis.
"Authority Contract" é contract técnico.

## Entradas

| Entrada                                    | Origem           | Obrigatória |
| ------------------------------------------ | ---------------- | ----------- |
| A Action ou o escopo                       | Nobel ou agente  | sim         |
| Quem quer executar: humano, serviço, agent | Nobel ou agente  | sim         |
| Credencial técnica envolvida, por nome     | Nobel            | não         |
| Quem legitima a regra na instituição       | Nobel ou cliente | não         |

## Pré-condições

- `kb/engenharia/ontologia/concepts/authority.md` lido nesta sessão.
- Cartão `artefatos/templates/ontologia/authority-contract.md` aberto.
- Credencial só pelo nome da variável; nunca leia, peça ou valide o valor.

## Execução

Responda às sete perguntas do gate, com a evidência de cada resposta:

1. Quem legitima significado e regra?
2. Quem pode READ?
3. Quem pode PROPOSE?
4. Quem pode EXECUTE?
5. Quem deve APPROVE?
6. Em que scope e estado?
7. Que risco permite delegar a agent ou sistema?

Permission técnica sem as respostas 1 e 4 a 7 **não é authority suficiente**
(regra do gate). Contexto da fonte: authority é legitimidade + principal +
right + scope + condições (DC-GA-054); rights v0 `READ · PROPOSE · EXECUTE ·
APPROVE · ADMIN` (DC-GA-055); delegação pelo risk tier (DC-GA-056); agent não
ganha authority por ter tools (DC-GA-057).

Credential ceiling: verifique se o scope da credencial técnica é menor ou igual
à authority concedida. A DR-03 preservou a constraint e encaminhou o teste; a
DR-05 a fixou como decisão: scope da credencial técnica usada por
Umbrella/automation ≤ scope efetivamente delegado no Authority Contract
(DC-GA-098). Enforcement além do contract lógico é handoff da DR-13; registre
o resultado como evidência, sem tratá-lo como validação prática do
enforcement.

Regras locais, não da fonte, com três resultados separados:

- **Envelope:** SUFICIENTE quando as respostas 1 e 4 a 7 têm evidência;
  INSUFICIENTE quando falta alguma. Posse de chave ou permission técnica não
  preenche resposta alguma. SUFICIENTE não concede authority a ninguém.
- **Ceiling:** DENTRO quando há evidência de que o scope da credencial é menor
  ou igual à authority concedida; VIOLADO quando há evidência de que é maior;
  PENDENTE sem evidência. Vale para todo uso da credencial, inclusive READ:
  consulta com credencial administrativa acima da delegação do escopo avaliado
  é VIOLADO. A regra é a comparação dos scopes.
- **Integração externa:** o ceiling da credencial também fica no registro de
  integrações (`artefatos/contracts/INTEGRATION_CONTRACTS.yaml`), e o
  validador recusa task que declare integração com ceiling VIOLADO (decisão do
  Nobel em 21-10-2026).
- **Execução**, nesta ordem de precedência: BLOQUEADA com envelope
  INSUFICIENTE ou ceiling VIOLADO, mesmo que o outro resultado seja PENDENTE;
  PENDENTE só com envelope SUFICIENTE e ceiling PENDENTE; SEM BLOQUEIO DO
  ENVELOPE só com envelope SUFICIENTE e ceiling DENTRO. Mesmo assim, a
  execução segue o tier do Action Contract e quem aprova por ele.
- **Alcance do bloqueio:** vale para a Action ou o escopo avaliado por este
  gate. Escrita de engenharia da Elpis (Natureza `escrita de engenharia` no
  Action Contract da task) não é Ontology Action e segue a governança própria:
  Git, diff, validador e ratificação compensam o ceiling VIOLADO declarado no
  envelope do agente, sem torná-lo DENTRO.

## Critérios de aceite

- [ ] As sete perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] Os rights estão por principal, com os cinco do vocabulário v0.
- [ ] Os três resultados estão dados: envelope, ceiling e execução.
- [ ] Ceiling VIOLADO nunca aparece com execução sem bloqueio.
- [ ] O cartão está preenchido.

## Saída

Na resposta, neste formato, seguido do cartão preenchido:

```text
Action ou escopo: ...
1 Legitimidade: ...
2–5 READ / PROPOSE / EXECUTE / APPROVE: ... (por principal)
6 Scope e estado: ...
7 Delegação por risco: ...
Envelope: SUFICIENTE | INSUFICIENTE — o que falta
Ceiling: DENTRO | VIOLADO | PENDENTE — evidência
Execução: BLOQUEADA | PENDENTE | SEM BLOQUEIO DO ENVELOPE
```

## Falhas conhecidas

| Falha                                    | Resposta                                |
| ---------------------------------------- | --------------------------------------- |
| "O agente tem a chave, então pode"       | Tool access não é authority (DC-GA-057) |
| Nem a permission técnica foi verificada  | Envelope INSUFICIENTE; diga o que falta |
| Legitimidade atribuída à Orison          | É da instituição dona do significado    |
| Credencial de admin para tarefa estreita | Ceiling VIOLADO: execução BLOQUEADA     |
| APPROVE e EXECUTE no mesmo principal     | Declare; o tier pode exigir separação   |
