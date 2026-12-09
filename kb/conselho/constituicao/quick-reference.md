# Constituição — referência rápida

> **Atualizado**: 25-10-2026
>
> **Fonte**: `~/Palantir/conversao/dr-00.1.md` (Gate A, fechada em 19-09-2026;
> versão pós-Closure de 01-10-2026) e regras do Gate (captura de 11-11-2026 do
> Gate A fechado em 01-10-2026) em `~/Palantir/conversao/gate-a.md`

---

## Decisões da DR-00.1

- **DC-GA-001 · Resultado como produto** (CONVERTER/MANTER). Tecnologia é meio;
  o produto é mudança operacional mensurável.
- **DC-GA-002 · Unidade causal** (CONVERTER/ADICIONAR). Loop = causal; conta =
  comercial; contrato = jurídico.
- **DC-GA-003 · Quatro lentes** (CONVERTER/ADICIONAR). Doutrina/seleção,
  técnico-operacional, humano-organizacional, econômico-institucional. Não criar
  quatro departamentos por analogia.
- **DC-GA-004 · Organismo como loop longitudinal** (ADAPTAR/REFINAR). Problema →
  deployment → runtime governado → reconciliation → adoption → outcome →
  feedback → SUSTAIN · DEEPEN · LEARN.
- **DC-GA-005 · Structural Claim Gate** (CONVERTER/ADICIONAR). Descrição →
  Execução → Resultado → Adversarial antes de canonizar.
- **DC-GA-006 · Complexity Budget** (ADAPTAR/ADICIONAR). Função → mínimo que a
  preserva; complexidade extra exige problema real, benefício e owner.
- **DC-GA-007 · Categoria econômica da Orison** (ADIAR/N/A). Não forçar produto,
  serviço ou engenharia operacional; gatilho em
  [abertos-na-origem.md](abertos-na-origem.md).
- **DC-GA-008 · Conhecimento versionado** (ADAPTAR/ADICIONAR). Durante o Gate,
  decisão e hipótese materiais guardam estado, data, origem e status
  epistemológico; lifecycle completo na DR-11.
- **DC-GA-009 · Organismo empresarial** (ADAPTAR/REFINAR). Metáfora só onde há
  mecanismo observável.

### Decisões do Closure Check

- **DC-GA-141** (ADAPTAR/REFINAR) Três ramos: SUSTAIN, DEEPEN, LEARN.
- **DC-GA-142** (ADAPTAR/REFINAR) Productization = consolidação de obrigações.
- **DC-GA-143** (CONVERTER/ADICIONAR) Stewardship ≠ Authority.
- **DC-GA-144** (ADAPTAR/REFINAR) Boundary funcional Ontology em código/Umbrella.
- **DC-GA-145** (ADIAR) Atribuição física de runtime.
- **DC-GA-146** (CONVERTER/REFINAR) Reconciliation constitucional no runtime.
- **DC-GA-147** (CONVERTER/ADICIONAR) SUSTAIN é o ramo da recorrência.

Mapa mestre, veredito e invariantes em `concepts/arquitetura-transversal.md` e
`concepts/invariantes-transversais.md`.

---

## Decisões frequentes

Adoption e outcome são CANDIDATO no Léxico: termos do Gate, sem tradução Orison
aprovada (seção Linguagem do `index.md`).

| Situação                                | Faça                                        |
| --------------------------------------- | ------------------------------------------- |
| Propor camada, agente ou mecanismo novo | `/task:testar-simplicidade`                 |
| Declarar um mecanismo pronto            | `/task:verificar-completude`                |
| Levar afirmação arquitetural ao canon   | `/task:testar-afirmacao`                    |
| Atribuir resultado a um mecanismo       | Evidência no loop (unidade causal primária) |
| Mecanismo calcula ou propõe uma mudança | Authority separada antes de Action          |
| Mudança entrou no sistema               | Ainda falta Adoption antes de Outcome       |
| Outcome alcançado                       | SUSTAIN, DEEPEN e LEARN são ramos paralelos |
| Decisão é ADIAR                         | Registre o gatilho objetivo de reabertura   |
| Decisão é DESCARTAR                     | Registre a razão e a premissa de reabertura |
| Classificar um mecanismo                | Eixo A e Eixo B, nunca misturados           |

---

## Os dois eixos

- **Eixo A** (mecanismo): CONVERTER · ADAPTAR · ADIAR (com gatilho) · TESTAR ·
  DESCARTAR (com razão).
- **Eixo B** (Orison atual): MANTER · REFINAR · ADICIONAR · SUBSTITUIR · REMOVER
  · N/A.

Definições em [concepts/metodo-do-gate.md](concepts/metodo-do-gate.md).

---

## Não faça

- ❌ Importar estrutura só porque existe na Palantir — complexidade sem problema
  pagador.
- ❌ Rejeitar mecanismo só porque ainda não existe na Orison.
- ❌ Converter nomenclatura antes de estabilizar boundary e função.
- ❌ Usar a Orison incompleta como adversário fictício.
- ❌ Canonizar hipótese elegante como verdade operacional.
- ❌ Tratar Productization como pré-condição para expansão.
- ❌ Dar mecanismo como completo só porque existe tecnicamente.
- ❌ Usar a metáfora de organismo no lugar de causalidade ou medição.

---

## Links rápidos

- [Loop causal](concepts/loop-causal.md) — MAP-GA-00.1-A e os três ramos
- [Abertos na origem](abertos-na-origem.md) — hipóteses, lacunas, ADIAR e
  Closure; textos aprovados em `~/Palantir/conversao/`
