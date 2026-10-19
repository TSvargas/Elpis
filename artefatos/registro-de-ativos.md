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
