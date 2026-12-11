# Diretriz de criação de ativos

O que cada peça de inteligência precisa ser antes de existir. Vale para todo
ativo novo da Elpis e para a atualização dos existentes. Os moldes dizem como
preencher (princípios em [README.md](README.md)); esta diretriz diz qual molde
usar, em que ordem e com que regras.

Origem: versão de teste criada e usada no repositório anterior em 18-10-2026 e 19-10-2026,
promovida em 19-10-2026 com as correções da revisão do Codex.

Lifecycle owner: `arquiteto-ativos`, que versiona, mantém a compatibilidade com
validador, moldes e tasks `criar-*` e faz a manutenção por delta (decisão do
Nobel em 20-10-2026).

## Execução: task e workflow

Ativos que executam trabalho começam no degrau mais baixo e só sobem quando o de
baixo comprovadamente não comporta o trabalho.

É o Simplicity Gate da constituição (DC-GA-006, PG-GA-00.1-02) aplicado aos
ativos: agente, Execution Workflow, script ou integração externa nova passa por
`tasks/conselho/constituicao/testar-simplicidade.md` na classificação, e o
veredito entra no critério da linha da ficha.

Os gates da arquitetura (DR-02) entram no mesmo ponto, por decisão do Nobel em
20-10-2026: camada ou módulo de topo novo, inclusive a `elpis-core`, passa por
`tasks/engenharia/arquitetura/testar-camada.md`; nome de arquitetura novo ou
reaproveitado, inclusive subtópico, por
`tasks/engenharia/arquitetura/testar-nome.md`; material promovido de outra
filebase, por `tasks/engenharia/ciclo-de-vida/testar-promocao.md`.

```text
task  ──não cabe──>  workflow
```

### Script primeiro

Scripts e automações são a base da cadeia (decisão do Nobel em 21-10-2026). O
que um script resolve, um script resolve; o modelo entra onde há julgamento ou
exceção, e o operador humano onde a decisão é dele.

```text
script  ──exceção ou julgamento──>  modelo  ──decisão──>  operador
```

- O modelo prepara o ambiente para o script rodar (entradas, contexto, qual
  script), lê o resultado e trata a exceção. Não refaz à mão o que o script faz.
- Cálculo, comparação, validação, transformação, leitura de volta e
  reconciliação técnica são de script. Reconciliar é responsabilidade da engine
  (MAP-GA-03-G), não do modelo.
- O script nasce depois do primeiro passo à mão conferido (condição 1 de
  Script): o passo determinístico que ainda não rodou fica na task até lá.
- O motivo é custo e confiabilidade. Cada passo que o modelo refaz gasta tokens
  em toda execução e, no cliente, chamadas de API.

Regra local, coerente com a Logic plural da DR-02 (F-GA-02-08, MAP-GA-02-A) e
com a direção da Codifiability Frontier da DR-05 (DC-GA-095, DC-GA-096,
MAP-GA-05-D: empurrar A/B para o sistema, assistir C, deixar D/E com quem tem a
authority ou a relação); não adjudica a CT-GA-010.

### Task

Uma ação repetível, com resultado verificável. É task quando as quatro condições
valem:

1. Um executor do início ao fim.
2. Sem checkpoint externo durante a execução. Decisões técnicas, ramificações e
   verificações internas cabem na task, assim como uma confirmação antes de
   agir.
3. Cabe numa sessão. Espera curta, de minutos, não conta.
4. Termina num artefato ou estado que se confere (arquivo gravado, entidade lida
   de volta, entrada no registro).

Ação única ou exploratória não vira task: faça e, se repetir, crie.

Toda task e todo passo de workflow declaram `executor`, conforme "Chain of
command por ativo de codebase" em `~/dotfiles/docs/execution-hierarchy.md`.
Use `mecanismo` quando um script resolver a unidade inteira; `worker` para
execução delimitada com gate verificável; `chief` para definição, plano ou
julgamento; `human` para decisão reservada, gasto, publicação ou envio.

Worker e chief exigem `perfil`: `rapido`, `padrao`, `profundo` ou `macro`.
Worker usa `rapido` em leitura/resumo ou edição mecânica, `padrao` em escrita
com contrato e `profundo` em execução complexa já definida. Chief usa `padrao`
em julgamento delimitado e `profundo` em ambiguidade ou alto risco. `macro`
cobre leitura acima de 150k tokens, respeitada a política de dados do provedor.
O campo `mecanismo` aponta para arquivo existente: é obrigatório no executor
`mecanismo` e acompanha worker/chief quando o script só faz parte ou valida.
Não declarar modelos; usar o menor perfil com gate suficiente. O executor do
passo considera seu gate, inclusive aprovação humana, além da task citada.

Toda task declara o efeito:

- `read`: lê, calcula ou propõe; grava só o próprio artefato de saída.
- `write`: muda estado fora do próprio artefato (sistema externo, conta, quadro
  de tarefas, ativo governado da Elpis). Exige as seções Entradas, Pré-condições
  (com a autorização necessária antes da primeira mutação) e Action Contract.

O Action Contract da task (moldes v3, 21-10-2026) aplica à escrita dela o Action
Contract Gate da DR-03 (PG-GA-03-04): alvo, principal, right, risk tier,
writeback, side effects, postcondition, audit e reconciliação. Nenhuma escrita
da Elpis é Ontology Action enquanto o Action substrate não existe; por isso a
seção começa pela Natureza (escrita de engenharia ou escrita externa), que
qualifica o nome (PG-GA-02-04). Task `read` não tem Action Contract: Function
não muta estado (DC-GA-052).

### Workflow

No Léxico do programa, o workflow da Elpis é um Execution Workflow: orquestração
digital da Elpis. O processo do cliente é o Operational Workflow, onde a adoção
é julgada; não confundir os dois.

Quando a task não comporta o trabalho. Basta uma condição:

- Encadeia duas ou mais tasks, e a saída de uma é a entrada da outra com um gate
  entre elas.
- Tem checkpoint externo no meio: o Nobel ou um terceiro aprova antes de seguir.
- Troca de executor (agente A para agente B, Claude para Codex).
- Atravessa dias: espera de aprendizado, contagem periódica, prazo de terceiro.

Workflow é declarativo e conduzido pelo agente dono. Todo workflow tem DEFINE,
na pasta `define/` ao lado dele, com o mesmo id e ligado por `define_ref`, com
Clarity Score de pelo menos 12/15. A nota não compensa gate ausente: todo step
tem `gate` verificável e `on_fail`, e todo step que escreve fora da Elpis tem
autorização explícita antes da primeira mutação.

## Dono: agente

Agente não é degrau acima do workflow: é o papel dono de tasks e workflows que
compartilham contexto, ferramentas e limites. Toda task e todo workflow têm um
agente dono. A pergunta do dono vem depois do degrau:

1. Um agente existente cobre o papel? Ele é o dono.
2. Senão, cria-se agente novo quando há três ou mais tasks ou workflows do mesmo
   papel, com uso recorrente demonstrado ou previsto, e contexto ou limite em
   comum que reduz erro; ou quando uma responsabilidade exige limite próprio
   (por exemplo: o único que escreve numa conta).
3. Senão, fica com o agente mais próximo; o papel espera recorrência.

Um papel com uma task só é uma task. Persona sem tasks não é agente. Dividir
trabalho em arquivos para alcançar três tasks não cria um papel. Agente se
define por contrato, ferramentas e contexto, nunca por analogia a cargo: a
DC-GA-110 (DR-05) descarta agent classes espelhando FDE, Deployment Strategist
ou Product, e só reabre quando uma função operacional estável exigir contract,
tool e context próprios, independentemente do nome humano.

Agentes ficam flat em `.claude/agents/{papel}.md`, com a persona inline;
subpastas não são escaneadas. A integração consumida consta na seção
"Integrações" do agente e em `integrations` da task; `mcp_servers` no
frontmatter é ignorado.

Todo agente declara o envelope de authority (moldes v3, 21-10-2026):
legitimidade, execution principal, rights, scope, credencial e ceiling
(DC-GA-054 a 057). A identidade do agente não é principal, e ter tools não dá
authority. O ceiling compara o que a credencial alcança com o scope (`tools`
restrito é barreira, não reduz a credencial); VIOLADO se declara, com as
barreiras que existem fora do agente. O alcance do bloqueio por ceiling VIOLADO
está em `tasks/engenharia/ontologia/testar-authority.md`.

## Fora da execução

Estes ativos não executam: sustentam quem executa.

### KB

Conhecimento que condiciona decisão, fica estável por semanas e tem fonte.

- `quick-reference`: fatos e regras de consulta rápida (até 100 linhas).
- `concept`: modelo mental, o porquê (até 150 linhas).
- `pattern`: receita de execução validada (até 200 linhas).
- `reference`: documentação longa de consulta (sem limite), como o inventário de
  endpoints de uma plataforma.

Não é KB: o estado da semana, o dado bruto, a conclusão com número e o plano de
uma frente; esses ficam no workspace onde o trabalho acontece. Conteúdo de blog
ou agência entra com confiança abaixo de 0.85 até ser confirmado na documentação
oficial ou na prática. Conhecimento de plataforma (independe de cliente) e
aplicação num cliente são domínios separados.

Plataforma, na Elpis, é um sistema externo de terceiro (Meta Ads, Asaas,
Apollo), decisão do Nobel em 20-10-2026. Não é a "platform" da Palantir, que o
Léxico rejeita como categoria arquitetural da Orison: mesmo nome, função
diferente, por isso qualificado aqui (PG-GA-02-04).

### Script

Código que uma task chama. Três condições:

1. O passo já rodou à mão pelo menos uma vez e o resultado foi conferido.
2. Uma task o chama; script sem task que o use não é criado.
3. Roda por `python3` (biblioteca padrão e `python3-yaml`) ou shell, sem segredo
   no código: credencial só por nome de variável, via `secret-run`.

Há dois tipos:

- **Cálculo**: a mesma entrada dá sempre a mesma saída, sem julgamento.
- **Efeito externo**: wrapper de CLI ou API que lê ou escreve num sistema.
  Declara na docstring o efeito, o escopo que ele mesmo impõe (o que pode tocar)
  e como retomar com segurança; escrita lê de volta o que gravou.

Vive em `scripts/{topico}/` ou, quando pertence a uma skill, em `scripts/` da
skill.

### Skill

Método de como fazer um tipo de trabalho, com referências e scripts próprios,
usado por várias tasks e pelos dois runtimes. A task diz o quê; a skill diz
como. É raro: tente antes task mais pattern de KB. Vive em
`.claude/skills/{nome}/SKILL.md` e segue a spec agentskills.io.

### Command

A porta de entrada, gerada por `scripts/engenharia/sincronizar-commands.py`:

| Ativo    | Command                |
| -------- | ---------------------- |
| Agente   | `/agente:{papel}`      |
| Workflow | `/wf:{processo}`       |

Só agentes e workflows têm command. Tasks são citadas por path completo,
inclusive em `dependencies.tasks`, sem command próprio. O command de agente embute a lista das tasks e dos workflows de que ele
é dono: chamado sem pedido, o agente apresenta essas capacidades, com path de
task ou command de workflow. No mesmo passo,
o gerador reescreve o índice de ativos do `README.md` (bloco entre os marcadores
`ativos:inicio` e `ativos:fim`): ativos por agente, handoffs entre workflows,
KBs e scripts, por tópico. Nenhum dos dois se edita à mão.

O command de agente carrega o papel na conversa principal, para a operação
interativa. Carregar um papel não instancia o agente: o campo `tools` não é
aplicado e o limite do agente vira regra de conduta. Quem barra escrita nesse
modo são as permissões do runtime e os hooks. Subagente executado é outra coisa:
o runtime aplica `tools`; delegação isolada e só de leitura vale apenas para
agente cujo `tools` é de fato restrito à leitura.

## Decisão rápida

```text
É conhecimento, não ação? ─────────────────────────── sim ─> KB
  │ não
É cálculo ou wrapper já feito à mão? ──────────────── sim ─> script + task
  │ não
1 executor, sem checkpoint externo, verificável? ──── sim ─> task
  │ não
Encadeia, tem checkpoint, troca executor ou dias? ─── sim ─> workflow

Depois do degrau, o dono:
Um agente existente cobre o papel? ────────────────── sim ─> ele é o dono
  │ não
3+ tasks ou workflows recorrentes do mesmo papel? ─── sim ─> agente novo
  │ não
Fica com o agente mais próximo; o papel espera recorrência.
```

## Integração com sistemas externos

Uma integração (MCP, CLI ou API) entra na Elpis com sete peças, nesta ordem:

1. **Registro** em `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`: id,
   transporte, prefixo das tools, runtime em que existe, identidade executora
   (conta e credencial por nome), escopo de recursos, autoridade que aprova
   escrita, barreira, credential ceiling com evidência e task de validação. O
   ceiling compara o scope da credencial com a authority delegada, em todo uso,
   inclusive leitura (DC-GA-098). O validador exige evidência para DENTRO e
   VIOLADO, recusa task que declare ou use integração com ceiling VIOLADO e
   avisa com PENDENTE. Cada entrada é um External Binding (DC-GA-120): dono do
   sistema externo, binding steward e a evidência dos dois, sem default (decisão
   do Nobel em 24-10-2026).
2. **KB da capacidade funcional**, independente de cliente: referência rápida e
   adaptadores de fornecedor sob demanda, com comandos e efeito das escritas.
   Decisão do Nobel em 08-11-2026: organizar pelo trabalho natural da Orison,
   não pela marca da CLI. Inventário bruto é temporário; conhecimento útil é
   destilado. Uma CLI pode servir mais de uma função sem criar um agente por
   CLI.
3. **Pattern de aplicação**, quando há conta ou cliente: identificadores,
   decisão sobre cada default, o que continua manual.
4. **Barreira**: permissões do runtime (leitura liberada, escrita com
   confirmação, fora do escopo negado) e hook que só restringe. Mudar permissões
   e hooks é decisão do Nobel; o arquiteto propõe.
5. **Task de validação de conexão**: confere identidade, alvo, permissões e
   tools novas ainda não classificadas.
6. **Wrapper** de CLI ou API como script de efeito externo, quando a CLI não tem
   modo seguro (por exemplo, só comandos de leitura).
7. **Declaração** em cada task: `integrations: [{id}]`. Comando de CLI vai em
   código (inline ou bloco) para o validador detectar o uso; uso sem declaração
   é erro.

`integrations` é metadado: não instala a conexão nem concede autoridade. O que o
runtime não tem (o Codex sem um MCP, por exemplo) chega por arquivo exportado
com envelope de origem.

Na abstração de software, a ficha aprova o plano de credencial e o guarda.
O Nobel provisiona ou confirma a credencial mínima, ou faz o login nativo.
A rodada só encerra com guarda testado, ceiling DENTRO e conexão validada pela
task do operador. O procedimento fica em `ativar-binding`.

Pela decisão 2A do Nobel de 19-11-2026, a delegação registrada de conta própria
da Orison é no nível da conta. Credencial de conta inteira pode ficar DENTRO
com a seção do guarda `escrita-externa` do binding registrada, ativa e testada.
Operações reservadas exigem concessão do Nobel por uso, conforme
`INTEGRATION_CONTRACTS.yaml`. Para conta de cliente, a delegação comprovada do
cliente define o teto.

Escrita em sistema externo segue quatro regras:

- Plano aprovado antes da primeira mutação; confirmação própria para escrita
  imediata que mexe em dinheiro, entrega ou terceiros.
- Registro da mudança antes de escrever.
- A verdade é a leitura de volta, não a resposta da tool.
- Escrita que falhou nunca é repetida às cegas: primeiro se lê o sistema para
  saber o que entrou, e a diferença entre planejado e aplicado fica registrada.

## Proveniência

Todo ativo cita a fonte e destila; nunca copia verbatim. Ao promover algo de
outra filebase para a Elpis:

- registre em `artefatos/registro-de-ativos.md` a origem (caminho e data ou
  revisão da fonte), o escopo de validade e o teste realizado, com a evidência
  de `tasks/engenharia/ciclo-de-vida/testar-promocao.md` (recurrence, invariant,
  segundo alvo e, na fase final, lifecycle owner e comparação com as cópias
  paralelas que a Orison já mantém, DR-06), inclusive quando a promoção é
  recusada;
- regra de um cliente só vira regra geral com segunda ocorrência ou decisão do
  Nobel; até lá, fica como aplicação no domínio do cliente;
- fontes que se contradizem não se arbitram em silêncio: as duas versões ficam
  anotadas e a decisão vai ao Nobel;
- pesquisa e fonte externa informam, não autorizam: não liberam escrita nem
  mudam regra sozinhas;
- KB convertida de `~/Palantir` guarda a fonte Palantir; canon ratificado na
  Ontology em código entra como referência separada, e o delta revisa a
  destilação contra esse canon.

Material de cliente e material estratégico da Orison não vão para Worker restrito (agy);
quando a tarefa é elegível, entregue cópia mínima sem esses dados.

## Ordem de criação

Uma capacidade é planejada inteira, construída de baixo para cima e validada no
fechamento:

1. **Ficha**: unidades classificadas, com ids, donos e dependências, aprovada
   pelo Nobel (`tasks/elpis/criacao/classificar-ativo.md`).
2. **Construção**, cada camada referenciando a anterior: KB, script, task,
   workflow e DEFINE, agente. Durante a construção o validador pode acusar
   referências a unidades da mesma ficha que ainda não existem; o que vale é o
   fechamento.
3. **Fechamento**: commands por `scripts/engenharia/sincronizar-commands.py`,
   projeção Codex dos agentes (`node .codex/tools/convert-claude-agents.cjs`),
   recibo por unidade em `artefatos/registro-de-ativos.md` e
   `scripts/engenharia/validar-ativos.py --conferir-entrega FICHA` com zero
   erro. O mesmo verificador confere a base antes da construção. A ficha
   aprovada fixa destinos, descartes e pós-condições no formato de
   `classificar-ativo`. O condutor usa esses dois gates também na condução por
   command ou ao receber outro workflow. Uma ficha herdada sem o bloco exige
   correspondência com o escopo original e decisão sobre a versão completada
   antes de iniciar uma nova construção. Entregas encerradas recebem nota
   retroativa com a evidência disponível e suas lacunas.

O workflow `workflows/elpis/criacao/criar-capacidade.yaml` conduz essa
sequência; cada camada tem sua task (`tasks/engenharia/criar-*.md`). Validador
limpo prova consistência, não qualidade: o ativo se prova no primeiro uso real e
se ajusta pela falha observada.

## Convenções

- Nomes em kebab-case; o nome do arquivo é o `id` ou `name`.
- Datas em DD-MM-AAAA (19-10-2026) no texto. Nome de arquivo, campo de máquina
  (frontmatter, índice YAML, JSON) e export ficam em AAAA-MM-DD, que ordena.
- KB, task, workflow e script moram numa pasta de tópico de
  `artefatos/topicos.yaml`, escolhida pela função do ativo no loop do Gate A
  (MAP-GA-CC-A). Tópico não é departamento: não define dono nem autoridade, não
  substitui as quatro lentes (DC-GA-003), e o id continua único na Elpis.
  Agentes e commands não têm tópico. Departamento da Orison nunca aparece no
  path, no nome ou num campo; área de negócio fica no conteúdo. Tópico novo ou
  renomeado é decisão do Nobel.
- Dentro do tópico, o subtópico separa por função, no mesmo registro, e é pasta:
  `kb/{topico}/{subtopico}/`, `tasks/{topico}/{subtopico}/` e
  `workflows/{topico}/{subtopico}/`. A pasta é a fonte, sem campo no
  frontmatter; o id do domínio de KB é o do subtópico, e ids e commands não
  mudam. Subtópico nasce com a unidade que fixa a fronteira dele (F-GA-02-18);
  antes disso o ativo fica na pasta do tópico. Subtópico novo é decisão do
  Nobel.

## Ciclo de vida

Criar, usar, atualizar, depreciar.

- Atualizar não é recriar: leia o ativo vigente, corrija só o delta e preserve o
  que continua válido. A versão sobe no frontmatter; o git é o histórico.
- Depreciar: mova o arquivo para `artefatos/arquivo/`, registre o motivo no
  próprio arquivo, rode `scripts/engenharia/sincronizar-commands.py --podar` e
  anote no registro de ativos.
- Todo ativo é validado por `scripts/engenharia/validar-ativos.py` antes de ser
  dado como pronto.

Os três eixos (DR-06; decisão do Nobel em 24-10-2026). Todo ativo é um artifact
classificável por papel arquitetural × escopo semântico × lifecycle/stewardship
(DC-GA-113), sem dedução pelo lugar (PG-GA-06-01). A classificação por grupo,
com evidência, está em `artefatos/ativos/classificacao-tres-eixos.md`: a maior
parte dos ativos é Tooling/Deployment, Shared Orison Mechanism e Orison Shared
Lifecycle, com o `arquiteto-ativos` mantendo e o Nobel decidindo; o registro da
doutrina e os ativos da conversão e do AIOX são temporários; as projeções e os
commands dos runtimes são External Binding. A ficha da `classificar-ativo` diz o
grupo de cada unidade nova. O gatilho NOVO ocorreu com deployment técnico em
08-11-2026, sob a ficha aprovada pelo Nobel. Unidades NOVO declaram
`artifact-classification`, com `role`, `scope` e `lifecycle`: no frontmatter de
agente/task, no YAML de workflow, no registro do domínio de KB e na entrada do
binding. Os valores vêm do cartão de classificação; desconhecido fica
`SEM RESPOSTA`, sem fingir ownership. O validador confere forma, não semântica.
Ativos existentes continuam no grupo; não há migração geral de frontmatter.
Levar um artifact de escopo local a domain ou shared passa pela
`tasks/engenharia/ciclo-de-vida/testar-promocao.md`.

## Retenção de abstrações de CLI

Decisão do Nobel em 08-11-2026: dossiês de captura, análise e ficha vivem em
`artefatos/temporarios/<id>/`. Após incorporação aceita e validação, a task
`tasks/elpis/criacao/encerrar-abstracao-cli.md` remove automaticamente esse
conjunto pelo script de limpeza, sem nova confirmação. Não manter cópia em
`arquivo/`, KB ou outro dossiê. Persistem apenas ativos destilados e registro
compacto de origem, revisão, hash agregado, decisões e testes.

A limpeza é etapa obrigatória do Execution Workflow `abstrair-cli`, não um job
por idade: material em uso ou com cobertura pendente permanece para retomada.
Contratos, moldes, registros append-only e artifacts de cliente não são
descartáveis por essa regra. Não executar limpeza ampla de `artefatos/`.

## Planos de serviços

Decisão do Nobel em 09-11-2026: abstração de CLI inclui planos, limites e
cálculo incremental de valor. Priorizar o plano vigente e registrar restrições
por operação, quota, janela de rate limit e cobrança. A task
`avaliar-plano-servico` alimenta a ficha e o handoff de criação; o cálculo roda
em script. Preço publicado, plano declarado, saldo observado e authority são
evidências distintas.

O catálogo datado e as declarações da Orison ficam em
`artefatos/contracts/PLANOS_SERVICOS.yaml`. Mudança de plano comunicada reabre
verificação de limites e delta dos ativos; compra e ampliação de authority
continuam decisões separadas. Limites pendentes não viram ilimitados. Não há
sincronização automática com billing implementada.
