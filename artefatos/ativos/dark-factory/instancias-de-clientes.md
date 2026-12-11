# Instâncias da Elpis por cliente

Overview de 07-12-2026, incorporando a direção explícita de Nobel: a Elpis
original fabrica plataformas; a instância customizada funciona como camada de IA
e execução junto da representação da conta, em paralelo parcial ao AIP. É
proposta de desenho, não provisionamento realizado, contrato promovido ou
mudança automática dos documentos canônicos. Classes D/E/I/N seguem o
[índice](README.md). Leia também
[substratos e contratação](substratos-e-contratacao.md).

O percurso do código, release, manutenção e retorno de melhorias está em
[fábrica e produto](fabrica-e-produto.md).

## Conclusão de arquitetura

**A Elpis interna constrói e sustenta capacidades; a instância do cliente
executa um conjunto publicado dessas capacidades sob contratos da conta.** A
mesma base pode fornecer mecanismos a ambas, mas contexto, principals,
credenciais, alçadas, estado e lifecycle precisam permanecer separados. Uma
instância custom não deveria nascer copiando integralmente `~/Elpis`, os agentes
do Founder e os logins pessoais. A unidade de distribuição proposta é um pacote
versionado de capacidades do loop, ligado a uma versão compatível do runtime e
da representação. [I]

A premissa atual amplia a localização de execução estudada anteriormente. A
[arquitetura Elpis][elpis] e o [estudo de 27-11][compatibilidade] preservavam o
harness de oficina na Orison; a [arquitetura da Orison][arquitetura] já previa
instância do piloto por conta e local por padrão. Isso permite estudar um
runtime de produto derivado da Elpis no cliente, preservando a oficina interna.
Não prova que a divisão de pacotes ou seu instalador já existam. [D e I]

A fronteira foi decidida pelo Nobel em 09-12-2026, na decisão "Harness nunca sai
do ambiente Orison" da [arquitetura Elpis][elpis]: o núcleo (comando `elpis` e
mecanismos portáveis) pode rodar no cliente como runtime de produto, depois das
provas da F8 do [programa](programa.md) e com contrato da conta; a oficina nunca
sai. A instância leva só os padrões; inteligência e mecanismos nascem da
necessidade e do caso da conta, apenas o necessário para a plataforma funcionar
da melhor forma. Nome de produto e topologia ainda precisam ser reconciliados no
desenho. [D]

O paralelo com AIP é funcional e parcial. A documentação oficial apresenta
[AIP][aip] como ferramentas de IA sobre a Ontology, com autoria, agentes e
avaliação. As [Actions][actions] pertencem à Ontology e incluem alterações e
comportamentos de efeito. Portanto, “Elpis fornece Function/Logic/Proposal/
Action/Mutation/Writeback” deve significar fornecer execução técnica dessas
operações sob contrato; não deslocar para o agente a autoridade sobre elas. Uma
plataforma convergente pode implementar essas responsabilidades no mesmo
backend, mantendo boundaries verificáveis. [D e I]

## O que muda entre as instâncias

| Dimensão     | Orison interna                                            | Instância de cliente proposta                                   |
| ------------ | --------------------------------------------------------- | --------------------------------------------------------------- |
| Finalidade   | Construir, pesquisar, operar a Orison e sustentar contas  | Operar loops contratados daquela conta                          |
| Usuários     | Founder, Chiefs e Workers                                 | Operadores, aprovadores e administradores do cliente            |
| Catálogo     | Ferramentas e capacidades amplas, com seus gates          | Apenas capacidades publicadas e autorizadas para o loop         |
| Conhecimento | Métodos, pesquisa, ativos internos e conhecimento próprio | Representação, documentos e regras autorizados da conta         |
| Autoridade   | Delegação própria da Orison                               | Delegação do cliente, por classe de ação e executor             |
| Credenciais  | Integrações e planos da Orison                            | Identidades técnicas e contratos próprios da instalação         |
| Interface    | CLI, repositórios e bancada técnica                       | Meu trabalho, objetos, propostas e resultados no frontend       |
| Estado       | Construções, avaliações e manutenção                      | Sessões, runs, propostas, outbox, auditoria e estado do negócio |
| Atualização  | Desenvolvimento e promoção de candidato                   | Release compatível, testado e aceito para aquele deployment     |

A tabela é proposta [I]. A operação interna da Orison também precisa de
fronteira entre desenvolvimento e produção: uma ferramenta que constrói o
conector financeiro não recebe automaticamente permissão de efetuar pagamentos.
Instância por conta não obriga uma VM por agente nem um fork permanente por
cliente. Instância é primeiro um boundary de dados, identidade, configuração e
lifecycle; sua materialização em processo, container ou VM depende do risco e da
operação.

## Encadeamento técnico proposto

```text
Oficina Elpis / Orison
  autoria, testes, avaliação, revisão e release
                 |
        pacote versionado do loop
                 |
Instância da conta (local por padrão)
  Frontend: trabalho / objeto / assistente / aprovação
                 |
  API da plataforma: identidade, escopo, contratos e estado
       |                         |
  Representação              Runtime Elpis
  objetos, relações,         Function / Logic / agente
  versões e fontes           consulta / cálculo / proposta
       |                         |
       +-------- proposta -------+
                 |
  Boundary de Action: autoridade atual e pré-condições
                 |
  Mutação local + intenção de entrega / outbox
                 |
  Conector limitado / writeback / sistema de origem
                 |
  Reconciliação / estado observado / resultado do loop

Runtime de IA -- contexto permitido --> provedor de modelo
```

São responsabilidades lógicas; não uma obrigação de criar microserviços. O
caminho mínimo pode usar o backend existente do piloto. A API do produto é a
fronteira comum para frontend e agentes, com funções internas diretas onde
apropriado. Chamadas internas e ferramentas nativas do harness obedecem aos
mesmos contratos: shell, filesystem e rede não podem oferecer rota alternativa
para efeito operacional fora do executor governado. Credenciais de writeback
ficam restritas ao conector. MCP é um adaptador opcional para consumidores
externos. O [Ontology MCP da Palantir][omcp] distingue consumo de
objetos/Actions do trabalho de construção de tipos; essa separação é um padrão
aproveitável, não um servidor Orison já implementado. [I e D]

| Operação       | Contrato necessário na instância proposta                                                          |
| -------------- | -------------------------------------------------------------------------------------------------- |
| Function       | Entrada tipada, leitura autorizada, versão e saída verificável; cálculo não concede escrita        |
| Logic/agente   | Contexto permitido, ferramentas limitadas, budget, parada e saída estruturada                      |
| Proposal       | Alvos e revisões, mudança pretendida, justificativa, evidência, validade e autor                   |
| Action         | Delegação, principal efetivo, tier, pré-condições e aprovação quando exigida; conferir no executor |
| Mutation       | Commit local sob invariantes; distinguir estado desejado de estado externo confirmado              |
| Writeback      | Intenção persistida, binding, chave de idempotência e contrato do destino                          |
| Reconciliation | Evidência do efeito no destino; resultado ambíguo não libera reenvio cego                          |

Os contratos são proposta [I], derivada das separações vigentes em [base e
deployment][base] e do código inspecionado. Uma Action sem aprovação humana por
ocorrência pode existir quando a delegação autoriza sua classe; não se presume
aprovação universal nem autonomia universal. Function calling do modelo é pedido
de ferramenta, não aceite institucional.

## Como criar o pacote de inteligência de um loop

O ponto de partida é problema, conta, baseline e limiar. A inteligência
específica não se resume a um system prompt: combina estado modelado, lógica
determinística, contexto, instruções, ferramentas, permissões, avaliação e
experiência humana. Proposta de sequência [I], mantendo os gates de criação e
promoção da Elpis:

1. Fixar objetos, eventos, responsáveis, fontes e resultado esperado.
   Identificar qual sistema é autoritativo por campo e qual dado pode sair para
   o modelo.
2. Especificar Functions e Actions antes de expor ferramentas. Separar consulta,
   cálculo, proposta, decisão, efeito e conferência; declarar falhas e ausência.
3. Construir primeiro cálculos, validators e conectores determinísticos. Usar
   LLM onde interpretação ou síntese agregarem valor; não para refazer regra
   exata.
4. Definir agente versionado: objetivo, instruções, seleção de contexto,
   ferramentas permitidas, schemas, modelo/provedor e limites por execução.
5. Preparar evals representativas: casos normais, ambiguidade, falta de
   evidência, contexto hostil, dados de outra conta, autoridade revogada e
   efeito incerto.
6. Vincular telas e gatilhos ao contrato. Publicar pacote com digest,
   dependências, versões suportadas, migrações explícitas e evidência de aceite.
7. Instalar em ambiente isolado, validar com dados sintéticos, depois executar
   sombra e produção delimitada conforme o contrato da conta. Medir outcome e
   esforço de sustentação; ampliar cobertura por evidência.

O manifesto proposto conteria versão do pacote, domínio/loop, compatibilidade de
representação/runtime, Functions, Actions, bindings, políticas, agentes, evals,
telas, migrações e plano de suporte. Segredos entram por referência; objetos
operacionais e histórico não viajam no pacote de release. Não há schema canônico
novo neste dossiê. Não criar abstração universal antes de provar o segundo
contexto, conforme [base e deployment][base]. [I e D]

Customização legítima inclui meaning, regras, alçadas, integrações, vocabulário,
modelos avaliados e jornada. Fork do núcleo por cliente é custo de manutenção,
não requisito da customização. Quando uma extensão não cabe no contrato atual,
registrar a incompatibilidade e avaliar mudança do contrato antes de extrair
mais uma plataforma. [I]

## Provisionamento da instância

Procedimento candidato [I], ainda sem instalador comprovado: reservar o ambiente
aprovado da conta; instalar versões fixadas da aplicação/runtime; criar storage
e backups próprios; configurar identidade dos usuários e principals técnicos;
vincular os sistemas de origem e destino; configurar a rota de inferência e suas
saídas autorizadas; aplicar o pacote do primeiro loop e executar seus testes de
compatibilidade. A configuração referencia segredos disponíveis apenas aos
processos que deles precisam, sem copiar credenciais da oficina.

Uma instância pode receber vários loops por DEEPEN, cada qual com contrato,
versão, responsáveis e métricas. Dois loops não ganham acesso recíproco apenas
por morar na mesma conta. A instalação tem identificação estável, inventário de
pacotes, plano de restauração e responsável por operação. Desativar um loop deve
parar novos disparos e tratar runs e entregas pendentes antes de retirar seu
conector; não apagar evidência como efeito colateral da desinstalação.

Manutenção e aprendizado voltam à oficina por evidência mínima autorizada.
Melhoria de prompt, ferramenta ou modelo gera candidato e nova avaliação; um
agente operacional não publica sua própria permissão ampliada. Reuso entre
contas transporta o invariante promovido, não dados, memória ou autoridade da
conta anterior. O cliente pode ter autoria autorizada na plataforma sem receber
acesso irrestrito ao ambiente da Orison.

## Integração com Ontology e identidade

A plataforma autentica a pessoa; a conta e os escopos vêm da sessão validada,
não de um campo livre fornecido pelo modelo. O runtime recebe referências de
objetos e revisões, obtém projeções autorizadas e registra a proveniência do
contexto. Consultas, ferramentas, memória, anexos, embeddings e traces precisam
do mesmo boundary. Filtrar só o prompt ou apenas a tela deixa outros caminhos
abertos. O provedor recebe o recorte aprovado, não a Ontology inteira. [I]

Distinguir quatro identidades: pessoa solicitante, definição do agente,
principal técnico executor e titular da decisão. Uma conta de serviço pode
executar em nome de uma pessoa ou de um gatilho, com vínculo auditável e escopo
restrito; não herda `owner` do Founder. Um workflow agendado precisa continuar
válido sem depender de sessão interativa pessoal. [I; fronteiras em
compatibilidade e arquitetura]

A resposta ao frontend deve apresentar resultado de negócio, referências de
fonte, proposta estruturada e estado persistido. Fluxo de tokens é experiência
de uso; registro da run é recuperação. Reabrir a página deve consultar a run
existente. Cancelar uma run não desfaz uma Action já aplicada; fechar a aba não
cancela silenciosamente a operação. Repetição, concorrência e revogação exigem
contratos próprios. [I]

O contrato da Action deve definir como revogação e expiração afetam entregas
pendentes. Autorização do commit local, autorização do envio e reconciliação de
efeito já ocorrido são momentos distintos. O envio exige autoridade vigente
conforme a delegação; a aprovação anterior não é licença implícita para qualquer
efeito futuro. Se não for possível estabelecer a validade da intenção pendente,
suspender o envio e encaminhar a decisão ao responsável. Reconciliar efeito já
ocorrido não é autorizar nova execução. [I]

## Uso pelos atores da empresa

A pessoa entra na plataforma da conta e encontra seu trabalho. Pode pedir
“explique esta divergência”, “prepare uma correção” ou executar uma capacidade
nomeada. A tela já fornece o objeto e o recorte; ninguém precisa escrever um
prompt que reconstrua a empresa. O agente pode esclarecer e propor. A pessoa com
alçada decide quando necessário; o executor valida e a UI acompanha o resultado
no destino. O caminho determinístico continua utilizável quando a IA não está
disponível. [I]

O [marketplace-design][marketplace] fornece referências concretas. Foram lidos
os contratos `produto.md` das telas abaixo; esta rodada não renderizou nem
atestou a implementação visual. Os produtos consultados são MOCK/rascunho, sem
integração operacional. O mapa de encaixe é proposta [I], ancorada nessa
inspeção documental [E]:

| Tela existente                          | Encaixe proposto para Elpis no produto                                           |
| --------------------------------------- | -------------------------------------------------------------------------------- |
| [App sobre a Ontologia][ui-app]         | Objetos e tarefas no centro; pedir análise ou proposta no contexto selecionado   |
| [Página do objeto][ui-objeto]           | Assistente contextual, fontes, antes/depois e histórico do caso                  |
| [Aprovação com confirmação][ui-aprovar] | Decisão sobre efeito explícito, revisão atual e alçada; estado de envio separado |
| [Fila de aprovação][ui-fila]            | Trabalho do aprovador sem exigir acesso à engenharia dos agentes                 |
| [Execuções e reconciliação][ui-runs]    | Resultados, entregas incertas e investigação operacional                         |
| [Contrato do agente][ui-contrato]       | Administração técnica de versão, ferramentas, limites e evals                    |
| [Catálogo de capacidades][ui-catalogo]  | Descoberta por problema e resultado; habilitação conforme acesso                 |
| [Editor de workflow][ui-workflow]       | Autoria restrita a responsáveis; não precisa aparecer para cada operador         |

Na rechecagem de fechamento, quatro contratos mudaram desde o snapshot: página
do objeto, aprovação com confirmação, fila de aprovação e editor de workflow. As
revisões documentam níveis de uso, com apresentação guiada e camadas técnicas
distintas. A fila registra aceite do padrão do piloto pela tela, mas mantém
revisão de superfície pendente. Isso não comprova integração operacional nem
altera o mapa de responsabilidades acima. Os hashes originais e os observados no
fechamento ficam separados no manifesto. [E; contratos citados, revisão de
07-12-2026]

Não transplantar os atalhos do mock como garantias: “Desfazer” não reverte por
si pagamento ou envio; ausência de recibo só autoriza reenvio se o destino
oferece consulta conclusiva. O assistente da página do objeto usa respostas
fixas. As animações de envio e aprovação demonstram linguagem de estado, não
execução, permissão ou segurança. [E e I]

A conversa de agente de código e o workbench de Workers fazem mais sentido na
oficina e na manutenção. No produto operacional, priorizar linguagem do negócio:
“Preparar correção”, “Conferir recebimento”, “Aguardando responsável”. Modelos,
tokens e tools ficam na administração, salvo quando forem necessários à decisão.
Uma aba “Elpis” é opcional; a capacidade pode estar distribuída pelas telas. [I]

## Exemplo: alteração de prazo de uma solicitação

Exemplo proposto [I], próximo do laboratório existente, sem afirmar demanda ou
implantação real. O operador abre a solicitação e pede: “Prepare novo prazo
considerando a pendência do fornecedor”. A API resolve a pessoa e a conta;
fornece ao agente apenas a solicitação, os vínculos permitidos e a política
vigente. Uma Function calcula o impacto conforme regra versionada; o modelo
resume a evidência e preenche uma proposta de prazo, sem alterar o ERP.

A página do objeto mostra prazo atual, prazo proposto, motivo, fontes e efeito
esperado. O gestor com alçada decide. Antes do efeito, o backend confere se a
revisão e a delegação continuam válidas. A mutação registra a decisão local e a
intenção de envio. O conector limitado atualiza o sistema de origem e confirma o
resultado por evidência consultável. Se houver timeout depois do envio, a pessoa
vê “Recebimento não confirmado” e a operação entra em reconciliação; não aparece
“Concluído” só porque a resposta do modelo terminou.

A conta fornece o significado de prazo, a fonte autoritativa e a alçada. A
Orison constrói e sustenta o pacote. A Elpis fornece execução e coordenação
técnica. O fornecedor do modelo faz inferência. O operador usa a plataforma; a
compra de plano individual só entra se a modalidade escolhida realmente a
exigir. O outcome seria medido pela redução de atraso ou retrabalho segundo
baseline, não pela quantidade de propostas geradas.

## Linguagens e forma de execução

Não há motivo demonstrado para reescrever toda a Elpis. Markdown/YAML continuam
úteis para autoria; Python para mecanismos e serviços; TypeScript/React para
frontend. O necessário é tornar explícitos contratos, dependências, identidade,
persistência e chamadas não interativas. Instruções em arquivos não substituem
serviço que aplique esses contratos. A escolha de um SDK pode exigir um adapter
na linguagem suportada, sem migrar o restante da plataforma. [I]

O piloto já fornece uma base Python e frontend TypeScript, além de rotas HTTP
para objetos, Functions, propostas, sessões, runs e outbox. A leitura estática
não prova adequação produtiva ou suporte direto aos três fornecedores. O caminho
mínimo a avaliar é estender essa base e encapsular inferência atrás de adapters,
antes de implantar o harness interativo completo em cada conta. [E e I: [API do
piloto][api], [base e deployment][base]]

CLI, SDK de agente e API de modelo são alternativas diferentes. A CLI pode ser
adapter supervisionado quando existir protocolo suportado, processo isolado e
termos compatíveis. Um SDK reaproveita um loop do fornecedor. API direta permite
usar o loop próprio da Elpis, mas deixa a Orison responsável pela execução de
tools, estado e recuperação. A escolha depende da tarefa; não é obrigatório usar
Claude, Codex e Antigravity simultaneamente. [I; fatos por fornecedor no
[catálogo de substratos](substratos-e-contratacao.md)]

## Estado inspecionado e lacunas concretas

A [inspeção seletiva desta rodada][worker-local] encontrou agentes versionados,
contexto filtrado, tools de busca e proposta, sessões, runs, traces, limites e
outbox no piloto. `propose-action` não aplica o efeito. A configuração registra
digest e recusa mudança sobre banco existente com `DEPLOYMENT_CHANGED`. Esses
mecanismos são bases de trabalho, não instalador multiloop. [E]

O código ainda conhece o domínio de solicitações; não foi localizado no recorte
instalador para adicionar/atualizar/remover loops independentes. A CLI permanece
restrita a loopback e seu login não envia OTP. A recuperação inspecionada marca
runs de serviço como `INTERRUPTED` e execuções AIP interrompidas como `FAILED`,
sem demonstrar retomada automática completa. O provider Kilo é opcional e a
restrição documental a dados sintéticos não constitui isolamento técnico de
rede. Esses pontos limitam reutilização direta como produto de cliente. [E e N;
relatório com caminhos e linhas]

O risco histórico de replay também foi reconferido: aplicação já registrada pode
devolver resultado em cache; envio posterior revalida o executor, mas não repete
a mesma checagem do aprovador. É hipótese estática de novo efeito após
revogação, não falha reproduzida nesta rodada. O contrato de autorização da
outbox deve fechar esse caso antes de implementação produtiva. O Chief leu os
trechos de `core.py` e `service.py`; nenhum teste foi executado. [E e I]

## Topologia, atualização e próxima prova

Primeira hipótese: uma implantação por conta, em host local dedicado ou ambiente
que o contrato aprovar, acessível aos usuários pela rede autorizada. Dados,
runtime, estado e credenciais separados por conta. Compartilhar versões de
software não implica compartilhar memória nem sessão de provedor. Inferência
remota continua saída de dados mesmo que a aplicação seja local. Uma instalação
em cada notebook adiciona sincronização e conflitos; só considerar se houver
requisito real. SaaS multitenant é outra decisão, não consequência do frontend
web. [I; norma local por padrão em arquitetura]

Release precisa preservar versão de agente e pacote usados por run, backups,
migração explícita, teste de compatibilidade e suporte. Rollback de código não
reverte automaticamente schema, dados ou efeitos no ERP. Separar telemetria
mínima de saúde de prompts e dados do cliente. Atualização remota e acesso de
suporte exigem concessão própria; não manter acesso universal da Orison por
conveniência. [I]

A prova sugerida para esta frente futura é um único loop sintético, usado pelo
frontend: leitura contextual, Function, proposta, decisão autorizada, mutação,
writeback simulado e reconciliação. Incluir sessão revogada, revisão obsoleta,
timeout após efeito, reinício, quota esgotada e usuário de outra conta. Depois,
provar um segundo deployment com o mesmo núcleo e pacote diferente. Isso mede
instalação e isolamento; promoção de base compartilhada exige também segundo
contexto que exercite a fronteira de customização, compatibilidade e lifecycle.
Duas cópias do mesmo domínio não demonstram essa generalização. Essa prova não
substitui a etapa 1 histórica da fábrica interna. [I]

A segunda REA deve responder ambiguidades específicas que ainda alterem esse
contrato: escopo de contexto, fronteira de Actions, eventos/retomada e encaixe
de agentes. Autenticação do produto, isolação, adapter e teste de uso da Orison
são engenharia própria; não dependem de reproduzir a pilha privada da Palantir.
[I]

[elpis]: /home/nobelhenrique/Elpis/ARCHITECTURE.md
[arquitetura]: /home/nobelhenrique/Palantir/orison/engenharia/arquitetura.md
[compatibilidade]:
  /home/nobelhenrique/Palantir/pesquisas/foundry-aip/relatorios/compatibilidade-elpis-ontology-aip-2026-11-27.md
[base]: /home/nobelhenrique/Orison/Engenharia/piloto/docs/base-e-deployment.md
[api]: /home/nobelhenrique/Orison/Engenharia/piloto/backend/api.py
[aip]: https://www.palantir.com/docs/foundry/aip/overview
[actions]: https://www.palantir.com/docs/foundry/action-types/overview
[omcp]: https://www.palantir.com/docs/foundry/ontology-mcp/overview
[marketplace]: /home/nobelhenrique/Orison/Tatico/marketplace-design/catalog.json
[ui-app]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/app-sobre-a-ontologia/produto.md
[ui-objeto]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/pagina-do-objeto/produto.md
[ui-aprovar]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/aprovacao-com-confirmacao/produto.md
[ui-fila]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/fila-de-aprovacao/produto.md
[ui-runs]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/execucoes-e-reconciliacao/produto.md
[ui-contrato]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/contrato-do-agente/produto.md
[ui-catalogo]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/catalogo-de-capacidades/produto.md
[ui-workflow]:
  /home/nobelhenrique/Orison/Tatico/marketplace-design/produtos/interfaces/editor-de-workflow/produto.md
[worker-local]:
  /home/nobelhenrique/.local/state/despacho/261207-101334-codex/relatorio.md
