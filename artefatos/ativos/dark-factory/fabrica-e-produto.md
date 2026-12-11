# Separação entre fábrica e produto

Overview de 07-12-2026. Premissa explícita de Nobel: **a Elpis original fabrica
plataformas para clientes; a Elpis instanciada funciona como camada de IA e
execução da plataforma da conta, em paralelo funcional parcial ao AIP**. O
código produzido também deve retroalimentar a fábrica. Essa direção orienta o
estudo; os repositórios, pacotes, contratos de distribuição e pipelines abaixo
são desenho proposto [I], não implementação existente.

Este capítulo complementa [instâncias de clientes](instancias-de-clientes.md) e
[substratos](substratos-e-contratacao.md). A fábrica também conserva suas
operações internas já previstas; a nova distinção esclarece especificamente a
linha que produz plataformas para contas.

## Onde termina a fábrica

A separação começa antes do primeiro código durável. **O repositório do produto
é a fonte da verdade do produto desde sua construção.** A Elpis fornece método,
agentes, ferramentas, contratos de trabalho e verificadores; opera sobre um
checkout autorizado desse repositório. Não precisa hospedar toda plataforma
cliente dentro de `~/Elpis` para depois recortar e exportar. Assim, história,
testes, decisões e releases permanecem vinculados ao produto ao longo do tempo.
[I; coerente com fonte da verdade por repositório nos AGENTS]

O produto entregue contém representação, aplicação, configuração do deployment,
capacidades específicas e dependências de runtime fixadas. A parte da Elpis que
roda no cliente é uma dependência de produto selecionada e versionada. Os
prompts, hooks e ferramentas necessários para construir esse produto não se
transformam automaticamente em dependências de produção. “Criado pela Elpis” e
“precisa da fábrica ligada para funcionar” são propriedades independentes. [I]

| Elemento                                                            | Destino proposto                                                        | Relação com a fábrica                                           |
| ------------------------------------------------------------------- | ----------------------------------------------------------------------- | --------------------------------------------------------------- |
| Método de construção, templates, validators e agentes de engenharia | Repositório da Elpis                                                    | Constituem a fábrica                                            |
| Código, testes e contratos específicos da conta                     | Repositório privado do produto/conta                                    | A fábrica recebe escopo para trabalhar nele                     |
| Representação em código e suas migrações                            | Repositório do produto                                                  | Meaning continua sob autoridade do cliente                      |
| Runtime Elpis usado em produção                                     | Dependência/pacote versionado ou código local explicitamente delimitado | Derivação da base, sem depender do checkout vivo da fábrica     |
| Capacidade ainda específica                                         | Produto da conta                                                        | Pode gerar candidata de promoção, sem virar shared por default  |
| Build distribuível                                                  | Registry ou armazenamento de releases autorizado                        | Identificado por digest e origem; disponibilizado ao deployment |
| Banco, anexos, sessões, outbox e backups                            | Ambiente operacional da conta                                           | Não entram no Git nem no acervo genérico da fábrica             |
| Evidência de bug e melhoria reutilizável                            | Primeiro no produto; depois entrada mínima autorizada de LEARN          | Retorna com origem, direitos, teste e consumidor                |

A tabela separa localização e responsabilidade; não substitui a classificação
por papel × escopo × lifecycle. O [modelo base/deployment][base] já distingue
mecânicas candidatas, configuração e bindings. O local do código não define
propriedade intelectual ou autoridade. [D e I]

## Repositórios e responsabilidade

Para começar, a hipótese simples é **um repositório privado por plataforma de
conta**, crescendo com seus loops. Frontend, backend, representação, pacotes
locais, testes e definição de deploy podem coexistir nesse repositório. Um repo
por agente, tela ou loop não é requisito. Separar mais quando acesso, release,
reuso ou lifecycle exigirem uma fronteira independente. Um produto comum servido
a várias contas é outro arranjo; não deve ser presumido antes da prova de base
compartilhada. [I]

O remoto pode ficar numa organização Git da Orison ou do cliente, conforme
contrato. Decidir titularidade, acesso, licença, entrega de fontes, continuidade
e manutenção explicitamente. Hospedar o repo na Orison não torna todo conteúdo
reutilizável; hospedar no cliente não impede manutenção autorizada pela Orison.
Essa decisão não foi tomada neste overview. [I]

Mapa ilustrativo, sem criar estes diretórios ou repos:

```text
Elpis/                         fábrica e acervo promovido
repos-de-contas/conta-a/        Git do produto A
repos-de-contas/conta-b/        Git do produto B
workspaces-de-build/            checkouts/worktrees isolados e recuperáveis
registry-autorizado/            artefatos versionados por produto
ambiente-da-conta-a/            aplicação + runtime + estado da conta A
ambiente-da-conta-b/            aplicação + runtime + estado da conta B
```

Uma base de runtime compartilhada pode inicialmente ter versão publicável dentro
da base de código adequada. Um repo próprio para ela só se justifica quando
fronteira, responsáveis e release estiverem demonstrados. O estado atual não
prova que um `elpis-runtime` distribuível já exista; este nome é descritivo.
Evitar transformar uma analogia de fábrica em obrigação de inventar vários novos
produtos de infraestrutura. [I e N]

## Caminho do código até live

```text
Problema / conta / contrato / baseline
               |
Repo do produto + ficha de construção + critérios de aceite
               |
Checkout isolado: Elpis fabrica código, testes e configuração
               |
Diff / revisão / validação funcional e de autoridade
               |
Integração na branch de release do produto
               |
Build identificado + dependências fixadas + evidência de origem
               |
Release no armazenamento autorizado
               |
Staging da conta / migração ensaiada / validação
               |
Promoção autorizada do artefato para produção
               |
Live técnico / adoção / outcome / SUSTAIN
               |
Evidência e candidatos de melhoria voltam à fábrica
```

Proposta [I]. O primeiro commit durável pertence ao produto; o scratch de um
Worker é apenas área de trabalho. Guardar commits, briefings necessários e
recibos em locais recuperáveis antes de apagar checkouts temporários. Isso
responde à falha histórica de perda de estado já documentada no
[histórico](historico.md). Um Git remoto preserva fonte enviada; não preserva
automaticamente workspace não commitado, bancos ou evidência esquecida em
`/tmp`.

A factory escreve via escopo de engenharia no repo autorizado. O pipeline do
produto constrói com dependências fixadas e testes definidos no próprio repo,
sem depender de sessão viva de um Chief. A IA pode apoiar autoria e diagnóstico;
a decisão de release e seus gates continuam explícitos. Logs de construção
referenciam a execução, mas o build não deve exigir o histórico do chat para ser
reproduzido. [I]

O artefato pode ser imagem de container, pacote instalável, binário ou assets
estáticos mais backend, conforme topologia. Para um dado release e ambiente
compatível, promover o mesmo artefato identificado reduz divergência de rebuild.
Configuração e segredos do ambiente são vinculados separadamente. Builds
específicos por plataforma ou conta precisam de identidade própria; não se
promete um único binário universal. [I]

[SLSA provenance][slsa] fornece referência para ligar artefato ao código e ao
processo que o produziu. Isso não certifica sua correção funcional. Os
[environments do GitHub Actions][github-env] documentam proteção de branches,
gates e acesso a segredos por ambiente; disponibilidade precisa ser verificada
para o plano e repo escolhidos. Esses padrões são referências, não escolha
obrigatória de GitHub ou implantação já configurada. [D e I]

Deploy live não significa necessariamente internet pública. Pode ser serviço na
rede privada do cliente, host local ou ambiente cloud autorizado. O endereço,
TLS, acesso, processos, backups, segredos e observabilidade pertencem ao
contrato de operação. Publicar só o frontend estático não instala runtime,
Ontology e conectores. Se houver site público separado, ele pode ter outro alvo
de deployment, sem receber as credenciais operacionais da conta. [I]

O [contrato de deployment da Elpis][deploy] já exige alvo composto, revisão ou
artefato, estado terminal e verificação funcional. A publicação técnica não
prova adoção ou outcome. Build verde, URL acessível e release publicado são
marcos diferentes de entrega operacional aceita. [D]

## O que significa desconectar da fábrica

A separação deve ser **de dependência operacional**, não abandono da manutenção.
A fábrica pode estar desligada sem interromper o produto entregue. A instância
conserva runtime, versões, agenda, armazenamento, identidades, política e
conectores de que precisa. Jobs do cliente não chamam o `handoff` pessoal do
Founder nem dependem da janela Kitty, do diretório `~/Elpis` ou da sessão de
assinatura do construtor. Dependência de inferência remota, quando escolhida,
continua explícita; não equivale a dependência da fábrica. [I]

Depois do aceite do release, encerrar permissões temporárias de construção e
acesso de suporte que não devam persistir. O produto guarda o manifesto da
versão instalada e a evidência de aceite. A fábrica pode manter acesso de
manutenção contratado ao repo, sem acesso permanente e irrestrito ao banco
produtivo. Distinguem-se acesso ao fonte, distribuição de atualização, saúde
operacional e acesso a dados reais. [I]

Não é necessário cortar todo vínculo de rede para obter essa separação. O
produto pode consultar registry para atualização e enviar métricas autorizadas.
Mas falha no serviço de atualização não deveria impedir usar a última versão
válida instalada. Se a oferta escolher um serviço central da Orison como runtime
obrigatório, há dependência gerenciada por contrato e SLA; não chamar isso de
operação desconectada. Registry privado também precisa de plano de continuidade
para restauração ou nova instalação quando a fábrica estiver fora. [I]

Três provas distintas devem ser planejadas: a aplicação continua operando com a
fábrica indisponível; reinicia e recupera seu estado nessa condição; e pode ser
reinstalada/restaurada a partir de fontes ou artefatos e backups acessíveis ao
responsável legítimo. Elas não foram executadas. Queda da API de modelo exige
seu próprio modo degradado; não provar autonomia da fábrica escondendo uma
substituição silenciosa de fornecedor. [I]

## Clarificação: separação do código e manutenção à distância

Nobel esclareceu em 07-12-2026 que desconexão significa retirar o código dos
produtos do repositório e da lógica interna do harness, preservando a capacidade
da Elpis de manter esses produtos à distância. Essa é a intenção vigente. As
provas de independência acima complementam a intenção, sem exigir corte do canal
de manutenção. Código fora da Elpis não precisa significar código fora da mesma
máquina; o checkout pode ocupar diretório separado, com escopo e retenção
próprios. [D: esclarecimento do Founder; I: desenho físico]

A fábrica conserva referências aos repositórios, versões, contratos e caminhos
de operação autorizados. Para um bugfix, abre o contexto do produto, trabalha
num checkout isolado, valida a mudança e propõe ou publica o release conforme a
autorização vigente. O deployment recebe a versão por seu canal de atualização.
Isso não exige carregar permanentemente o código de todas as contas no harness
nem usar SSH irrestrito em produção. O canal pode ser inicialmente o pipeline
existente; pull de releases ou um control plane são alternativas a avaliar
quando houver requisitos concretos. [I]

A pesquisa posterior sobre Apollo poderá aprofundar distribuição, inventário de
versões, rollout, saúde e recuperação. O marketplace organiza descoberta e
consumo de artefatos; a gestão de deployments controla onde cada versão está e
como muda. São responsabilidades separáveis, ainda que uma plataforma futura as
integre. Não há escolha de control plane neste overview. [I]

## Marketplaces paralelos e relações com a Elpis

A proposta de Nobel é manter acervos fora da Elpis, seguindo a experiência do
marketplace de design, com consulta e manutenção acessíveis à fábrica. A
recomendação é adotar essa separação de acervo, começando por um catálogo de
engenharia versionado e consultável por mecanismos simples. Isso é proposta de
organização; não instala marketplace, não migra ativos existentes e não reabre
por si a plataforma própria de packaging/versioning adiada na DR-06. [D:
intenção do Founder; I: recomendação; D: limite em DR-06]

O [catálogo de design][design-catalog] já declara frontend humano, CLI,
`api/indice.json`, produtos e vínculos com tasks da Elpis. É evidência local de
um contrato de descoberta separado do harness; a inspeção do catálogo não prova
que todas as operações estejam implementadas. Para engenharia, o formato pode
inspirar navegação e acesso por máquina, acrescentando contratos de instalação,
compatibilidade, direitos e lifecycle. Copiar apenas a vitrine visual seria
insuficiente. [E e I]

A documentação do [Marketplace Palantir][marketplace-products] distingue loja,
produto, versão, entradas e saídas. A [instalação][marketplace-install] mapeia
inputs e apresenta dependências antes de criar outputs. Esses mecanismos
inspiram contratos explícitos de composição; não comprovam que o mesmo formato
ou instalador sirva à Orison. [D e I]

Separação proposta de responsabilidades [I]:

- **Elpis:** método, execução, orquestração e gates da fábrica. Consulta
  catálogos e opera mudanças autorizadas nos repositórios correspondentes.
- **Acervos de design e engenharia:** descoberta, documentação de consumo,
  versões elegíveis e referências à fonte canônica de cada artefato. Podem
  hospedar os fontes do próprio acervo ou apontar para repos de componentes;
  deve existir uma única fonte canônica por unidade.
- **Repositório de cada produto:** composição instalada, particularidades da
  conta, representação, bindings, testes e manutenção local.
- **Registry de releases:** bytes distribuíveis identificados por versão e
  digest. Um catálogo pode referenciá-lo; não precisa armazenar imagens e
  binários dentro de seu Git.
- **Canal de deployment:** promoção, instalação, atualização e observação das
  versões em cada ambiente, com autoridade definida.

Na direção acervo para fábrica, a Elpis pesquisa por problema e requisitos,
seleciona uma versão elegível, lê seu contrato e prepara composição no repo do
produto. Na direção fábrica para acervo, propõe correção ou candidato com
origem, testes e direitos; a promoção segue o lifecycle aplicável. O resultado
de uso volta como evidência e regressão. Bilateralidade significa esses fluxos
explícitos, não sincronização irrestrita de pastas nem alteração silenciosa dos
produtos instalados. [I]

Uma entrada útil precisa identificar: problema atendido; papel × escopo ×
lifecycle; fonte canônica; versão; responsável; direitos de acesso e reuso;
inputs/outputs; dependências e compatibilidade; validação conhecida; limites;
modo de integração; migração e depreciação. Os deployments registram quais
versões consomem. Assim, uma correção permite localizar produtos potencialmente
afetados sem consultar todos os seus fontes. Um índice derivado pode apoiar essa
consulta; não substituir o manifesto de cada produto. [I]

O modo de consumo também precisa ser explícito. Um template copiado vira código
mantido no produto, com origem registrada e atualizações por diff. Uma
biblioteca permanece dependência de versão fixada. Um padrão orienta autoria e
exige adaptação. Um pacote instalável tem inputs e regras de atualização
próprios. Publicar todos como um botão genérico de instalar esconderia
obrigações incompatíveis. [I; coerente com PG-GA-06-01/02]

O acervo pode conter conectores genéricos, validators, testes de regressão,
fixtures sintéticas, templates de aplicação e padrões de domínio elegíveis.
Endpoint, credencial, mapping, thresholds e alçadas da conta continuam no
produto ou em seu armazenamento autorizado. Um catálogo privado por conta pode
referenciar ativos locais sem torná-los compartilhados; acesso ao catálogo não
concede direito de instalar ou executar. [I; DR-06, PG-GA-06-03/04]

## Como o marketplace aumenta a capacidade da fábrica

Os dois lifecycles da [DR-06][dr06] continuam independentes: um produto de conta
é implantado, operado e evoluído; um artefato reutilizável ganha evidência,
contrato e manutenção compartilhada. O marketplace fornece descoberta e acesso
ao segundo ciclo. A Elpis conecta ambos por construção e LEARN, preservando
particularidades legítimas. Localização externa do acervo não muda ownership nem
promove um candidato por aparência. [D e I]

Há uma precisão necessária na expressão “cada deployment gera artefatos ativos”.
A regra vigente exige registrar aprendizado material, mas torna a criação de
ativo reutilizável opcional, condicionada a evidência, direitos e decisão
(DC-GA-099). O retorno pode ser correção local, teste, recusa documentada de uma
abstração ou melhoria de um ativo já existente. Aumentar a contagem de itens do
marketplace não é objetivo equivalente a reduzir esforço. O pedido atual é
tratado como direção de retorno útil, não como revogação implícita dessa regra.
[D: aprendizado; I: interpretação explícita]

Um exemplo: uma correção de reconciliação nasce no produto A; teste e mecanismo
mínimo tornam-se candidatos. Após o gate pertinente, entram no acervo de
engenharia com versão e contrato. A próxima construção consulta o acervo e
consome a unidade compatível. A mantém seu release; uma atualização chega por
mudança controlada. Se a causa for particularidade do destino de A, o mecanismo
permanece local e o aprendizado evita uma abstração errada. [I]

A primeira prova pode usar um artefato existente elegível, um catálogo fora da
Elpis e um consumidor concreto. Verificar descoberta sem conhecer o caminho,
obtenção da versão correta, adaptação, teste, origem e manutenção posterior.
Comparar tempo de busca, adaptação, validação, retrabalho e custo de manutenção
com a execução anterior, separando custo de criar o catálogo do custo marginal
de consumo. Um caso demonstra o fluxo; não prova economia geral nem promoção
entre clientes. [I]

Recomenda-se manter acervos paralelos por fronteiras úteis, com um contrato
mínimo de descoberta comum. Uma busca da Elpis pode consultar ambos sem exigir
um novo serviço central. Adiar loja por tipo de arquivo, motor genérico de
plugins, busca vetorial e plataforma própria de distribuição até necessidade
demonstrada. A ordem é provar consumo e retorno de uma unidade, medir o custo e
expandir o acervo que realmente reduzir o próximo trabalho. [I]

## Onde manter e como atualizar

O código permanece no repo do produto ao longo do contrato. Correção abre issue
ou ficha ali, usa branch/worktree autorizado, recebe testes, revisão e novo
release. A Elpis volta a atuar como fábrica sobre esse repo; não puxa o produto
inteiro para dentro do seu núcleo. Quem assume SUSTAIN mantém o inventário de
versões, dependências, incidentes, compatibilidade, backups e condições de
retirada. A [arquitetura da Orison][arquitetura] adia o control plane próprio; a
decisão reabre quando múltiplos ambientes ou motores gerarem custo manual de
implantação, divergência, risco de release ou manutenção recorrente. [D;
MC-02-003, DC-GA-036]

Hotfix de emergência, quando autorizado, precisa voltar ao Git e ao caminho de
release com evidência. Alteração direta em live sem reconciliação cria um
produto que a fábrica não consegue reconstruir. Migração de schema e dados tem
plano próprio; rollback do executável não desfaz os efeitos de negócio já
enviados. Separar rollback, forward fix e compensação autorizada. [I]

[OpenGitOps][gitops] descreve estado desejado declarativo, versionado, obtido
automaticamente e reconciliado. É uma opção futura de distribuição/controle; um
script de deploy explícito pode bastar inicialmente. Reconciliação de versão de
software não equivale à reconciliação de uma cobrança ou atualização no ERP.
Adotar GitOps não resolve por si autoridade de negócio. [D e I]

## Como o código retroalimenta a fábrica

A direção pedida é preservar aprendizado de cada produto. O mecanismo proposto é
retorno **seletivo, rastreável e verificável**. A [regra LEARN][learn] exige
direitos de reuso e separação de contexto; [testar promoção][promocao] distingue
candidatura, padrão de domínio e lifecycle compartilhado. Portanto, o código
pode retornar como patch, componente, teste ou exemplo minimizado quando
permitido, sem incorporar automaticamente o repo inteiro ao acervo comum. [D e
I]

| Sinal no produto           | Retorno útil                                             | Destino candidato                                |
| -------------------------- | -------------------------------------------------------- | ------------------------------------------------ |
| Bug de mecanismo comum     | Caso mínimo, regressão e patch generalizável             | Runtime ou biblioteca compartilhada              |
| Erro de geração recorrente | Critério de aceite e teste que o detecta                 | Validator, task ou molde da fábrica              |
| Integração específica      | Adapter com contrato de efeito e limites                 | Produto local ou padrão de domínio               |
| Requisito institucional    | Regra com fonte e autoridade daquela conta               | Produto da conta; não default global             |
| Falha de UX                | Caso de uso e evidência sanitizada, com direito de reuso | Padrão de interface ou teste de usabilidade      |
| Ganho de execução          | Comparação de custo, qualidade e resgate                 | Método de construção, após prova de persistência |

Proposta [I]. Não tratar bugfix local, candidato reutilizável e versão shared
aceita como o mesmo estado. Nem toda melhoria demanda criar componente. Uma
regressão ou check no processo de construção pode gerar mais retorno que nova
biblioteca. Aprender com o código não exige fine-tuning ou enviar todos os repos
a um índice vetorial. Um registro sem consumidor não melhora a fábrica.

Sequência de retorno proposta: identificar a origem e o problema; confirmar
acesso e direitos; extrair o menor caso útil sem segredos/dados indevidos;
distinguir particularidade do invariante; testar correção e compatibilidade;
registrar custo e responsável; obter a decisão de lifecycle aplicável; publicar
a versão promovida. A sanitização reduz exposição, mas não cria direito de
reutilizar propriedade intelectual. Os gates vigentes distinguem origem interna
de campo e segundo contexto testado de plausível; este overview não substitui as
condições da task de promoção. [I e D]

O caminho de volta aos produtos também é explícito: versão comum nova gera PR ou
proposta de atualização para cada deployment elegível, com testes da conta e
aceite pertinente. Não fazer `pull latest` global nem editar instâncias
silenciosamente porque o núcleo melhorou. Uma correção de segurança pode exigir
prioridade, mas continua precisando de compatibilidade, plano de aplicação e
registro do alcance. [I]

## Exemplo completo de retorno

A conta A revela um bug de tratamento de timeout no conector. A fábrica corrige
o produto A, produz teste que reproduz o efeito ambíguo e entrega um hotfix
aceito. Com direitos e análise do invariante, a correção pode gerar candidata à
biblioteca comum. O teste usa destino sintético e dados mínimos, sem carregar as
cobranças reais da conta. A candidata passa pelo gate vigente antes de ser
tratada como mecanismo compartilhado. [I; exemplo hipotético]

A versão comum publicada não atualiza automaticamente B. A fábrica abre uma
mudança no produto B, verifica se seu destino oferece a mesma garantia de
idempotência e reconciliação e mede a regressão. Se B tiver contrato diferente,
a abstração é ajustada ou a correção fica local. Depois do release de B, ambas
as plataformas seguem operando sem a fábrica ativa. O retorno produz melhoria na
fábrica e nos produtos elegíveis, sem formar uma dependência circular em
runtime. [I]

## Critérios para a próxima ficha

A ficha deve nomear repo canônico e titularidade, acesso de engenharia,
componentes distribuídos, alvo live, responsável por operação, dependências
externas e canal de manutenção. Deve demonstrar que o build não depende de
arquivos pessoais do construtor e que o produto não depende de sessão da
fábrica. O contrato de LEARN precisa definir quais evidências e trechos de
código podem retornar, quem os consome e quem decide promoção. [I]

A ordem proposta é provar uma plataforma de conta separada, seu release
reproduzível e sua continuidade operacional; depois demonstrar retorno de uma
melhoria e atualização controlada. Não é necessário criar marketplace de
componentes, registry próprio, control plane Apollo-like ou aprendizado
universal antes dessa prova. Nenhum repo remoto, pipeline ou deployment foi
criado nesta pesquisa. [I e limite da rodada]

[base]: /home/nobelhenrique/Orison/Engenharia/piloto/docs/base-e-deployment.md
[learn]: /home/nobelhenrique/Palantir/orison/engenharia/aprendizado.md
[promocao]:
  /home/nobelhenrique/Elpis/tasks/engenharia/ciclo-de-vida/testar-promocao.md
[deploy]:
  /home/nobelhenrique/Elpis/kb/engenharia/deployment/concepts/alvo-e-verificacao.md
[slsa]: https://slsa.dev/spec/v1.2/provenance
[github-env]:
  https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments
[gitops]: https://opengitops.dev/
[arquitetura]: /home/nobelhenrique/Palantir/orison/engenharia/arquitetura.md
[dr06]: /home/nobelhenrique/Palantir/conversao/dr-06.md
[design-catalog]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/catalog.json
[marketplace-products]:
  https://www.palantir.com/docs/foundry/marketplace/browse-products
[marketplace-install]:
  https://www.palantir.com/docs/foundry/marketplace/install-product
