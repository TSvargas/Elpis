# Agentes — Convenção e Catálogo

## Regra de descoberta do Claude Code

O Claude Code descobre agentes **apenas no nível raiz** deste diretório (`flat`).
Subpastas **NÃO são escaneadas** (validado empiricamente na Fase 1.A da reorganização Elpis).
Todo agente que precisa ser ativado via `@nome` deve estar como `.claude/agents/{nome}.md`.

---

## Agentes Orison — Convenção de prefixo departamental

Agentes criados para a Orison seguem o padrão:

```
{departamento}-{nome}.md
```

Departamentos válidos:

| Prefixo | Departamento |
|---|---|
| `tatico-` | Tático — planejamento, estratégia e desenvolvimento interno |
| `aquisicao-` | Aquisição — geração e conversão de leads |
| `projetos-` | Projetos — entrega para clientes e soluções internas |
| `controladoria-` | Controladoria — contábil e financeiro |
| `cross-cutting-` | Cross-cutting — agentes que servem múltiplos departamentos |

Exemplos de nomes válidos:
- `tatico-estrategista.md`
- `projetos-delivery-lead.md`
- `cross-cutting-facilitador.md`

---

## Cadeia de ativação de um agente (referência para criação futura)

Descoberta na Fase 1.A. Quando um agente AIOX é invocado (`@aiox-dev`, por exemplo):

```
[1] .claude/agents/aiox-dev.md
      Claude Code descobre este arquivo (flat). Contém frontmatter (name, description,
      model, tools, permissionMode) e instrução para carregar o próximo nível.
         │
         ▼
[2] .claude/commands/AIOX/agents/dev.md
      Legacy shim de compatibilidade. Aponta para a skill canônica.
      Fallback: .aiox-core/development/agents/dev.md
         │
         ▼
[3] .claude/skills/AIOX/agents/dev/SKILL.md
      Persona canônica compilada. Contém o YAML block completo do agente.
      Source original: .aiox-core/development/agents/dev.md
         │
         ▼
[4] Runtime: IDE-FILE-RESOLUTION
      tasks      → .aiox-core/development/tasks/{nome}.md
      checklists → .aiox-core/development/checklists/{nome}.md
      templates  → .aiox-core/development/templates/{nome}.md
```

Agentes Orison novos podem ser mais simples — um arquivo flat com o YAML de persona,
sem necessidade de shim+skill separados. A cadeia acima é o padrão AIOX legado.

---

## Agentes existentes — intocáveis

Os agentes abaixo **não devem ser renomeados, movidos ou modificados**:

### AIOX Core (10)
`aiox-analyst`, `aiox-architect`, `aiox-data-engineer`, `aiox-dev`, `aiox-devops`,
`aiox-pm`, `aiox-po`, `aiox-qa`, `aiox-sm`, `aiox-ux`

### Design System / DesignOps (6)
`brad-frost`, `dan-mall`, `dave-malouf`, `design-chief`, `design-system`, `nano-banana-generator`

### Chiefs / Orquestradores (7)
`copy-chief`, `cyber-chief`, `data-chief`, `legal-chief`, `story-chief`, `squad-chief`, `traffic-masters-chief`

### Especialistas / Utilitários (6)
`db-sage`, `oalanicolas`, `pedro-valerio`, `sop-extractor`, `squad`, `tools-orchestrator`
