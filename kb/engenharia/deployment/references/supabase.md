# Supabase — pré-checagem de projeto próprio

Fonte: CLI v2.107.0, release de 17-06-2026, commit `73d91d2`; Management API e
PAT granular. Recorte capturado em 23-11-2026, ficha aprovada pelo Nobel em
01-12-2026 na rodada `abstrair-cli-supabase-261123`. A documentação pública de
[Get project][projeto] e [PAT granular][pat] foi reconferida em 01-12-2026.
Construção testada com transporte falso, sem chamada autenticada. Binding
`supabase-deployment`: `ceiling: PENDENTE`, `validated: null`.

## Função e fronteira

`operador-deploy` usa `validar-conexao-deploy` para distinguir projeto,
organização, região e estado antes de operar uma demo própria com Postgres, Auth
e Storage. `publicar-preview` e `diagnosticar-deployment` preservam seus
adaptadores e escopos. Dados de cliente permanecem locais por padrão; hospedagem
externa exige exceção e delegação próprias.

Decisão de 01-12-2026: V1 de leitura por HTTPS direto, projeto Orison existente
em us-east-1 e MANTER Free. Região, plano efetivo e pausa declarada em
21-11-2026 aguardam evidência operacional. Não há autorização implícita para
retomar, provisionar, mudar região ou contratar plano. Limites e parecer de
planos ficam em `artefatos/contracts/PLANOS_SERVICOS.yaml`; reavaliar antes de
uso, alteração de plano ou necessidade de continuidade.

## Única operação executável

```sh
python3 scripts/engenharia/supabase-deployment.py consultar-projeto
```

O comando é a interface de construção. Só poderá operar na conta pelo caminho
controlado aprovado em ativar. Não oferece flags de projeto, organização,
atestado, consumidor, proxy, host, método ou caminho. O guarda por operação e o
atestado são conferidos antes de `secret-run`. A única rota é
`GET https://api.supabase.com:443/v1/projects/{ref}`. O transporte usa
`http.client.HTTPSConnection`, verificação TLS padrão, timeout de 15 segundos e
corpo limitado a 64 KiB. O consumidor limpa o ambiente após receber a variável,
inclusive overrides de TLS e seleção de alvo. Não usa a CLI nem MCP.

O status é lido antes do corpo. Todo 3xx é recusado sem ler `Location` ou fazer
segunda requisição. Os erros 401, 403, 404 e 429 devolvem pendências tipadas;
429 preserva `Retry-After` textual válido. Corpo inválido, excesso de tamanho,
timeout e alvo divergente falham fechados. Não há retry ou fallback automático.
Corpos de erro, headers de autenticação e detalhes de transporte não saem.

Em 200, a projeção tem somente `ref`, `organization_slug`, `name`, `region` e
`status`. Os dois identificadores devem coincidir com o atestado; `id` e
`organization_id` não os substituem. Campos ausentes, tipos inválidos, controle
de terminal e chaves JSON duplicadas são recusados. `INACTIVE` é aceito como
estado de projeto pausado, sem restaurá-lo. `OK` significa leitura conferida do
alvo; não prova alcance, identidade do PAT, disponibilidade ou binding VALIDADO.

## Credencial e atestado

Ativado em 01-12-2026: PAT granular do Nobel no Secrets Manager (área
`engenharia`, roteado em `segredos.toml`), atestado root instalado com `ref` e
`organization_slug` e primeira leitura VALIDADA (Orison, us-east-1,
`ACTIVE_HEALTHY`). O isolamento do Execution Principal foi dispensado pela
decisão 1A do Nobel, como na caixa comercial. O projeto Free volta a pausar
depois de 7 dias sem consulta ao banco; a leitura da Management API não conta
como atividade.

Referência proposta: item `supabase-orison-leitura`, variável
`SUPABASE_ORISON_READ_PAT`, principal `pat:supabase-orison-leitura`. PAT
granular com validade delimitada, restrito ao único projeto próprio atestado,
permissão Project Settings (Read), código `project_admin_read`. Não usar PAT
amplo, service-role, senha Postgres, API Keys, API Key Secrets ou sessão nativa.
O Nobel emitiu o PAT no Free; titular, validade e alcance seguem a declaração
dele na emissão, sem expor valores.

O script propõe `/etc/orison/supabase-deployment.toml`: arquivo regular, dono
root, sem escrita por grupo/outros, sem symlink e com pais igualmente
protegidos. O arquivo foi instalado pelo Nobel em 01-12-2026. O esquema fechado
contém `binding`, `runtime`, `principal`, `item`, `alvo`, `estado`, `ref` e
`organization_slug`. Os valores fixos são `supabase-deployment`, `claude`,
`pat:supabase-orison-leitura`, `supabase-orison-leitura` e
`projeto-supabase:orison`, respectivamente. Os dois identificadores reais entram
apenas em credenciar. Não vêm de argumento ou variável de ambiente. Estado
ausente ou PENDENTE bloqueia a execução.

`VALIDACAO` reserva a primeira leitura à ficha de ativação aprovada pelo Nobel;
`DENTRO` destina-se ao uso após os gates. Nenhum desses marcadores no arquivo
substitui o ceiling do contrato ou confere authority. O caminho concreto do
executor, o consumidor protegido e sua viabilidade na estação permanecem
PENDENTES. Ativar precisa provar que o agente não troca consumidor, executável,
host, proxy, atestado, método ou alvo, nem obtém o PAT fora do caminho aprovado.
PATH, TOML e testes offline não demonstram essa separação. A exceção de
isolamento da caixa comercial não se estende a este binding.

O recibo real deve comprovar vínculo entre emissão, permissão, item, principal e
processo consumidor. Um 200 comprova acesso ao projeto; não distingue tokens.
`X-Gotrue-Id`, se presente, identifica conta e não basta para distinguir PATs.
Sem prova suficiente, manter `ceiling: PENDENTE`, `validated: null` e nenhuma
leitura VALIDADA. Não ampliar permissões para consultar perfil.

## Reservas e usos locais

V1 não implementa pausar ou restaurar projeto. Os endpoints POST de
[pausa][pausa] e [restauração][restauracao] ficam reservados por concessão do
Nobel por operação. Também ficam fora da rota: inventário amplo, criação e
exclusão de projeto/organização, vínculo, login, chaves, segredos, membros,
billing, SQL, migrações, dados, publicação de funções, objetos Storage,
branches, backups/PITR, configuração e DNS. Toda ação desconhecida é recusada.

CLI v2.107.0 é referência de inventário: 101 folhas canônicas, 34 leituras, 3
escritas locais e 64 reservas; 7 aliases adicionais. Classificação não autoriza
a execução. A fonte Go não fixa `CheckRedirect`; ensaio anterior com dublês
observou Bearer em mudanças de origem. A rota TypeScript também não tem rejeição
comprovada no binário. Por isso nenhuma chamada autenticada usa a CLI.

Ajuda e versão e, a pedido, `init`, `migration new` e `test new` ficam elegíveis
somente em workspace dedicado, sem credencial HTTP, com HOME isolado e rede
vedada. Stack/Docker, volumes, downloads e saídas que podem conter chaves
aguardam necessidade e teste. Esta construção não executa esses comandos.
Leituras futuras por família, MCP e novas rotas exigem recorte e credential
ceiling próprios; não ampliar esta interface para consulta ou SQL genéricos.

## Evidência e continuidade

`verificar suite scripts/engenharia/testes/supabase-deployment-teste.py` confere
transporte falso: projeção, pausa, todos os status 3xx sem seguimento, erros
tipados, tamanho, alvo, entrada, guarda e ausência da variável. O ensaio
anterior registrou 40 recusas 3xx e zero chamadas aos destinos. Ambos são prova
offline; credencial, conta, isolamento e leitura real continuam pendentes.

Proveniência durável: [release][release], [fonte versionada][fonte], [Management
API][api], [Get project][projeto] e [PAT granular][pat]. O registro de ativos
guarda o fechamento de construção; o Chief confere entrega e recibo. Depois vêm
credenciar, ativar e encerramento da abstração, com recibo sanitizado no
workspace operacional. Dossiê temporário só sai pela limpeza manifestada depois
da incorporação aceita e do binding validado.

[release]: https://github.com/supabase/cli/releases/tag/v2.107.0
[fonte]: https://github.com/supabase/cli/tree/v2.107.0
[api]: https://api.supabase.com/api/v1/
[projeto]: https://supabase.com/docs/reference/api/v1-get-project
[pat]: https://supabase.com/docs/guides/platform/personal-access-tokens
[pausa]: https://supabase.com/docs/reference/api/v1-pause-a-project
[restauracao]: https://supabase.com/docs/reference/api/v1-restore-a-project
