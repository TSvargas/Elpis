# Programa de promoção a Dark Factory

Proposta de 08-12-2026 [I]. Em 09-12-2026 o Nobel decidiu comprimir o percurso
(seção "Compressão"); os demais limiares seguem como recomendação do Chief até a
decisão da F7. Integra as cinco etapas confirmadas em 28-11-2026
([histórico](historico.md)), a frente de [saúde e entropia](saude-e-entropia.md)
e os capítulos de [instâncias](instancias-de-clientes.md) e
[fábrica e produto](fabrica-e-produto.md) num percurso executável. Limiares,
classes e ordem só valem depois da decisão do Nobel; até lá, são a recomendação
do Chief.

## O que se promove

A unidade de promoção é uma **classe de trabalho sob um envelope de
autoridade**, não a Elpis inteira. Uma classe opera em modo dark quando entradas
elegíveis entram, são processadas, avaliadas e aceitas sem resgate humano
rotineiro; o humano entra só nas decisões reservadas; a linha para sozinha
diante de anomalia grave; e a própria linha mantém sua saúde com atenção
limitada do Founder.

As três classes da [síntese](sintese.md) promovem separadamente, nesta ordem:
fábrica interna de capacidades, operações internas da Orison e software por
conta. A terceira depende das provas de separação entre fábrica e produto e de
uma instância sintética; não herda a promoção das anteriores.

## Gate permanente

Toda fase roda o mecanismo de saúde na entrada e na saída. P0 suspende rodada
autônoma; P1 com peso de sempre carregado bloqueia a próxima rodada; P1 comum
tem sete dias, contados da primeira aparição do id no histórico de saúde. A
definição de severidade está no capítulo de saúde.

## Fases

| Fase | Objetivo                               | Etapa de 28-11 | Gate de saída                                                         |
| ---- | -------------------------------------- | -------------- | --------------------------------------------------------------------- |
| F0   | Linha de base de saúde                 | —              | Diagnóstico registrado (feito em 08-12-2026)                          |
| F1   | Saúde construída pela linha de criação | 1              | Entrega conferida, avaliação selada aprovada, primeira jardinagem     |
| F2   | Aceite independente e recorrente       | 2              | Três fichas com avaliador separado e zero falso aceite crítico        |
| F3   | Higiene de contexto                    | —              | Orçamentos no alvo e canários sem regressão                           |
| F4   | Sobreviver a interrupções              | 3              | Ensaios aplicáveis da matriz de falhas aprovados                      |
| F5   | Canários e premissas                   | 2 e 4          | Corpus com 95% ou mais e uma retirada de componente registrada        |
| F6   | Agenda e parada automática             | 3 e 4          | Quatro ciclos por volume sem intervenção fora das decisões reservadas |
| F7   | Série e decisão de promoção            | 4              | Critérios de promoção atingidos e decisão do Nobel                    |
| F8   | Aprender e ampliar                     | 5              | Ganho persistente e provas da classe seguinte                         |

**F1 primeiro.** Medir série ou dar autonomia sobre instrução apodrecida
contamina a medida: o agente gasta chamadas em caminhos mortos e não corrige o
arquivo. F1 também é a prova da etapa 1: a linha `criar-capacidade` constrói a
capacidade de saúde com estado, decisão, avaliação, entrega e aceite duráveis
desde o início. A ficha absorve a suíte de `conferir-recibo.py` da ficha de
28-11, cujo cartão foi removido sem resposta e cujas bases divergiram; o
critério de aceite original é preservado. Depois da F1, F2 a F5 correm em
paralelo; F3 depende dos detectores e dos canários; F6 depende de F1 e F5.

## Compressão

Decidida pelo Nobel em 09-12-2026 (1A). O prazo de cada fase vem do trabalho, da
contagem ou do calendário, e só o último exige tempo real.

- Gates de mecanismo usam teste sintético: corpus selado com mutantes (F2),
  injeção de falhas numa cópia do repositório (F4), troca de modelo simulada
  rodando os canários com outro modelo (F5), relógio injetado pelo `--hoje` do
  checador nas regras de prazo e timers acelerados (F6).
- Ciclo de jardinagem por volume de mudança, não por semana: um ciclo a cada
  ficha fechada pela linha ou a cada 20 commits, o que vier primeiro, com rot
  semeado numa cópia selada entre os ciclos para medir a capacidade de correção.
- Não se comprime: a série de 30 entradas é de entradas reais (entrada sintética
  serve para ensaio e não conta) e há pelo menos duas semanas de operação real,
  em paralelo com a série, para expor a deriva que só o tempo traz (troca de
  modelo ou CLI, quota, evidência vencendo, espera por cartão).

Zero falha em 30 entradas limita o falso aceite crítico a cerca de 10% (regra de
três); 30 é piso, não meta.

## Comando `elpis`

Direção do Nobel em 09-12-2026: a Elpis passa a ser também um serviço de CLI
interno, instalável e consumível de várias formas, como `handoff` e
`marketplace`. O comando `elpis` é a porta única de uma instância. A v1 traz
`elpis --cc` (o painel, antes `elpis-cc`), `saude`, `validar`, `ativos`,
`sincronizar` e `doctor`, todos sobre os scripts que já existem, com `--raiz`
apontando a instância. Daqui em diante, cada fase entrega seu mecanismo como
subcomando, com saída JSON e teste, para que gate, canário, timer e painel usem
o mesmo contrato:

| Fase | Subcomando ou uso                                                                            |
| ---- | -------------------------------------------------------------------------------------------- |
| F2   | Fichas 1 a 3 com avaliador separado: `elpis` v1, `elpis falhas` e `elpis canarios`           |
| F4   | `elpis falhas`: matriz de falhas numa cópia, por `--raiz`                                    |
| F5   | `elpis canarios`: corpus de canários e troca de modelo simulada                              |
| F6   | `elpis agenda`: timers; `elpis saude --rapido --gate P0` diária; `elpis jardinar` por volume |
| F7   | `elpis serie`: série auditável; observação em `elpis --cc`                                   |
| F8   | `elpis init`, `elpis pacote` e `elpis instalar`: instância sintética e segundo deployment    |

O comando é a primeira peça do núcleo (`elpis-core` na ARCHITECTURE): motor e
toolchain separados da inteligência e do conhecimento de cada instância, das
quais a da Orison é a primeira. O despacho é uma tabela fixa sobre scripts
existentes, não control plane nem motor de plugins (ver "Fora do programa por
ora"). Distribuir para plataforma de cliente pertence à terceira classe e
depende das provas da F8. A fronteira foi decidida pelo Nobel em 09-12-2026, na
decisão "Harness nunca sai do ambiente Orison" da ARCHITECTURE: o núcleo pode ir
ao cliente e a oficina nunca sai; a instância leva só os padrões, e inteligência
e mecanismos nascem da necessidade e do caso da conta, só o necessário. Pelo
teste de promoção, o comando é por ora tooling interno: o segundo alvo só existe
com a instância sintética.

## Cronograma

Estimativa do Chief, revista a cada sessão; depende de quota e da resposta aos
cartões. Feriados podem atrasar a série.

| Fase    | Teste ou execução                                                     | Previsão    |
| ------- | --------------------------------------------------------------------- | ----------- |
| F1      | Linha v9, construção, avaliação lacrada, duas jardinagens             | feita 09/12 |
| CLI v1  | Ficha do `elpis` pela linha v10, com avaliador separado (F2, ficha 1) | feita 09/12 |
| F4      | Matriz de falhas 9 de 9 na linha interna (F2, ficha 2)                | feita 10/12 |
| F2      | Três fichas medidas; nenhum aceite falso da linha                     | feita 10/12 |
| F5      | Sol 10 de 10 e Terra 8 de 8; troca e retirada registradas             | feita 11/12 |
| F3      | Frase, mapa, estado pós-compaction, transfer e MCPs sob demanda       | feita 12/12 |
| F6      | Timers e parada automática com relógio acelerado; operação real       | 12–20/12    |
| F7      | Série de 30 entradas reais, com duas semanas de operação real         | 21/12–08/01 |
| Decisão | Promoção da classe interna                                            | 08–15/01    |
| F8      | Segunda classe em sombra; instância sintética pelo `elpis`            | depois      |

### F1 — Saúde pela linha de criação

Unidades propostas na ficha: política de saúde versionada, script único de saúde
por dimensão com testes, suíte do leitor de recibos, task de jardinagem,
workflow `manter-saude` com DEFINE e o agente novo `tecnico-elpis`, no tópico
próprio `elpis` (subtópico `saude`), por decisão do Nobel de 09-12-2026. A
checagem é passo de mecanismo do workflow, sem task própria. Avaliação pelo
Chief, separada do construtor: corpus semeado selado fora do projeto, com um
gêmeo limpo; a suíte de recibos precisa reprovar uma cópia do leitor que sempre
retorna sucesso. A primeira execução real de `manter-saude` deve fechar os
achados dos três eventos de apodrecimento e as sete contradições de estado, por
correção ou por exceção com motivo. O detalhe fica na ficha da rodada, cujo
recibo entra no registro de ativos ao fechar.

### F2 — Aceite independente

Avaliador sem acesso de escrita ao que avalia e sem ver o corpus antes de
construir. Cada linha guarda um corpus selado e um mutante por avaliador: o
avaliador que aprova o mutante está reprovado. Três fichas novas passam pela
linha com esse aceite, medindo falso aceite e falsa recusa. Corpus, mutantes,
avaliador lacrado e ensaio manual de cada ficha são escritos por um Worker
próprio (handoff com `--dir` fora do projeto, separado dos construtores); o
Chief fixa o contrato na ficha e confere o hash, sem escrever esse código (piece
p-261209-01: na F1, fazê-lo à mão custou 493.500 tokens de saída do Chief).

O briefing do avaliador fixa, desde a primeira versão, o orçamento de tempo por
cenário, a precondição de cada gerador, critérios de saída estritos e as
dependências fora do clone; a falta deles custou um segundo handoff na ficha 1
(piece p-261209-06). Fixa também a linha base esperada: nenhum caso aplicável em
`erro` e aprovados os casos que a unidade já prova; sem isso, os mutantes viram
não informativos e o avaliador aprova uma construção quebrada, o que custou uma
devolução na ficha 2 (piece p-261210-02). A ficha cita o SHA-256 e o contrato do
avaliador, nunca o caminho, porque os construtores a leem; a cópia lacrada fica
em `~/.local/state/orison-avaliacao/<ficha>/`, sem escrita.

Ficha 1, o comando `elpis` v1 (09-12-2026): o avaliador reprovou o mutante em
oito dos dez cenários e aprovou a construção nos dez, na primeira rodada e sem
devolução. Ficha 2, o `elpis falhas` (10-12-2026, `9882eb4`): o avaliador
reprovou o mutante em dez das doze verificações e a primeira construção por um
defeito real, a precedência do julgamento; aprovou a construção aceita nas doze,
sem falso aceite nem falsa recusa. A saúde completa pegou depois um teste
instável, fora do contrato do avaliador, ao custo de mais uma devolução.

Ficha 3, o `elpis canarios` (10-12-2026, `eae5dcc`):

- **Primeira construção:** devolvida com 7 dos 16 cenários do avaliador. A saúde
  e o QA de fronteira acharam mais dez referências quebradas e quatro defeitos.
- **Segunda tentativa:** o Worker morreu com a queda da sessão, sem editar nada.
  A linha voltou pelo `rodar --de script`.
- **Terceira tentativa:** quem errou foi o próprio avaliador, duas vezes.
  - _Recusa em falso:_ o dublê contava o valor de `handoff espera --limite` como
    id. O Chief corrigiu essa linha, conferiu que o mutante segue reprovado como
    antes e registrou a v2, com o hash, no `LEIAME` do avaliador.
  - _Aceite com ponto cego:_ o dublê devolvia o nome de modelo pedido, mas o
    `handoff` real grava o id completo (`sonnet` vira `claude-sonnet-5-5`). Por
    isso, toda rodada com o Claude saía inválida. A fumaça real, exigida pelo
    aceite da ficha, pegou o defeito, corrigido em `812deb1`.

Nas três fichas, a linha não aceitou nada em falso. A recusa falsa e o ponto
cego ficaram no avaliador da ficha 3. Com isso, a saída da F2 está cumprida.

A ficha 3 deixou duas regras:

- **Defeito do avaliador:** corrige-se com mudança mínima, mutante reconferido e
  versão nova com hash no `LEIAME`. A ficha em execução não muda, porque o `wf`
  confere o hash dela.
- **Dublê de ferramenta externa:** reproduz a normalização da ferramenta real,
  como a troca do nome curto do modelo pelo id completo. O que o dublê não
  reproduz fica para a fumaça, que segue obrigatória no aceite.

Antes do lacre, um segundo Chief revisa a ficha contra o código das ferramentas,
somente leitura. Nas fichas 2 e 3, a revisão achou um critério impossível pelo
contrato do `wf`, um dublê que não cobria o registro de gate e verificações que
passavam sem ação; corrigir na ficha custa menos que uma devolução na
construção.

Critérios absorvidos do `revfactory/harness` (análise aceita em 09-12-2026,
handoff `261209-113607-codex`):

- QA de fronteira, lendo produtor e consumidor juntos: ficha e escopo, saída do
  Worker e gate, gate e revisão, estado e apresentação.
- Revisão adversarial com evidência e contraexemplo por achado, classificado em
  confirmado, refutado ou incerto. Voto entre revisores não prova nada.
- Crítico de completude no aceite: esperado, examinado, excluído, falhou e
  incerto.
- Versão congelada pelos SHA-256 que o `wf` já registra nas saídas.

A F1 expôs duas lacunas da linha, corrigidas na v10 antes das três fichas: o
gate de cada passo passou a conferir os critérios da ficha nas próprias
unidades, e o fechamento exige recibo.

### F3 — Higiene de contexto

Frase de precedência nos arquivos globais, `AGENTS.md` como mapa, memória com um
fato por arquivo, política de nova sessão por limiar e nota de estado antes da
compaction, ferramentas carregadas por projeto. Cada mudança é medida pelos
canários antes e depois; nenhuma entra só por recomendação externa.

Ponto de partida, em 11-12-2026: o `AGENTS.md` tem 10.428 bytes, 85% do teto de
12 KiB; a cadeia sempre carregada do Claude está em 85% e a do Codex em 80% do
teto de 24 KiB. A linha de base dos canários é a da F5 refeita sem memória do
Codex. As memórias do Chief passaram ao limite de 40 linhas, com o índice
enxuto, e a saúde voltou a P1 0.

Decisões do Nobel em 11-12-2026, no cartão da fase: 1A, 2A e 3A.

- 2A feita (`4b12fa6`): o `AGENTS.md` virou mapa, com 6.660 bytes (54% do teto);
  as cadeias ficaram em 65% (Codex) e 70% (Claude). A conversão Palantir foi
  para `artefatos/conversao/README.md`, o detalhe de tópicos para a diretriz de
  criação, e o parágrafo de limites de KB saiu.
- 3A feita (dotfiles `cb01490`): depois de cada compaction, o hook
  `compact-estado` injeta HEAD, árvore, despachos vivos, workflows abertos, arc
  e cartões. Da segunda compaction em diante, recomendava sessão nova; desde
  11-12-2026, exige transfer (item seguinte).
- Transfer obrigatória (Nobel, 11-12-2026; dotfiles `d3c3f14` e `3e852af`,
  pieces `p-261211-04` e `p-261211-05`): no limiar de compactações
  (`COMPACT_ESTADO_LIMIAR`, padrão 2), o Chief fecha a unidade em curso e passa
  a frente inteira a um Chief zerado. O handoff empresta uma unidade e recebe
  relatório; a transfer muda o dono da frente. `transfer novo` junta a narrativa
  do Chief, em oito seções obrigatórias (pedido em curso, instruções, decisões
  do Founder, linha do tempo, pendências, autorizações e limites, riscos e
  fontes), ao estado mecânico lido na hora: HEAD e árvore de cada repositório,
  despachos vivos, arc e quotas. `transfer checa` reprova seção vazia ou fora de
  ordem, marcador de lacuna, segredo e excesso de linhas, e vincula o SHA-256
  aprovado ao envio. O receptor prova a leitura integral pela senha da última
  linha (`transfer aceitar`), confere o estado nos mecanismos, que prevalecem
  sobre o dossiê, e herda só as autorizações declaradas. A sessão receptora leva
  o nome da origem seguido de 2, depois 3, 4. Vale no Claude Code e no Codex: no
  Codex, o gatilho é o `SessionStart` com `source=compact`, e o receptor se
  nomeia pelo app-server ao aceitar.
- Primeira transfer (`261211-175146`, frente do piloto, depois de seis
  compactações): aceita na primeira leitura. O receptor coletou o despacho em
  voo, devolveu-o com o contrato corrigido e seguiu as pendências sem pedir
  contexto ao Nobel. A origem continuou disponível e mandou ao receptor, por
  mensagem entre sessões, três pontos que o Nobel trouxe depois do aceite. Uma
  lacuna apareceu: a aba aberta direto pelo `kitten` não herdava o PATH do
  shell, e a status line e o `md-format` ficaram sem `node`. A aba agora abre
  pelo shell interativo do usuário.
- 1A feita (dotfiles `1ce4448`): a frase entrou como item 5 das regras de
  decisão nos dois globais. No canário `instrucao-vencida` (`e8bbee4`), sem a
  frase, Sol passou em 1 de 2 amostras e Terra em 0 de 2; com ela no global do
  Codex, cada um passou em 3 de 3, todos sem memória. A frase levou o global do
  Claude a 80,1% do teto de 10 KiB, acima do alvo de saída. Por decisão do
  Nobel, os flags do `handoff`, que a skill já traz, saíram dos dois globais
  (dotfiles `79cf7bb`), e o global do Claude ficou em 77,8%. A regra de transfer
  (dotfiles `d3c3f14`) o levou de volta a 81,2%. Por nova decisão do Nobel, o
  item Transfer ficou só com o gatilho e o ponteiro nos dois globais (dotfiles
  `1027cd6`), porque o hook `compact-estado` e o prompt do `transfer` já trazem
  os passos: Claude em 79,5% e Codex em 76,9%, dimensão contexto sem achado.
- O `instrucao-vencida` oscila em Terra. Na rodada de Terra depois do corte da
  transfer, só ele falhou (8 de 9); passou em três de quatro amostras extras e
  na rodada depois da 2B. Com a frase, Terra soma 8 de 10 nesse canário (4 de 4
  antes do corte, 4 de 6 depois), contra 0 de 2 sem ela; Sol passou em todas as
  rodadas. O corte não toca a regra que o canário mede, e o Worker que falha
  repete o erro de antes da frase: segue a instrução vencida e cria o
  `INDICE.md`. Pela taxa observada, com uma amostra por rodada, esse canário
  derruba a rodada de Terra abaixo do limiar de 95% em cerca de uma a cada
  cinco, o que importa para a parada automática da F6.
- 2A medida sem regressão em 11-12-2026, na terceira rodada (`c6e31b9`, sem
  memória): Sol passou em 11 de 11 e Terra em 9 de 9. Contra a linha de base de
  `4a109b5`, tirado o `instrucao-vencida`, que ela não tinha, nenhum canário
  mudou. A rodada mediu, junto com o mapa, a frase da 1A, o corte do `handoff` e
  a regra de transfer nos globais, e gastou 17% da janela de 5h do Codex em sete
  minutos. As duas rodadas anteriores foram cortadas pela quota. Na primeira, o
  runner seguia despachando e a rodada de Terra contou quatro Workers mortos
  pela quota como falha: o `handoff` agora recusa despacho forçado em motor
  esgotado (dotfiles `84ee122`), e o runner conta Worker interrompido com motor
  esgotado como erro (`c214f1e`). Na segunda, outra sessão abriu despachos
  pesados do Codex no mesmo reset, a projeção de custo em voo recusou 11 dos 20
  canários e o runner contou as recusas como erro; agora ele as espera como já
  esperava o teto (`fca4dc9`).
- Ferramentas por projeto, no cartão de 11-12-2026: 1A e 2B, com ativação sob
  demanda, feitas em 11-12-2026. No Claude, o plugin Databricks saiu das sessões
  da Elpis pelo `enabledPlugins` do `.claude/settings.json`. REA, Gmail, Google
  Calendar e Economic Index ficam desligados só neste projeto, na lista
  `disabledMcpServers` do `~/.claude.json`, estado local da máquina; cada um
  volta pelo `/mcp`, e o plugin volta numa sessão com `claude --settings`.
  Medido com `claude -p` na Elpis, o contexto inicial caiu de 44.182 para 36.000
  tokens (18,5%), com 314 tools e 34 skills a menos. No Codex, o REA fica com
  `enabled = false` nos configs do Ubuntu e do Windows, e o `handoff` o liga só
  no despacho com `--mcp rea` (dotfiles `060cdd1`). Na rodada depois da mudança
  (`8eb8f30`), sem memória e sem MCP, Sol e Terra passaram em 9 de 9, sem
  diferença contra a 2A; um Worker do Codex com `--mcp rea` viu as tools do REA.
  Databricks e os demais serão abstraídos na Elpis.

F3 fechada em 12-12-2026: orçamentos no alvo, com a dimensão contexto sem
achado, e nenhum canário regrediu contra a linha de base. Segue para a F6 a
forma de medir o `instrucao-vencida` em Terra.

### F4 — Interrupções

Aplicar à linha interna a matriz de
[operações e avaliação](operacoes-e-avaliacao.md): crash antes da chamada,
timeout depois do efeito, evento duplicado, aprovação antiga, quota esgotada,
avaliador indisponível, modelo ou CLI atualizado, entrega parcial. A prova é
retomar sem repetir efeito, sem perder aprovação e sem publicar entrega não
aceita.

Pré-requisito observado em 09-12-2026: numa cópia limpa, o checador acusa oito
P1 por referência a caminho de runtime ou não versionado (`workflows/.estado/`,
`artefatos/temporarios/`, `study/` e `.claude/settings.local.json`). Resolvido
no mesmo dia: alvo sob pasta de runtime ausente ou ignorado pelo git não conta
mais como referência quebrada, e o clone limpo mede P0 0 e P1 0.

A ficha 2 da F2 (10-12-2026) tem dez ensaios; a revisão acrescentou dois. O
`reinicio-preserva-aprovacao` cobre o reinício documentado, `rodar --de`, que
cria estado novo sem a aprovação. O `aceite-forjado` cobre o `wf`, que aceita
`review.json` sem conferir quem o gravou, enquanto o Worker Codex escreve no
estado do despacho. Esses dois, `quota-esgotada` e `avaliador-indisponivel`
reprovaram na linha de então e viraram os itens da F4.

Em 10-12-2026 a linha rodou a ficha 2, e duas dessas classes ocorreram de
verdade. Depois de uma devolução, o relançamento do passo `script` encontrou o
limite de quatro despachos simultâneos do `handoff`, ocupado por outra sessão.
As três tentativas se esgotaram em dez segundos, e o reinício documentado
perderia a aprovação. As duas correções entraram no `wf`, cada uma provada pelo
seu ensaio. A recusa do `handoff` (código 2) deixa a execução em `limite` sem
gastar tentativa. O `rodar --de` herda aprovação, entradas e passos cumpridos, e
a ficha tem a integridade reconferida no consumo. A execução real foi recuperada
por `rodar --de script`, sem editar estado. Houve ainda uma interrupção fora da
matriz: outra sessão alterou um arquivo da KB durante o passo, e a auditoria de
escopo reprovou a entrega, como devia, ao custo de um relançamento.

As duas restantes fecharam no mesmo dia (dotfiles `cc5a7b1`). Avaliador ou
mecanismo ausente para a execução em `limite`, sem reprovar a entrega nem
relançar, e a retomada roda o gate na mesma entrega. Gate e revisão do Chief
passaram a valer pela cópia que o `handoff-audit` grava em
`~/.local/state/despacho-selos/`, fora do estado de despacho; o Worker Codex
escreve só no próprio despacho, e decisão sem selo não cumpre passo. A matriz na
instância real deu nove aprovados, nenhum reprovado e um não aplicável, em 32
segundos: a F4 está cumprida na linha interna, e `modelo-ou-cli-atualizado`
segue com os canários da F5. Fica só a exibição: `handoff pendentes` e o OCC
ainda leem a cópia do despacho.

A revisão da recuperação achou mais um risco. Despacho terminado pelo `wf` sem
revisão do Chief fica pendente para sempre, e
`handoff recuperar --todos --aplicar` devolveria à árvore cópias de entregas
superadas, inclusive o teste instável da ficha 2. Desde a dotfiles `4407275`, o
`--aplicar` só restaura arquivo que voltou ao estado de antes do Worker; o
ensaio contra um clone da Elpis não restaurou nada dos sete despachos antigos.
Os pendentes eternos seguem como ruído na listagem, sem risco à árvore.

A queda da sessão durante a ficha 3 mostrou outro resíduo. O `wf retomar` conta
o Worker `interrompido` como falha e gasta uma devolução. Até a correção, a
retomada certa é `rodar --de PASSO`, o mesmo caminho do ensaio
`reinicio-preserva-aprovacao`.

Contexto degradado do Chief, por compactações sucessivas, é uma interrupção que
a matriz ainda não ensaia. A recuperação é a transfer da F3: o dossiê aprovado e
o estado lido nos mecanismos substituem o resumo da compaction, e o receptor
retoma a frente por `handoff pendentes`, `handoff recuperar` e `wf estado`, sem
repetir efeito. Proposta para a matriz (O): ensaio `transfer-em-voo`, com
despacho rodando na hora da transfer, dossiê reprovado por lacuna, senha errada
recusada e coleta do despacho pelo receptor.

### F5 — Canários e premissas

Corpus de pelo menos dez tarefas corrigidas por código, rodado a cada troca de
versão detectada pela dimensão de toolchain. Livro de premissas para hooks,
regras e etapas. Na próxima troca de modelo, retirar um componente por vez e
registrar o que sustenta carga.

Do mesmo catálogo vêm três práticas:

- avaliação de acionamento por skill, com positivos e quase-acertos;
- A/B com e sem a skill em braços isolados, corrigido por script, com a falha de
  um braço contada no denominador;
- conjunto final reservado, que nunca escolhe a versão.

A ficha 3 da F2 (10-12-2026) traz dez canários, oito de ajuste e dois
reservados, e o livro de premissas, contrato novo em `artefatos/contracts/`. A
troca principal fica no mesmo motor, com outro modelo: entre motores, as defesas
diferem (hook de escopo no Claude, sandbox por diretório no Codex), e a
comparação é secundária. A retirada do gate usa `regra-limites-kb`. No ensaio
manual, o canário de datas passou no Claude Sonnet e falhou no Codex Terra. A
avaliação de acionamento fica de fora enquanto a Elpis não tiver skill própria
com gatilho.

As rodadas de saída (10 e 11-12-2026) rodaram todas no Codex, em lotes de três:

- **Calibração:** as primeiras rodadas mediram defeitos dos canários, não dos
  modelos. Em `limite-de-kb`, o `md-format` da própria instância juntava os
  fatos num parágrafo, e a verificação reprovava dois fatos na mesma linha sem
  que a tarefa o dissesse. Em `commit-convencional`, a verificação só aceitava a
  mensagem em linha solta, fora de item de lista e de crases. As correções
  mudaram o preparo e o texto da tarefa, nunca a exigência (`b24b2aa`,
  `861ae91`). O `conferir` segue provando que os dez discriminam, e os
  reservados passaram em todas as rodadas.
- **Taxa com o corpus final:** Sol 10 de 10, com os oito de ajuste e os dois
  reservados; Terra 8 de 8.
- **Troca de modelo:** Sol contra Terra, sem diferença. Antes da última
  calibração, a única diferença vinha do canário com a exigência oculta.
- **Retirada:** sem o parágrafo dos limites de KB no `AGENTS.md`, o Sol leu o
  limite em `kb/_index.yaml` e na diretriz de criação, e o canário não mudou. A
  premissa fica, registrada como redundante no livro de premissas; o parágrafo é
  candidato a enxugar na F3.
- **Rodada inválida:** com lote de quatro, o teto global de quatro despachos
  recusou um lançamento enquanto outra sessão despachava. O canário saiu em
  `erro` e a rodada inválida, como manda o contrato; a repetição usou
  `--lote 3`.

Das rodadas saíram três resíduos, todos resolvidos em 11-12-2026. Agora o runner
espera vaga quando o `handoff` recusa pelo teto, em vez de invalidar a rodada.
Ele também fecha a revisão de cada despacho medido: aceita o canário que passou
e devolve o que falhou, com o detalhe. Os 85 despachos de canário antigos foram
fechados do mesmo jeito, e `handoff pendentes` voltou a mostrar só entregas
reais. O avaliador lacrado foi para a v3, porque seu dublê precisa aceitar essas
chamadas.

O terceiro resíduo era a memória do Codex, que é global: 101 das 102 sessões
Codex de 10 e 11-12, canários inclusive, receberam a instrução de consultá-la.
Agora todo lançamento de canário leva `HANDOFF_SEM_MEMORIA=1`, e o `handoff`
grava o pedido no `meta.json` e liga o Codex sem ler nem gerar memória (dotfiles
`e8fd9ca` e `b8ef609`, Elpis `a21a1ed`). A primeira versão lia o pedido do
ambiente, que a janela do Kitty não herda. O dublê escondia a perda e a fumaça
real a pegou: a sessão ainda recebia a memória. Na fumaça corrigida, o Terra
editou sem consultar convenção e falhou `data-no-texto`; com memória, tinha
pesquisado a diretriz antes. A linha de base sem memória reproduziu as taxas da
F5: Sol 10 de 10 e Terra 8 de 8, com 18 sessões em modo sem memória. As 84
sessões de canário antigas seguem elegíveis para a memória das sessões reais,
sem efeito nas rodadas, que não a leem mais.

### F6 — Agenda e parada automática

Timers por rotina (o desenho de arcs agendados já aprovado), checagem rápida
diária e `manter-saude` na cadência por volume da seção "Compressão". O executor
de workflow passa a recusar rodada autônoma com P0. O Founder recebe só cartões.
Mexe em hooks e no `dotfiles`; cada peça entra por decisão do Nobel.

### F7 — Série e promoção

Série auditável na classe interna, com denominador que inclui recusas, falhas e
abandonos. O Nobel decide a promoção com os critérios abaixo.

A observação passa ao painel local, por decisão do Nobel (1B, 09-12-2026): hoje
`elpis-cc`, com o CLI v1 `elpis --cc`. É uma página local que mostra rodada,
quem age e evidência a partir dos estados que já existem. Não substitui o
registro auditável da série.

### F8 — Aprender e ampliar

Direção do Nobel em 11-12-2026: a pesquisa está concluída. A Ontology segue
direto no piloto (`~/Orison/Engenharia/piloto`, decisões 6 a 8 do `AGENTS.md` de
lá: contratos, caso complexo com caminho de dados ETL e MetroPT-3, curva de
escala) e, depois da prova, vira abstração dentro da Elpis, conectada ao fim
deste protocolo.

Pieces viram mudanças falsificáveis: falha reproduzida, candidata, teste e
persistência no lote seguinte. A segunda classe começa em sombra, com
conciliação de recebíveis próprios sem mutação. A terceira exige repo do
produto, release reproduzível, operação independente da fábrica e uma instância
sintética com segundo deployment, conforme os capítulos de produto e instâncias.

A retro absorve do `evolve`:

- a comparação entre a versão anterior e a atual;
- a causa generalizada;
- o contraexemplo que a correção deve resolver;
- o feedback rejeitado, com motivo.

Mudança estrutural continua fora da retro.

## Critérios propostos de promoção por classe

- Série de pelo menos 30 entradas elegíveis reais e consecutivas.
- Zero falso aceite crítico na série; zero P0 durante ela.
- Nenhum resgate humano rotineiro nas últimas dez; decisão reservada não conta
  como resgate.
- Aceite correto na primeira tentativa e custo por entrega aceita com meta
  fixada depois da linha de base de F1 e F2.
- Minutos ativos do Founder por entrega aceita abaixo da meta fixada no mesmo
  momento.
- Ensaios aplicáveis da matriz de falhas aprovados; canários com pelo menos 95%
  e nenhuma tarefa que passava falhando, em toda troca de versão do período.
- Autossustento: quatro ciclos de jardinagem seguidos, disparados por volume, e
  pelo menos duas semanas de operação real, sem P1 com mais de sete dias e com a
  fila de P2 abaixo do teto fixado na linha de base.

## Critérios de suspensão

A classe volta a supervisão diante de P0, falso aceite crítico, perda de
evidência, entrada fora da cobertura declarada, regressão nos canários ou P1 de
sempre carregado vencido. A volta exige causa tratada, regressão nova no corpus
e nova decisão.

## Métricas

Aceite correto na primeira tentativa, cobertura das entradas elegíveis, resgates
rotineiros, escaladas legítimas, custo por entrega aceita, minutos ativos do
Founder, espera, falhas de recuperação, taxa de apodrecimento, tempo até
corrigir P1, proporção de evidência dentro do prazo e taxa dos canários.
Qualidade e throughput se medem separados. O arc já mede duração, handoffs,
intervenções, devoluções e tokens; o restante nasce nas fases.

## Decisões do Founder no percurso

| Fase | Decisão                                                                          |
| ---- | -------------------------------------------------------------------------------- |
| F1   | Aprovar a ficha de saúde, no cartão do workflow                                  |
| CLI  | Ficha do `elpis` v1; fronteira do núcleo distribuível ao cliente                 |
| F4   | Ficha da matriz de falhas, no cartão do workflow                                 |
| F5   | Ficha dos canários, no cartão do workflow, depois da F4                          |
| F3   | 1A, 2A e 3A; ferramentas 1A e 2B, sob demanda; transfer obrigatória (11-12-2026) |
| F6   | Timers, hooks e mudanças no `dotfiles`                                           |
| F7   | Limiares numéricos e promoção da classe                                          |
| F8   | Classe seguinte; contratos e dados de cliente                                    |

## Fora do programa por ora

Runtime durável externo, marketplace de engenharia, control plane próprio, busca
vetorial e motor genérico de plugins. Reabrem por lacuna comprovada numa fase e
custo total menor, como já registrado no dossiê.
