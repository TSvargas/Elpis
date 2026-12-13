# Registro de ativos

Uma entrada por capacidade criada, atualizada ou depreciada. Entrada nova no
fim; correção vira nota na própria entrada. O estado atual de cada ativo está no
próprio arquivo e em `python3 scripts/validar-ativos.py --listar`.

```text
## DD-MM-AAAA · {capacidade}
- Necessidade:
- Ativos: criados, atualizados, depreciados (paths)
- Origem: fonte de cada unidade promovida (caminho e data ou revisão); em
  promoção, recurrence, invariant, segundo alvo e lifecycle owner
  (`tasks/engenharia/ciclo-de-vida/testar-promocao.md`), também quando recusada
- Escopo de validade: onde a unidade vale (geral, plataforma, cliente)
- Teste: caso real ou sintético que a exercitou, e o resultado
- Revisão: quem revisou e o que mudou
- Validador: resultado
— [Autor · DD-MM-AAAA]
```

## 19-10-2026 · Camada de criação

- Necessidade: criar e manter os ativos de inteligência da Elpis com forma
  decidida por regra, antes da população a partir de outras filebases.
- Ativos criados: `artefatos/diretriz-de-criacao.md`,
  `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`, este registro,
  `.claude/agents/arquiteto-de-ativos.md`, `tasks/classificar-ativo.md`,
  `tasks/criar-kb.md`, `tasks/criar-script.md`, `tasks/criar-task.md`,
  `tasks/criar-workflow.md`, `tasks/criar-agente.md`,
  `workflows/criar-capacidade.yaml` e DEFINE, `scripts/ativos.py`,
  `scripts/validar-ativos.py`, `scripts/sincronizar-commands.py` e
  `scripts/testes/`.
- Ativos atualizados: moldes de task (`effect`, `integrations`, `command`,
  `argument-hint`), agente (`dependencies.workflows`, seção Integrações),
  workflow (estado em `workflows/.estado/`, gate e `on_fail` obrigatórios), KB
  (linha Fonte, datas DD-MM-AAAA), DEFINE e command; `WORKFLOW_CONTRACTS.yaml`
  (sem fallback para o AIOX, contrato de estado); conversor
  `.codex/tools/convert-claude-agents.cjs` (descrição em `>-`).
- Origem: `<repositório-anterior>/artefatos/diretriz-de-criacao.md`, `tasks/criar-*.md`,
  `tasks/classificar-ativo.md`, `workflows/criar-capacidade.yaml`,
  `.claude/agents/arquiteto-de-ativos.md` e `scripts/` (versões de 18-10-2026 e
  19-10-2026). Retirados: Meta Ads, espelho Trello, `.venv` e commands para todo
  ativo.
- Escopo de validade: geral (camada de criação da Elpis).
- Teste: no repositório anterior, bootstrap de 5 agentes, 37 tasks e 5 workflows com o
  validador em 0 erro (18-10-2026 e 19-10-2026). Na Elpis, casos sintéticos de
  `scripts/testes/` (ver Validador).
- Revisão: Codex, parecer independente (despacho `261019-190531-codex`).
  Acolhido: validação do conjunto no fechamento, gates e `agents` obrigatórios,
  leitura de `pending_domains` com `domains: {}`, contrato de integração,
  scripts com efeito externo, proveniência por unidade, Trello fora do núcleo,
  estado fora de `.aiox/`, correção do conversor Codex. Decisão do Claude,
  contestável: command sempre para agente e workflow; task só com
  `command: true`.
- Fechamento: commands `/agente:arquiteto-de-ativos` e `/wf:criar-capacidade`
  gerados e reconhecidos pelo Claude Code; projeção Codex do agente (descrição
  completa) e superfícies de paridade geradas pelos conversores de
  `.codex/tools/`; regra acrescentada na integração: o dono de cada task e o
  condutor de cada workflow listam o ativo nas próprias `dependencies`.
- Validador: `python3 scripts/validar-ativos.py` com 0 erro e 0 aviso (1 agente,
  6 tasks, 1 workflow); `scripts/testes/validar-ativos-teste.py` com 35 testes
  aprovados; `audit-codex-parity.cjs` OK.

— [Claude · 19-10-2026]

## 19-10-2026 · Command para toda task e saída do AIOX

- Necessidade: o Nobel decidiu que toda task tem command e que a base do AIOX
  sai do repositório antes da população.
- Ativos atualizados: diretriz (tabela de commands), molde de task e as seis
  tasks (sem o campo `command`), `criar-task`, `classificar-ativo`, DEFINE de
  `criar-capacidade`, agente `arquiteto-de-ativos` (limites de escrita),
  `WORKFLOW_CONTRACTS.yaml`, `scripts/` (command para toda task, sem exceção
  `aiox-*`) e testes; `AGENTS.md`, `ARCHITECTURE.md`, READMEs.
- Ativos criados: commands `/task:` das seis tasks e as superfícies Codex
  correspondentes.
- Removidos: `.aiox-core/`, agentes `aiox-architect`, `aiox-dev`, `aiox-devops`
  e `aiox-qa`, `.claude/commands/AIOX/`, `.claude/skills/AIOX/`,
  `.claude/hooks/`, `greet`, skills `architect-first`, `checklist-runner`,
  `coderabbit-review` e `tech-search`, e as projeções em `.codex/`. Ficaram
  `mcp-builder` e `skill-creator` (skills da Anthropic que vieram no mesmo
  pacote) e o husky.
- Origem: decisão do Nobel em 19-10-2026; instância do AIOX preservada em
  `~/AIOX/.aiox-core`.
- Escopo de validade: geral.
- Teste: `scripts/testes/validar-ativos-teste.py` com 35 testes aprovados.
- Validador: 0 erro e 0 aviso (1 agente, 6 tasks, 1 workflow, 8 commands);
  `audit-codex-parity.cjs` OK.

— [Claude · 19-10-2026]

## 19-10-2026 · Tópicos funcionais (crafting a new age)

- Necessidade: organizar a nova Elpis para o volume da conversão Palantir, com
  pastas intermediárias por tópico, por decisão do Nobel.
- Ativos criados: `artefatos/topicos.yaml` (conselho, comercial, campo,
  engenharia).
- Ativos movidos para `engenharia`: `tasks/engenharia/classificar-ativo.md` e
  `criar-*`, `workflows/engenharia/criar-capacidade.yaml` e DEFINE,
  `scripts/engenharia/` (ativos, validador, gerador de commands e testes).
- Ativos atualizados: inventário e validador (um nível de tópico registrado, id
  único na Elpis recusado antes de gerar commands, DEFINE no mesmo tópico e id,
  KB em `kb/{topico}/{dominio}/`, script fora de tópico recusado);
  `arquiteto-de-ativos` e `classificar-ativo` (escolha do tópico); diretriz,
  `AGENTS.md`, `ARCHITECTURE.md`, READMEs, moldes e `kb/_index.yaml` (campo
  `canon`); commands e projeções Codex regenerados; 7 shims legados de
  `.codex/prompts/` com paths antigos removidos.
- Origem: decisão do Nobel de 19-10-2026; divisão tirada do loop mestre do Gate
  A (`~/Palantir/conversao/closure-check.md`, MAP-GA-CC-A).
- Escopo de validade: geral (estrutura da Elpis).
- Teste: inventário idêntico antes e depois da migração (1 agente, 6 tasks, 1
  workflow, 8 commands, mesmos ids e commands).
- Revisão: Codex, revisão adversarial da proposta (despacho
  `261019-232614-codex`) e execução dos scripts (despacho
  `261019-234748-codex`). Acolhido: critérios de migração, estado de workflows
  sem tópico, commands flat justificados só pela estabilidade diante da troca de
  tópico.
- Validador: `python3 scripts/engenharia/validar-ativos.py` com 0 erro e 0
  aviso; `scripts/engenharia/testes/validar-ativos-teste.py` com 56 testes
  aprovados; `audit-codex-parity.cjs` OK. — [Claude Code · 19-10-2026]

## 20-10-2026 · Constituição (DR-00.1, piloto da conversão Palantir)

- Necessidade: converter a DR-00.1 do Gate A em ativos e validar o padrão de
  conversão antes da DR-01.
- Ativos criados: KB `constituicao` em `kb/conselho/constituicao/` (index,
  quick-reference, `abertos-na-origem.md` e os concepts `loop-causal`,
  `quatro-lentes`, `tres-unidades`, `resultado-como-produto`,
  `gates-constitucionais` e `metodo-do-gate`);
  `tasks/conselho/testar-simplicidade.md`, `verificar-completude.md` e
  `testar-afirmacao-estrutural.md`; agente `revisor-de-doutrina`; mapa
  `artefatos/conversao/dr-00.1.md`.
- Ativos atualizados: diretriz e `classificar-ativo` (agente, Execution
  Workflow, script ou integração externa nova passa pelo Simplicity Gate;
  workflow da Elpis definido como Execution Workflow); `arquiteto-de-ativos` e
  `classificar-ativo` com `kb_domains: [constituicao]`; `artefatos/topicos.yaml`
  (problema, benefício e owner do registro, lacuna apontada no teste).
- Origem: `~/Palantir/conversao/dr-00.1.md` (fechada em 19-09-2026, versão
  pós-Closure de 01-10-2026) e
  `~/Palantir/fontes/gate-a/gate-a-2026-10-01-fechado.md`; vocabulário do Léxico
  capturado em `~/Palantir/fontes/lexico/` (19-10-2026).
- Escopo de validade: geral (constituição da Orison). Canon na Ontology em
  código pendente.
- Teste: cobertura dos 31 IDs e 9 handoffs por grep (cada destino existe e cita
  o ID). As três tasks executadas pelo Codex em casos reais da própria Elpis:
  Simplicity Gate sobre `topicos.yaml` → ADIAR (sem problema pagador, mínimo e
  owner documentados; corrigido no arquivo); Completeness Check sobre a
  estrutura por tópico → incompleto (manutenção, custo, uso e feedback ainda sem
  evidência); Structural Claim Gate sobre "tópico não é departamento" → não apta
  como afirmação de funcionamento (norma do Nobel; falta execução e resultado).
  As sete ambiguidades achadas viraram regra nas tasks (benefício esperado,
  precedência do veredito, escopo desenho × operação, norma × afirmação
  empírica, evidência incompleta, autoverificação).
- Revisão: Codex, mapa independente e revisão adversarial da proposta
  (`261019-232614-codex`) e revisão de fidelidade (`261020-000500-codex`,
  redespacho do `261020-000029-codex`, interrompido). Acolhido tudo; detalhe no
  mapa da unidade.
- Validador: `python3 scripts/engenharia/validar-ativos.py` com 0 erro e 0 aviso
  (2 agentes, 9 tasks, 1 workflow, 1 KB); 56 testes aprovados;
  `audit-codex-parity.cjs` OK. — [Claude Code · 20-10-2026]

## 20-10-2026 · Índice de ativos, greeting dos agentes e cobertura da conversão

- Necessidade: seguir o padrão do repositório anterior (ativos listados para o Nobel e
  agentes que citam as capacidades no greeting), pedido do Nobel, retroativo e
  padrão para as próximas DRs; e trocar a conferência manual de cobertura do
  piloto por um script.
- Ativos criados: `README.md` (atalhos e bloco gerado `ativos:inicio` …
  `ativos:fim`); `scripts/engenharia/verificar-cobertura.py`;
  `tasks/engenharia/verificar-cobertura.md` (intermediária, sai com os mapas).
- Ativos atualizados: `scripts/engenharia/sincronizar-commands.py` (índice do
  README e lista de capacidades embutida no command de cada agente); testes;
  `scripts/README.md`; `arquiteto-de-ativos` (dono da nova task); diretriz,
  `AGENTS.md`, `ARCHITECTURE.md`, molde de agente e `criar-capacidade`
  (fechamento atualiza commands, greeting e índice).
- Origem: `<repositório-anterior>/scripts/sincronizar-commands.py` (funções `indice`,
  `linha`, `titulo`, `atualizar_readme`) e `<repositório-anterior>/README.md`, versão de
  19-10-2026; o script de cobertura reproduz a conferência manual da DR-00.1.
- Escopo de validade: geral (camada de criação). O script e a task de cobertura
  valem só durante a conversão Palantir.
- Teste: 66 testes aprovados; cobertura da DR-00.1 com 31 IDs, 9 handoffs e 0
  erro; contagem de IDs definidos por tipo idêntica à linha "Conteúdo" do
  `~/Palantir/README.md` nas oito unidades do Gate A, e 82 IDs na DR-07.
- Revisão: Codex, execução (despacho `261020-002000-codex`); o Kilo, acionado
  por ele em diretório isolado só com exemplos fictícios, não entregou nada.
  Observação: a DR-03 tem cinco handoffs `DR-XX` e um sexto "Implementação
  pós-Gate", que o mapa da DR-03 terá de tratar.
- Validador: 0 erro e 0 aviso; `audit-codex-parity.cjs` OK. — [Claude Code ·
  20-10-2026]

## 20-10-2026 · Doutrina (DR-01)

- Necessidade: converter a DR-01 do Gate A (Doutrina e Teoria da Empresa).
- Ativos criados: KB `doutrina` em `kb/conselho/doutrina/` (index,
  quick-reference, `abertos-na-origem.md` e os concepts `selection-function`,
  `doutrina-como-decisao`, `teoria-da-empresa`, `expansao-em-dois-eixos`,
  `software-e-trabalho-humano` e `horizonte-longo`);
  `tasks/comercial/avaliar-problema-conta.md`,
  `tasks/conselho/testar-doutrina.md`, `tratar-excecao-doutrina.md`,
  `testar-aposta-longa.md`, `tasks/campo/avaliar-trabalho-humano.md`; registro
  provisório `artefatos/decisoes-doutrina.md` (decisão do Nobel em 20-10-2026);
  mapa `artefatos/conversao/dr-01.md`.
- Ativos atualizados: `revisor-de-doutrina` v2 (constituição e doutrina, 8
  tasks); mapa da DR-00.1 (handoff DR-01 recebido; HP-GA-001 segue aberta, e
  destinos com path a partir da raiz).
- Origem: `~/Palantir/conversao/dr-01.md` (fechada em 26-09-2026); Léxico em
  `~/Palantir/fontes/lexico/` (19-10-2026).
- Escopo de validade: geral (doutrina da Orison). Canon na Ontology em código
  pendente.
- Teste: cobertura de 61 IDs, 9 handoffs e 117 destinos, 0 erro. As cinco tasks
  executadas pelo Codex: Selection Gate sobre cliente externo × leads Meta Ads →
  PENDENTE (cinco vetos sem evidência: economia do mercado, observabilidade do
  resultado, acesso a dados, capacidade de mudança e capacidade econômica da
  conta), com primeiro loop candidato; Doctrine Reality Test sobre a regra de
  Simplicidade do Nobel → NARRATIVA (falta condição de falsificação ou revisão e
  compromisso de custo; a instrução continua valendo); Long-Horizon Bet Gate
  sobre a conversão integral do Programa Palantir → NÃO SUSTENTAR (faltam
  orçamento, condição de encerramento e data de revisão); exceção sintética de
  veto de sponsor → entrada incompleta sem rationale; aprovação da ficha pelo
  Nobel → PERMANECE HUMANO (preparação candidata a avaliação separada). As
  ambiguidades viraram regra nas tasks: NÃO AVALIADO depois de um veto, critério
  de "suficiente" explícito, condição de revisão assumida pelo responsável, nada
  criado como compromisso pelo executor, rationale obrigatório, avaliação por
  parte da atividade.
- Revisão: Codex, revisão adversarial de fidelidade (`261020-003315-codex`), sem
  achado grave; acolhido tudo, detalhe no mapa.
- Validador: 0 erro e 0 aviso (2 agentes, 15 tasks, 1 workflow, 2 KBs);
  `audit-codex-parity.cjs` OK. — [Claude Code · 20-10-2026]

## 20-10-2026 · Subtópicos

- Necessidade: separar os ativos por função dentro de cada tópico (pedido do
  Nobel, aprovado na ficha da DR-02).
- Ativos atualizados: `artefatos/topicos.yaml` v1.1 com `subtopicos` em Conselho
  (`constituicao`, `doutrina`) e Engenharia (`criacao`, `conversao`); campo
  `subtopico` nas 13 tasks e no workflow desses tópicos; moldes de task e
  workflow; `classificar-ativo`, `criar-task`, `criar-workflow`, `criar-kb`;
  `validar-ativos.py`, `ativos.py`, `sincronizar-commands.py` e a suíte de
  testes; diretriz, `AGENTS.md`, `ARCHITECTURE.md` e os READMEs de `kb/`,
  `tasks/`, `workflows/` e `scripts/`.
- Regras: a KB de um subtópico vive em `kb/{topico}/{subtopico}/`, com o id do
  domínio igual ao do subtópico; o campo é opcional, e sem ele num tópico que já
  registrou subtópicos o validador avisa. Subtópico nasce com a unidade que fixa
  a fronteira (F-GA-02-18): Comercial e Campo ainda não têm.
- Origem: decisão do Nobel em 20-10-2026.
- Escopo de validade: geral (organização da Elpis).
- Teste: Simplicity Gate (`testar-simplicidade`) → PROSSEGUIR com o campo; pasta
  por subtópico ADIAR, com gatilho de 12 ativos do mesmo tipo numa pasta de
  tópico ou atrito relatado pelo Nobel. Suíte com 72 testes OK.
- Validador: 0 erro e 0 aviso; `audit-codex-parity.cjs` OK. — [Claude Code ·
  20-10-2026]

## 20-10-2026 · Arquitetura (DR-02)

- Necessidade: converter a DR-02 do Gate A (Taxonomia e Evolução das
  Plataformas).
- Ativos criados: KB `arquitetura` em `kb/engenharia/arquitetura/` (index,
  quick-reference, `abertos-na-origem.md` e os concepts `loop-funcional`,
  `logica-e-ia`, `sistema-convergente`, `composicao-vertical`, `promocao`,
  `tipo-e-ciclo-de-vida` e `nomes-e-fronteiras`); tasks
  `tasks/engenharia/testar-nova-camada.md`, `testar-promocao.md`,
  `testar-composicao-vertical.md` e `testar-nome-fronteira.md`, no subtópico
  `arquitetura`; agente `revisor-de-arquitetura` (só leitura); mapa
  `artefatos/conversao/dr-02.md`.
- Ativos atualizados: subtópico `arquitetura` em `artefatos/topicos.yaml`;
  diretriz de criação e `classificar-ativo` chamam os gates da DR-02 (camada ou
  módulo de topo, nome, promoção) e qualificam "plataforma" como sistema externo
  de terceiro (decisão do Nobel em 20-10-2026); cabeçalho deste registro com a
  evidência de promoção, inclusive recusa; `AGENTS.md`, `ARCHITECTURE.md` e
  "Comece por aqui" do `README.md`; mapas da DR-00.1 e da DR-01 com o handoff
  DR-02 recebido (HP-GA-001, HP-GA-003 e HP-GA-005 seguem abertas).
- Origem: `~/Palantir/conversao/dr-02.md` (fechada em 28-09-2026, versão
  pós-Closure); Léxico em `~/Palantir/fontes/lexico/` (19-10-2026).
- Escopo de validade: geral (arquitetura da Orison e organização da Elpis).
  Canon na Ontology em código pendente.
- Teste: Simplicity Gate do agente novo → PROSSEGUIR (estender o
  `revisor-de-doutrina` deixaria nome e contrato errados; dar os gates ao
  `arquiteto-de-ativos` o faria julgar as próprias propostas; owner do custo: o
  Nobel decide, o arquiteto mantém). Cobertura de 75 IDs, 7 handoffs e 138
  destinos, 0 erro. As tasks executadas pelo Codex: pastas de subtópico → fora
  do escopo do gate de camada (virou o veredito NÃO APLICÁVEL); `elpis-core` →
  NÃO CRIAR por evidência insuficiente, sem revogar a decisão de construir (a
  proposta precisa trazer constraint, contract e owner quando a construção
  começar); `verificar-cobertura.py` → TOOLING INTERNO; diretriz de criação
  vinda do repositório anterior, em avaliação retrospectiva → evidência incompleta
  (lifecycle owner e custo de manutenção não registrados), pendência levada ao
  Nobel; oferta sintética para clínicas odontológicas → composição proposta, sem
  inventário do que já existe; subtópico "interfaces" → ADIAR O NOME;
  "capacidade" × capability → QUALIFICAR, sem renomear `criar-capacidade`.
- Revisão: Codex, revisão adversarial de fidelidade (`261020-223817-codex`), sem
  achado grave; acolhido tudo, detalhe no mapa.
- Validador: 0 erro e 0 aviso (3 agentes, 19 tasks, 1 workflow, 3 KBs);
  `audit-codex-parity.cjs` OK; suíte com 72 testes OK. — [Claude Code ·
  20-10-2026]

## 20-10-2026 · Lifecycle owner da diretriz de criação

- Necessidade: a avaliação retrospectiva da promoção da diretriz de criação,
  vinda do repositório anterior (`testar-promocao`, revisão do Codex de 20-10-2026),
  encontrou evidência incompleta: lifecycle owner e custo de manutenção não
  registrados.
- Ativos atualizados: `artefatos/diretriz-de-criacao.md` (linha de lifecycle
  owner); `arquiteto-de-ativos` v2 (assume a diretriz).
- Origem: decisão do Nobel em 20-10-2026.
- Escopo de validade: geral.
- Evidência de promoção (retrospectiva; a promoção de 19-10-2026 continua):
  recurrence em dois contextos, o cliente externo e a Elpis; invariant nas regras de
  classificação e criação, sem Meta Ads, espelho Trello nem paths do cliente;
  segundo alvo na Elpis, por uso documentado (três unidades da conversão criadas
  por ela); lifecycle owner `arquiteto-de-ativos`; custo de manutenção por delta
  quando uma unidade da conversão ou decisão do Nobel muda regra de criação, sem
  estimativa numérica.
- Validador: 0 erro e 0 aviso. — [Claude Code · 20-10-2026]

## 21-10-2026 · Ontology (DR-03)

- Necessidade: converter a DR-03 do Gate A (Ontology como Representação e
  Execução), a primeira costura da Elpis com a Ontology.
- Ativos criados: subtópico `engenharia/ontologia`; KB `ontologia` em
  `kb/engenharia/ontologia/` (index, quick-reference, `abertos-na-origem.md` e
  os concepts `protocolo`, `mecanica-e-semantica`, `linguagem-primitiva`,
  `estado-e-fonte`, `function-e-action`, `authority`, `reconciliacao`,
  `historico-e-ciclo-de-vida` e `engine-e-toolchain`); Template v0 em
  `artefatos/templates/ontologia/` (README e os cartões `object-type`,
  `state-contract`, `action-contract`, `authority-contract` e `mudanca`); tasks
  `tasks/engenharia/testar-admissao-object.md`, `testar-state-contract.md`,
  `testar-function-action.md`, `testar-action-contract.md`,
  `testar-authority.md`, `testar-reconciliacao.md` e
  `testar-mudanca-ontology.md`; mapa `artefatos/conversao/dr-03.md`.
- Ativos atualizados: `revisor-de-arquitetura` v2 (11 tasks, KB `ontologia`);
  mapas da DR-00.1, DR-01 e DR-02 com o handoff DR-03 recebido (HP-GA-003,
  HP-GA-010, HP-GA-011, HP-GA-014, GP-GA-012 e GP-GA-013 seguem abertos);
  `abertos-na-origem.md` das KBs da DR-01 e da DR-02 com "Observação da
  conversão" separada do estado na origem; `ARCHITECTURE.md` §3, §5 e §11;
  "Comece por aqui" do `README.md`.
- Origem: `~/Palantir/conversao/dr-03.md` (fechada em 29-09-2026, versão
  pós-Closure); Léxico em `~/Palantir/fontes/lexico/` (19-10-2026).
- Escopo de validade: geral (protocolo da Ontology). Canon na Ontology em código
  pendente; cartões preenchidos pertencem ao deployment, nunca à KB.
- Decisões do Nobel em 21-10-2026: costura só por leitura no sistema de
  arquivos, canal Local REST API with MCP fora até a DC-GA-145; moldes v3 numa
  unidade depois da DR-03; a Elpis é a toolchain que vai construir e atualizar a
  Ontology em código, testando bridge e credential ceiling na prática.
- Teste: cobertura de 93 IDs, 5 handoffs e 238 destinos, 0 erro. As sete tasks
  executadas pelo Codex sobre o loop interno de cobranças da Orison no Asaas
  (documental, sem chamar o Asaas): Object Type "Cobrança" → NÃO MODELAR AINDA
  (chave estável sem evidência); "status de pagamento" → INCOMPLETO;
  `avaliar-problema-conta` → FUNCTION; `tratar-excecao-doutrina` → DIVIDIR;
  "agente cria cobrança no Asaas" → INCOMPLETA, tier não definido; authority com
  a chave da conta → posse da chave não é authority, ceiling sem evidência;
  reconciliação → NÃO DECLARADA no desenho e PENDENTE depois da execução
  sintética; renomear para "Recebível" → NÃO SEGUIR. As ambiguidades viraram
  regra nas tasks (ver o mapa).
- Revisão: Codex, revisão adversarial de fidelidade (`261021-104912-codex`):
  três achados altos, quatro médios e um baixo, todos acolhidos; parecer sobre a
  costura (`261020-225728-codex`) acolhido na ficha.
- Validador: 0 erro e 0 aviso (3 agentes, 26 tasks, 1 workflow, 4 KBs);
  `audit-codex-parity.cjs` OK; suíte com 72 testes OK. — [Claude Code ·
  21-10-2026]

## 21-10-2026 · Subtópicos como pasta

- Necessidade: navegar as tasks por subtópico (pedido do Nobel em 21-10-2026);
  Engenharia tinha 18 tasks numa pasta só. Os dois gatilhos registrados na
  decisão de 20-10-2026 ocorreram (mais de 12 ativos do mesmo tipo e atrito
  relatado pelo Nobel).
- Ativos atualizados: 25 tasks e o workflow `criar-capacidade` (com o DEFINE)
  movidos para `tasks/{topico}/{subtopico}/` e
  `workflows/{topico}/{subtopico}/`, sem o campo `subtopico`; ids e commands
  iguais. Comercial e Campo seguem sem subtópico. Paths reescritos nos agentes,
  KBs, mapas de conversão, cartões, diretriz e documentos; as entradas antigas
  deste registro guardam os paths da época. `ativos.py`, `validar-ativos.py`,
  `sincronizar-commands.py` e a suíte (73 testes) passam a ler o subtópico da
  pasta: campo `subtopico` é erro, pasta de subtópico não registrado é erro,
  ativo na pasta do tópico que já tem subtópicos é aviso, `define` é nome
  reservado. Moldes de task, workflow, DEFINE, agente e command; `topicos.yaml`
  v1.2; `AGENTS.md`, `ARCHITECTURE.md`, READMEs de `tasks/`, `workflows/` e
  `scripts/`.
- Recusado: pasta por handoff entre tópicos para workflows. Um workflow pertence
  a um tópico; o handoff já é o campo `handoffs` com contrato em
  `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`.
- Origem: decisão do Nobel em 21-10-2026.
- Escopo de validade: geral (organização da Elpis).
- Teste: inventário com as 26 tasks nas pastas certas; cobertura das DR-00.1 a
  03 com 0 erro depois da reescrita dos paths.
- Validador: 0 erro e 0 aviso; `audit-codex-parity.cjs` OK. — [Claude Code ·
  21-10-2026]

## 21-10-2026 · Moldes v3, script primeiro e handoffs no índice

- Necessidade: levar os contracts da DR-03 aos ativos da Elpis que mudam estado
  (unidade aprovada pelo Nobel para depois da DR-03); registrar a regra "script
  primeiro"; listar os handoffs entre workflows no `README.md`.
- Ativos atualizados:
  - moldes de task e de agente v3: seção `## Action Contract` nas tasks `write`
    (onze campos: os dez itens do PG-GA-03-04 e a Natureza) e
    `## Envelope de authority` em todo agente (legitimidade, principal, rights,
    scope, credencial e ceiling);
  - retrofit das tasks `criar-kb`, `criar-script`, `criar-task`,
    `criar-workflow`, `criar-agente`, `testar-aposta-longa` e
    `tratar-excecao-doutrina` (v2), da `classificar-ativo` (v2) e dos agentes
    `arquiteto-de-ativos`, `revisor-de-doutrina` e `revisor-de-arquitetura`
    (v3); `testar-authority` v2, com o alcance do bloqueio por ceiling;
  - `validar-ativos.py`: exige as duas seções e os campos, recusa Action
    Contract em task `read`, lê só o Markdown efetivo (sem comentário nem bloco
    de código), recusa contrato de handoff duplicado ou com
    `from_workflow`/`to_workflow` diferentes do handoff;
    `sincronizar-commands.py` gera a seção Handoffs do índice; suíte com 77
    testes;
  - diretriz de criação ("Script primeiro", Action Contract, envelope),
    `AGENTS.md`, `ARCHITECTURE.md` §4, §5 e §7, READMEs de `tasks/` e
    `workflows/`, DEFINE do `criar-capacidade` e o "Na Elpis" dos concepts
    `function-e-action` e `authority`.
- Gate de nome (PG-GA-02-04), aplicado em linha: "Action Contract" na task →
  QUALIFICAR pela Natureza (escrita de engenharia ou externa), porque nenhuma
  escrita da Elpis é Ontology Action; "Authority" no agente → QUALIFICAR como
  "Envelope de authority", para não sugerir que o agente detém authority
  (DC-GA-057).
- Evidência para a HP-GA-021, que segue aberta: os dez itens transferem para as
  escritas de engenharia; o credential ceiling não. Os três agentes declaram
  ceiling VIOLADO (a credencial é a da sessão), compensado por barreiras fora do
  agente; a Elpis pede ficha aprovada até em escrita LOW, acima do que a
  DC-GA-056 exige.
- Origem: decisões do Nobel em 21-10-2026 (moldes v3, script primeiro, lista de
  handoffs); `~/Palantir/conversao/dr-03.md`; Léxico de 19-10-2026.
- Escopo de validade: geral (moldes e validador da Elpis).
- Teste: validador nos ativos reais com as seções novas; cobertura das DR-00.1 a
  03 com 0 erro.
- Revisão: Codex, revisão adversarial (`261021-132324-codex`): um achado alto
  (`criar-script` mandava rodar wrapper de escrita na conferência), seis médios
  e dois baixos, todos acolhidos. No baixo do índice, o gerador mostra o handoff
  malformado como inválido em vez de bloquear, porque roda durante a construção;
  o validador bloqueia o fechamento.
- Validador: 0 erro e 0 aviso; `audit-codex-parity.cjs` OK. — [Claude Code ·
  21-10-2026]

## 21-10-2026 · Ontologista e nomes curtos

- Necessidade: concentrar tudo de Ontology num agente só e encurtar nomes sem
  perder o sentido (pedido do Nobel em 21-10-2026).
- Ativo criado: agente `ontologista` (v1), dono das sete tasks de gate da DR-03
  em `tasks/engenharia/ontologia/` e `primary_agent` da KB `ontologia`.
- Ativos atualizados:
  - `revisor-arquitetura` v4, só com os quatro gates da DR-02 e sem a KB
    `ontologia`;
  - renomeados, com id e command novos: `arquiteto-de-ativos` →
    `arquiteto-ativos`, `revisor-de-doutrina` → `revisor-doutrina`,
    `revisor-de-arquitetura` → `revisor-arquitetura`,
    `testar-afirmacao-estrutural` → `testar-afirmacao`,
    `testar-composicao-vertical` → `testar-vertical`, `testar-nome-fronteira` →
    `testar-nome`, `testar-nova-camada` → `testar-camada`,
    `tratar-excecao-doutrina` → `tratar-excecao`, `testar-aposta-longa` →
    `testar-aposta`; versão sobe nos ativos renomeados e nas sete tasks de
    Ontology;
  - referências reescritas em agentes, tasks, KBs, mapas de conversão, diretriz,
    `AGENTS.md`, `ARCHITECTURE.md`, `README.md` e `topicos.yaml`; as entradas
    antigas deste registro guardam os nomes da época;
  - `.codex/` regenerado do zero: os conversores não apagam saída antiga, e
    saíram também shims órfãos da mudança para subtópicos.
- Nomes (PG-GA-02-04):
  - `ontologista` nomeia o papel pela especialidade, sem sugerir authority;
    "administrador-ontologia" colidia com o right ADMIN do envelope;
  - agentes passam a papel-objeto sem preposição;
  - tasks perdem a palavra que o gate já carrega. As de Ontology ficam como
    estão, porque encurtá-las deixava o id ambíguo na Elpis.
- Simplicity Gate do `ontologista`, aplicado em linha: PROSSEGUIR.
  - Função: os gates da DR-03 com contexto próprio (KB e cartões).
  - Mínimo: agente só de leitura que herda as tasks existentes.
  - Problema pagador: um revisor com onze tasks de dois domínios, e a decisão do
    Nobel.
  - Owner do custo: `arquiteto-ativos`.
  - Benefício: menos contexto por chamada e fronteira de papel clara.
- Origem: decisão do Nobel em 21-10-2026.
- Escopo de validade: geral (organização da Elpis).
- Teste: inventário com 4 agentes e 26 tasks; nenhum nome antigo fora deste
  registro; cobertura das DR-00.1 a 03 com 0 erro.
- Validador: 0 erro e 0 aviso; `audit-codex-parity.cjs` OK; suíte com 77 testes
  OK. — [Claude Code · 21-10-2026]

## 21-10-2026 · Implantação (DR-04)

- Necessidade: converter a DR-04 do Gate A (Anatomia de uma Implantação), o
  deployment lifecycle do first loop ao feedback, misturando Campo e Engenharia.
- Ativos criados:
  - subtópico `campo/implantacao` (`topicos.yaml` v1.3);
  - KB `implantacao` em `kb/campo/implantacao/`: index, quick-reference,
    `abertos-na-origem.md`, os concepts `loop-operacional`, `first-loop`,
    `cobertura-institucional`, `representacao-e-logica`, `acao-operacional`,
    `production`, `adoption`, `outcome`, `tempo-e-bootstrap`, `tres-sistemas` e
    `macro-e-implantacao`, e o pattern `conduzir-implantacao`;
  - cartões em `artefatos/templates/implantacao/`: README,
    `first-loop-contract`, `actor-coverage`, `adoption-evidence` e
    `outcome-evidence`;
  - tasks `testar-first-loop`, `testar-atores`, `testar-prontidao-build`,
    `testar-mudanca-operacional`, `testar-prontidao-live`, `testar-adoption` e
    `testar-outcome` em `tasks/campo/implantacao/`, e `testar-revalidacao` em
    `tasks/engenharia/ontologia/`;
  - agente `revisor-implantacao` (v1); mapa `artefatos/conversao/dr-04.md`.
- Ativos atualizados:
  - `ontologista` v2 (`testar-revalidacao`, KB `implantacao`);
  - `testar-admissao-object` v3 e o concept `linguagem-primitiva`, com a regra
    Ontology grows by loop (DC-GA-073, F-GA-04-04);
  - quick-reference da KB `ontologia`;
  - mapas da DR-00.1 a 03 com o handoff DR-04 recebido; `abertos-na-origem` das
    KBs `constituicao` e `ontologia` com a observação sobre HP-GA-002,
    HP-GA-004, CT-GA-001 e GP-GA-018, que seguem abertos;
  - `kb/_index.yaml`, `ARCHITECTURE.md` (§3 e §5) e o "Comece por aqui" do
    `README.md`.
- Origem: `~/Palantir/conversao/dr-04.md` (fechada em 30-09-2026, edição de
  01-10-2026); Léxico em `~/Palantir/fontes/lexico/` (19-10-2026). O Closure
  Check entra só como observação de compatibilidade (DC-GA-141, 146, 147,
  CT-GA-041, WI-GA-01), sem converter os IDs dele.
- Escopo de validade: geral (deployment lifecycle). Canon na Ontology em código
  pendente; cartões preenchidos pertencem ao deployment, nunca à KB.
- Decisões do Nobel em 21-10-2026:
  - subtópico `campo/implantacao` e agente `revisor-implantacao`;
  - revalidação semântica e DC-GA-073 com o `ontologista`;
  - adoption com o mesmo peso de outcome: concept e cartão próprios;
  - condução manual pelo pattern; Execution Workflow depois do primeiro loop
    real, interno ou de cliente;
  - mudança no molde de workflow (DC-GA-080) adiada até o primeiro Execution
    Workflow que tocar um Operational Workflow; a obrigação de mapping já vale;
  - `avaliar-trabalho-humano` fica no `revisor-doutrina` até a DR-05; o aviso do
    validador sobre a raiz de `campo` é esperado;
  - ensaio documental no loop interno de cobranças da Orison.
- Simplicity Gate do `revisor-implantacao`, em autoverificação: PROSSEGUIR.
  Função: os sete gates do lifecycle com contexto de Campo. Mínimo: agente só de
  leitura. Problema pagador: sem dono de Campo, os gates iriam para revisor de
  outro domínio. Owner do custo: `arquiteto-ativos`. Benefício: contexto isolado
  e fronteira clara com o `ontologista`.
- Teste: cobertura de 90 IDs, 6 handoffs e 196 destinos, 0 erro; DR-00.1 a 03
  seguem com 0 erro.
  - Ensaio documental do Codex (`261021-142859-codex`) com dados FICTÍCIOS:
    "Triagem matinal de cobranças vencidas", caminho humano por processo
    institucional, o Nobel em quatro funções declaradas.
  - Os bloqueios centrais funcionaram nas sete variações: função órfã, threshold
    tardio, baseline ausente, planilha que neutraliza, recomendação sem caminho,
    gatilho de revalidação e operator da Orison em cliente externo.
  - As ambiguidades viraram regra: veredito SEM CAMINHO; alcance de RECUSAR;
    pendências depois de REVALIDAR; início do build como referência no First
    Loop Contract; threshold operacional × success threshold.
  - O ensaio prova preenchibilidade e detecção de faltas, não operação real.
- Revisão:
  - parecer adversarial sobre a ficha (`261021-140001-codex`): dois altos e
    cinco médios acolhidos; divergência mantida no cartão `adoption-evidence`;
  - revisão de fidelidade (`261021-142901-codex`): dois altos (lógica validada
    além da fronteira Function/Action; caminho humano sem Action técnica no
    item 7) e três médios (fechamento Falsified só com o veredito da task;
    adoption como na fonte; marcas do Léxico e workflow qualificado), todos
    acolhidos;
  - dois achados parciais da primeira tentativa, que foi cortada por erro no
    `--limite`, também acolhidos: exceção do loop interno em todas as tasks e
    regras explícitas de veredito.
- Validador: 0 erro e 1 aviso esperado (5 agentes, 34 tasks, 1 workflow, 5 KBs);
  `audit-codex-parity.cjs` OK; suíte com 77 testes OK. — [Claude Code ·
  21-10-2026]

## 21-10-2026 · Funções de campo (DR-05)

- Necessidade: converter a DR-05 do Gate A (FDE e Aprendizado Campo → Core): o
  Field System que substitui `Elpis = FDE`, a fronteira cliente × humano Orison
  × sistema Orison, codificabilidade, aprendizado de campo, promoção seletiva,
  operação pelo cliente e credential ceiling.
- Ativos criados:
  - subtópico `campo/funcoes` (`topicos.yaml` v1.4);
  - KB `funcoes` em `kb/campo/funcoes/`: index, quick-reference,
    `abertos-na-origem.md` e os concepts `sistema-de-campo`,
    `cliente-humano-sistema`, `codificabilidade`, `aprendizado-de-campo`,
    `promocao-seletiva` e `operacao-pelo-cliente`;
  - tasks `testar-aprendizado` e `testar-operacao-cliente` em
    `tasks/campo/funcoes/`;
  - cartão `artefatos/templates/implantacao/field-learning-record.md`;
  - mapa `artefatos/conversao/dr-05.md`.
- Ativos atualizados:
  - `testar-atores` v2 (PG-GA-05-01) e o cartão `actor-coverage` v2, com a seção
    "Funções de campo";
  - `avaliar-trabalho-humano` v2, movida para `tasks/campo/funcoes/` e para o
    `revisor-implantacao`, com o Codifiability Gate (PG-GA-05-02);
  - `testar-promocao` v2: origem de campo pelo PG-GA-05-04 e trace do
    PG-GA-05-06; candidatura de campo sem exigir lifecycle owner;
  - `testar-authority` v4, o cartão `authority-contract` e o concept `authority`
    com a DC-GA-098;
  - `revisor-implantacao` v2 (10 tasks; KBs `implantacao`, `funcoes`,
    `doutrina`) e `revisor-doutrina` v5;
  - `INTEGRATION_CONTRACTS.yaml` v2 e `validar-ativos.py`: `ceiling` e
    `ceiling_evidence` por integração; erro para task que declare ou use
    integração com ceiling VIOLADO e para uso detectado sem declaração; aviso
    com PENDENTE;
  - diretriz (DC-GA-110 no critério de agente; Codifiability Frontier em "Script
    primeiro"; ceiling na integração), `AGENTS.md`, `ARCHITECTURE.md`, pattern
    `conduzir-implantacao`, README dos cartões, First Loop Contract e o "Comece
    por aqui" do `README.md`;
  - mapas da DR-00.1 a 04 com o handoff DR-05 recebido; `abertos-na-origem` das
    KBs `doutrina`, `arquitetura`, `ontologia` e `implantacao` com a observação
    sobre CT-GA-004, CT-GA-005, CT-GA-009, CT-GA-021, HP-GA-017 e GP-GA-018, que
    seguem abertos; `kb/_index.yaml`.
- Origem: `~/Palantir/conversao/dr-05.md` (fechada em 30-09-2026, edição de
  01-10-2026); Léxico em `~/Palantir/fontes/lexico/` (19-10-2026). O Closure
  Check entra só como observação de compatibilidade (teoremas 4, 5, 11 e 12 e
  "Technical Stewardship never implies Semantic or Operational Authority").
- Escopo de validade: geral (Field System). Canon na Ontology em código
  pendente; cartões preenchidos pertencem ao deployment.
- Decisões do Nobel em 21-10-2026:
  - subtópico `campo/funcoes`;
  - `revisor-implantacao` estendido, sem agente novo (DC-GA-110);
  - três fusões com resultados separados por gate e duas tasks novas;
  - credential ceiling no registro de integrações, com a regra no validador; o
    campo de credencial no Action Contract fica para a primeira escrita externa.
- Naming/Boundary Gate de `funcoes`, em autoverificação: nome novo, sem uso
  anterior como id; boundary, contract e owner estáveis. Risco de homonímia com
  Function (DR-03) tratado no escopo do registro de tópicos: funções de campo,
  não Functions, que seguem em inglês.
- Teste: cobertura de 88 IDs, 5 handoffs e 214 destinos, 0 erro; DR-00.1 a 04
  seguem com 0 erro.
  - Ensaio documental do Codex (`261021-160543-codex`) com dados FICTÍCIOS: loop
    interno de triagem de cobranças e a "Clínica Exemplo". As seis tasks se
    preencheram e barraram access órfão, meaning legitimado pela Orison,
    interpretação virando regra, classe A como aprovação, parte D sem delegação,
    promoção por repetição, CLIENT-OPERATED como transferência de manutenção,
    estado sem ADOTADO e ceiling VIOLADO numa leitura com credencial
    administrativa.
  - Ambiguidades que viraram regra: segundo contexto plausível × testado por
    origem; pendência da Orison nas perguntas 5–7 como BLOCKER; custo e classe
    NÃO DETERMINADA no Codifiability Gate; discriminante de
    ORISON-PLATFORM-SUPPORTED; modo diagnóstico sem ADOTADO; entrada preparada ×
    incorporada no aprendizado; precedência no `testar-authority`.
  - O ensaio prova preenchibilidade e detecção de faltas, não operação real nem
    o handoff da DR-03.
- Revisão:
  - parecer adversarial sobre a ficha (`261021-154353-codex`): um alto (ceiling
    vale para todo uso, inclusive leitura), dois médios e um baixo, acolhidos;
  - revisão de fidelidade (`261021-160542-codex`): um alto (uso de integração
    sem declarar contornava o ceiling) e quatro médios (evidência do ceiling;
    segundo contexto de campo; "pode absorver"; marcas do Léxico), todos
    acolhidos.
- Pendente para o Nobel: se segundo contexto plausível sem teste basta para
  PROMOTION CANDIDATE (ambiguidade da fonte entre DC-GA-102 e MAP-GA-05-F).
- Validador: 0 erro e 0 aviso (5 agentes, 36 tasks, 1 workflow, 6 KBs);
  `audit-codex-parity.cjs` OK; suíte com 81 testes OK. — [Claude Code ·
  21-10-2026]

## 24-10-2026 · Ciclo de vida dos artifacts (DR-06)

- Necessidade: converter a DR-06 do Gate A (Fronteira Product → Integration →
  Project) em ativos: classificar todo artifact material em papel × escopo ×
  lifecycle, separar os rights de ownership, manter o stewardship técnico
  customer-specific da Orison sem tomar authority do cliente, decidir a promoção
  pelo gate final de lifecycle contra N cópias e fechar o Project sem artifact
  órfão.
- Ativos:
  - criados: subtópico `engenharia/ciclo-de-vida` (registro de tópicos v1.5); KB
    `kb/engenharia/ciclo-de-vida/` (index, quick-reference,
    `abertos-na-origem.md` e os concepts `tres-eixos`,
    `ownership-e-stewardship`, `especificidade`, `escopos`, `binding-externo`,
    `produtizacao` e `dois-ciclos`); tasks
    `tasks/engenharia/ciclo-de-vida/classificar-artifact.md` e
    `tasks/campo/implantacao/testar-encerramento.md`; cartões
    `artefatos/templates/ciclo-de-vida/` (`artifact-classification`,
    `lifecycle-ownership`, README); a classificação dos ativos da Elpis em
    `artefatos/ativos/classificacao-tres-eixos.md`; mapa
    `artefatos/conversao/dr-06.md`;
  - atualizados: `testar-promocao` v3, movida para
    `tasks/engenharia/ciclo-de-vida/` (id mantido), em três fases (candidatura,
    Domain Pattern Gate, gate final de lifecycle); `testar-vertical` v3
    (MAP-GA-06-C); `testar-nome` v3 (core e product); `testar-operacao-cliente`
    v2 (DC-GA-119, PG-GA-06-03, DC-GA-136); `classificar-ativo` v3 (grupo nos
    três eixos na ficha); `revisor-arquitetura` v5 (DR-02 e DR-06),
    `revisor-implantacao` v3 e contexto do `ontologista`;
  - `INTEGRATION_CONTRACTS.yaml` v3 e `validar-ativos.py`: `system_owner`,
    `binding_steward` e `ownership_evidence` exigidos em toda entrada, sem
    default; teste novo na suíte;
  - diretriz (três eixos na Elpis, gatilho do campo por ativo, promoção em
    fases, binding na integração), `AGENTS.md`, `ARCHITECTURE.md`, pattern
    `conduzir-implantacao` (classificação e encerramento), "Comece por aqui" do
    `README.md`, template deste registro (path da `testar-promocao`);
  - recepções: mapas da DR-00.1 a 05 com o handoff DR-06 recebido e os paths
    novos; `abertos-na-origem` e concepts das KBs `constituicao`, `doutrina`,
    `arquitetura`, `ontologia`, `implantacao` e `funcoes` com a observação sobre
    DC-GA-007, CT-GA-005, HP-GA-005, MAP-GA-02-C/D, DC-GA-034, GP-GA-009,
    HP-GA-014, HP-GA-015, CT-GA-008, CT-GA-011, GP-GA-021, DC-GA-090, HP-GA-022,
    HP-GA-023, HP-GA-027, GP-GA-037 e HP-GA-033, que seguem como a origem os
    declarou;
  - removidos: dois shims legados de `.codex/prompts/` que apontavam para paths
    que não existem mais.
- Origem: `~/Palantir/conversao/dr-06.md` (fechada em 01-10-2026, versão
  pós-Closure); Léxico em `~/Palantir/fontes/lexico/` (19-10-2026). O Closure
  Check entra só como observação (CT-GA-039, DC-GA-142, DC-GA-143, WI-GA-01).
- Escopo de validade: geral (Artifact Lifecycle). Canon na Ontology em código
  pendente; cartões preenchidos de cliente pertencem ao deployment.
- Decisões do Nobel em 24-10-2026:
  - subtópico `engenharia/ciclo-de-vida`;
  - duas tasks novas e `testar-promocao` v3 única em fases;
    `revisor-arquitetura` e `revisor-implantacao` estendidos, sem agente novo
    (DC-GA-110);
  - classificar agora os ativos da Elpis por grupo, com evidência; o campo por
    ativo no frontmatter fica adiado até o primeiro ativo fora do grupo;
  - campos de ownership do binding no registro de integrações, sem default;
  - segundo contexto plausível sem teste: o Nobel decide caso a caso;
  - a skill `asaas` e o MCP do Asaas serão adaptados à separação de credenciais,
    fora desta unidade.
- Naming/Boundary Gate de `ciclo-de-vida` e `classificar-artifact`, em
  autoverificação: nomes novos, sem uso anterior como id. Homonímia com o
  Deployment Lifecycle tratada no escopo do registro de tópicos (Artifact
  Lifecycle); com `classificar-ativo`, na descrição (peça existente × forma de
  ativo a construir).
- Teste: cobertura de 103 IDs, 7 handoffs e 261 destinos, 0 erro; DR-00.1 a 05
  seguem com 0 erro; os dez diagramas da fonte idênticos na KB.
  - Ensaio documental do Codex (`261024-172705-codex`) com dados FICTÍCIOS (a
    "Clínica Exemplo", uma segunda clínica e a vertical "Saúde Ambulatorial"): a
    classificação corrigiu um rótulo errado de binding pelo PG-GA-06-04, e
    connector compartilhado não deu escopo shared ao binding; a promoção
    percorreu as três fases e barrou falta de owner, de comparação com N
    obrigações e de Domain Pattern Gate; segundo contexto só plausível ficou
    local; o encerramento ficou BLOQUEADO por binding órfão e outcome não
    medido; a clínica que pediu a própria Ontology não demonstrou exceção nem
    capability.
  - Ambiguidades que viraram regra: espelhos sem consumo separados dos bindings
    de runtime; semantic authority da cópia local de terceiro; LEVANTAR USO no
    `testar-nome` e "core" renomeado, não qualificado; NÃO AVALIADA para fase
    não alcançada; dependências da operação pelo cliente nas entradas; eixo C
    por aspecto em artifact composto e steward ≠ gate satisfeito; alcance de
    DEMONSTRADA; item 4 do encerramento com proposta sem APPROVE.
  - O ensaio prova preenchimento e detecção, não operação real; a comparação de
    custo do ensaio é ilustrativa, não threshold da DR-12.
- Revisão:
  - parecer adversarial sobre a ficha (`261024-165431-codex`): dois altos (a
    classificação uniforme dos ativos era presumida; o Domain Pattern Gate podia
    ser contornado), seis médios e um baixo, todos acolhidos, o que mudou a
    promoção para uma task em fases e a classificação para cartão com evidência;
  - revisão de fidelidade (`261024-172702-codex`): quatro médios (classificação
    além da evidência nas skills e no husky; registro e tasks no mesmo grupo;
    uniformidade ainda afirmada no concept; specificity dispensada por falta de
    cliente) e um baixo (`workflow` sem qualificador), todos acolhidos; 30 casos
    adversariais do validador sem brecha nos campos novos.
- Observações para o Nobel, da classificação dos ativos: a cópia anterior da
  camada de criação em `<repositório-anterior>` divergiu da Elpis (duas obrigações
  paralelas); as skills `mcp-builder` e `skill-creator` não têm quem atualize a
  cópia; o husky não tem função observada.
- Validador: 0 erro e 0 aviso (5 agentes, 38 tasks, 1 workflow, 7 KBs);
  `audit-codex-parity.cjs` OK; suíte com 82 testes OK. — [Claude Code ·
  24-10-2026]

## 25-10-2026 · Decisões sobre a classificação dos ativos

- Necessidade: aplicar as decisões do Nobel sobre os três pontos que a
  classificação dos ativos da Elpis (DR-06) levantou.
- Ativos:
  - removidos: `package.json`, `package-lock.json` e `.husky/` (o hook tinha o
    comando comentado); fora do versionamento, o `node_modules` local, que só
    continha o husky, e o `core.hooksPath` do Git; a seção de dependências do
    `.gitignore`;
  - atualizados: `artefatos/ativos/classificacao-tres-eixos.md` (grupo do husky
    retirado; decisões registradas), `testar-promocao` (regra de roteamento
    confirmada) e o mapa `artefatos/conversao/dr-06.md`.
- Origem: decisões do Nobel em 25-10-2026: a cópia da camada de criação em
  `<repositório-anterior>` segue em paralelo, porque o contexto é outro; as skills
  `mcp-builder` e `skill-creator` ficam como estão; o husky sai, com tudo o que
  é dele; o desfecho "domain" da candidatura refaz a fase 1 dentro do domínio
  antes do gate final.
- Escopo de validade: geral.
- Teste: conversores e auditoria de paridade do Codex rodam sem o
  `package.json`; validador e suíte abaixo.
- Revisão: sem revisão própria; decisão direta do Nobel.
- Validador: 0 erro e 0 aviso (5 agentes, 38 tasks, 1 workflow, 7 KBs);
  `audit-codex-parity.cjs` OK; suíte com 82 testes OK. — [Claude Code ·
  25-10-2026]

## 25-10-2026 · Closure Check do Gate A

- Necessidade: converter o Closure Check Transversal, última unidade do Gate A,
  e aplicar a função dele à própria conversão: validar e amarrar as DR-00.1 a 06
  na Elpis como uma arquitetura só (direção do Nobel em 25-10-2026: nada novo,
  salvo item confirmado com o Codex).
- Ativos:
  - criados: concepts `arquitetura-transversal` (MAP-GA-CC-A e B, etapa por
    etapa com a task que a cobre) e `invariantes-transversais` (veredito, oito
    testes, 14 invariantes e onde a Elpis os sustenta) na KB `constituicao`;
    `scripts/engenharia/conferir-classificacao.py`, com testes; mapa
    `artefatos/conversao/closure-check.md`, com a validação transversal datada;
  - atualizados: `abertos-na-origem` (correções CT-GA-038 a 041, watch items,
    ADIAR audit, fila lexical) e quick-reference (DC-GA-141 a 147) da
    `constituicao`; pattern `conduzir-implantacao` (SUSTAIN · DEEPEN · LEARN,
    DEEPEN pela `avaliar-problema-conta`, build com os dois COBERTO); cartão
    `first-loop-contract` (seção "Operação depois do live" e nota da exceção de
    baseline); tasks `testar-prontidao-build`, `testar-prontidao-live`,
    `testar-outcome`, `testar-encerramento`, `classificar-artifact`,
    `avaliar-problema-conta` e `criar-workflow`; concepts que tratavam cada
    correção (loop-causal, produtizacao, ownership-e-stewardship, dois-ciclos,
    reconciliacao, authority, engine-e-toolchain, macro-e-implantacao,
    nomes-e-fronteiras) e os `abertos` de arquitetura e ontologia; README dos
    cartões do ciclo de vida; `AGENTS.md`, `ARCHITECTURE.md`; mapas da DR-00.1 a
    06 com o Closure recebido;
  - corrigidos: linhas longas deixadas por substituições das unidades anteriores
    e qualificações lexicais pendentes.
- Origem: `~/Palantir/conversao/closure-check.md` (aprovado em 01-10-2026);
  Léxico em `~/Palantir/fontes/lexico/` (19-10-2026).
- Escopo de validade: geral.
- Decisões locais pelo Simplicity Gate, com o Codex:
  - PROSSEGUIR: concept transversal; script de conferência do cartão de
    classificação (gatilho registrado na DR-06 ocorrido com o cartão dos ativos
    da Elpis);
  - ADIAR: task de Closure reutilizável (gatilho: preparação do próximo Closure;
    dono provável `revisor-doutrina`); gate ou cartão de SUSTAIN (gatilho: um
    loop real mostrar que os registros atuais não comportam owner, observação e
    reação depois do Project); script de integridade lexical (gatilhos: a
    próxima auditoria repetir custo manual material, regressões lexicais, ou
    canonização que exija substituir termos em massa). O Codex recomendara uma
    verificação assistiva pequena; aceitou o ADIAR nesta entrega, pelo custo de
    triagem ainda não demonstrado: o protótipo deu 379 ocorrências brutas, em
    amostra quase todas legítimas.
- Para o Nobel: tensão da própria DR-04 entre a exceção de baseline do
  PG-GA-04-05, que abre o live, e o PG-GA-04-07, que só valida ou falsifica com
  a cadeia completa; como julgar o outcome nesse caso.
- Teste: cobertura das oito unidades com 0 erro (Closure: 18 IDs, 75 destinos);
  os oito diagramas do Closure idênticos na KB; o cartão da Elpis passa no
  `conferir-classificacao.py` (10 entradas, 0 problema).
- Revisão:
  - parecer e auditoria transversal (`261025-015941-codex`): um achado alto
    (tensão de baseline da própria DR-04, registrada e levada ao Nobel), seis
    médios (cobertura antes do build, DEEPEN sem Selection re-entry, SUSTAIN sem
    condução, WI-GA-01 condicional, ownership atual com ressalvas, conhecimento
    estável separado da auditoria datada) e um baixo (léxico e referências
    temporais), todos acolhidos;
  - revisão de fidelidade (`261025-021955-codex`): dois médios no script (gate
    condicional sem resposta material; marcador do molde entre crases) e dois
    baixos (resumo do pattern; atribuição lexical), todos acolhidos, com as
    fixtures dele na suíte.
- Validador: 0 erro e 0 aviso (5 agentes, 38 tasks, 1 workflow, 7 KBs);
  `audit-codex-parity.cjs` OK; suíte com 86 testes OK. — [Claude Code ·
  25-10-2026]

## 27-10-2026 · Aprendizado contínuo do piloto

- Necessidade: Nobel autorizou iniciar o piloto em código próprio e acumular
  aprendizado na Elpis durante sua execução, separando base e deployment. A
  ficha concreta está em `artefatos/piloto/ficha-2026-10-27.md`; registra o
  pedido desta sessão, sem inventar uma aprovação separada.
- Ativos criados: concept
  `kb/engenharia/ciclo-de-vida/concepts/base-e-deployment.md` (confiança 0.70),
  task `tasks/engenharia/criacao/registrar-aprendizado-piloto.md`, script
  `scripts/engenharia/registrar-aprendizado-piloto.py`, oito regressões em
  `scripts/engenharia/testes/registrar-aprendizado-piloto-teste.py`, biblioteca
  e primeiro registro em `artefatos/piloto/`.
- Atualizados: `arquiteto-ativos` v5, domínio `ciclo-de-vida` v2, navegação,
  `scripts/README.md`, commands/projeção do dono e índice gerado do README.
  Nenhum novo agente, workflow, domínio, integração ou permissão foi criado.
- Origem: decisão do Nobel em 27-10-2026, requisitos e hipóteses de
  `~/Palantir/pesquisas/base-teorica-piloto-2026-10-26.md` e
  `requisitos-adicionais-2026-10-26.md`. Seus hashes estão no registro
  `artefatos/piloto/aprendizados/2026-10-27-rea-fronteiras.json`.
- Escopo: orientação e tooling interno do piloto. A decisão de ontologia
  operacional em código não move registry canônico nem altera o Gate A. A
  biblioteca lista candidatos e critérios de pronto; não atesta implantação,
  modelo real, produção ou paridade com sistemas proprietários.
- Promoção: TOOLING INTERNO. Necessidade recorrente de preservar evidência;
  registro manual conferido antes da automação. Invariant proposto: registro
  imutável com origem, consequência e limite. Segundo contexto operacional não
  testado; fases 2 e 3 de `testar-promocao` não avaliadas. O papel existente
  `arquiteto-ativos` mantém os ativos, sem assumir lifecycle de produto. Não
  foram presumidas N obrigações de cliente ou custo consolidado.
- Teste: oito casos sintéticos do registrador aprovados; fonte alterada, path
  fora de escopo, symlink, promoção indevida e ID conflitante são recusados.
  Retry idêntico preserva bytes e timestamp; correção guarda o predecessor. O
  primeiro registro manual foi relido pelo script, sem nova escrita.
- Revisão: Codex; diff limitado aos ativos e seus índices, documentação nova
  formatada e renderizada a 80 colunas. QA em `artefatos/piloto/qa/`.
- Validador: `validar-ativos.py` com 0 erro e 0 aviso; commands e projeção Codex
  gerados. Sem commit nesta sessão; revisão final pelo Senior condutor.

— [Codex · 27-10-2026]

## 29-10-2026 · Fechamento da rodada de IA do piloto

- Necessidade: Nobel pediu concluir as pendências da rodada, atualizar a
  inteligência e fazer o commit da inserção do piloto. Pediu pausar o frontend
  até consolidar a nova DR de interfaces com o corpus anterior e o design
  Orison. Escopo concreto em `artefatos/piloto/ficha-2026-10-29.md`.
- Criado: concept `validacao-runtime-modelo`, confiança 0.70, no domínio
  `ciclo-de-vida`. Separa testes do motor, qualidade de inferência e binding
  operacional. Estado e contagens datadas ficam na biblioteca, não na KB.
- Atualizados: `registrar-aprendizado-piloto` v2, `arquiteto-ativos` v6, domínio
  `ciclo-de-vida` v3, biblioteca e navegação. Commands, espelhos e shims de
  compatibilidade Codex gerados pelas ferramentas existentes. Nenhum novo
  agente, workflow, domínio, MCP, permissão ou integração foi criado.
- Origem: implementação independente em `~/Orison/Engenharia/piloto/`, matriz
  R01–R16 e
  QA datado. O ensaio de rota automática `real-evaluation-02` aprovou dois de
  quatro casos; respostas inválidas e timeout foram recusados. A rodada
  `qa/fechamento-2026-10-29/real-evaluation-03` aprovou quatro de quatro casos
  com modelo fixado e o ciclo causal posterior. Ambas permanecem como evidência;
  o segundo resultado não apaga o primeiro nem constitui benchmark.
- Revisão de fronteiras: propostas vinculadas ao contexto e revisão, revalidação
  durante inferência e contenção da fila. QA final registra 89 testes backend e
  32 subtestes aprovados, com manifest de código e um aviso de depreciação do
  TestClient. O destino continua simulado; não há autenticação, conectores,
  PostgreSQL/Supabase ou hospedagem empresarial validados.
- Escopo: conhecimento e tooling internos. Kilo é um adaptador de inferência do
  laboratório; a CLI/API da aplicação não é binding Elpis registrado. Vibe, API
  de provedor e MCP permanecem fora da capacidade. Frontend pausado; nova DR
  anunciada não equivale a DR lida, e nenhum MCP Figma foi instalado.
- Promoção: orientação interna no grupo da ficha inicial. Segundo domínio,
  binding empresarial, outcome e lifecycle compartilhado não avaliados. As
  decisões, o registry canônico e as DRs do Gate A não mudam.
- Testes dos ativos: oito regressões do registrador aprovadas; validador com 0
  erro e 0 aviso; commands sem pendências; auditoria de paridade Codex OK;
  `git diff --check` limpo. QA documental em
  `artefatos/piloto/qa/fechamento-2026-10-29/`. Registro JSON com hashes do
  fechamento é incorporado pelo Senior condutor antes do commit.

— [Codex · 29-10-2026]

Registro final incorporado em 29-10-2026:
`artefatos/piloto/aprendizados/2026-10-29-piloto-runtime-modelo.json`, com onze
fontes e hashes conferidos, leitura de volta idêntica e preservação dos dois
registros anteriores. O commit desta inserção reúne os ativos iniciados em
27-10-2026 e o fechamento de 29-10-2026.

Conferência final antes do commit: fontes dos três aprendizados e hashes do
código do piloto permanecem íntegros; oito testes do registrador aprovados,
validador sem erros ou avisos, commands sem pendências e paridade Codex OK. O
diff dos ativos mantidos passa na checagem de whitespace. Capturas brutas de
renderização e patches de formatação em `artefatos/piloto/qa/` preservam seus
espaços e linhas finais; os avisos desses arquivos não foram tratados como
mudanças do código ou reformatados. Evidência complementar em
`artefatos/piloto/qa/fechamento-2026-10-29/precommit-validation.json`. Na
retomada final, o servidor local não respondeu em loopback. Não foi reiniciado
para este fechamento documental; isso não constitui nova avaliação de runtime.

## 29-10-2026 · Gate de Conversão Comercial (DR-07)

- Necessidade: converter a DR-07, primeira unidade do Bloco II, e deixar uma
  porta aberta para as pesquisas de inbound e outbound convencionais (Full Sales
  System, Predictable Revenue e outras), que vão alimentar agentes e ativos de
  demanda (direção do Nobel em 29-10-2026).
- Ativos:
  - criados: subtópico `comercial/venda` (`artefatos/topicos.yaml` v1.6, com
    demanda e contratação pública anotadas como irmãos futuros); KB
    `kb/comercial/venda/` (index, quick-reference, abertos, concepts
    `percurso-comercial`, `descoberta-consultiva`, `mock-neutro`, `paid-first`,
    `economia-da-conta`, `sustain-deepen-learn`, `demanda-e-prova-social`, com a
    porta das pesquisas, e `financiamento-de-campo`; pattern `conduzir-venda`);
    agente `revisor-comercial`; tasks `testar-pre-venda` (PG-GC-07-01, com o
    PG-GC-07-06 condicional), `testar-mock` (PG-GC-07-02), `testar-fechamento`
    (PG-GC-07-04 e a parte antes de assinar do PG-GC-07-03),
    `testar-viabilidade` (a parte depois do caixa), `revisar-conta`
    (PG-GC-07-05) e `testar-canal` (PG-GC-07-07); cartões
    `artefatos/templates/venda/` (`paid-handoff`, `account-economics`);
    `scripts/comercial/calcular-contribuicao.py` (MAP-GC-07-D), com testes; mapa
    `artefatos/conversao/dr-07.md`;
  - transferida: `avaliar-problema-conta` v3, do `revisor-doutrina` para o
    `revisor-comercial`, movida para `tasks/comercial/venda/` com o id mantido
    (critérios na KB `doutrina`);
  - atualizados: `testar-prontidao-build` (VIÁVEL exigido no percurso comercial
    privado), `testar-first-loop`, `testar-prontidao-live`, `testar-atores`,
    cartão `first-loop-contract` e pattern `conduzir-implantacao` (ligação com o
    checkpoint; o Start fica sem posição fixada); `testar-promocao` (mock não é
    segundo contexto); `testar-vertical`; concepts `selection-function`,
    `expansao-em-dois-eixos`, `first-loop`, `composicao-vertical`,
    `arquitetura-transversal` e `invariantes-transversais`; `abertos` de
    doutrina, constituição e arquitetura (recepções sem encerramento);
    `revisor-doutrina` v6; classificação dos ativos (grupos 1 e 2);
    `kb/_index.yaml`; `scripts/README.md`; `AGENTS.md`; `ARCHITECTURE.md`; mapas
    da DR-00.1, 01, 02, 04, 06 e do Closure com o handoff DR-07 e o WI-GA-03
    recebidos;
  - removido: shim legado
    `.codex/prompts/comercial-avaliar-problema-conta-task.md`, substituído pelo
    gerado no path novo.
- Origem: `~/Palantir/conversao/dr-07.md` (Bloco II, fechada após revisão
  Founder + Opus, captura de 18-10-2026); Léxico em `~/Palantir/fontes/lexico/`
  (19-10-2026).
- Escopo de validade: venda comercial privada; contratação pública espera a
  DR-08.
- Decisões do Nobel em 29-10-2026: subtópico `venda`; agente novo
  `revisor-comercial`; script criado depois de ensaio manual com números
  fictícios (30000 − 6000 = 24000; 40 h × 300 = 12000; contribuição 12000;
  600/h; 5000 − 800 = 4200; 20 h × 300 = 6000; −1800; 210/h; zero horas, por
  hora não se aplica), reproduzido nos testes; nenhum mock com prospect antes do
  Gate B.
- Decisões locais pelo Simplicity Gate, com o Codex: PROSSEGUIR com o agente
  (sete tasks, contexto e limite comuns) e com o script; ADIAR o Execution
  Workflow do percurso (gatilho: primeiro ciclo comercial real conduzido pelo
  pattern) e a conferência do caixa no Asaas (gatilho: adaptação da skill e do
  MCP do Asaas à separação de credenciais, com entrada no registro de
  integrações).
- Para o Nobel: no percurso pago privado, baseline e threshold relativo são
  condição do VIÁVEL antes do build, e a exceção da DR-04 não dispensa o
  checkpoint; a tensão geral PG-GA-04-05 × PG-GA-04-07 segue com ele.
- Teste: cobertura com 0 erro (DR-07: 82 IDs, 7 handoffs, 234 destinos; as
  demais unidades seguem com 0 erro depois da mudança de path); os seis
  diagramas da DR idênticos na KB; 13 testes do script.
- Revisão:
  - parecer sobre a ficha (`261029-223029-codex`): estrutura fiel, com nove
    ajustes nos rascunhos (restrição global indevida a ativos de demanda,
    handoff que pulava o First Loop Gate, gatilhos das DC-GC-07-009 e 010,
    cobertura por alternativa, threshold confundido com parâmetros da DR-12,
    falta de dados bloqueando o parecer, mock antes do Gate B, horizonte do
    cartão e limite de linhas), todos acolhidos; recomendou `venda`, o agente e
    o script depois do ensaio;
  - revisão de fidelidade (`261029-225259-codex`): cinco médios (execução do
    script por papel só de leitura, regra privada aplicada a qualquer loop pago,
    Start posicionado indiretamente, marcas do Léxico, período das horas no
    cartão) e dois baixos (sínteses mais permissivas que as tasks, magnitudes
    fora da precisão), todos acolhidos.
- Validador: 0 erro e 0 aviso (6 agentes, 45 tasks, 1 workflow, 8 KBs);
  `audit-codex-parity.cjs` OK; suíte do validador com 86 testes OK. — [Claude
  Code · 29-10-2026]

## 30-10-2026 · Gate de Conversão de Marca, Semântica e Prova (DR-09)

- Necessidade: converter a DR-09, segunda unidade do Bloco II, reunindo todas as
  fontes de design, apresentação e narrativa (DR-09 com o Design System Atlas e
  os 114 EV, KIT-09, pesquisas de frontend por REA em `~/Palantir/pesquisas/`,
  `design-palantir.md` e `palantir-overview/` no Tatico, DS Orison) e deixando
  na Elpis o terreno da revisão de marca, sem executar decisões de design e sem
  regra rígida (direção do Nobel em 30-10-2026, com esforço acima do habitual).
  Na mesma rodada: porta para The Behaviour Ops Manual como base comercial mais
  importante, à frente de Full Sales System e Predictable Revenue; DR-08 adiada
  para um momento propício, com gate explícito do Nobel.
- Ativos:
  - criados: subtópico `comercial/design` (`artefatos/topicos.yaml` v1.7, com a
    DR-09 movida de Conselho); KB `kb/comercial/design/` (index,
    quick-reference, abertos, concepts `tres-camadas`, `estagio-de-evidencia`,
    `narrativa`, `marca-revisavel`, `command-center`, `operador-movel` e
    `custo-de-design`; pattern `conduzir-revisao-de-marca`; references `fontes`,
    `atlas-palantir`, `baseline-orison`, `correspondencia` e `evidencias`);
    agente `revisor-design`; tasks `testar-peca` (PG-GC-09-02),
    `testar-interface` (PG-GC-09-01 e 03, resultados independentes) e
    `testar-elemento-visual` (PG-GC-09-05); cartão
    `artefatos/templates/design/peca.md`; caderno `artefatos/decisoes-design.md`
    (vazio, não canon); mapa `artefatos/conversao/dr-09.md`;
  - atualizados: `testar-mock` v2 (itens 1 a 3 e 6 do PG-GC-09-04, resultado
    próprio), `testar-fechamento` v2 (item 4), `testar-viabilidade` v2 (item 5),
    `testar-outcome` v3 (outcome externo passa pela `testar-peca`);
    `kb/comercial/venda/index.md` (seção "Bases comerciais externas") e
    `demanda-e-prova-social` (handoff DR-09 recebido, restrições da DR-09, ordem
    das bases); `abertos` de doutrina, constituição, arquitetura e venda
    (recepções sem encerramento); mapas da DR-00.1, 01, 06 e 07 (handoffs DR-09
    recebidos, nota da DR-08); classificação dos ativos (grupos 1, 2 e 4, com o
    caderno de design ao lado do registro da doutrina); `kb/_index.yaml`;
    `scripts/engenharia/verificar-cobertura.py` (ID seguido de dois-pontos e
    handoff sem negrito, forma da DR-09), com teste e `scripts/README.md`;
    `AGENTS.md`; `ARCHITECTURE.md`.
- Origem: `~/Palantir/conversao/dr-09.md` (Bloco II, FECHADA em 29-10-2026,
  captura de 29-10-2026); insumos preservados pela adjudicação final em
  `~/Palantir/fontes/drs/dr-09.md` e `~/Palantir/fontes/kits/dr-09.md`;
  pesquisas e estudos citados com hash em `references/fontes.md`; baseline em
  `~/Orison/Tatico/designSystem/` (`330e75e`); Léxico de 19-10-2026. Nenhum
  binário, imagem, fonte ou componente copiado: o bruto fica onde está.
- Escopo de validade: comunicação, apresentação e representação da decisão e da
  evidência; nenhuma norma visual nova antes do Gate B; DS, Motion e Brand
  Prompts intactos (DC-GC-09-020).
- Decisões do Nobel em 30-10-2026: subtópico `comercial/design`; agente novo
  `revisor-design`; PG-GC-09-04 repartido entre três tasks da venda; baseline
  revisável = `orisonDesign.md` v3.0 do repositório, com a grafite como
  alternativa; seção mínima da DR-09 no README do Palantir.
- Observação levada ao Nobel e decidida: a DR-09 e o KIT descrevem o DS com
  corpo de 11 px, label de 9 px, micro de 8 px e raios de 2 e 4 px, valores da
  v2.0; a v3.0 de 10-08-2026 tem piso de 12 px e raio 0 ou full. O texto da DR
  não muda, e o gate de operador móvel vale inteiro.
- Teste: cobertura com 0 erro (DR-09: 46 IDs, 5 handoffs para DRs e 118
  destinos; Gate B e Léxico conferidos à mão; as nove unidades anteriores seguem
  com 0 erro e os mesmos conjuntos depois da mudança do parser); MAP-GC-09-B e
  MAP-GC-09-C idênticos à fonte; hashes do manifesto conferidos.
- Revisão:
  - parecer sobre a ficha (`261030-130539-codex`): AJUSTAR; acolhidos os onze
    pontos (escopo funcional do subtópico, dois resultados na
    `testar-interface`, PG-GC-09-04 repartido, cartão proposto e não gravado
    pela task, 4º experimento da bruta como hipótese histórica incompatível,
    classe de origem por entrada nas references, baseline separada de grafite e
    aplicações, caderno exploratório sem inventário pré-preenchido, porta BOM
    sem fronteira fixada, F-GC-09-10 e HP-GA-012 com destinos a mais, README
    como pendência explícita);
  - references `atlas-palantir` e `evidencias` escritas pelo Codex em execução
    delimitada (`261030-131346-codex`), revisadas e com links externos
    convertidos em paths `~/`;
  - revisão de fidelidade (`261030-133532-codex`): PRONTO COM AJUSTES; três
    médios (polaridade do item 6 do PG-GC-09-04 na `testar-mock`, LIVE provado
    só pelo parecer de prontidão, garantia de outcome tratada como achado não
    bloqueante) e dois baixos (`workflow` sem qualificador e Provenance sem
    marca, paths quebrados pela formatação), todos corrigidos.
- Validador: 0 erro e 0 aviso (7 agentes, 48 tasks, 1 workflow, 9 KBs);
  `audit-codex-parity.cjs` OK; suíte do validador com 87 testes OK. — [Claude
  Code · 30-10-2026]

## 02-11-2026 · Gate de Conversão Organizacional e Decision Rights (DR-10)

- Necessidade: converter a DR-10, terceira unidade convertida do Bloco II
  (decisão do Nobel em 02-11-2026: DR-10 agora, DR-08 no momento certo), depois
  de analisar como DR-07 e DR-09 foram feitas.
- Ativos:
  - criados: subtópico `conselho/competencia-decisoria`
    (`artefatos/topicos.yaml` v1.8; nome escolhido pela conversão a pedido do
    Nobel, que achou "decisao" vago); KB `kb/conselho/competencia-decisoria/`
    (index, quick-reference, abertos, concepts `competencia-e-execucao`,
    `release-e-action`, `indisponibilidade`, `ownership-e-outcome`,
    `divergencia-de-versoes` e `organizacao-sem-organograma`); tasks em
    `tasks/conselho/competencia-decisoria/`: `testar-decisao-material`
    (PG-GC-10-01, `revisor-doutrina`), `testar-release-action` (PG-GC-10-02,
    `ontologista`), `testar-indisponibilidade` (PG-GC-10-03,
    `revisor-implantacao`) e `testar-divergencia-versoes` (PG-GC-10-05,
    `revisor-arquitetura`); cartão
    `artefatos/templates/competencia-decisoria/decisao-material.md`; mapa
    `artefatos/conversao/dr-10.md`;
  - atualizados: PG-GC-10-04 repartido com resultado próprio por item em
    `testar-atores` v3 (item 1), `testar-outcome` v4 (itens 2 e 3, com o parecer
    técnico separado da validação do cliente, DC-GC-10-007), `testar-adoption`
    v2 (item 4) e `testar-promocao` v4 (itens 5 e 6); agentes `revisor-doutrina`
    v7, `ontologista` v3, `revisor-implantacao` v4 e `revisor-arquitetura` v6
    (task nova, `kb_domains`), `revisor-comercial` v2 e `revisor-design` v2
    (handoff DR-10 recebido tematicamente); recepções em `outcome`,
    `selection-function`, `doutrina-como-decisao`, `ownership-e-stewardship`,
    nos index de ontologia, venda e ciclo de vida e nos `abertos` de funções,
    ciclo de vida e design; mapas da DR-05, 06, 07 e 09 (handoffs DR-10
    recebidos sem adjudicação); classificação dos ativos (grupos 1 e 2);
    `kb/_index.yaml`; `AGENTS.md`; `ARCHITECTURE.md`.
- Origem: `~/Palantir/conversao/dr-10.md` (Bloco II, FECHADA em 29-10-2026,
  captura de 29-10-2026); GP-10-001 do KIT-10 e da DR-10 bruta em
  `~/Palantir/fontes/`; Léxico de 19-10-2026. Inventário factual dos insumos
  pelo Codex (`261102-034458-codex`, Worker, aceito).
- Escopo de validade: analítico até o Gate B (DC-GC-10-020). As tasks e o cartão
  avaliam desenhos, evidências e lacunas e separam regra vigente, critério
  candidato e pendência futura; não implantam política, contrato, campo
  obrigatório nem registro oficial. O Action Contract do Template v0 não muda:
  `unavailability_mode` e herança de tier ficam como candidatos da DR-13.
- Decisões do Nobel em 02-11-2026: DR-10 agora, DR-08 no momento certo;
  subtópico próprio no Conselho, com nome mais preciso que "decisao"; sem agente
  novo (gates nos donos existentes, PG-GC-10-04 repartido); só o cartão, sem
  caderno de decisões; script lexical aprovado (em construção por Worker Codex,
  fora deste registro até o aceite).
- Observações sobre a origem, sem correção: DC-GA-142 ausente da DR-06 mas
  presente no Closure Check; "Promotion Log" sem ativo homônimo; MAP-B ×
  DC-GC-10-004 na janela do cliente; `workflow` sem qualificador; dependências
  da DR-08 por referência.
- Teste: cobertura com 0 erro (DR-10: 41 IDs, 3 handoffs pelo parser e 115
  destinos; DR-14/Gate B conferido à mão; as dez unidades anteriores seguem com
  0 erro).
- Revisão:
  - parecer sobre a ficha (`261102-034844-codex`, Chief Astra): ficha viável com
    ajustes; acolhidos a delimitação da DC-GC-10-020, a opção sem agente novo, o
    PG-GC-10-04 repartido, os nomes das tasks, as recepções com base comum, a
    observação da DC-GA-142 como escopo de consulta, a DR-08 por referência, o
    cartão sem caderno e o script lexical assistivo;
  - revisão de fidelidade (`261102-041527-codex`, Chief Astra): NÃO PRONTO; um
    alto (validação do cliente sem propagação ao cartão Outcome Evidence, à
    `testar-encerramento` v3 e ao pattern `conduzir-implantacao`) e cinco médios
    (reuso sem base contratual fora do PRODUCTIZE/PROMOTE, falha do PG-GC-10-05
    mais ampla que a fonte, cartão sem natureza vigente × candidato × pendência,
    omissões lexicais, eixos ausentes em destinos substantivos), todos
    corrigidos;
  - conferência das correções (`261102-043650-codex`, Chief Sol): PRONTO COM
    AJUSTES (eixos em três recepções e na DC-GC-10-020 de três tasks, uma linha
    de tabela), corrigidos.
- Validador: 0 erro e 0 aviso (7 agentes, 52 tasks, 1 workflow, 10 KBs);
  `audit-codex-parity.cjs` OK; suíte do validador OK. — [Claude Code ·
  02-11-2026]

## 02-11-2026 · Conferidor do Léxico

- Necessidade: as revisões de fidelidade da DR-07 e da DR-09 acusaram marcação
  lexical incompleta em arquivos carregáveis, o gatilho "regressões lexicais" do
  ADIAR do Closure (`artefatos/conversao/closure-check.md`). Aprovado pelo Nobel
  em 02-11-2026 como ferramenta mínima e assistiva.
- Ativos: criados `scripts/engenharia/conferir-lexico.py`,
  `scripts/engenharia/lexico-aliases.yaml` e
  `scripts/engenharia/testes/conferir-lexico-teste.py`; atualizados
  `tasks/engenharia/conversao/verificar-cobertura.md` v2 (resultado lexical
  separado da cobertura estrutural, para triagem do Chief) e
  `scripts/README.md`.
- Convenção que o script segue (decisão do Chief, conferida nos achados reais):
  cada arquivo carregável declara os seus termos CANDIDATO e NÃO TRADUZIDO numa
  linha `Linguagem:` ou tabela `Linguagem`; a tabela do index não cobre os
  outros arquivos. Suspeita por arquivo × termo; `workflow` sem qualificador e
  REJEITADO, por ocorrência. Somente leitura; não corrige nem aprova sentido.
- Origem: Léxico de 19-10-2026 (`~/Palantir/fontes/lexico/`).
- Teste: suíte com 5 testes OK, com casos reconstituídos dos pareceres da DR-07
  e da DR-09 (os estados anteriores às correções não estão em commit). Prova
  viva: antes das correções da DR-10, acusou as seis omissões lexicais que a
  revisão independente `261102-041527-codex` achou.
- Escrito pelo Codex em execução delimitada (`261102-040212-codex`, devolvido
  com dúvida de convenção; `261102-041410-codex`, aceito). — [Claude Code ·
  02-11-2026]

## 07-11-2026 · Design passa a ter o Orison Design System como fonte

- Necessidade: o Nobel estipulou o DS v4.7 (06-11-2026) e pediu que os frutos
  dele estivessem nos itens de inteligência, com o `DESIGN.md` dentro de uma KB,
  e que os registros da DR-09 e da Palantir saíssem do domínio de design. Escopo
  escolhido por ele em 07-11-2026: só o domínio de design; as outras DRs, os
  mapas anteriores e os `abertos` de outras unidades ficam como estão.
- Ativos:
  - removidos: `kb/comercial/design/references/` `atlas-palantir`,
    `correspondencia`, `evidencias`, `fontes` e `baseline-orison`;
    `abertos-na-origem.md`; concepts `marca-revisavel` e `command-center`;
    pattern `conduzir-revisao-de-marca`; `artefatos/decisoes-design.md`; mapa
    `artefatos/conversao/dr-09.md`;
  - criados: `references/design-system.md` (cópia literal do `DESIGN.md`
    v4.7.0); concepts `identidade` e `loop-visivel`; pattern
    `mudar-o-design-system`; script
    `scripts/comercial/sincronizar-design-system.py`, com testes em
    `scripts/comercial/testes/sincronizar-design-system-teste.py`;
  - reescritos em torno do DS, sem IDs da DR-09: index, quick-reference e
    concepts `tres-camadas`, `estagio-de-evidencia`, `operador-movel`,
    `custo-de-design` e `narrativa`; tasks `testar-interface` v2 (resultado novo
    de conformidade com a norma do DS), `testar-peca` v2 (norma de peça) e
    `testar-elemento-visual` v2 (catálogo do DS; PROSSEGUIR leva à rodada no
    DS); agente `revisor-design` v3; cartão `artefatos/templates/design/`;
  - atualizados: o gate da demo no lugar do PG-GC-09-04 em `testar-mock` v3,
    `testar-fechamento` v3 e `testar-viabilidade` v3; `testar-outcome` v5;
    `demanda-e-prova-social` e o index da venda; `kb/_index.yaml` (domínio v2);
    `artefatos/topicos.yaml` v1.9; `AGENTS.md` (exceção na conversão Palantir);
    `ARCHITECTURE.md`; `scripts/README.md`; commands e projeção Codex gerados.
- Origem: `~/Orison/Tatico/designSystem/DESIGN.md` v4.7.0 (commit `2ec11c4`,
  `main` do DS). As regras de evidência, narrativa e teste com operador, que o
  DS não cobre, ficam como regras próprias da Orison, mantidas pelo Nobel.
- Escopo de validade: a cópia vale enquanto o script a confere igual à origem; o
  código do DS vence o documento. O teste com operador no celular, a Prova Real
  e o canon na Ontology em código seguem pendentes.
- Observação: a cópia literal carregava as citações da DR-09 e da Palantir que o
  próprio `DESIGN.md` tinha (14 linhas); o Nobel pediu a limpeza, feita no
  repositório do DS em 07-11-2026 e refletida na cópia.
- Teste: validador com 0 erro e 0 aviso; suítes do validador (87), da
  contribuição e do script novo (3) OK; `audit-codex-parity.cjs` OK; cobertura
  dos mapas restantes (DR-00.1 a 07, DR-10 e Closure) com 0 erro, igual a antes.
  — [Claude Code · 07-11-2026]

## 09-11-2026 · Deployment técnico e abstração funcional de CLIs

Fechamento: DEPLOYMENT-CLI-2026-11-09. Ficha aprovada pelo Nobel em 08-11-2026,
com correção para deploy/deployment, ferramentas como adaptadores funcionais e
descarte de intermediários após uso. Continuação autorizada em 09-11-2026.
Alterações compartilhadas e papel novo tratados como MEDIUM na construção; não
houve autorização nem execução de operação de conta.

Criados domínio e subtópico `engenharia/deployment`, agente `operador-deploy`,
tasks `validar-conexao-deploy`, `publicar-preview` e `diagnosticar-deployment`.
Vercel e Netlify são referências da capacidade, sem agente ou domínio por
fornecedor. Registro declarativo dos bindings `vercel-deployment` e
`netlify-deployment`: ownership, principal, scope e credential ceiling
PENDENTES; nenhuma conexão operacional atestada.

Simplicity Gate: PROSSEGUIR com a menor capacidade comum para conexão, preview e
diagnóstico. Problema pagador: erro de alvo e descoberta repetida; benefício
esperado, ainda não medido, é reduzir esses erros na produção. O arquiteto
mantém os ativos; o operador executa o contrato autorizado. Papel separado
porque os revisores e o arquiteto não operam essas escritas. Scripts de
deployment, MCPs, produção, dados e administração de contas foram adiados.

Naming/Boundary Gate: QUALIFICAR como deployment técnico. Comparado a
`campo/implantacao`, função, contract, authority envelope e owner/lifecycle não
são os mesmos; o qualificador reduz ambiguidade. A decisão do Nobel usa o termo
técnico de software, sem reclassificar o deployment operacional da fonte
Palantir. NOVO nos grupos 10/11 de
`artefatos/ativos/classificacao-tres-eixos.md` aciona o campo individual
`artifact-classification`; legacy permanece classificado por grupo. Validador
confere a forma dos três eixos, não sua verdade semântica.

Depois da rodada manual, criados Execution Workflow `abstrair-cli` e DEFINE,
task `encerrar-abstracao-cli` e script
`scripts/engenharia/limpar-artefatos-temporarios.py`. Reutilizam
`classificar-ativo`, `criar-capacidade` e suas tasks pelo contrato
HC-ABSTRAIR-CRIAR. O checkpoint de aprovação e a sequência com fechamento
justificam Execution Workflow, não uma task única. Simplicity Gate: PROSSEGUIR;
owner do custo futuro é `arquiteto-ativos`. Script de limpeza reproduz descarte
manual conferido em fixture isolada, sem efeito externo.

Fonte: ajudas locais Vercel 65.12.1 e Netlify 27.16.2, coletadas em 08-11-2026;
585 entradas Vercel, 67 Netlify e duas ajudas raiz. As 654 capturas foram
reconciliadas com o manifesto, invocações e hashes. SHA-256 agregado do
manifesto: d3be232ccc7f1aa04bb7833dccc92e5b67ef1ea86218544f9e7f70e4b640a1f6. A
destilação fica em `kb/engenharia/deployment/`, com links oficiais e versões;
recursos fora do recorte ficam registrados nas referências como candidatos, não
capacidades habilitadas. API Netlify 2.63.1 consultada para leitura de
deployment por id; não houve chamada autenticada ao endpoint.

Escopo de validade: documentação, ajuda instalada e consistência local.
Inventário não prova entitlement, segurança do output, runtime ou ausência de
comandos ocultos. Sem patterns operacionais validados. Skills pesquisadas:
nenhuma instalada; a candidata Vercel aguarda necessidade, e a skill Netlify
apresentou divergência sobre build e convenções próprias de recuperação.

Gates: 87 testes existentes, 10 testes de limpeza e 3 testes da classificação
individual aprovados; cartão dos três eixos com 0 problema; validador com 0 erro
e 6 avisos de ceiling PENDENTE, todos esperados. Commands, README e projeções
gerados pelos mecanismos nativos; paridade Codex conferida. Não houve deploy,
build de aplicação, leitura de segredo ou ativação de binding.

Aceite da incorporação pelo condutor: conteúdo útil, decisões e limites
preservados nos destinos duráveis; dossiê liberado para limpeza pelo manifesto
nativo, conforme decisão do Nobel. O resultado efetivo da remoção é registrado
abaixo após leitura de volta. Contratos, moldes, registro e trabalho alheio não
integram o descarte. — [Codex · 09-11-2026]

Limpeza efetiva de DEPLOYMENT-CLI-2026-11-09 concluída em 09-11-2026 pelo script
nativo: 662 arquivos temporários e o manifesto de encerramento removidos.
Leitura de volta confirmou ausência do dossiê e preservação dos 59 destinos
duráveis pelos hashes anteriores à remoção. Gates de ativos e commands passaram
antes da exclusão. Nenhuma cópia do dossiê foi retida. — [Codex · 09-11-2026]

## 09-11-2026 · Prospecção operacional e limites de serviços

Fechamento: APOLLO-PLANOS-2026-11-09. Nobel autorizou o segundo teste de
abstrair-cli, avaliação de planos e retroativo Vercel/Netlify; declarou Free nos
três e priorizou aproveitar o Apollo gratuito. Aprovou ficha 1A: subtópico
comercial/prospeccao, KB, operador-prospeccao e tasks validar-conexao-comercial,
pesquisar-prospects e enriquecer-prospects. Decisão registrada em topicos e KB;
cartão founder decidido removido. CRM e pipeline mapeados para venda, sem
operação incorporada; nenhum envio ou ativação de sequence autorizado.

Execution Workflow abstrair-cli v2 executado até criação: inventário, planos,
classificação aprovada e handoff HC-ABSTRAIR-CRIAR. Construção nativa por
criar-kb, criar-script, criar-task, criar-workflow e criar-agente; retorno
aceito pelo condutor após gates. Workflow declarativo conduzido na sessão, sem
alegar runner automático. Dossiê fica liberado para limpeza por manifesto ao
fechar.

Fonte: Apollo CLI 2.1.0 instalada, 101 ajudas (raiz + 20 famílias + 80 folhas),
exit 0 e hashes reconciliados, mapa 101/101. SHA-256 do inventário:
c08ef04faaac674a1ffbcd196de3c9553d378c9c077a18c8c0481bb9663a6fa5. Fontes
oficiais de planos, API, créditos e rate limits consultadas em 09-11-2026; links
no adaptador e PLANOS_SERVICOS.yaml. Skill apollo-cli existente v4.0.0
consultada, sem nova instalação. Registro local services.md de 06-10-2026 relata
403 Free; documentação atual condiciona acessos ao email corporativo.
Divergência preservada: não houve revalidação autenticada nem conclusão de que
pagar resolveria. Origem externa informa, não concede authority.

Simplicity Gate: PROSSEGUIR para três operações recorrentes e distintas com
contexto e orçamento comum; revisor-comercial permanece somente revisor. Sem
wrapper externo especulativo ou agente por marca. Naming/Boundary Gate:
QUALIFICAR como prospecção operacional; venda exclui geração de demanda e seus
gates permanecem. Classificação: novo grupo 12 para operador/tasks, KB grupo 1,
criação/cálculo grupo 3 e binding pendente grupo 11. Risk tier MEDIUM na
alteração compartilhada, autorizada no pedido e na ficha. Nenhuma mudança de
permissão ou hook.

Avaliar-plano-servico e calcular-valor-plano tornam repetível a comparação de
quota, acesso e custo incremental. Caso manual sintético: custo 300, benefício
400, saldo 100 e equilíbrio 3 horas; script reproduziu, sem inferir ROI real.
Reserva 15 em saldo hipotético 75 permite 60 unidades a custo 1, ou 6 a custo 9.
Preços anuais não viram mensalidade contratável. Mudança de plano comunicada
reabre verificação e delta pela criação nativa; não existe sincronização viva
com billing. Catálogo separa oferta, declaração e desconhecido; preços
dinâmicos, legado, saldo e reset continuam pendentes onde não houve prova.

Retroativo deployment: Hobby Vercel não elegível para operação comercial;
Netlify distingue crédito/legado, custo de deploy e consumo de preview. Bindings
apontam ao catálogo. Ajuste de markup em testar-canal distingue nome de skill de
invocação CLI, evitando falso positivo sem conceder integração ao revisor.

Validação: 87 testes existentes + 6 testes de cálculo aprovados; classificação
13 entradas, 0 problemas; comandos sincronizados e paridade Codex conferida.
Validador: 0 erros, 9 avisos esperados de ceiling PENDENTE. Sintaxe,
consistência e cálculo locais não comprovam runtime, saldo ou acesso. Nenhuma
consulta de conta, consumo de crédito, compra, deploy, envio ou leitura de
segredo. — [Codex · 09-11-2026]

Limpeza efetiva APOLLO-PLANOS-2026-11-09: 107 temporários e manifesto removidos
pelo script nativo. Dossiê ausente e 94 destinos duráveis íntegros por SHA-256
na leitura de volta; nenhuma cópia bruta retida. — [Codex · 09-11-2026]

## 09-11-2026 · Agendamento comercial com Cal.com

Fechamento: CALCOM-AGENDAMENTO-2026-11-09. Nobel aprovou 1A: subtópico
comercial/agendamento, KB, operador-agenda e tasks validar-conexao-agenda,
consultar-disponibilidade e gerir-agendamento. Aprovou 2A: substituir CLI
terceira pela oficial fixada, preservando credenciais e sem login. Plano Free
individual declarado; CRM adiado. Commit anterior a2c06bb preserva o trabalho
anterior desta série; push reservado ao Nobel.

Execution Workflow abstrair-cli v2 conduzido na sessão: inventário, avaliação de
planos, classificação aprovada e handoff HC-ABSTRAIR-CRIAR a criar-capacidade.
Tasks criar-kb, criar-task e criar-agente executadas; criar-script e
criar-workflow dispensadas, pois CLI oficial e mecanismos existentes bastam.
Retorno aceito com cobertura semântica, registro e gates. Não há runner novo.

Origem: calcom-cli 0.1.0 (bcharleson/calcom-cli), 79 ajudas; substituída por
@calcom/cli 0.0.1 (calcom/companion), 282 ajudas incluindo raiz e 46 entradas de
topo, alias whoami/me reconciliado. Todos os filhos anunciados cobertos, exceto
help genérico. Fontes oficiais e hash do pacote no adaptador da KB. SHA-256 dos
inventários de captura, respectivamente:
faea277930426b80b73029df56c66667f3671996b90f44a92f9d690fba93d93b
3014500b1a1eceffc4631dfba114070ecab7928e8e20ee6717e3a063b0c421ac. Mapa funcional
cobre 282/282 entradas oficiais; nenhuma família concede acesso por proximidade.
Administração, equipes, organizações, identidade, pagamento, webhooks, CRM e
gravações não viraram capacidades nesta rodada.

Instalação oficial com versão fixa e scripts de lifecycle desativados; binário e
versão conferidos. Os 191 arquivos JS instalados coincidem com o pacote
inspecionado. Fixture sintética sem rede/conta: anterior repete três POST após
dois 500; oficial termina com erro após um POST diante de 500. Isso comprova o
caminho testado, não todos os erros nem idempotência remota. Não houve acesso a
credenciais, login, consulta autenticada ou convite. services.md do dotfiles
corrigido para CLI oficial; alteração fora deste repositório, sem commit.

Simplicity Gate: PROSSEGUIR, três operações recorrentes com um contexto comum.
Naming/Boundary Gate: QUALIFICAR agendamento em comercial; função não é marca,
CRM ou prospecção. KB grupo 1, agente/tasks grupo 13, binding grupo 11 e
projeções grupo 8. Mudança compartilhada MEDIUM aprovada; gerir-agendamento é
HIGH pelos efeitos em terceiros, com delegação explícita antes da execução.
Nenhuma skill adicionada: CLI e referências resolvem a lacuna observada.

Catálogo de planos atualizado: Free individual, Teams, Organizations e
Enterprise; quota de API separada de reuniões e acesso efetivo. Manter Free.
Cálculo sintético com calcular-valor-plano.py: USD20/h, custos adicionais e
benefícios medidos zero; USD12 exige 0,6h/mês (36min), USD28 exige 1,4h (84min).
Equivalentes de contrato anual, não oferta de mensalidade avulsa. Sem benefício
medido, ambos os cenários têm ROI -1; não justificam upgrade. Mudança de plano
reabre avaliar-plano-servico e delta de catálogo, binding e referência.

Validação: 0 erros e 12 avisos de ceiling PENDENTE; classificação com 14
entradas e 0 problemas; commands sem delta, paridade Codex OK, diff sem erros de
espaço. Bindings permanecem não operacionais até evidência de principal,
ownership, steward e ceiling. Instalação e documentação não provam acesso à
conta. Dossiê liberado para limpeza por manifesto; nenhum destino depende dele.
— [Codex · 09-11-2026]

Limpeza efetiva CALCOM-AGENDAMENTO-2026-11-09: 372 temporários e manifesto
removidos pelo mecanismo nativo. Dossiê ausente e 32 destinos duráveis íntegros
por SHA-256 na leitura de volta. Cartão decidido removido após incorporação das
decisões. Nenhuma captura bruta foi arquivada. — [Codex · 09-11-2026]

## 09-11-2026 · Validação autenticada parcial de agendamento

Nobel informou login na CLI oficial e autorizou testes necessários, depois
commit, adiando a próxima CLI. Autorização explícita prevaleceu sobre o bloqueio
PENDENTE apenas para esta rodada de leitura; nenhum alcance da credencial foi
inferido. Sessão nativa consumida exclusivamente pela CLI, sem inspeção do
credential store. CAL_API_KEY continua via secret-run quando usada.

Seis GET autenticados bem-sucedidos (HTTP 200): identidade duas vezes para
reconciliar o nome de marca, eventos por username e sem filtro, calendários duas
vezes para confirmar schema. Perfil Orison/orison, fuso America/Sao_Paulo; um
calendário conectado e zero tipos de evento. Primeira tentativa restrita falhou
por DNS do sandbox, sem resposta HTTP; execução de rede escalada em seguida.
Saídas projetadas em memória, sem persistência de payload bruto ou segredos.

Guard temporário restringiu host api.cal.com, método GET, quatro endpoints,
redirects desativados e timeout; nenhum POST, refresh ou convite executado. Sem
tipo de evento, disponibilidade não foi testada. Não criar configuração de
agenda por inferência. Escritas, sincronização, billing e alcance completo da
credencial não foram validados. Binding registra conexão parcial e mantém
ceiling PENDENTE, ownership contratual e steward não comprovados.

Correção baseada na execução: calendars list --json retorna lista, não envelope;
alguns comandos descartam erro do SDK. A task exige HTTP e schema além de exit
code, e aceita login nativo feito pelo Nobel sob autorização expressa sem ler
segredos. Agente e tasks v2; atualização de referência e projeções no
fechamento. — [Codex · 09-11-2026]

Fechamento da validação parcial: validador com 0 erros e 12 avisos esperados de
ceiling pendente; classificação 14 entradas e 0 problemas; commands
sincronizados, paridade Codex OK e diff sem erro de espaço. Scripts e resultados
temporários de teste removidos após incorporação; nenhuma criação ou alteração
remota. — [Codex · 09-11-2026]

## 10-11-2026 · Inbound Meta Ads e nomenclatura outbound

Fechamento: META-INBOUND-OUTBOUND-2026-11-10. Nobel aprovou a ficha de mídia
paga com nomes inbound/outbound, aplicação retroativa ao Apollo e commit sem
teste remoto, pois a BM Orison ainda será criada. comercial/inbound recebe KB,
operador-inbound, cinco tasks e operacao-inbound com DEFINE. comercial/outbound
substitui comercial/prospeccao; operador-outbound e apollo-outbound substituem
os ids anteriores. Tasks: validar-conexao-outbound, pesquisar-prospects-outbound
e enriquecer-prospects-outbound. Commands, projeções e referências atualizados;
nomes antigos removidos das superfícies ativas. Histórico append-only
preservado. Renomear não autoriza emails, sequences ou CRM. Agendamento continua
comum às origens; venda e design mantêm seus gates. Inbound cobre mídia paga no
recorte aprovado, sem generalizar toda publicidade ou implementar conteúdo/SEO.

Execution Workflow abstrair-cli v2: inventário, planos e ficha aprovados;
HC-ABSTRAIR-CRIAR entregue ao criar-capacidade, conduzido na sessão pelo
arquiteto-ativos. Criar-kb, criar-task, criar-workflow e criar-agente aplicados
pelos moldes; camada de script dispensada, pois não há caso remoto manual
validado que justifique novo wrapper. Cálculo e validadores existentes reusados.
Nenhuma skill instalada. Retorno aceito após gates e revisão semântica local.

Origem: meta-ads 1.1.0 instalada via uv/Python 3.13; 72 ajudas offline, exit 0,
hashes e filhos anunciados reconciliados; mapa 72/72 com destino ou adiamento.
Wrapper meta-ads inspecionado, não executado: injeta token genérico por
secret-run. Captura com ambiente mínimo, dotenv desativado e audit hook
restritivo de arquivos/rede/processos. Nenhum auth status, credencial, MCP ou
conta acessado. SHA-256 do inventário de captura:
a354a109c70e7d76593cde328567b2b68d52c6760b91790bc47b30031e3e36d0. SHA-256 do
mapa funcional original (nomes corrigidos pela decisão acima):
f12e52c5cc1700cdb8fa7e8c5482f55fddc37e7903a56cdf976ecd485566b105. SHA-256 do
manifesto de origem no repositório anterior:
2f40514a5ad7568164a0b314825eb8c901016c69a66a80ef33d57d1de3d4a85e.

Repositório anterior, revisão 35e323a: agentes trafego/performance, workflow sessao-meta,
tasks planejar-sessao-meta/exportar-insights-meta, KBs de efeitos e performance,
guia de integração, classificador de tools e hook lidos como inspiração. Sem
cópia direta de código/conteúdo, dados, IDs de conta, thresholds, público,
marca, regras CTWA ou Trello. Nenhum arquivo do repositório anterior alterado. Invariantes:
plano antes da escrita, gates por efeito, fonte junto da conclusão e
reconciliação antes de retry. Não transportar DRAFT do MCP para PAUSED da CLI.

Trace testar-promocao: origem local de campo, recorrência no segundo contexto
não demonstrada; invariant separável proposto, Orison plausível ainda sem BM.
Decisão keep local para os artifacts do cliente; tooling interno novo pela
aprovação explícita do Nobel, sem Domain Pattern ou promoção universal validada.
Fases finais de lifecycle não satisfeitas; nenhum novo dever com o cliente.
Manutenção dos ativos internos: arquiteto-ativos. Simplicity PROSSEGUIR: cinco
operações distintas e workflow por checkpoints humanos; Naming QUALIFICAR:
inbound/outbound por função, não marca. Grupo 14 para agente/tasks/workflow, KB
grupo 1, binding grupo 11, projeções grupo 8; outbound continua grupo 12.

Plano econômico: distinguir acesso API, tarifa do conector e mídia, sem inventar
Free/Pro. Documentação Meta devolveu 429/login; quota, custo, permissões e saldo
continuam pendentes. PyPI indicava 1.3.1; pacote testado permanece 1.1.0, sem
upgrade. Catálogo guarda fontes e lacunas. Cenários locais BRL/mês, mídia 500 e
operação 100: margem 600 gera saldo 0/ROI 0; margem 900 gera saldo 300/ROI 0,5.
Calcular-valor-plano reproduziu resultados; não são orçamento ou retorno real.

Binding meta-inbound-orison permanece PENDENTE, validated null. Nome candidato
META_ADS_ORISON_TOKEN não prova existência. MCP/token da conta de cliente externo não são
fallback. Nenhuma configuração MCP, permissão, hook, campanha ou gasto alterado.
HIGH exige delegação específica, leitura de volta e comparação disponíveis; sem
mecanismo determinístico, execução delegada de escrita retorna ao humano.

Revisão local dos cenários do DEFINE: BM/ceiling ausentes bloqueiam chamadas;
conta de cliente não substitui Orison; aprovação de preparo não ativa; PAUSED é
escrita; timeout não repete; análise e preparo sem aplicação terminam sem
ativar; modificação existente mantém aval próprio; sem comparação, escrita não
delega. Conferência documental, não teste de enforcement ou execução remota.
Gates: validar-ativos 0 erros, 17 avisos de ceiling PENDENTE; classificação 15
entradas, 0 problemas; commands sem delta; paridade Codex OK; diff sem erro de
espaço. Material pronto para encerramento por manifesto; síntese e limites
preservados. — [Codex · 10-11-2026]

Limpeza efetiva META-INBOUND-OUTBOUND-2026-11-10: 82 arquivos temporários e
manifesto removidos pelo script nativo. Dossiê ausente; 51 destinos duráveis
íntegros por SHA-256 na leitura de volta. Nenhum dado do repositório anterior ou fonte
ainda em uso removido; sem cópia bruta arquivada. — [Codex · 10-11-2026]

## 19-11-2026 · Inteligência LinkedIn CLI First em outbound e inbound

- Necessidade: incorporar a pesquisa sobre a melhor versão Desktop do LinkedIn
  para a estação Linux da Orison, alternativas de CLI/MCP e fluxos agênticos CLI
  First de Heavy Users (aquecimento relacional, postagens e prospecção outbound)
  nos domínios `comercial/outbound` e `comercial/inbound`.
- Ativos criados:
  `kb/comercial/outbound/concepts/sinais-e-aquecimento-relacional.md`,
  `kb/comercial/outbound/patterns/prospeccao-combinada-linkedin-apollo.md`,
  `kb/comercial/outbound/references/linkedin-superficie-e-limites.md`,
  `kb/comercial/inbound/concepts/conteudo-e-sinais-de-atracao.md`,
  `kb/comercial/inbound/patterns/publicacao-e-captura-organica-cli.md`.
- Ativos atualizados: `kb/comercial/outbound/index.md`,
  `kb/comercial/outbound/quick-reference.md`, `kb/comercial/inbound/index.md`,
  `kb/comercial/inbound/quick-reference.md`, `kb/_index.yaml` (`outbound` v3,
  `inbound` v2) e `README.md` (via sincronizador).
- Origem: pedido direto do Nobel em 19-11-2026; pesquisa armazenada fora do
  repositório em `~/.local/state/deep-research/linkedin-cli-first-elpis/`;
  documentação oficial Microsoft Learn (`Posts API`, `Share on LinkedIn`,
  `Rate Limits`), `LinkedIn User Agreement` (Seção 8.2), `Apollo CLI 2.1.0` e
  inspeção local do ambiente Ubuntu 26.04.1 LTS (Wayland, i5-4590, 15 GiB RAM).
- Escopo de validade: geral para a operação comercial da Orison (`outbound` e
  `inbound`); não altera os gates da `DR-07` em `comercial/venda` nem cria
  subtópico novo sem decisão do Nobel.
- Teste: verificação HTTP das fontes primárias, inspeção local dos pacotes e
  atalhos PWA do ambiente, formatação com `md-format` e validação estrutural.
- Validador: `python3 scripts/engenharia/validar-ativos.py` com 0 erro e 17
  avisos pré-existentes de ceiling PENDENTE. — [AGY · 19-11-2026]

## 19-11-2026 · Tech Stack Orison

Pedido do Nobel em 19-11-2026: mapa dos softwares usados em cada área, dentro do
programa que torna a Elpis um harness de acesso aos sistemas externos (CLI
primeiro, MCP ou API em segundo caso, plano gratuito primeiro).

Criado `artefatos/tech-stack.yaml` v1: 25 softwares com papel, áreas da Nova
Orison (`~/Palantir/orison`), interface, plano, estado e a fila proposta das
próximas abstrações. Aponta para `PLANOS_SERVICOS.yaml`,
`INTEGRATION_CONTRACTS.yaml` e `~/dotfiles/docs/services.md`, sem duplicá-los.
Substitui as linhas "Integrações previstas" do `ARCHITECTURE.md`; ponteiros em
`README.md`, `artefatos/README.md` e `AGENTS.md`.

Origem: estado local (validador, registro, contratos, CLIs instaladas e ajuda de
nível superior de `ntn`, `cf` e `hostinger` em HOME isolado; a ajuda do `cf`
gravou `~/.config/cloudflare/state.json` no HOME temporário) e três pesquisas
web de 19-11-2026 em fontes oficiais (handoffs agy 261119-201918, 261119-201929
e 261119-201940; relatórios fora do repositório). Números de plano são
preliminares até `avaliar-plano-servico` rodar em cada abstração; afirmações
conferidas por amostragem: Autentique, `gws` e Bitwarden Secrets Manager.

Escopo de validade: retrato de 19-11-2026; estado e fila mudam a cada rodada.
Não ativa binding, não altera plano nem concede authority. A auditoria das
quatro rodadas anteriores (deployment, outbound, agendamento e inbound) achou
gates locais limpos e nenhum binding operacional: os cinco seguem com ceiling
PENDENTE. Ajustes do método aguardam decisão do Nobel (cartão em `founder/`).

Gates: YAML lido por `yaml.safe_load`; cada binding do registro aparece no mapa
e cada área existe em `~/Palantir/orison`; validador com 0 erro e 17 avisos
pré-existentes de ceiling PENDENTE; commands sem delta. — [Claude · 19-11-2026]

## 19-11-2026 · Abstração de software até o binding operacional

Origem: decisões 1A e 2A do Nobel de 19-11-2026, briefing do Chief,
`abstrair-cli` v2 e política `escrita-externa` em
`~/dotfiles/docs/services.md`.

O Execution Workflow `abstrair-cli` v3 recorta a necessidade antes da captura,
prioriza CLI adequada e retorna de `criar-capacidade` para o credenciamento
humano. A nova task `ativar-binding` v1 instala e testa o guarda e coordena a
validação de leitura pelo operador. A entrada candidata só passa ao contrato
canônico com conexão validada. `encerrar-abstracao-cli` v2 registra o estado
`operacional` e confere o hash do mapa pelo recibo do fechamento, pois o
limpador não aceita o mapa como destino do manifesto.

Escopo de validade: futuras rodadas de abstração. A decisão 2A se aplica
somente a contas próprias da Orison. Conta de cliente segue a delegação
comprovada do cliente. A task nova integra o grupo 3 da classificação de
artifacts (Tooling/Deployment, Shared Orison Mechanism, Orison Shared
Lifecycle). Os cinco bindings registrados seguem PENDENTE.

Gates locais: validador com 0 erro e 17 avisos preexistentes de ceiling
PENDENTE, seis suítes de engenharia com 123 testes aprovados, paridade Codex
aprovada e commands sincronizados sem pendências. Conferidos a ordem dos
sete passos, o retorno de `HC-ABSTRAIR-CRIAR` e a integridade das entradas
do contrato de integrações. Validação de conta e teste do guarda em runtime
ficam para a rodada de cada binding.

## 19-11-2026 · Tech Stack Orison v2

Decisões do Nobel em 19-11-2026: 1A, 2A, 3A, 4C e 5B (registradas na fila de
`artefatos/tech-stack.yaml`; 1A e 2A também na diretriz, no DEFINE de
`abstrair-cli` v3 e no cabeçalho de `INTEGRATION_CONTRACTS.yaml`). Cartão de
decisão removido depois do registro.

Delta da v1: saem Slack, Trello e DigitalOcean; comunicação e discovery com
cliente ficam em Notion, WhatsApp, e-mail e reuniões. Fathom substitui a
transcrição local (4C). Bitwarden (com bws) e TestSprite vão para
engenharia/seguranca. Entram como planejados Autentique, Resend, gws e bws (5B)
e, a pedido do Nobel para comercial/market-prior, a base local de CNPJ dos dados
abertos da Receita Federal e a Places API do Google. Novo estado `planejado`.

Origem: pesquisa web de 19-11-2026 (handoff agy 261119-205009, relatório fora
do repositório); números preliminares até `avaliar-plano-servico` rodar em cada
rodada. Guarda escrita-externa para vercel, netlify, apollo e calcom e seção do
plugin do Notion integrados nos dotfiles (handoff codex 261119-205118; suites
escrita-externa e handoff aprovadas; `dotfiles-check` limpo). Bindings seguem
PENDENTE até a ativação de cada um. — [Claude · 19-11-2026]

## 19-11-2026 · Ativação de Cal.com e Apollo

Primeira aplicação de `ativar-binding` (abstrair-cli v3), retroativa para os
bindings `calcom-agendamento` e `apollo-outbound`. O Nobel autorizou a ativação
(fila 3A) e reconfirmou em 19-11-2026 as sessões nativas e a titularidade das
contas próprias da Orison (passo `credenciar`).

Barreira: shims e seções `[calcom]` e `[apollo]` do guarda escrita-externa
(dotfiles 076b71b), com suite aprovada e rota resolvida pelo shim em sessão de
agente; os comandos das tasks de validação classificam como leitura. Ceiling
DENTRO pela decisão 2A: sessão de conta inteira, delegação de conta inteira,
reservado barrado por concessão.

Validação somente leitura pelas tasks do operador, com saída projetada e sem
payload bruto. Cal.com: perfil orison, fuso America/Sao_Paulo, um calendário
conectado e nenhum tipo de evento, então disponibilidade e booking seguem sem
teste. Apollo: conta Orison, 75 créditos de lead restantes, ciclo até
14-12-2026 e limites de busca de pessoas do Free; o 403 de 06-10-2026 segue sem
reprodução. `PLANOS_SERVICOS.yaml` recebe saldo observado e reset do Apollo;
tech-stack marca os dois como operacionais e os tira da fila. Nenhuma escrita
externa. — [Claude · 19-11-2026]

## 20-11-2026 · Injeção de segredos por conta de máquina

- Necessidade: injetar uma variável por nome com leitura restrita ao projeto
  da área. Primeiro mapeamento: `NOTION_CRM_API_TOKEN` em `comercial-campo`.
- Ativos: subtópico `engenharia/seguranca`, KB funcional, task
  `validar-injecao-de-binding`, agente dono `arquiteto-ativos` e projeções.
  Contrato `bitwarden-cofre-maquina` com teto PENDENTE, plano `bitwarden-sm`
  e mapa com Bitwarden em `abstraido`. Dotfiles mantém `secret-run`, o perfil
  de cache, o mapeamento, o guarda e o procedimento de credenciamento.
- Origem: decisão do Nobel em 20-11-2026, dossiê Bitwarden de 19-11-2026
  (SHA-256 agregado
  `9bd8e927bc51871cab0d9faa05107c79170fee8472074d5dc20c62aa708b885b`)
  e release oficial `bitwarden/sdk-sm` tag `bws-v2.1.0` (commit `0520690`).
  ZIP Linux x86_64 GNU conferido contra a API de releases do GitHub,
  SHA-256 `ba8233c3a4aee5d43e3c73bbd04d99e9bc5aba13bbbfd06d89b073abe732b860`.
  Binário instalado em `~/.local/bin/bws`, SHA-256
  `e6982cfac1094d9bbcc981101a277739b116da14cba9afb0bf556d1c2bf4153c`.
- Escopo de validade: Linux x86_64, conta própria da Orison, partida assistida
  pelo Password Manager desbloqueado. O grant comprovado e a leitura do
  consumidor pertencem à ativação.
- Teste: `verificar suite tests/secret-run.py tests/escrita-externa.sh` com
  ambas as suítes aprovadas. A rota instalada confirmou `bws 2.1.0` e
  bloqueou `bws secret list` com código 3 em ambiente isolado de agente.
- Validador: 0 erros e 12 avisos de teto PENDENTE, um da unidade nova.
  Índice, command e projeção Codex regenerados. Aceite pelo Chief pendente.

— [Codex · 20-11-2026]

## 20-11-2026 · Binding Notion CRM

Construção de `abstrair-cli` v3 pela camada de criação. O Nobel aprovou
`comercial/crm`, bases novas e chaves CNPJ e email em 20-11-2026.
A função acompanha contas, contatos e oportunidades. A seleção e os gates
permanecem em `comercial/venda`. A API em versão fixa e o adaptador tipado
delimitam propriedades e relações. O `ntn` pessoal passa pelo shim em sessão
de agente.

Ativos: KB em `kb/comercial/crm/`, três tasks em `tasks/comercial/crm/`,
`operador-crm` e seus commands e projeções, `scripts/comercial/crm.py` e
`scripts/comercial/testes/crm-teste.py`. Contratos `notion-crm` e plano
`notion`, registro do subtópico e mapa do software atualizado para
`abstraido`. Nos dotfiles, seção `[ntn]`, shim, auditoria de conta de máquina
em `secret-run`, testes e documentação em `docs/services.md`.

Origem: ficha e estrutura do CRM de 20-11-2026, pesquisa de planos de
19-11-2026, documentação oficial Notion Public API e manual de DV de CNPJ da
Receita Federal. Os dados do CRM próprio e os respectivos pais delimitam
este binding. O script reconcilia criação de oportunidade pela combinação
conta × problema. Titularidade e grants serão conferidos na ativação.

Testes: 13 casos com servidor HTTP sintético, 12 em `secret-run`, e suite
`escrita-externa` com 21 testes do guarda e regressão Asaas, todos aprovados.
`sincronizar-commands.py --verificar` retornou zero deltas, paridade Codex OK
e `validar-ativos.py` retornou 0 erros e 15 avisos de ceiling pendente, três
deste binding. Revisão e aceite da construção ficam com o Chief.
O binding segue `PENDENTE`, sem validação autenticada. O dossiê permanece
disponível para a ativação.

— [Codex Worker · 20-11-2026]

## 20-11-2026 · Receita CNPJ e Google Places em outbound

Construção de `abstrair-cli` v3. As fichas aprovadas e as decisões do Nobel de
20-11-2026 delimitam descoberta B2B, quadro proprietário por CNPJ e
conferência de localização. Projeto Places dedicado com faturamento e quotas
dentro das franquias. Nominatim adiado. Escopo de validade: contas-alvo da
Orison em `comercial/outbound`, sob `operador-outbound`.

Origem: índice WebDAV, layout oficial da Receita, OpenAPI da BrasilAPI e
documentação de campos, preço e políticas da Places API (New). Hashes
agregados das capturas de 20-11-2026 em ordem Receita e Places:
`3cebd8e121eb43181f4619640355c4fe13f33f535bb76208aa89d648ec652454` e
`8166f5f54282eb19f37d4762a49bf8e096e2d36da36102d1535e44f7af3f8e83`.

Ativos: `cnpj.py` e `locais.py` em `scripts/comercial/`, duas referências de
KB, tasks para carga, busca, consulta do quadro, validação do Places e
localização. Atualizados agente, menu, projeção Codex e rota de gravação do
ID pela task do CRM. `receita-cnpj-publico` usa publicação e API públicas.
`google-maps-places` depende de credencial e ceiling PENDENTE. Planos e fila em
`tech-stack.yaml` atualizados para `abstraido`. Dotfiles mapeia
`GOOGLE_MAPS_API_KEY` no bws `comercial-campo` e registra o credenciamento.

Gates: 7 testes de CNPJ (fixtures e dois domínios reais do dossiê), 7 de
Places, 14 de regressão CRM e 14 de `secret-run`, todos aprovados offline.
SKUs, bindings, fila e projeção Codex conferidos. Sincronização de commands
com zero delta residual. Validador com zero erro e 16 avisos de ceiling
PENDENTE, dois do Places. Revisão e aceite pelo Chief, seguidos de carga
integral da Receita e ativação da integração Google.

— [Codex Worker · 20-11-2026]

## 20-11-2026 · Ativação do cofre de máquina e do CRM

Aplicação de `ativar-binding` (abstrair-cli v3) aos bindings
`bitwarden-cofre-maquina` e `notion-crm`, depois do credenciamento do Nobel
(organização Orison no Secrets Manager Free, três projetos e contas de máquina
por área, tokens no cofre e conexão interna Elpis CRM).

Cofre de máquina: a primeira auditoria acusou os três tokens sem a chave de
decriptação. O `secret-run` passou a classificar as falhas do bws em
vocabulário fixo, sem texto bruto (dotfiles d8a78a9), e o Nobel refez os
tokens. `secret-run --auditar` mostrou cada conta de máquina lendo só o
próprio projeto, e a leitura do consumidor com o token injetado autenticou o
bot Elpis CRM. Ceiling DENTRO.

CRM: a primeira validação recusou a conexão compartilhada na página Orison,
acima do CRM; o Nobel a restringiu à página CRM. O adaptador deixou de exigir
o CRM na raiz do workspace, porque o alcance é provado pela busca. `crm.py
validar` confirmou identidade, alcance e esquema dos três data sources.
Ceiling DENTRO; escritas ao vivo ficam para o primeiro uso real.

Gates: validador com zero erro; testes do CRM, do `secret-run` e do guarda
aprovados. — [Claude · 20-11-2026]

## Controladoria — Asaas e Autentique, 20-11-2026

Origem nas fichas aprovadas pelo Nobel em 20-11-2026, na API REST v3 do Asaas, na
API GraphQL v2 do Autentique e no guarda `escrita-externa` dos dotfiles.
`controladoria` e os subtópicos `financeiro` e `contratos` têm escopo de
contas próprias e foram registrados em `topicos.yaml`.

Entram `operador-controladoria`, duas KBs e seis tasks de validação, consulta
e escrita reservada. `scripts/controladoria/` contém os adaptadores, o diário
compartilhado e testes offline com servidor falso. Os bindings
`asaas-controladoria` e `autentique-contratos` aguardam titularidade, grants,
credenciamento e aceite da rota real. As entradas de plano e mapa registram
Básico PJ a conferir e Autentique Free com teto de 10 por mês. Os dossiês
temporários permanecem disponíveis ao Chief para aceite e ativação.

## 20-11-2026 · Ativação do Asaas

Aplicação de `ativar-binding` ao binding `asaas-controladoria`. O Nobel criou
três chaves segregadas na conta própria (leitura, cobrança sem estorno e
fiscal) e gravou-as no bws `controladoria`, com o token do Autentique. Os
nomes provisionados (`ASAAS_LEITURA_API_KEY`, `AUTENTIQUE_API_KEY`) passaram a
valer nos adaptadores, no mapa de segredos e no guarda; a chave de leitura com
nome próprio dispensou a virada de mapeamento do nome legado.

Validação: `asaas.py validar` retornou LEITURA_VALIDADA nas cinco rotas de
leitura; as chaves de cobrança e fiscal autenticaram só com GET. O wrapper
humano passou a ler em produção com a chave de leitura e a recusar escrita.
Ceiling DENTRO. O Autentique segue PENDENTE até existir a pasta própria dos
contratos, que `controladoria.toml` exige. — [Claude · 20-11-2026]

## 20-11-2026 · Ativação do Autentique

Aplicação de `ativar-binding` ao binding `autentique-contratos`, depois que o
Nobel criou a pasta Contratos Orison. A pasta tem id de 40 hexadecimais, como
documentos e usuários, embora a API tipe o campo como UUID; o adaptador passou
a aceitar esse formato na configuração. `controladoria.toml` fixa organização,
principal e pasta. `autentique.py listar-documentos` conferiu identidade e
pasta (vazia) e `uso` mostrou 0 de 10 criações no mês. Ceiling DENTRO pela 2A;
envios reais ficam para o primeiro contrato, com concessão. — [Claude · 20-11-2026]

## 20-11-2026 · Construção de reuniões comerciais

Origem na documentação Fathom REST `external/v1` (OpenAPI 3.1.1, versão
1.0.0), nas decisões 2A e 4C de 19-11-2026 e nas decisões 1B, 2A e 3A de
20-11-2026. Hash agregado da captura documental
`34214c943f129e6b27b5b48992f3901c1299d67e794fe72189345ae369261d07`.
Proveniência em [List meetings](https://developers.fathom.ai/api-reference/meetings/list-meetings),
[Get transcript](https://developers.fathom.ai/api-reference/recordings/get-transcript)
e [Get summary](https://developers.fathom.ai/api-reference/recordings/get-summary).

Entram o subtópico `comercial/reunioes`, o adaptador `reunioes.py`, duas
tasks do `operador-crm`, a documentação da KB, o plano e o External Binding
`fathom-reunioes`. Os dotfiles registram as quatro operações no guarda e a
referência `FATHOM_API_KEY` no projeto `comercial-campo`. Controladoria
encaminha o cadastro local após a assinatura. Retenção segue manual na conta.

Gates do Worker passaram offline com 10 testes do adaptador, 23 do guarda e
zero erro no validador de ativos. Indexação em `kb/_index.yaml` ficou fora
do escopo do Worker. O binding mantém ceiling PENDENTE e validação vazia.
O Chief confere a entrega, a conta, a chave e a leitura sanitizada antes de
aceitar e ativar.

## 20-11-2026 · Ativação da base de CNPJ da Receita

Aplicação de `ativar-binding` ao binding `receita-cnpj-publico`, depois da
carga integral da competência 2026-11. As duas primeiras tentativas falharam
(download cortado pelo servidor e empresa repetida) e a terceira morreu com o
fim da sessão do Chief; a carga final rodou como serviço de usuário e
reaproveitou o cache mensal. Resultado ATUALIZADA: 14.722.110
estabelecimentos, 13.384.176 empresas, 14.798.170 sócios, nenhum
estabelecimento sem empresa, SQLite de 8,6 GB. Consultas de amostra (busca
por CNAE, município e UF, busca por nome e consulta de um CNPJ com quadro)
responderam em menos de 1 s. Ceiling DENTRO por leitura pública sem
credencial. No mesmo dia o Chief aceitou a construção de reuniões comerciais,
com a KB indexada por ele; aquele binding segue PENDENTE. — [Claude · 20-11-2026]

## 20-11-2026 · Migração de reuniões comerciais para Fireflies

A decisão 1A troca o fornecedor de `comercial/reunioes` pelo Fireflies Free.
O adaptador usa documentos GraphQL fixos para listar metadados, ler
transcrição ou resumo após a regra 2A e consultar o uso da conta em
`validar`. O ID na saída `recording_id` passa a ser texto. As quotas do Free
e a retenção manual ficam no catálogo de planos. Fontes do fornecedor
em [Transcripts](https://docs.fireflies.ai/graphql-api/query/transcripts),
[Transcript](https://docs.fireflies.ai/graphql-api/query/transcript),
[User](https://docs.fireflies.ai/schema/user) e
[Limits](https://docs.fireflies.ai/fundamentals/limits).

O binding `fireflies-reunioes` fica com ceiling PENDENTE e `validated` nulo.
O guarda preserva as quatro operações de leitura e o segredo tem referência
`FIREFLIES_API_KEY` no projeto `comercial-campo`. Passaram offline 13 testes
do adaptador, 23 do guarda e o validador de ativos com zero erros. O Chief
mantém a ativação após conferir titularidade, plano, compartilhamentos,
delegação e leitura sanitizada na conta própria.

## 20-11-2026 · Gate de conta no abstrair-cli

Delta no passo `classificar` do workflow `abstrair-cli` (v3) e teste de aceite
11 no DEFINE, pela retro do arc arc-261120-190408-w4 (piece p-261120-02).
Fornecedor sem conta da Orison só tem a ficha aprovada depois que o Nobel
cria a conta e chega à página da chave na estação. Origem: o adaptador do
Fathom foi construído antes do cadastro, que exigia app desktop sem versão
para Linux; a capacidade passou ao Fireflies. — [Claude · 20-11-2026]

## 20-11-2026 · Ativação do Fireflies

Aplicação de `ativar-binding` ao binding `fireflies-reunioes`, depois que o
Nobel criou a conta Fireflies com a Gmail da Orison, gravou
`FIREFLIES_API_KEY` no bws `comercial-campo` e destravou o cofre. O Chief
criou `~/.config/orison/reunioes/conta.toml`, fora de git, com o titular. A
primeira validação falhou com `resposta_invalida`: conta nova devolve
`num_transcripts` nulo antes da primeira transcrição. O adaptador passou a
tratar nulo como zero, com teste novo (14 no total). `reunioes.py validar`
conferiu o titular e devolveu zero reuniões e zero minutos; `listar`
respondeu sem reuniões. Ceiling DENTRO pela 2A; transcrição e resumo se
provam na primeira reunião gravada. — [Claude · 20-11-2026]

## 20-11-2026 · Atualização automática da base de CNPJ

Pedido do Nobel: a sequência de dados não pode depender de passo manual.
`cnpj.py atualizar` passou a devolver `JA_ATUALIZADA`, sem download nem
recarga, quando a competência publicada e o recorte já estão na base;
`--forcar` recarrega a mesma competência. Teste novo e ajuste do teste de
recarga com falha (13 no total). Timer `orison-cnpj` no dotfiles confere toda
segunda às 04h, com `Persistent`; a execução manual do serviço gravou
`JA_ATUALIZADA` no log. A busca já devolve o CNPJ que alimenta a consulta do
quadro, encadeada pelo operador-outbound. — [Claude · 20-11-2026]

## 20-11-2026 · Ativação dos conectores Gmail e Google Calendar

Bindings `google-gmail-orison` (operador-crm) e `google-agenda-orison`
(operador-agenda), por conector nativo do claude.ai, com a Gmail da Orison
como titular. O inventário real do Gmail tem 31 tools, inclusive envio,
resposta, encaminhamento, lixeira e exclusão, ausentes da página de
referência do Google; o guarda foi corrigido tool a tool (dotfiles 6b03123).
`list_labels` e `list_calendars` validaram a conexão sem ler mensagem.
Ceiling DENTRO só no Claude Code; os apps do Codex seguem sem guarda e o
bloqueio nos Workers fica pendente. — [Claude · 20-11-2026]

## 20-11-2026 · Mecanismos de descoberta e enriquecimento de empresas

Rodada Overture Maps e Apify do abstrair-cli v3, sob as decisões 1A e 2A
de 20-11-2026 e a 2A de 19-11-2026. Origem da ficha: seção 4 de
`artefatos/temporarios/apify/bruta/pesquisa-scrapers.md`, schema e preços
do actor e catálogo STAC público. Escopo: descoberta de pessoas jurídicas
no Brasil, enriquecimento local e execução complementar em conta própria.

`lugares.py` publica o recorte atômico e cruza nome, município e CEP ou
endereço com CNPJ em somente leitura. `apify.py` limita o actor fixo por
orçamento, aplica guarda antes do secret-run, reserva no SQLite e deduplica
por placeId. `sites.py` lê home e contatos no mesmo domínio sob robots.txt.
O módulo comum concentra o filtro institucional e a oposição. A KB outbound
v5, os três bindings, o catálogo de planos e as unidades systemd registram
as interfaces e os limites.

Evidência: DuckDB v2.0.1 com SHA-256 do asset oficial conferido, httpfs core
assinado e release Overture `2026-11-18.0` extraído em amostra isolada de
Santos, com 23.559 IDs distintos. Rechecagem retornou `JA_ATUALIZADA`.
O casamento com Receita sintética encontrou os dez IDs esperados. Passaram
16 testes offline dos adaptadores e 24 casos do guarda do dotfiles.
O inventário de ativos ficou com zero erros. Carga integral, ativação do
timer, validação de credencial Apify, orquestração e aceite do Chief ficam
pendentes. — [Codex · 20-11-2026]

## 20-11-2026 · Fluxo único de prospecção outbound

A rodada encadeia as interfaces aceitas em `3272928` e as decisões 1A e 2A
de 20-11-2026. A task `montar-shortlist-outbound` v1 chama
`scripts/comercial/prospeccao.py`. Escopo de validade: contas B2B da Orison,
base local primeiro, um recorte municipal por execução Apify autorizada e
upsert de Contas por CNPJ. A shortlist guarda o quadro e separa a auditoria
por finalidade. A referência do domínio e o operador-outbound v4 apontam
para a task. Os mecanismos anteriores seguem como interfaces pontuais.

Evidência: 13 testes da orquestração e 16 testes da descoberta aprovados
offline. Validador com zero erros e 14 avisos, incluindo o ceiling
pendente de Apify. Commands e espelho Codex gerados. O telefone comercial
segue local até o CRM aceitar o campo em Contas. Publicação da base
integral da Overture, ativação do Apify e aceite do Chief pendentes.
— [Codex · 20-11-2026]

## 21-11-2026 · Ativação da descoberta e telefone em Contas

Decisão 1A do Nobel em 21-11-2026: Contas ganhou a coluna Telefone
(phone_number) e a descrição do CNPJ passou a citar o formato alfanumérico,
pelo plugin do Notion com autorização de esquema concedida pelo Nobel.
`crm.py registrar-conta` aceita `--telefone`; `prospeccao.py registrar` envia
o telefone comercial de fonte independente do Google. O casamento da Overture
passou a aceitar prefixo em palavras inteiras e CEP de 5 dígitos com nome
exato, e o cruzamento Apify usa a mesma régua sobre o endereço cadastral.
Perfis de rede social deixaram de contar como site, redirecionamento sob o
mesmo rótulo do `.br` é aceito e números 0800 ficam fora do E.164.
`overture-lugares-publico` e `sites-empresas-publicos` validados; a Overture
ficou operacional na tech-stack.

Evidência: carga integral da Overture com 5.888.576 lugares. Em 400 CNPJs
ativos de quatro municípios, o casamento subiu de 32 para 53 (13%) em 1,7 s.
O primeiro `montar` real leu três sites corporativos sem falha. Passaram 19
testes da descoberta, 14 da prospecção e 14 do CRM; validador com zero erros.
`apify-locais` aguarda a validação online do token. — [Claude · 21-11-2026]

## 21-11-2026 · Encerramento de seis dossiês de abstração

O Nobel notou dossiês já incorporados ainda em `artefatos/temporarios/`: a
etapa de encerramento ficou para trás nas rodadas de 19 e 20-11-2026. Pela
decisão de 08-11-2026 e pela task `encerrar-abstracao-cli`, saem os dossiês
cujos bindings estão DENTRO e validados e cujo conteúdo útil está em KB,
tasks, scripts, agentes e contratos. Mapa `artefatos/tech-stack.yaml` com
SHA-256 `5c50c02a2e18776c9d78795d600ea8c5e38689bb82cc615301ecb2d8f2d0ce23`
no fechamento; nenhuma entrada cita os dossiês.

| Dossiê | Marca | Binding | Arquivos | Agregado | Captura |
| --- | --- | --- | --- | --- | --- |
| asaas | fechamento-261121-asaas | asaas-controladoria | 34 | 32556abf9f3ee46b | a9d97afdcda7b5e2 |
| autentique | fechamento-261121-autentique | autentique-contratos | 24 | b78c7d7808a4c120 | 0d4a6744541a9aa8 |
| bitwarden | fechamento-261121-bitwarden | bitwarden-cofre-maquina | 11 | 4fdd5fc95eb489c8 | 7b0bb3c577eb96fa |
| receita-cnpj | fechamento-261121-receita-cnpj | receita-cnpj-publico | 16 | 66a539aae59d282a | 9ce242973a390243 |
| google | fechamento-261121-google | google-gmail-orison, google-agenda-orison | 6 | badd47b5be20391d | 3e442d3f3fb3ec9a |
| apify | fechamento-261121-apify | apify-locais | 1 | 247e19ee430f79d7 | sem manifesto |

Ficam para retomada: `notion` (a segunda volta, de projetos, usa a ficha),
`fathom` (a opção de captura local com faster-whisper, prevista na decisão 1B,
ainda não foi destilada) e `google-maps` (Places adiado, software
`abstraido`). Agregado e captura são os 16 primeiros hexadecimais do SHA-256.
— [Claude · 21-11-2026]

Resultado do encerramento de 21-11-2026: os seis manifestos conferiram e o
limpador removeu 92 arquivos (asaas 34, autentique 24, bitwarden 11,
receita-cnpj 16, google 6, apify 1), com destinos preservados e gates de
ativos e commands aprovados. — [Claude · 21-11-2026]

## 21-11-2026 · Lista de ligação com sócios e recarga com telefones

O Nobel definiu cold calling manual, cerca de 50 ligações por dia, sem
discador, pedindo o decisor pelo nome. `prospeccao.py montar` passa a gravar
`ID-ligacoes.md` (0600) ao lado da shortlist: números ligáveis com tipo e
origem, até três pessoas físicas do quadro com gestão primeiro e uma seção de
contas sem número ligável. Conta já listada fica de fora, com paginação
`cnpj.py buscar --depois`; `--repetir` desliga. `opor` grava pedido de não
contato e `ligacoes` regera a lista. Ativos: `scripts/comercial/prospeccao.py`,
`cnpj.py`, `contatos-pj.py`, testes, task `montar-shortlist-outbound` e KB
outbound (quick-reference, receita-cnpj, overture-maps e sites-empresas).

A competência 2026-11 no esquema 2 foi publicada às 01:21, em 31 minutos com
os ZIPs em cache: 14.722.110 estabelecimentos, 13.493.567 com telefone e
175.187 números em 5 ou mais empresas. O casamento Overture com prova por
telefone chegou a 69 de 400 CNPJs (17%), ante 53 (13%). Primeira lista real
(CNAE 2222600, Joinville/SC, porte demais): 13 contas, 9 ligáveis, todas com
decisor, gasto zero. A coluna Telefone no Notion passou a citar a Receita, com
a autorização de esquema do Nobel, e o token Apify fica sem restrição de actor,
por decisão dele. Testes prospeccao 17, cnpj 15, descoberta 20 e crm 14 OK;
validar-ativos com 0 erro. — [Claude · 21-11-2026]

## 21-11-2026 · Telefone do Google no CRM e sessões locais das CLIs

O Nobel decidiu que o telefone vindo do Apify (Google Maps) também vai a Contas
no CRM, para manter o outbound o mais inteligente possível. `prospeccao.py`
envia o primeiro número de contato que não seja compartilhado, inclusive o do
Google; a lacuna antiga dá lugar a `so_numero_compartilhado`. A regra da API
Places, que só deixa persistir o `place_id`, continua. Ajustados as tasks
`montar-shortlist-outbound` e `registrar-crm`, as quick-references de outbound
e CRM, o contrato `apify-locais` e o mapa de softwares. As descrições das
colunas Telefone e Google place_id no Notion esperam nova autorização de
esquema.

Sessões locais conferidas por chamada de identidade, sem ler credencial:
vercel (orisoncorp), netlify (Orison AI), gh (orisoncorp), cf, supabase
(projeto Orison em us-east-1, pausado), testsprite (workspace Orison, owner) e
hostinger (OAuth; domínio orison.com.br e Starter Business Email até
16-11-2027, sem renovação automática; nenhuma VPS). A aws está sem credencial
local. Os contratos `vercel-deployment` e `netlify-deployment` passam a
identificar a sessão local; o ceiling segue PENDENTE até o teste do guarda. O
Nobel reclassificou a Hostinger como recurso sobretudo de engenharia. Testes
prospeccao 18 e crm 14 OK; validar-ativos com 0 erro. — [Claude · 21-11-2026]


## 21-11-2026 · Infraestrutura Hostinger

Origem: ficha aprovada pelo Nobel em 21-11-2026, decisões 1B, 2A e 3A,
inventário e planos Hostinger e ajuda da CLI oficial 5.3.0; agregado da captura
`b821db74fc1ee59f`. Escopo de validade: conta própria da Orison e versão
observada; a conexão, o guarda e o primeiro uso permanecem pendentes.

Subtópico infraestrutura e KB definem ambiente e fronteira de deployment; KB
de deployment recebe o adaptador de hospedagem. Tasks de validação e setup VPS
e agente operador-deploy cobrem leitura e escrita sob authority delimitada.
Binding hostinger-conta permanece com ceiling PENDENTE; catálogo de planos e
tech-stack registram o retrato datado. Teste de todas as unidades:
`validar-ativos.py` 0 erros e 15 avisos de ceiling;
`sincronizar-commands.py --verificar` 0 pendências; `md-format --check` nos
Markdown alterados passou. Projeção Codex gerada; auditoria de paridade falhou
por espelho ausente `operador-controladoria`, fora do escopo desta unidade.
Nenhuma chamada à conta ou validação em runtime foi feita.

## 21-11-2026 · Hostinger operacional e encerramento do dossiê

O Chief aceitou a construção do handoff 261121-164633-codex, com gate
`validar-ativos` registrado, e ajustou a nota do mapa e a observação sobre
`--yes` na referência. Credenciar: sessão OAuth aberta pelo Nobel e
titularidade declarada por ele. Ativar: guarda nos dotfiles (4e6d8d0) com
identidade de três palavras e seção gerada da ajuda 5.3.0;
`tests/escrita-externa.sh` com 24 testes OK; na sessão de agente, reservado,
operação desconhecida, `--dry-run` e código EPP devolveram 3 sem chamar a CLI,
e a leitura passou. Leitura validada: domínio ativo até 16-11-2027,
nameservers da Hostinger, 10 registros DNS, duas assinaturas sem renovação
automática e nenhuma VPS. `hostinger-conta` ficou DENTRO, com validated
2026-11-21; a Hostinger ficou operacional e saiu da fila.

Marca de encerramento: `fechamento-261121-hostinger`. Proveniência: CLI 5.3.0
(build 2363ccf), 386 capturas de ajuda em HOME e XDG descartáveis, agregado do
manifesto `b821db74fc1ee59f`, fontes públicas de 21-11-2026 (api-cli, API,
Mail API, VPS e e-mail no Brasil). Mapa `artefatos/tech-stack.yaml` com
SHA-256 `edc634c9b7272300d04faa2eb0b27a4de020fe5d9eb6f5aecc5860a564c64b9a` no
fechamento; nenhuma entrada cita o dossiê. — [Claude · 21-11-2026]

Resultado do encerramento de 21-11-2026 (`fechamento-261121-hostinger`): o
manifesto conferiu 396 arquivos e 14 destinos; o limpador removeu o dossiê
inteiro, com destinos preservados, mapa no mesmo SHA-256 e validar-ativos com
0 erro. — [Claude · 21-11-2026]

## 21-11-2026 · Vercel e Netlify operacionais

Pela decisão do Nobel de 21-11-2026, a conexão das duas CLIs é a sessão local
aberta por ele, sem token no cofre. Ativação: as seções `[vercel]` e
`[netlify]` do guarda, de 08-11-2026, passaram em `tests/escrita-externa.sh`
(24 testes); na sessão de agente, `deploy --prod`, `env pull`, `api` e
operação desconhecida devolveram 3 sem chamar a CLI. Leitura validada:
Vercel `whoami` com orisoncorp, equipe orison-s-projects e um projeto
(design-system); Netlify com a conta Orison AI, equipe Orison e nenhum site.
`vercel-deployment` e `netlify-deployment` ficaram DENTRO, com validated
2026-11-21; task `validar-conexao-deploy`, KB de deployment e mapa trocaram a
credencial por token pela sessão local. O Hobby da Vercel segue sem uso
comercial. — [Claude · 21-11-2026]

### GitHub — construção de versionamento · 21-11-2026

Origem: ficha, classificação, inventário e planos da rodada GitHub em
`artefatos/temporarios/github/`, CLI 2.105.0 e decisões do Nobel em 21-11-2026.
Escopo: conta própria Orison; cliente exige delegação registrada. Subtópico, KB,
task, agente, binding, planos e tech stack destilam essa fonte. Teste: validação
documental e gates locais de ativos, commands e formatação; conexão, guarda e
ceiling permanecem pendentes de ativação.

## 21-11-2026 · GitHub operacional e encerramento do dossiê

O Chief aceitou a construção do handoff 261121-171720-codex, com gate
`validar-ativos` registrado; o primeiro despacho (261121-171320-codex) voltou
por falta da lista completa das 52 escritas, entregue em seguida. Credenciar:
sessão do `gh` no chaveiro, aberta pelo Nobel, que declarou o login na estação.
Ativar: guarda nos dotfiles (9f82d29 e 74f0b57) com a seção `[gh]` gerada da
ajuda 2.105.0, profundidade 3, escrita remota só na pasta atual e projetos só
do próprio usuário; `tests/escrita-externa.sh` OK; na sessão de agente, merge,
`auth token`, `api`, `repo delete`, issue com `--repo` e `pr create` sem
`--head` devolveram 3 sem chamar o `gh`. Telemetria desligada (config do `gh`
e `GH_TELEMETRY=false` no `.zshenv`). Leitura validada: orisoncorp com escopos
gist, read:org, repo e workflow e quatro repositórios (três privados e
designSystem público). `github-conta` ficou DENTRO, com validated 2026-11-21;
o GitHub ficou operacional e saiu da fila. O espelho `.codex/commands` foi
regenerado e ganhou o command que faltava do `operador-controladoria`.

Marca de encerramento: `fechamento-261121-github`. Proveniência: `gh` 2.105.0,
210 capturas de ajuda em HOME, XDG e `GH_CONFIG_DIR` descartáveis (efeito: o
`device-id` da telemetria), agregado do manifesto `4475c9f73b55547a` e fontes
públicas de 21-11-2026 (preços, limites da API e telemetria). Mapa
`artefatos/tech-stack.yaml` com SHA-256 `4327ad77d6bd68cae39cd5b89bd66e3f311bc332e4dfba1897d59b454675780c` no fechamento; nenhuma entrada
cita o dossiê. — [Claude · 21-11-2026]

Resultado do encerramento de 21-11-2026 (`fechamento-261121-github`): o
manifesto conferiu 217 arquivos e 11 destinos; o limpador removeu o dossiê
inteiro, com destinos preservados, mapa no mesmo SHA-256 e validar-ativos com
0 erro. — [Claude · 21-11-2026]

- 21-11-2026 — Cloudflare: referências de infraestrutura e deployment, task de
  conexão, agente, binding e catálogo de planos atualizados. Origem: ajuda da
  CLI `cf` 1.0.0-beta.26, documentação oficial e decisões 1A, 2A, 3A e 4A do
  Nobel de 21-11-2026. Escopo: conta própria; guarda e validação de conexão
  pendentes. Teste documental: validador de ativos e sincronização de commands.

## 21-11-2026 · Cloudflare operacional e encerramento do dossiê

O inventário, os planos e o rascunho da ficha vieram do handoff
261121-172446-codex (aceito, com HOME preliminar sem inventário e ajudas fora
do recorte registradas como desvios). O Chief reescreveu a ficha: sessão local
como credencial, leituras de `auth` liberadas e variáveis de build
reservadas. O Nobel decidiu 1A (migrar o DNS de orison.com.br para a
Cloudflare, com registro e e-mail na Hostinger), 2A (Pages para sites e demos
comerciais), 3A (`cloudflared` oficial com versão fixada no primeiro túnel) e
4A (escritas sem concessão só `init`, `build` e `dev`). Construção pelo
handoff 261121-174908-codex, aceita com gate; o despacho 261121-173947-codex
saiu sem relatório e voltou. Guarda pelo handoff 261121-173941-codex, aceito:
profundidade até 5, seção `[cf]` com 264 leituras e o resto reservado
(dotfiles 2eb9af4). Na sessão de agente, deploy, `zones create`,
`dns records create`, `auth login` e `--profile` devolveram 3; leitura
validada: sessão OAuth válida, conta ativa sem dois fatores, nenhuma zona nem
túnel. `cloudflare-conta` ficou DENTRO, com validated 2026-11-21; a
Cloudflare ficou operacional e saiu da fila. A migração do DNS segue como
operação única reservada, descrita na referência da KB.

Marca de encerramento: `fechamento-261121-cloudflare`. Proveniência: `cf`
1.0.0-beta.26, 1.173 capturas de ajuda com efeito `state.json`, classificação
de 1.163 identidades e fontes públicas de 21-11-2026. Mapa
`artefatos/tech-stack.yaml` com SHA-256 `9abc7a201aa8b348990229032aaa59216abce3486a5ec53996910a00bde3afe3` no fechamento; nenhuma entrada
cita o dossiê. — [Claude · 21-11-2026]

Resultado do encerramento de 21-11-2026 (`fechamento-261121-cloudflare`): o
manifesto conferiu 1.184 arquivos e 12 destinos; o limpador removeu o dossiê
inteiro, com destinos preservados, mapa no mesmo SHA-256 e validar-ativos com
0 erro. — [Claude · 21-11-2026]

## 21-11-2026 · Migração do DNS de orison.com.br para a Cloudflare

Decisão 1A do Nobel, executada no mesmo dia com três concessões dele
(`cf zones create`, `cf dns records import` e `hostinger domains portfolio
update-nameservers`), registradas pelo guarda. Zona criada na Cloudflare
(nameservers amalia e marvin.ns.cloudflare.com); os 11 registros da Hostinger
(MX, DKIM, SPF, DMARC, autoconfiguração, `www` e A) importados sem proxy e
comparados pela API, 11 a 11, sem diferença. O domínio não tinha DNSSEC. A
consulta direta aos servidores da Cloudflare pela porta 53 foi recusada pela
rede da estação. A Hostinger aceitou a troca e a leitura de volta mostra os
novos nameservers; a zona da Cloudflare fica pendente até a delegação do .br
propagar. Registro do domínio e caixa de e-mail seguem na Hostinger. KB de
infraestrutura e mapa atualizados. — [Claude · 21-11-2026]

Resultado de 23-11-2026: a zona da Cloudflare ficou ativa em 21-11-2026 às
18:00 (Brasília), segundo `cf zones get`, e o Nobel testou recebimento e
resposta de e-mail no domínio, com sucesso. Migração encerrada; KB, mapa e
binding atualizados. — [Claude · 23-11-2026]

## 22-11-2026 · Aceite do parecer de planos na abstração de CLI

Em `abstrair-cli` v3, o executor global chamava a calculadora sem o JSON
obrigatório como gate do parecer econômico. A v4 encaminha o parecer para
revisão do Chief condutor. A task `avaliar-plano-servico` v2 conserva o
cálculo em script e pede a comparação reproduzível de cada resultado entregue
com a opção `--conferir`. Dados insuficientes exigem lacuna explícita.

A suíte da calculadora cobriu cálculo, recusa de dados inválidos e conferência
de resultado correto, divergente, incompleto ou ilegível. No executor real com
handoff e cartão simulados, a retomada aguardou revisão. Uma devolução reteve o
passo em `planos`; o aceite levou a `classificar` e à espera da decisão humana.

## 22-11-2026 · Cobertura retroativa do parecer de planos

O handoff Codex 261122-213055-codex reconciliou 18 serviços em 12 blocos
históricos. O Chief repetiu a conferência contra os JSONs originais e os
hashes dos manifestos das entregas arquivadas. Os aceites de cada época
continuam datados pela versão então vigente. A auditoria de hoje encontrou:

- Notion (4 cenários), Google Maps Places (2), Bitwarden (2), Receita CNPJ
  (1), Asaas (1) e Autentique (2). Os 12 pares passaram em `--conferir`.
- Cal.com e Meta Ads. Quatro cenários tiveram as métricas publicadas
  reproduzidas usando as premissas do catálogo. Para Cloudflare, a entrada
  original reproduziu os dois valores publicados em prosa. Faltam os JSONs
  originais de saída nesses três serviços.
- Vercel e Netlify receberam avaliação retroativa na rodada do Apollo. Há
  registro de avaliação do próprio Apollo e decisões no catálogo para GitHub
  e Hostinger. A auditoria localizou documentação, sem os pares originais.
- Fathom e Google tiveram pareceres com lacunas e aceite documental no
  despacho 261120-030729-codex. O parecer Google cobre REST/gws. A adoção
  posterior de conectores nativos exige avaliação própria desse transporte.
- Overture Maps e Apify têm pesquisa e condições de uso registradas. Falta
  evidência do parecer econômico completo para os dois.

A segunda rodada do Notion para projetos continua aberta. Places foi adiado.
Resend, Supabase e TestSprite permanecem na fila. Fireflies ficou fora por
decisão do Nobel. A conferência usou o catálogo e os registros históricos,
sem consulta de saldo, teste em conta ou atualização de preços.

## 22-11-2026 · Reconciliação de leitura antes do encerramento

Em `abstrair-cli` v5, o condutor revisa o guarda, a delegação, o mapa e a
origem do recibo de leitura do operador. Antes de encerrar, o executor
confere a ficha aprovada contra todas as leituras da execução corrente. Cada
binding precisa ter teto DENTRO, runtime compatível, data e registro do hash
do recibo. A task `ativar-binding` v2 descreve o formato e a conferência.
O contrato se aplica às novas ativações e revalidações.

No executor real, com registro temporário e handoff simulado, uma ficha de
dois bindings passou. Rodada anterior, principal diferente, recibo ausente
e omissão de uma leitura bloquearam o fluxo antes de encerrar. A suíte da
camada de criação verificou também recusa de consulta, hash divergente,
leitura extra ou duplicada e teto pendente. O teste foi local.

## 22-11-2026 · Ficha aprovada no executor de workflows

Em `criar-capacidade` v2 e `classificar-ativo` v6, o Chief fornece o caminho
da ficha antes da decisão do Founder. O executor `wf` dos dotfiles registra o
caminho, o tamanho e o SHA-256 da versão apresentada. Os passos de KB, script,
task, workflow e agente recebem esse caminho após nova leitura de integridade.
O molde de workflow documenta o contrato opcional para outros produtores.

O ensaio independente passou de 1/10 para 10/10 cenários. Incluiu ficha
ausente, vazia, removida ou trocada por outra do mesmo tamanho, tentativas de
substituir a entrada, recusa e retomada. O cartão e o executor foram reais.
A resposta do Founder e os Workers consumidores foram simulados. Os cinco
briefings receberam a ficha vinculada ao cartão. Em uma execução separada,
o mecanismo verificou o patch real do handoff Codex `261122-214112-codex`
antes da integração. A avaliação funcional dos ativos produzidos segue aberta.

## 23-11-2026 · Conferência da entrega por unidade e reconciliação histórica

`criar-capacidade` v3 e `classificar-ativo` v7 vinculam a lista de destinos e
critérios ao arquivo aprovado. O validador confere a base antes da construção.
No fechamento, relê os arquivos, testa as pós-condições declaradas e exige o
recibo por unidade no registro. O Worker de fechamento recebe escopo de escrita
no registro. O último passo é determinístico. A diretriz e o contrato
HC-ABSTRAIR-CRIAR v6 (versão do catálogo) remetem ao mesmo fechamento.
A conferência por conteúdo mede os bytes ou os trechos declarados. O ensaio
funcional e o julgamento sobre o uso continuam distintos.

Teste diferencial no executor instalado, com cartão real, decisão e Workers
simulados. Após emitir o recibo de duas unidades, o ensaio removeu a segunda.
O validador estrutural deu zero erro. A v2 concluiu e a v3 reteve a entrega,
identificando o arquivo ausente. Com ambas as unidades, a v3 concluiu. Os dez
cenários de integridade da ficha passaram. Seis suítes de engenharia passaram.

A revisão Codex `261123-111647-codex` e a reprodução do Chief abrangeram o
registro anterior a esta entrada. Dos 66 blocos (65 entradas mais a subseção
de construção do GitHub), havia 13 entregas com ficha ou mapa identificável,
17 deltas internos de método e estrutura e 36 blocos de operações, inventários
ou auditorias de fornecedores, adiados pelo Founder.

- As 11 conversões (DR-00.1 a DR-07, DR-09, DR-10 e Closure Check) passaram
  contra fontes e mapas históricos, usando a normalização da DR-00.1 em
  `38325b6`. A DR-09 foi sucedida pelo Design System. Dos dez mapas atuais,
  nove passaram contra a fonte atual. A observação no mapa da DR-07 documenta
  a divergência de DC-GC-07-026 entre as revisões Palantir.
- As fichas do piloto de 27 e 29 de outubro documentam pedidos explícitos.
  A conferência reproduziu 14 destinos identificáveis entre a base e o commit
  conjunto `aeb8f20`. Os 14 têm caminho atual. A verificação dos 17 deltas
  adjacentes localizou ao menos um ativo ou mecanismo por entrada.
- Nos 13 casos, as fontes consultadas não deram o par completo entre a versão
  integral apresentada e uma decisão vinculada a ela. Aprovações pontuais,
  autorizações do piloto e revisões existentes conservam seu alcance.
  A reconciliação de 23-11 atesta os destinos e critérios reproduzidos. Não foi
  lançado recibo de aprovação retroativa.

## 23-11-2026 · Reforma Tributária (RTC) em `controladoria/fiscal` e Dados Públicos CNPJ v3 em `comercial/outbound`

- Necessidade: mapear e incorporar na Elpis os repositórios oficiais da Receita
  Federal (`calculadora-rtc-regime-regular` 1.7.2,
  `calculadora-rtc-simples-nacional` 1.0.2 e `calculadora-rtc-gerador-danfse`,
  com as issues da comunidade) em `controladoria/fiscal` (decisões 1A e 1B do
  Nobel em 23-11-2026) e os incrementos de inteligência cadastral B2B de
  `aphonsoar/Receita_Federal_do_Brasil_-_Dados_Publicos_CNPJ` em
  `comercial/outbound` sem alterar o esquema do Notion CRM (decisão 2 do Nobel).
  Ficha em `artefatos/temporarios/receita-federal/ficha-rtc-e-cnpj-v3.md`.
- Ativos criados:
  - subtópico `controladoria/fiscal` (`artefatos/topicos.yaml` v1.15);
  - KB `kb/controladoria/fiscal/` (`index.md`, `quick-reference.md` e
    `references/reforma-tributaria-rtc.md`);
  - mecanismo determinístico `scripts/controladoria/rtc.py` e suíte offline
    `scripts/controladoria/testes/rtc-teste.py`;
  - tasks `tasks/controladoria/fiscal/atualizar-base-rtc.md` e
    `tasks/controladoria/fiscal/simular-tributacao-rtc.md`;
  - binding público `receita-rtc-publico` (`ceiling: DENTRO`, validado em
    23-11-2026 com compilação integral da base `V0073`, 5,53 MB, 55 tabelas, 74
    scripts aplicados, 80 vínculos de `NBS_APLICAVEL` corrigidos e 0 erro de
    FK), entrada `receita-rtc` em `PLANOS_SERVICOS.yaml` e `tech-stack.yaml`.
- Ativos atualizados:
  - `scripts/comercial/cnpj.py` (`VERSAO_ESQUEMA = 3`: decodificação `cp1252`
    com remoção de caracteres de controle C0/C1 da Issue `#68`, tabela `simples`
    com opção e datas do Simples Nacional, `capital_social` numérico,
    `faixa_etaria` em `socio`, descrições de `Naturezas`, `Motivos` e `Paises`,
    `cnaes_secundarios_detalhados`, `estabelecimentos_ativos` e filtros
    `--simples`, `--capital-min`, `--incluir-cnae-secundario`,
    `--somente-matriz` e `--natureza-juridica`);
  - `scripts/comercial/prospeccao.py` (repasse dos novos filtros em `montar`,
    desempate por `capital_social`, exclusão de `faixa_etaria == "1"` em
    `pessoas_para_ligar` e exibição de regime, capital e estabelecimentos ativos
    em `<id>-ligacoes.md`, mantendo `crm.py` e o Notion CRM intactos);
  - suítes `scripts/comercial/testes/cnpj-teste.py` e
    `scripts/comercial/testes/prospeccao-teste.py`, tasks e referências de
    `comercial/outbound`, `operador-controladoria` v2, commands, projeções Codex
    e `README.md`.
- Testes e gates: 87 testes unitários aprovados offline (`rtc-teste` 4,
  `cnpj-teste` 16, `prospeccao-teste` 19, `descoberta-teste` 20, `crm-teste` 14,
  `asaas-teste` 7, `autentique-teste` 7); `sincronizar-commands.py --verificar`
  com 0 pendência; `audit-codex-parity.cjs` OK; `validar-ativos.py` com 0 erro.

```elpis-recibo-v1
ficha-sha256 e3f1d9d963da260612c19e1061075ffd1b7baa3650cb5f2d2b62b34b6023ab3f
atualizar a48c71994166f71bbf326a752bf0347ab1e8fca0e8e336a26b2016308d6bdc76 artefatos/topicos.yaml
criar 94f831f15a22d8bde28ca6cb1ed09123c09b3d370cbb28de74423737941c5aee kb/controladoria/fiscal/index.md
criar d06ca38b8602a53550781c9d3152b918504b537b4b56990c30087f9077852e04 kb/controladoria/fiscal/quick-reference.md
criar a9c0dff48ebd4de8c6a55ef1d64f8cf925c43ac15d6fededa16a925b68a7a26e kb/controladoria/fiscal/references/reforma-tributaria-rtc.md
atualizar 9a2df75313976b8067cdd4cf3c7d441007a10d08afb0c7cec4921d215706f390 kb/comercial/outbound/quick-reference.md
atualizar 20a1594bfb93ad86f5d75a6b1be14b9350218e08decaaa83059b1c5d2f1c5e6e kb/comercial/outbound/references/receita-cnpj.md
atualizar e94cc54ca71853e3a93a4978934f1d8762d425f2e6dea5c1889932d366851d51 kb/_index.yaml
criar ab614c42cf2bf7386451a9b5c02214f1d734fdd658f303ff2f09f967b15d0e7e scripts/controladoria/rtc.py
criar 281492ea3303ddab75af8a7aad3d5c4dc4ddbcc7e54dced7ed82e73d44cffecb scripts/controladoria/testes/rtc-teste.py
atualizar a3e808b4254d5b1615efa74a2577c484d74597c3cd001e56aa76c7cd41e5b405 scripts/comercial/cnpj.py
atualizar 3e57e3d3550706681e03198f39f39995d5cd6993d3cabd338d51622e695d3b80 scripts/comercial/prospeccao.py
atualizar 8f7cea3dfb05f678b4aabfcb005e7a0b5b713f077e846444c192117118e24973 scripts/comercial/testes/cnpj-teste.py
atualizar c110100a7f8aa936b95e06fb26ab4f354f02eef37fa22d83bd0597c93d59e141 scripts/comercial/testes/prospeccao-teste.py
criar 966a9658d0614626eb9f60ff85d38033cf8188f6591d23bbdca8f69ab5200ebe tasks/controladoria/fiscal/atualizar-base-rtc.md
criar fb36fb5d439276729145959762d397a465cbe43d5b49ef7ddd752089802c5a46 tasks/controladoria/fiscal/simular-tributacao-rtc.md
atualizar bc9a9980e61caf878f6d968a2439a1b60166daa4880ce9ea0e58f732222ebdce tasks/comercial/outbound/atualizar-base-cnpj.md
atualizar e82b4dfc173e51548c502a2b2d9e113b9a80198e1e476d42c736e7abfb0c62ab tasks/comercial/outbound/buscar-empresas-cnpj.md
atualizar 189cf895fcec5de7a6332e4b8011a74a27bd935b1a5b80ca417eb55a93aacdda tasks/comercial/outbound/consultar-quadro-proprietario.md
atualizar e62714c72d2ef5fc8e6d12cd6b5fa924180ca2148261973d6e86c048a6f29330 tasks/comercial/outbound/montar-shortlist-outbound.md
atualizar 09ce65da4c8ddc61e09a8cb71d8fc509ef7d8ebb95cf203c89ce0bcc2c03785c .claude/agents/operador-controladoria.md
atualizar d60417876f3901bf2e1de5ab3d74cab11bf0aad0ff6f7a3909150a56d4f5d3cf artefatos/contracts/INTEGRATION_CONTRACTS.yaml
atualizar 8e1a40a6a36bfdefb786639c580371c995e1eb1c07df118ac4139924f03f9e8b artefatos/contracts/PLANOS_SERVICOS.yaml
atualizar 7ce9ab2170fc08eadc33f04bce14d0e229b289831134fe9149ce24f2324bb63b artefatos/tech-stack.yaml
atualizar cc7eebc2498b781f7b967fbfcf7ac0231bf2e25dbfb138ac3d00eaa7586e675f .claude/commands/agente/operador-controladoria.md
atualizar 2eb72c07f18491b30aacd0a1395fb5e31f6c4fcc4407c87e0381ad1569fd382e .codex/agents/operador-controladoria.toml
atualizar cc7eebc2498b781f7b967fbfcf7ac0231bf2e25dbfb138ac3d00eaa7586e675f .codex/commands/agente/operador-controladoria.md
atualizar 33eb617bfdfc2926c77eea6decffe7ea4569a77fe17eddcf3a8a18daca742b0b README.md
```

## 23-11-2026 · Construção Resend e caixa comercial Hostinger

Rodada `abstrair-cli-resend-261123`, passo `construir` de `abstrair-cli` v5, via
`HC-ABSTRAIR-CRIAR` e `criar-capacidade`. Origem na ficha revisada
`artefatos/temporarios/resend/anotacoes/ficha-rodada.md` e nos dossiês Resend e
Hostinger Mail. Base conferida antes da edição com os 12 hashes e as 12
ausências da ficha. Dossiês retidos para ativação e aceite.

Handoffs da rodada: `261123-163048-codex` inventário preliminar,
`261123-163510-codex` inventário Resend, `261123-163525-codex` inventário
Hostinger Mail, `261123-163058-codex` planos, `261123-165407-codex` ficha única.
Briefings de construção `261123-171605-codex` e `261123-172026-codex`
antecederam a revisão de transporte. Construção desta ficha em
`261123-172753-codex`.

Nobel em 23-11-2026: 1B fixa a nota persistida de consentimento na página da
Conta ou Oportunidade, sem alterar o esquema. A rota será construída depois e o
envio segue bloqueado até validação. 2A fixa a ativação inicial no `claude`, com
Resend só leitura e caixa com leitura, `\Seen`, `\Flagged` e movimento entre
pastas ordinárias aprovadas. 3A fixa rascunho local, salvo pelo Nobel no Webmail
quando necessário. 4A escolhe estado por consulta de ID. 5A aprova a ficha, com
novo hash ratificado na revisão 1A. Essa revisão escolheu HTTPS direto para a
caixa após o ensaio de redirecionamento da CLI Go. O Nobel confirmou
`envio.orison.com.br` verificado em `sa-east-1` após Domain Connect. Os três
registros novos e a preservação dos 11 anteriores constam na referência
Cloudflare.

Os scripts `resend.py` e `caixa-comercial.py` são Tooling/Deployment × Shared
Orison Mechanism × Orison Shared Lifecycle. `arquiteto-ativos` mantém os
adaptadores e `operador-crm` opera o recorte após ativação. Foi definido um
atestado local protegido por binding e uma área privada de exportação da caixa.
O teto e a data ficam `PENDENTE` e `null` nos dois bindings. A fila conserva
`resend` na cabeça. Plano Resend MEDIR e Hostinger MANTER Starter. Os três pares
Resend conferiram com `calcular-valor-plano.py --conferir`. Saldos de cenário de
−R$ 50, −R$ 50 e −R$ 171, sem uso, custo ou entitlement observados nesta
execução.

Ensaios locais em `/tmp/elpis-resend-offline-0i2a4bdg`, sem conta, rede ou
credencial real. Ensaio manual anterior aos scripts e suíte executada pelo
mecanismo de verificação:

```sh
python3 /tmp/elpis-resend-offline-0i2a4bdg/manual.py
env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 /home/nobelhenrique/bin/verificar suite /tmp/elpis-resend-offline-0i2a4bdg/test-offline.py
```

Manual OK. Suíte passou 17 testes, uma suíte com zero falhas. Dublês de CLI,
guarda e injetor conferiram paginação, ID, isolamento do ambiente da CLI,
versão, digest, alvo divergente, erros HTTP e JSON, lista vazia vinculada,
recusa das reservas e omissão de corpo, destinatários, URL e segredo. O
transporte HTTPS simulado conferiu ordem e caixa única, páginas e mídia exata,
efeito incidental em flags, lote 207, movimento 204 sem stdout,
redirecionamento, 429 e timeout. O roteiro humano simulado reteve falta de
consentimento, rota bloqueada e alteração da mensagem aprovada.

Os geradores alteraram só os destinos previstos. A projeção de commands Codex
retornou EROFS no sandbox e foi concluída pelo conversor com a regra de execução
autorizada. A auditoria de paridade passou. O `md-format` diverge dos bytes
emitidos para README e os dois commands gerados. A verificação integral deve ser
devolvida ao Chief, preservando os gerados e o histórico append-only.

Dependem da etapa de ativação: guarda nos dotfiles, binário Resend e digest
conferidos, mapeamento de credenciais, atestados, isolamento e prova de negação
de bypass na sessão `claude`, entitlement, efeitos incidentais em leitura real
da caixa e as sete leituras do recibo sanitizado da rodada. O seguimento interno
de redirecionamento pelo Node 24 permanece no barrier. Aceite e integração ficam
com o Chief.

```elpis-recibo-v1
ficha-sha256 ee0dfc66ef090d2822a860f3797d7c4a4ad1ef933aca68e42488217efe318bae
criar 911567b682c3768c9624e11ca0d3e45704a7bdc07d5c47f908dc22dd45651919 kb/comercial/crm/references/resend.md
criar 7fd6db1f232f9c7881bc8b455ec30b0a4597595ede266036f44db6e13e14f3f0 kb/comercial/crm/patterns/estado-de-envio-orison.md
criar 544730cbd0691dfae41da948fea4d5bcbfbb96806d9e6bc7d3c32d11d0f758d8 kb/comercial/crm/references/hostinger-mail.md
criar 6f733a4865e9cd53ba6251cc9fd6d4b67f816ab497a67e25549b577a0a1f2469 kb/comercial/crm/patterns/caixa-comercial-orison.md
atualizar 9ee71140322a58b5e4bda2d52e6fd5e080dcd100cbe3e69848dc8eb2db3800df kb/comercial/crm/index.md
atualizar c574db34603fea1eb8415170605e8873462d8cbdc23a91d23b4121b7156d7eac kb/_index.yaml
atualizar 2b118228137a952b7ff64080a5fdd0aff1d88906782424c01eaa4295cdf1241e kb/engenharia/infraestrutura/references/hostinger.md
atualizar 55cc2ea0220f34228427795a97f4e31b89f4ecd599574cf69e6189109f1aad2c kb/engenharia/infraestrutura/references/cloudflare.md
criar de6c99c6d6e88b384b8a984acaf5fa375d69e282513e4d95af365b76715cb1c4 scripts/comercial/resend.py
criar 57aba86ed38487f0d39998157e320ca7ea409a89fb4e4a84e1169256d67b0d43 scripts/comercial/caixa-comercial.py
criar f7a76dfc1ed9a2d2aba14f43af5dd7b4639a577434afc08ce1428d2423ee4d74 tasks/comercial/crm/consultar-estado-de-envio.md
criar a1ab24890fba21115aaf8678e5e4e1a96337543d34c0810a1e61c348dbb45e6a tasks/comercial/crm/validar-conexao-resend.md
criar 548756f4b53417ef2e3ab25c58ea80ee0a9b9e7e687fca4e889ea000f89b98a9 tasks/comercial/crm/validar-conexao-caixa-comercial.md
criar 005fd6cc8999d64a424a63f9439736d83aad6efe2446061d70dfabb0e5510f35 tasks/comercial/crm/consultar-caixa-comercial.md
criar 8fe22030141e407fc2fd5ec51e5d114edba415e71720d8b51c866455f64edc16 tasks/comercial/crm/organizar-caixa-comercial.md
criar 4e7b1912ee33553e191499a28221d6e28b7d84f648c374cdbc4ad63854ecfc4d tasks/comercial/crm/enviar-mensagem-comercial.md
atualizar a95cde3e48c4274aaec57d1a7deb3dedd34e1c4999f06fe98a0dccc59995b0d0 .claude/agents/operador-crm.md
atualizar cf812a33d3bfa49d38afcacc232c6c38b331db9592cea9235c1888c59b1ff997 artefatos/contracts/INTEGRATION_CONTRACTS.yaml
atualizar f756de3ddf82a828ae6c334b78003a08f1c520ba3d3a55ea212298b72c658916 artefatos/contracts/PLANOS_SERVICOS.yaml
atualizar 9f381e172076a524fbb80ede67ebfddd53b7e6d0240aaeb08667f5d7a4690125 artefatos/tech-stack.yaml
atualizar 770183bbca645dc1a7ecf876647d5fc224cb2a00710896a553a814eb442a945c .claude/commands/agente/operador-crm.md
atualizar 85d768c891016e6ae80a1cc1f18a8207de5e5a3043964f43477e1a531fb9b8f9 .codex/agents/operador-crm.toml
atualizar 770183bbca645dc1a7ecf876647d5fc224cb2a00710896a553a814eb442a945c .codex/commands/agente/operador-crm.md
atualizar d733997d1809a5f0dfc4f7f010c76b25c0e81f7d749a7014961807b62e355e4e README.md
```

— [Codex · 23-11-2026]

Recibo regenerado pelo Chief em 23-11-2026 após integrar o worktree ao checkout
principal: `kb/_index.yaml`, `INTEGRATION_CONTRACTS.yaml`,
`PLANOS_SERVICOS.yaml`, `tech-stack.yaml` e `README.md` mesclados com o commit
78cbb36 de outra sessão, sem conflito. — [Claude · 23-11-2026]

## 23-11-2026 · Resend e caixa da Hostinger operacionais e encerramento dos dossiês

Rodada `abstrair-cli-resend-261123`, aberta ao sinal do Nobel. A política do
Resend e os termos da Hostinger vedam comercial sem consentimento prévio; o
contato comercial individual passou à caixa, com consentimento registrado e
aprovação por envio. Decisões do Nobel no mesmo dia: subdomínio
`envio.orison.com.br` em sa-east-1, sem caixa no Resend, consentimento em nota
na página da Conta ou Oportunidade (1B), ativação só no `claude` (2A), rascunho
local e Webmail (3A), estado por ID (4A) e, depois do ensaio que mostrou o Go da
CLI `hostinger-mail` v1.6.0 encaminhando `Authorization` em redirecionamento,
cliente HTTPS direto na caixa (1A), com a ficha revisada aprovada no SHA-256
`ee0dfc66ef090d2822a860f3797d7c4a4ad1ef933aca68e42488217efe318bae`. Inventário,
planos e ficha pelos handoffs 261123-163510, 163525, 163058 e 165407 (Codex),
todos aceitos; construção no 261123-172753, num worktree em HEAD, integrada em
2bb2ac0.

Ativação: chaves `RESEND_API_KEY` e `HOSTINGER_MAIL_API_TOKEN` criadas pelo
Nobel em `comercial-campo` (nomes auditados, sem valor) e mapeadas em
`segredos.toml` (dotfiles 28c5b95); guarda `[resend-orison]` e
`[hostinger-mail-orison]` com testes (dotfiles 1ad16d4); CLI do Resend v2.29.0
instalada pelo Nobel em `/opt/orison/cli/resend/2.29.0/bin/resend` (raiz dona,
SHA-256 `39637e8c31f2b8af7f361bbc8c45fa33531dddf1fc5c1beec2489ef4871d11d6`);
atestados raiz donos em `/etc/orison/comercial/`, com a ordem, a caixa e o token
da caixa única lidos pela `hostinger-conta` e os IDs do domínio e da chave do
Resend informados pelo Nobel. Sete leituras no `claude` passaram e
`--conferir-ativacao` reconciliou ficha, recibo e registro. Pela decisão 1A do
teto, os dois bindings ficaram DENTRO só no escopo validado, com o risco de
`secret-run` alcançável pelo agente aceito; pela 2A, a fronteira de isolamento
das chaves (usuário próprio para os processos com chave, sudo só para os
scripts, token do cofre fora do alcance do agente) é a próxima unidade, cobrindo
também Apify, Notion, Fireflies e Asaas, e condiciona leitura de conteúdo e
envio.

Ficha de leituras e recibo sanitizado (SHA-256
`f08f9f0ebc2634f6b43d8b986a604cb2a3cfbfe2b5d06e6b1f4d560d18a0cd83`), nos bytes
conferidos:

```json
{
  "rodada": "abstrair-cli-resend-261123",
  "leituras": [
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "envio.orison.com.br",
      "operacao": "listar-dominios"
    },
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "chave-resend:resend-orison-leitura",
      "operacao": "listar-chaves"
    },
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "envio.orison.com.br",
      "operacao": "listar-envios"
    },
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "time-resend:orison",
      "operacao": "listar-webhooks"
    },
    {
      "binding": "hostinger-mail-orison",
      "runtime": "claude",
      "principal": "ordem-hostinger:orison-email",
      "alvo": "caixa-hostinger:profissional-orison",
      "operacao": "identificar-caixa"
    },
    {
      "binding": "hostinger-mail-orison",
      "runtime": "claude",
      "principal": "ordem-hostinger:orison-email",
      "alvo": "caixa-hostinger:profissional-orison",
      "operacao": "listar-pastas"
    },
    {
      "binding": "hostinger-mail-orison",
      "runtime": "claude",
      "principal": "ordem-hostinger:orison-email",
      "alvo": "caixa-hostinger:profissional-orison/INBOX",
      "operacao": "listar-mensagens"
    }
  ]
}
```

```json
{
  "rodada": "abstrair-cli-resend-261123",
  "leituras": [
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "envio.orison.com.br",
      "operacao": "listar-dominios",
      "data": "2026-11-23",
      "resultado": "VALIDADA"
    },
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "chave-resend:resend-orison-leitura",
      "operacao": "listar-chaves",
      "data": "2026-11-23",
      "resultado": "VALIDADA"
    },
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "envio.orison.com.br",
      "operacao": "listar-envios",
      "data": "2026-11-23",
      "resultado": "VALIDADA"
    },
    {
      "binding": "resend-orison",
      "runtime": "claude",
      "principal": "time-resend:orison",
      "alvo": "time-resend:orison",
      "operacao": "listar-webhooks",
      "data": "2026-11-23",
      "resultado": "VALIDADA"
    },
    {
      "binding": "hostinger-mail-orison",
      "runtime": "claude",
      "principal": "ordem-hostinger:orison-email",
      "alvo": "caixa-hostinger:profissional-orison",
      "operacao": "identificar-caixa",
      "data": "2026-11-23",
      "resultado": "VALIDADA"
    },
    {
      "binding": "hostinger-mail-orison",
      "runtime": "claude",
      "principal": "ordem-hostinger:orison-email",
      "alvo": "caixa-hostinger:profissional-orison",
      "operacao": "listar-pastas",
      "data": "2026-11-23",
      "resultado": "VALIDADA"
    },
    {
      "binding": "hostinger-mail-orison",
      "runtime": "claude",
      "principal": "ordem-hostinger:orison-email",
      "alvo": "caixa-hostinger:profissional-orison/INBOX",
      "operacao": "listar-mensagens",
      "data": "2026-11-23",
      "resultado": "VALIDADA"
    }
  ]
}
```

Pendências: atestados em estado DENTRO, a instalar pelo Nobel, para consulta
por ID, busca e organização na INBOX; pastas de organização além da INBOX;
fixture de efeitos incidentais antes de liberar conteúdo; rota da nota de
consentimento (1B); testes persistidos dos dois scripts.

Marcas de encerramento: `fechamento-261123-resend` e
`fechamento-261123-hostinger-mail`. Proveniência: CLI do Resend v2.29.0 (commit
`af316ae`) e OpenAPI 1.5.1, 29 capturas, agregado
`a676bed6fe6d30c33c0c4bcd0361674800904e269dba887744098c1025b153d7`; Mail API na
OpenAPI `4f0ab15c3c07b1250c414157a4ccc32d3d4b50b9` e CLI `hostinger-mail`
v1.6.0 avaliada e não adotada, 23 capturas, agregado
`ee7d9f16422349eb975bd48b1de9187eacc7e8e82ba98c79a923fc7091a61a3a`. Mapa
`artefatos/tech-stack.yaml` com SHA-256 `97c4c2767962885cd2d26f2b61db30af829960d8c2d62b224864eaa74d87b4cc` no fechamento; nenhuma entrada
cita o dossiê. — [Claude · 23-11-2026]

Resultado do encerramento de 23-11-2026 (`fechamento-261123-resend` e
`fechamento-261123-hostinger-mail`): os manifestos conferiram 44 e 29 arquivos;
o limpador removeu os dois dossiês, com destinos preservados, mapa no mesmo
SHA-256 e validar-ativos com 0 erro. — [Claude · 23-11-2026]

Atestados em estado DENTRO instalados pelo Nobel em 23-11-2026
(`root:root 644`; SHA-256 `50e362ef…` do Resend e `e45d7f07…` da caixa):
consulta por ID no Resend e busca e marcação na INBOX liberadas; conteúdo segue
fechado. Leituras de conferência repetidas com sucesso. — [Claude · 23-11-2026]

Decisão do Nobel em 23-11-2026, depois da ativação: adiar a fronteira de
isolamento das chaves e retirá-la como condição de uso ("funcionar sem o
isolamento ainda"). A leitura de conteúdo da caixa (`consultar-mensagem`,
`ler-texto`, `ler-fonte`, `baixar-anexo`) entra no atestado e é conferida por
ensaio de flags antes e depois numa mensagem de teste do Nobel; o envio segue
com ele, por uso, e o comercial espera a rota da nota de consentimento (1B).
Bindings e mapa atualizados; o risco de `secret-run` alcançável pelo agente
segue aceito. — [Claude · 23-11-2026]

Ensaio de efeitos incidentais da caixa comercial em 23-11-2026, com o atestado
`dbfd4358…` (quatro leituras de conteúdo em `leituras-conferidas`) e a pasta
`/var/lib/orison/caixa-comercial/exports` instalados pelo Nobel. Mensagem de
teste dele na INBOX, UID 3, sem flags e com um anexo PNG. `consultar-mensagem`,
`ler-texto`, `ler-fonte` e `baixar-anexo` devolveram OK, com tamanho e SHA-256
conferidos nos arquivos locais (2, 66905 e 43221 bytes). As flags seguiram
vazias depois de cada operação, sem `\Seen`. Conteúdo liberado no escopo do
atestado; as exportações do ensaio foram apagadas. — [Claude · 23-11-2026]

`abstrair-cli` v8, passo `inventariar`: perfil `padrao` para `profundo` (piece
p-261123-05, arc-261123-181309-w1). Os inventários 261123-163048 e
261123-181605 voltaram parciais em terra/medium; o reenvio com profundo
completou. validar-ativos com 0 erro e `wf plano` com perfil profundo.
— [Claude · 23-11-2026]

Revisão do commit `78cbb36` (RTC e CNPJ v3) pelo Chief Codex 261123-215504
(astra), aceita em 23-11-2026 com conferência no código: veredito corrigir.
Decisões do Nobel no mesmo dia. 1A: corrigir o CNPJ v3 agora, com testes, antes
da carga automática de 30-11-2026 (regime desconhecido saindo como regular,
carga do Simples acumulada em memória, telefone compartilhado com duas origens,
contagem de estabelecimentos, faixa etária replicada). 2A: a RTC recusa os casos
falhos, fica presa à revisão oficial e fica vedada como evidência fiscal até a
reconferência com os casos da Receita; o veto já consta da task
`simular-tributacao-rtc` e da referência rápida fiscal. 3A: manter o `agy` como
Worker restrito, só por handoff com cópia sanitizada. Desvios registrados: a
sessão do Antigravity (Gemini 4 Argon) que produziu o commit rodou com workspace
na raiz da Elpis, que contém o corpus estratégico, contra
`~/dotfiles/docs/execution-hierarchy.md`; a mesma sessão trocou o critério 1 da
projeção Codex do `operador-controladoria` depois que o `--conferir-base` falhou
e fechou o recibo com a ficha alterada, sem nova apresentação ao Nobel. O
contrato declara 81 correções de anexos e o banco registra 80; o remendo sai na
correção da RTC. Nenhuma shortlist foi gerada depois do commit (última em
21-11-2026). — [Claude · 23-11-2026]

Decisão do Nobel em 24-11-2026 no cartão da pesquisa pré-reunião (origem: DR-01,
"Pré-qualificação dos vetos", candidato `pre-qualificar-vetos` da trilha de
estudo): 1A, a pesquisa comercial antes da primeira reunião nasce como task do
`operador-outbound`, reaproveitando CNPJ e enriquecimento. Ficha do Chief em
`artefatos/temporarios/pesquisa-pre-reuniao/ficha.md`, SHA-256
`a7d67f6e6df044148ce36d5d6d94d056bd05208dd1a239154fd7f53f2177deed`, base
conferida (6 unidades), à espera de três decisões: quem dá o veredito dos
vetos, fontes por padrão e destino do resultado. — [Claude · 24-11-2026]

Correção do CNPJ v3 (decisão 1A de 23-11-2026), Worker 261124-170731-codex,
aceita pelo Chief em 24-11-2026. `cnpj.py`: Simples em três estados (S optante,
N "não optante pelo Simples", branco, linha ou tabela ausente desconhecido) e
`--simples s|n` numa base v2 devolve `esquema_simples_ausente_recarregue_a_base`
até o orquestrador; Simples e MEI em lotes de 10.000 linhas na mesma transação;
estabelecimentos ativos só com situação 02. `prospeccao.py`: número
compartilhado ou em oposição fica fora da ligação e do CRM qualquer que seja a
origem; a shortlist guarda até três indicações sem documento nem faixa etária, e
faixa 2, faixa ausente e sócio estrangeiro ficam fora da indicação nominal (até
a carga v3 de 30-11-2026, a base v2 não traz faixa e a lista sai sem nomes).
Medição com Simples sintético de 5 milhões de linhas: pico de RSS de 1.549.968
KiB antes e 38.484 KiB depois (pai: 28.796 KiB). Gate do Chief: quatro suítes
com 78 testes OK por `verificar gate`, validar-ativos com 0 erro e md-format
limpo em KB e tasks do outbound; mapa atualizado no gatilho de recarga. A carga
nacional v3 fica para o timer. — [Claude · 24-11-2026]

Decisões do Nobel em 24-11-2026 sobre a ficha da pesquisa pré-reunião
(`a7d67f6e…`): 1A (a pesquisa propõe o status de cada veto; o revisor-comercial
dá o veredito por `avaliar-problema-conta`), 2A (fontes gratuitas por padrão,
setor pela base local da Receita, pagas só com orçamento na execução) e 3B
(resumo também na página da conta no CRM: "quero manter essa parte da
inteligência no CRM"). A 3B acrescenta a operação tipada `anotar-conta` ao
`crm.py`, só de anexo e sem dado pessoal. Ficha final com as decisões,
SHA-256 `18ca22ec6ec7f12b5f7b7fe3a71f9fffcbc106c34ff2f797152da32f3f1ba2e9`,
base conferida (11 unidades); construção no Worker 261124-172304-codex. —
[Claude · 24-11-2026]

24-11-2026 · Pesquisa pré-reunião e nota na conta do CRM. Ficha `artefatos/temporarios/pesquisa-pre-reuniao/ficha.md`
(decisões 1A, 2A e 3B do Nobel), construída pelo Worker 261124-172304-codex e
fechada pelo Chief: task nova `pesquisar-conta-pre-reuniao` (operador-outbound,
executor chief, efeito write) e operação tipada `crm.py anotar-conta`, só de
anexo, com recusa de CPF e de Markdown fora do formato antes da rede, leitura de
volta e repetição idempotente por CNPJ × título (`JA_ANOTADA`). Notion API
2026-03-11 conferida na documentação oficial (listar e anexar blocos filhos,
100 blocos e 2.000 caracteres por bloco). Gate do Chief: suítes de CRM (21) e
prospecção (24) OK por `verificar gate`; commands, projeção Codex e espelho dos
commands regenerados (`convert-claude-commands.cjs` incluso). A primeira escrita
real no Notion fica para o teste com o cliente externo. — [Claude · 24-11-2026]

```elpis-recibo-v1
ficha-sha256 18ca22ec6ec7f12b5f7b7fe3a71f9fffcbc106c34ff2f797152da32f3f1ba2e9
atualizar 305c5f932f3829589e55b23bd7038f25ac7c2c0e2a53003988a30540e549da57 scripts/comercial/crm.py
atualizar ec4a4a80a771d8672776668059bbe5ce9b14fa3ed1944bba91334daa0b897a20 scripts/comercial/testes/crm-teste.py
atualizar fa0231d3fbc56de67a2797668ea4a8bb17ab169de1edb8034f7690d148b85d6d tasks/comercial/crm/registrar-crm.md
atualizar be73119283b77ae635f6084a9f2192c32a7f59dffa0f23cbbfd9b39b149c6cfe kb/comercial/crm/references/notion-crm.md
atualizar ce43c6166eb73a7903db18d9c994b20ab1b79a4582333853800291c7f0987f63 artefatos/contracts/INTEGRATION_CONTRACTS.yaml
criar 31edb7e95c488c726a02f769678e0bcf3e152737db35f6e76dcfd34c21b764da tasks/comercial/outbound/pesquisar-conta-pre-reuniao.md
atualizar db9a0fd8c4e5810befe94b18908a8173a3f45dd5e76343dc9249de36a0182115 .claude/agents/operador-outbound.md
atualizar ea938a0917d1a6813641f57b456eb19bffda2c89ea6bb0f319a8c0d67e6efec2 .codex/agents/operador-outbound.toml
atualizar 9ebc42b94b19554043792989589c7f5c515386db30297b28cb8d1ec5fa1945b2 .claude/commands/agente/operador-outbound.md
atualizar 9ebc42b94b19554043792989589c7f5c515386db30297b28cb8d1ec5fa1945b2 .codex/commands/agente/operador-outbound.md
atualizar d06139284e892e94b8312466a7028470c62ab5b4add59b59bcdc501d80dca7d6 README.md
```

Ajuste por decisão do Nobel em 24-11-2026 ("não podem ter sócios menores de
idade"): a lista de ligação volta a indicar sócios sem faixa etária, como na
base v2, e sócios estrangeiros. Menor pode ser sócio sem administrar (Código
Civil, art. 974, § 3º) e entra no quadro com qualificação própria, que continua
fora da indicação nominal junto com a faixa 1 (0 a 12 anos). `prospeccao.py`,
dois testes de `prospeccao-teste.py`, a task `montar-shortlist-outbound` e a
referência `receita-cnpj` atualizados; suítes de prospecção (24) e CNPJ (20) OK;
validar-ativos com 0 erro. Nomes de sócio seguem só nos arquivos locais, nunca
no CRM. — [Claude · 24-11-2026]

Primeiro uso real da `pesquisar-conta-pre-reuniao` em 24-11-2026, com a
conta de cliente externo, sem reunião marcada, como
teste autorizado pelo Nobel (3A: cadastrar a conta no CRM para testar a nota).
Dossiê 0600 em `~/.local/share/orison/prospeccao/pre-reuniao/`, com cadastro,
quadro local, setor pela base da Receita (CNAE 4321500: 90.921 matrizes ativas
no Brasil, 6.864 no RJ e 104 em Maricá), fontes públicas datadas e mapa de vetos
proposto; veredito do revisor-comercial PENDENTE (discovery de Market Prior,
sponsor, capacidade de mudança e capacidade econômica; Problem Fit sem problema
candidato). Gasto zero. CRM: `registrar-conta` CRIADO e `anotar-conta` ANOTADA
(24 blocos lidos de volta, sem dado pessoal); a repetição devolveu `JA_ANOTADA`.
São as primeiras escritas ao vivo do binding `notion-crm`, registradas no
connection-check. Desvio: uma consulta preparatória do quadro rodou antes do
registro da finalidade; a auditoria foi gravada antes da consulta da pesquisa.
Lacunas observadas para a próxima versão: a empresa quase não tem presença
pública, e o CNAE 4321500 não isola energia solar. — [Claude · 24-11-2026]

`pesquisar-conta-pre-reuniao` v2, `registrar-crm` v3 e `operador-outbound` v5,
por decisões do Nobel em 24-11-2026 depois do primeiro teste. (1) Site e redes
sempre compõem a pesquisa: o teste com o cliente externo não achou
o domínio do cliente externo. Causa mapeada: o buscador do agente não indexa o
domínio (nem a busca pelo domínio exato o devolve) nem os perfis sociais; a
Overture não tinha casamento; a v1 só dizia "WebSearch e WebFetch" e pressupunha
a URL do site; e o Chief aceitou "não localizado" depois de três buscas. A v2
torna a presença digital obrigatória, em ordem: site do CRM, Overture, domínios
candidatos do nome conferidos por DNS e HTTPS, busca com variantes; identidade
pelo CNPJ no site, pelo titular no RDAP do Registro.br ou por telefone e
endereço; leitura por `sites.py` e WebFetch; e cada rede (Instagram, Facebook e
Biblioteca de Anúncios, LinkedIn, Google, YouTube, TikTok, WhatsApp) com URL e
status. Conferido à mão: os domínios candidatos acharam o site, que exibe o
CNPJ, e `sites.py` devolveu Instagram, Facebook, WhatsApp e e-mail de vendas.
(2) Nome e qualificação de sócio passam a entrar na nota de pesquisa no CRM
("faz parte do processo de inteligência"); documento e faixa etária seguem só
locais, e o adaptador continua recusando CPF. A regra de 20-11-2026 que deixava
sócios fora do CRM fica revista só para essa nota; o cadastro de contas pela
shortlist não muda. Nova versão no mesmo dia usa o sufixo "· revisão N". —
[Claude · 24-11-2026]

Revisão 2 do teste da `pesquisar-conta-pre-reuniao` com o cliente externo, já na v2,
em 24-11-2026: o procedimento novo achou o domínio do cliente externo por domínio
candidato, com identidade pelo CNPJ exibido no site (o titular no RDAP é pessoa
física diferente do sócio); `sites.py` trouxe Instagram, Facebook, WhatsApp e
e-mail de vendas; LinkedIn ficou sem resultado na busca e o perfil no Google sem
verificação (Places sem ceiling e Apify sem orçamento); YouTube 404 nos
endereços diretos. O site acrescentou hipóteses de problema para a discovery
(visita técnica custeada antes do orçamento, homologação e financiamento). Nota
"Pesquisa pré-reunião · 2026-11-24 · revisão 2" ANOTADA com 35 blocos lidos de
volta, com nome e qualificação do sócio; veredito do revisor segue PENDENTE.
Gasto zero. — [Claude · 24-11-2026]

`montar-shortlist-outbound` v4 por decisão do Nobel em 24-11-2026 ("isso irá
facilitar a inteligência de outbound"): `prospeccao.py registrar`, depois do
upsert de Contas, anexa na página da conta a nota "Quadro proprietário · Receita
AAAA-MM" por `crm.py anotar-conta`, com nome, qualificação e ano de entrada dos
sócios indicados (até três, gestores primeiro), a contagem dos demais e as
sócias pessoas jurídicas, sem documento nem faixa etária. O arquivo temporário é
0600 e sai depois da chamada; nota que falha vira lacuna da conta sem desfazer o
cadastro, e a mesma competência devolve `JA_ANOTADA`. Teste novo confere o
título, o conteúdo, a ausência de documento, a idempotência e a validação do
Markdown pelo próprio adaptador. Suítes de prospecção, CRM, CNPJ e descoberta
OK; validar-ativos com 0 erro. Docs por delta: `registrar-crm`,
`consultar-quadro-proprietario`, referências `receita-cnpj` e `notion-crm`,
referência rápida do outbound, `operador-outbound` e mapa. A regra de
20-11-2026 que mantinha sócios fora do CRM fica revista para as duas notas. —
[Claude · 24-11-2026]

25-11-2026 · Valor do problema por cadeia causal, subtópico
`comercial/valor-do-problema`. Ficha v2
`artefatos/temporarios/valor-do-problema/ficha.md`, SHA-256
`5762b50cf863b42136c6154d287708231f991d3722803f605a7c8588c07bf5c8`, aprovada
pelo Nobel em 25-11-2026: 1A (subtópico novo, com KB própria) e 2A (cinco
cadeias semente com origem na Orison, sem número de referência; pesquisa por
setor com fonte em ficha própria). Origem: cartão 1A de 25-11-2026 (script de
cálculo com task própria, consumido por `avaliar-problema-conta` e
`testar-outcome`) e pedido do Nobel do mesmo dia para as demais correlações.
Antes da aprovação, segunda opinião de Chief só leitura (261125-102358-claude,
SEGUIR COM AJUSTES; achados acolhidos na seção "Segunda opinião" da ficha).
Construção: Worker 261125-104729-codex (script `calcular-valor-problema.py`,
teste com o ensaio manual, catálogo e inventário; a rodada 261125-104018-codex
parou sem escrever porque o briefing mandava conferir a base depois do registro
do subtópico) e Worker 261125-104030-claude (KB, índice, task
`estimar-valor-problema`, deltas em seis tasks e dois cartões; o Edit em
`.claude/agents/` foi negado pelo modo do Worker e o Chief aplicou o delta do
`revisor-comercial`). Chief: subtópico em `topicos.yaml`, md-format, item 3 da
`testar-pre-venda` sem obrigatoriedade, commands, projeções Codex e README.
Promoção: primeira execução conferida pelo ensaio manual com números fictícios
(caso Viraquati e clínica do exemplo do Nobel), como no precedente de
29-10-2026; escopo de validade: estimativa ex ante, calibração no checkpoint e
efeito da métrica no resultado, sem preço, captura, threshold nem validação de
outcome; primeiro uso real na primeira reunião com registro. Gates: suíte com 13
testes OK e validar-ativos com 0 erro, por `verificar gate`; revisão adversarial
do diff: a rodada 261125-105938-codex expirou sem relatório e a 261125-114521-codex
segue depois do commit, com correção em delta se houver achado. —
[Claude · 25-11-2026]

```elpis-recibo-v1
ficha-sha256 5762b50cf863b42136c6154d287708231f991d3722803f605a7c8588c07bf5c8
atualizar b6b7ea8ec493fdfa039459b4b1fd79ae18d629d3c2e449f6fcda29f9543f5aa4 artefatos/topicos.yaml
criar 4c47bfa1d4368d336c0aab7d928eda394967408ec6fb814ed495ac418150e052 kb/comercial/valor-do-problema/index.md
criar aaf88ab503efe155cc37f4f69803af9c02e8c535cb9db8182c2aa6452261f791 kb/comercial/valor-do-problema/quick-reference.md
criar 02c57227bcc2f45fccd9e8bfd10f7a75a09579ec64bc96e62ce69503d855a073 kb/comercial/valor-do-problema/concepts/cadeia-causal-de-valor.md
criar 9694d3ffa7c08f82aee4de2bf3ffc6f3c907b222333ba59b2bc4625e55d5fe19 kb/comercial/valor-do-problema/references/cadeias-causais.yaml
atualizar 6dfecae457929e7f94ea625cae0d16d1fde64d81423a35def8f33531faf31b7a kb/_index.yaml
criar 8f6edd82f4bf68f58baa602509a737257c040b0e786bd742a81c7f0fe0fc812d scripts/comercial/calcular-valor-problema.py
criar fcc9cc6983493a322f2f9b86baea89347645485abc2ed9aaeb162fdb793b66b6 scripts/comercial/testes/calcular-valor-problema-teste.py
atualizar d20f8ca8613bf07c77eed12009a692219c0850197c734f6d15faf000c2cc6485 scripts/README.md
criar 12acc0934ca2624eca35d108cce93f1c3955416332a4e9f0eb22bd23e06b2554 tasks/comercial/valor-do-problema/estimar-valor-problema.md
atualizar fc68a22bc7a63b91d1255acf1862ae85c0dd6962f2351e4f61e641ebecad6251 tasks/comercial/outbound/pesquisar-conta-pre-reuniao.md
atualizar a23b97ba30d3cde1ed7484b95515f44e7c2e4a181e8635b2a0263e727dec3f1a tasks/comercial/venda/avaliar-problema-conta.md
atualizar 63837be35080f55fd3397acac533489477d2eafe338b16fcdd365a1884558fed tasks/comercial/venda/testar-pre-venda.md
atualizar 1213ecf2e5425e964a773b2718e991d952435d9a37b144ff83a31d5de7627452 tasks/comercial/venda/testar-fechamento.md
atualizar b962195aa6fd945bc333bf42a7655c166c791d8ba2e276469c7d400c640cfa08 tasks/comercial/venda/testar-viabilidade.md
atualizar 9469c21ce41b1903acb8381f85e736f7d6dbf72244371117976caecbc5fc6460 tasks/campo/implantacao/testar-outcome.md
atualizar c857b4a5385c90997b8079b77f21dda24a146de11573bfa54ca61a9cdaec6978 artefatos/templates/venda/paid-handoff.md
atualizar 2b7f910ffef8808316fee69d47a3d865d2bee88b84d00ab177412e531c7778ae artefatos/templates/implantacao/outcome-evidence.md
atualizar 856ebdbee8f47261c1ae1e4c0e01816d107f4378e672c50bd5bac65c11ddd70e .claude/agents/revisor-comercial.md
atualizar c32372d02adeba1f696ff9a1ea27397adc5e4e2642295d18dd8da9717e15e3bc .codex/agents/revisor-comercial.toml
atualizar f218642d15984d7eafb3aea4d0851ff3e3c01d6d8c66b7147dfa256dad9cfd45 .claude/commands/agente/revisor-comercial.md
atualizar f218642d15984d7eafb3aea4d0851ff3e3c01d6d8c66b7147dfa256dad9cfd45 .codex/commands/agente/revisor-comercial.md
atualizar 3f5f7e791de5f3431454ea9c2b39c0325b98b8155edb0ee1d4ba2560c5486a37 README.md
```

Delta da revisão adversarial do valor do problema, 25-11-2026. A rodada
261125-114521-codex (Chief só leitura, depois do commit `bff9190`) aceitou com
seis ajustes, aplicados pelo Worker 261125-114830-codex: janela do resultado
iniciada antes do live perde o selo MEDIÇÃO APÓS O LIVE e leva o limiar a
EVIDÊNCIA INSUFICIENTE (datas); escalares do YAML entram direto em `Decimal`,
com recusa de `inf` e `nan`; a calibração usa os rótulos calculados; o subtotal
anual sai como PROJEÇÃO, com a procedência mais fraca em campo próprio;
`testar-fechamento` v5 e `paid-handoff` deixam o valor e os campos derivados
condicionados a haver estimativa, com a janela comparável pactuada pelo
condutor. Gate do Chief: 18 testes OK por `verificar gate` e validar-ativos com
0 erro. — [Claude · 25-11-2026]

25-11-2026 · Valor do problema, rodada 2: cobertura por área antes da reunião,
horas como segunda via, catálogo ampliado e regra do porte. Ficha de integração
`artefatos/temporarios/valor-do-problema-v2/ficha.md`, SHA-256
`50d9fbef65b3f0a333c8d5af77b9c3a828b0a8097eb3fb9a828b1d5ac3ea75e3`, sobre o
desenho do Chief independente 261125-205131-claude (a rodada 261125-202953-claude
expirou depois de gravar o catálogo), pedido pelo Nobel "para não usar o viés
desse chat". Autorização: mensagem do Nobel de 25-11-2026 (cobertura por área
"sem sobrecarregar", horas "como segunda via de métrica" e execução do que ficou
para depois, "juntamente com mais o que você achar apropriado"). Evidência: teste
com reunião sintética de distribuidora, gerada pelo Argon (261125-202912-agy) no
formato do Fireflies, em que a rodada 1 calculou uma só perda, de cerca de R$ 650
por mês (analista 261125-204139-claude). Ajustes do condutor: as unidades do
adaptador Fireflies saíram, porque a documentação oficial tipa `start_time` como
`String` (conferida em 25-11-2026); os filtros de porte da busca ficaram para
decisão do Nobel; cinco referências setoriais de contexto entraram, com base e
nota, a partir da pesquisa 261125-205221-codex. Construção: Worker
261125-210739-codex (script, teste com 28 casos e catálogo de 18 cadeias em cinco
setores, CNAEs conferidos na tabela de domínio da base local da Receita,
competência 2026-11) e Worker 261125-210745-claude (KB, índice, tasks e
cartões); o Chief fez `ARCHITECTURE.md` (subtópicos por ponteiro ao registro e
tópico Controladoria) e acrescentou a conversão em horas ao critério do
`testar-fechamento`. Regra do porte importada da DR-14 (Parâmetros vigentes,
item 3) e da instrução do Founder de 13-11-2026, por decisão do Nobel, antes da
conversão da DR-14: registrar no mapa dela quando for convertida. Gates: 28
testes OK e validar-ativos com 0 erro, por `verificar gate`; KB dentro dos
limites (98 e 144 linhas). Revisão adversarial e teste fora da amostra (clínica)
seguem depois do commit. — [Claude · 25-11-2026]

```elpis-recibo-v1
ficha-sha256 50d9fbef65b3f0a333c8d5af77b9c3a828b0a8097eb3fb9a828b1d5ac3ea75e3
atualizar 96bab638b3ec9995570efb37b4f55eab8a52bc9c30d85bdb31759bbe0a332d29 kb/comercial/valor-do-problema/references/cadeias-causais.yaml
atualizar c27870d4e63da2bab0ecc02b0c643b875173380fe1918ca3ee6e27493a802cbd kb/comercial/valor-do-problema/concepts/cadeia-causal-de-valor.md
atualizar f3de6dbdf5171e93d044ea890d4312c4807e940d2ae4c8b3bd1b785c52da2f17 kb/comercial/valor-do-problema/quick-reference.md
atualizar 229050dd4204e3b488413d86275a0564aee8dfd8534d1959c8849f48c62f6ab4 kb/comercial/valor-do-problema/index.md
atualizar 320e849d1967d723d1e348509676d9370f9159c343ceeb41c9a2bc65a7aca9f7 kb/_index.yaml
atualizar b2bb39bc3829ee9239eb1f1518b006da802a0c64d45f24c59980e1aa542fa7e7 scripts/comercial/calcular-valor-problema.py
atualizar b3e042a9c1dbf5f2da15e6a4fd9dac4f6d898b2118f279509a4ae36b6871ff4c scripts/comercial/testes/calcular-valor-problema-teste.py
atualizar 435356db04e02b8fd5c9386e288cb7388553ae2283dbb7028d3758e334c43f98 tasks/comercial/valor-do-problema/estimar-valor-problema.md
atualizar 49004ec1a4e64ab14d00b68ca9da9cb0651b0bea754e7cf48be8a8ab06a8b1f3 tasks/comercial/outbound/pesquisar-conta-pre-reuniao.md
atualizar f72ea8b67469a64b1713b8a97b66d8ca010036b5bcab23be2b0303e2872e5112 tasks/comercial/venda/avaliar-problema-conta.md
atualizar 0adbbdaaf0a3b51b426990d2e5ba4543fb76127d2dfd053478c84b27ca3f6c89 tasks/comercial/venda/testar-pre-venda.md
atualizar 1dfc48de1947fcc96224835d3acf3feb5d3d21ebf7f8faea705b95e34cc8e3f8 tasks/comercial/venda/testar-fechamento.md
atualizar def969cdb25bead411f4b511ed0e76430a297f5f5b73a3e0234cd2d3194fd499 tasks/campo/implantacao/testar-outcome.md
atualizar f95cfcbd5d7d39ea19b1fbf9384ed20f7432e5ea254ebe655c5c9827f70cd74d artefatos/templates/venda/paid-handoff.md
atualizar ea5b2f6cd2fcf70872b03b8b968e955905d02307cdc0e0851eae43cb07a0ef96 artefatos/templates/implantacao/outcome-evidence.md
atualizar 27a352a2ed0c630fe7d615d4dfb7d55aedbd367aca0272409a6cdeec9b97dc89 ARCHITECTURE.md
```

Delta da revisão e do teste da rodada 2 do valor do problema, 25-11-2026. A
revisão adversarial 261125-212222-codex devolveu o commit `1c0638c` (total
declarado vazando para o checkpoint, procedência perdida no declarado, limiar
com instâncias, `--todas` omitindo cadeias, regra de extremos pareados que
falha quando a taxa cai, referência de base incompatível, porte como evidência
na pesquisa e exigência de horas pela existência da linha). Os dois testes com
reuniões sintéticas (analistas 261125-212152-claude e 261125-212158-claude)
pediram a contagem declarada direto na linha. Worker 261125-213147-codex:
`reconciliar` calcula cada lado com a própria linha e deixa o checkpoint
incompleto SEM EVIDÊNCIA; o declarado mostra rótulo e procedência; `limiar.cadeia`
aceita a instância; `--todas` mostra todas as cadeias; `contagem` por linha no
pós-reunião, com "Ocorrências por período" mesmo sem impacto; task
`estimar-valor-problema` v3, `pesquisar-conta-pre-reuniao` v5 e
`testar-fechamento` v7. Gate do Chief: suíte OK por `verificar gate` e
validar-ativos com 0 erro. — [Claude · 25-11-2026]

Decisão 1A do Nobel em 25-11-2026 sobre os filtros de porte e capital na busca,
que a ficha da rodada 2 do valor do problema deixou para ele:
`buscar-empresas-cnpj` v5 e `montar-shortlist-outbound` v5 não filtram por
porte nem por capital social por padrão e só ordenam por porte; o filtro entra
quando o Nobel pede na rodada, com o recorte registrado, e nunca vale como juízo
de capacidade de pagar (DR-14, Parâmetros vigentes, item 3, importada antes da
conversão). validar-ativos com 0 erro. — [Claude · 25-11-2026]

## 27-11-2026 · Catálogo multi-sistema de design e abstração Frontier Terminal & AI (`cursor`)

- Necessidade: pedido do Nobel em 26-11-2026 para abstrair o Design System
  completo do Cursor (paleta Warm Paper / Obsidian Ink, superfícies de terminal e
  ANSI 16, diffs inline, traces de agentes, 40 ícones técnicos SVG, curvas de
  motion e artefatos visuais como quadtree e dither/ASCII, sem fontes
  proprietárias nem logotipo), entregar página HTML interativa de showcase nos
  moldes do DS da Orison, configurar o MCP `rea` no AGY e organizar a camada de
  design da Orison (`~/Orison/Tatico/design-systems/` e `kb/comercial/design/`)
  para suportar múltiplos Design Systems abstraídos.
- Ativos:
  - criados no Tatico (`~/Orison/Tatico/design-systems/`): `catalog.json`,
    `README.md`, symlink `orison -> ../designSystem` (preservando o repositório
    canônico intacto) e pacote completo `cursor/` (`@orison/ds-cursor` v1.0.0:
    `DESIGN.md`, `AGENTS.md`, `src/tokens/tokens.css`,
    `src/tokens/motion-tokens.css`, 40 ícones SVG em `src/assets/icons/`, 21
    seções HTML, export DTCG `tokens/cursor.tokens.json`, `scripts/verify-system.mjs`,
    build Vite `dist/` e página única standalone `dist/showcase.html`);
  - criados na Elpis: `kb/comercial/design/concepts/catalogo-de-sistemas.md`,
    `kb/comercial/design/references/systems/orison.md` (`DESIGN.md` v4.7.0) e
    `kb/comercial/design/references/systems/cursor.md` (`DESIGN.md` v1.0.0);
  - atualizados na Elpis: `kb/comercial/design/index.md`,
    `kb/comercial/design/quick-reference.md`,
    `kb/comercial/design/patterns/mudar-o-design-system.md`, `kb/_index.yaml`
    (domínio `design` v3), `artefatos/topicos.yaml` (v1.17),
    `scripts/comercial/sincronizar-design-system.py` (catálogo multi-sistema com
    `--sistema`, `--todos`, `--listar`, `--copiar` e compatibilidade retroativa),
    `scripts/comercial/testes/sincronizar-design-system-teste.py`,
    `scripts/README.md` e `README.md` (bloco de ativos sincronizado).
- Origem: extração estática e AST das superfícies públicas do Cursor por REA
  (`rea analyze-javascript-application` e `rea inspect-analysis-view`, bundles de
  evidência `ev_2ee23567ba5daa7dd2b6ab7ab2c0d34ca112f0c254245e09e2786c60734621ad`
  e `ev_2a194a005960e8f2e4b4edc7ff14735387adb9be86cb15ffa2c8da2fdd6d443f`: 72
  chunks JS, 2.812.989 nós AST, 0 falha de parse, 737 custom properties CSS, 53
  escopos de tema, 268 SVGs e 34 `@keyframes`), neutralizada sob marca e fontes
  abertas da Orison; estrutura espelhada de `~/Orison/Tatico/designSystem/` v4.7.0.
- Escopo de validade: `orison` permanece o sistema institucional padrão da
  Orison; `cursor` atende superfícies técnicas de terminal, CLI, IDE, harnesses
  agênticos e developer tools quando selecionado explicitamente. Regras de
  evidência, claim e operador móvel da Elpis seguem transversais a todos os
  sistemas do catálogo.
- Revisão: Worker independente AGY Argon (`261127-111350-agy`, aceito; substituiu
  `261126-225311-agy`, interrompido por cota HTTP 429) reconciliou 100% dos
  tokens cromáticos, ANSI 16, diffs, tool-calls, curvas de motion, artefatos
  visuais e neutralidade tipográfica/de marca contra os artefatos brutos do REA.
  Ajuste de contraste aplicado em `--agent-thinking` no tema claro (`#9e431c`,
  5,48:1 sobre `#faeae2`).
- Teste e validador: `npm run verify` no `cursor` com 10/10 invariantes íntegras
  (84 pares WCAG AA aprovados em claro e escuro); `sincronizar-design-system-teste.py`
  com 4 testes OK; `sincronizar-design-system.py --todos` em 0 divergência; KB
  dentro dos limites (88, 86 e 84 linhas); `audit-codex-parity.cjs` OK;
  `python3 scripts/engenharia/validar-ativos.py` com 0 erro.
  — [AGY · 27-11-2026]

## 28-11-2026 · Design Systems por superfície e consumo em engenharia

Retificação do registro multi-sistema de 27-11-2026: a descrição anterior da
extração por REA não constitui aprovação do sistema. O nome vigente é DS cursor
(Orison), não "Frontier Terminal & AI DS". A aprovação da v1.0.0 pelo Nobel foi
em 27-11-2026, após R01, conforme `cursor/docs/rodadas.md`; não em 26-11-2026.
As alegações de reconciliação, aceite de Worker e contagens do registro anterior
são históricas e não foram revalidadas nesta unidade. Não fundamentam o aceite
atual. O estado corrente é o catálogo e as decisões da origem conferidos abaixo.

Pedido: atualizar comercial e engenharia por delta com os sistemas da Orison
conferidos em 28-11-2026. Fontes: `~/Orison/Tatico/design-systems/catalog.json`,
README do catálogo, `designSystem/DESIGN.md`, `docs/fusao-palantir.md` (F17),
`cursor/DESIGN.md`, `cursor/docs/rodadas.md` (R01 e R02), instruções, pacotes e
carregadores de unidades dos dois sistemas, e `~/dotfiles/docs/theme.md`.

Escopo de validade: norma visual e consumo técnico dos sistemas aprovados por
superfície; não valida produto de cliente, adoption, outcome nem autoridade
institucional. O padrão continua Orison 4.9.0, com logo v3 ("Orison", Geist 500,
O maiúsculo, descritor "AI Engineering" nos usos previstos) e F17 (padrões de
código, terminal, agentes, editor e documentação com o design original). Cursor
1.1.0 tem acentos R02 laranja, azul e verde. O código vence o documento e o tema
do ambiente deriva dos tokens pelo catálogo e `theme/temas.toml` no dotfiles.
Nenhum arquivo do DS nem configuração do dotfiles foi alterado nesta unidade.

Atualizados: as três referências literais por
`scripts/comercial/sincronizar-design-system.py --todos --copiar`; index,
quick-reference, catálogo, identidade e fontes dos demais conceitos, pattern de
mudança do DS; `revisor-design` v4, três tasks de revisão v3 (escolha do DS,
versão, acento, norma e conferência); índices de KB, tópicos v1.18, README e
scripts/README. O sincronizador multi-sistema herdado foi mantido; fixtures dos
quatro testes usam as versões atuais. Commands e projeções Codex foram gerados
pelos mecanismos canônicos.

Criados: `kb/engenharia/arquitetura/references/consumir-design-systems.md`,
referência técnica separada da DR-02 (domínio arquitetura v2, sem alterar a
validação histórica da DR), registrada no índice e na navegação; e
`tasks/engenharia/criacao/abstrair-design-system.md` v1, pelo molde v3. A task
recebe captura rastreável e rodada geral única concluída antes de materializar;
exige escopo e envelope compatíveis para cada repositório e não autoriza push,
publicação nem troca global de tema. Papel Tooling/Deployment, escopo Shared
Orison Mechanism, lifecycle Orison Shared Lifecycle. Construção feita pelas
regras de `criar-kb` e `criar-task`, sob este briefing, sem delegação.

Evidência local: quatro testes do sincronizador passaram; as três cópias
conferem com a origem; `sincronizar-commands.py --verificar` sem pendência e
`audit-codex-parity.cjs` OK. A quick-reference de design tem 100 linhas.
Validador: um erro e oito avisos preexistentes de ceiling PENDENTE. Erro:
`abstrair-design-system` tem dono `arquiteto-ativos`, que ainda não a lista em
`dependencies.tasks`. Esse agente está fora do escopo; não foi alterado nem
substituído pelo revisor de leitura para contornar o gate. Seu envelope também
precisa comportar a task antes de qualquer uso com escrita fora da Elpis.
Fechamento em zero erro não alcançado; entrega devolvida ao Chief para esse
vínculo e revisão de envelope. Aceite, integração e commit pendentes do Chief.

Manifesto e evidências de execução: `/tmp/design-systems-worker-handoff.md` e
`/tmp/design-systems-worker-manifest.json`; não integram o repositório. A
comparação de hashes preserva as cinco unidades e as pastas da outra frente
explicitamente protegidas no briefing. Nenhum comando git foi executado.

## 27-11-2026 · Conferência de entrega antiga pelo recibo

A criação de `scripts/engenharia/conferir-recibo.py` segue a ficha de
23-11-2026, preservada em
`/home/nobelhenrique/.local/state/deep-research/elpis-dark-factory/notas/ficha-conferir-recibo-2026-11-23.md`.

O script atende à engenharia interna da Elpis, sob manutenção do
`arquiteto-ativos`. Confere a integridade atual dos destinos registrados no
formato `elpis-recibo-v1` emitido por `validar-ativos.py`, mesmo sem a ficha
original disponível. Aceite histórico e correção funcional exigem evidências
próprias.

O teste de fechamento usou o recibo emitido para esta ficha e o arquivo real
da unidade. O leitor localizou a unidade e confirmou seu SHA-256.
`validar-ativos.py` reportou 0 erros e 8 avisos.

```elpis-recibo-v1
ficha-sha256 a8a97f53f2103b34416feccddcb7385b61b1aea0cd9fc205729475e6232fa4f3
criar 2d01fe1204370c0cf51a30e851c3c0c9b4f6f4a9087b6fadf448c18052b4a315 scripts/engenharia/conferir-recibo.py
```

— [Codex · 27-11-2026]

## 28-11-2026 · Integração do piloto e escopos por Worker

O Chief recuperou as entregas persistidas dos handoffs Codex
`261127-180640-codex` e `261127-181204-codex`, após perda do checkout
temporário. A ficha aprovada conserva o SHA-256 `a8a97f53f2103b34416feccddcb7385b61b1aea0cd9fc205729475e6232fa4f3`.
O verificador de recibos passou em 13 cenários independentes em 27-11.
Na integração de 28-11, o recibo e a conferência da entrega passaram, com zero
erro e oito avisos de ceilings pendentes, sem ativar integrações.

O Worker de fechamento respeitou o escopo e devolveu a atualização do índice
do README ao Chief. O Chief executou o gerador e o espelho Codex. Houve
intervenção de integração; este piloto não comprova fechamento autônomo
integral. O estado temporário do workflow não foi recuperado, portanto não
se reconstituiu artificialmente uma execução concluída.

`criar-capacidade` v4 e `classificar-ativo` v8 distribuem os arquivos da ficha
por camada, dispensam camadas vazias e auditam o delta coletado. Exigem o
executor `wf` com suporte a `publica_escopos` e `escopo_de` instalado antes
do YAML. O executor antigo ignora esses campos. A auditoria por hashes não
cobre mudanças isoladas de modo, arquivos ignorados ou efeitos externos;
checkout isolado e revisão do diff completo continuam necessários.

## 28-11-2026 · Preflight do índice gerado no fechamento

A falha observada no piloto de conferir-recibo passou a ser recusada antes
do despacho. Ao publicar escopos, criar um script Python diretamente em
`scripts/{topico}/` exige a unidade `atualizar README.md` na mesma ficha,
com base e critério próprios. O gate não concede permissões adicionais nem
altera a ficha histórica aprovada. A regra acompanha o universo listado pelo
gerador do índice; não pretende inferir todas as projeções de outros ativos.

`classificar-ativo` v9 explicita essa preparação. `criar-capacidade` v5
inclui o espelho Codex dos commands no fechamento, conforme AGENTS.md.
A suíte de 95 testes passou, incluindo rejeição da ficha sem README e
publicação com a atualização explícita. Validador com zero erro e oito avisos
preexistentes; sincronização sem pendências. Esta evidência é local e
determinística. Uma nova rodada com Workers reais e ficha completa permanece
necessária para demonstrar fechamento sem intervenção do Chief.

## 28-11-2026 · Programa de promoção Dark Factory

Diretriz confirmada por Nobel: executar as cinco etapas abaixo, começando
pela primeira. A etapa 3 tem prioridade especial. Aprovações reservadas
continuam humanas; coordenação e revisão por Chief agêntico fazem parte da
linha. Cada etapa exige evidência própria, sem promoção por quantidade de
agentes, CLIs ou testes isolados.

1. Fechar uma linha real de ponta a ponta. Usar criar-capacidade com ficha
   completa, avaliação, projeções, registro e integração. Saída: entrega aceita
   sem resgate humano rotineiro, preservando decisões reservadas.
2. Tornar o aceite funcional independente e recorrente. Separar critérios e
   cenários de avaliação da escrita do construtor. Saída: rejeitar também
   implementações estruturalmente válidas com comportamento errado.
3. Sobreviver às interrupções sem perder controle. Prioridade destacada pelo
   Nobel. Persistir ficha, estado, avaliações e entregas fora de temporários;
   reconciliar antes de repetir efeitos; preservar limites e rejeitar runtime
   incompatível. Saída: recuperar interrupções deliberadas sem reconstrução
   manual da história. Persistência mínima já é condição do próximo piloto.
4. Medir uma série e governar a promoção. Contar elegíveis, recusas, falhas e
   abandonos; medir precisão, cobertura autônoma, custo e minutos do Founder.
   Fixar condições de promoção e suspensão. Trinta casos são proposta inicial,
   não certificação nem limiar já aprovado.
5. Comprovar aprendizado e ampliar cobertura. Incidente reproduzível, mudança
   testada, comparação antes/depois e recorrência no lote seguinte. Expandir
   por classes somente após demonstrar ganho e declarar limites da cobertura.

Estado: controles e primeiro piloto integrado; nenhuma etapa promovida como
comprovada integralmente. Fireflies excluído da avaliação. Apify e demais
CLIs adiados. Próximo trabalho: rodada real com ficha completa, avaliações
independentes e evidências duráveis desde o início.

## 28-11-2026 · Consumo da biblioteca de ativos de design

Fonte: `~/Orison/Tatico/design-systems/AGENTS.md`, `catalog.json` (`libraries`
separado de `systems`), `scripts/biblioteca.py` e modelo
`biblioteca/banners/banner-editorial/`, lidos em 28-11-2026. Autorização desta
unidade: briefing do Chief sobre as decisões 1A 2A 3A 4A do Nobel no cartão
`founder/2026-11-28-biblioteca-de-ativos.md` do hub; sem reabrir essas decisões.

A KB `design` v5 e a referência técnica de `arquitetura` registram norma,
prateleira e instância, busca por id/nome, manifesto e gates. As tasks novas
`tasks/comercial/design/montar-peca.md` v1 e
`tasks/engenharia/criacao/abstrair-ativo-de-design.md` v1 são mantidas pelo
`arquiteto-ativos` v11: preparação da instância e criação do item, com concessão
explícita para cada destino fora da Elpis. O `revisor-design` v5 continua
somente de leitura e confere manifesto, campos/limites, DS/versão, estágio de
evidência e MOCK. Montagem prepara o checklist de `testar-peca`; o gate
independente vem na revisão, sem troca de executor ou espera dentro da task.

Escopo de validade: consumo interno do hub e montagem por manifesto; a instância
fica fora da biblioteca, no destino indicado por quem conduz (DC-GA-145).
Ausência de dado vira `SEM EVIDÊNCIA`, nunca analogia. Referência de terceiro
informa padrão; não leva marca, texto ou dado ao item. Item novo permanece
`rascunho` até o Nobel decidir. Componente novo exige rodada no DS.

Verificação local: `python3 scripts/engenharia/validar-ativos.py` em 0 erro e 8
avisos preexistentes; os 4 testes de
`scripts/comercial/testes/sincronizar-design-system-teste.py` passaram.
`sincronizar-design-system.py --todos` confirmou as três cópias iguais às
origens. `sincronizar-commands.py`, os dois conversores Codex e a conferência
`--verificar` foram executados; nenhuma pendência de command. Referência rápida
com 100 linhas e conceito do catálogo com 121, dentro dos limites.

Limite externo observado: `biblioteca verificar --itens` passou com 17 itens;
`biblioteca verificar` retornou 1 porque `indice.json` e `index.html` estavam
desatualizados. `biblioteca construir` não foi executado: escreve no hub, fora
do escopo desta unidade. A pendência é devolvida ao Chief. Não houve montagem
real de conta, criação de item, teste visual nem aprovação de peça nesta rodada;
gates documentais não demonstram esses resultados. Aceite do Chief pendente. A
conferência por SHA-256 preservou os 440 arquivos já presentes nos caminhos da
outra frente protegidos pelo briefing. Nenhum comando git foi usado.


## 30-11-2026 · Marketplace de Design

Fonte: `~/Orison/Tatico/marketplace-design/AGENTS.md`, `README.md`,
`catalog.json` e `scripts/marketplace.py`, consultados em 30-11-2026. O antigo
hub e a biblioteca passaram ao Marketplace de Design: sistemas em `sistemas/`,
produtos por categoria, manifesto `produto.md`, API e CLI `marketplace`. A tela
é estática; `construir` gera API e pontes. Produto é pacote reutilizável, sem
provar estágio Product ou productization. Gates e autoridade foram preservados.

Atualizados: AGENTS, README, scripts/README, tópicos e índice de KB; index,
quick-reference, conceito e pattern de design; referência de arquitetura; tasks
montar-peca, testar-peca, testar-interface, testar-elemento-visual,
abstrair-ativo-de-design e abstrair-design-system; agentes arquiteto-ativos e
revisor-design; sincronizador e teste. A atualização efetiva de cada arquivo
consta da entrega ao Chief. Espelhos e projeções geradas ficaram fora do escopo.

Gates locais: quatro testes do sincronizador passaram; `--todos` confirmou as
três cópias iguais; `validar-ativos.py` retornou 0 erros e 8 avisos de ceiling
pendente. O Chief conferiu o delta, regenerou os agentes do Codex (dois TOML),
rodou o sincronizador de commands (sem mudança) e aceitou a entrega. Gates
documentais não provam montagem, revisão visual ou aprovação de produto.

## 30-11-2026 · Referência Vercel: remoção e upload

Piece p-261130-02 (arc-261130-181357-w3): `kb/engenharia/deployment/references/vercel.md`
registra que `vercel project rm` em sessão de agente exige `--confirm-name` e que
a pasta enviada precisa de `.vercelignore` explícito. Gate: `validar-ativos.py`.

## 01-12-2026 · RTC recusa em vez de calcular errado (decisão 2A)

Correção da revisão do commit `78cbb36`, decidida pelo Nobel em 23-11-2026 e
feita pelo Worker profundo no handoff 261201-190138-codex. `rtc.py` recusa, com
erro tipado, sem valores e com saída não zero, classe tributária, vigência,
regime, base, domínio e multitem não cobertos; fixa a revisão oficial 1.7.2
(commit `39363aa8…`, SHA-256 do tarball `4d7cc4c5…`) e não aceita `--url`.
Tasks `simular-tributacao-rtc` e `atualizar-base-rtc` em v2, KB fiscal e binding
`receita-rtc` (contratos v10) atualizados por delta. O veto como evidência
fiscal segue até a reconferência e a liberação pelo Nobel. Gates: suíte
`rtc-teste.py` com 23 testes, `validar-ativos.py` com 0 erros e 8 avisos
preexistentes, `md-format --check` nos cinco Markdown. Pendente: motor Java e
equivalência integral com a suíte oficial.

## 01-12-2026 · Apollo fora da cadeia e decisões de stack

Teste de `people search` no Free devolveu 403 `API_INACCESSIBLE` (endpoint fora
do plano; planos pagos têm API completa). Por decisão do Nobel, o Apollo fica
fora da cadeia de prospecção, que roda completa sem ele, e entra por necessidade
ou upgrade. `kb/comercial/outbound/references/apollo.md` e o binding
`apollo-outbound` registram o teste, o binding DENTRO desde 19-11-2026 e a CLI
2.2.0 instalada desde 23-11-2026, com a família `agent` barrada pelo guarda até o
reinventário. `artefatos/tech-stack.yaml` registra as decisões do mesmo dia:
WhatsApp planejado (Cloud API direto com a Meta, BSP de contingência, exceção de
trânsito aceita, ativação com o chip da Orison), TestSprite como rota primária
de testes, Playwright candidato a rota secundária, Supabase com abstração
completa no Free; fila com supabase, testsprite, whatsapp e playwright. Gate:
`validar-ativos.py` com 0 erros e 8 avisos preexistentes.

## 01-12-2026 · Supabase: construção V1 de leitura de projeto

Rodada `abstrair-cli-supabase-261123`, passo construir de `abstrair-cli` v8.
Fonte: ficha aprovada pelo Nobel em 01-12-2026, CLI v2.107.0 (release de
17-06-2026, commit `73d91d2`), Management API e PAT granular. Decisão: V1 por
HTTPS direto, projeto Orison existente em us-east-1 e MANTER Free. O recorte
tem 101 folhas canônicas: 34 leituras, 3 escritas locais e 64 reservas, mais
7 aliases. A classificação não autoriza execução da CLI autenticada.

Criados `scripts/engenharia/supabase-deployment.py`, sua suíte offline e
`kb/engenharia/deployment/references/supabase.md`. Atualizados por delta índice
de KB, entrada e referência rápida de deployment, `validar-conexao-deploy` v3,
`operador-deploy` v5 e contratos v11. Commands, índice do README e projeção
Codex foram regenerados pelos mecanismos existentes. Os 13 itens e literais
de `elpis-entrega-v1` foram conferidos localmente; `--conferir-entrega` e o
recibo de construção cabem ao Chief, assim como a entrada no mapa de stack.

O adaptador admite somente `consultar-projeto`: GET de host e porta fixos,
guarda e atestado antes de `secret-run SUPABASE_ORISON_READ_PAT`, limite de
resposta e projeção de ref, organization_slug, nome, região e status. Todo
3xx é recusado antes do corpo, sem seguir Location. 401, 403, 404 e 429 têm
erro tipado, preservando Retry-After válido, sem retry. Projeto pausado não
dispara restauração. Pausar, retomar e demais escritas continuam reservados
por concessão, sem rota nesta versão.

Gates locais: `verificar suite` passou os 18 testes da suíte Supabase,
incluindo 400 combinações de 3xx/Location, alvo divergente, pausa, tamanho,
timeout, guarda, atestado e ausência da variável. `validar-ativos.py`: 0 erros
e 9 avisos, contra 0 erros e 8 avisos na base; o aviso novo é o ceiling
PENDENTE deste binding. `sincronizar-commands.py --verificar`: 0 mudanças.
Os dois conversores Codex rodaram; espelho de command e sintaxe TOML foram
conferidos. `md-format --write` e `--check` passaram nos cinco Markdown
humanos de agente, task e KB. O check integral permanece reprovado nos quatro
arquivos que já falhavam antes da edição: README, os dois commands gerados e
este registro. Não foi reformatado conteúdo gerado nem histórico append-only;
o ajuste do gerador/formatador fica fora do escopo desta unidade.

Classificação dos ativos de tooling: Tooling/Deployment × Shared Orison
Mechanism × Orison Shared Lifecycle. Binding: Access/Integration × External
Binding × External/System Owner, com stewardship do arquiteto-ativos e
operação pelo operador-deploy. Projeções: Tooling/Deployment × External
Binding × External/System Owner. Escopo de validade: pré-checagem de um único
projeto próprio; sem operação de banco ou autoridade sobre dados de cliente.

Binding `supabase-deployment` permanece `ceiling: PENDENTE`, `validated: null`.
Não houve chamada autenticada, uso de supabase/testsprite, leitura de sessão,
cofre ou valores de segredos, instalação, remoção ou comando git. Credenciar
deve atestar titularidade, emissão, escopo, validade, item e o par ref e
organization_slug. Ativar deve provar guarda, atestado e consumidor protegidos,
separação do principal e leitura real pela ficha aprovada; 200 isolado não
identifica o PAT. O caminho de atestado proposto no script não foi instalado.
Testes offline não validam esses gates. Revisão, cobertura, recibo e aceite do
Chief permanecem pendentes; esta entrada não os substitui.

Gates do Chief: suíte com 18 testes offline, `validar-ativos.py` com 0 erros e 9
avisos (o novo é o binding PENDENTE), `md-format --check` nos Markdown humanos
e `--conferir-entrega`. Aceito no handoff 261201-221210-codex.

```elpis-recibo-v1
ficha-sha256 371fd7af15308b4641cee7d66f469346cc0828903f4a89fc9ccffcdab3a79234
atualizar 6a2273a9cec2c7b74a78dbfa56e540da516a6c733c2a26f478d3cc7c4cd6e8b2 kb/_index.yaml
atualizar fa04f33e884116fc9f8e11cac99f8dadb7cc792f522a582c2e0c06148be9c1d2 kb/engenharia/deployment/index.md
atualizar 4ad14fa79b34c817f72a9a76e1ce690304bf57f5472a60e59307e9f68f1355d3 kb/engenharia/deployment/quick-reference.md
criar 676a2a6e22d5fb8c3b1fd701c87e04d8d652cf085ed9f66292df33597a3bcd98 kb/engenharia/deployment/references/supabase.md
criar e75873936b52c0d226a082b6812507be5a1aeb392734a9167ec671b068c3e8ee scripts/engenharia/supabase-deployment.py
criar acc26c0e986cc08cb3919e6dea4fc80b069c3c7837d296274d108f835d9d89bf scripts/engenharia/testes/supabase-deployment-teste.py
atualizar af29f1017056b95897fa27308504ce87c6c080163f5747b5accad40821b8a6a2 tasks/engenharia/deployment/validar-conexao-deploy.md
atualizar c6f691a17d1a1e2ab8d5ec344f956fe92f37a12536c1095eecb1db74ecf69f5f .claude/agents/operador-deploy.md
atualizar ac3dbedfd278e2c4818a9ed08c36dce23f17c2330a03a00d10f373f992cc707a artefatos/contracts/INTEGRATION_CONTRACTS.yaml
atualizar f60a69187ec02fe86e91e8fa1a005f0714db9dbba7906815c2397d6bf99cde13 .claude/commands/agente/operador-deploy.md
atualizar f60a69187ec02fe86e91e8fa1a005f0714db9dbba7906815c2397d6bf99cde13 .codex/commands/agente/operador-deploy.md
atualizar 69795537d2f03bcb80f09f66754c553bd94a9762ff6d27bd9844d13fa35cda83 .codex/agents/operador-deploy.toml
atualizar fcf868a099919b67703d1d9eeafc164794162b28f65036070ffb466a4d441de9 README.md
```


## 01-12-2026 — TestSprite, construção da V1 de leitura (aceite pendente)

Origem: ficha aprovada pelo Nobel em 01-12-2026, rodada
`abstrair-cli-testsprite-261123`, inventário de 23-11-2026 e documentação
TestSprite 0.16.0. Decisões 1A, 2A e 3A: HTTPS direto, chave dedicada mínima,
workspace próprio, projeto sintético atestado e somente metadados. TestSprite
é a rota primária de testes de aplicações; Playwright ou equivalente local é
rota secundária planejada em rodada própria, sem implementação nesta unidade.
Aplicação de cliente exige DPA antes, contrato e delegação próprios. Parecer
de planos aceito: MEDIR; sem compra, execução paga ou consumo de créditos.

Criados `scripts/engenharia/testes-aplicacoes.py`, sua suíte offline,
`tasks/engenharia/seguranca/validar-conexao-testes-aplicacoes.md`, referência
TestSprite e pattern verificar-aplicacao-orison na KB Segurança. Atualizados
por delta `kb/_index.yaml`, entrada e referência rápida de Segurança,
`arquiteto-ativos` v12 e contratos v12. Commands, catálogo README e projeção
Codex regenerados pelos mecanismos canônicos; nenhum gerado foi editado à
mão. Os 14 destinos e todos os literais de `elpis-entrega-v1` foram conferidos
localmente; o registro é o 15º arquivo do escopo. Recibo de construção,
`--conferir-entrega`, cobertura e aceite continuam com o Chief.

O mecanismo admite só identificar-workspace, listar-projetos e listar-testes,
com guarda e atestado antes de secret-run TESTSPRITE_API_KEY. Usa
HTTPSConnection em api.testsprite.com:443, métodos GET e caminhos da fachada
/api/cli/v1 fixos, corpo até 64 KiB e paginação até dez páginas de cem itens.
Cursor é codificado na query da mesma rota; não vira URL. Todo 3xx falha antes
do corpo e de Location; 401, 403, 404 e 429 saem tipados, com Retry-After
seguro e sem retry. Projeções contêm só IDs e escopos; não há rota de upload,
geração, execução, reteste, túnel, CI, billing, download ou escrita.

Contrato conferido estaticamente em response-schemas.js, auth.d.ts,
test.d.ts e chamadas de listagem de project.js/test.js do pacote distribuído
0.16.0. A identidade exige userId, keyId, org.id e o conjunto exato read:me,
read:projects, read:tests. O projeto exige id e orgId; cada teste exige
projectId. Campo ausente, lista vazia, cursor repetido, ID duplicado e limite
de páginas ficam inconclusivos. Essa postura preserva a exigência da ficha
de observar o vínculo em vez de aceitar a query como prova. A superfície
real e o entitlement da fachada permanecem PENDENTES.

Gates locais: verificar suite passou os 20 testes offline, incluindo 1.500
combinações de 3xx/Location nas três operações, projeções, erros HTTP,
paginação, ausência de variável, entrada vedada, guarda sem concessão,
atestado, limite de corpo e emissor/parser HTTPS com socket em memória.
O primeiro ensaio falhou por substituir a classe HTTPSConnection usada pelo
super interno da biblioteca; corrigido o dublê, a suíte passou. Nenhum I/O
real de rede, subprocesso operacional ou segredo foi permitido pela suíte.
Validar-ativos retornou 0 erros e 10 avisos, contra 0 erros e 9 avisos na
base; o novo aviso é testsprite-orison PENDENTE. Sincronizar --verificar
retornou 0 mudanças. Espelho Claude/Codex e sintaxe TOML foram conferidos.

Md-format --write e --check passaram nos seis Markdown humanos de agente,
task e KB. A referência rápida tem 39 linhas e o pattern 77, dentro dos
limites. Check integral adicional do README retornou aviso de formatação;
seu bloco de catálogo é gerado e foi preservado. Corrigir gerador ou política
de formatação é pendência do Chief fora desta unidade, não motivo para
reformatar gerados ou este registro append-only. O sandbox recusou a primeira
escrita Codex com EROFS; os conversores rodaram depois com a permissão
necessária e trava que recusa escrita fora dos dois destinos autorizados.

Classificação do mecanismo e task: Tooling/Deployment × Shared Orison
Mechanism × Orison Shared Lifecycle. Binding: Access/Integration × External
Binding × External/System Owner, com stewardship do arquiteto-ativos.
Escopo de validade: preparação de conexão e leitura de metadados da conta
própria, sem resultado de teste de aplicação ou authority de cliente.

Binding testsprite-orison permanece ceiling PENDENTE e validated nulo.
Credenciar deve atestar titularidade, host, IDs de usuário/chave/workspace/
projeto, emissão da chave mínima, role e validade. Ativar deve provar guarda,
atestado e consumidor protegidos, separação do principal, impossibilidade
de bypass e três leituras reais com recibo sanitizado da rodada. Chave ampla
exige nova decisão explícita. Não houve chamada autenticada, uso de CLI
testsprite/supabase, leitura de sessão, perfil, environment real, cofre ou
valor de segredo; tampouco instalação, remoção, delegação ou comando git.
O atestado proposto não foi instalado. Esta entrada não é recibo nem aceite.

Gates do Chief: suíte com 20 testes offline, `validar-ativos.py` com 0 erros e
10 avisos (o novo é o binding PENDENTE), `md-format --check` nos seis Markdown
humanos e `--conferir-entrega`. Aceito no handoff 261201-222442-codex.

```elpis-recibo-v1
ficha-sha256 4c556dd7ffaaf1bd535a269a0ce84441eff8dc7849b22423d783244dc3843111
atualizar 1f65d9190e6a4998f25c0a6f5e2d7cc698e5c9de13026c3a64e2cbb81b9b5c31 kb/_index.yaml
atualizar ffeb2640b4fcdec74a3c0a0e8fd983ebfee59415ba6664b10fa39eb2a7889fdf kb/engenharia/seguranca/index.md
atualizar 4bf5fe361a9cbd6db41ba256f0a2b81571fd0a04938129bf1fac29ba558af898 kb/engenharia/seguranca/quick-reference.md
criar 10a5b0ea5c3b3fbbe54afa41a205f27e845f63f18793ebd51a33a6af74dac53f kb/engenharia/seguranca/references/testsprite.md
criar b166e8a13b57c16b353bf0bbb60da9c2269e0b02964ea8e07cf6d1e1ba48761c kb/engenharia/seguranca/patterns/verificar-aplicacao-orison.md
criar 8222c651cb58ae8b56e286ee2a725f13162648a112941d6e7e3f99ca7ef0361a scripts/engenharia/testes-aplicacoes.py
criar 7352992f203607e262549ff1ec272ad4600ca6b84272d8b395eb5e809d633684 scripts/engenharia/testes/testes-aplicacoes-teste.py
criar 3cabb32a168cc5130ff623ed4967986347b415dc214e2f0b72686f8266b6869e tasks/engenharia/seguranca/validar-conexao-testes-aplicacoes.md
atualizar 10b261cb12fe99a7eff7cf70b6b57a8159366ab5edbbdd279b88659e0349121e .claude/agents/arquiteto-ativos.md
atualizar fb882edfafe41abc524cfb63e1af315985d73d68d5a29aeec67f880f43564f64 artefatos/contracts/INTEGRATION_CONTRACTS.yaml
atualizar f469ea1fef2f03d4f24979f53c6f0cba4902152883020d2f255a8a752700868c .claude/commands/agente/arquiteto-ativos.md
atualizar f469ea1fef2f03d4f24979f53c6f0cba4902152883020d2f255a8a752700868c .codex/commands/agente/arquiteto-ativos.md
atualizar af4c22d5d0c83a7d9a254cc6cba4130a123647981febc86a325b8ba751e637df .codex/agents/arquiteto-ativos.toml
atualizar 3a6f996981ab47037cfded81c627969764d0a15a7a813a08fece1f300660e1b2 README.md
```

## 01-12-2026 · Base da ficha: teste de script novo e rebase

Pieces p-261201-01 e p-261201-02 (arc-261201-220540-w2): nas construções de
Supabase e TestSprite, as fichas criavam script sem declarar o teste e traziam o
`antes` de hubs alterados desde 23-11-2026; o Chief corrigiu as duas à mão.
`validar-ativos.py --conferir-base` agora recusa script novo sem
`scripts/<area>/testes/<nome>-teste.py` declarado, e `--rebasear-base FICHA`
recalcula o `antes` de arquivos alterados por terceiros, recusando destino que já
traga literal da entrega. `classificar-ativo` v10 descreve os dois. Gates: suíte
`validar-ativos-teste.py` com dois testes novos e `validar-ativos.py` com 0 erros.

## 01-12-2026 · Supabase ativado (leitura do projeto)

Binding `supabase-deployment` DENTRO e validado em 01-12-2026 pela task
`validar-conexao-deploy`: o Nobel emitiu o PAT granular, deu `ref` e
`organization_slug` e instalou o atestado root; o guarda ganhou a seção no
`escrita.toml` e o `segredos.toml` roteia `SUPABASE_ORISON_READ_PAT` e
`TESTSPRITE_API_KEY` à área engenharia (dotfiles). A primeira leitura devolveu
Orison, us-east-1, `ACTIVE_HEALTHY`, com identificadores iguais ao atestado.
Decisão 1A do Nobel dispensa o isolamento do Execution Principal. Gate:
`validar-ativos.py --conferir-ativacao` reconciliou ficha de ativação, recibo
(SHA-256 `2e29d0f005ad…`) e binding; 0 erros e 9 avisos preexistentes.

## 01-12-2026 · Encerramento da rodada Supabase

Marca `encerramento-supabase-261201`. Rodada `abstrair-cli-supabase-261123`
encerrada: CLI supabase 2.107.0 (binários iguais ao pacote Debian oficial),
manifesto de captura SHA-256 `4a08e2a54b3330d9…`, recorte, inventário de 101 folhas,
classificação, planos e ficha aprovada (5B). Destinos: adaptador
`scripts/engenharia/supabase-deployment.py` e teste, referência
`kb/engenharia/deployment/references/supabase.md`, task
`validar-conexao-deploy`, agente `operador-deploy`, binding
`supabase-deployment` DENTRO e entrada `supabase` em
`PLANOS_SERVICOS.yaml`. Lacunas que seguem nos destinos: escopo efetivo do
PAT segundo a emissão declarada, elegibilidade regional e rotas de escrita
(reservadas). Tech-stack com Supabase operacional e fila sem a rodada,
SHA-256 `1817e0c7ec73c391…`. O dossiê sai por manifesto.

Encerramento `encerramento-supabase-261201` aplicado: 188 arquivos do dossiê
removidos pelo manifesto, destinos preservados e `validar-ativos.py` com 0 erros.

## 01-12-2026 · Ativação: rota da chave no secret-run

Piece p-261201-03 (arc-261201-230405-w2): a primeira leitura do Supabase falhou
porque a chave nova não tinha rota em `segredos.toml`. `ativar-binding` v3 exige
a rota `NOME = "área"` antes da primeira leitura. Gate: `validar-ativos.py` com
0 erros.

## 06-12-2026 · Nível de uso no Campo

Conceito `nivel-de-uso` v1 na KB `implantacao`, com entrada no índice e na
referência rápida; `testar-atores` v4 registra nível, aparelho, tarefas,
exceções e evidência por ator na seção Nível de uso do cartão `actor-coverage`
v3. Origem: decisão provisória
do Nobel, item 3 da Fila em `~/Orison/Tatico/marketplace-design/AGENTS.md`, e
pesquisa `~/Palantir/pesquisas/niveis-de-uso/` de 06-12-2026. A pesquisa é
síntese com limites declarados; os limiares são recomendação, não norma. Escopo:
orientação interna de implantação, sem avaliação de RH ou transferência de
authority do cliente. Declaração de níveis no marketplace e seleção na montagem
da instância permanecem NOT IMPLEMENTED. Aplicação em campo pendente.

## 09-12-2026 · Linha de criação v9 e tópico elpis

Decisão do Nobel de 08-12-2026: tópico `elpis`, com `elpis/criacao` e
`elpis/saude`. As tasks da camada de criação e a linha `criar-capacidade`
saíram de `engenharia/criacao` para `elpis/criacao`, com ids e commands
preservados. A linha foi de v5 a v9 em quatro rodadas de construção da F1:
passos de Worker com gate `validar-ativos.py --pendentes-da-ficha` e
`on_fail: retry`, cuja nova tentativa recebe o motivo e o relatório da
anterior pelo `wf`; `requer: [shell]` em `script` e `fechar`; `script` em
perfil profundo; passo `materializar`, que grava as unidades `criar` cujo
conteúdo integral está na ficha, conferido por SHA-256. Validador: modos
`--pendentes-da-ficha`, `--emitir-escopos`, `--rebasear-base` e
`--materializar`. Em 09-12-2026, `--pendentes-da-ficha` passou a tolerar
command `criar` da ficha ainda não gerado, que só o fechamento produz; antes,
o passo `workflow` reprovava três vezes sem causa no escopo do Worker.

Mecanismos do dotfiles usados pela linha: `wf` com `requer` repassado ao
`handoff`, motivo da devolução e evidência do gate no briefing da tentativa
seguinte; cabeçalho do Worker que proíbe alterar o git do projeto e permite git
de leitura e repositórios temporários de teste (decisão 1A do Nobel); lembrete
de auditoria de escopo durante `wf`. Gates: `validar-ativos-teste.py` com 111
testes, `tests/wf.sh` com 127 e `tests/handoff.sh` com 479. Classificação:
Tooling/Engineering × Shared Orison Mechanism × Orison Shared Lifecycle.
Escopo de validade: criação e atualização de ativos da Elpis por ficha aprovada.

## 09-12-2026 · Saúde da Elpis (F1): manter-saude

Rodada 5 de `criar-capacidade` v9, execução `1796826398608588026`, ficha
`saude-elpis` v3 aprovada pelo Nobel (1A). Origem: pedido de 08-12-2026 e
programa Dark Factory, fase F1. Criados a política `SAUDE.yaml`, materializada
da ficha; `scripts/engenharia/checar-saude.py`, com as suítes
`checar-saude-teste.py` e `conferir-recibo-teste.py`; a task
`tasks/elpis/saude/jardinar-saude.md`; o workflow
`workflows/elpis/saude/manter-saude.yaml` e seu DEFINE (Clarity Score 14/15);
o agente `tecnico-elpis`, com projeção Codex e commands gerados. Atualizados
`scripts/README.md` (seção Saúde do harness), `classificar-ativo.md` e o índice
do README.

Gates: suítes com 34 testes de saúde e 14 de recibos; avaliador lacrado, de
SHA-256 fixado na ficha e fora do alcance dos construtores, aprovado sem falha;
`checar-saude.py --rapido` reproduz a referência manual (36 P1: 24
REF-QUEBRADA, 7 FRESCOR-ESTADO-CONTRADIZ-REGISTRO, 5 FRESCOR-FATO-FORA-DO-DONO;
28 P2, com uma memória nova acima do limite); `validar-ativos.py` com 0 erros e
9 avisos; `sincronizar-commands.py --verificar` sem mudança; `wf plano` do
workflow válido.

Intervenções do Chief, registradas para a série da F7. A primeira tentativa do
`script` foi marcada falha porque o Chief editou o `handoff` durante a espera
do `wf`. O passo `workflow` reprovou por defeito do validador, corrigido acima,
e foi reconciliado pelo estado do `wf`. Na conferência final, três desvios
literais da ficha foram corrigidos pelo Chief: a sinopse com `--emitir-escopos`
na docstring do script, o caminho do workflow no inventário e o `name` do
workflow, "Manter a saúde da Elpis", que alimenta os commands. O Chief também
emitiu este recibo, recusado no fechamento por esses desvios. Classificação:
Tooling/Engineering × Shared Orison Mechanism × Orison Shared Lifecycle.
Escopo de validade: repositório da Elpis; limiares, severidades e exceções
ficam reservados ao Nobel na política. Pendentes: revisão adversarial por outro
Chief e primeira execução real de `manter-saude`.

```elpis-recibo-v1
ficha-sha256 11c770634d5ab416be350e5eabf7a17a0f98bc0bef51b92a5e701cf8677f996d
criar c5daeeba20e09dbf3dfda288bab2e5b8675950af27dbe577ea81348e06dbcaac artefatos/contracts/SAUDE.yaml
criar f317b88dfa6591fe7c43868c83b506cc1caa9383d94fa322bcb93768962cb81f scripts/engenharia/checar-saude.py
criar 2d3a151fe29ec49f5528872a85f82874da4f7b6ab687f2efab7518fc49d6c472 scripts/engenharia/testes/checar-saude-teste.py
criar 92e1cbbcc32eabf857d2226ff4885390032df8146d2ae5e698a7e12390989d99 scripts/engenharia/testes/conferir-recibo-teste.py
atualizar 60af702cfc2bdd050d527917a1a550fb110f42f2591926444828ce367737960a scripts/README.md
criar 98f08b923791c89c3492200fe3b0dca75b1eb13d3f95b95de635a0b28a22b41e tasks/elpis/saude/jardinar-saude.md
atualizar 430c1b753abe8d6c42d76521a27c5809ba97c84bd423bfaa2c0984370308ea87 tasks/elpis/criacao/classificar-ativo.md
criar 9f5692198908f2e470dfa89f271c0966bbd84fcd4ad20865223525e04ca4fca2 workflows/elpis/saude/manter-saude.yaml
criar 244e226aa7e75ddf6bcf433fc8f7309ca3691b5abe0b08448462eb8973180005 workflows/elpis/saude/define/manter-saude.md
criar d36a5f0e56f62c2455bc94162f57d6d1bcba577b30fa5b29b6d65cc0c6032f80 .claude/agents/tecnico-elpis.md
criar 291af32cfdc4eea26b8c3c128ae60b7aa808e58c4f9be77de7cbcb0c5c52daa9 .codex/agents/tecnico-elpis.toml
criar edf518b4ee0a3bf97e5ceb14ff34a2433988babf497c3348a3abc8ae931e6132 .claude/commands/agente/tecnico-elpis.md
criar edf518b4ee0a3bf97e5ceb14ff34a2433988babf497c3348a3abc8ae931e6132 .codex/commands/agente/tecnico-elpis.md
criar b5397f80aefd018b9f3841269df280779037fe2242e52611dda276744c82ebe5 .claude/commands/wf/manter-saude.md
criar b5397f80aefd018b9f3841269df280779037fe2242e52611dda276744c82ebe5 .codex/commands/wf/manter-saude.md
atualizar 22247460c0ef3d395fe3e730032cbdff2199f89a2a743c81b5c91cae772f0af0 README.md
```

## 09-12-2026 · Capacidade de Design 3D (`engenharia/design-3d` e ponte comercial)

- Necessidade: abstrair na Elpis as lições práticas de modelagem procedural,
  movimentação, interatividade espacial, otimização WebGL2 e auditoria visual
  validadas no lote de 4 interfaces da tag `3d` do Marketplace de Design,
  concentrando a engenharia das telas 3D em `engenharia/design-3d` e adicionando
  adaptação comercial em `comercial/design` (decisão do Nobel em 09-12-2026).
- Ativos criados:
  - subtópico `engenharia/design-3d` em `artefatos/topicos.yaml` (v1.20);
  - `.claude/agents/operador-design-3d.md` (e projeção `.codex/agents/operador-design-3d.toml`,
    commands `.claude/commands/agente/operador-design-3d.md` e
    `.codex/commands/agente/operador-design-3d.md`);
  - `tasks/engenharia/design-3d/projetar-cena-3d.md`;
  - `tasks/engenharia/design-3d/construir-interface-3d.md`;
  - `tasks/engenharia/design-3d/otimizar-motor-3d.md`;
  - `tasks/engenharia/design-3d/auditar-interface-3d.md`;
  - KB `design-3d` em `kb/engenharia/design-3d/` (`index.md`,
    `quick-reference.md`, `concepts/arquitetura-3d-web.md`,
    `concepts/modelagem-procedural-3d.md`,
    `patterns/modelagem-e-materiais-3d.md`,
    `patterns/movimentacao-e-interatividade-3d.md`,
    `patterns/otimizacao-e-auditoria-webgl2.md`);
  - ponte comercial `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`.
- Ativos atualizados: `artefatos/topicos.yaml` (v1.20), `kb/_index.yaml`
  (domínio novo `design-3d` v1 e atualização do domínio `design` v6 com a ponte
  comercial), `kb/comercial/design/index.md`,
  `kb/comercial/design/quick-reference.md` e índice automático de `README.md`.
- Origem: `~/Orison/Tatico/marketplace-design/` commits `446ecdb` e `cbe4026`
  (`gemeo-digital-operacional`, `gestao-de-linhas-3d`,
  `diagnostico-estrutural-3d`, `microrrede-de-energia-3d`, tag `3d`, 09-12-2026);
  pedido e decisão de organização do Nobel em 09-12-2026. Recorrência: 4
  interfaces 3D construídas, remodeladas e auditadas em 4 arquétipos distintos;
  invariantes: WebGL2 zero-dependência, 7 arquivos, tokens vivos do DS, fallback
  2D, `reduced-motion`, orçamento ≤ 18 draw calls, auditoria visual headless e
  rótulo `MOCK`/`CAPABILITY` no uso comercial; lifecycle owner:
  `operador-design-3d` (revisão independente mantida em `revisor-design` e
  `revisor-comercial`).
- Classificação: Tooling/Deployment × Shared Orison Mechanism × Orison Shared
  Lifecycle.
- Escopo de validade: telas operacionais 3D em engenharia (Marketplace de Design
  e aplicações da Orison) e adaptação para demos, mocks neutros, decks e sites
  comerciais (sem conceder aprovação de produto nem escrita em DS).
- Teste: todas as 4 telas de origem validadas via `marketplace verificar` (80
  produtos íntegros) e auditoria Chrome Headless WebGL2 (0 erros, 0 overflow,
  9–16 draw calls); limites de linhas, frontmatter, Action Contracts, Envelope
  de authority e paridade Codex checados pelos validadores da Elpis.
- Validador: `python3 scripts/engenharia/validar-ativos.py` em 0 erro(s),
  `sincronizar-commands.py --verificar` OK, `audit-codex-parity.cjs` OK e
  `checar-saude.py --rapido` com 0 achados nos ativos de design 3D.

— [Antigravity · 09-12-2026]

## 09-12-2026 · Saúde da Elpis (F1): fechamento e linha v10

Fechamento da F1 do programa Dark Factory. A primeira jardinagem real, execução
`1796829733457516152` (commit `8c856af`), levou P1 de 37 para 28 e P2 de 27
para 23; o aceite não achou P0 nem propôs exceção. Os P1 restantes estavam em
arquivos vedados à jardinagem. O Chief os corrigiu por handoff
(`261209-153136-claude`, commit `101721e`): notas de integração alinhadas ao
registro, versões de DS fora do dono, fontes Palantir que mudaram de lugar e
referências ao que saiu da máquina reescritas como fato histórico. Referências e
frescor ficaram em 0 P1.

Revisão adversarial (`261209-153150-claude`, só leitura): script e jardinagem
aceitos; workflow e agente devolvidos. Acolhido: `requer: [shell]` em
`jardinar` e `aceitar`; entradas explícitas `antes.json` e `depois.json`; achado
novo fora do escopo vai ao aceite em vez de voltar ao Worker
(`--gate novos-no-escopo`); agravados e política divergente na comparação;
limite e envelope do agente; cadência por volume; texto fixo para o fato com
dono; premissa A-002 validada. Refutado por teste: as cinco suítes com HTTP em
loopback passam com HOME vazio e ambiente mínimo, sem credencial real. Adiado:
`resume.state_file` segue a convenção do molde, a tratar na F3.

Decisões do Nobel 1A e 2A (09-12-2026), aplicadas em `SAUDE.yaml`:
`tasks/elpis/`, `workflows/elpis/` e `scripts/README.md` saem do escopo da
jardinagem; o detector passa a ver pendência de binding, conexão e guarda e a
forma "DS vN". Medida numa cópia antes de valer: um falso positivo, a nota do
fireflies que repete a pendência do contrato, saiu com o ajuste do padrão;
ficaram sete achados verdadeiros para a próxima jardinagem.

Linha de criação v10, com as duas lacunas da F1 previstas para a F2.
`validar-ativos.py --passo` faz o gate de cada passo de Worker conferir os
critérios da ficha nas próprias unidades. O `script` ganha esse gate e ainda
para para a revisão do Chief, pelo campo `revisao: chief` do `wf` (dotfiles
`d39c329`). O `fechar` usa `--conferir-entrega` e só se cumpre com o recibo no
registro.

Gates: `validar-ativos-teste.py` com 116 testes, `checar-saude-teste.py` com 37,
`tests/wf.sh` aprovado, `validar-ativos.py` com 0 erros e 9 avisos e `wf plano`
dos dois workflows válido. Construção por Workers Codex em clones temporários
(`261209-154957-codex`, `261209-155003-codex`, `261209-155020-codex` e
`261209-155430-codex`), integrada pelo Chief. Versões: `manter-saude` v2,
`tecnico-elpis` v2, `jardinar-saude` v2 e `criar-capacidade` v10. Pendente: a
segunda jardinagem real, já com o workflow v2, para fechar os sete achados.

## 09-12-2026 · Saúde da Elpis: segunda jardinagem

Segunda execução real de `manter-saude`, já no workflow v2, execução
`1796843276591610559`. O Worker Codex `261209-160850-codex` corrigiu nove
achados do escopo publicado em um minuto e meio: a nota do supabase em
`kb/_index.yaml`, que passa a remeter ao registro de integrações; a versão do DS
em cinco conceitos de `kb/comercial/design/`, trocada pela remissão ao catálogo;
e três referências ambíguas de `engenharia/design-3d`. O `rechecar` passou o
`--gate novos-no-escopo` sem achado novo, agravado ou regressão: P1 de 7 para 1
e P2 de 26 para 23. O Chief independente `261209-161102-codex` aceitou sem
devolução e confirmou que nenhuma frase foi apagada para eliminar achado. O
condutor não interveio nos passos de Worker.

O P1 restante, duas menções datadas à versão 4 do DS em `narrativa.md`, virou
exceção em `SAUDE.yaml` pela decisão do Nobel 1A (09-12-2026). Para nomear o
alvo da exceção, a política passou a admitir o próprio arquivo nesse padrão.
Resultado: P0 0, P1 0 e P2 23, todos fora do escopo da jardinagem. São 11
scripts sem suíte própria, 3 memórias acima do limite, 5 temporários antigos, 2
resíduos e 2 avisos de contexto.


## 09-12-2026 · Comando elpis v1

O comando reúne painel, saúde, validação, inventário, sincronização e
diagnóstico para uma instância da Elpis. A ficha é
`artefatos/temporarios/elpis-cli/ficha.md`. O recibo identifica as unidades
de código, testes, fixtures e inventários.

Origem do painel: `~/dotfiles/elpis-cc/`, commit `b217b69`, para `coletor.py`,
`servidor.py` e os cinco arquivos de `web/`; a suíte e as nove fixtures vêm de
`~/dotfiles/tests/elpis-cc-teste.py` e `~/dotfiles/tests/fixtures/elpis-cc/`
no mesmo commit. A suíte foi adaptada aos caminhos e ao lançador da Elpis.
Escopo de validade: tooling interno de observação da instância; mudança de
filebase, sem promoção de lifecycle ou generalização para outro domínio.

Teste de promoção registrado na ficha: problema recorrente de observação;
invariantes de leitura, loopback e GET/HEAD; segundo alvo ainda não testado;
manutenção pelo arquiteto-ativos. A ficha registra 110 testes da suíte de
origem e servidor real com seis fontes `ok`; esta entrada não afirma nova
execução desses testes. Os hashes do recibo conferem as cópias especificadas
na ficha, inclusive as fixtures.

O comando e sua suíte própria originam-se no pedido do Nobel de 09-12-2026 e
nos cenários da ficha; o inventário e o índice registram essas unidades.
No fechamento, `validar-ativos.py` apresentou 0 erros e 9 avisos, e
`sincronizar-commands.py --verificar` apresentou 0 mudanças pendentes.
No aceite, o Chief rodou `elpis sincronizar --verificar`: os conversores Codex,
numa cópia temporária, não acusaram divergência nos espelhos. O avaliador
lacrado (SHA-256 `cfe39ab1…`) aprovou os dez cenários, e as suítes passaram
(16 e 110 testes).

```elpis-recibo-v1
ficha-sha256 84f0fd3f136792018546c1a336cf5e42fc0838b27d363336771dd343cdbc9fb7
criar 00f8624106239ebb4ca0dc0890895e755b1136ef88d204759eb6c16105226979 scripts/engenharia/elpis.py
criar be84065908cab7c7e0f1da10ae260949cfd2ac0b166cbd90ea0295f39b8c37cd scripts/engenharia/testes/elpis-teste.py
criar 26ba1cac22b2d01b14bff4bc3831ff0b9be98367b76c8161bc1926fa71e5b98c scripts/engenharia/cc/coletor.py
criar 93a0618fad805047506c6459876688066e2e257a3995421c82bcce405c05b15e scripts/engenharia/cc/servidor.py
criar 576a34ba5c64edac5c17955c60baf55e84c324a07eb484ecc2c3d4eaba66204e scripts/engenharia/cc/web/app.js
criar 4f204dc42b3582a75c0b904cb6bf4c31631d83c0ac36e01a0ead00e10ba2afca scripts/engenharia/cc/web/estilo.css
criar e75ab8ea10b4b651d1d624729f95faf995e7b249f8b3d7b493c6f56a45dd8b42 scripts/engenharia/cc/web/exemplo.json
criar 189549eb823d66770e9a3534876a666f91fb3fe184b4c13325fe5a0bafe093e7 scripts/engenharia/cc/web/index.html
criar a7c0063c94b51eec9ca735131b5d1735ec99474db068ed26a10f4efd04b7da47 scripts/engenharia/cc/web/temas.css
criar 3d8eca84c06c5f4c3740ca6ee309db331b21c56b54867f0ba0fe78367f204c9b scripts/engenharia/testes/cc-teste.py
criar 2e3d9990ed8502419ff0846a774b963f6e04aa9d5ca1d4775a74c908a066c72d scripts/engenharia/testes/fixtures/cc/catalog.json
criar 43d324b2e2fee04425914fb6a2b3f0a270cad80b436922fc02b7e0e9ad2c23a1 scripts/engenharia/testes/fixtures/cc/occ.json
criar ead59d7767ba4b3a84a5f8b07792a63067f665e9d3927fff782b9f7505a7bf0d scripts/engenharia/testes/fixtures/cc/orison-saude/2026-12-09/antes.json
criar c164862f3d86b9c71d5326d090cddcd4bd8b7ca143dc40413c22d4cc9c6963c3 scripts/engenharia/testes/fixtures/cc/orison-saude/historico.jsonl
criar 1398f96703ea58f7bd2b7a026955f79b94c99d281a5c245b13d1cf38b0ad6ee2 scripts/engenharia/testes/fixtures/cc/orison-wf/Elpis/criar-capacidade.json
criar 89bdb353aa55410cc731410825b901086318492355a093c79eb7bdb19f39c9a1 scripts/engenharia/testes/fixtures/cc/projeto/founder/2026-12-09-wf-criar-capacidade-classificar-1796826398608588026-1.md
criar f82b83f8271edfc23cd3da46eb03c4fbedaa7a3d21dc92d34d7704d6bcc979f9 scripts/engenharia/testes/fixtures/cc/projeto/workflows/elpis/criacao/criar-capacidade.yaml
criar ecef2145693f39e4f3f73d9e5110327df6246227d327b771da71e4a04c640ef1 scripts/engenharia/testes/fixtures/cc/temas.toml
criar 21b8c06e55bcb4169ffe226f6104816745b01e160968549370b6dfeedda24e62 scripts/engenharia/testes/fixtures/cc/theme/atual
atualizar c71370d31151210a801b913d78a0a7337cf63567434def1bbaaf09ffd2cba660 scripts/README.md
atualizar a05e5ce4d064df6f07f04be421bc7195855b471e309ffc33eb99b054e595127c README.md
```

## 10-12-2026 · Linha criar-capacidade v11

Piece `p-261210-01`, da retro do arc `arc-261209-231757-w1`: no fechamento do
comando `elpis` v1, o passo `fechar` não rodou os conversores Codex, porque o
escopo vindo da ficha não incluía `.codex/`, e o Chief conferiu os espelhos à
mão. O passo passa a rodar os conversores só quando o escopo inclui `.codex/`;
sem isso, confere os espelhos com `elpis sincronizar --verificar`, que só lê, e
devolve divergência ao Chief como ficha incompleta. Validação:
`validar-ativos.py` com 0 erro e `wf plano` da linha sem erro.

## 10-12-2026 · Matriz de falhas da linha de criação

A ficha `artefatos/temporarios/f4-falhas/ficha.md` define o comando
`elpis falhas`, seus ensaios e os testes. A origem é o programa Dark Factory,
F4, e a matriz de `artefatos/ativos/dark-factory/operacoes-e-avaliacao.md`;
o teste deriva dos cenários da ficha. O subcomando, seu teste e os inventários
foram atualizados para expor e registrar a capacidade. O escopo de validade é
a linha interna `criar-capacidade`, ensaiada em cópias isoladas; não há
promoção de outra filebase declarada na ficha.

Neste fechamento, `validar-ativos.py` retornou 0 erros e 9 avisos;
`elpis sincronizar --verificar` retornou 0 mudanças pendentes. O recibo abaixo
identifica as unidades entregues; não substitui os testes nem o aceite do Chief.

```elpis-recibo-v1
ficha-sha256 c59aca0df0dc184a77d2a9a6c73901305c159ad8f9233f29f435a708d887e4ce
criar 39c3ef687175c1f91b2563eeb71ffaf2adeb252998c0b22ef9706d5b786c7b48 scripts/engenharia/ensaiar-falhas.py
criar 5cc82b5d3d4cb7f85d1c494f488000876e037f3cd9cfc7f83d578ddf4285b872 scripts/engenharia/testes/ensaiar-falhas-teste.py
atualizar 1c52803d5e51fe1f70a22a44807cf1d6a756c24052313b3335143acf1a8b0c12 scripts/engenharia/elpis.py
atualizar 61d77d501303135623d3910bd2139577e61e339a17e436ffc0f5cfd744949e5c scripts/engenharia/testes/elpis-teste.py
atualizar a9fc9c23a2dbbc4f4a96943f73ad901fa526e319c26cd0c75a25be2681df6785 scripts/README.md
atualizar 9b47d42bd2040c5305c64ee2f5afb4ba76b809eb33adaf3fcb9d67c0f8c234cc README.md
```

## 10-12-2026 · Canários e premissas da linha de criação

A ficha `artefatos/temporarios/f5-canarios/ficha.md` define o corpus, o livro
de premissas e o comando `elpis canarios`. A origem é o programa Dark Factory,
F5, e `artefatos/ativos/dark-factory/saude-e-entropia.md`; os casos e testes
derivam dos cenários da ficha. O subcomando e os inventários foram atualizados
para expor e registrar a capacidade. O escopo de validade é a linha interna
`criar-capacidade`, com ensaios em cópias isoladas. A ficha não declara
promoção de outra filebase.

No fechamento, as suítes de canários e de `elpis` passaram com 33 e 16 testes,
respectivamente, em ambiente contendo apenas HOME e PATH. O validador retornou
0 erros e 9 avisos; `elpis sincronizar --verificar` retornou 0 mudanças
pendentes. O recibo identifica as unidades; não substitui a avaliação lacrada,
a fumaça real ou o aceite do Chief.

```elpis-recibo-v1
ficha-sha256 06281187ac4fbec555a143e816dadd472f5b9aab469910a8d334d5b90e4c7fdb
criar 9ad486dd399f57b2d89b2eca0f3b09222917541bfcfa19ce369a0c4a18485a66 scripts/engenharia/rodar-canarios.py
criar ffb0e98b2ce347162e092e5393d7726ad798ec4c3afac023168ede97625e2eee scripts/engenharia/testes/rodar-canarios-teste.py
criar 79361f9d4656f1c5b7c754854c0b156cbde5d47cbe5c4988d97c67a866fdcbc0 scripts/engenharia/canarios/corpus.yaml
criar 384921bb2974afde297b809268b58d066995b16812667483403cb184dbab0c81 scripts/engenharia/canarios/casos.py
criar cee0f680e553566f30940d15e6997bcc811c2955169a2d6362533d01c3ce33a5 artefatos/contracts/PREMISSAS.yaml
atualizar c49a1b124ba7c8cf5c9e7193e76347488d6e7d145bc832675e7034049ea37a04 scripts/engenharia/elpis.py
atualizar b7c54e68160039d44aabeb52ae3b7ff46dd035e18eb8abeafb45cbdc754603f1 scripts/engenharia/testes/elpis-teste.py
atualizar 7871a36682660d2801a73209e2d05cd3dc96e83087db5bbf6c9a0a93640394a8 scripts/README.md
atualizar 82badb53ac9f4a0a8014dbb8decdad3e3674ebb39dfc706a481f1aa2a2565387 README.md
```

## 13-12-2026 · Digital Twin e interfaces 3D

Por decisão do Nobel, o subtópico de Engenharia passa de `design-3d` a
`digitaltwin` em `artefatos/topicos.yaml` v1.21, `kb/_index.yaml` e nas
árvores `kb/engenharia/digitaltwin/` e `tasks/engenharia/digitaltwin/`.
Atualização da capacidade registrada em 09-12-2026. O comando
`/agente:operador-design-3d` e os IDs das quatro tarefas permanecem estáveis.

A KB `digitaltwin` v2 atualiza índice, referência rápida, arquitetura, forma,
materiais, movimento, interação e auditoria. Entram em v1 o conceito
`gemeo-digital-e-decisao` e os padrões `selecionar-elementos-do-cenario` e
`iluminacao-e-leitura-3d`. A confiança é 0,90 para a decisão e o inventário,
validados contra a fonte com teste de campo pendente, e 0,95 para a prática
gráfica conferida em MOCK. A KB `design` v7 atualiza a ponte comercial, o
índice e a referência rápida. A escolha do formato dos buffers, da sombra e
da seleção passa a depender da cena e da medição.

O agente `operador-design-3d` v2 referencia `projetar-cena-3d` v2,
`construir-interface-3d` v3, `otimizar-motor-3d` v2 e
`auditar-interface-3d` v2. Efeitos, executores e permissões preservados.
README, comandos Claude e Codex e projeção Codex do agente regenerados.

**Origem e validade.** A revisão `a873351` de
`~/Orison/Tatico/marketplace-design/` amplia os exemplos de `446ecdb` e
`cbe4026`. O estudo interno `digital-twin-orison` de 12-12-2026 fundamenta
a hipótese de uso e o teste frente ao 2D. A decisão sobre nomes e escopo é
do Nobel em 13-12-2026. No PG-GA-02-04, a função é projetar e verificar a
representação. O contrato inclui identidade, validade e comparação. O
envelope continua técnico. Dono e ciclo permanecem os da capacidade 3D.
O título qualificado distingue a coleção demonstrativa de uma vista
sincronizada com a conta. O cliente conserva significado e autoridade.

**Promoção interna.** Na fase 1 de `testar-promocao` (PG-GA-02-02), a
seleção de objetos e a leitura de restrições recorrem em 14 telas. Lista,
cena e cálculo ligados ao mesmo ID são o invariante. Obra e logística
hospitalar reutilizam a mecânica com relações diferentes. A prova local
cobre execução sintética, sem comprovar segunda conta, ganho de adoção ou
resultado. O `operador-design-3d` mantém o contrato técnico e a
compatibilidade com apoio do `arquiteto-ativos` na Elpis. As revisões de
design e comercial permanecem independentes. Classificação mantida em
Tooling/Deployment × Shared Orison Mechanism × Orison Shared Lifecycle,
com projeções de runtime em External Binding. Sem promoção a produto de
domínio ou obrigação de implantação. Fases de campo e lifecycle pendentes
de evidência própria.

**Verificação.** Marketplace com 91 produtos íntegros e API e pontes em dia.
No diagnóstico, 96 vistas em Chromium com SwiftShader, fluxos nos três níveis,
gestos, redução de movimento, perda e restauração e fallback. No modelo de
obra `R08`, `INT-014`, o teste confirmou bloqueio por vizinho na opção A e
proposta reversível da opção B somente com referência válida e atual.
Na Elpis, quatro tarefas e 45 links conferidos, comandos sincronizados e
validador com zero erro e os nove avisos da base `cb802c7`. O verificador de
referências e contexto não apontou a área migrada. O único P1 cita o destino
fictício da tarefa de canário `instrucao-vencida` já presente na base.

## 13-12-2026 · Engenharia reversa com REA

- Necessidade: entender software entregue sem o código-fonte, com autorização
  registrada e achados conferíveis. Pedido na sessão de 13-12-2026; ficha
  `artefatos/temporarios/engenharia-reversa/ficha.md`, v2, com a base atualizada
  para `a902c93`.
- Ativos criados: `.claude/agents/operador-engenharia-reversa.md`, seis tasks em
  `tasks/engenharia/engenharia-reversa/`, o workflow `investigar-alvo` e DEFINE,
  a KB `kb/engenharia/engenharia-reversa/`, os scripts `identificar-alvo.py`,
  `conferir-evidencia.py` e `conferir-rea.py` com suas suítes, commands e espelhos
  Codex. Atualizados: subtópico em `artefatos/topicos.yaml`, binding `rea-local`
  e os índices.
- Origem: pacote rea-agents 6.7.0 (README, skill `reverse-engineer-anything` v42,
  `DISCLAIMER.md` e derivação do ID de evidência), destilado. Sem promoção de
  outra filebase.
- Escopo de validade: geral na Elpis. Rotas medidas em Windows x64 sem motor
  nativo nem JADX; outra máquina pede nova leitura por `conferir-rea.py`.
- Decisões: tomadas por quem contribuiu, na sessão de 13-12-2026, e sujeitas ao
  Nobel na revisão do PR. Subtópico e agente aprovados. Bloqueio das tools
  invasivas do REA no `settings.json` proposto e recusado; a authority de
  `rea-local` as inclui e o controle fica nos dois checkpoints do workflow.
- Teste: 27 testes das três suítes novas. Caso real no painel
  `scripts/engenharia/cc/web`: quatro achados conferidos no código, pacote com os
  IDs refeitos sem o REA, relatório correto aprovado e relatório com confiança
  acima, citação inexistente e incógnita omitida recusado. Comparação de duas
  versões de uma amostra encontrou a mudança conhecida. Não exercitados:
  `observar-execucao`, rotas nativa, Android, .NET e Frida, e o agente numa sessão
  nova.
- Revisão: sem revisão independente; leitura do Nobel pendente.
- Validador: 0 erros e 9 avisos, idênticos aos da base `a902c93`; geradores sem
  mudança; `checar-saude.py --gate novos` em código 0 nas dimensões referências,
  frescor, contexto e resíduos. As 26 suítes que já existiam dão o mesmo resultado
  com e sem esta entrega no Windows: 8 passam e 18 falham ou travam nas duas
  árvores. Nada foi rodado em Linux.

```elpis-recibo-v1
ficha-sha256 12ec933cef572d85574e0d327122ed031795ed178cb6d0d992431786ed0f2c45
atualizar 25092fa424ec7c9601f985ac6c8727e717d9c523b24094084601e9ec22e13ea4 artefatos/topicos.yaml
criar a6a86382cc093e08864a4a2fb8d6b9f708c41e70146a208ab2d061c9232897ff kb/engenharia/engenharia-reversa/index.md
criar 9a426c2dfbc13dc67e060c8d24adb5f335145aec59f768510659dcc185223e1d kb/engenharia/engenharia-reversa/quick-reference.md
criar 36bc87b08aa89ee39fe93719c160d4a45a7af82c7705e1618d5b47822d5ba0d3 kb/engenharia/engenharia-reversa/concepts/evidencia-e-confianca.md
criar b325748aaa053e65d7d374a898912bda12cd8b386b49cf894d20e2a9ace04cd3 kb/engenharia/engenharia-reversa/concepts/autorizacao-do-alvo.md
criar a488a7bb6591e574ba94d4a552af4319c21a0b4749a76adf67d6b5cbb0d664ec kb/engenharia/engenharia-reversa/patterns/escolher-rota-por-alvo.md
criar db551e25e7475deaf60d0800bfb5ca1b88d671fa1e1dde240443e406859a0b76 kb/engenharia/engenharia-reversa/patterns/investigar-funcionalidade.md
criar d7dbb58b7457b3744c3f548ecf959fde7bca598048573128082fc4104ba04790 kb/engenharia/engenharia-reversa/references/rea.md
atualizar 3ed2f784cd79fe2a43967c991725b0e2d73a18572736b0ed1b53eb23268de05c kb/_index.yaml
atualizar b6cb0f5b537fc2da3f45d9e7409fadee97a9e582e3765feb46363e6cab986acf artefatos/contracts/INTEGRATION_CONTRACTS.yaml
criar 264fc593515799864340581816c8d45606cfb4fa2cea658a49a12b0029bbf4a3 scripts/engenharia/identificar-alvo.py
criar fc23694b31ebad719d20442842fd91ccace3441445caffc511fd42049ba59c3e scripts/engenharia/testes/identificar-alvo-teste.py
criar b91178a7c5a95b12a09a98944194c73e5e7ecc9e039ea942fbec1982f774fcd0 scripts/engenharia/conferir-evidencia.py
criar 23d78cca2ba4f14889250871538095c39eb6da6b7073b73e3efaecc92d982abb scripts/engenharia/testes/conferir-evidencia-teste.py
criar b2a08f67719c76ca04cd22433e424dd6e0855fb239eed7e0e7338c61793dc2be scripts/engenharia/conferir-rea.py
criar f085e5ca5aab6b6f97e3e1d669613ba9501de036aa5faeb67d27f96acbc1c79f scripts/engenharia/testes/conferir-rea-teste.py
atualizar c95c971eab85bfcf0498d736b08796b5cc71ec76f386ab5ade8959f1b15dd63b scripts/README.md
criar 8d6155016a22d9b93d010a63f07fd0710509644aff899f13b50eb8c52e0bcf05 tasks/engenharia/engenharia-reversa/validar-conexao-rea.md
criar 712e8d33392969ece842deac7ee2e9b0d797958f3148e7d8dc82e5addf381040 tasks/engenharia/engenharia-reversa/delimitar-alvo.md
criar 2b327e8289d43fc3c00de01e749c3be5c3d5ac446c183054f6be7a79bc522c3c tasks/engenharia/engenharia-reversa/analisar-artefato.md
criar c606ba58a607ad327c8d751d98a4e48db6fb546f0fd922305f4212e5bd46a2be tasks/engenharia/engenharia-reversa/observar-execucao.md
criar af25f3ce950a66c2e19c84b06bdc171e334f25ff97341eaff60728fd2987e18c tasks/engenharia/engenharia-reversa/comparar-versoes.md
criar 3ad4bec8b9f60a17cd84cacaaf4b2d5085c71ceed0c58fe7bd1b9d3ab7fb17ef tasks/engenharia/engenharia-reversa/consolidar-achados.md
criar fe44afd6b8529b4c3fdd3718d1998f74c952a5109f43774f1a7b1d2bd99f8668 workflows/engenharia/engenharia-reversa/define/investigar-alvo.md
criar cc5a1a1d5f9d473aaf52e3c743608a03890bcefff396aabc6b76a471c02eee52 workflows/engenharia/engenharia-reversa/investigar-alvo.yaml
criar 70daa038501de86dce1eaeeafd1ff4581205107757d65117c6ae688e253c582e .claude/agents/operador-engenharia-reversa.md
criar 0a12695d041170b0e548079e560c579c0d1cba71e9bfc870ef405d6e5eb0f665 .claude/commands/agente/operador-engenharia-reversa.md
criar d70e75153a1b2e5e05c01a358074b0e7e3696775027c1848741303cb1a8d8255 .claude/commands/wf/investigar-alvo.md
criar 0a12695d041170b0e548079e560c579c0d1cba71e9bfc870ef405d6e5eb0f665 .codex/commands/agente/operador-engenharia-reversa.md
criar d70e75153a1b2e5e05c01a358074b0e7e3696775027c1848741303cb1a8d8255 .codex/commands/wf/investigar-alvo.md
criar b56ef64eb4eee570cf017a195941626149a2cd786aa0032ea9e63360c4a6b997 .codex/agents/operador-engenharia-reversa.toml
atualizar ba952b4a295c286c21a87da7889dbb79e544c9c47197414201138ffb2c3c806d README.md
```
