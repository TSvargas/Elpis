---
id: buscar-empresas-cnpj
version: v5
executor: mecanismo
mecanismo: scripts/comercial/cnpj.py
agents: [operador-outbound]
requires_tasks: []
kb_domains: [outbound]
effect: read
integrations: [receita-cnpj-publico]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Buscar empresas por cadastro CNPJ

Busca pontual de cadastros. Para montar uma shortlist de contas, use
[`montar-shortlist-outbound`](montar-shortlist-outbound.md).

## Entradas

Nome, CNAE fiscal principal (ou também secundário com
`--incluir-cnae-secundario`), município/UF, porte, opção pelo Simples Nacional
(`--simples s` ou `n`), capital social mínimo (`--capital-min`), filtro de
matriz (`--somente-matriz`) ou código de natureza jurídica
(`--natureza-juridica`). Aplique os filtros do ICP já autorizado, o limite de
resultados e a competência necessária.

Porte e capital social mínimo não filtram por padrão: a busca só ordena por
porte. Entram como filtro quando o Nobel pedir na rodada, com o recorte
registrado, e nunca valem como juízo de capacidade de pagar (DR-14, Parâmetros
vigentes, item 3, importada por decisão do Nobel; decisão 1A de 25-11-2026).

## Pré-condições

Base publicada adequada ao recorte e à atualidade exigida. Registre lacuna se a
competência publicada estiver indisponível ou defasada.

## Execução

Use `python3 scripts/comercial/cnpj.py buscar` com os filtros da referência
[Receita CNPJ](../../../kb/comercial/outbound/references/receita-cnpj.md). Use
CNPJ para deduplicar estabelecimentos. Confira `truncado` e estreite o filtro se
o retorno exceder o limite. A contagem `estabelecimentos_ativos` considera
apenas estabelecimentos ativos do mesmo CNPJ básico, mesmo com
`--incluir-inativas` na carga. `--simples s` e `--simples n` selecionam opções
explícitas. Se a base não tiver a tabela `simples`, o filtro retorna
`esquema_simples_ausente_recarregue_a_base`. Sem base local ou quando o filtro
exigir recarga, encaminhe à task `atualizar-base-cnpj`. A BrasilAPI atende
somente consulta unitária.

## Critérios de aceite

- [ ] Filtros e competência constam do registro da busca.
- [ ] Resultado traz campos cadastrais, origem e truncamento.

## Saída

JSON cadastral para qualificação no workspace autorizado.
