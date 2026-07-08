# tasks/ — Tasks Executáveis Orison

Tasks são workflows executáveis que os agentes invocam para realizar trabalho
estruturado. Cada task define inputs, outputs, pre/post-conditions e passos
de implementação.

---

## Convenção de Nome

```
tasks/{departamento}/{verbo-objeto}.md
```

**Exemplos:**
- `tasks/aquisicao/qualificar-lead.md`
- `tasks/projetos/mapear-requisitos.md`
- `tasks/tatico/auditar-pipeline.md`
- `tasks/controladoria/reconciliar-receita.md`
- `tasks/connections/gerar-relatorio.md`

**Departamentos válidos:** `tatico` | `aquisicao` | `projetos` | `controladoria` | `connections`

O departamento é o **folder**; o nome do arquivo não repete o prefixo. É
**organizacional**, não uma barreira de acesso — qualquer agente pode executar
qualquer task. O `task:` lógico no Metadata mantém a forma `{departamento}-{verbo-objeto}`
(identidade ≠ path).

---

## Como um Agente Referencia uma Task

Tasks Orison vivem **fora da engine** (`.aiox-core/development/tasks/`). Por isso,
o agente declara o **path completo relativo à raiz** no campo `dependencies.tasks`:

```yaml
# No frontmatter do agente (exemplo)
dependencies:
  tasks:
    # Tasks Orison — path relativo da raiz (vivem em tasks/{departamento}/)
    - tasks/aquisicao/qualificar-lead.md
    - tasks/aquisicao/mapear-icp.md

    # Tasks da engine — só o nome (vivem em .aiox-core/development/tasks/)
    - dev-develop-story.md
    - execute-checklist.md
```

O runtime (`agent-invoker.js`) resolve assim:
1. Tenta `.aiox-core/development/tasks/{nome}.md` — para tasks da engine
2. Se não encontrar, tenta `{project-root}/{path}` — para paths relativos explícitos

Tasks Orison **sempre** precisam do path completo. Tasks da engine podem usar só o nome.

---

## Onde Fica o Molde

```
tasks/
├── README.md                  ← este arquivo
├── _template/
│   └── _TEMPLATE-task.md      ← molde base para novas tasks
└── {departamento}/            ← ex: connections/, aquisicao/
    └── {verbo-objeto}.md      ← tasks reais (sem prefixo no nome)
```

O prefixo `_` e o subdiretório `_template/` garantem que o molde não seja
confundido com uma task real.

---

## Criando uma task

Caminho recomendado — **workflow**: `criar-task` (conduzido pelo elpisArk). Ele elicita os requisitos, decide o distrito, resolve a fonte de contexto (Notion-first por ID quando necessário; KB/local técnico só como exceção) e gera a task no path correto.

Na elicitação, decide-se o **distrito** da task:

- **Ponto de entrada** (uso diário): a task ganha um command (Variante C) e vira `/{depto}:{verbo}`.
- **Interna** (conduzida pelo elpisArk/sistema como parte de operação maior): **sem command**.

Ver `ARCHITECTURE.md` §5 para o conceito de distrito.

Catalogação no Notion, quando executada pelo workflow, é espelho de inventário
best-effort. A autoria e o conteúdo da task permanecem no repo.

---

## Regra de Diluição — DEFINE em Tasks

Tasks **não carregam** o DEFINE completo. Apenas os **Acceptance Criteria** da
task (seção `## Critérios de Aceite`) representam a referência leve ao DEFINE.

| Artefato | Papel do DEFINE |
|----------|----------------|
| Task | Apenas Acceptance Criteria (checklist de conclusão) |
| Workflow | DEFINE completo (contexto, NFRs, critérios de negócio) |

Não coloque Clarity Score, NFRs nem contexto estratégico em tasks.

---

## Anatomia Rápida

Seções obrigatórias em toda task:

| Seção | Propósito |
|-------|-----------|
| Task Definition | Nome, responsável, departamento, elicit, inputs/outputs |
| Pre-Conditions | O que deve ser verdade ANTES de executar |
| Post-Conditions | O que deve ser verdade DEPOIS de executar |
| Critérios de Aceite | Checklist pass/fail de conclusão (referência leve ao DEFINE) |
| Passos de Implementação | Workflow numerado, com elicitação se `elicit: true` |
| Error Handling | Estratégia + erros comuns com resolução |
| Metadata | Versão, agentes, tags, data |

---

> **RTK ativo.** Comandos de shell nesta área passam pelo RTK (Rust Token Killer) — compressão de output ~60-90% via hook global. Detalhes na seção "RTK — Compressão de Output" do `.claude/CLAUDE.md` e do `AGENTS.md` na raiz. `rtk gain` mostra a economia.
