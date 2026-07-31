---
description: "Avalia a estrategia tecnica de uma Connection com elicitacao adaptativa"
argument-hint: "$ARGUMENTS"
---

Migrated from .claude/commands/connections/criar-connection.md.
Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.

# Criar Connection

Ativa o elpisArk como **condutor** do workflow publico de criacao de Connection:
avalia e seleciona a melhor estrategia tecnica, seguindo CLI-first e MCP apenas
como fallback justificado. A v4.2 produz decisao, evidencia e handoff explicito.

> Use quando uma nova Connection precisar ser planejada antes de implementacao.
> A v4.2 nao instala, nao configura, nao autentica, nao executa N2 e nao cria a integracao.
> elpisArk esta ativo como condutor do workflow; elpisSpencer e o owner funcional de Connections.

---

## Entrada Livre

Trate todos os argumentos livres do command como:

```yaml
raw_user_message: "$ARGUMENTS"
```

Antes de perguntar qualquer coisa, extraia todos os inputs explicitamente
presentes em `raw_user_message`. O workflow suporta alvo direto e descoberta de
alvo, aceita multiplos campos na mesma mensagem, agrupa perguntas restantes e
separa confirmacoes de propostas derivadas do repository.

Pedidos amplos de capacidade tambem sao inputs operacionais validos. Frases
como "todas as operacoes possiveis", "tudo que o sistema oferece", "descubra o
que essa ferramenta consegue fazer" ou "tudo relacionado a paginas e databases"
devem preencher `operacoes_desejadas.mode` como `discover_all` ou
`discover_by_category`, nao como desconhecimento real. Reserve
`explicitly_unknown` para quando o usuario declarar que ainda nao sabe o que
quer fazer.

Nao inferir intencao pessoal, autorizacao, disponibilidade de credencial ou
operacao confirmada a partir de evidencia do repository. Evidencia local pode
produzir `proposed`, nunca `confirmed`.

---

## Ativacao

1. Leia `.claude/agents/elpisArk.md` em sua totalidade e ative o elpisArk como agente condutor.
2. Carregue `workflows/connections/criar-connection.yaml` e conduza a sequencia declarada nele.
   - Antes do primeiro step, confirme que o DEFINE em `define_ref` (`workflows/connections/define/DEFINE_criar-connection.md`) existe e tem Clarity Score >= 12/15 — gate de entrada.
3. Repasse `raw_user_message` ao workflow e deixe o step `validar-inputs` aplicar a extracao adaptativa, os gates e os handoffs.
4. Siga os modos de execucao e gates definidos no workflow. **Nao reproduza a logica do workflow ou da task aqui** — a fonte e o `.yaml`, o DEFINE e a task interna.

---

## Referencias

- **Agente condutor:** `.claude/agents/elpisArk.md`
- **Workflow:** `workflows/connections/criar-connection.yaml`
- **DEFINE:** `workflows/connections/define/DEFINE_criar-connection.md`
- **Task interna:** `tasks/connections/avaliar-connection.md`
- **KB primaria:** `kb/token-economy/`
