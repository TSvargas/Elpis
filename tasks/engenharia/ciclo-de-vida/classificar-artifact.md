---
id: classificar-artifact
version: v2
agents: [revisor-arquitetura]
requires_tasks: []
kb_domains: [ciclo-de-vida]
effect: read
integrations: []
argument-hint: "[artifact existente ou grupo, com paths, e o contexto material: deployment ou ativos internos]"
---

# Classificar artifact

Aplica o Artifact Classification Gate (PG-GA-06-01) a um artifact material que
já existe, ou a um grupo com a mesma classificação demonstrada: diz o papel
arquitetural, o escopo semântico, quem detém cada direito da Ownership Stack e
a classe de specificity. Quando há ligação possível com um lifecycle
independente, aplica o Integration Boundary Gate (PG-GA-06-04); quando o
artifact é representação customer-specific, o Customer-Specific Stewardship
Gate (PG-GA-06-03). Não é a `classificar-ativo`, que decide a forma de um
ativo de inteligência ainda a construir.

Origem: PG-GA-06-01, PG-GA-06-03, PG-GA-06-04, DC-GA-113 a 122, DC-GA-136,
MAP-GA-06-A, MAP-GA-06-B, MAP-GA-06-G, F-GA-06-01 a 11 e F-GA-06-26, em
`~/Palantir/conversao/dr-06.md`.

Linguagem: product, reuse, lifecycle ownership, configuration, Object Type e
customer-specific artifact são CANDIDATO; application e capability são NÃO
TRADUZIDO, termos da fonte ("capability real" é do PG-GA-06-03);
integration é TRADUZIDO e aqui é o artifact (External Binding); "workflow" no
eixo A da fonte vale para Operational e Execution Workflow.

## Entradas

| Entrada                                           | Origem          | Obrigatória |
| ------------------------------------------------- | --------------- | ----------- |
| Artifact ou grupo, com path ou local              | Nobel ou agente | sim         |
| Contexto material: deployment ou ativos internos  | Nobel ou agente | sim         |
| Quem define o meaning e quem opera, se há cliente | cartões do loop | não         |
| Sistemas externos que o artifact toca             | documentos      | não         |

## Pré-condições

- `kb/engenharia/ciclo-de-vida/concepts/tres-eixos.md` e
  `especificidade.md` lidos nesta sessão; `binding-externo.md` antes do passo
  2 e `ownership-e-stewardship.md` antes do passo 3.
- Material de cliente fica onde está e não vai a Worker restrito (agy): cite o path.

## Execução

Cada passo entrega resultado próprio. Classificar não promove nem decide
lifecycle: a mudança de escopo é da `testar-promocao`.

### 1. Artifact Classification Gate (PG-GA-06-01)

Responda às sete perguntas, com a evidência de cada resposta:

1. Qual Architectural Role ele cumpre?
2. Qual Semantic Scope ele carrega?
3. Quem possui semantic authority?
4. Quem possui operational authority, quando aplicável?
5. Quem mantém tecnicamente?
6. Quem absorve incompatibilidade e external change?
7. Quem decide deprecation?

Os valores dos eixos são os do MAP-GA-06-A. Nenhum eixo determina os outros, e
não se classifica por filename, language, package ou stage de origem (regra
do gate). O tipo técnico não diz se o artifact é local, shared ou productized
(DC-GA-114). Um valor configurado herda o scope e a authority próprios: ser
configuração não o torna leve nem shared (DC-GA-121). Os rights das perguntas
3 a 7 são os da Ownership Stack (DC-GA-115, MAP-GA-06-B) e podem pertencer a
atores diferentes.

### 2. Integration Boundary Gate (PG-GA-06-04)

Quando o artifact liga, ou pode ligar, a um sistema ou representação com
lifecycle próprio, antes de fechar as respostas 1 e 2. É Integration Binding
se:

1. conecta lifecycles independentes;
2. o endpoint ou sistema externo continua existindo separadamente;
3. credentials e contracts externos permanecem próprios;
4. failure e reconciliation atravessam a boundary.

Shared connector ≠ shared binding (regra do gate): endpoint, credential,
mapping e external contract ficam com o binding mesmo com connector
compartilhado (DC-GA-120), e sincronizar dois sistemas não cria lifecycle
único (F-GA-06-09). No binding, nomeie o dono do sistema externo e quem mantém
o binding e absorve external change. A credencial aparece só pelo nome da
variável; o ceiling (DC-GA-098) é da `testar-authority`.

### 3. Customer-Specific Stewardship Gate (PG-GA-06-03)

Quando o artifact é representação customer-specific ou peça técnica dela
(schema, Function, Action, representation artifact). Responda às seis
perguntas, com evidência:

1. O cliente mantém semantic authority?
2. A Orison mantém technical stewardship por default?
3. Credential e authority boundaries continuam respeitadas?
4. A mudança exige semantic revalidation?
5. Os external bindings têm owner claro?
6. Que obrigação de support e evolution entra na recorrência?

Transferir o stewardship técnico ao cliente exige exceção explícita e
capability real (regra do gate). Ontology mantida pelo cliente por default foi
descartada (DC-GA-136); a premissa de reabertura é cliente excepcionalmente
maduro que demonstre capacidade e benefício econômico. Manter tecnicamente não
dá authority sobre o meaning (F-GA-06-05, DC-GA-119). SLA e preço da obrigação
não se fixam aqui; são da DR-12.

### 4. Classe de specificity (DC-GA-122)

Diga a classe do MAP-GA-06-G e o destino: A accidental/repetitive (promotion
candidate), B necessary integration (binding local sobre shared), C
domain-reusable (domain pattern candidate), D institution-specific legitimate
(preservar), E technical debt (remover ou refatorar). Specificity legítima é
informação (F-GA-06-10); dívida só existe sem razão causal (F-GA-06-11). As
letras não são as da Codifiability Frontier da DR-05.

Regras locais, não da fonte:

- Um grupo divide uma linha só quando a mesma resposta vale para todos, com a
  evidência; o artifact que difere sai do grupo.
- Resposta sem evidência fica SEM RESPOSTA. Lugar não é evidência: estar na
  Elpis ou no repositório do cliente não demonstra escopo nem lifecycle.
- O default de stewardship da DC-GA-119 vale para a representação
  customer-specific; um binding não herda default (decisão do Nobel em
  24-10-2026), e o dono e o steward dele vêm com evidência.
- Os nomes dos resultados dos passos 2 e 3 são locais.
- Artifact composto, cujos rights diferem por parte (uma Action com a lógica
  sob stewardship da Orison e a chamada externa num binding, por exemplo), é
  decomposto em aspectos, uma entrada por aspecto, e o eixo C vale por
  aspecto.
- No passo 3, nomear o steward não é satisfazer o gate: o resultado diz se os
  seis itens têm resposta.
- Specificity NÃO SE APLICA só quando não há fenômeno a classificar
  (nenhuma diferença, duplicação, abstração ausente ou dívida), com o motivo.
  Faltar cliente ou domínio não dispensa o exame: as classes A e E existem
  também em tooling interno. Sem exame, SEM RESPOSTA.
- Ativos da própria Elpis: a classificação por grupo está em
  `artefatos/ativos/classificacao-tres-eixos.md`; um ativo que difira do seu
  grupo, ou um grupo novo, aciona o campo por ativo previsto na diretriz de
  criação.

## Critérios de aceite

- [ ] As sete perguntas do PG-GA-06-01 respondidas para cada artifact ou
      grupo, com evidência ou SEM RESPOSTA.
- [ ] O PG-GA-06-04 foi aplicado a toda ligação possível com lifecycle
      independente, antes de fechar papel e escopo.
- [ ] Toda representação customer-specific tem o PG-GA-06-03 respondido; a
      transferência de stewardship, se proposta, traz exceção e capability.
- [ ] A classe de specificity está dita, ou NÃO SE APLICA com o motivo, ou
      SEM RESPOSTA quando não foi examinada.
- [ ] O cartão de classificação do contexto está preenchido e
      `python3 scripts/engenharia/conferir-classificacao.py CARTAO` termina
      com 0 problema; o script confere forma e presença, não a verdade da
      resposta.

## Saída

Na resposta e no cartão
`artefatos/templates/ciclo-de-vida/artifact-classification.md`:

```text
Contexto: deployment {cliente · loop} | ativos internos {conjunto}
Artifact ou grupo: ... (paths)
  PG-GA-06-01
    1 Papel: ... · 2 Escopo: ... · Lifecycle (eixo C): ...
    3 Semantic authority: ... · 4 Operational authority: ... | NÃO SE APLICA
    5 Mantém: ... · 6 Absorve external change: ... · 7 Decide deprecation: ...
  PG-GA-06-04 (se ligação possível): 1 ... 4
    Resultado: É BINDING (system owner, binding steward) | NÃO É BINDING |
      SEM EVIDÊNCIA
  PG-GA-06-03 (se representação customer-specific): 1 ... 6
    Resultado: STEWARDSHIP ORISON, ITENS 1–6 RESPONDIDOS |
      STEWARDSHIP ORISON, SEM RESPOSTA em {itens} |
      EXCEÇÃO PROPOSTA (capability, evidência)
  Specificity: A–E e destino | NÃO SE APLICA (motivo) | SEM RESPOSTA
  Evidência: paths, contracts, decisões
```

## Falhas conhecidas

| Falha                                     | Resposta                                     |
| ----------------------------------------- | -------------------------------------------- |
| "É uma Function, então é shared"          | Tipo não decide escopo (DC-GA-114)           |
| "Está na Elpis, então é Shared"           | Lugar não é evidência; SEM RESPOSTA          |
| Campo configurável tratado como leve      | Herda scope e authority do valor             |
| Connector compartilhado, binding também   | Shared connector ≠ shared binding            |
| Cliente opera, então mantém               | Operar ≠ manter; stewardship Orison          |
| Cliente quer a Ontology por conta própria | Exceção explícita e capability real          |
| Diferença do cliente chamada de dívida    | Classe A–E antes; dívida só sem razão causal |
| Steward do binding presumido Orison       | Sem default; dono e steward com evidência    |
