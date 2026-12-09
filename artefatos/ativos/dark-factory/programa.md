# Programa de promoção a Dark Factory

Proposta de 08-12-2026 [I], sem ratificação do Founder. Integra as cinco etapas
confirmadas em 28-11-2026 ([histórico](historico.md)), a frente de
[saúde e entropia](saude-e-entropia.md) e os capítulos de
[instâncias](instancias-de-clientes.md) e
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

| Fase | Objetivo                               | Etapa de 28-11 | Gate de saída                                                       |
| ---- | -------------------------------------- | -------------- | ------------------------------------------------------------------- |
| F0   | Linha de base de saúde                 | —              | Diagnóstico registrado (feito em 08-12-2026)                        |
| F1   | Saúde construída pela linha de criação | 1              | Entrega conferida, avaliação selada aprovada, primeira jardinagem   |
| F2   | Aceite independente e recorrente       | 2              | Três fichas com avaliador separado e zero falso aceite crítico      |
| F3   | Higiene de contexto                    | —              | Orçamentos no alvo e canários sem regressão                         |
| F4   | Sobreviver a interrupções              | 3              | Ensaios aplicáveis da matriz de falhas aprovados                    |
| F5   | Canários e premissas                   | 2 e 4          | Corpus com 95% ou mais e uma retirada de componente registrada      |
| F6   | Agenda e parada automática             | 3 e 4          | Quatro ciclos semanais sem intervenção fora das decisões reservadas |
| F7   | Série e decisão de promoção            | 4              | Critérios de promoção atingidos e decisão do Nobel                  |
| F8   | Aprender e ampliar                     | 5              | Ganho persistente e provas da classe seguinte                       |

**F1 primeiro.** Medir série ou dar autonomia sobre instrução apodrecida
contamina a medida: o agente gasta chamadas em caminhos mortos e não corrige o
arquivo. F1 também é a prova da etapa 1: a linha `criar-capacidade` constrói a
capacidade de saúde com estado, decisão, avaliação, entrega e aceite duráveis
desde o início. A ficha absorve a suíte de `conferir-recibo.py` da ficha de
28-11, cujo cartão foi removido sem resposta e cujas bases divergiram; o
critério de aceite original é preservado. F2 e F4 podem intercalar; F3 depende
dos detectores; F6 depende de F1 e F5.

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

### F3 — Higiene de contexto

Frase de precedência nos arquivos globais, `AGENTS.md` como mapa, memória com um
fato por arquivo, política de nova sessão por limiar e nota de estado antes da
compaction, ferramentas carregadas por projeto. Cada mudança é medida pelos
canários antes e depois; nenhuma entra só por recomendação externa.

### F4 — Interrupções

Aplicar à linha interna a matriz de
[operações e avaliação](operacoes-e-avaliacao.md): crash antes da chamada,
timeout depois do efeito, evento duplicado, aprovação antiga, quota esgotada,
avaliador indisponível, modelo ou CLI atualizado, entrega parcial. A prova é
retomar sem repetir efeito, sem perder aprovação e sem publicar entrega não
aceita.

### F5 — Canários e premissas

Corpus de pelo menos dez tarefas corrigidas por código, rodado a cada troca de
versão detectada pela dimensão de toolchain. Livro de premissas para hooks,
regras e etapas. Na próxima troca de modelo, retirar um componente por vez e
registrar o que sustenta carga.

### F6 — Agenda e parada automática

Timers por rotina (o desenho de arcs agendados já aprovado), checagem rápida
diária e `manter-saude` semanal. O executor de workflow passa a recusar rodada
autônoma com P0. O Founder recebe só cartões. Mexe em hooks e no `dotfiles`;
cada peça entra por decisão do Nobel.

### F7 — Série e promoção

Série auditável na classe interna, com denominador que inclui recusas, falhas e
abandonos. O Nobel decide a promoção com os critérios abaixo.

### F8 — Aprender e ampliar

Pieces viram mudanças falsificáveis: falha reproduzida, candidata, teste e
persistência no lote seguinte. A segunda classe começa em sombra, com
conciliação de recebíveis próprios sem mutação. A terceira exige repo do
produto, release reproduzível, operação independente da fábrica e uma instância
sintética com segundo deployment, conforme os capítulos de produto e instâncias.

## Critérios propostos de promoção por classe

- Série de pelo menos 30 entradas elegíveis consecutivas.
- Zero falso aceite crítico na série; zero P0 durante ela.
- Nenhum resgate humano rotineiro nas últimas dez; decisão reservada não conta
  como resgate.
- Aceite correto na primeira tentativa e custo por entrega aceita com meta
  fixada depois da linha de base de F1 e F2.
- Minutos ativos do Founder por entrega aceita abaixo da meta fixada no mesmo
  momento.
- Ensaios aplicáveis da matriz de falhas aprovados; canários com pelo menos 95%
  e nenhuma tarefa que passava falhando, em toda troca de versão do período.
- Autossustento: quatro ciclos semanais de jardinagem seguidos sem P1 com mais
  de sete dias e com a fila de P2 abaixo do teto fixado na linha de base.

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

| Fase | Decisão                                                            |
| ---- | ------------------------------------------------------------------ |
| F1   | Aprovar a ficha de saúde, no cartão do workflow                    |
| F3   | Frase de precedência; estrutura do `AGENTS.md`; limiares de sessão |
| F6   | Timers, hooks e mudanças no `dotfiles`                             |
| F7   | Limiares numéricos e promoção da classe                            |
| F8   | Classe seguinte; contratos e dados de cliente                      |

## Fora do programa por ora

Runtime durável externo, marketplace de engenharia, control plane próprio, busca
vetorial e motor genérico de plugins. Reabrem por lacuna comprovada numa fase e
custo total menor, como já registrado no dossiê.
