# Decompor um Objetivo

> **Propósito**: Receita para transformar um objetivo estratégico em plano executável aplicando os frameworks Orison — Pareto para focar, Decomposição para estruturar.
> **Confiança**: 0.78 — derivado dos [Frameworks de Decisão](../concepts/frameworks-decisao.md) (conhecimento estabelecido); receita ainda não testada em produção
> **Validado em**: 2026-06-21

---

## Quando usar

- Um objetivo estratégico precisa virar sequência de ação
- Há mais frentes possíveis do que recurso para tocá-las
- Antes de alocar esforço — para garantir que ele vai para a alavanca, não para o que é fácil

---

## Implementação

### Passo 1 — Isolar a alavanca (Pareto 5 níveis)

Antes de decompor qualquer coisa, achar o vetor crítico. Não decompor um objetivo que não é a alavanca — seria estruturar esforço sem retorno.

### Passo 2 — Validar o vetor (I/O/C/R)

Quantificar o vetor escolhido nas quatro dimensões. Se o Retorno não é mensurável, declarar — não seguir como se fosse.

### Passo 3 — Decompor em níveis

```text
ESTRATÉGICO  → o objetivo (o "porquê" e o resultado-alvo)
   │  [Quality Gate: o vetor está validado por I/O/C/R?]
TÁTICO       → as Tarefas (frentes de trabalho que entregam o objetivo)
   │  [Quality Gate: cada tarefa tem dono e critério de pronto?]
OPERACIONAL  → as Subtarefas (passos concretos de cada tarefa)
   │  [Quality Gate: cada subtarefa é verificável?]
```

### Passo 4 — Marcar Quality Gates e Retroalimentação

- **Quality Gate** entre cada nível: critério objetivo de passagem. Não avança quem não passa.
- **Retroalimentação**: definir o ponto onde o resultado real volta e ajusta o plano. Decomposição sem retroalimentação é plano cego.

---

## Configuração / Parâmetros

| Parâmetro | Padrão | Descrição |
|-----------|--------|-----------|
| Profundidade Pareto | até 5 níveis | Quantas vezes reaplicar 80/20 até o vetor crítico |
| Gate mínimo | 1 por transição de nível | Critério objetivo entre Estratégico→Tático→Operacional |

---

## Exemplo de uso

**Objetivo:** "Aumentar o faturamento no trimestre."

```
Pareto → a alavanca é reativação de clientes inativos (maior retorno/custo),
         não captação nova.
I/O/C/R → Input: lista de inativos; Output: reativações; Custo: esforço de
          contato; Retorno: MRR recuperado. Mensurável. ✓
Decomposição:
  Estratégico: recuperar MRR de inativos
   [Gate: vetor validado ✓]
  Tático: (1) segmentar inativos por valor; (2) sequência de reativação
   [Gate: cada tarefa tem dono e critério de pronto]
  Operacional: redigir abordagem, disparar, medir resposta em 7 dias
   [Gate: subtarefa verificável]
  Retroalimentação: taxa de resposta em 7 dias reajusta a sequência
```

---

## Ver também

- [Frameworks de Decisão](../concepts/frameworks-decisao.md)
- [Aplicar a Voz](aplicar-voz.md)
