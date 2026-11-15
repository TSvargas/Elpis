---
id: testar-canal
version: v1
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [venda]
effect: read
integrations: []
argument-hint: "[método ou experimento de canal proposto: fonte, mecanismo, público e métrica]"
---

# Testar canal

Aplica o Channel Experiment Gate (PG-GC-07-07) a um método externo de outbound
ou inbound proposto (Predictable Revenue, FSS ou outro) antes de gastar horas
nele: diz se o experimento tem mecanismo, público, custo, métrica, critério de
parada e conduta legítima definidos.

Origem: PG-GC-07-07, DC-GC-07-002, DC-GC-07-019, MAP-GC-07-E, MC-GC-07-10,
F-GC-07-09, F-GC-07-11 e F-GC-07-14, em `~/Palantir/conversao/dr-07.md`.

Linguagem: outcome é CANDIDATO.

## Entradas

| Entrada                                    | Origem          | Obrigatória |
| ------------------------------------------ | --------------- | ----------- |
| Método ou experimento proposto e sua fonte | Nobel, pesquisa | sim         |
| Tipo de conta e problema-alvo              | Nobel           | sim         |
| Orçamento de horas e de ferramentas        | Nobel           | não         |

## Pré-condições

- `kb/comercial/venda/concepts/demanda-e-prova-social.md` lido nesta sessão.
- Listas de contatos e dados pessoais ficam onde estão e não vão a Worker restrito (agy).

## Execução

Responda às seis perguntas do PG-GC-07-07, com a evidência de cada uma:

1. Qual mecanismo específico é alegado?
2. Em qual tipo de conta ou problema, e no mercado brasileiro?
3. Qual custo e esforço controlável por contato?
4. Qual métrica por etapa e qual intervalo de observação?
5. Qual critério objetivo de continuar, adaptar ou interromper?
6. A prospecção preserva abordagem ética, privacidade e dados acessíveis
   legitimamente?

Benchmarks internacionais não entram como taxa esperada (regra do gate). A
evidência pública da Palantir não identifica CAC, reply rate, meeting rate, win
rate nem payback (MAP-GC-07-E). Prova social só com outcome sustentado e
autorização do cliente (DC-GC-07-019).

Regras locais, não da fonte:

- Qualquer pergunta sem resposta impede começar o experimento.
- O experimento registra horas Founder por etapa, porque a restrição imediata é
  o tempo do Founder (F-GC-07-14).
- Usar uma ferramenta de prospecção (por exemplo, a skill **apollo-cli**) não
  dispensa este gate.

## Critérios de aceite

- [ ] As seis perguntas respondidas.
- [ ] Nenhuma taxa esperada vinda de benchmark externo.
- [ ] Critério de parada objetivo e intervalo definidos.

## Saída

Na resposta, neste formato:

```text
Método: ... · Fonte: ...
1 Mecanismo: ...
2 Conta e problema-alvo, Brasil: ...
3 Custo por contato: ... h · ferramentas ...
4 Métrica por etapa: ... · intervalo: ...
5 Critério: continuar se ... · adaptar se ... · interromper se ...
6 Ética, privacidade, dados legítimos: SIM | NÃO ({o quê})
Veredito: PODE COMEÇAR | AJUSTAR ({perguntas}) | NÃO COMEÇAR
```

## Falhas conhecidas

| Falha                                     | Resposta                              |
| ----------------------------------------- | ------------------------------------- |
| "O livro diz 5% de resposta"              | Benchmark externo não é taxa esperada |
| Lista comprada sem base legal             | Pergunta 6; não começar               |
| Experimento sem data para parar           | Pergunta 5; critério e intervalo      |
| Case de cliente sem outcome nem permissão | Não é prova social (DC-GC-07-019)     |
