# TestSprite — testes de aplicações

Fonte: TestSprite 0.16.0, documentação versionada e inventário da rodada
`abstrair-cli-testsprite-261123`, de 23-11-2026. Ficha aprovada pelo Nobel em
01-12-2026: HTTPS direto, três leituras, workspace próprio, projeto sintético e
metadados. O parecer de planos aceito nessa data é MEDIR; não autoriza compra.

TestSprite é a rota primária de testes de aplicações por decisão do Nobel.
Playwright ou equivalente local é rota secundária planejada em rodada própria,
ainda não construída. Esta V1 prepara a conexão; não executa nem gera testes.

## Transporte e contrato da V1

`scripts/engenharia/testes-aplicacoes.py` usa só biblioteca padrão Python e
`http.client.HTTPSConnection` com host `api.testsprite.com`, porta 443, TLS
padrão e timeout de 15 segundos. Os métodos são GET; não aceita URL, host,
projeto, perfil, proxy, payload ou opções extras por argumento. O processo
consumidor limpa overrides de ambiente antes do transporte.

| Operação                | Rota da fachada        | Projeção permitida                                 |
| ----------------------- | ---------------------- | -------------------------------------------------- |
| `identificar-workspace` | `/api/cli/v1/me`       | `userId`, `keyId`, `org.id` como `orgId`, `scopes` |
| `listar-projetos`       | `/api/cli/v1/projects` | Só o projeto atestado: `id`, `orgId`               |
| `listar-testes`         | `/api/cli/v1/tests`    | `id`, `projectId` do projeto atestado              |

As listagens usam `pageSize=100`; testes acrescentam `projectId` atestado.
`nextToken` alimenta apenas `cursor` codificado na mesma rota. São no máximo dez
páginas por operação e 64 KiB por resposta. Cursor repetido, ID duplicado ou
limite de páginas devolvem pendência, sem anunciar lista completa. Outros
projetos visíveis não entram na saída. Nomes, títulos, etapas, código, URLs,
plano, saldo e dados pessoais são descartados.

O contrato foi conferido estaticamente no pacote distribuído 0.16.0:
`dist/lib/response-schemas.js` (`ME_RESPONSE_SCHEMA`, `ME_IDENTITY_SCHEMA`,
`CLI_PROJECT_LIST_SCHEMA`), `dist/commands/auth.d.ts` (`MeResponse`),
`dist/commands/test.d.ts` (`CliTest`) e chamadas de listagem em
`dist/commands/project.js` e `dist/commands/test.js`. `/me` pode omitir `org`, e
projeto pode omitir `orgId`; nessas condições a V1 recusa a atestação. O campo
`activeOrg.workspace` descreve estado de billing, não um ID de workspace.
`org.id` precisa corresponder ao workspace atestado pelo Nobel. Não inferir
vínculo apenas de nome, saldo, query enviada ou membership geral.

Identidade compara usuário, ID da chave, vínculo `org.id` e conjunto exato
`read:me`, `read:projects`, `read:tests`. Escopos mais amplos não passam.
Projetos com ID aprovado precisam de `orgId` correspondente. Cada teste precisa
de `projectId` correspondente. Lista vazia não prova esse vínculo e fica
inconclusiva. Não há campo de vínculo adicional inventado nem fallback remoto.
Compatibilidade real, handshake e entitlement da fachada continuam PENDENTES.
Não foi encontrado OpenAPI público ou compromisso de estabilidade no universo do
inventário. Mudança de fachada exige revisão do contrato e dos gates.

## Falhas e ausência de escrita

O status é lido antes do corpo. Todo redirecionamento 300–399 é recusado, sem
ler `Location` nem abrir segundo destino. 401, 403 e 404 têm erro tipado; 429
preserva `Retry-After` imprimível de até 128 caracteres. Nenhum desses casos
dispara retry ou usa a CLI como alternativa. Excesso de tamanho, resposta
inválida, timeout e divergência de alvo também devolvem PENDENTE. Corpo bruto e
detalhes sensíveis de exceção não são emitidos.

A CLI original foi descartada para autenticação nesta rodada: o ensaio do
inventário observou preservação de `x-api-key` entre origens. O adaptador usa
esse cabeçalho apenas no host fixo e recusa todos os 3xx. O ensaio offline e a
suíte com transporte falso não comprovam isolamento do runtime ou ativação.

Upload, criação de projeto, geração, execução, reteste, túnel, agenda, CI,
cancelamento, billing e downloads não têm rota nesta versão. Leituras de
conteúdo e URLs retornadas não são seguidas. Futuro reteste de proibições requer
versão identificável, resultado, evidência por ID e prova de replay estrito;
auto-heal não demonstra repetição da mesma verificação. Escrita futura com
resultado ambíguo exige reconciliação por ID antes de qualquer novo disparo.

## Credencial e autoridade

Binding `testsprite-orison`: `ceiling: PENDENTE`, `validated: null`, runtime
inicial `claude`, steward `arquiteto-ativos`. A variável é `TESTSPRITE_API_KEY`,
entregue somente ao consumidor por `secret-run`. Item proposto:
`TestSprite Orison — leitura de testes`, por nome. O atestado protegido proposto
fica em `/etc/orison/engenharia/testsprite-orison.toml`. Chave, arquivo e
consumidor não foram provisionados nesta construção.

`identificar-workspace` exige concessão do Nobel por uso. As outras duas
operações são leituras após ativação. Guarda, atestado e entradas antecedem a
injeção. A chave dedicada deve conter somente os três escopos. Emissão reduzida,
role, validade, isolamento e alcance real continuam PENDENTES. Se só houver
chave ampla, devolver ao Nobel para decisão específica. Não transportar as
exceções de Resend ou Hostinger para este binding.

Antes de ativar, provar consumidor e atestado protegidos, separação do Execution
Principal e impossibilidade de contorno por CLI, REST, MCP, perfil, cofre ou
`secret-run` direto. O script versionado no workspace não oferece sozinho essa
barreira. `OK` técnico ou HTTP 200 não mudam o contrato.

## Conteúdo, custo e próximas etapas

Aplicação de cliente exige DPA antes, previsão no contrato e delegação própria.
Nenhum conteúdo de cliente entra nesta V1. Dados visíveis no alvo, PRD, OpenAPI,
fixtures, login de teste, DOM, vídeo e logs podem alcançar a nuvem nas rotas
futuras. Túnel para localhost não torna o processamento local. Retenção do
histórico do produto não comprova eliminação de todos os dados.

Plano, saldo real, acesso por plano ao HTTPS direto, geração, retries,
dependências e teto total de gasto continuam PENDENTES. A tag cita 0,5 crédito
por caso frontend e 0,2 por backend, sem validar tarifa ou saldo da conta. Não
usar esses números para liberar lote nem ampliar plano. Nova etapa exige
conteúdo, operação e orçamento aprovados, com custo e limites conferidos.

## Fontes e continuidade

- [Documentação oficial v0.16.0](https://github.com/TestSprite/testsprite-cli/blob/v0.16.0/DOCUMENTATION.md)
- [Índice oficial](https://docs.testsprite.com/llms.txt)
- [Chaves do workspace](https://docs.testsprite.com/web-portal/admin/api-keys)
- [Fontes de projeto](https://docs.testsprite.com/web-portal/setup/project-sources)
- [Pattern da conta própria](../patterns/verificar-aplicacao-orison.md)

A task `tasks/engenharia/seguranca/validar-conexao-testes-aplicacoes.md`
reconcilia as três leituras com o atestado e entrega recibo sanitizado. Chave,
titularidade, host, projeto e leituras reais pertencem a credenciar e ativar,
com o Nobel, sem reabrir aprovação já registrada da construção.
