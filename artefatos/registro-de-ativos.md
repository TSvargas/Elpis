# Registro de ativos

Uma entrada por capacidade criada, atualizada ou depreciada. Entrada nova no
fim; correção vira nota na própria entrada. O estado atual de cada ativo está no
próprio arquivo e em `python3 scripts/validar-ativos.py --listar`.

```text
## DD-MM-AAAA · {capacidade}
- Necessidade:
- Ativos: criados, atualizados, depreciados (paths)
- Origem: fonte de cada unidade promovida (caminho e data ou revisão)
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
  workflow (estado em `workflows/.estado/`, gate e `on_fail` obrigatórios),
  KB (linha Fonte, datas DD-MM-AAAA), DEFINE e command;
  `WORKFLOW_CONTRACTS.yaml` (sem fallback para o AIOX, contrato de estado);
  conversor `.codex/tools/convert-claude-agents.cjs` (descrição em `>-`).
- Origem: `~/Bluesmart/artefatos/diretriz-de-criacao.md`, `tasks/criar-*.md`,
  `tasks/classificar-ativo.md`, `workflows/criar-capacidade.yaml`,
  `.claude/agents/arquiteto-de-ativos.md` e `scripts/` (versões de 18-10-2026
  e 19-10-2026). Retirados: Meta Ads, espelho Trello, `.venv` e commands para
  todo ativo.
- Escopo de validade: geral (camada de criação da Elpis).
- Teste: na Bluesmart, bootstrap de 5 agentes, 37 tasks e 5 workflows com o
  validador em 0 erro (18-10-2026 e 19-10-2026). Na Elpis, casos sintéticos de
  `scripts/testes/` (ver Validador).
- Revisão: Codex, parecer independente (despacho `261019-190531-codex`).
  Acolhido: validação do conjunto no fechamento, gates e `agents`
  obrigatórios, leitura de `pending_domains` com `domains: {}`, contrato de
  integração, scripts com efeito externo, proveniência por unidade, Trello fora
  do núcleo, estado fora de `.aiox/`, correção do conversor Codex. Decisão do
  Claude, contestável: command sempre para agente e workflow; task só com
  `command: true`.
- Fechamento: commands `/agente:arquiteto-de-ativos` e `/wf:criar-capacidade`
  gerados e reconhecidos pelo Claude Code; projeção Codex do agente
  (descrição completa) e superfícies de paridade geradas pelos conversores de
  `.codex/tools/`; regra acrescentada na integração: o dono de cada task e o
  condutor de cada workflow listam o ativo nas próprias `dependencies`.
- Validador: `python3 scripts/validar-ativos.py` com 0 erro e 0 aviso (1
  agente, 6 tasks, 1 workflow); `scripts/testes/validar-ativos-teste.py` com 35
  testes aprovados; `audit-codex-parity.cjs` OK.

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
- Ativos atualizados: inventário e validador (um nível de tópico registrado,
  id único na Elpis recusado antes de gerar commands, DEFINE no mesmo tópico e
  id, KB em `kb/{topico}/{dominio}/`, script fora de tópico recusado);
  `arquiteto-de-ativos` e `classificar-ativo` (escolha do tópico); diretriz,
  `AGENTS.md`, `ARCHITECTURE.md`, READMEs, moldes e `kb/_index.yaml` (campo
  `canon`); commands e projeções Codex regenerados; 7 shims legados de
  `.codex/prompts/` com paths antigos removidos.
- Origem: decisão do Nobel de 19-10-2026; divisão tirada do loop mestre do
  Gate A (`~/Palantir/conversao/closure-check.md`, MAP-GA-CC-A).
- Escopo de validade: geral (estrutura da Elpis).
- Teste: inventário idêntico antes e depois da migração (1 agente, 6 tasks, 1
  workflow, 8 commands, mesmos ids e commands).
- Revisão: Codex, revisão adversarial da proposta (despacho
  `261019-232614-codex`) e execução dos scripts (despacho
  `261019-234748-codex`). Acolhido: critérios de migração, estado de workflows
  sem tópico, commands flat justificados só pela estabilidade diante da troca
  de tópico.
- Validador: `python3 scripts/engenharia/validar-ativos.py` com 0 erro e 0
  aviso; `scripts/engenharia/testes/validar-ativos-teste.py` com 56 testes
  aprovados; `audit-codex-parity.cjs` OK.
— [Claude Code · 19-10-2026]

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
  `~/Palantir/fontes/gate-a/gate-a-2026-10-01-fechado.md`; vocabulário do
  Léxico capturado em `~/Palantir/fontes/lexico/` (19-10-2026).
- Escopo de validade: geral (constituição da Orison). Canon no OrisonOS
  pendente.
- Teste: cobertura dos 31 IDs e 9 handoffs por grep (cada destino existe e
  cita o ID). As três tasks executadas pelo Codex em casos reais da própria
  Elpis: Simplicity Gate sobre `topicos.yaml` → ADIAR (sem problema pagador,
  mínimo e owner documentados; corrigido no arquivo); Completeness Check sobre
  a estrutura por tópico → incompleto (manutenção, custo, uso e feedback ainda
  sem evidência); Structural Claim Gate sobre "tópico não é departamento" →
  não apta como afirmação de funcionamento (norma do Nobel; falta execução e
  resultado). As sete ambiguidades achadas viraram regra nas tasks (benefício
  esperado, precedência do veredito, escopo desenho × operação, norma ×
  afirmação empírica, evidência incompleta, autoverificação).
- Revisão: Codex, mapa independente e revisão adversarial da proposta
  (`261019-232614-codex`) e revisão de fidelidade (`261020-000500-codex`,
  redespacho do `261020-000029-codex`, interrompido). Acolhido tudo; detalhe
  no mapa da unidade.
- Validador: `python3 scripts/engenharia/validar-ativos.py` com 0 erro e 0
  aviso (2 agentes, 9 tasks, 1 workflow, 1 KB); 56 testes aprovados;
  `audit-codex-parity.cjs` OK.
— [Claude Code · 20-10-2026]

## 20-10-2026 · Índice de ativos, greeting dos agentes e cobertura da conversão

- Necessidade: seguir o padrão da Bluesmart (ativos listados para o Nobel e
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
- Origem: `~/Bluesmart/scripts/sincronizar-commands.py` (funções `indice`,
  `linha`, `titulo`, `atualizar_readme`) e `~/Bluesmart/README.md`, versão de
  19-10-2026; o script de cobertura reproduz a conferência manual da DR-00.1.
- Escopo de validade: geral (camada de criação). O script e a task de
  cobertura valem só durante a conversão Palantir.
- Teste: 66 testes aprovados; cobertura da DR-00.1 com 31 IDs, 9 handoffs e 0
  erro; contagem de IDs definidos por tipo idêntica à linha "Conteúdo" do
  `~/Palantir/README.md` nas oito unidades do Gate A, e 82 IDs na DR-07.
- Revisão: Codex, execução (despacho `261020-002000-codex`); o Kilo, acionado
  por ele em diretório isolado só com exemplos fictícios, não entregou nada.
  Observação: a DR-03 tem cinco handoffs `DR-XX` e um sexto "Implementação
  pós-Gate", que o mapa da DR-03 terá de tratar.
- Validador: 0 erro e 0 aviso; `audit-codex-parity.cjs` OK.
— [Claude Code · 20-10-2026]

## 20-10-2026 · Doutrina (DR-01)

- Necessidade: converter a DR-01 do Gate A (Doutrina e Teoria da Empresa).
- Ativos criados: KB `doutrina` em `kb/conselho/doutrina/` (index,
  quick-reference, `abertos-na-origem.md` e os concepts `selection-function`,
  `doutrina-como-decisao`, `teoria-da-empresa`, `expansao-em-dois-eixos`,
  `software-e-trabalho-humano` e `horizonte-longo`);
  `tasks/comercial/avaliar-problema-conta.md`,
  `tasks/conselho/testar-doutrina.md`, `tratar-excecao-doutrina.md`,
  `testar-aposta-longa.md`, `tasks/campo/avaliar-trabalho-humano.md`; registro
  provisório `artefatos/decisoes-doutrina.md` (decisão do Nobel em
  20-10-2026); mapa `artefatos/conversao/dr-01.md`.
- Ativos atualizados: `revisor-de-doutrina` v2 (constituição e doutrina, 8
  tasks); mapa da DR-00.1 (handoff DR-01 recebido; HP-GA-001 segue aberta, e
  destinos com path a partir da raiz).
- Origem: `~/Palantir/conversao/dr-01.md` (fechada em 26-09-2026); Léxico em
  `~/Palantir/fontes/lexico/` (19-10-2026).
- Escopo de validade: geral (doutrina da Orison). Canon no OrisonOS pendente.
- Teste: cobertura de 61 IDs, 9 handoffs e 117 destinos, 0 erro. As cinco
  tasks executadas pelo Codex: Selection Gate sobre Bluesmart × leads Meta Ads
  → PENDENTE (cinco vetos sem evidência: economia do mercado, observabilidade
  do resultado, acesso a dados, capacidade de mudança e capacidade econômica
  da conta), com primeiro loop candidato; Doctrine Reality Test sobre a regra
  de Simplicidade do Nobel → NARRATIVA (falta condição de falsificação ou
  revisão e compromisso de custo; a instrução continua valendo); Long-Horizon
  Bet Gate sobre a conversão integral do Programa Palantir → NÃO SUSTENTAR
  (faltam orçamento, condição de encerramento e data de revisão); exceção
  sintética de veto de sponsor → entrada incompleta sem rationale; aprovação
  da ficha pelo Nobel → PERMANECE HUMANO (preparação candidata a avaliação
  separada). As ambiguidades viraram regra nas tasks: NÃO AVALIADO depois de
  um veto, critério de "suficiente" explícito, condição de revisão assumida
  pelo responsável, nada criado como compromisso pelo executor, rationale
  obrigatório, avaliação por parte da atividade.
- Revisão: Codex, revisão adversarial de fidelidade
  (`261020-003315-codex`), sem achado grave; acolhido tudo, detalhe no mapa.
- Validador: 0 erro e 0 aviso (2 agentes, 15 tasks, 1 workflow, 2 KBs);
  `audit-codex-parity.cjs` OK.
— [Claude Code · 20-10-2026]

## 20-10-2026 · Subtópicos

- Necessidade: separar os ativos por função dentro de cada tópico (pedido do
  Nobel, aprovado na ficha da DR-02).
- Ativos atualizados: `artefatos/topicos.yaml` v1.1 com `subtopicos` em
  Conselho (`constituicao`, `doutrina`) e Engenharia (`criacao`, `conversao`);
  campo `subtopico` nas 13 tasks e no workflow desses tópicos; moldes de task e
  workflow; `classificar-ativo`, `criar-task`, `criar-workflow`, `criar-kb`;
  `validar-ativos.py`, `ativos.py`, `sincronizar-commands.py` e a suíte de
  testes; diretriz, `AGENTS.md`, `ARCHITECTURE.md` e os READMEs de `kb/`,
  `tasks/`, `workflows/` e `scripts/`.
- Regras: a KB de um subtópico vive em `kb/{topico}/{subtopico}/`, com o id do
  domínio igual ao do subtópico; o campo é opcional, e sem ele num tópico que
  já registrou subtópicos o validador avisa. Subtópico nasce com a unidade que
  fixa a fronteira (F-GA-02-18): Comercial e Campo ainda não têm.
- Origem: decisão do Nobel em 20-10-2026.
- Escopo de validade: geral (organização da Elpis).
- Teste: Simplicity Gate (`testar-simplicidade`) → PROSSEGUIR com o campo;
  pasta por subtópico ADIAR, com gatilho de 12 ativos do mesmo tipo numa pasta
  de tópico ou atrito relatado pelo Nobel. Suíte com 72 testes OK.
- Validador: 0 erro e 0 aviso; `audit-codex-parity.cjs` OK.
— [Claude Code · 20-10-2026]
