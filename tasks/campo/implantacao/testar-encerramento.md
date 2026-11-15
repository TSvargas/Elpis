---
id: testar-encerramento
version: v3
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/conferir-classificacao.py
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [ciclo-de-vida, implantacao]
effect: read
integrations: []
---

# Testar encerramento

Aplica o Project Closure / Stewardship Handoff (PG-GA-06-07) antes de
encerrar um Project: confere os seis itens e diz se o Project pode fechar sem
deixar artifact órfão. O Project pode fechar; o stewardship técnico dos
artifacts customer-specific continua.

Origem: PG-GA-06-07, DC-GA-131 a 133, MAP-GA-06-D, MAP-GA-06-F, F-GA-06-18,
F-GA-06-21, F-GA-06-22, CT-GA-034 e GP-GA-043 (testada, não encerrada), em
`~/Palantir/conversao/dr-06.md`; WI-GA-01, em
`~/Palantir/conversao/closure-check.md`.

Linguagem: product é CANDIDATO e aqui é stage do macro; outcome e adoption são
CANDIDATO; deployment é TRADUZIDO (Operational Loop · First Loop).

## Entradas

| Entrada                                      | Origem          | Obrigatória |
| -------------------------------------------- | --------------- | ----------- |
| O Project e o loop que ele executou          | Nobel ou agente | sim         |
| First Loop Contract e cartões de evidência   | cartões do loop | sim         |
| Cartão de classificação de artifacts do loop | cartões do loop | não         |
| Field Learning Record                        | cartões do loop | não         |

## Pré-condições

- `kb/engenharia/ciclo-de-vida/concepts/dois-ciclos.md` e
  `kb/campo/implantacao/patterns/conduzir-implantacao.md` lidos nesta sessão.
- Material de cliente fica onde está e não vai a Worker restrito (agy).

## Execução

Responda aos seis itens do gate, com a evidência de cada resposta:

1. Outcome e learning do deployment estão fechados conforme a DR-04?
2. Todos os artifacts estão classificados nos três eixos?
3. Os artifacts customer-specific têm technical steward?
4. As decisões de promoção shared ou domain estão registradas?
5. Bindings, runbooks e caminhos de reconciliation têm owner?
6. O caminho de operation e evolution está explícito?

Project pode fechar; artifact órfão não (regra do gate). Encerrar o Project
não encerra o stewardship técnico: os artifacts customer-specific seguem em
operation e evolution conforme o stewardship contract (DC-GA-132). Nascer no
Project não dá classe de lifecycle a um artifact (DC-GA-131). Operation e
Evolution são lifecycle persistente, não necessariamente um stage novo
(MAP-GA-06-F).

Onde buscar cada resposta (leitura local, não da fonte):

- **1:** o deployment fecha em Outcome Validated, Hypothesis Falsified ou
  Explicitly Abandoned, com o learning registrado (pattern
  `conduzir-implantacao`; `testar-outcome` e o Field Learning Record). Outcome
  Validated exige o veredito técnico VALIDADO e a validação do cliente
  registrada no cartão Outcome Evidence (DC-GC-10-007 · CONVERTER · MANTER,
  DR-10); veredito técnico sozinho não basta.
- **2 e 3:** o cartão
  `artefatos/templates/ciclo-de-vida/artifact-classification.md` do loop,
  preenchido pela `classificar-artifact` e conferido por
  `python3 scripts/engenharia/conferir-classificacao.py CARTAO`; o steward de
  cada representação customer-specific vem do PG-GA-06-03.
- **4:** os traces e cartões de lifecycle da `testar-promocao`, inclusive as
  recusas, e os encaminhamentos do Field Learning Record.
- **5:** dono e steward de cada binding (PG-GA-06-04), runbook e escalation da
  seção "Operação depois do live" do First Loop Contract e o caminho de
  reconciliation do Action Contract (`testar-reconciliacao`).
- **6:** a mesma seção do First Loop Contract (quem acompanha e onde se
  observa a operação), stewardship técnico, gatilhos de semantic revalidation
  (`testar-revalidacao`), estado de operação (`testar-operacao-cliente`) e
  próximos loops.

Regras locais, não da fonte:

- Classificação completa não basta: os seis itens são condição, e qualquer
  item sem resposta ou com resposta negativa bloqueia o encerramento. Campo
  SEM RESPOSTA no cartão de classificação deixa o item 2 incompleto.
- Item 4: vale decisão registrada, inclusive "fica local" ou recusa. Proposta
  de promoção ainda sem APPROVE conta como manter o estado atual, desde que o
  steward atual do artifact esteja explícito; sem isso, bloqueia.
- Artifact sem steward, binding sem owner ou caminho de reconciliation sem
  owner é órfão e bloqueia, com o nome do artifact.
- O veredito é proposta: o encerramento é decisão do Nobel com o cliente, e
  este papel não assume stewardship.
- Horizonte do outcome (WI-GA-01, watch item do Closure, encaminhado à
  DR-12): um outcome pode exigir horizonte maior que o Project de build, e a
  fonte admite, se necessário, handoff formal da medição para
  Operation/Evolution sem declarar o deployment causalmente fechado. Não é
  exceção automática: o item 1 sem fechamento continua bloqueando, e o caso
  vai ao Nobel com a proposta de handoff (quem mede, horizonte, onde se
  registra e o que segue obrigatório). Encerrar o Project administrativo não
  fecha o deployment causal.

## Critérios de aceite

- [ ] Os seis itens respondidos, cada um com evidência ou SEM RESPOSTA.
- [ ] Todo artifact órfão está nomeado, com o item que o tornou órfão.
- [ ] O veredito não declara encerrado o stewardship técnico.

## Saída

Na resposta, neste formato:

```text
Project: ... · Loop: ...
1 Outcome e learning: VALIDATED | FALSIFIED | ABANDONED | SEM RESPOSTA — evidência
2 Classificação: completa | faltam {artifacts}
3 Technical steward: ... | órfãos {artifacts}
4 Decisões de promoção: registradas em ... | faltam ...
5 Owners de bindings, runbooks, reconciliation: ... | órfãos ...
6 Operation/evolution: ... | SEM RESPOSTA
Veredito: ENCERRAMENTO SEM BLOQUEIO | BLOQUEADO ({itens}; órfãos: ...)
Continua depois do Project: stewardship de ... · revalidação ... · próximos loops ...
```

## Falhas conhecidas

| Falha                                    | Resposta                                    |
| ---------------------------------------- | ------------------------------------------- |
| "Sistema rodando, Project fechado"       | Item 1: fecho causal da DR-04, com learning |
| Encerrar o Project encerra a manutenção  | Project closure ≠ stewardship closure       |
| Artifact nascido no Project é do Project | Não herda classe de lifecycle (DC-GA-131)   |
| Binding sem dono "porque funciona"       | Órfão; bloqueia                             |
| Outcome precisa de mais tempo            | Bloqueia; caso ao Nobel (WI-GA-01 depois)   |
