# Skills — Convenções Orison

Skills são capacidades reutilizáveis que um agente carrega durante a sessão.
Cada skill modifica *como* o agente pensa ou age — não *o que* ele executa.

Spec canônica: **agentskills.io** (padrão aberto Anthropic). Sem molde Orison.

---

## Skill vs Task

| | Skill | Task |
|---|---|---|
| **O que é** | Capacidade que persiste na sessão | Unidade de trabalho que executa e termina |
| **Define** | Como pensar / como agir | O que fazer, passo a passo |
| **Acoplamento** | Transversal — qualquer agente pode carregar | Acoplada ao agente via `dependencies` |
| **Ciclo de vida** | Carregada → persiste → descartada com a sessão | Disparada → executa → termina |
| **Quando criar** | Comportamento reutilizável por múltiplos agentes | Procedimento específico de um fluxo |

---

## Estrutura de uma Skill

```text
.claude/skills/{nome-da-skill}/
├── SKILL.md          # obrigatório — frontmatter + corpo
├── scripts/          # opcional — scripts auxiliares
├── references/       # opcional — referências estáticas
└── assets/           # opcional — arquivos de apoio
```

`SKILL.md` mínimo:

```markdown
---
name: nome-da-skill
description: Uma linha — o que essa skill habilita no agente.
---

Corpo em Markdown: instruções, contexto, exemplos.
```

Campos obrigatórios: `name` e `description`. Corpo é Markdown livre.

---

## Convenções Orison

- **Sem prefixo departamental** — skills são transversais; o departamento não entra no nome.
- **Fora de `.claude/skills/AIOX/`** — esse subfolder é da engine AgentSpec/AIOX.
- **Nome em kebab-case** — `meu-comportamento`, não `MeuComportamento`.

---

## Exemplo comentado

```text
.claude/skills/roi-framing/
└── SKILL.md
```

```markdown
---
name: roi-framing            # kebab-case, sem prefixo departamental
description: Enquadra qualquer análise em termos de Input / Output / Custo / Retorno antes de recomendar.
---

## Comportamento

Ao receber uma solicitação de análise ou recomendação, o agente:
1. Elicita (ou estima) os quatro parâmetros: Input, Output, Custo, Retorno.
2. Só avança para a recomendação após ter os quatro preenchidos.
3. Se algum parâmetro for desconhecido, sinaliza explicitamente em vez de assumir.

## Quando NÃO aplicar

- Tarefas puramente técnicas sem decisão de negócio envolvida.
- Quando o usuário já forneceu os quatro parâmetros explicitamente.
```
