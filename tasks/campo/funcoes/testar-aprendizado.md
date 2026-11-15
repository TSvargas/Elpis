---
id: testar-aprendizado
version: v1
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [funcoes, implantacao]
effect: read
integrations: []
argument-hint: "[insight de campo, o deployment e quem o observou]"
---

# Testar aprendizado

Aplica o Tacit → Explicit Gate (PG-GA-05-03) a um insight material de campo:
diz o que foi aprendido, se é observation, interpretation ou validated
meaning, quem valida, onde deve viver, se altera o deployment atual e se é só
local ou tem reusable signal, e prepara a entrada do Field Learning Record.

Origem: PG-GA-05-03, DC-GA-099, DC-GA-100, DC-GA-104, MC-05-004, MAP-GA-05-E e
F-GA-05-18 a 20, em `~/Palantir/conversao/dr-05.md`.

Linguagem: adoption, outcome, operator e reuse são CANDIDATO no Léxico; SME é
CANDIDATO e não é semantic authority final por si.

## Entradas

| Entrada                                          | Origem                     | Obrigatória |
| ------------------------------------------------ | -------------------------- | ----------- |
| O insight e o evento que o gerou                 | Nobel, operator ou sistema | sim         |
| Deployment, First Loop Contract e Actor Coverage | deployment                 | sim         |
| Field Learning Record do deployment              | deployment                 | não         |

## Pré-condições

- `kb/campo/funcoes/concepts/aprendizado-de-campo.md` e o cartão
  `artefatos/templates/implantacao/field-learning-record.md` lidos nesta
  sessão.
- Material de cliente fica onde está e não vai a Worker restrito (agy).

## Execução

Responda às seis perguntas do gate, com a evidência de cada resposta:

1. O que aprendemos?
2. É observation, interpretation ou validated meaning?
3. Quem do cliente valida semantics quando aplicável?
4. Em qual artifact/history isso deve viver?
5. Esse aprendizado altera o deployment atual?
6. É apenas local ou possui reusable signal?

Não converter interpretação não validada em regra compartilhada (regra do
gate). Formalizar quando o insight está suficientemente entendido e validado;
não codificar ambiguity falsa (DC-GA-104). O mínimo de todo deployment é
registrar as correções relevantes; reusable asset é opcional (DC-GA-099,
F-GA-05-20). Avanço entre os níveis L1–L4 exige evidência, não narrativa
(DC-GA-100).

Regras locais, não da fonte:

- Validated meaning exige a pessoa do cliente que legitima meaning (a
  Data/Semantic Authority ou o semantic owner do Actor Coverage), com função e
  data. Validação da Orison ou do SME sem essa função não promove
  interpretation a validated meaning. No loop interno, a função vem declarada.
- Nível do insight: L1 quando só alguém entendeu; L2 quando o artifact, history
  ou rule do deployment o registra. L3 e L4 não se declaram aqui: o reusable
  signal vai para `tasks/engenharia/ciclo-de-vida/testar-promocao.md`.
- Alteração do deployment atual nomeia o gate da DR-04 que reabre. Se o
  insight muda meaning, encaminhe ao `testar-revalidacao`; se muda o
  Operational Workflow, ao `testar-mudanca-operacional`.
- O evento continua na tabela "Feedback e rework" do First Loop Contract; a
  entrada do Field Learning Record guarda o aprendizado e aponta para o evento.
- A task prepara a entrada; L2 só vale com a referência ao registro
  incorporado no artifact ou history do deployment. Entrada preparada e não
  gravada fica L1 (L2 pendente de gravação).
- Um aprendizado pode ter vários encaminhamentos (meaning e Operational
  Workflow ao mesmo tempo, por exemplo), cada um com estado próprio.

## Critérios de aceite

- [ ] As seis perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O tipo é exatamente um: OBSERVATION, INTERPRETATION ou VALIDATED MEANING;
      o último só com validação do cliente registrada.
- [ ] Nenhuma interpretation saiu como regra compartilhada.
- [ ] A entrada do Field Learning Record está pronta, com nível L1 ou L2.

## Saída

Na resposta, neste formato:

```text
Deployment: ... · Evento de origem: ... (linha do First Loop Contract)
1 Aprendemos: ...
2 Tipo: OBSERVATION | INTERPRETATION | VALIDATED MEANING (validado por pessoa, função, data)
3 Validação do cliente: pessoa (função) | NÃO SE APLICA | PENDENTE
4 Vive em: artifact ou history
5 Altera o deployment atual: não | sim (gate que reabre: ...)
6 Alcance: LOCAL | REUSABLE SIGNAL (encaminhar: testar-promocao)
Nível: L1 | L2 (registro incorporado: ...) | L1, L2 pendente de gravação
Encaminhar (um ou mais): testar-revalidacao | testar-mudanca-operacional | testar-promocao | nenhum
Entrada para o Field Learning Record: ...
```

## Falhas conhecidas

| Falha                                    | Resposta                                   |
| ---------------------------------------- | ------------------------------------------ |
| "Todo mundo já sabe disso"               | L1; sem registro o deployment não acumula  |
| Hipótese da Orison registrada como regra | INTERPRETATION; regra só depois de validar |
| Um SME validou, então é meaning          | SME não é authority final por si           |
| Insight vira asset reusable logo         | Reusable signal vai ao `testar-promocao`   |
| Registro só no fim do projeto            | Registre quando acontece                   |
