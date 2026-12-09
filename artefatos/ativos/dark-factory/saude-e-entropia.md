# Saúde do harness, context rot e doc rot

Pesquisa de 08-12-2026, extensão do dossiê a pedido de Nobel: como manter a
saúde da Elpis como harness e que mecanismos impedem o apodrecimento de contexto
e de documentação. Material de pesquisa da camada Chief; não implementa
mecanismo, não altera ativo e não ratifica limiar. O diagnóstico veio de
varredura somente leitura nesta rodada (R); as fontes públicas foram consultadas
em 08-12-2026 (D); o desenho é proposta (I). O percurso de implantação está no
[programa de promoção](programa.md).

**Conclusão: a Elpis está estruturalmente sã e semanticamente em deriva.** Onde
há mecanismo — validador, gerador de commands, cópia conferida do design system,
paridade Codex, limites de KB —, não se encontrou apodrecimento. Onde só há
prosa — referências, estados declarados, citações de outro repositório, memória,
resíduos e sessões longas —, ele apareceu em todas as camadas inspecionadas. Uma
Dark Factory não pode operar sobre contexto que apodrece: o mecanismo que
permite produzir sem supervisão precisa detectar, parar e corrigir a própria
entropia, com atenção humana limitada às decisões do dono. [R e I]

## O que as fontes estabelecem

**Context rot é mensurável e começa cedo.** A Chroma manteve a tarefa constante
e variou só o tamanho da entrada em 18 modelos: o desempenho fica menos
confiável à medida que a entrada cresce, um único distrator já reduz o resultado
e, no LongMemEval, todos os modelos foram melhores com o recorte focado (cerca
de 300 tokens) do que com o histórico completo (cerca de 113 mil). A Anthropic
trata o contexto como orçamento de atenção finito e recomenda identificadores
leves, divulgação progressiva, compaction, notas estruturadas fora da janela e
subagentes com contexto limpo. [D: [Chroma, 14-07-2025][chroma]; [Anthropic,
29-09-2025][ctx-eng]]

**Falhas de contexto têm formas distintas.** Drew Breunig separa envenenamento
(um erro entra no contexto e passa a ser citado), distração (o contexto longo
pesa mais que o treinamento), confusão (material supérfluo gera resposta pior) e
choque (informação nova contradiz a existente). O ACE nomeia o colapso de
contexto: reescrever integralmente o contexto acumulado a cada adaptação o
encolhe em resumos menos informativos; a resposta é atualização incremental. [D:
[Breunig, 22-06-2025][breunig]; [ACE, ICLR 2026][ace]]

**Instrução desatualizada vence o código.** Xu e Wu criaram 40 projetos em que o
arquivo de instruções pedia convenção diferente da usada no código: Claude Code
e Codex CLI seguiram o arquivo em 90,1% das escolhas (649 de 720). O Claude Code
notou o conflito em 79 de 80 execuções e ainda assim seguiu o arquivo em 86,2%
delas. Uma frase de precedência no arquivo de usuário levou a 91,4% de escolhas
pelo código, com as divergências relatadas em todas as execuções. Mehtiyev e
colegas analisaram 732 trajetórias: agentes seguem a instrução obsoleta quando
ela é relevante, o comando de teste obsoleto custou cerca de um terço a mais de
chamadas, nenhum agente corrigiu o arquivo e corrigir a instrução eliminou as
operações em caminhos obsoletos. O sucesso da tarefa escondeu esse custo. [D:
[Xu e Wu, 22-10-2026][xu-wu]; [Mehtiyev et al., 06-11-2026][mehtiyev]]

**Harness maduro trata documentação como código vivo.** A equipe da OpenAI
manteve o `AGENTS.md` em cerca de 100 linhas, como mapa de um diretório de
documentação que é o sistema de registro. Linters e CI conferem atualização,
links cruzados e estrutura; um agente recorrente de jardinagem procura
documentação que não reflete o comportamento real e abre correções; princípios
de ouro e notas de qualidade por domínio alimentam uma limpeza contínua,
descrita como coleta de lixo. Antes disso, a equipe gastava um quinto da semana
limpando resíduo de IA. O livro de engenharia do Google pede dono e data de
frescor por documento, com lembrete automático, e o guia de documentação manda
mudar o documento na mesma alteração do código e apagar o que morreu. [D:
[OpenAI, 11-02-2026][openai-he]; [Google, cap. 10][swe-google]; [guia do
Google][google-doc]]

**Todo andaime envelhece com o modelo.** A Anthropic afirma que cada componente
de harness codifica uma premissa sobre o que o modelo não consegue fazer
sozinho; essas premissas envelhecem a cada modelo e devem ser retestadas,
retirando um componente por vez para saber o que sustenta carga. O mesmo relato
mostra o ganho de separar quem produz de quem avalia. [D: [Anthropic,
24-03-2026][harness-design]]

**Memória deriva.** A Anthropic registra que memória pode derivar e ficar
irrelevante quando o ambiente muda; memória injetada consome tokens, e um erro
nela é levado a toda sessão. Propõe consolidação offline contra a transcrição
como verdade, marcação do que foi conferido, foco no que tende a mudar e
cadência ajustada ao uso; o que se lê do ambiente a cada turno não precisa ser
memorizado. [D: [Anthropic, 06-11-2026][memoria]]

**Regressão exige corpus vivo.** Evals de regressão devem passar perto de 100% e
rodar a cada mudança do agente e troca de modelo; a suíte é um artefato vivo,
com dono, mantido como teste unitário. [D: [Anthropic, 09-01-2026][evals]]

Limite: os números vêm de cenários declarados pelas fontes (projetos Python,
modelos e tarefas específicos). Orientam mecanismos e hipóteses; não estimam
magnitudes na Elpis. Os dois estudos de outubro e novembro de 2026 são
preprints. [I]

## Três fenômenos, uma cadeia

| Fenômeno    | O que diverge ou degrada                              | Subtipos observáveis                                             |
| ----------- | ----------------------------------------------------- | ---------------------------------------------------------------- |
| Doc rot     | Texto persistido contra a verdade vigente             | Referência, estado, fato duplicado, proveniência, norma, resíduo |
| Context rot | Desempenho do modelo numa janela longa ou contaminada | Distração, envenenamento, confusão, choque, colapso              |
| Harness rot | Cobertura dos mecanismos contra o que importa         | Teste ausente, evidência sem prazo, versão trocada, fila parada  |

Doc rot é a divergência entre o que um arquivo afirma e o que vale no
repositório, numa fonte de origem, num sistema externo ou numa decisão vigente.
Referência é caminho, link ou ID sem alvo. Estado é afirmação datada que deixou
de valer. Fato duplicado é o mesmo fato em vários lugares, com um só mantido.
Proveniência é fonte movida ou alterada na origem. Norma é regra cuja premissa
caducou. Resíduo é ledger, dossiê ou estado de runtime que cresce sem poda. [I]

O doc rot abastece o context rot, e o peso de injeção amplifica o dano. Uma
linha obsoleta num arquivo sempre carregado chega a toda sessão como instrução,
e os estudos acima mostram instrução vencendo a evidência trazida por
ferramenta. Harness rot é o terceiro termo: quando nenhum mecanismo olha para
uma camada, a deriva dela só aparece quando alguém tropeça. [I, apoiada em D]

```text
Peso de injeção: dano por linha obsoleta, do maior para o menor

sempre carregado     CLAUDE.md global, AGENTS.md, MEMORY.md, hooks de sessão
carregado por regra  índice de KB, task, briefing, command do agente
sob demanda          concepts, patterns, references, dossiês
histórico            registro de ativos, git, relatórios de handoff
```

## Diagnóstico de 08-12-2026

Varredura somente leitura do Chief nesta rodada, por scripts fora do
repositório. É a referência manual que a diretriz exige antes de transformar um
passo em script. Heurísticas geram falsos positivos; os números abaixo já
passaram por triagem. [R]

### Estrutura: sã

`validar-ativos.py` terminou com 0 erro e 9 avisos (ceilings PENDENTE);
`sincronizar-commands.py --verificar`, com 0 pendência; a paridade Codex, OK. As
20 suítes de `scripts/*/testes/` passaram: 365 testes em cerca de 30 segundos.
Não há ponto único que rode tudo nem histórico das execuções; `verificar suite`
procura `tests/`, não `scripts/*/testes/`. Dos 32 scripts, 12 não têm suíte
própria. Parte tem cobertura indireta, mas `conferir-recibo.py` não aparece em
teste algum: era exatamente a suíte prevista na etapa 1. [R]

### Referências: 28 apodrecidas em 14 arquivos versionados

Com `study/` e `artefatos/temporarios/` fora da leitura, 2.659 referências a
arquivos em Markdown e YAML resolveram. Em arquivos versionados, 33 não têm
alvo, em 19 arquivos; a triagem deixa 28, em 14 arquivos, como apodrecimento
real. As outras cinco são caminhos de runtime da máquina ainda não criados e uma
marca histórica explícita. Outras cinco citações omitem o repositório de
`~/Orison/Tatico/marketplace-design/scripts/marketplace.py` e fazem o script
parecer da Elpis. Ficaram fora da contagem o ledger append-only (67),
placeholders (104), menções de ausência (10), skills vendorizadas (8) e o estado
de runtime (25). [R]

Depois do diagnóstico, em 09-12-2026, o Chief tirou do `AGENTS.md` os dois
ponteiros mortos do AIOX, mantida a proibição de reinstalar.

As 28 nascem de três eventos que não se propagaram para quem os citava:

1. **Saída do AIOX.** O `AGENTS.md`, linhas 49 e 50, manda consultar
   `~/AIOX/.aiox-core` e `artefatos/ativos/avaliacao-aiox.md`; nenhum dos dois
   existe. A avaliação saiu no commit `a2c06bb`, e o diretório saiu da máquina.
   O mesmo ocorre no `ARCHITECTURE.md` (7) e na classificação nos três eixos
   (5). É a instrução canônica, lida em toda sessão, apontando para o vazio. [E
   e R]
2. **Fontes Palantir em snapshots JSON** (commit `45102a3` do Palantir,
   11-11-2026). O `kb/_index.yaml`, três arquivos da KB da constituição e o mapa
   da DR-00.1 ainda citam `gate-a-2026-10-01-fechado.md`; a KB de competência
   decisória cita fontes da DR-10 em Markdown; três destilações citam pesquisas
   que mudaram de lugar. São 27 dias de proveniência quebrada sem alarme, num
   repositório cuja regra é citar a fonte. [E e R]
3. **Retirada do mapa da DR-09** por decisão do Nobel: quatro mapas de conversão
   ainda o citam. [E]

### Estado declarado contra registro

Sete afirmações de ativação ou validação pendente contradizem o registro de
integrações, que dá a mesma integração como validada e com ceiling DENTRO:
Resend, Hostinger Mail, Notion CRM, Fireflies e GitHub no índice de KB; Asaas e
Autentique na entrada das KBs de controladoria. A junção é determinística,
porque cada integração declara `kb_domain`. O caso inverso, prosa afirmando
ativação que o registro não confirma, seria mais grave e não apareceu. O
`ARCHITECTURE.md` e a entrada da KB de venda nomeiam a versão 4.7 do Orison
Design System, enquanto o catálogo e a cópia conferida estão em 4.9.0; outras
três menções repetem a versão vigente e envelhecem na próxima troca, embora o
`AGENTS.md` mande manter versões só no catálogo. Uma das menções antigas quebra
a linha no meio do nome, o que derruba busca linha a linha. O `ARCHITECTURE.md`
abre com "Estado (outubro de 2026)". [R]

Evidência também envelhece: 22 integrações têm validação datada entre 19-11 e
01-12, e nenhuma regra diz quando essa validação deixa de valer como prova
atual. [E e I]

### Contexto e sessões

Os arquivos sempre carregados que a Orison controla somam `~/.claude/CLAUDE.md`
(7,9 KB), `AGENTS.md` (10,5 KB e 184 linhas) e o índice de memória (2 KB). A
cadeia lida pelo Codex soma 19,7 KB dos 32 KiB que ele aceita por padrão; o
excedente seria truncado sem aviso. O registro de ativos tem 225 KB e 3.541
linhas, perto de 56 mil tokens se lido inteiro, e dez ativos o citam. Uma sessão
do Chief, de 19-11 a 06-12, acumulou 3.749 turnos, oito compactions e pico de
763 mil tokens; os arcs mais longos de dezembro duraram 9h47 e 26h13. Sem medida
de qualidade por sessão, isso é exposição, não falha comprovada. [R; D sobre o
limite do Codex: [documentação de AGENTS.md][codex-agents]]

### Memória

Das 14 memórias do projeto, duas passam de 120 linhas (257 e 126), contra a
regra de um fato por arquivo. Cinco citam caminhos que não existem mais: o
workspace de um cliente e `~/AIOX`, na memória que abre o índice,
`~/Umbrella/Elpis`, `~/Orison/Tatico/designSystem/`,
`artefatos/decisoes-design.md` e dois cartões já apagados de `founder/`. A
memória é injetada por relevância; o erro dela viaja entre sessões. [R]

### Resíduos e durabilidade

Há 15 dossiês em `artefatos/temporarios/`, o mais antigo de 19-11, somando 366
MB, 362 MB num só. O estado `workflows/.estado/abstrair-cli.md`, com 40 KB, cita
25 caminhos de dossiês já limpos. Este dossiê e `study/` estão fora do git desde
06-12, e a remoção do cartão da etapa 1 segue sem registro. Oito pieces seguem
`proposto`, o mais antigo de 14-11; entre eles estão a poda de ativos sem uso e
os arcs agendados, duas peças contra entropia paradas na fila. [R]

### Leitura

| Coberto por mecanismo                     | Só prosa, sem mecanismo                         |
| ----------------------------------------- | ----------------------------------------------- |
| Contratos e referências entre ativos      | Caminhos e links citados em texto               |
| Commands e índice gerados                 | Estado de ativação escrito à mão                |
| Cópias do design system contra o catálogo | Versões e contagens repetidas em prosa          |
| Paridade Codex e limites de KB            | Fontes de outro repositório citadas por caminho |
| Ceilings no registro de integrações       | Memória, resíduos, sessões e validade da prova  |

A coluna da esquerda não tem achados; a da direita concentra todos. O padrão que
funciona já existe na Elpis: o `sincronizar-design-system.py` copia do dono e
confere a cópia. A lacuna é aplicar esse padrão ao resto. [R e I]

## Princípios de desenho

1. **Prioridade pelo peso de injeção.** Corrigir primeiro o sempre carregado,
   depois o carregado por regra; o histórico se indexa, não se reescreve.
2. **Fato com dono único.** Estado de integração vem do registro; versão, do
   catálogo; contagem, do inventário. O restante é gerado ou aponta para o dono.
3. **Evidência com prazo.** Validação datada vence numa janela declarada.
   Vencida significa "não verificada agora", não "falsa".
4. **Delta, nunca reescrita.** Corrigir só a linha divergente preserva o
   detalhe; reescrita integral produz colapso de contexto. A regra de atualizar
   por delta da Elpis já aponta nessa direção.
5. **Precedência explícita.** Afirmação descritiva (caminho, comando, contagem,
   versão, estado) cede ao que o repositório ou um mecanismo mostra agora, e a
   divergência é relatada. Decisão normativa do Nobel não cede ao código: a
   divergência vira achado para o dono.
6. **Detectar barato, corrigir com gate, decidir com o dono.** Mecanismo
   detecta, Worker aplica correção mecânica, Chief julga canon e Nobel decide
   norma.
7. **Ledger é ledger.** Registro append-only não se corrige retroativamente;
   recebe nota nova. Também não se lê inteiro: consulta-se por script ou busca.
8. **Contexto fresco em vez de contexto longo.** Ao passar de limiar, a sessão
   persiste o estado e recomeça; leitura longa vai a Worker com janela própria.
9. **Todo andaime declara sua premissa.** Hook, regra ou etapa existe porque o
   modelo falha em algo; troca de modelo reabre a premissa e testa a retirada.
10. **Saúde é gate.** Como no jidoka da manufatura, a linha para sozinha diante
    de anomalia grave e só volta depois da causa tratada.

## Modelo de saúde

| Dimensão                  | Verificações                                                                      | Base existente                      | Proposta   |
| ------------------------- | --------------------------------------------------------------------------------- | ----------------------------------- | ---------- |
| Estrutura                 | Validador, commands, paridade Codex, suítes, script sem teste                     | Validador, gerador, auditor, testes | v1, agrega |
| Referências               | Caminho, link ou ID sem alvo; citação ambígua; citação a removido desde REV       | Nenhuma                             | v1         |
| Frescor                   | Estado contra registro, fato contra dono, prazo da prova, rótulo datado           | Só a cópia do design system         | v1         |
| Contexto                  | Orçamento do sempre carregado, cadeia Codex, leitura integral, sessão             | Limites de KB                       | v1         |
| Memória                   | Índice e arquivos, tamanho, referências                                           | Nenhuma                             | v1         |
| Resíduos                  | Dossiê antigo, estado de runtime obsoleto, mudança não versionada, cartão vencido | Limpeza por abstração               | v1         |
| Toolchain                 | Ferramenta ausente, versão mudou                                                  | Nenhuma                             | v1         |
| Operação                  | Arcs, retros, pieces parados                                                      | `arc` e `piece`                     | depois     |
| Comportamento             | Canários da linha                                                                 | Nenhuma                             | depois     |
| Proveniência por conteúdo | Hash das fontes citadas                                                           | Manifesto deste dossiê              | depois     |

Severidade [I]:

- **P0** compromete a verificação ou a autoridade do próprio harness: erro do
  validador, suíte reprovada, ferramenta essencial ausente, prosa afirmando
  autoridade ou ativação acima do registro, regressão nos canários. Suspende a
  operação autônoma até a causa ser tratada.
- **P1** engana agentes: referência quebrada em documento vivo, estado
  contraditório, fato divergente do dono, memória com referência quebrada,
  orçamento estourado, cartão vencido. Corrige no ciclo; com peso de sempre
  carregado, antes da próxima rodada autônoma.
- **P2** é higiene: resíduo antigo, evidência vencida, sessão longa, piece
  parado, script sem teste. Entra na fila com prazo.

A saída proposta é um relatório JSON com identificadores estáveis de achado, um
resumo legível e um histórico append-only fora do repositório, para medir
tendência. A execução completa roda no ciclo semanal; a rápida, sem suítes, sob
demanda. Gatilhos extras: troca de versão de modelo ou CLI, commit que remove ou
renomeia arquivo, mudança nas fontes do Palantir e véspera de decisão de
promoção. [I]

## Mecanismos contra doc rot

**Prevenção.** Gerar em vez de escrever: estado de integração derivado do
registro e versão só no catálogo. Gate de evento: dado um commit de referência,
listar citações a arquivos removidos ou renomeados desde ele e referências
quebradas nos arquivos alterados, para ligar ao fechamento da criação. Quando o
Palantir mudar, rodar a mesma conferência sobre a Elpis. [I]

**Detecção.** O mecanismo de saúde roda as dimensões acima por agenda e por
gatilho, sem ler segredos nem transcrever conteúdo de sessão; de transcrições,
só contadores de uso. [I]

**Correção por jardinagem.** O ciclo é medir, triar, corrigir, medir de novo e
aceitar. A triagem separa três classes [I]:

| Classe     | Exemplo                                                                     | Quem corrige                       | Gate                                     |
| ---------- | --------------------------------------------------------------------------- | ---------------------------------- | ---------------------------------------- |
| Mecânica   | Caminho movido com alvo único; bloco gerado velho; ponteiro morto sem norma | Worker rápido, escopo nos arquivos | Achado some e nenhum achado novo aparece |
| Julgamento | Qual fonte é canon; destilação depois de fonte alterada; estado sem data    | Chief                              | Revisão e nova medição                   |
| Decisão    | Mudar regra normativa; apagar registro de decisão; subtópico novo           | Nobel                              | Cartão                                   |

A correção é sempre por delta. O ledger recebe nota de correção, nunca edição
retroativa. Achado recusado como falso positivo entra em lista de exceções
versionada, com motivo, para não voltar a cada ciclo. [I]

**Medição.** Taxa de apodrecimento (achados novos por semana), tempo até
corrigir P1, proporção de evidências dentro do prazo e proporção do sempre
carregado sem achado. [I]

## Mecanismos contra context rot

1. **Orçamento e mapa.** Limite de bytes para o sempre carregado, com aviso aos
   80%, e a cadeia do Codex abaixo de 75% do teto. Depois dos detectores, levar
   o `AGENTS.md` a um mapa de cerca de 100 a 120 linhas, com o detalhe em KB por
   divulgação progressiva; a estrutura da instrução canônica é decisão do Nobel.
2. **Precedência.** Uma frase nos arquivos globais de Claude e Codex, adaptada
   ao princípio 5: seguir o observado em afirmações descritivas, relatar cada
   divergência e não tratar código como revogação de norma. Mexe em instrução
   global; é decisão do Nobel.
3. **Memória.** Um fato por arquivo, até 40 linhas, referências conferidas e
   data da última conferência. A auditoria periódica é feita por mecanismo, com
   o Chief corrigindo; não se memoriza o que o repositório mostra.
4. **Sessão.** Limiares de pico de contexto, compactions e duração do arc
   disparam recomendação de nova sessão com nota de estado. Um hook antes da
   compaction pode gravar essa nota. Hooks e limiares são decisão do Nobel.
5. **Briefing.** Contexto por referência continua a regra; o despacho pode
   recusar briefing que cite caminho inexistente, como piece do `handoff`.
6. **Ferramentas carregadas.** Medir, por projeto, quantos servidores e tools
   entram na sessão e restringir os que não servem ao trabalho dali.
7. **Ledger.** O registro de ativos é consultado por script ou busca. Rotação
   mensal com índice mexe num contrato de parser (`--conferir-entrega`) e exige
   ficha própria.

## Regressão e premissas do harness

**Canários.** Um corpus pequeno de tarefas da linha interna, corrigidas por
código: classificar uma necessidade de fixture, conferir base, detectar rot
semeado, gerar commands numa raiz de teste. Roda a cada troca de versão de
modelo ou CLI e no ciclo semanal; espera-se perto de 100%. Dono:
`tecnico-elpis`, agente da instância primária. [I, apoiada em D]

**Livro de premissas.** Cada hook, regra ou etapa de workflow registra a falha
que compensa e o teste que a demonstra. Na troca de modelo, retira-se um
componente por vez e rodam-se os canários; o que não sustenta carga sai. A
decisão de 13-10-2026 de abolir regras sempre carregadas foi um caso manual
desse ciclo. [I e E: `ARCHITECTURE.md`, decisões registradas]

## Como entra na promoção

Saúde passa a ser condição necessária e permanente, não etapa que se cumpre uma
vez. Proposta [I]: nenhuma rodada autônoma com P0; nenhum P1 com peso de sempre
carregado; P1 corrigido em até sete dias. A promoção de uma classe exige também
autossustento demonstrado: ciclos de jardinagem por volume de mudança, com a
fila sob teto, duas semanas de operação real e atenção do Founder limitada às
decisões dele. A sequência, os gates e os critérios estão no
[programa](programa.md).

## Limites

Os números de diagnóstico são de 08-12-2026 e mudam a cada commit. A triagem dos
falsos positivos foi manual. Nenhum detector foi implementado, nenhuma correção
foi feita nas fontes e nenhuma sessão teve qualidade medida. Comparações com as
fontes públicas transferem mecanismos, não magnitudes. Os limiares acima são
propostas para ratificação. [I]

[chroma]: https://www.trychroma.com/research/context-rot
[ctx-eng]:
  https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
[breunig]:
  https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html
[ace]: https://arxiv.org/abs/2510.04618
[xu-wu]: https://www.emergentmind.com/papers/2610.30571
[mehtiyev]: https://arxiv.org/abs/2611.09802
[openai-he]: https://openai.com/index/harness-engineering/
[swe-google]: https://abseil.io/resources/swe-book/html/ch10.html
[google-doc]: https://google.github.io/styleguide/docguide/best_practices
[harness-design]:
  https://www.anthropic.com/engineering/harness-design-long-running-apps
[memoria]: https://anthropic.com/engineering/components-of-agent-memory
[evals]: https://www.anthropic.com/research/demystifying-evals-for-ai-agents
[codex-agents]:
  https://developers.openai.com/ja-JP/docs/agent-configuration/agents-md
