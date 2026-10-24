---
id: testar-nome
version: v3
agents: [revisor-arquitetura]
requires_tasks: []
kb_domains: [arquitetura, ciclo-de-vida]
effect: read
integrations: []
argument-hint: "[nome, onde ele já é usado e a função nova em que se quer usá-lo]"
---

# Testar nome e fronteira

Aplica o Naming/Boundary Gate (PG-GA-02-04) antes de reutilizar ou criar um
nome arquitetural e diz se o nome pode ser reutilizado, precisa de
qualificador, deve ser trocado ou deve esperar a fronteira estabilizar.

Origem: PG-GA-02-04, DC-GA-039, DC-GA-044, F-GA-02-15, F-GA-02-18, F-GA-02-20
e CT-GA-006, em `~/Palantir/conversao/dr-02.md`; F-GA-06-24, F-GA-06-25 e
GP-GA-044, em `~/Palantir/conversao/dr-06.md`.

Linguagem: Connections e workflow são TRADUZIDO com qualificador obrigatório.
Termo Palantir citado no pedido vale pelo estado no Léxico
(`~/Palantir/fontes/lexico/`).

## Entradas

| Entrada                                     | Origem          | Obrigatória |
| ------------------------------------------- | --------------- | ----------- |
| O nome                                      | Nobel ou agente | sim         |
| Onde o nome já é usado e com que função     | documentos      | sim         |
| A função em que se quer usá-lo, ou nascê-lo | Nobel ou agente | sim         |

## Pré-condições

- `kb/engenharia/arquitetura/concepts/nomes-e-fronteiras.md` lido nesta
  sessão.

## Execução

Compare o uso existente com o pretendido nas cinco perguntas do gate, com a
evidência de cada resposta:

1. A função é a mesma?
2. O contract é o mesmo?
3. O authority envelope é o mesmo?
4. O owner e o lifecycle são os mesmos?
5. O nome reduzirá ou aumentará a ambiguidade?

Se o nome não passar nas cinco, **qualificar ou renomear**: homonímia não
autoriza fusão (regra do gate). `Connections` e `workflow` já exigem qualificação
funcional durante o Gate (DC-GA-039, DC-GA-044). A DR-06 soma dois: "core" é
lexicalmente perigoso, e a Orison prefere Shared Mechanism, Shared Capability,
Domain Pattern, Customer Instantiation e External Binding (F-GA-06-24); o
Léxico aposenta "core" como vocabulário Orison. "Product" é sobrecarregado
(offering, stage, shared capability ou commercial package) e cada uso pede
qualificação (F-GA-06-25, GP-GA-044).

Regras locais, não da fonte:

- Leitura do gate: REUTILIZAR exige sim nas perguntas 1 a 4 e "reduz" na 5.
  Qualquer outro resultado leva a QUALIFICAR ou RENOMEAR.
- QUALIFICAR quando as funções são da mesma família e um qualificador as
  separa, de modo que a pergunta 5 passa a "reduz" (como Operational × Execution
  Workflow). RENOMEAR quando as funções não têm relação ou nenhum qualificador
  reduz a ambiguidade.
- Faltando informação sobre o uso existente, as respostas ficam SEM EVIDÊNCIA,
  o veredito é LEVANTAR USO, com o que levantar, e a task não presume
  igualdade.
- Nome sem uso anterior: as perguntas 1 a 4 testam se boundary, contract e
  owner da função nova estão estáveis. Se não estiverem, o veredito é ADIAR O
  NOME, a partir de F-GA-02-18 (nomear só depois de boundary, contract e
  ownership estáveis).
- Termo Palantir REJEITADO ou NÃO TRADUZIDO no Léxico não entra em texto da
  Orison; CANDIDATO só entra marcado (regra do Léxico, não da DR-02). Uso que a
  Orison já tinha com outro sentido segue a resposta deste gate, e a decisão é
  do Nobel.

## Critérios de aceite

- [ ] As cinco perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O veredito é exatamente um: REUTILIZAR, QUALIFICAR, RENOMEAR, ADIAR O
      NOME ou LEVANTAR USO.
- [ ] QUALIFICAR traz o qualificador proposto; RENOMEAR, ao menos um nome
      candidato; ADIAR O NOME, o que falta estabilizar.
- [ ] O estado do termo no Léxico foi conferido quando o nome vem da Palantir.

## Saída

Na resposta, neste formato:

```text
Nome: ...
Uso existente: ... | Uso pretendido: ...
1 Mesma função: ...
2 Mesmo contract: ...
3 Mesmo authority envelope: ...
4 Mesmo owner e lifecycle: ...
5 Ambiguidade: reduz | aumenta — ...
Léxico: estado do termo, se vier da Palantir
Veredito: REUTILIZAR | QUALIFICAR (qualificador) | RENOMEAR (candidatos) |
  ADIAR O NOME (o que falta) | LEVANTAR USO (o que levantar)
```

## Falhas conhecidas

| Falha                              | Resposta                                  |
| ---------------------------------- | ----------------------------------------- |
| "O nome é bonito" ou "já pegou"    | Não responde às perguntas; aplique o gate |
| Mesmo nome, contract diferente     | QUALIFICAR ou RENOMEAR                    |
| Nome escolhido antes da fronteira  | ADIAR O NOME                              |
| Decisão do Nobel de manter um nome | Registre o qualificador que a sustenta    |
| "core" no nome                     | RENOMEAR pelo termo do escopo             |
| "product" sem qualificação         | QUALIFICAR pelo sentido                   |
