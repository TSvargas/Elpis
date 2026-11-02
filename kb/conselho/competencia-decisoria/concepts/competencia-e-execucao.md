# Competência, execução e verificação

> **Propósito**: por que a Orison registra decisões materiais com competência,
> executor, verificador, registro, fallback e sustentação, em vez de desenhar
> organograma; por que função, execução e authority são coisas distintas; e
> quando a verificação precisa ser independente.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-10.md`, MAP-GC-10-A, F-GC-10-05 a 08,
> F-GC-10-12, DC-GC-10-001, DC-GC-10-002, DC-GC-10-006, DC-GC-10-017,
> DC-GC-10-019 e PG-GC-10-01 (Bloco II, FECHADA em 29-10-2026 por aprovação
> Founder com adversarial Opus incorporado; captura de 29-10-2026)
>
> **Validado em**: 02-11-2026

---

## Visão geral

A regra central da DR-10: uma lista fechada de decisões materiais, cada uma com
owner, executor, verificação independente quando necessária, fundamento,
fallback e gatilho de separação, substitui um organograma prematuro. A Orison
concentra execução em Founder + Elpis; a legitimidade se distribui entre a
Orison e o cliente conforme a competência de cada decisão. Autoridade é
contrato e competência, não posse de ferramenta.

Linguagem: outcome, adoption e Audit são CANDIDATO no Léxico; authority é
TRADUZIDO (Authority Stack, DR-03).

---

## O conceito

### MAP-GC-10-A · Decision Rights Minimum

Sete perguntas por decisão material, na ordem da fonte:

```txt
1. QUAL DECISÃO? problema, objeto, risco e consequência
2. DE QUEM É A COMPETÊNCIA?
   • Orison: Founder ou delegado legítimo (produto, caixa, técnica)
   • Cliente: semântica, acesso, operação, aprovação, adoção e outcome
   • Terceiro qualificado: quando lei/contrato/risco exigir
3. QUEM EXECUTA? Founder, Elpis ou colaborador/externo sob escopo
4. QUEM VERIFICA? independente quando risco e rights exigirem
5. QUAL REGISTRO? proposta, evidência, decisão, rationale, data, owner
6. O QUE OCORRE NA AUSÊNCIA / FALHA? pause, continue ou escalate
7. QUEM SUSTENTA? lifecycle técnico e econômico explícito
```

Dono de função não é necessariamente dono de decisão; quem mede o outcome não o
valida unilateralmente.

### Os findings

- **F-GC-10-05:** o principal do cliente legitima acesso, semântica, operação,
  adoção e validação de outcome.
- **F-GC-10-06:** o Founder pode centralizar a aprovação Orison, nunca absorver
  a autoridade do cliente; accountability não se atribui à Elpis por ser
  ferramenta.
- **F-GC-10-07:** autoaprovação é modo de falha em empresa de uma pessoa,
  especialmente quando altera risco alto.
- **F-GC-10-08:** duas chaves derivam de rights, risco e competência, não do
  fato de um botão ter duas etapas.
- **F-GC-10-12:** sem decisor, registro e fallback, uma operação "flat" só
  esconde fila e risco Founder.

### As decisões

- **DC-GC-10-001 · Decision Rights List First** (CONVERTER · ADICIONAR):
  catalogar decisões materiais, owner, executor, verificador e fallback como
  entrada para a DR-11; não criar organograma.
- **DC-GC-10-002 · Function ≠ Executor ≠ Authority** (CONVERTER · REFINAR):
  acúmulo funcional permitido; competência do cliente não se delega por
  proximidade nem por credencial.
- **DC-GC-10-006 · Independent Check, Not Universal Dual Signoff** (ADAPTAR ·
  REFINAR): quando risco ou Authority Contract exigirem verificação separada, o
  Founder não pode ser a única pessoa a executar e aprovar; verifica o cliente
  ou terceiro qualificado, conforme a competência. Não vale para toda
  alteração.
- **DC-GC-10-017 · Admissibility Remains Open** (CONVERTER · MANTER):
  classificar decisões de aceitar ou recusar cliente sem preencher o slot
  ADMISSIBILITY do Gate A (DC-GA-025).
- **DC-GC-10-019 · Rights Are Not Tool Access** (CONVERTER · MANTER): poder
  escrever via Elpis não cria APPROVE ou ADMIN nem autoridade do cliente.

### PG-GC-10-01 · Material Decision Gate

Sete perguntas, resumidas: de quem é a decisão (Orison, cliente ou terceiro);
há owner legítimo e executor designado sem confundir funções; qual contrato,
critério ou versão, direito de decisão e risk tier; precisa de verificação
independente e de quem, segundo a competência real; qual output, audit e
rationale, e como se registra exceção ou recusa; o owner está disponível e há
fallback válido; qual o custo de execução e de SUSTAIN ao Founder. Falha: não
presumir aprovação pela Elpis nem pelo Founder no domínio do cliente. Execução
em `tasks/conselho/competencia-decisoria/testar-decisao-material.md`; cartão em
`artefatos/templates/competencia-decisoria/decisao-material.md`.

As sete perguntas da MAP-A e as sete do PG-01 não são as mesmas: a MAP descreve
o registro de uma decisão, o gate a testa.

---

## Na Elpis

Leitura da conversão, não da fonte:

- A lista de decisões é **entrada analítica para a DR-11**, não registro
  oficial nem fonte de authority (DC-GC-10-020). Preencher o cartão não nomeia
  owner, não concede direito e não aprova decisão.
- O envelope de authority de cada agente da Elpis já separa execution
  principal, rights e scope (DC-GA-057); a DC-GC-10-019 o confirma: o agente
  propõe, a conversa principal executa, o Nobel aprova.
- A regra de risco por tier da Action continua a da DC-GA-056
  (`release-e-action.md`).

---

## Referência rápida

| Pergunta                                       | Resposta                    |
| ---------------------------------------------- | --------------------------- |
| Desenhar organograma da Orison agora?          | Não (DC-GC-10-001)          |
| Quem tem acesso tem authority?                 | Não (DC-GC-10-019)          |
| Founder executa e aprova uma alteração de alto | Precisa de verificador      |
| risco que exige segregação?                    | independente (DC-GC-10-006) |
| Toda mudança exige duas assinaturas?           | Não (F-GC-10-08)            |
| A Elpis valida outcome do cliente?             | Não (F-GC-10-05)            |

---

## Relacionados

- [Release e Action](release-e-action.md) — o tier nasce na Action
- [Indisponibilidade](indisponibilidade.md) — a pergunta 6 da MAP-A
- `kb/engenharia/ontologia/concepts/authority.md` — Authority Contract (DR-03)
