---
id: testar-authority
version: v2
agents: [revisor-de-arquitetura]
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
`~/Palantir/conversao/dr-03.md`.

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
à authority concedida. É constraint preservada da DR-03 e teste encaminhado à
DR-05: registre o resultado como evidência, sem dar o teste por fechado.

Regras locais, não da fonte, com três resultados separados:

- **Envelope:** SUFICIENTE quando as respostas 1 e 4 a 7 têm evidência;
  INSUFICIENTE quando falta alguma. Posse de chave ou permission técnica não
  preenche resposta alguma. SUFICIENTE não concede authority a ninguém.
- **Ceiling:** DENTRO quando há evidência de que o scope da credencial é menor
  ou igual à authority concedida; VIOLADO quando há evidência de que é maior;
  PENDENTE sem evidência.
- **Execução:** BLOQUEADA com envelope INSUFICIENTE ou ceiling VIOLADO;
  PENDENTE com ceiling PENDENTE; SEM BLOQUEIO DO ENVELOPE só com envelope
  SUFICIENTE e ceiling DENTRO. Mesmo assim, a execução segue o tier do Action
  Contract e quem aprova por ele.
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
