# Descoberta consultiva

> **Propósito**: como a Orison chega à proposta: seleção Problem × Account,
> discovery consultivo com sponsor e operador ouvidos, funções comerciais com
> dono sem contratar cargos por analogia, e quem pode dizer o quê.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-07.md`, MC-GC-07-01, MC-GC-07-02,
> F-GC-07-01, F-GC-07-10, F-GC-07-18, CT-GC-07-04, DC-GC-07-003, DC-GC-07-004,
> DC-GC-07-018, DC-GC-07-026, MAP-GC-07-B e PG-GC-07-01 (Bloco II, fechada após
> revisão Founder + Opus; captura de 18-10-2026)
>
> **Validado em**: 29-10-2026

---

## Visão geral

A Palantir mostra por que account selection, contato institucional, discovery
por engenharia e prova de valor importam; a sua retórica anti-sales, porém, não
é desenho de organização: BDR, AE e Deal Team existem, e o diferenciador é a
função consultiva e de engenharia que qualifica e captura realidade
(F-GC-07-10). A Orison converte a venda conduzida por consultoria, não a
proibição de vendedores (CT-GC-07-04). Originação, diagnóstico, closing e
expansão são funções distintas, ainda que hoje estejam na mesma pessoa ou na
Elpis; não se infere contratação de cargo Palantir (F-GC-07-01).

Linguagem: operator é CANDIDATO (user ≠ operator: o operador relevante participa
do loop que altera estado real); Account é TRADUZIDO (unidade comercial);
"função de seleção" é CANDIDATO; admissibilidade é NÃO TRADUZIDO e aparece só
como termo da fonte (ADMISSIBILITY).

---

## O conceito

### Seleção e discovery

- **MC-GC-07-01 · Problem × Account Selection** (ADAPTAR · REFINAR): problema
  observável, acesso potencial e conta com capacidade de pagamento levam à
  seleção para discovery; o custo são horas de qualificação; o retorno, menos
  contas inviáveis. Market Prior sugere mercado; VETO e GRADUAL ficam separados;
  o slot constitucional ADMISSIBILITY continua aberto, sem veto criado por
  improviso. Falha: priorizar por setor, porte ou interesse genérico em IA em
  vez de Problem × Account.
- **MC-GC-07-02 · Consultative Field Discovery** (ADAPTAR · REFINAR):
  interlocutores e a descrição da decisão ou do problema viram framing e mapa de
  stakeholders, com horas do Founder e tooling; o retorno é uma proposta
  relevante, sem confundir discovery com build. O cliente nomeia e valida o seu
  problema e a sua semântica; a Orison interpreta e desafia, não decide por ele.
  Falha: consultoria sem timebox, ou informação sem sponsor nem operador.

### Sponsor, operador e funções

- **DC-GC-07-003 · Consultative-led Acquisition** (ADAPTAR · REFINAR):
  descoberta e framing próximos do contexto executivo e operacional; não
  importar headcount de FDE nem proibir vendedor profissional.
- **DC-GC-07-004 · Sponsor + Operational Coverage** (CONVERTER · REFINAR): o
  business buyer não substitui semantic authority, operational owner nem
  operador do cliente. É mapa institucional, não lista de cargos.
- **F-GC-07-18 / DC-GC-07-026 · Operator Heard Before Proposal** (CONVERTER ·
  REFINAR): ouvir o operador antes da proposta é controle barato de adoption. A
  pré-proposta ouve, com timebox e sem dados ou sistemas reais, ao menos o
  operador que vai executar ou sofrer a mudança, ou registra o motivo objetivo e
  o risco se a conversa não for possível. Um nome na matriz de stakeholders não
  equivale a ouvir o Operational Workflow real; o sponsor não substitui
  evidência de adoption.
- **DC-GC-07-018 · Sales Functions without Premature Headcount** (ADAPTAR ·
  REFINAR): prospecting, discovery consultivo, closing e sustain têm funções e
  owners; não há obrigação de contratar BDR, AE ou FDE, nem de excluir vendedor.

### MAP-GC-07-B · Who Can Say What (reproduzido da fonte)

```text
ORISON HUMAN · diagnosticar, ouvir sponsor E operador, explicar valor
ORISON SYSTEM · assistir e criar mocks neutros, não impor semântica
CLIENTE · valida meaning real após nova elicitação, paga, concede authority/access e adota
ORISON DELIVERY · mede baseline, verifica viabilidade, só então constrói
ORISON TECHNICAL STEWARDSHIP · mantém representação específica sem ganhar decision rights
```

### PG-GC-07-01 · Pre-Sales Scope Gate

Seis perguntas, resumidas: problema nomeado e sponsor com caminho até o economic
buyer; operador ouvido antes da proposta, sem dados de produção, ou motivo,
risco e plano para ouvi-lo antes do build; consequência econômica e capacidade
de pagar plausíveis; próximo passo com output, owner, timebox e horas Founder de
referência; a atividade é diagnóstico, demonstração ou trabalho específico de
cliente; se requer dados reais, credentials ou integração, é trabalho pago,
salvo exceção deliberada. O gate não preenche o slot ADMISSIBILITY. Execução em
`tasks/comercial/venda/testar-pre-venda.md`.

---

## Na Elpis

Leitura da conversão, não da fonte. A seleção continua na
`avaliar-problema-conta` (Selection Gate da DR-01), que vem antes da pré-venda;
a DR-07 não cria score nem critério novo de veto. O `revisor-comercial` só lê e
propõe veredito: não prospecta, não negocia, não fecha nem fala pelo cliente.
Esse é o limite do papel atual, não uma proibição a futuros ativos de demanda
(`demanda-e-prova-social.md`); o MAP-GC-07-B veda impor semântica e substituir o
julgamento e a relação humanos. Sponsor e operador ouvidos na pré-venda não
substituem a cobertura institucional da DR-04 (`testar-atores`), que vem antes
do build.

---

## Referência rápida

| Quem                  | Pode                               | Não pode                      |
| --------------------- | ---------------------------------- | ----------------------------- |
| Orison humano         | diagnosticar, ouvir, explicar      | decidir o problema do cliente |
| Elpis (Orison system) | assistir, testar, mock neutro      | impor semântica ao cliente    |
| Cliente               | validar meaning, pagar, autorizar  | ser substituído pelo sponsor  |
| Delivery Orison       | medir baseline, checar viabilidade | construir antes do checkpoint |

---

## Relacionados

- `kb/conselho/doutrina/concepts/selection-function.md` — a seleção
- [Mock neutro](mock-neutro.md) — a demonstração opcional
- `kb/campo/implantacao/concepts/cobertura-institucional.md` — Actor Coverage
