# Demanda e prova social

> **Propósito**: o que a DR-07 não entrega (um método de outbound ou inbound
> para a Orison), como testar canais com experimento local e quando a prova
> social passa a valer.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-07.md`, F-GC-07-09, F-GC-07-11,
> F-GC-07-14, MC-GC-07-10, DC-GC-07-002, DC-GC-07-019, MAP-GC-07-E e PG-GC-07-07
> (Bloco II, fechada após revisão Founder + Opus; captura de 18-10-2026)
>
> **Validado em**: 29-10-2026

---

## Visão geral

A evidência pública da Palantir (papéis de vendas, bootcamps, eventos, relações
executivas) não identifica CAC por canal, reply rate, meeting rate, win rate nem
payback. A DR-07 não entrega outbound ou inbound auditável para a Orison
(F-GC-07-11): Predictable Revenue, FSS e outras metodologias são fontes
distintas a pesquisar e testar, e o funil não se deduz de headcount Palantir.
Geração de demanda continua um problema próprio.

Métricas de marketing não bastam para alocar, mas medir canal e etapas continua
necessário para chegar a aquisição repetível; a restrição econômica imediata é o
tempo escasso do Founder (F-GC-07-14).

Linguagem: outcome é CANDIDATO; Account é TRADUZIDO (unidade comercial).

---

## O conceito

### Demanda

- **DC-GC-07-002 · Demand Generation remains its own problem** (TESTAR ·
  REFINAR): a Palantir não fornece método auditável de outbound ou inbound para
  PMEs. Predictable Revenue e FSS entram como fontes complementares a auditar,
  com experimentos locais de canal, sem canonizar playbook aqui.

### MAP-GC-07-E · Channel Evidence Boundary (reproduzido da fonte)

```text
PALANTIR PUBLIC EVIDENCE
sales roles + bootcamps + events + executive relationships
          ↓ does NOT identify
channel CAC · reply rate · meeting rate · win rate · payback

ORISON CHANNEL WORK
external methodology (Predictable Revenue / FSS etc.)
          +
small observed local experiments
          ↓
evidence-based channel choice
```

### PG-GC-07-07 · Channel Experiment Gate

Para qualquer método externo proposto, seis perguntas: qual mecanismo específico
é alegado; em qual tipo de conta e problema, no mercado brasileiro; qual custo e
esforço controlável por contato; qual métrica por etapa e intervalo de
observação; qual critério objetivo para continuar, adaptar ou interromper; e se
a prospecção preserva abordagem ética, privacidade e dados acessíveis
legitimamente. Benchmarks internacionais não entram como taxa esperada. Execução
em `tasks/comercial/venda/testar-canal.md`.

### Prova social

- **F-GC-07-09:** prova social exige primeiro um outcome crível. Referrals,
  cases e reputação podem reduzir o custo de confiança depois; antes disso não
  são forecast confiável.
- **MC-GC-07-10 · Referenced Trust / Social Proof** (TESTAR · ADICIONAR): case
  real com autorização do cliente vira prova social ou referral, com pequeno
  esforço reputacional e possível aumento de reply ou closing, sem atribuição
  causal herdada da Palantir.
- **DC-GC-07-019 · Evidence-based Social Proof** (TESTAR · ADICIONAR): cases e
  referrals só com resultado sustentado e autorização do cliente; medir a
  contribuição de cada origem de demanda.

---

## Na Elpis

Leitura da conversão, não da fonte. Esta KB guarda só a DR-07; CRM e automação
complexos seguem ADIAR na DR e são handoff da DR-11, o que não impede pesquisar
nem criar inteligência de demanda. Material visual de casos com outcome real foi
handoff da DR-09, recebido em 30-10-2026: caso e referência só com outcome
medido e autorização (DC-GC-09-009, F-GC-09-06), produção em série esperando o
gatilho da DC-GC-09-015, e toda peça pela `testar-peca` (`kb/comercial/design/`).

### Porta para as pesquisas de demanda

Direção do Nobel em 29-10-2026: as pesquisas de inbound e outbound convencionais
(primariamente Full Sales System, o "FSS" da DC-GC-07-002, e Predictable
Revenue, além de outras fontes) vão alimentar agentes e ativos de demanda. Em
30-10-2026 ele pôs à frente de todas o The Behaviour Ops Manual, base de
conhecimento e de execução para comercial e vendas; a ordem e o estado estão em
`../index.md`, seção "Bases comerciais externas". Nenhuma é corpus Palantir nem
unidade do Gate, e todas entram assim:

1. **Pesquisa:** evidências, fontes, limites e hipóteses ficam no workspace da
   pesquisa, sem IDs Palantir e sem virar conteúdo da DR-07.
2. **Conhecimento estável:** entra pela camada de criação num domínio próprio de
   demanda, irmão de `venda` em `comercial`, quando o Nobel decidir a fronteira;
   a proveniência fica por método, com confiança declarada.
3. **Experimento:** cada método passa pela `testar-canal` antes de rodar.
   Aprovar o desenho não prova eficácia nem autoriza envio ou acesso; pesquisa
   bibliográfica não é experimento.
4. **Ativos executáveis:** passam pela classificação e pelos gates da criação.
   Agente novo exige função, recorrência e contexto próprios, nunca espelho de
   cargo (DC-GC-07-018, DC-GA-110); a profundidade da automação passa pela
   Codifiability Frontier (DR-05); integração exige registro, authority e
   credential ceiling (DC-GA-098), inclusive para leitura no Apollo ou no
   e-mail; escrita externa exige Action Contract.

O que a DR-07 já fixa para esses ativos: nenhuma taxa esperada vinda de
benchmark (MAP-GC-07-E); prova social só com outcome e autorização
(DC-GC-07-019); prospecção ética, privada e com dados legítimos (PG-GC-07-07);
medição por etapa e por origem (F-GC-07-14); nenhuma semântica imposta ao
cliente (MAP-GC-07-B). A DR-09 acrescenta: toda peça diz o estágio da prova
(DC-GC-09-005); demo sempre rotulada, nunca experimento sem rótulo
(DC-GC-09-006); voz externa proporcional à prova, sem prometer outcome antes do
checkpoint (DC-GC-09-012). A skill `apollo-cli` existente não é integração
admitida e não dispensa o gate.

---

## Referência rápida

| Pergunta                                   | Resposta                    |
| ------------------------------------------ | --------------------------- |
| A Palantir ensina o funil da Orison?       | Não (MAP-GC-07-E)           |
| Posso usar a taxa de um benchmark externo? | Não como taxa esperada      |
| Case antes do primeiro outcome?            | Não é prova social          |
| Medir canal ainda importa?                 | Sim, por etapa e por origem |

---

## Relacionados

- [Economia da conta](economia-da-conta.md) — o custo da prospecção em horas
- [Descoberta consultiva](descoberta-consultiva.md) — depois do contato
