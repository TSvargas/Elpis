# Funções de campo — referência rápida

> **Atualizado**: 21-10-2026
>
> **Fonte**: `~/Palantir/conversao/dr-05.md` (Gate A, fechada em 30-09-2026)

---

## Decisões da DR-05

- **DC-GA-091** (ADAPTAR/ADICIONAR) FDE vira função, não cargo.
- **DC-GA-092** (ADAPTAR/SUBSTITUIR) `Elpis = FDE` substituído por Field System.
- **DC-GA-093** (CONVERTER/ADICIONAR) Three Functions v0.
- **DC-GA-094** (CONVERTER/ADICIONAR) Client × Human × System Boundary.
- **DC-GA-095** (ADAPTAR/ADICIONAR) Codifiability Frontier v0, classes A–E.
- **DC-GA-096** (ADAPTAR/REFINAR) Maximizar codificação, não substituição.
- **DC-GA-097** (CONVERTER/REFINAR) Access, meaning, authority, adoption: cliente.
- **DC-GA-098** (CONVERTER/ADICIONAR) Credential Ceiling.
- **DC-GA-099** (CONVERTER/ADICIONAR) Field Learning é output do deployment.
- **DC-GA-100** (ADAPTAR/ADICIONAR) Learning Levels v0, L1–L4.
- **DC-GA-101** (CONVERTER/REFINAR) Reuse ≠ Productization ≠ Promotion.
- **DC-GA-102** (ADAPTAR/ADICIONAR) Promotion Candidate Gate v0.
- **DC-GA-103** (CONVERTER/REFINAR) Specificity legítima permanece local.
- **DC-GA-104** (CONVERTER/ADICIONAR) Tacit→Explicit deliberado.
- **DC-GA-105** (ADAPTAR/ADICIONAR) Self-Sufficiency = Client Operational Ownership.
- **DC-GA-106** (ADAPTAR/ADICIONAR) Operating Maturity v0.
- **DC-GA-107** (ADAPTAR/ADICIONAR) Productization mede leverage.
- **DC-GA-108** (ADAPTAR/ADICIONAR) Field→Core exige traces Orison próprios.
- **DC-GA-109** (ADIAR) Staffing FDE/DS/Product fixo.
- **DC-GA-110** (DESCARTAR) Agent classes espelhando FDE/DS/Product.
- **DC-GA-111** (ADIAR) Product Council ou promotion ceremony universal.
- **DC-GA-112** (ADAPTAR/REFINAR) Technical Maintenance Boundary (Founder).

Linguagem: FDE é TRADUZIDO (Field System) e só citado; reuse, adoption,
operator e lifecycle ownership são CANDIDATO; capability é NÃO TRADUZIDO.

---

## Gates e onde rodam

| Gate                                | Task                                             |
| ----------------------------------- | ------------------------------------------------ |
| PG-GA-05-01 Field Function Coverage | `testar-atores`, com o Actor Coverage            |
| PG-GA-05-02 Codifiability           | `avaliar-trabalho-humano`, depois do PG-GA-01-04 |
| PG-GA-05-03 Tacit → Explicit        | `testar-aprendizado`                             |
| PG-GA-05-04 Promotion Candidate     | `testar-promocao`, origem de campo               |
| PG-GA-05-05 Customer Enablement     | `testar-operacao-cliente`                        |
| PG-GA-05-06 Field→Core Evidence     | `testar-promocao`, trace no registro             |

O credential ceiling (DC-GA-098) roda no `testar-authority` e no registro de
integrações (`artefatos/contracts/INTEGRATION_CONTRACTS.yaml`).

---

## Decisões frequentes

| Situação                                       | Faça                                           |
| ---------------------------------------------- | ---------------------------------------------- |
| Função do cliente sem pessoa, ou a Orison nela | Blocker; a Orison não a preenche               |
| Atividade repetida, vamos automatizar          | Codifiability Gate por parte; A/B é candidata  |
| Atividade exige authority ou relação           | D/E: humano ou instituição, tooling assiste    |
| Insight de campo                               | Tacit → Explicit; interpretação não vira regra |
| Artifact usado em dois clientes                | Reuse; não é Productization nem promotion      |
| Gate de promoção passou                        | PROMOTION CANDIDATE; owner é da DR-06          |
| Cliente opera a rotina                         | CLIENT-OPERATED; manutenção técnica fica       |
| Credencial maior que a delegação               | Ceiling VIOLADO, inclusive em leitura          |

---

## Simplicity Gate da DR-05

- **DESCARTAR**: job titles FDE/DS/Delta/Product; `Elpis = FDE` literal;
  zero-human deployment; field pod de quatro pessoas; auto-productization
  depois de N repetições; reusable artifact = product; self-sufficiency = zero
  support; agent classes espelhando o organograma Palantir.
- **ADIAR**: staffing fixo; contratação "FDE"; Product Council ou RFC
  universal; thresholds rígidos de recurrence; knowledge infrastructure
  (DR-11); economics do residual humano (DR-12); organização formal das três
  funções (DR-10).
- **CONVERTER/ADAPTAR AGORA**: field work = delivery + information
  acquisition; three functions; Client × Human × System; Codifiability
  Frontier; Tacit → Explicit; field learning; promoção seletiva; reuse ≠
  Productization; client operational ownership; credential ceiling.

---

## Não faça

- Criar agente ou cargo por analogia a FDE, Deployment Strategist ou Product.
- Contar a Elpis, ou alguém da Orison num cliente externo, como dono de
  access, meaning, authority ou adoption.
- Tomar classe A/B como aprovação de automação, ou repetição como promoção.
- Registrar interpretação não validada como regra compartilhada.
- Tomar CLIENT-OPERATED como transferência de schema, Functions e Actions.
- Usar AI FDE ou capability claims como evidência de redução de staffing.

---

Concepts em `concepts/`, abertos em `abertos-na-origem.md`, cartões em
`artefatos/templates/implantacao/`, mapa em `artefatos/conversao/dr-05.md`.
