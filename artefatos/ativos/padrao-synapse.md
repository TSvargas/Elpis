# Padrão SYNAPSE — injeção de contexto por gatilho

> Padrão extraído do SYNAPSE (AIOX 5.4.1) para uma implementação própria da Elpis. A versão AIOX saiu das projeções em 2026-10-12; o motor continua em `.aiox-core/core/synapse/` e a documentação original está na tag `base-pre-reforma` (`.claude/skills/synapse/`).

## O que o SYNAPSE faz

Um hook `UserPromptSubmit` lê o prompt e o estado da sessão, decide quais regras valem para aquele momento e as anexa ao prompt como um bloco `<synapse-rules>`. Nada é carregado por iniciativa do modelo: a injeção é determinística.

## O padrão, separado da implementação

| Elemento | No SYNAPSE | O que vale preservar |
|---|---|---|
| Domínios | Arquivos de regras em `.synapse/{dominio}` | Regras curtas agrupadas por escopo, fora do prompt principal |
| Manifest | Registry `KEY=VALUE` com estado e gatilhos de cada domínio | Um registry declarativo: domínio → gatilho → arquivo |
| Camadas por gatilho | L0 constituição e L1 global (sempre); L2 agente ativo; L3 workflow ativo; L4 task ativa; L5 squad; L6 palavra-chave no prompt (`RECALL`); L7 star-command explícito | Gatilhos por estado (agente, workflow, task) e por conteúdo do prompt |
| Precedência | Inegociável > explícito > mais específico (workflow > agente > global) | A mesma ordem de resolução de conflito |
| Orçamento | Teto de tokens por injeção; corta seções da menor para a maior prioridade | Teto fixo e baixo; cortar por prioridade, nunca o núcleo |
| Falha | Erro ou timeout sai em silêncio; o prompt nunca é bloqueado | Igual: fail-open, com limite de tempo (<100 ms) |

## O que não aproveitar

- **Brackets por contagem de prompts.** Estimam o contexto restante por `prompts × 1500 tokens` e injetam mais à medida que o contexto se esgota. Heurística grosseira e na direção errada: os runtimes atuais compactam o contexto e os modelos de fronteira não precisam de reforço crescente.
- **Constituição e regras globais a cada prompt.** Duplicam o que já é sempre carregado (`AGENTS.md`, `.claude/rules/`) e custam tokens em toda mensagem.
- **Star-commands (`*dev`, `*brief`).** Substituídos por skills e commands, que os dois runtimes já reconhecem.
- **Squads, memória pro, CRUD de domínios por commands e o formato `KEY=VALUE`.** Complexidade sem uso na Elpis.

## Mapeamento para a Elpis

Antes de escrever um hook, cada camada tem um mecanismo nativo que já cobre boa parte do caso:

| Camada | Mecanismo nativo hoje | Quando um hook ainda se justifica |
|---|---|---|
| L0/L1 sempre ativo | `AGENTS.md` e `.claude/rules/` | Não se justifica |
| L2 agente | Prompt do próprio agente | Regras transversais a vários agentes sem repeti-las em cada um |
| L3/L4 workflow e task | YAML do workflow, DEFINE e task | Regras do step em curso, quando o condutor perde o fio em workflows longos |
| L6 palavra-chave | Descrição de skill (disparo implícito nos dois runtimes) | Quando o disparo precisa ser garantido, não deixado ao modelo |

A aplicação de maior retorno é a **L6 como roteador de KB**: palavras-chave do prompt → ponteiros para os arquivos de `kb/` relevantes (paths, não conteúdo). Injeção barata, determinística e alinhada ao carregamento on-demand das KBs.

## Desenho proposto (quando houver KBs e workflows reais)

```
hook UserPromptSubmit (Claude Code e Codex, mesmo script)
  → lê kb/_index.yaml (domínios + keywords) e o estado do workflow ativo, se houver
  → casa palavras-chave do prompt com domínios
  → emite <elpis-context> com até N ponteiros e as regras do step ativo
  → teto de ~300 tokens; falha em silêncio
```

- O registry é o próprio `kb/_index.yaml`, com um campo `keywords` por domínio. Não nasce um manifest paralelo.
- Um único script atende os dois runtimes; cada um o registra no próprio arquivo (`.claude/settings.json`, `.codex/hooks.json`).
- Critério para implementar: existirem KBs suficientes para que o disparo implícito por skill falhe de forma observável. Sem isso, o mecanismo nativo basta.
