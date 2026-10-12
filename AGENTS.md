# Elpis — instruções do repositório

A Elpis é o sistema operacional agêntico da Orison: módulo único, sem divisão departamental. Este arquivo é a instrução canônica para Claude Code e Codex; `.claude/CLAUDE.md` apenas o importa. Para a arquitetura completa, leia `ARCHITECTURE.md`. Este arquivo comanda comportamento de sessão — não descreve.

## Estado atual

Base em reconstrução. Os agentes, KBs, tasks e workflows da Orison foram removidos e serão refeitos sobre os moldes, a partir do material do Programa Palantir. Não presumir ativos que não existem: `kb/_index.yaml` é o registry de KBs, e `.claude/agents/` hoje contém só os agentes AIOX de desenvolvimento. O legado é recuperável pela tag `base-pre-reforma`.

## Orison Ontology

A Canonical Ontology Language vive no OrisonOS, em `../OrisonOS/_system/ontology/ONTOLOGY_CONSTITUTION.md` e `ONTOLOGY_LANGUAGE.md`; não duplicar o registry aqui. OrisonOS detém organizational knowledge/control authority; Elpis detém executable asset/runtime authority. Elpis não recebe autoridade institucional sobre OrisonOS por executar lógica.

Future Bridge, Action substrate e Object Model: **NOT IMPLEMENTED**. Function não concede mutation authority; Action será o boundary governado. Separar Agent identity de Execution Principal e Permission de Decision Authority. Direct writes de engineering autorizados passam por Git, diff, validators e ratificação humana quando exigida; não são Ontology Actions.

## Fronteira da engine

```
🔒 INTOCÁVEL — Engine AIOX
   .aiox-core/
   .claude/commands/AIOX/   .claude/skills/AIOX/
   .claude/hooks/           .claude/rules/ (exceto mcp-secrets.md)
   espelhos correspondentes em .codex/

🟢 DEFINÍVEL — Inteligência Orison
   kb/   tasks/   workflows/   artefatos/
   .claude/agents/{papel}.md   .claude/commands/{verbo}.md   .claude/skills/{nome}/
```

Paths da engine são hardcoded no runtime: mover ou renomear algo em `.aiox-core/` quebra o framework sem erro explícito. Upgrade da engine é sync de uma release AIOX limpa, preservando `core-config.yaml`.

## Onde cada ativo vive

| Ativo | Path | Observação |
|---|---|---|
| Knowledge Base | `kb/{dominio}/` | On-demand; consultar `kb/_index.yaml` antes de abrir arquivos |
| Agente | `.claude/agents/{papel}.md` | Flat — subpastas não são escaneadas. Projeção Codex em `.codex/agents/{papel}.toml` |
| Task | `tasks/{verbo-objeto}.md` | Referenciada por path completo em `dependencies.tasks` |
| Workflow | `workflows/{processo}.yaml` | Declarativo, conduzido por agente |
| DEFINE | `workflows/define/{processo}.md` | Par do workflow, referenciado via `define_ref` |
| Command | `.claude/commands/{verbo}.md` | Vira `/{verbo}` no Claude Code |
| Skill | `.claude/skills/{nome}/SKILL.md` | Spec agentskills.io |
| Contrato | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml` | Fases e handoffs entre workflows |
| Moldes | `artefatos/templates/` · `kb/_template/` · `tasks/_template/` · `workflows/template/` | Templates de construção, não ativos |

## Convenções

- Arquivos e identificadores em kebab-case; o `id` de um ativo é o nome do arquivo sem extensão.
- Sem divisão departamental: nenhum prefixo, pasta, namespace ou campo por departamento. A área de negócio, quando importa, aparece no conteúdo do ativo.
- Todo ativo nasce de um molde e nasce v1. Atualizar é operação de delta: ler o estado atual antes de consultar a fonte, corrigir só o obsoleto, preservar o válido. Git é o histórico.
- Ground truth por referência: o ativo cita a fonte (OrisonOS ou sistema de origem) e destila; nunca copia verbatim.
- Agente declara `kb_domains` inexistente → registrar em `pending_domains` no `kb/_index.yaml`. Nunca fingir que uma KB pendente existe.
- Persona do agente inline no `.md`. MCP consumido é documentado no corpo do agente (seção "Ferramentas MCP"); `mcp_servers` no frontmatter é ignorado.
- Override local-first: `name:` idêntico ao canônico AIOX sobrescreve a versão da engine.
- Só vira `/command` o que é gesto de rotina do operador.

## KB — estrutura por domínio

```
kb/{dominio}/
├── index.md            # porta de entrada
├── quick-reference.md  # ≤ 100 linhas
├── concepts/           # um arquivo por conceito, ≤ 150 linhas
└── patterns/           # um arquivo por padrão, ≤ 200 linhas
```

Os limites são lei: forçam economia de contexto por chamada de agente.

## Agentes AIOX

`aiox-architect`, `aiox-dev`, `aiox-qa` e `aiox-devops` formam o time de desenvolvimento de software. Suas regras ficam em `.claude/rules/` (espelho em `.codex/rules/`). `git push`, `gh pr create` e `gh pr merge` são exclusivos do @devops (Constitution Art. II) dentro desses agentes.

## Segredos

Manipular apenas o nome da variável (ex.: `ASAAS_API_KEY`). Segredos ficam no Bitwarden e entram só no processo que precisa, via `secret-run`. Convenção completa em `.claude/rules/mcp-secrets.md`.

## Codex

- Este `AGENTS.md` é carregado nativamente. `.codex/config.toml` não fixa modelo: vale a config global.
- `.codex/agents/*.toml` são gerados de `.claude/agents/*.md` por `node .codex/tools/convert-claude-agents.cjs`.
- Commands com `/command` no Codex: pendente. Os shims em `.codex/prompts/` são legados e exigem `CODEX_HOME=$(pwd)/.codex`.
- RTK no Codex é best-effort: prefixar comandos de shell com `rtk`.
