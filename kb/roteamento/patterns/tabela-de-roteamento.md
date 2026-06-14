# Tabela de Roteamento

> **Propósito**: Mapeamento operacional demanda→executor, com estado atual de cada alvo e o ponto de migração para a 2ª camada.
> **Confiança**: 0.80 — derivado da estrutura departamental Orison e da anatomia do aiox-master; 2ª camada ainda não construída
> **Validado em**: 2026-06-14

---

## Quando usar

- Toda vez que a raiz recebe uma demanda de domínio e precisa identificar o executor-alvo
- Quando a [quick-reference](../quick-reference.md) não resolve o caso por ser ambíguo
- Antes de registrar uma decisão de delegação (a tabela fornece alvo + estado)

---

## Implementação

A tabela tem três colunas de decisão: **tipo de demanda** → **executor-alvo (2ª camada)** → **estado atual**. O estado diz à raiz o que fazer AGORA, e o comentário marca o ponto de migração futura.

| Tipo de demanda | Departamento | Executor-alvo (2ª camada) | Estado atual | Executor temporário |
|-----------------|--------------|---------------------------|--------------|---------------------|
| Planejamento, estratégia, desenvolvimento interno | tatico | `elpisZeno` | 🔴 não existe → **hold** | — (raiz segura) |
| Geração e conversão de leads | aquisicao | `elpisWesker` | 🔴 não existe → **hold** | — (raiz segura) |
| Entrega a cliente, soluções internas | projetos | `elpisSpencer` | 🔴 não existe → **hold** | — (raiz segura) |
| Contábil, financeiro, devops/infra | controladoria | `elpisAlfred` | 🔴 não existe → **hold** | `@devops` para push/MCP (autoridade) |
| Roteamento, governança, condução de workflow | connections | `elpisArk` (a própria raiz) | 🟢 ativo | — (núcleo permanente) |

<!-- PONTO DE MIGRAÇÃO FUTURA:
     Quando elpisZeno/Wesker/Spencer/Alfred forem construídos, trocar a coluna
     "Estado atual" de 🔴 hold para 🟢 ativo e o roteamento passa a delegar de
     fato — SEM mudar o mecanismo de roteamento, só o alvo.
     O elpisAlfred deve casar com os aliases do hook de devops
     (.claude/hooks/enforce-git-push-authority.cjs) para herdar a autoridade de push. -->

### Sequência de decisão

1. Classificar a demanda por tipo (linha da tabela).
2. Ler o executor-alvo e o estado atual.
3. Se 🟢 ativo → delegar para o alvo.
4. Se 🔴 não existe → checar coluna "executor temporário":
   - há executor temporário → usar, registrando que é temporário;
   - não há → **hold**: a raiz executa e marca como dívida da 2ª camada.
5. Registrar a decisão (alvo, estado, saída escolhida) — auditável por I/O/C/R.

---

## Configuração / Parâmetros

| Parâmetro | Padrão | Descrição |
|-----------|--------|-----------|
| `estado-alvo` | `hold` | Estado de cada executor da 2ª camada; vira `ativo` quando o agente é construído |
| `executor-temporario` | `none` | Agente AIOX que cobre a lacuna até a migração; só para casos com autoridade específica |

---

## Exemplo de uso

Demanda recebida: *"Monta a sequência de outbound pra esses 20 leads."*

1. Tipo → geração/conversão de leads → departamento **aquisicao**.
2. Executor-alvo → `elpisWesker`, estado 🔴 não existe.
3. Executor temporário → nenhum específico.
4. Saída → **hold**: a raiz conduz a tarefa por ora, registrando que é dívida do `elpisWesker`.
5. Registro: `{demanda: outbound-20-leads, alvo: elpisWesker, estado: hold, saida: raiz-executa}`.

---

## Ver também

- [Decisão de delegação](../concepts/decisao-de-delegacao.md)
- [Regra de autoridade](../concepts/regra-de-autoridade.md)
