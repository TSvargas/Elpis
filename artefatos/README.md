# Artefatos — Estrutura de Processo

Repositório de artefatos vivos do processo operacional da Elpis.
Quatro subpastas com responsabilidades distintas:

## Subpastas

### `templates/`
Moldes de **inteligência** — os esqueletos que os ativos Orison preenchem.
Conteúdo atual: `_TEMPLATE-agente.md` e `_TEMPLATE-command.md` (este com as três variantes: A operacional, B shim de agente, C ativação-com-ponto-de-entrada para workflow ou task).
Os demais moldes vivem perto do que geram: KB em `kb/_template/`, task em `tasks/_template/`, workflow + DEFINE em `workflows/template/`.
Conteúdo aqui é **referência** — nunca trabalho em andamento. Prompts Codex não são criados a partir destes moldes manualmente; são derivados por `.codex/tools/convert-claude-agents.cjs` e `.codex/tools/convert-claude-commands.cjs`.

### `contracts/`
Contratos formais de workflow — define as interfaces (input/output) entre fases de
processo, separado da implementação. Padrão AgentSpec.
Ver `contracts/WORKFLOW_CONTRACTS.yaml` para a estrutura de contrato.

### `ativos/`
Trabalho em andamento. Artefatos que estão sendo produzidos ou estão em uso ativo.
Cada ativo tem seu próprio subdiretório ou arquivo nomeado por projeto/cliente.

### `arquivo/`
Artefatos concluídos, encerrados ou substituídos. Mantidos para referência histórica.
Mover de `ativos/` para `arquivo/` quando o trabalho for concluído.
