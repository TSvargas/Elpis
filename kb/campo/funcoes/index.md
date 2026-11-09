# Funções de campo

> **Propósito**: o Field System da Orison, vindo da DR-05 do Gate A: quais
> funções fecham um deployment, o que pertence ao cliente, ao humano Orison e
> ao sistema Orison, quanto do trabalho se codifica, como o aprendizado de
> campo se acumula e quando vira capability compartilhada, e quando o cliente
> opera o loop.
>
> **Fonte**: `~/Palantir/conversao/dr-05.md` (fechada no Gate A em 30-09-2026
> após revisão Founder + adversarial; edição de 01-10-2026; Notion
> `3eb78d0d08598133a2aec2332504d9c9`). Canon na Ontology em código: pendente.
>
> **Validado em**: 21-10-2026

---

## Pergunta que a DR responde

Qual é a menor combinação de funções humanas, institucionais e sistemáticas
capaz de fechar um deployment, aprender com ele e acumular leverage, sem
transformar a Orison em consultoria artesanal nem fingir que software
substitui legitimidade institucional?

Função da unidade na fonte: converter Forward Deployed Engineering de uma
coleção de cargos Palantir numa topologia funcional Orison, em que realidade
do cliente vira understanding, representation, build, production, adoption e
learning, e aprendizado local pode, seletivamente, virar capability
compartilhada.

A resposta da DR: `Elpis = FDE` não sobrevive. A Orison precisa de field
intelligence, engineering e Productization; essas funções podem ser
combinadas entre o Founder, outros humanos e a Umbrella, mas nenhum sistema
substitui os decision rights institucionais do cliente. O maior output é a
boundary `CLIENT × ORISON HUMAN × ORISON SYSTEM`; o maior princípio econômico,
codificar o suficientemente entendido; o maior mecanismo de aprendizado,
separar `L1 learning → L2 deployment artifact → L3 reuse → L4
productization`; o maior corte de complexidade, recusar uma organização
FDE/DS/Product copiada antes de workload real. Nenhuma página canônica de
Projetos, Product, Elpis/Umbrella, Tático ou Controladoria foi alterada pela
DR.

Registro de fechamento na fonte: aprovada na revisão Founder; revisão
adversarial incorporada (removida qualquer possibilidade de a Orison ocupar
função institucional órfã; client operational ownership separado de technical
maintenance ownership; decisão Founder sobre manutenção customer-specific
registrada como input vinculante da DR-06). MAP-GA-05-C e PG-GA-05-04
governam a leitura de Projetos daqui em diante.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                              | O que cobre                                    |
| ------------------------------------ | ---------------------------------------------- |
| `concepts/sistema-de-campo.md`       | Field System, três funções, MAP-GA-05-A/B      |
| `concepts/cliente-humano-sistema.md` | MAP-GA-05-C, Field Function Coverage, ceiling  |
| `concepts/codificabilidade.md`       | Codifiability Frontier A–E, Codifiability Gate |
| `concepts/aprendizado-de-campo.md`   | L1–L4, Tacit → Explicit Gate                   |
| `concepts/promocao-seletiva.md`      | Reuse × Productization × promotion, MAP-F      |
| `concepts/operacao-pelo-cliente.md`  | Operating Maturity, Customer Enablement Gate   |

### Referências

| Arquivo                | O que cobre                                     |
| ---------------------- | ----------------------------------------------- |
| `quick-reference.md`   | DC-GA-091 a 112, gates, Simplicity Gate da DR   |
| `abertos-na-origem.md` | Hipóteses, tensões, lacunas, adiados, recebidas |

Cartões: `artefatos/templates/implantacao/` (`actor-coverage`, seção
"Funções de campo", e `field-learning-record`).

---

## Ordem de carregamento

| Nível             | Arquivos               | Quando usar                    |
| ----------------- | ---------------------- | ------------------------------ |
| **Básico**        | `quick-reference.md`   | Primeira consulta              |
| **Intermediário** | o concept do tema      | Antes de aplicar um gate da DR |
| **Avançado**      | `abertos-na-origem.md` | Ao conduzir um loop real       |

---

## Uso por agente

| Agente                | Arquivos primários                | Quando carrega                 |
| --------------------- | --------------------------------- | ------------------------------ |
| `revisor-implantacao` | quick-reference, concept e cartão | Em toda task de gate da DR-05  |
| `revisor-arquitetura` | `promocao-seletiva`               | Em `testar-promocao`, de campo |
| `ontologista`         | `cliente-humano-sistema`          | No credential ceiling          |

---

## Linguagem

Termos do programa usados neste domínio, com o estado no Léxico capturado em
19-10-2026 (`~/Palantir/fontes/lexico/`). CANDIDATO é termo do Gate ainda sem
tradução aprovada: vale como linguagem de análise, não como canon. NÃO TRADUZIDO
aparece só como texto da fonte.

| Termo                       | Estado        | Uso aqui                                                                            |
| --------------------------- | ------------- | ----------------------------------------------------------------------------------- |
| FDE                         | TRADUZIDO     | Field System; aposentado, só citado                                                 |
| promotion                   | TRADUZIDO     | Selective Promotion                                                                 |
| Productization              | TRADUZIDO     | Consolidação de obrigações                                                          |
| self-sufficiency            | TRADUZIDO     | Client Operational Ownership                                                        |
| core                        | TRADUZIDO     | Shared Mechanism · Shared Capability · Domain Pattern, conforme o escopo; só citado |
| workflow                    | TRADUZIDO     | Operational ou Execution, sempre qualificado                                        |
| Action, authority           | TRADUZIDO     | Como na DR-03                                                                       |
| AI FDE                      | CANDIDATO     | Não é prova de redução de staffing                                                  |
| reuse, lifecycle ownership  | CANDIDATO     | Linguagem de análise                                                                |
| adoption, operator, SME     | CANDIDATO     | Do lado do cliente                                                                  |
| outcome, production         | CANDIDATO     | Como na DR-04                                                                       |
| capability                  | NÃO TRADUZIDO | Termo da fonte; não é a capacidade da Elpis                                         |
| agent, evals                | NÃO TRADUZIDO | agent não é o agente da Elpis                                                       |
| Deployment Strategist, FDSE | REJEITADO     | Só como armadilha                                                                   |
| platform                    | REJEITADO     | Só no nome de estado `ORISON-PLATFORM-SUPPORTED`                                    |

Sem entrada no Léxico, ficam como termos da fonte: field, consultative,
codifiability, enablement, invariant, credential ceiling, Operating Maturity.
"Funções" no nome do domínio são funções de campo, não as Functions da
Ontology (DR-03), que ficam em inglês.

---

## Dependências externas

- `kb/campo/implantacao/` — o deployment lifecycle (DR-04) onde os gates desta
  DR rodam.
- `kb/conselho/doutrina/` — o Human Work Accumulation Test (DR-01) que vem
  antes do Codifiability Gate.
- `kb/engenharia/arquitetura/` — a promoção de origem interna (DR-02).
- `kb/engenharia/ciclo-de-vida/` — o gate final de promoção e o stewardship
  técnico customer-specific formalizado (DR-06).
- `kb/engenharia/ontologia/` — Authority Contract e credential ceiling.
- Handoffs da DR-05 e a recepção nas DRs de destino:
  `artefatos/conversao/dr-05.md`.
