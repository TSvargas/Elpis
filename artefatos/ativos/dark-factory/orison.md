# A fábrica no modelo Orison

Leitura documental e inspeção seletiva em 06-12-2026. Este texto destila o
cruzamento; o [relatório técnico de origem][worker] preserva referências por
linha e uma leitura mais extensa. A classificação aqui segue o índice deste
dossiê: E é inspeção estática e I é interpretação. No relatório do Worker, I
significa implementação inspecionada e H significa hipótese; não confundir as
legendas ao consultar a fonte.

## O que a Orison produz

A unidade causal é o loop, a unidade comercial é a conta e a unidade jurídica é
o contrato. A Orison vende mudança operacional mensurável e sustentada;
software, modelos e agentes são meios. A seleção por Problem × Account exige um
problema concreto numa conta elegível. Uma fábrica de código melhora a produção
de um meio, mas não qualifica a conta nem valida o resultado. [D e I:
constituição e seleção, referenciadas no relatório de origem]

O percurso documentado passa por seleção, compromisso econômico, contrato,
acesso legítimo, baseline/checkpoint, construção, operação autorizada, adoção e
outcome. O cliente conserva significado, autoridade e validação. O loop pode
incluir intervenção operacional humana; não exige que toda ação se torne uma
Action técnica. [D: [entrada Orison][entrada] e constituição]

Após outcome, SUSTAIN mantém verdade e saúde do loop, DEEPEN seleciona outro
problema na conta e LEARN produz aprendizado e candidatos a abstração. São
caminhos independentes. Expansão não precisa esperar promoção de componente;
repetição não autoriza transferir dados, contexto ou direitos entre clientes.
[D: [aprendizado][aprender] e [arquitetura][arquitetura]]

## Onde a Elpis entra

A Elpis fornece execução técnica e ativos sob contrato. A Ontology preserva
conhecimento e controle organizacional. Acesso a ferramentas e capacidade de
gerar código não conferem autoridade semântica ou institucional. O cliente
recebe uma solução; a arquitetura consultada preservava o harness da oficina no
ambiente Orison. O pedido de 07-12 acrescenta pesquisa de runtime Elpis custom
por cliente, integrado à representação da conta. O
[overview de instanciações](instancias-de-clientes.md) explicita essa evolução
proposta sem tratar o adapter como já implementado. Executar a lógica na conta
não concede autoridade institucional ao agente. [D e I]

Uma forma analítica de organizar o trabalho é distinguir três linhas: construção
de capacidades internas; construção e manutenção de software por conta; execução
de operações internas ou de clientes. São classes de produção, não novos
departamentos ou camadas canônicas. Compartilham mecanismos quando o contrato
permite, mas seus critérios de sucesso e alçadas diferem. [I]

A norma vigente prevê instância por conta, crescimento por DEEPEN e encaixe de
artefatos por interfaces declaradas. Local é o padrão; conexões com sistemas de
origem e modelos são exceções conhecidas. As portas de encaixe, compatibilidade
e atualização ainda aparecem como trabalho de desenho. Adotar execução cloud
porque um projeto público a usa não resolve essa decisão. [D e I: [AGENTS
Palantir][agents], decisões de 14-11; arquitetura de Engenharia]

## Peças reais e seus limites

Na Elpis, `criar-capacidade` transforma uma necessidade em ficha, construção por
camadas, projeções, validação e recibo. A conferência do recibo identifica
destinos e integridade; não determina utilidade empresarial. Há ativos de
prospecção, design, financeiro, contratos, agenda, reuniões e deployment, com
estados de ativação distintos. [D e E: inventário atual e
[histórico](historico.md)]

No piloto, a inspeção encontrou Function sem efeito, proposta, controle de
aplicação, chave de idempotência, revisão, verificação de aprovador e outbox. O
destino externo é simulado. A cadeia contém peças concretas de uma operação
governada, mas não demonstra operação com cliente. [E: relatório de origem,
seção 3; `piloto/backend/functions.py`, `core.py` e `service.py`]

Em `service.py`, `dispatch` bloqueia reenvio quando há `SENDING` ou `UNKNOWN`. A
simulação permite perder resposta depois do commit no destino. `reconcile`
consulta o recibo e compara o digest esperado. O próprio comentário do código
limita a garantia de ausência ao simulador: outros conectores podem não oferecer
essa consulta conclusiva. O Chief reconferiu esse trecho sem executá-lo. [E:
[service.py][service], linhas 568–623]

Esse limite é central para operações empresariais: a retomada precisa conhecer o
contrato do destino. Uma engine pode preservar perfeitamente sua história e
ainda não saber se uma cobrança foi criada depois de um timeout. Não se resolve
isso apenas com mais contexto para o modelo. [I]

A Controladoria já possui mecanismo semelhante de intenção anterior à chamada,
digest, guarda e observação posterior. A task financeira própria exige concessão
específica do Nobel. Isso oferece material para estudar recuperação sem
transferir automaticamente a autorização da conta Orison a contas de clientes.
[E e D: `scripts/controladoria/controladoria.py`, linhas 153–220;
`tasks/controladoria/financeiro/operar-financeiro.md`]

O avaliador do piloto inspecionado declara `contract-evaluation` e
`model_quality_claim: False`. Verificar ferramentas, estado e resposta esperada
não equivale a comprovar a qualidade representativa do modelo. Tampouco
avaliação técnica confere autoridade de execução. [E e I:
`piloto/backend/aip.py`, linhas 572–627]

## Quatro verificações separadas

Verificação determinística pode conferir schema, versão, digest, permissão
técnica e pós-condição. Revisão crítica independente examina fidelidade,
alternativas e riscos. Avaliação de IA examina comportamento numa distribuição
de casos. Validação institucional pertence ao titular do significado,
autoridade, adoção e outcome. Nenhuma substitui automaticamente as demais. [I,
apoiada nos gates de constituição, decisões e ontologia citados pelo Worker]

O workflow de criação inspecionado não contém etapa explícita de outro revisor
no fechamento; isso não exclui revisão exigida pela ficha ou por contratos
específicos. Também não foi localizada uma abordagem obrigatória universal de
evals antes de Action no corpus. A futura linha precisa declarar seu oráculo,
escopo e independência, não presumir que o validador geral já os fornece. [D, E,
N e I]

Ceiling `VIOLADO` gera erro no validador, enquanto `PENDENTE` gera aviso. Logo,
saída zero do validador não comprova conexão autorizada. A ativação possui gate
próprio. É uma distinção concreta entre consistência documental e
disponibilidade operacional. [E: `validar-ativos.py`, linhas 663–667; D:
diretriz de criação, linhas 280–294]

## O retorno econômico pretendido

A capacidade disponível deve financiar implantação, SUSTAIN, reposição de
cancelamentos, gestão, revisão e contingência. Quantidade de agentes não é
capacidade de assumir obrigações com clientes. O ganho da fábrica precisa
reduzir trabalho total por resultado aceito e obrigação futura, não apenas tempo
de escrita de código. [D e I: [capacidade][capacidade]]

O corpus usa premissas ainda não medidas: 105 horas mensais disponíveis, 55
horas por novo loop, 4–8 horas de SUSTAIN mensal e cenários de cancelamento. A
referência de R$ 250/h do Founder é provisória. Esses números não são telemetria
atual nem forecast validado. O estado de zero loops pertence à fotografia
documental de novembro; esta pesquisa não consultou a carteira comercial atual.
[D: capacidade; [RETOMADA][retomada] delimita o piloto]

Para avaliar uma linha, decompor preparação, execução, conferência, retrabalho,
atenção do Founder e manutenção. Um ganho local de tokens pode gerar mais
revisão ou aumentar versões sustentadas. A terceira cópia é gatilho de análise
econômica, não autorização de promoção. Reuso exige segundo contexto,
invariante, direitos e responsável por compatibilidade. [I e D: aprendizado]

O vetor de maior retorno não está demonstrado apenas pelo corpus. Pode ser
construção, operação repetitiva ou sustentação. A medição de uma linha deve
mostrar onde tempo e erro realmente se concentram antes de introduzir um runtime
adicional ou abstração geral. [I]

## Aplicações concretas a investigar

**Engenharia interna:** a linha histórica de criação de capacidade é o candidato
de continuidade já escolhido. A prova precisa incluir resultado correto,
integração, recuperação e custo. O próximo passo é reconciliar a ficha, não
escolher novamente um piloto por novidade. [D e I]

**Controladoria:** conciliação de recebíveis próprios em modo sombra pode
avaliar divergências e esforço sem pressupor mutação financeira. A existência de
binding e diário torna a hipótese testável; a concessão para eventual escrita
permanece específica. [I; proposta, não execução autorizada]

**Aquisição:** medir qualidade de uma shortlist por identidade, elegibilidade e
utilidade para Problem × Account. Quantidade de registros e associação cadastral
não comprovam reunião ou venda. A operação de envio tem contrato separado. [I,
apoiada no limite do piloto comercial histórico]

**Design:** uma linha pode receber briefing, DS vigente, conteúdo permitido e
formato; produzir peça; conferir layout, legibilidade, marca e estados; e reter
publicação até a autorização aplicável. Avaliar qualidade da peça e resultado de
campanha separadamente. Essa é uma hipótese de linha, não capacidade autônoma
comprovada. [I]

**Cliente:** a fila administrativa se aproxima do domínio sintético do piloto,
mas proximidade técnica não prova demanda. O primeiro loop depende de uma conta
concreta, baseline, limiar, delegação e adoção. A fábrica não deve criar uma
oferta fixa nem antecipar dado real para provar uma arquitetura. [D e I]

## Divergências que o Chief precisa conhecer

O mapa da Orison sugere compensação após falha, enquanto a conversão vigente
registra compensação ausente. Ler o mapa como intenção nesse ponto. README do
piloto e RETOMADA divergem nos números históricos de testes; a RETOMADA é a
entrada técnica indicada. Nenhum desses números foi reproduzido agora. [D:
relatório de origem, seção 5]

`ARCHITECTURE.md` da Elpis combina trechos de épocas diferentes: cinco tópicos
no início e tabela antiga com quatro; também preserva referência histórica a
commands de tasks, enquanto AGENTS vigente restringe gerados a agentes e
workflows. São alertas de atualidade, não autorização para reformar o arquivo
nesta tarefa de pesquisa. [D e E: relatório de origem, seção 5]

Não foi localizada prova integrada Elpis–piloto–cliente com autoridade, efeito
real e outcome. A documentação conserva lacunas de ficha, delegação, interfaces
e compensação; a RETOMADA ainda pede teste de uso. Manter essas lacunas
explícitas impede que a Dark Factory seja usada como nome para presumir que a
implantação institucional já aconteceu. [N e I]

[worker]:
  /home/nobelhenrique/.local/state/despacho/261206-214120-codex/relatorio.md
[entrada]: /home/nobelhenrique/Palantir/orison/README.md
[agents]: /home/nobelhenrique/Palantir/AGENTS.md
[arquitetura]: /home/nobelhenrique/Palantir/orison/engenharia/arquitetura.md
[aprender]: /home/nobelhenrique/Palantir/orison/engenharia/aprendizado.md
[capacidade]: /home/nobelhenrique/Palantir/orison/controladoria/capacidade.md
[elpis]: /home/nobelhenrique/Elpis/ARCHITECTURE.md
[retomada]: /home/nobelhenrique/Orison/Engenharia/piloto/RETOMADA.md
[service]: /home/nobelhenrique/Orison/Engenharia/piloto/backend/service.py:568
