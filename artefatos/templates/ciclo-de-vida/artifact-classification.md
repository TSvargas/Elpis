# Classificação de artifacts · {contexto}

Cartão da DR-06 (DC-GA-113, DC-GA-115, DC-GA-119, DC-GA-120, DC-GA-122,
PG-GA-06-01, PG-GA-06-03, PG-GA-06-04, GP-GA-038, GP-GA-040). Preenchido pela
`tasks/engenharia/ciclo-de-vida/classificar-artifact.md`; lido pela
`tasks/campo/implantacao/testar-encerramento.md`. Um por contexto material: um
deployment ou um conjunto de ativos internos. Uma entrada por artifact, ou por
grupo quando a mesma classificação vale para todos com evidência. A forma é
local; testa a GP-GA-038 sem encerrá-la.

Valores dos eixos (MAP-GA-06-A):

- **A · papel:** Access/Integration · Representation/State · Logic ·
  Authority/Action · Application/Workflow · Tooling/Deployment
- **B · escopo:** Shared Orison Mechanism · Domain Pattern · Customer
  Instantiation · External Binding · Temporary/Deployment-specific
- **C · lifecycle:** Orison Shared Lifecycle · Orison Domain Lifecycle ·
  Orison Customer-Specific Technical Stewardship · Customer
  Semantic/Operational Authority · External/System Owner · Temporary
  Deployment Owner

## Contexto

- Contexto: {deployment: cliente · loop | ativos internos: conjunto}
- Classificado por / em: {quem} · {DD-MM-AAAA}

## Artifacts

### {Nº} · {artifact ou grupo}

- Paths: {paths ou local}
- Eixo A · B · C: {papel} · {escopo} · {lifecycle}
- Semantic authority: {pessoa · função · NÃO SE APLICA · SEM RESPOSTA}
- Operational authority: {pessoa · função · NÃO SE APLICA · SEM RESPOSTA}
- Mantém tecnicamente: {papel}
- Absorve incompatibilidade e external change: {papel}
- Decide deprecation: {papel}
- Specificity: {A · B · C · D · E · NÃO SE APLICA, com o motivo · SEM
  RESPOSTA} — {destino}
- Binding (PG-GA-06-04): {NÃO SE APLICA · É BINDING · NÃO É BINDING · SEM
  EVIDÊNCIA}; dono do sistema externo: {…}; binding steward: {…}; credencial:
  {nome da variável · nenhuma}
- Stewardship customer-specific (PG-GA-06-03): {NÃO SE APLICA · STEWARDSHIP
  ORISON, ITENS 1–6 RESPONDIDOS · STEWARDSHIP ORISON, SEM RESPOSTA em {itens} ·
  EXCEÇÃO PROPOSTA}; respostas 1–6: {…}; exceção proposta: {não · sim,
  capability e evidência}; obrigação de support e evolution: {…}; sem SLA nem
  preço (DR-12). Obrigatório quando o escopo é Customer Instantiation ou o
  lifecycle é Orison Customer-Specific Technical Stewardship
- Evidência: {paths, contracts, decisões}

Lugar não é evidência: estar num repositório não demonstra escopo nem
lifecycle. Resposta sem evidência fica `SEM RESPOSTA`.

## Decisões de lifecycle ligadas

| Artifact | Cartão de lifecycle ownership | Decisão                                    |
| -------- | ----------------------------- | ------------------------------------------ |
| {Nº}     | {path}                        | {PRODUCTIZE/PROMOTE · STOP STATE · recusa} |

## Proveniência do cartão

- Fontes consultadas: {paths, sistemas, entrevistas}
- Dados fictícios: {NÃO · SIM, quais}
