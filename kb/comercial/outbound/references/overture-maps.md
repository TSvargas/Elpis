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
formato de 14 posições, com pontuação removida. O vínculo exige o mesmo
município e nome normalizado igual à razão social ou à fantasia, ou prefixo em
palavras inteiras com 5 ou mais caracteres ("localiza" casa "localiza servicos
prime"; "estacionamento" não casa "park show estacionamento"). UF divergente
descarta o lugar. Nome exato pontua 100 com CEP e endereço, 90 com CEP, 85 com
endereço e 70 com os 5 primeiros dígitos do CEP. Prefixo pontua 90, 80 e 75, sem
a regra de 5 dígitos. Confiança alta a partir de 90. Empate retorna `AMBIGUO`.
Resultados sem evidência voltam como `SEM_CASAMENTO` ou `CNPJ_AUSENTE`. A
confiança da origem é separada da nota de casamento. Opt-out remove a entrada
correspondente. Telefone da Receita no mesmo município também prova: 100 com
nome exato, 95 com prefixo e 85 sem nome. Com nome, o número precisa ser de
menos de 5 empresas; sem nome, exclusivo da empresa. Em 21-11-2026, 400 CNPJs
ativos de pequeno e demais porte de Joinville, Curitiba, Campinas e Goiânia
casaram 69 vezes (17%), 42 com site e 38 com prova por telefone. Sem o telefone
eram 53 (13%); só com nome exato, 32 (8%). Em 20 casamentos só por telefone, 17
eram a mesma empresa ou sua marca e 3 pareciam outro negócio do mesmo número.

Cada saída bem-sucedida inclui `atribuicao`. Preserve ao exportar. Atribuição à
Overture Maps Foundation e aos fornecedores da linha, com o aviso de que a
Orison recortou e normalizou os dados. As licenças por fonte estão nas páginas
oficiais. Para redistribuição de contribuição Foursquare, inclua a licença
Apache 2.0 e o NOTICE integral aplicável ao arquivo ou à documentação da API.

Fontes: [catálogo STAC](https://stac.overturemaps.org/catalog.json),
[schema Places](https://docs.overturemaps.org/schema/reference/places/place/),
[licenças e atribuição](https://docs.overturemaps.org/attribution/#places) e
[NOTICE Foursquare](https://opensource.foursquare.com/places-notice-txt/).
