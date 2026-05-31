# Arquitetura — Elpis

## Identidade

**Elpis** é o módulo único AIOX customizado para a Orison.
Não são 4 instâncias separadas por departamento — é um único módulo onde o departamento
é uma **dimensão de organização**, não uma fronteira física.

**Equação:**
```
AIOX (engine) + Padrões AgentSpec (refinamento) + Assimilação Orison (domínio) = Elpis
```

- **AIOX**: engine agêntica fornecida pela SynkraAI. Intocável.
- **AgentSpec**: padrões de organização de conteúdo (KB de primeira classe, contratos de workflow, separação engine/conteúdo).
- **Assimilação Orison**: agentes, KBs, templates e contratos específicos da Orison, construídos sobre a engine.

---

## Separação ENGINE vs CONTEÚDO

### ENGINE — `.aiox-core/` (intocável)

Tudo dentro de `.aiox-core/` é engine. **Nunca mover, renomear ou modificar** sem decisão explícita.

O runtime resolve dependências por path fixo:
```
process.cwd() + '/.aiox-core/development/{type}/{name}'
```

Onde `type` é `tasks`, `templates`, `checklists`, `data`, `workflows`, etc.
Quebrar esses paths destrói o framework.

**Componentes da engine:**

| Path | Classificação |
|---|---|
| `.aiox-core/core/` | Engine — sistemas internos (elicitation, execution, quality-gates, etc.) |
| `.aiox-core/scripts/` | Engine — scripts de diagnóstico e utilitários |
| `.aiox-core/schemas/` | Engine — schemas de validação |
| `.aiox-core/workflow-intelligence/` | Engine — motor de workflows |
| `.aiox-core/cli/` | Engine — interface de linha de comando |
| `.aiox-core/infrastructure/` | Engine — contratos, integrações, ferramentas |
| `.aiox-core/manifests/` | Engine — manifests do framework |
| `.aiox-core/monitor/` | Engine — hooks de monitoramento |
| `.aiox-core/elicitation/` | Engine — sistema de elicitação interativa |
| `.aiox-core/development/scripts/` | Engine — scripts de ativação de agentes |
| `.aiox-core/development/tasks/` | Engine L2 — workflows de tarefas (extend-only) |
| `.aiox-core/development/templates/` | Engine L2 — templates base (extend-only) |
| `.aiox-core/development/checklists/` | Engine L2 — checklists de qualidade (extend-only) |
| `.aiox-core/development/workflows/` | Engine L2 — definições de workflow (extend-only) |
| `.aiox-core/development/agents/` | Base canônica dos agentes AIOX |
| `.aiox-core/data/` | L3 Mutável — dados de configuração (exception permitida) |
| `.aiox-core/core-config.yaml` | Configuração crítica — alterar só com decisão explícita |
| `.aiox-core/constitution.md` | L1 — princípios inegociáveis do framework |

### CONTEÚDO — Camada Orison (customizável)

Tudo fora de `.aiox-core/` é conteúdo. Pode ser criado, editado e versionado livremente.

| Path | Responsabilidade |
|---|---|
| `.claude/agents/` | Agentes ativos (descoberta flat pelo Claude Code) |
| `.claude/commands/` | Slash commands e shims de compatibilidade |
| `.claude/hooks/` | Hooks de pre/post-tool |
| `.claude/rules/` | Regras contextuais carregadas automaticamente |
| `.claude/skills/` | Skills compiladas ativadas via `/AIOX:agents:*` |
| `.claude/CLAUDE.md` | Instruções de instância da Elpis |
| `kb/` | Knowledge bases por domínio (carregamento on-demand) |
| `artefatos/` | Templates, contratos de workflow, ativos e arquivo |

---

## Convenção de Agentes

### Descoberta pelo Claude Code

O Claude Code escaneia **apenas o nível raiz** de `.claude/agents/` — sem recursividade.
Subpastas **não são descobertas** automaticamente (validado empiricamente na Fase 1.A).
Todo agente ativável via `@nome` deve ser um arquivo `.md` diretamente em `.claude/agents/`.

### Agentes Orison — prefixo departamental

Agentes criados para a Orison usam a convenção:
```
{departamento}-{nome}.md
```

Departamentos válidos: `tatico`, `aquisicao`, `projetos`, `controladoria`, `cross-cutting`.

### Cadeia de ativação (agentes AIOX legados)

```
[1] .claude/agents/{nome}.md
      Wrapper descoberto pelo Claude Code. Define frontmatter (model, tools, permissionMode).
      Instrui a carregar o próximo nível.
         ↓
[2] .claude/commands/AIOX/agents/{nome}.md
      Legacy shim. Aponta para a skill canônica.
      Fallback direto para .aiox-core/development/agents/{nome}.md
         ↓
[3] .claude/skills/AIOX/agents/{nome}/SKILL.md
      Persona canônica compilada. Contém o YAML block completo do agente.
         ↓
[4] Runtime — IDE-FILE-RESOLUTION
      tasks      → .aiox-core/development/tasks/{nome}.md
      checklists → .aiox-core/development/checklists/{nome}.md
      templates  → .aiox-core/development/templates/{nome}.md
```

Agentes Orison novos podem ser arquivos flat simples (sem shim+skill separados).

---

## Knowledge Base

`kb/` é uma estrutura de primeira classe — não é documentação técnica, é memória operacional
carregada por agentes durante execução.

**Princípios:**
- Carregamento **on-demand**, não upfront. Agentes referenciam o domínio quando necessário.
- Um diretório por domínio.
- Estrutura padronizada por domínio (molde em `kb/_template/`):

```
kb/{dominio}/
├── index.md           # porta de entrada: escopo, quando carregar, navegação
├── quick-reference.md # cheat sheet: decisões frequentes, padrões, restrições
├── concepts/          # conceitos fundamentais (um arquivo por conceito)
└── patterns/          # padrões de execução recorrentes (um arquivo por padrão)
```

Domínios mapeiam para departamentos (`tatico`, `aquisicao`, `projetos`, `controladoria`)
ou cruzamentos (`cross-cutting`). Domínios só são criados quando há conteúdo real.

---

## Artefatos

`artefatos/` é o repositório de artefatos vivos do processo operacional.

| Subpasta | Conteúdo |
|---|---|
| `templates/` | Modelos reutilizáveis (propostas, briefings, relatórios) |
| `contracts/` | Contratos formais input/output entre fases de workflow (padrão AgentSpec) |
| `ativos/` | Trabalho em andamento |
| `arquivo/` | Trabalho concluído ou encerrado |

`artefatos/contracts/WORKFLOW_CONTRACTS.yaml` define as interfaces entre fases de processo,
separado da implementação (que vive em `.aiox-core/development/workflows/`).

---

## Regras Invioláveis

1. **Nada em `.aiox-core/` se move ou renomeia.** Os paths são resolvidos em runtime — quebrar um path quebra o framework silenciosamente.
2. **`core-config.yaml` não se altera sem decisão explícita.** Contém todos os paths de runtime e as boundary rules de proteção.
3. **Customização via local-first override, não fork.** Agentes Orison coexistem com os agentes AIOX sem sobrescrever arquivos da engine.
4. **Agentes AIOX existentes em `.claude/agents/` são intocáveis.** Não renomear, não mover, não modificar sem entender a cadeia de dependência.
