---
id: testar-simplicidade
version: v1
subtopico: constituicao
agents: [revisor-de-doutrina, arquiteto-de-ativos]
requires_tasks: []
kb_domains: [constituicao]
effect: read
integrations: []
argument-hint: "[mecanismo, camada, agente, integração externa ou complexidade proposta]"
---

# Testar simplicidade

Aplica o Simplicity Gate (PG-GA-00.1-02) a uma proposta e devolve um de três
vereditos: prosseguir com a implementação mínima, ADIAR com gatilho objetivo ou
DESCARTAR com razão e premissa de reabertura.

Origem: PG-GA-00.1-02, DC-GA-006 e F-GA-00.1-06, em
`~/Palantir/conversao/dr-00.1.md`.

## Entradas

| Entrada                                   | Origem          | Obrigatória |
| ----------------------------------------- | --------------- | ----------- |
| Proposta: o que se quer criar ou importar | Nobel ou agente | sim         |
| Problema que motiva a proposta            | Nobel ou agente | sim         |
| Benefício esperado                        | Nobel ou agente | não         |
| O que já existe e cobre parte da função   | Elpis, OrisonOS | não         |

## Pré-condições

- `kb/conselho/constituicao/concepts/gates-constitucionais.md` lido nesta
  sessão.
- Sem problema declarado, o veredito já é ADIAR: peça o problema antes de
  seguir.

## Execução

Responda às perguntas do gate na ordem, citando a evidência de cada resposta:

1. Qual função causal precisa existir?
2. Qual é a implementação mínima capaz de produzi-la?
3. Que complexidade adicional está sendo proposta além do mínimo?
4. Qual problema real paga por essa complexidade?
5. Quem será owner do custo futuro?
6. Sem resposta suficiente: **ADIAR**.
7. Todo ADIAR registra o **gatilho objetivo de reabertura**.
8. Todo DESCARTAR registra a **razão causal ou econômica** e a **premissa** que,
   se mudasse materialmente, reabriria a decisão.

DC-GA-006 também pede o **benefício esperado** da complexidade adicional:
registre-o ao lado do problema pagador.

PROSSEGUIR exige resposta suficiente às perguntas 1, 2, 4 e 5 e ao benefício; a
pergunta 3 pode ser "nenhuma", quando a proposta já é o mínimo. Faltando
qualquer uma, o veredito é ADIAR.

"Existe na Palantir" não é problema que pague complexidade, e "ainda não existe
na Orison" não é razão para descartar (guardrails do Gate em
`concepts/metodo-do-gate.md`).

## Critérios de aceite

- [ ] As cinco perguntas e o benefício têm resposta com evidência ou estão
      marcados sem resposta.
- [ ] O veredito é exatamente um: PROSSEGUIR, ADIAR ou DESCARTAR.
- [ ] ADIAR traz gatilho verificável; DESCARTAR traz razão e premissa.
- [ ] PROSSEGUIR nomeia a implementação mínima, o benefício e o owner.

## Saída

Na resposta, neste formato:

```text
Função causal: ...
Implementação mínima: ...
Complexidade adicional: ... (ou nenhuma)
Problema pagador: ... (ou sem resposta)
Benefício esperado: ... (ou sem resposta)
Owner do custo futuro: ... (ou sem resposta)
Veredito: PROSSEGUIR | ADIAR | DESCARTAR
Gatilho / razão e premissa: ...
```

## Falhas conhecidas

| Falha                                    | Resposta                                          |
| ---------------------------------------- | ------------------------------------------------- |
| Gatilho vago ("quando precisarmos")      | Reescreva como condição observável                |
| Owner é "a equipe" ou "o sistema"        | Responsabilidade não identificável: ADIAR         |
| Owner é um papel institucional definido  | Basta; não exija pessoa nominal                   |
| A proposta já é o mínimo                 | PROSSEGUIR se problema, benefício e owner existem |
| O veredito depende de decisão do Founder | Entregue o veredito e encaminhe ao Nobel          |
