# Apify para descoberta complementar

> Fonte: decisões 1A e 2A do Nobel em 20-11-2026, decisão 2A de 19-11-2026,
> tabela de preço da Apify e schema de entrada publicados pelo actor.

Use quando a base cadastral e a Overture deixarem lacuna relevante de cobertura,
nota ou contagem de avaliações. Conta própria da Orison no Free, com US$ 5
mensais de crédito. O Google Maps Scraper cobra US$ 4 por mil lugares no Free e
US$ 0,00005 pelo início tarifável. A tarifa de US$ 1,50 por mil lugares é a da
coluna Business. Confira plano, ciclo e titularidade na ativação. No binding
`apify-locais`, o ceiling segue PENDENTE.

```bash
python3 scripts/comercial/apify.py validar
python3 scripts/comercial/apify.py validar --online
python3 scripts/comercial/apify.py buscar-locais --categoria 'Metalúrgica' --municipio 'São Paulo' --uf SP --limite 30 --orcamento-usd 0.20
python3 scripts/comercial/apify.py consultar-execucao --run-id RUN_ID
python3 scripts/comercial/apify.py obter-resultados --run-id RUN_ID
```

`validar` informa o saldo local, as reservas e a contagem de execuções sem ID. A
opção `--online` verifica autenticação e actor, sob o guarda. A busca retorna
`locais[]` quando concluída ou um `run_id` para monitoramento. O modo padrão
espera até 60 s para lotes de até 50. `--modo async` retorna a execução sem
esperar. Consulte até estado terminal e obtenha resultados quando `SUCCEEDED`. A
repetição da consulta em até 30 dias reutiliza cache compatível com o limite.
`--forcar-atualizacao` pode fazer nova execução dentro dos tetos, depois de
encerrar e coletar a anterior.

O POST ao actor fixo usa `searchStringsArray`, `locationQuery`,
`maxCrawledPlacesPerSearch` e `language=pt-BR`. Enriquecimento de contatos,
leads, redes, detalhes e avaliações fica desligado. `maxItems` acompanha o
limite de itens no POST. A Apify aplica `maxItems` ao modelo pay-per-result.
Para este actor pay-per-event, o teto do fornecedor é `maxTotalChargeUsd`. O
livro-razão SQLite reserva o teto efetivo antes do POST, com US$ 0,50 de máximo
por execução e US$ 4,50 no mês UTC e na janela móvel de 31 dias. Com a tarifa
atual, cabem até 124 lugares por execução. O custo é reconciliado com
`usageTotalUsd` terminal. POST incerto mantém a reserva e bloqueia outra
tentativa da mesma consulta. Use o console para a reconciliação pelo responsável
se faltar o ID. Operações fora do teto ficam reservadas.

A saída é deduplicada por `place_id`. Mantém os campos da empresa, a nota e a
contagem agregada. Avaliações, nomes de avaliadores e e-mails nominais ficam
fora da projeção e do cache. A oposição é conferida de novo ao ler o cache.
Prossiga para [sites corporativos](sites-empresas.md) com o campo `site`, quando
disponível.

Fontes: [plano Free](https://apify.com/pricing),
[preço do actor](https://apify.com/compass/crawler-google-places/pricing),
[schema de entrada](https://apify.com/compass/crawler-google-places/input-schema),
[execuções API v2](https://docs.apify.com/api/v2/actors-runs-post).
