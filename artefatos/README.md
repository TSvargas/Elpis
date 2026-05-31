# Artefatos — Estrutura de Processo

Repositório de artefatos vivos do processo operacional da Elpis.
Quatro subpastas com responsabilidades distintas:

## Subpastas

### `templates/`
Modelos reutilizáveis para ativos de processo.
Exemplos: modelos de proposta, templates de briefing, esqueletos de relatório.
Conteúdo aqui é **referência** — nunca trabalho em andamento.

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
