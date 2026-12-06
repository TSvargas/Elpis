# Meta Ads — adaptador de inbound

Propósito: referência de transporte para mídia paga da Orison. Confiança: 0.85
na ajuda capturada; operação autenticada não validada. Revisão: 10-11-2026.
Fonte: CLI instalada meta-ads 1.1.0, Python 3.13/uv;
[distribuição oficial](https://pypi.org/project/meta-ads/).

## Versão e inventário

72 ajudas locais, zero erro, hashes e filhos anunciados reconciliados; nenhuma
consulta de conta. Executável meta; wrapper meta-ads injeta variável genérica
META_ADS_ACCESS_TOKEN por secret-run e não foi executado. Não usar esse wrapper
para a Orison sem comprovar conta/credencial. Metadados públicos indicavam
1.3.1; guia do repositório anterior citava 1.2.0. Escopo testado permanece 1.1.0, sem upgrade.

Inventário cobre raiz, ads, auth, auth status e 14 famílias de ads:
adaccount/page para identidade e ativos; campaign/adset/ad/creative para
estrutura; insights/guidance/study para análise; dataset para mensuração;
catalog/product-feed/product-item/product-set para comércio. Delete,
administração, catálogos, upload de públicos e mutações de dataset ficam fora do
recorte. Auth status não é teste seguro de identidade: não o executar para
inspecionar valores. Não presumir paridade de famílias com tools do MCP.

## Uso futuro e sintaxe

Antes de cada chamada, exigir binding meta-inbound-orison com conta e ceiling
comprovados. META_ADS_ORISON_TOKEN é apenas nome candidato, não segredo
instalado. Secret-run deve injetar a referência mapeada para ACCESS_TOKEN apenas
no processo necessário. Não ler ou imprimir environment, token, credential store
ou debug. Não herdar AD_ACCOUNT_ID/BUSINESS_ID de outro cliente; passar alvo
explícito. A configuração segura de runtime ainda está pendente; comandos abaixo
são formas de ajuda, não permissão nem instrução de executar sem esse preparo.

```sh
meta --output json ads --ad-account-id CONTA adaccount get CONTA
meta --output json ads --ad-account-id CONTA campaign list
meta --output json ads --ad-account-id CONTA insights get --since INICIO --until FIM --limit LIMITE
meta --output json ads --ad-account-id CONTA campaign create --name NOME --objective OBJETIVO --status PAUSED
meta --output json ads --ad-account-id CONTA campaign get ID
meta --output json ads --ad-account-id CONTA campaign update ID --status PAUSED
```

Consultar ajuda local para adset/ad/creative e flags de cada entidade. A criação
acima omite orçamento de campanha e não é plano de produção. A ajuda distingue
orçamento de campanha, de conjunto e compartilhamento; não transformar defaults
CBO/Advantage+ em doutrina. API exige valores inteiros monetários: verificar
moeda/unidade e conversão por código antes de propor orçamento. --fields
solicita campos da API, não funciona como sanitizador genérico de segredos.

Insights default retorna no máximo 50 linhas; verificar cobertura e paginação
antes de afirmar total. Paginação remota, retries e idempotência não foram
testados. Tool desconhecida, 401/403 ou divergência de schema interrompem; 429
respeita instrução do servidor. Escrita incerta sempre reconcilia antes de
retry.

## CLI, MCP e isolamento

CLI cria campanhas pausadas por default, mas aceita ACTIVE; exigir PAUSED na
preparação e ler de volta. PAUSED não é DRAFT. O MCP da conta de cliente externo está conectado
segundo Nobel e não pertence à Orison. Não consumir, reautenticar, remover,
alterar permissões ou testar esse servidor. MCP Orison futuro exige entrada,
consentimento, alvo e validação próprios após criação da BM. O login MCP não
instala credencial da CLI. Nenhum hook ou enforcement novo foi instalado aqui.

## Fontes de limites e lacunas

Catálogo: artefatos/contracts/PLANOS_SERVICOS.yaml. Não há saldo, quota ou
tarifa observados da Orison. Em 10-11-2026, documentação primária retornou 429
ou login:
[visão geral](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-cli/ads-cli-overview),
[configuração](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-cli/setup/configuration),
[limites API](https://developers.facebook.com/docs/marketing-api/overview/rate-limiting/),
[AI connectors](https://www.facebook.com/business/news/meta-ads-ai-connectors).
Beta gratuito citado historicamente pelo cliente externo não foi confirmado como preço
atual. Não preencher acesso, quota ou custo desconhecidos com ilimitado/0.

## Proveniência e teste de promoção

Inspiração: repositório anterior, revisão 35e323a; agentes trafego/performance,
workflows/sessao-meta.yaml, tasks/planejar-sessao-meta.md e
exportar-insights-meta.md, kb/meta-ads/concepts/efeito-das-escritas.md,
kb/gestao-de-trafego/concepts/leitura-de-performance.md e guia
integracoes/meta-ads. Foram entendidos plano, gates e reconciliação; nenhum
código ou conteúdo foi copiado diretamente. Conta, marca, público, thresholds,
CTWA e Trello ficam lá.

Trace de testar-promocao: evidência local, sem segundo contexto real executado;
invariantes candidatos e Orison plausível, ainda sem BM. Decisão keep local para
os artifacts do repositório anterior; tooling interno novo autorizado pelo Nobel, sem alegar
Domain Pattern ou promoção universal. Manutenção interna é do arquiteto-ativos;
nenhum novo dever contratual com o cliente foi assumido.
