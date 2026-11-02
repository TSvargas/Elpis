---
id: testar-divergencia-versoes
version: v1
agents: [revisor-arquitetura]
requires_tasks: []
kb_domains: [competencia-decisoria, ciclo-de-vida]
effect: read
integrations: []
argument-hint: "[conta ou artifact, versões em uso e o que o contrato diz sobre suporte]"
---

# Testar divergência de versões

Aplica o Version and Stewardship Economics Gate (PG-GC-10-05) a uma conta ou a
um artifact sob stewardship: diz se versões suportadas, janela, bloqueio de
update, custo de N variantes, owner do suporte e saída estão definidos, e se a
Orison estaria aceitando manter fork sem remuneração. Avalia a obrigação; não
redige cláusula nem fixa preço (DC-GC-10-020 · CONVERTER · MANTER).

Origem: PG-GC-10-05, MAP-GC-10-D, DC-GC-10-011, DC-GC-10-012 e F-GC-10-10, em
`~/Palantir/conversao/dr-10.md`; DC-GA-119 e F-GA-06-28, em
`~/Palantir/conversao/dr-06.md`.

Linguagem: reuse e lifecycle ownership são CANDIDATO no Léxico.

## Entradas

| Entrada                                         | Origem          | Obrigatória |
| ----------------------------------------------- | --------------- | ----------- |
| Conta ou artifact e as versões em uso           | Nobel ou agente | sim         |
| Contrato ou proposta: suporte, janela, saída    | conta           | não         |
| Cartão de lifecycle ownership, se houver        | registros       | não         |

## Pré-condições

- `kb/conselho/competencia-decisoria/concepts/divergencia-de-versoes.md` e
  `kb/engenharia/ciclo-de-vida/concepts/ownership-e-stewardship.md` lidos
  nesta sessão.

## Execução

Responda às cinco perguntas do PG-GC-10-05, com a evidência de cada uma:

1. Versões suportadas e janelas estão definidas por contrato?
2. O cliente pode bloquear update: por quanto tempo e em que condições?
3. Quanto custa carregar N variantes divergentes (DR-12)?
4. Suporte, patching e exit têm owner, fonte de pagamento e handoff?
5. Segurança ou risco impõem limite? Como se renegocia ou encerra
   legitimamente?

Falha do gate: aceitar obrigação ilimitada de manter forks sem remuneração e sem
direitos definidos. "Unsupported" por decisão unilateral não vale por analogia
com a Palantir (DC-GC-10-011 · ADAPTAR · REFINAR); o caminho é negociar suporte,
versões elegíveis, preço da divergência, prazo e segurança, com portabilidade e
exit legítimos. SUSTAIN exige owner e capacidade para incidente, manutenção,
compatibilidade, semântica e SLA (DC-GC-10-012 · CONVERTER · REFINAR).

Regras locais, não da fonte:

- Pergunta 3: horas estimadas com a tarifa interna provisória da DR-07,
  marcadas provisórias; preço da divergência é da DR-12 e do contrato futuro.
- Pergunta 4 usa o cartão de lifecycle ownership da DR-06, quando existe; owner
  é papel nomeado por escrito, como na `testar-promocao`.
- Contrato que ainda não existe: perguntas 1, 2 e 5 ficam SEM CONTRATO, que é
  pendência para a proposta, não reprovação da conta.
- Remuneração, fonte de custeio, duração, alcance e direitos são respostas
  separadas. Manter sem cobrança adicional, com janela limitada, custo assumido
  explicitamente e direitos definidos não é a falha do gate; a falha exige a
  obrigação ilimitada, sem remuneração e sem direitos definidos (PG-GC-10-05).
- A decisão de consolidar N cópias num lifecycle comum é da `testar-promocao`
  (PG-GA-06-06); esta task olha a obrigação de uma conta.

## Critérios de aceite

- [ ] As cinco perguntas respondidas com evidência ou marcadas SEM EVIDÊNCIA
      ou SEM CONTRATO.
- [ ] Nenhum "unsupported" unilateral proposto.
- [ ] Custo em horas marcado provisório até a DR-12.
- [ ] Cada resposta diz se aplica regra vigente herdada, critério candidato ou
      pendência futura.

## Saída

Na resposta, neste formato:

```text
Conta/artifact: ... · versões em uso: ...
1 Versões suportadas e janelas: ... | SEM CONTRATO
2 Bloqueio de update: prazo ... · condições ... | SEM CONTRATO
3 Custo de N variantes: ... h (provisório, DR-12)
4 Suporte/patching/exit: owner ... · pagamento ... · handoff ...
5 Limite de segurança: ... · renegociação/encerramento: ... | SEM CONTRATO
Regra vigente: ... · Candidato: ... · Pendência futura: ...
Veredito: OBRIGAÇÃO DEFINIDA | AJUSTAR (perguntas) | OBRIGAÇÃO ILIMITADA (sem remuneração e sem direitos definidos: recusar como está)
```

## Falhas conhecidas

| Falha                                   | Resposta                           |
| --------------------------------------- | ---------------------------------- |
| "Versão antiga, declaramos unsupported" | Não unilateral (DC-GC-10-011)      |
| Fork sem prazo, custeio nem direitos    | OBRIGAÇÃO ILIMITADA                |
| Manutenção grátis com janela e direitos | Não é a falha; registrar custeio   |
| Preço da divergência inventado agora    | Provisório; DR-12 e contrato       |
| Owner "a Elpis"                         | Owner é papel nomeado por escrito  |
