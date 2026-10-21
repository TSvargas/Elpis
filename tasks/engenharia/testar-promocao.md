---
id: testar-promocao
version: v1
subtopico: arquitetura
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [arquitetura]
effect: read
integrations: []
argument-hint: "[solução ou artifact local, origem (interna ou campo) e onde mais se quer usar]"
---

# Testar promoção

Diz se uma solução nascida de um problema interno ou de campo pode virar
capability reutilizável ou deve continuar local, e prepara a entrada de
evidência para o registro de ativos.

Origem: PG-GA-02-02, MC-02-006, DC-GA-035 e MAP-GA-02-E (origem interna);
MC-02-001, DC-GA-045, F-GA-02-12, F-GA-02-21, CT-GA-011 e HP-GA-015 (origem de
campo), em `~/Palantir/conversao/dr-02.md`.

Linguagem: capability é NÃO TRADUZIDO e fica em inglês; não é a "capacidade"
da camada de criação. Reuse, lifecycle ownership e shared product capability
são CANDIDATO; promotion e Productization são TRADUZIDO.

## Entradas

| Entrada                                         | Origem          | Obrigatória |
| ----------------------------------------------- | --------------- | ----------- |
| A solução ou o artifact local, com path         | Nobel ou agente | sim         |
| Origem: interna (Orison, Umbrella) ou de campo  | Nobel ou agente | sim         |
| Problema original e onde a solução já funcionou | documentos      | sim         |
| Segundo alvo ou contexto pretendido             | Nobel ou agente | não         |
| Quem manteria a versão reutilizável             | Nobel           | não         |

## Pré-condições

- `kb/engenharia/arquitetura/concepts/promocao.md` lido nesta sessão.
- Material de cliente fica onde está: cite o path, não copie dados de cliente
  para a resposta além do necessário.

## Execução

### Origem interna: PG-GA-02-02

Responda às cinco perguntas, com a evidência de cada resposta:

1. O problema interno é real e recorrente?
2. A solução local funciona?
3. Qual parte é invariant?
4. A abstração funciona para pelo menos um segundo alvo?
5. Quem assume versioning, compatibility e maintenance?

Sem multi-target ou sem owner, é **tooling interno**, não shared product
capability. O discriminante herdado do caso Apollo: a abstração serve dois alvos
sem depender da particularidade do primeiro (MC-02-006)? Uso interno sozinho
não é Productization (DC-GA-035).

### Origem de campo: MC-02-001 e DC-GA-045

Regra local, não da fonte: a DR-02 não tem gate próprio para a origem de campo;
esta seção aplica o registro que MC-02-001 exige e a cadeia de evidência da
DC-GA-045. Levante, com evidência:

1. Local artifact: o que existe e onde.
2. Recurrence: em quantos contextos o padrão apareceu.
3. Invariant: o que se separa da specificity local, sem levar assumptions do
   primeiro contexto.
4. Tentativa de reuse em segundo contexto: houve, e qual o resultado.
5. Lifecycle owner: quem manteria.
6. Custo de manutenção esperado.

Repetição é signal, não promoção (CT-GA-011): nenhum artifact local é promovido
por narrativa. Sem reuse em segundo contexto, o artifact **fica local**. Mesmo
com sucesso, sem lifecycle owner não há promoção automática (HP-GA-015).
Field→Core é hipótese operacional forte, não fato provado (F-GA-02-21); o
resultado registra evidência sobre o mecanismo e não altera sua disposição.

### Leitura das respostas

Regras locais, não da fonte, que valem para as duas origens:

- **Segundo alvo** é outro uso ou contexto, com propósito ou dono distinto, em
  que a abstração roda sem a particularidade do primeiro. Outra entrada do mesmo
  procedimento (mais uma unidade da mesma conversão, mais um lote do mesmo
  relatório) é recurrence, não segundo alvo.
- Cada evidência de funcionamento diz o tipo: teste sintético, uso documentado
  ou eficácia operacional medida. Teste sintético não basta para o segundo alvo.
- **Lifecycle owner** é um papel definido (o Nobel ou um agente nomeado) que
  assumiu por escrito versioning, compatibility e maintenance. Ser dono da task
  que usa a solução não basta.
- **Avaliação retrospectiva**, de material já promovido: o veredito descreve a
  evidência que existe e não desfaz a promoção; o que falta vai ao Nobel como
  pendência de registro.

### Entrada para o registro

Por decisão do Nobel em 20-10-2026, a evidência, inclusive a recusa, vai para
`artefatos/registro-de-ativos.md`. A task só prepara a entrada; a gravação
acontece na conversa principal, com aprovação do Nobel.

## Critérios de aceite

- [ ] A seção da origem foi aplicada inteira, cada item com evidência ou
      marcado sem resposta.
- [ ] Interna: veredito TOOLING INTERNO ou CANDIDATA, nunca "promovida";
      CANDIDATA exige invariant demonstrado, segundo alvo e owner (DC-GA-035).
- [ ] Campo: veredito FICA LOCAL ou CANDIDATA; CANDIDATA exige invariant, reuse
      em segundo contexto e lifecycle owner.
- [ ] Cada evidência de funcionamento diz o tipo; retrospectiva vem marcada.
- [ ] A entrada para o registro está pronta, também quando o veredito é recusa.

## Saída

Na resposta, neste formato:

```text
Solução: ... (path)
Origem: interna | campo · Retrospectiva: sim | não
Respostas: 1 ... 5 (interna) ou 1 ... 6 (campo), com evidência
Veredito: TOOLING INTERNO | FICA LOCAL | CANDIDATA a capability reutilizável
Falta para candidata (se recusa): ...
Retrospectiva (se sim): a promoção feita continua; pendência de registro: ...
Entrada para o registro de ativos:
  - Promoção (ou recusa): ...
  - Recurrence / invariant / segundo alvo: ...
  - Lifecycle owner / custo de manutenção: ...
```

## Falhas conhecidas

| Falha                                      | Resposta                                     |
| ------------------------------------------ | -------------------------------------------- |
| "Já usamos em vários lugares" sem lista    | Recurrence sem evidência; não conta          |
| Segundo alvo é hipotético                  | Pergunta 4 sem resposta; TOOLING INTERNO     |
| Owner é "a Elpis" ou "o sistema"           | Owner sem resposta; não é candidata          |
| Pedida porque a solução "é boa"            | Qualidade local não é multi-target           |
| O veredito depende de decisão do Nobel     | Entregue o veredito e encaminhe ao Nobel     |
