---
id: localizar-empresa-places
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/comercial/locais.py
agents: [operador-outbound]
requires_tasks: [tasks/comercial/outbound/validar-conexao-places.md]
kb_domains: [outbound]
effect: write
integrations: [google-maps-places]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Localizar empresa no Google Places

Confere a localização de um estabelecimento identificado e entrega o ID
correspondente quando houver evidência suficiente. A conferência é pontual. A
montagem em lote segue
[`montar-shortlist-outbound`](montar-shortlist-outbound.md).

## Entradas

CNPJ da shortlist, nome da empresa e município/UF do cadastro. Para detalhes,
use um ID candidato e os campos necessários. Pro e Enterprise exigem limite
verificável de uso externo, por SKU, no mês de faturamento.

## Pré-condições

Binding `google-maps-places` validado e com ceiling DENTRO. Registre conta,
perfil e quota. Enterprise exige concessão do Nobel por uso, registrada antes da
tentativa. Sem evidência de uso agregado, restrinja a consulta a `ids`.

## Action Contract

- **Natureza:** escrita de engenharia local incidental e leitura externa.
- **Alvo e mudança:** contador local do SKU e do mês incrementado antes da
  consulta ao Google, dentro da franquia estabelecida.
- **Execution principal:** chave restrita do projeto dedicado da Orison.
- **Right exigido:** READ de Places e EXECUTE do contador, na delegação ativa.
- **Risk tier:** MEDIUM. Uma leitura delimitada pode consumir franquia.
- **Writeback externo:** sim, consumo de quota técnica e de franquia quando
  aplicável. O adaptador usa métodos de leitura do catálogo Places.
- **Execução pelo tier:** Nobel delimita o teto. O worker usa o perfil mínimo e
  registra a concessão por uso para Enterprise.
- **Side effects:** contagem local, quota do projeto e franquia da conta.
- **Postcondition:** reserva precede a tentativa, campos correspondem à máscara
  e o ID é associado somente quando a correspondência é confirmada.
- **Audit:** registre CNPJ, SKU, mês, tentativa e eventual ID no workspace
  autorizado. Trate os demais campos da resposta como transitórios.
- **Reconciliação:** use `python3 scripts/comercial/locais.py uso` e o painel de
  faturamento em caso de falha ou consumo divergente, antes de outra tentativa.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Use
   `secret-run GOOGLE_MAPS_API_KEY -- python3 scripts/comercial/locais.py buscar 'EMPRESA, MUNICÍPIO UF'`.
   Cruze o candidato com a conta e mantenha a ambiguidade aberta se houver
   homônimos.
2. Detalhe um ID com
   `secret-run GOOGLE_MAPS_API_KEY -- python3 scripts/comercial/locais.py detalhar PLACE_ID`.
   Se usar `--perfil pro` ou `--perfil enterprise`, passe
   `--uso-externo-maximo N` comprovado para o SKU. Para Enterprise, passe
   `--referencia-concessao`.
3. Entregue o ID confirmado para `registrar-crm` quando houver autorização de
   escrita. A task do CRM usa `crm.py registrar-conta --google-place-id` e
   comprova por leitura de volta. Os demais dados do Google ficam transitórios.

## Critérios de aceite

- [ ] Tentativas dentro do teto e da delegação ativa.
- [ ] Correspondência do ID confirmada ou ambiguidade registrada.
- [ ] Só o ID é encaminhado para persistência de dados Google no CRM.

## Saída

ID validado para a conta ou lacuna explícita. Quota consumida por tentativa.
