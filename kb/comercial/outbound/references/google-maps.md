# Google Places

Localiza e confere uma conta-alvo já identificada. Parta de razão social ou
fantasia e município/UF do cadastro. O binding `google-maps-places` está
PENDENTE de credenciamento e validação do projeto dedicado da Orison.

## Operações e franquias mensais

| Perfil       | Campos por lugar                                       | Text Search            | Place Details          |
| ------------ | ------------------------------------------------------ | ---------------------- | ---------------------- |
| `ids`        | `id`                                                   | IDs Only, sem cobrança | IDs Only, sem cobrança |
| `pro`        | `id`, `displayName`, `businessStatus`, `googleMapsUri` | Pro, 5.000             | Pro, 5.000             |
| `enterprise` | `id`, `nationalPhoneNumber`, `websiteUri`              | Enterprise, 1.000      | Enterprise, 1.000      |

`buscar` usa `POST /v1/places:searchText` com prefixo `places.` na máscara e uma
página. `detalhar` usa `GET /v1/places/{id}`. Ambos usam `ids` por padrão e
devolvem só campos da máscara. A API cobra pelo campo de maior nível na máscara.
Confira os SKUs e franquias vigentes no credenciamento. Escolha Pro quando o
status ou a identificação complementar forem necessários. Enterprise exige
concessão do Nobel por uso, registrada em `--referencia-concessao`.

```sh
secret-run GOOGLE_MAPS_API_KEY -- python3 scripts/comercial/locais.py buscar 'EMPRESA, MUNICÍPIO UF'
secret-run GOOGLE_MAPS_API_KEY -- python3 scripts/comercial/locais.py detalhar PLACE_ID
python3 scripts/comercial/locais.py uso
```

## Quota e estado

O contador local em `$XDG_STATE_HOME/orison/places` ou
`~/.local/state/orison/places` reserva por SKU antes de cada tentativa, no mês
de faturamento do fuso `America/Los_Angeles`. Os SKUs Pro e Enterprise param em
4.500 e 900 respectivamente, somados ao uso externo ao contador. O operador
informa `--uso-externo-maximo N` com evidência de limite mensal do mesmo SKU nos
outros consumidores da conta de faturamento, incluindo outros hosts ou
contadores. Use zero só com exclusividade comprovada. Sem dado confiável, opere
`ids` dentro da quota técnica. Um alerta de orçamento é uma notificação.

Interrompa em 403, 429, divergência de SKU ou contador indisponível. Uma
resposta perdida já é tentativa registrada e exige conciliação antes de repetir.
Use `uso` e o painel de faturamento. Preserve o diretório de estado durante o
mês e considere seu consumo no painel se o contador precisar ser reconstituído.
O teto de taxa do projeto complementa a reserva mensal local.

## CRM

Confirme que o ID corresponde ao estabelecimento do CNPJ. A task `registrar-crm`
grava somente o dado Google `place_id` no campo da conta, via
`crm.py registrar-conta --google-place-id`, sob o binding próprio do CRM. Nome,
status, links, telefone, site e demais dados do Google são transitórios. Use
atribuição Google na exibição conforme a política. Nominatim está adiado.

Fontes da ficha de 20-11-2026 e documentação oficial.
[Campos e SKUs](https://developers.google.com/maps/documentation/places/web-service/data-fields),
[franquias globais](https://developers.google.com/maps/billing-and-pricing/pricing),
[quota por método](https://developers.google.com/maps/documentation/places/web-service/usage-and-billing),
[políticas e atribuição](https://developers.google.com/maps/documentation/places/web-service/policies).
