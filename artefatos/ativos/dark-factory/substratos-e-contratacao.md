# Substratos e contratação de modelos

Consulta documental em 07-12-2026. Complemento de
[instâncias de clientes](instancias-de-clientes.md). D significa capacidade ou
condição publicada; I significa proposta para a Orison. Nenhuma conta,
assinatura, credencial, instalação ou chamada de inferência foi testada nesta
rodada. Condições comerciais dependem do produto, modalidade e contrato vigente;
este texto registra as fontes, não concede direitos de uso.

## Modelo, harness e interface são escolhas diferentes

Claude e Gemini designam famílias de modelos e também marcas de aplicações;
Codex e Antigravity oferecem harnesses e superfícies de trabalho. Uma API de
modelo não executa automaticamente as tasks da Elpis. Um SDK de agente adiciona
loop, ferramentas e estado, mas não conhece a autoridade institucional da conta.
Uma interface web pronta não vira backend embutível apenas porque permite
conversar com o mesmo modelo. [I; distinções das fontes abaixo]

| Substrato                           | Uso a avaliar na Orison                                                  | Trabalho que permanece na plataforma                            |
| ----------------------------------- | ------------------------------------------------------------------------ | --------------------------------------------------------------- |
| App web/desktop do fornecedor       | Trabalho humano e canal adicional autorizado                             | Integração, identidade e retorno ao estado da conta             |
| CLI interativa                      | Oficina, diagnóstico e manutenção                                        | Sessão humana, contexto e permissões do host                    |
| CLI não interativa ou SDK de agente | Execução controlada de capacidades que precisam daquele harness          | Processos, isolamento, estado durável e boundary de ferramentas |
| API de modelo                       | Inferência em loop próprio, Function assistida, classificação e proposta | Tool loop, validação, recuperação, budget e observabilidade     |
| Serviço gerenciado de agentes       | Delegar parte do runtime a fornecedor                                    | Contrato de dados, identidade, integração e autoridade da conta |

Tabela interpretativa [I]. Recomenda-se começar pelo menor substrato que
satisfaça a tarefa. Para triagem sobre objetos e proposta tipada, API direta
pode bastar. Para manipular documentos ou código em workspace, um harness
embutido pode reduzir trabalho. Não escolher três runtimes só para reproduzir o
ambiente de desenvolvimento do Founder.

## Anthropic: separar API, Agent SDK e Claude Code hospedado

O [Agent SDK][claude-sdk] oferece o loop do Claude Code em Python e TypeScript;
a documentação distingue Client SDK/API direta, CLI e Managed Agents. O Agent
SDK executa o binário Claude Code. O mesmo guia orienta produtos de terceiros a
usar API key, sem oferecer login/limites claude.ai salvo aprovação prévia. [D]

O [guia de hosting][claude-hosting] descreve subprocesso por sessão, workspace,
isolamento e persistência. A aplicação hospedeira atende HTTP/WebSocket e chama
o SDK internamente; o subprocesso não é o servidor da aplicação. O espelhamento
de transcript pode falhar e continuar a query; transcript não inclui todos os
artefatos nem o estado transacional do negócio. Isso reforça a necessidade de um
registro de execução e efeitos próprio da plataforma. [D e I]

A [política específica de Claude Code][claude-legal] permite certas ofertas com
Claude Code sob condições: binário não modificado, autenticações nativas
preservadas e uso pago diretamente pelo usuário final com sua credencial. Proíbe
intermediar credenciais/sessões claude.ai e impõe limites à revenda e ao
pagamento de uso de Claude Code em nome dos usuários. Não basta colocar uma API
key da Orison dentro do binário para concluir que o modelo comercial está
permitido. [D e I]

Os [termos comerciais gerais][claude-commercial] permitem usar serviços para
alimentar produtos próprios oferecidos a usuários, sujeitos aos termos e às
restrições sobre revenda. Isso sustenta estudar **API direta em produto de valor
agregado**, distinguindo-a de revender acesso ao Claude Code. Como o Agent SDK
executa o binário, o alcance das condições específicas precisa ser fechado para
a oferta concreta antes de prometer runtime Claude Code com consumo intermediado
pela Orison. Não se conclui proibição geral de aplicações B2B com Claude, nem
autorização irrestrita de qualquer embalagem. [D e I]

Há nuance temporal: o [Help Center][claude-plan] informa uso de assinatura pelo
SDK/`claude -p` e créditos API em determinados planos vinculados à Console. Essa
explicação de consumo não elimina as restrições de distribuição e intermediação.
Portanto, “assinatura nunca inclui API” e “Max pode sustentar qualquer backend
de terceiros” são simplificações inadequadas. Verificar modalidade, titular e
direito de uso; não inferir permissão pela execução técnica. [D e I]

Há ainda [Linked billing][linked-billing], Beta de Claude Platform OAuth para
API: a organização elegível do cliente pode pagar uso do produto após
vinculação. Isso é diferente de login consumer. A fonte restringe elegibilidade,
endpoints e créditos; planos apenas com assinatura não bastam. Rate limits e
retenção continuam sob a organização operadora, sem herdar automaticamente
ZDR/BAA/CMEK do cliente. É alternativa a investigar, não substituto universal de
BYOK. [D]

## OpenAI: API, Codex SDK e app-server

O [Codex SDK][codex-sdk] documenta bibliotecas TypeScript e Python para
integração programática local. O [app-server][codex-server] fornece protocolo
para clientes ricos, com histórico, eventos e aprovações. Sua documentação
separa API key da autenticação ChatGPT e registra que a autenticação app-server
existente não foi permitida para serviços comerciais ou hospedados, orientando
esses casos ao programa Sign in with ChatGPT. Logo, protocolo embutível não
autoriza reaproveitar o login pessoal do Founder como backend de clientes. [D e
I]

[Sign in with ChatGPT][siwc] documenta uso opcional do plano em requests
elegíveis para apps open source e locais; para app pago ou hospedado
remotamente, direciona a formulário de interesse. Não presume acesso aprovado
para a Orison. As [limitações de preview][siwc-limits] incluem diferenças de
tools, estado e parâmetros em relação à API comum. Login para identidade e
autorização para consumir plano são capacidades distintas. [D]

A [API sob acordo comercial][openai-terms] é uma rota separada para construir
aplicações. A proposta inicial é usar projeto/credencial empresarial e medição
por deployment; API direta não exige que cada operador compre ChatGPT. Se a
experiência exigir Codex, avaliar SDK/app-server com autenticação e condições
adequadas, sem pressupor equivalência de cobertura com um plano de usuário. [D e
I]

Os [controles de dados da API][openai-data] distinguem treinamento, logs de
monitoramento e estado persistido por recurso. Não usar “não treina por padrão”
como sinônimo de retenção zero. Recursos, elegibilidade para controles especiais
e configuração precisam ser conferidos na rota efetivamente contratada. [D e I]

## Google: Gemini e Antigravity

Antigravity não se limita a IDE ou CLI. O [SDK oficial][agy-sdk] documenta
embedding do harness em Python, com runtime local, tools, contexto e políticas;
a página o identifica como alpha. Isso oferece uma opção concreta de adapter,
mas não prova estabilidade produtiva para o loop da conta. Não se precisa
reescrever o backend em Go porque o SDK usa um binário dessa linguagem. [D e I]

A [autenticação do SDK][agy-auth] lista Gemini Developer API, Gemini Enterprise
Agent Platform/Vertex em modalidades Express ou Standard e modelos locais.
Standard usa ADC, projeto e região; API key é outra rota. Login pessoal do app
não deve ser presumido como mecanismo de autenticação do SDK. A [documentação de
autenticação das superfícies][agy-login] distingue o login compartilhado de
app/CLI/IDE das credenciais por aplicação do SDK. [D]

Os [termos Gemini API][gemini-terms] distinguem Unpaid e Paid Services. Na rota
unpaid aplicável ao contexto brasileiro, a fonte admite uso dos dados para
melhoria e revisão humana e orienta não enviar conteúdo confidencial, sensível
ou pessoal. Na rota paid, descreve tratamento distinto, sem uso de prompts e
respostas para melhoria, mas com logs para prevenção de abuso. Isso não prova
retenção zero. [D]

Para uma implantação, comparar API de Gemini com loop próprio e SDK Antigravity
com loop embutido; escolher pelo comportamento exigido. Plano de app, quota API
e contrato Google Cloud não são intercambiáveis. A política local de Elpis
restringe material estratégico no `agy` atual; a existência de uma oferta
empresarial Google não altera automaticamente essa política nem autoriza envio
de dados nesta pesquisa. [I e D: AGENTS da Elpis]

## Claude Web e Codex Web no uso da conta

Há duas experiências distintas [I]. Na primeira, o operador usa somente o
frontend Orison; o backend chama a rota API/SDK contratada. Na segunda, ele usa
a aplicação do fornecedor como canal externo e acessa capacidades da conta por
integração suportada e autorizada. A segunda exige vincular identidade, expor
somente operações permitidas e devolver efeitos ao registro da plataforma; o
histórico do chat não substitui o estado do caso.

Não se presume que a UI web do fornecedor seja um componente white-label, nem
que um iframe ou automação da interface forneça contrato de backend. Para
embutir capacidades, usar as interfaces programáticas documentadas acima. A
licença do software cliente, quando aberta, não concede acesso ao serviço
hospedado nem resolve as condições comerciais da inferência. [I]

## Quem contrata e quem paga

| Arranjo proposto                           | Vantagem                                                               | Condição e custo operacional                                                                                          |
| ------------------------------------------ | ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Conta/projeto API do cliente               | Titularidade, faturamento e revogação próximos do cliente              | Onboarding, quota e administração precisam de responsável na conta                                                    |
| API da Orison em produto de valor agregado | Experiência comercial unificada                                        | Termos específicos precisam permitir o arranjo; separar projetos, custos e acesso; Orison assume exposição de consumo |
| Plano individual de cada usuário           | Pode servir a trabalho interativo ou integração expressamente elegível | Dependência de login, limites e elegibilidade; não equivale a principal de serviço                                    |
| Provedor cloud empresarial do cliente      | Aproveita IAM e contratos existentes                                   | Região, disponibilidade de modelo, quotas e suporte variam                                                            |
| Modelo local compatível                    | Pode evitar inferência externa                                         | Hardware, operação, licença e qualidade precisam ser demonstrados                                                     |

A tabela é análise [I], não aprovação de todos os arranjos para todo fornecedor.
Para primeiro deployment local, **conta API/projeto do cliente** é a hipótese
mais direta a comparar: a Orison fornece software e sustentação; a conta governa
credenciais, orçamento e dados. O operador usa login da plataforma e não precisa
ver chaves. Outra opção é a Orison contratar API em arranjo permitido e incluir
custo na oferta; esse custo não deve ser prometido como ilimitado.

Não são necessários três planos por empregado para usar três modelos via backend
API. É necessário um contrato e acesso elegível às rotas utilizadas, mais
capacidade para a concorrência prevista. Créditos incluídos em planos podem
reduzir cobrança, mas não removem quota, limite técnico, política de dados ou
restrição de distribuição. Preços e nomes exatos de modelos não foram
congelados; não houve consulta da elegibilidade comercial das contas
Orison/cliente. [I e N]

## Operação, custo e portabilidade

Persistir identidade de conta, run, agente/pacote, provedor, modelo, versão,
política e efeito esperado. A escolha de modelo pode ser configuração por
capacidade. Troca de fornecedor exige evals e autorização de dados; fallback
silencioso pode enviar informação a um destinatário não aprovado. Falha de
inferência não autoriza repetir efeito já produzido. [I]

Medir custo por resultado aceito: tokens de entrada/saída, cache, tools,
infraestrutura, retries, avaliação, revisão e SUSTAIN. Acrescentar câmbio,
tributos e margem conforme a contratação, sem estimativa financeira não medida.
Concorrência, limites por período, latência e indisponibilidade precisam de
fila, budget e estado explícito. Um teto na plataforma deve interromper ou
pausar execução antes de depender de cobrança ilimitada. [I]

Adapter comum não significa ocultar toda diferença entre fornecedores. Expor
capacidades como tools estruturadas, cancelamento, retomada, contexto máximo,
telemetria e política de dados, incluindo ausências. Registros de negócio ficam
na plataforma; sessões do fornecedor podem ser auxiliares. Desligamento de um
modelo não deve tornar ilegíveis propostas e recibos antigos. [I]

## Decisões que este overview prepara

A próxima ficha deve fixar: local de execução; titular do contrato de
inferência; API direta versus harness embutido; dados autorizados a sair;
capacidade concorrente e custo máximo; retenção; comportamento sem rede/quota; e
prova do boundary de Action. Só então selecionar plano, modelo e adapter. Não há
necessidade de contratar, instalar ou migrar os três fornecedores nesta rodada.
[I]

A informação de produto muda rapidamente. As páginas atuais já diferem de
pressupostos comuns sobre assinaturas, SDKs e Antigravity. Antes de contratação,
reconferir os links e o contrato aplicável à versão e ao arranjo escolhidos. A
leitura de condições específicas não foi substituída por relatos de fóruns.

[claude-sdk]: https://code.claude.com/docs/en/agent-sdk/overview
[claude-hosting]: https://code.claude.com/docs/en/agent-sdk/hosting
[claude-legal]: https://code.claude.com/docs/en/legal-and-compliance
[claude-commercial]: https://www.anthropic.com/legal/commercial-terms
[claude-plan]:
  https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
[codex-sdk]: https://learn.chatgpt.com/docs/codex-sdk
[codex-server]: https://learn.chatgpt.com/docs/app-server
[siwc]: https://developers.openai.com/siwc/token-sharing-open-source
[siwc-limits]:
  https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations
[openai-terms]: https://openai.com/policies/services-agreement/
[openai-data]: https://developers.openai.com/api/docs/guides/your-data
[agy-sdk]: https://antigravity.google/docs/sdk/overview/
[agy-auth]: https://antigravity.google/docs/sdk/authentication/
[agy-login]: https://antigravity.google/docs/install/
[gemini-terms]: https://ai.google.dev/gemini-api/terms
[linked-billing]:
  https://platform.claude.com/docs/en/manage-claude/oauth-apps/linked-billing
