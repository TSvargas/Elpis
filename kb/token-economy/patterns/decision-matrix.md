# Decision Matrix

> **Propósito**: Decidir quando uma proposta deve ser implementada, adiada, recusada ou simplificada sem perder contratos.
> **Confiança**: 0.82
> **Validado em**: 2026-07-18

---

## Quando usar

- Antes de criar task, workflow, command, hook, script ou agente.
- Ao reavaliar uma superfície com nova evidência.
- Quando uma melhoria parece útil, mas pode inflar Connections.

---

## Matriz

| Decisão | Use quando | Não use quando |
|---------|------------|----------------|
| implementar agora | Baixo blast radius, evidência clara, escopo autorizado | Toca engine, hook, script ou config sem rodada dedicada |
| adiar | Ideia válida, mas falta gate, owner, métrica ou teste | O problema já causa falha recorrente e tem solução simples |
| não fazer | Risco maior que retorno ou viola fronteira | Há escopo explícito e rollback claro |

---

## Critérios I/O/C/R

| Critério | Pergunta |
|----------|----------|
| Input | A entrada necessária é clara e verificável? |
| Output | O resultado esperado cabe em contrato pequeno? |
| Custo | A mudança reduz custo sem criar manutenção oculta? |
| Retorno | O benefício aparece em fluxo real, não só em teoria? |

---

## Economia de implementação

Economia de implementação é uma dimensão transversal; não cria uma 14ª
superfície. Antes de aplicar uma heurística, classifique o plano econômico:

| Plano | Alvo | Regra de evidência |
|-------|------|--------------------|
| `factory` | Maquinaria e ativos declarativos internos da Elpis | Política validada na codebase Elpis |
| `product` | Código e sistemas produzidos pelos departamentos | Exige benchmark próprio; não herda automaticamente regras da fábrica |
| `projection` | Entregáveis externos governados por Zeno | Exige benchmark próprio e preserva contrato de saída externa |

### Matriz de economia

| Critério | Pergunta |
|----------|----------|
| necessidade | Isso precisa existir? |
| reuse | Já existe ativo ou padrão equivalente? |
| native | A plataforma atual já cobre? |
| dependency | Exige nova dependência? |
| vocabulary | Introduz alias ou tradução evitável? |
| contract | Preserva comportamento, segurança, gates, evidência, ownership e handoff? |
| parity | Preserva superfícies derivadas necessárias aos runtimes? |
| net_complexity | O saldo de linhas, arquivos, dependências, hooks, superfícies, contexto, manutenção, risco e carga cognitiva é positivo? |
| replacement | Há substituição concreta, equivalente e verificável? |
| reversibility | A redução é reversível e segura? |

### Vereditos econômicos

| Veredito | Use quando |
|----------|------------|
| manter | O ativo já está enxuto ou a estrutura realiza contrato necessário |
| reduzir | A mesma função e os mesmos contratos cabem em forma comprovadamente menor |
| substituir | Uma superfície existente ou nativa entrega equivalência com menor custo total |
| adiar | Falta evidência, benchmark do plano ou estratégia segura de transição |
| rejeitar | A redução ameaça contrato, paridade, segurança ou cria custo líquido maior |

### Regras de adjudicação

- Cada conceito, input, enum ou nível usa um termo canônico. Alias exige termo
  canônico, justificativa, consumidores, owner e estratégia de depreciação ou permanência.
- Finding de redução aponta path/linha, estrutura atual, substituição concreta,
  equivalência funcional e impacto esperado.
- Menor diff só vence quando preserva comportamento, segurança, quality gates,
  output contracts, evidência, rastreabilidade, paridade, ownership e handoff.
- Command Claude, mirror Codex, prompts derivados, task, DEFINE e registros de
  runtime não são duplicação acidental sem prova de equivalência.
- Defaults, modos, resume/checkpoints, protected scope e metadata não são código
  morto sem prova de ausência de consumidor ou substituição equivalente.
- Auditor de complexidade é consultivo. Nenhuma recomendação é aplicada
  automaticamente; todo finding é adjudicado contra arquitetura e fontes canônicas.
- Ausência de redução segura é resultado válido: manter o ativo enxuto.

**Evidência de decisão:** no piloto `factory`, o baseline encontrou 2 findings
válidos, 0 falsos positivos e 12 linhas seguras com 163,75 tokens de review. O
review especializado acrescentou 1 finding válido exclusivo, repetiu 2, gerou
4 falsos positivos e consumiu 376,5 tokens. Esses números justificam a política
manual e consultiva; não constituem benchmark universal da Elpis.

---

## Critérios de risco

| Risco | Sinal | Decisão provável |
|-------|-------|------------------|
| Baixo | Só KB/doc local | implementar agora |
| Médio | Task/workflow/script read-only | adiar até gate claro |
| Alto | Hook, config global, engine, MCP write | não fazer sem rodada dedicada |

---

## Como reavaliar

1. Reabra a superfície em [surfaces](../concepts/surfaces.md).
2. Atualize evidência por path/linha ou ID.
3. Registre o que mudou em I/O/C/R.
4. Se virar rotina, promova de KB para task/workflow.
5. Se tocar hook/script/command, exigir checkpoint explícito.

---

## Exemplo

| Proposta | Classificação | Decisão |
|----------|---------------|---------|
| Criar KB `token-economy` | `kbs`, `documentation` | implementar agora |
| Criar hook RTK Codex | `hooks`, `terminal` | não fazer |
| Criar auditor read-only | `scripts` | adiar |
| Criar command dedicado sem demanda comprovada | `commands` | adiar |

## Ver também

- [Superfícies](../concepts/surfaces.md)
- [Output contracts](output-contracts.md)
- [CLI-first](cli-first.md)
