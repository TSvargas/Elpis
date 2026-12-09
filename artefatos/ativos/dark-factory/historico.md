# Histórico e ponto de retomada

Conferência em 06 e 07-12-2026. O estudo anterior foi recuperado nos arquivos
persistidos, sem reconstruir o chat perdido. Fontes centrais: [relatório de
novembro][anterior], [notas revisadas][notas], [registro da Elpis][registro] e
[ficha seguinte][ficha]. A inspeção detalhada do Worker está preservada fora do
repositório no [relatório de recuperação][worker], com fontes por linha.

## Cronologia reconciliada

Em **21-11**, o registro já documentava produção de dados e prospecção, mas
também seis dossiês cujo encerramento dependeu de Nobel perceber a pendência.
Isso motivava distinguir ferramentas operacionais de uma linha que efetivamente
conclui seu trabalho. [R-hist: registro, linhas 1958–1984]

Em **22-11**, o parecer identificou trechos automatizados, sem prova de uma
linha agêntica repetível. `criar-capacidade` foi escolhido como piloto interno.
A auditoria encontrou descontinuidade entre ficha, escopo e prova de entrega. O
executor passou a vincular a decisão à identidade da ficha. O ensaio registrado
passou de 1/10 para 10/10 cenários, com cartão e executor reais, mas resposta do
Founder e Workers simulados. [D e R-hist: relatório anterior, linhas 3–29;
registro, linhas 2260–2274]

Em **23-11**, `criar-capacidade` v3 acrescentou conferência por unidade e
recibo. Um ensaio removeu parte de uma entrega: o validador estrutural ainda
passou, enquanto a conferência final bloqueou a omissão. A reconciliação de 13
entregas históricas recuperou destinos, mas não o par completo de ficha integral
e decisão vinculada em todos os casos. Isso não revogou autorizações históricas
nem criou aprovações retroativas. [R-hist e D: registro, linhas 2276–2312]

Em **27-11**, foi construído `scripts/engenharia/conferir-recibo.py`. O
mecanismo verifica integridade atual dos destinos a partir do recibo, mesmo sem
ficha original. A evidência histórica lista 13 cenários independentes; o
relatório do construtor lista outro conjunto de 21 verificações. Não somar esses
números como se fossem casos independentes de operação empresarial. [R-hist:
registro, linhas 3116–3152; relatório do Worker de recuperação]

Em **28-11**, o Chief recuperou entregas após perda de checkout temporário.
Executou integração, gerador e espelho Codex. O estado temporário do workflow
não foi recuperado. O registro explicitamente recusou tratar o episódio como
prova de fechamento autônomo integral. A identidade do Chief não permite deduzir
intervenção humana: o limite é a recuperação incompleta e o trabalho fora da
linha prevista, não a simples existência de revisão agêntica. [D, R-hist e I:
registro, linhas 3139–3159]

Ainda em **28-11**, entraram escopos por Worker, auditoria de delta e preflight
do índice gerado. O registro cita 95 testes aprovados e pede nova rodada real.
Nobel confirmou o programa de cinco etapas, com prioridade especial para
interrupções. A ficha da próxima rodada propôs regressões duráveis do leitor,
avaliadas também contra uma cópia que sempre retorna sucesso. O cartão da ficha
foi deixado sem resposta. [D e R-hist: registro, linhas 3161–3208; ficha e
cartão]

Em **01-12**, problemas observados nas construções Supabase e TestSprite
produziram novas exigências para teste de script e rebase da ficha. São deltas
da infraestrutura de construção, sem evidência de encerramento do programa Dark
Factory. [D e R-hist: registro, linhas 3482–3491]

## O que permanece na árvore atual

O inventário oficial executado pelo Chief nesta rodada listou **13 agentes, 104
tasks, três workflows e 23 domínios de KB**, sem domínio pendente. O mesmo
comando reportou zero erros e nove avisos de ceilings pendentes. Isso é checagem
estrutural atual, não teste de integração, autenticação ou autonomia. Comando:
`python3 scripts/engenharia/validar-ativos.py --listar`. [R]

O leitor `conferir-recibo.py` conserva o SHA-256 registrado em novembro:
`2d01fe1204370c0cf51a30e851c3c0c9b4f6f4a9087b6fadf448c18052b4a315`. A ficha
seguinte conserva o hash do cartão, registrado no manifesto deste dossiê. Porém,
`scripts/README.md` e `classificar-ativo.md` já não têm os hashes de base nela
declarados. A suíte proposta não está no destino
`scripts/engenharia/testes/conferir-recibo-teste.py`. Essas comparações foram
reconferidas pelo Chief por leitura e SHA-256. [E]

Assim, preservar a ficha não significa que ela continue aplicável à árvore
atual. A inferência estática é que a conferência de `antes` bloquearia a base
divergente. Não foi executado esse gate nem alterada a ficha. [E e I:
`scripts/engenharia/validar-ativos.py`, linhas 289–298]

O programa está documentalmente autorizado. O cartão da ficha específica estava
sem resposta na leitura de 06-12, com prazo de 01-12 já passado. Na retomada de
07-12, o Git mostrou sua remoção por alteração externa a esta pesquisa. A
remoção foi preservada e não permite inferir decisão. O conteúdo histórico pode
ser recuperado com
`git show 52f157e:founder/2026-11-28-dark-factory-etapa-1.md`. Autorização geral
e decisão sobre versão concreta não se resolvem automaticamente uma pela outra.
Antes de despacho, o próximo Chief deve reconciliar a instrução original, a
versão e o escopo. Este estudo não institui nova aprovação para trabalho já
autorizado e não adjudica uma decisão que não foi localizada. [D, E e I]

A ficha restringe a rodada a "Sem Claude" e o cartão diz "somente Codex". O
pedido atual de preparar a pesquisa para Opus não altera automaticamente o
contrato daquela execução. Não está explícito se a restrição alcança a condução
do Chief ou apenas Workers. A revisão dessa ambiguidade pertence à retomada da
ficha, não impede Opus de ler e analisar este dossiê. [D e I]

## Estado das cinco etapas

**1. Fechar uma linha real.** Há workflow v5, ficha, base, escopos, fechamento e
recibo. O piloto produziu leitor avaliado e integrado, com intervenção de
integração e perda de estado. Falta a rodada completa com evidência durável de
ponta a ponta, sob a base atual. [E, R-hist e N]

**2. Aceite funcional independente e recorrente.** Existem cenários históricos
independentes. A próxima ficha exige que a suíte rejeite uma implementação que
sempre retorna sucesso. A suíte durável dessa ficha e sua aplicação recorrente a
novas especificações não foram localizadas. Hash e conteúdo esperado são
necessários para integridade, mas insuficientes para comportamento. [D, E e N]

**3. Sobreviver a interrupções.** `wf` tem estado, lock, identificação do YAML e
retomada; handoff preserva entregas e separa coleta de revisão. A recuperação
real de novembro foi parcial. Não foi localizada prova deliberada da linha
completa recuperada sem reconstrução manual da história. [E, R-hist e N; fontes
de código no relatório de recuperação]

**4. Medir e promover.** Arc registra duração, handoffs, prompts e métricas
disponíveis. Não mede sozinho minutos ativos do Founder, correção do aceite ou
todos os elegíveis. A amostra antiga de 28 despachos não equivale à série de
operações proposta. Trinta casos continuam proposta inicial, sem limiar
ratificado por este dossiê. [D, E e N]

**5. Aprender e ampliar.** Há deltas concretos após falhas e um ensaio
diferencial que mostrou ganho. Não foi localizada série posterior que demonstre
persistência do ganho na mesma classe com custo e regressões. `piece aplicar`
registra aplicação/evidência; não prova o ganho por si. [D, E, R-hist e N]

## Deltas que evitam repetir diagnóstico antigo

`abstrair-cli` v8 já retirou o mecanismo incompleto do passo de planos e
introduziu revisão antes de classificar. Não repetir esse problema de novembro
como defeito atual desse workflow. Em contrapartida, `operacao-inbound` v1 ainda
declara a calculadora sem a entrada exigida pelo parser; a inspeção indica
lacuna na execução literal, não uma falha reproduzida nesta rodada. [E e I:
relatório de recuperação, seção 4]

TestSprite tem V1 de leitura e continua com validação pendente no contrato; isso
não constitui fábrica de avaliação funcional. Supabase tem ativação histórica de
leitura de projeto próprio, sem autorizar todas as mutações. Apollo tem
restrição registrada de `people-search` no Free. Status deve ser lido por
operação, runtime e principal, não apenas por marca. [D e R-hist: registro,
seções de 01-12; contrato de integrações]

As notas revisadas retiraram Fireflies da avaliação a pedido de Nobel. Preservar
essa exclusão mesmo diante de referências a binding em outros arquivos. O estudo
novo não testou Fireflies nem reabriu aquela conclusão. [D: notas revisadas e
programa de 28-11]

## Mapa das operações e limites

Dados públicos têm mecanismos determinísticos de lock, validação e publicação
atômica. Outbound tem shortlist, oposição, orçamento e upsert por CNPJ.
Controladoria tem diário de intenção, bloqueio de efeito incerto e observação
posterior. Agenda e comunicação têm contratos limitados por runtime. Esses
elementos são pontos de partida concretos; não formam, por simples soma, uma
linha empresarial integralmente provada. [E e I: relatório de recuperação, seção
5]

Os dois relatórios de Workers desta rodada encontraram um risco de navegação:
índices de KB ainda falam em ativação pendente onde contratos e registro
documentam ativações posteriores, como financeiro/CRM. Tratar isso como drift
documental; conferir o contrato e a operação específica. Nenhuma fonte foi
alterada nesta pesquisa para esconder a divergência. [D e I]

## Limites da reconstrução

O chat original não foi recuperado nem necessário para recuperar os documentos.
Uma consulta leve ao registro de memória do Codex não encontrou entrada direta
sobre Dark Factory; a continuidade veio da Elpis e do estado persistido da
pesquisa. Não houve varredura de todas as conversas privadas.

O Worker não localizou o despacho histórico `261127-181204-codex` nem o
diretório padrão de estado de `wf/Elpis`; overrides não foram investigados.
Essas são ausências no recorte, não prova de inexistência global. Testes
históricos permanecem históricos. A próxima prova deve guardar decisão, estado,
avaliação, entrega e aceite em local durável desde o início. [N e I]

[anterior]:
  /home/nobelhenrique/.local/state/deep-research/elpis-dark-factory/relatorio.md
[notas]:
  /home/nobelhenrique/.local/state/deep-research/elpis-dark-factory/notas/verificacao-revisada.md
[registro]: /home/nobelhenrique/Elpis/artefatos/registro-de-ativos.md
[ficha]:
  /home/nobelhenrique/.local/state/deep-research/elpis-dark-factory/etapa-1/ficha.md
[worker]:
  /home/nobelhenrique/.local/state/despacho/261206-214119-codex/relatorio.md
