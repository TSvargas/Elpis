# Elpis — instruções do repositório

A Elpis é o sistema operacional agêntico da Orison: módulo único, sem divisão
departamental. Este arquivo é a instrução canônica para Claude Code e Codex;
`.claude/CLAUDE.md` apenas o importa. Para a arquitetura completa, leia
`ARCHITECTURE.md`. Este arquivo comanda comportamento de sessão — não descreve.

## Estado atual

Base em reconstrução. Os agentes, KBs, tasks e workflows anteriores foram
removidos; a Elpis está sendo populada sobre os moldes, a partir de outras
filebases e do material do Programa Palantir. Existe a camada de criação (agente
`arquiteto-de-ativos`, tasks `classificar-ativo` e `criar-*`, workflow
`criar-capacidade`). Não presumir ativos que não existem: o inventário sai de
`python3 scripts/validar-ativos.py --listar`, e `kb/_index.yaml` é o registry de
KBs. O legado é recuperável pela tag `base-pre-reforma`.

## Orison Ontology

A Canonical Ontology Language vive no OrisonOS, em
`../OrisonOS/_system/ontology/ONTOLOGY_CONSTITUTION.md` e
`ONTOLOGY_LANGUAGE.md`; não duplicar o registry aqui. OrisonOS detém
organizational knowledge/control authority; Elpis detém executable asset/runtime
authority. Elpis não recebe autoridade institucional sobre OrisonOS por executar
lógica.

Future Bridge, Action substrate e Object Model: **NOT IMPLEMENTED**. Function
não concede mutation authority; Action será o boundary governado. Separar Agent
identity de Execution Principal e Permission de Decision Authority. Direct
writes de engineering autorizados passam por Git, diff, validators e ratificação
humana quando exigida; não são Ontology Actions.

## AIOX: espelho de padrões

O `.aiox-core/` (AIOX 5.4.1) não é o motor da Elpis: é o espelho de onde os
padrões úteis são extraídos e reescritos na `elpis-core`, o núcleo nativo
construído na conversão do Gate A (avaliação em
`artefatos/ativos/avaliacao-aiox.md`). Quando a `elpis-core` existir, o AIOX
sai. Até lá, não editar `.aiox-core/` nem suas projeções
(`.claude/commands/AIOX/`, `.claude/skills/AIOX/`, `.claude/hooks/` e espelhos
em `.codex/`): os paths são hardcoded e quebram sem erro explícito.

A inteligência Orison é definível: `kb/`, `tasks/`, `workflows/`, `scripts/`,
`artefatos/`, `.claude/agents/{papel}.md`, `.claude/commands/` (fora de `AIOX/`)
e `.claude/skills/{nome}/` (fora de `AIOX/`).

## Criação de ativos

O que cada peça precisa ser (KB, script, task, workflow, agente) é decidido por
`artefatos/diretriz-de-criacao.md`. Ativo novo nasce por `/wf:criar-capacidade`
ou pelas tasks `criar-*` do `arquiteto-de-ativos`, e só está pronto com
`python3 scripts/validar-ativos.py` em 0 erro e entrada em
`artefatos/registro-de-ativos.md`. Material promovido de outra filebase registra
origem, escopo de validade e teste; material de cliente não vai a estagiário.

## Onde cada ativo vive

| Ativo          | Path                                                                                  | Observação                                                                            |
| -------------- | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Knowledge Base | `kb/{dominio}/`                                                                       | On-demand; consultar `kb/_index.yaml` antes de abrir arquivos                         |
| Agente         | `.claude/agents/{papel}.md`                                                           | Flat — subpastas não são escaneadas. Projeção Codex em `.codex/agents/{papel}.toml`   |
| Task           | `tasks/{verbo-objeto}.md`                                                             | Referenciada por path completo em `dependencies.tasks`                                |
| Workflow       | `workflows/{processo}.yaml`                                                           | Declarativo, conduzido por agente                                                     |
| DEFINE         | `workflows/define/{processo}.md`                                                      | Par do workflow, referenciado via `define_ref`                                        |
| Command        | `.claude/commands/{agente,wf,task}/{id}.md`                                           | Gerado por `scripts/sincronizar-commands.py`; avulso em `.claude/commands/{verbo}.md` |
| Script         | `scripts/{verbo-objeto}.py`                                                           | Chamado por task; `python3` com biblioteca padrão e `python3-yaml`                    |
| Skill          | `.claude/skills/{nome}/SKILL.md`                                                      | Spec agentskills.io                                                                   |
| Contrato       | `artefatos/contracts/WORKFLOW_CONTRACTS.yaml`                                         | Regras comuns, estado e handoffs entre workflows                                      |
| Integração     | `artefatos/contracts/INTEGRATION_CONTRACTS.yaml`                                      | Registro de MCP, CLI e API que as tasks declaram em `integrations`                    |
| Moldes         | `artefatos/templates/` · `kb/_template/` · `tasks/_template/` · `workflows/template/` | Templates de construção, não ativos                                                   |

## Convenções

- Arquivos e identificadores em kebab-case; o `id` de um ativo é o nome do
  arquivo sem extensão.
- Sem divisão departamental: nenhum prefixo, pasta, namespace ou campo por
  departamento. A área de negócio, quando importa, aparece no conteúdo do ativo.
- Todo ativo nasce de um molde e nasce v1. Atualizar é operação de delta: ler o
  estado atual antes de consultar a fonte, corrigir só o obsoleto, preservar o
  válido. Git é o histórico.
- Ground truth por referência: o ativo cita a fonte (OrisonOS ou sistema de
  origem) e destila; nunca copia verbatim.
- Agente declara `kb_domains` inexistente → registrar em `pending_domains` no
  `kb/_index.yaml`. Nunca fingir que uma KB pendente existe.
- Persona do agente inline no `.md`. Integração consumida é documentada no corpo
  do agente (seção "Integrações") e declarada na task (`integrations`);
  `mcp_servers` no frontmatter é ignorado.
- Commands de ativo são gerados, nunca escritos à mão: `/agente:{papel}` e
  `/wf:{processo}` sempre; `/task:{id}` só para task com `command: true`, gesto
  de rotina do operador.
- Datas em DD-MM-AAAA (19-10-2026) no texto. Nome de arquivo e campo de máquina
  (frontmatter, YAML, JSON) ficam em AAAA-MM-DD, que ordena.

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

`aiox-architect`, `aiox-dev`, `aiox-qa` e `aiox-devops` ficam disponíveis para
desenvolvimento de software até a `elpis-core` existir. Dentro deles,
`git push`, `gh pr create` e `gh pr merge` são exclusivos do @devops.

## Segredos

- Manipular só o nome da variável (`ASAAS_API_KEY`) ou o placeholder
  `${ASAAS_API_KEY}`; nunca ler, imprimir, registrar, pedir ou validar o valor.
  A existência da referência não prova autenticação.
- Segredos ficam no Bitwarden e entram só no processo que precisa, via
  `secret-run`. Agentes não leem environment nem credential store para descobrir
  valores.
- Configs de MCP e arquivos versionados usam só referências `${VAR}`; valor
  literal é proibido, inclusive como workaround temporário.
- MCP local novo exige executável já instalado, com versão e origem conhecidas;
  runners dinâmicos (`npx`, `npm exec`, `pnpm dlx`, `yarn dlx`, `bunx`) são
  proibidos.

## Codex

- Este `AGENTS.md` é carregado nativamente. `.codex/config.toml` não fixa
  modelo: vale a config global.
- `.codex/agents/*.toml` são gerados de `.claude/agents/*.md` por
  `node .codex/tools/convert-claude-agents.cjs`, rodado no fechamento de toda
  capacidade que cria ou altera agente.
- Commands vivem no Claude Code, a interface da Elpis; o Codex entra por
  despacho do Claude (`despachar --para codex`). Os shims em `.codex/prompts/`
  são legados.
- RTK no Codex é best-effort: prefixar comandos de shell com `rtk`.
