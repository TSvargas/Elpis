# Overture Maps Places

> Fonte: decisões 1A e 2A do Nobel em 20-11-2026, catálogo STAC, schema Overture
> v2.0.0 e licenças do tema Places.

`overture-lugares-publico` implementa a primeira fonte de locais, junto à base
cadastral da Receita. A carga usa o campo `latest` do STAC e fixa o release no
caminho do GeoParquet público. O tema Places eliminou `categories` em setembro
de 2026. Use `taxonomy.primary`, `hierarchy`, `alternates` e `basic_category`,
disponível desde outubro de 2026.

```bash
python3 scripts/comercial/lugares.py atualizar
python3 scripts/comercial/lugares.py buscar --nome 'Metal Ágil' --municipio 'São Paulo' --categoria steel_mill --limite 20
python3 scripts/comercial/lugares.py casar CNPJ_1 CNPJ_2
```

`atualizar` retorna `ATUALIZADA` ou `JA_ATUALIZADA`, com release e contagens.
`--forcar` recarrega o release atual. Bbox nacional e endereço com país BR
definem o recorte. Lugares sem endereço BR declarado ficam fora. O timer
versionado checa semanalmente e a carga publica o DuckDB e os metadados juntos.
Para amostra, passe `--diretorio` antes de `atualizar`, em caminho distinto do
padrão, e informe `--amostra-municipio` e quatro coordenadas em `--bbox`.

`buscar` devolve `locais[]`. Os filtros informados são cumulativos. A categoria
usa o identificador do schema. `casar` devolve `casamentos[]` por CNPJ em
formato de 14 posições, com pontuação removida. O vínculo compara nome
normalizado com razão social e fantasia, município e evidência de CEP ou de
logradouro, número e UF. A nota 100 indica CEP e endereço, 90 indica CEP e 85
indica endereço com UF. Empate retorna `AMBIGUO`. Resultados sem evidência
voltam como `SEM_CASAMENTO` ou `CNPJ_AUSENTE`. A confiança da origem é separada
da nota de casamento. Opt-out remove a entrada correspondente.

Cada saída bem-sucedida inclui `atribuicao`. Preserve ao exportar. Atribuição à
Overture Maps Foundation e aos fornecedores da linha, com o aviso de que a
Orison recortou e normalizou os dados. As licenças por fonte estão nas páginas
oficiais. Para redistribuição de contribuição Foursquare, inclua a licença
Apache 2.0 e o NOTICE integral aplicável ao arquivo ou à documentação da API.

Fontes: [catálogo STAC](https://stac.overturemaps.org/catalog.json),
[schema Places](https://docs.overturemaps.org/schema/reference/places/place/),
[licenças e atribuição](https://docs.overturemaps.org/attribution/#places) e
[NOTICE Foursquare](https://opensource.foursquare.com/places-notice-txt/).
