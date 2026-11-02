# Organização sem organograma

> **Propósito**: o que a Palantir mostra sobre organização e o que ela não
> prova, por que a Orison não importa Echo, Delta e Dev nem cargos, como a
> exceção e a memória de decisão usam o que já existe, e por que nada disso
> muda canon antes do Gate B.
>
> **Confiança**: 0.75
>
> **Fonte**: `~/Palantir/conversao/dr-10.md`, F-GC-10-01, F-GC-10-02,
> DC-GC-10-014, DC-GC-10-015, DC-GC-10-018, DC-GC-10-020, a tabela I/O · Cost ·
> Return e a adjudicação final (Bloco II, FECHADA em 29-10-2026 por aprovação
> Founder com adversarial Opus incorporado; captura de 29-10-2026); GP-10-001 do
> KIT-10 e da DR-10 bruta (`~/Palantir/fontes/kits/dr-10.md`,
> `~/Palantir/fontes/drs/dr-10.md`)
>
> **Validado em**: 02-11-2026

---

## Visão geral

A Palantir sustenta mecanismos de alocação de decisão por produto, contrato,
plataforma e liderança; a arbitragem cotidiana entre campo e produto é
parcialmente UNKNOWN. Daí a regra: registrar decisões e as suas autoridades, não
cargos. Não copiar a cultura de flatness como regra de poder.

Linguagem: Audit, outcome e reuse são CANDIDATO no Léxico; plataforma e os
nomes Echo, Delta e Dev (REJEITADO) aparecem só citando a Palantir.

---

## O conceito

### Os findings

- **F-GC-10-01:** o overlap Echo/Delta/Dev facilita a execução, mas não revela
  árbitro universal; GP-10-001 aberto.
- **F-GC-10-02:** Class F e CRO/CLO mostram estrutura formal, não delegações
  cotidianas.

### As decisões

- **DC-GC-10-014 · No Echo/Delta/Dev Org Chart** (DESCARTAR · N/A): importar
  cargos e hierarquia da Palantir sem tamanho e risco que justifiquem aumenta
  custo. Reabre só quando uma função indelegável saturar e a DR-12 comprovar.
- **DC-GC-10-015 · Reasoned Exception and Decision Memory** (ADAPTAR ·
  REFINAR): usar o Doctrine Exception Gate, o Promotion Log e o Action Contract
  existentes; a DR-11 consolida memória, sem criar workflow paralelo (na
  fonte, sem qualificador; a conversão lê Execution Workflow).
- **DC-GC-10-018 · B2G Still Deferred** (ADIAR · N/A): traces governamentais
  explicam autoridade e contrato; não iniciar prospecção pública antes do
  gatilho da DR-08 e da DR-12.
- **DC-GC-10-020 · No Canon Edits Before Gate B** (CONVERTER · MANTER):
  decisões analíticas fechadas neste Gate; implementação de processos,
  contratos, workflows (na fonte, sem qualificador: Operational e Execution
  Workflows) e Elpis permanece separada.

### GP-10-001 · árbitro campo × produto

Lacuna da bruta ("Maiores incertezas"), com confiança UNKNOWN no KIT-10: quem
arbitra a disputa diária entre campo e produto na Palantir não aparece em fonte
pública. É lacuna referenciada pela DR-10, não ID próprio do Gate; nada aqui a
preenche.

### I/O · Cost · Return (resumo da fonte)

| Unidade         | Output verificável                   | Return / limite         |
| --------------- | ------------------------------------ | ----------------------- |
| Decision Rights | owner, executor, checagem, registro  | decisões menos órfãs    |
| Release         | mudança testada e ativada            | custo de divergência    |
|                 | legitimamente                        | visível                 |
| Action          | execução e reconciliação conforme    | outcome só validado     |
|                 | contrato                             | pelo cliente            |
| Continuity      | pausar, continuar ou escalar sem     | evitar SUSTAIN fictício |
|                 | autoridade nova                      |                         |
| Productization  | promoção ou rejeição com rationale   | reuse não é lucro       |
|                 |                                      | presumido               |

Na fonte, cada linha tem também input e custo (atenção Founder; QA, janela e
backward compatibility; humano, IA, rollback e audit; contingência e
disponibilidade; custos futuros de manutenção).

---

## Na Elpis

Leitura da conversão, não da fonte:

- **DC-GC-10-020 governa a conversão inteira.** As tasks e o cartão deste
  domínio avaliam desenhos, evidências e lacunas; não implantam a política
  organizacional descrita. Cada resultado separa regra vigente herdada (por
  exemplo, a DC-GA-056), critério candidato (herança de tier,
  `unavailability_mode`) e pendência futura (DR-11 a 14).
- DC-GC-10-015, nos ativos existentes: o Doctrine Exception Gate roda na
  `tasks/conselho/doutrina/tratar-excecao.md`; o "Promotion Log" corresponde ao
  trace da `testar-promocao` e ao `artefatos/registro-de-ativos.md`; o Action
  Contract, à `testar-action-contract`. A memória consolidada é da DR-11.
- DC-GC-10-018: a DR-08 está fechada na origem e a conversão dela para a Elpis
  está pendente por decisão do Nobel; o gatilho B2G continua o da origem.

---

## Referência rápida

| Pergunta                                         | Resposta                 |
| ------------------------------------------------ | ------------------------ |
| Criar cargos Echo, Delta ou Dev?                 | Não (DC-GC-10-014)       |
| Quem arbitra campo × produto na Palantir?        | UNKNOWN (GP-10-001)      |
| Novo log de decisões agora?                      | Não; DR-11 consolida     |
| Prospectar governo?                              | Não (DC-GC-10-018)       |
| Esta KB muda processo ou contrato?               | Não (DC-GC-10-020)       |

---

## Relacionados

- [Competência, execução e verificação](competencia-e-execucao.md) — a lista no
  lugar do organograma
- `kb/conselho/doutrina/concepts/doutrina-como-decisao.md` — exceção à
  doutrina
- `kb/campo/funcoes/concepts/sistema-de-campo.md` — as funções de campo
