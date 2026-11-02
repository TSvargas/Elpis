# Competência decisória — abertos na origem

> **Propósito**: o que a DR-10 deixou sem decisão (candidatos, adiados,
> descartados com premissa de reabertura, lacuna GP-10-001), os handoffs, as
> observações sobre a origem e as pendências de unidades anteriores que ela
> recebeu, com o estado declarado na fonte. Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-10.md` (Bloco II, FECHADA em 29-10-2026
> por aprovação Founder com adversarial Opus incorporado; captura de
> 29-10-2026)
>
> **Validado em**: 02-11-2026

O estado de cada item é o declarado na origem. Ele só muda quando uma DR
posterior adjudica o item citando o ID; tratar o tema sem citar o ID não encerra
nada e vira observação. Os handoffs da DR e a recepção nas DRs de destino ficam
também no mapa de conversão (`artefatos/conversao/dr-10.md`). "Observação da
conversão" marca leitura da Elpis, não da fonte.

Linguagem: outcome e Permission são CANDIDATO no Léxico.

## Candidatos

A DR-10 não tem hipóteses HP; três decisões são ADICIONAR (candidato), com
especificação na DR-13 e validação no Gate B. Nenhuma é campo, processo ou
regra vigente na Elpis.

- **DC-GC-10-005 · Impact-Based Risk Inheritance** (ADAPTAR · ADICIONAR,
  candidato): release que altera Actions assume o maior tier relevante entre as
  afetadas. Conceito: `concepts/release-e-action.md`.
- **DC-GC-10-009 · Unavailability Mode by Action** (ADAPTAR · ADICIONAR,
  candidato): `pause | continue_within_delegation | escalate` ex ante, campo
  candidato do Action Contract. Conceito: `concepts/indisponibilidade.md`.
- **DC-GC-10-016 · Escalation / Founder Fallback** (ADAPTAR · ADICIONAR,
  candidato): modo declarado e pessoa ou processo de contingência. Conceito:
  `concepts/indisponibilidade.md`.

## Adiado

### DC-GC-10-018 · B2G Still Deferred

**A: ADIAR · B: N/A.** Gatilho: o da DR-08 e o da DR-12, antes de qualquer
prospecção pública. Os traces governamentais da bruta (TR-10-001 a 005)
explicam autoridade e contrato, não proposta de venda (KIT-10). Observação da
conversão: a DR-08 está fechada na origem e a conversão dela para a Elpis está
pendente por decisão do Nobel; o gatilho cumulativo continua o da origem.

## Descartados, com premissa de reabertura

### DC-GC-10-010 · No Universal Pause

**A: DESCARTAR · B: N/A.** Reabre só para automações que podem esperar.

### DC-GC-10-014 · No Echo/Delta/Dev Org Chart

**A: DESCARTAR · B: N/A.** Reabre só quando uma função indelegável saturar e a
DR-12 comprovar.

## Lacuna

### GP-10-001 · árbitro campo × produto

Quem arbitra a disputa diária entre campo e produto na Palantir não aparece em
fonte pública; confiança UNKNOWN no KIT-10. A DR-10 a mantém aberta
(F-GC-10-01). As outras 16 GP da bruta (GP-10-002 a 017) não sobem ao Gate e
ficam só no insumo.

## Handoffs

Estado na origem: encaminhado. Recebido não significa resolvido.

- **DR-11:** registro mínimo de decisões, dissent e reason, exceções, owner,
  versões, proveniência e consequência; consolidação dos logs existentes em vez
  de nova burocracia. Hoje há o cartão de decisão material, a `tratar-excecao`
  e o registro de ativos.
- **DR-12:** custo-hora Founder e de verificador independente, custo de
  contingência e SUSTAIN, divergência de versões, teto de capacidade. Hoje vale
  a tarifa interna provisória da DR-07.
- **DR-13:** semântica do campo `unavailability_mode`, herança de tier em
  release, verificação independente, permission enforcement e incident
  response.
- **DR-14/Gate B:** adjudicar a efetiva implementação em Elpis, produto,
  contratos e papéis humanos; não alterar canon agora. O parser de cobertura
  não lê esta forma: conferido à mão.

## Observações sobre a origem

Registradas sem corrigir a fonte.

1. **DC-GA-142.** O MAP-GC-10-D diz que a DC-GA-142 citada no parecer "não
   aparece na DR-06 consultada; não tratá-la como norma". A DC-GA-142 pertence
   ao Closure Check (Productization as Obligation Consolidation) e já foi
   recebida na Elpis (`kb/engenharia/ciclo-de-vida/concepts/produtizacao.md`).
   As duas afirmações são compatíveis: a DR-10 consultou a DR-06. Preservam-se
   as referências escolhidas pelo MAP-D (DC-GA-119 e F-GA-06-28); esta
   observação não revoga a recepção do Closure.
2. **Promotion Log.** A DC-GC-10-015 cita um Promotion Log existente. Não há
   ativo com esse nome; o equivalente funcional é o trace da
   `testar-promocao` e o `artefatos/registro-de-ativos.md`. Nenhum log novo foi
   criado.
3. **MAP-B × DC-GC-10-004.** O diagrama resume "cliente define janela de
   entrada"; a decisão condiciona a ativação ao ambiente e aos direitos do
   cliente. A conversão segue a decisão.
4. **workflow sem qualificador.** A DC-GC-10-015 fala em "workflow paralelo" e
   a DC-GC-10-020 em "workflows"; o texto da Elpis qualifica.
5. **Dependências da DR-08.** A DC-GC-10-013 preserva a cláusula de
   propriedade intelectual da DR-08 (DC-GC-08-010 e 011, que atravessam privado
   e público) e a DC-GC-10-018 condiciona B2G ao gatilho dela. A DR-08 cita a
   DR-10 num handoff (`~/Palantir/conversao/dr-08.md`, seção de handoffs):
   separar quem descobre, especifica, compra, fiscaliza e autoriza Action. A
   DR-10 oferece a separação geral de competências, mas não adjudica esse
   handoff; ele fica para a conversão da DR-08.

## Pendências recebidas de unidades anteriores

Recepção temática pela conversão da DR-10: a MAP-GC-10-A e as decisões
pertinentes oferecem mecanismo de explicitação de competência. A origem não
adjudica estes IDs nem comprova os seus gatilhos; permanecem o estado e as
condições originais.

- **DR-05 · HP-GA-029** (decisão nas DR-10/12): segue hipótese; depende de
  workload real e da DR-12. A DR-10 não cria estrutura de funções
  (DC-GC-10-014).
- **DR-05 · handoff DR-10** (organização, staffing e decision rights das
  funções de campo): a DR-10 dá o mecanismo, não staffing; workload e economics
  continuam com a DR-12 (DC-GA-109, `kb/campo/funcoes/`).
- **DR-06 · handoff DR-10** (owners organizacionais de Consultative,
  Engineering, Productization e technical stewardship): sem nomeação de owners;
  o lifecycle owner da promoção continua o papel nomeado por escrito na
  `testar-promocao` (DC-GC-10-013, DC-GC-10-012).
- **DR-07 · handoff DR-10** (funções de prospecting, diagnostic, closing,
  delivery e sustain e economic decision rights): sem nomeação individual de
  responsáveis; hoje o Nobel conduz e o `revisor-comercial` só revisa.
- **DR-09 · handoff DR-10** (responsáveis funcionais por brand, UX, technical
  evidence e aprovação de claim): sem nomeação individual de responsáveis; hoje
  o Nobel decide e o `revisor-design` só revisa.
