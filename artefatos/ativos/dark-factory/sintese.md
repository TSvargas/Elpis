# Da Elpis à fábrica operacional

Pesquisa consolidada em 07-12-2026. **A oportunidade é transformar capacidades
já existentes em linhas com contratos, avaliação independente, recuperação e
economia observáveis.** A Elpis possui método e ferramentas relevantes; isso não
equivale a uma fábrica empresarial integralmente comprovada. O histórico de
novembro já havia chegado a esse ponto e definido cinco etapas de promoção. [D:
registro-de-ativos, seção 28-11-2026; ver histórico deste dossiê]

## O que foi recuperado

O relatório `~/.local/state/deep-research/elpis-dark-factory/relatorio.md`
começa em 22-11-2026 e incorpora deltas de 23-11. A pasta contém notas, scripts
de ensaio e a ficha da etapa 1. O registro da Elpis acrescenta o programa de
28-11: fechar uma linha real; tornar o aceite independente; sobreviver a
interrupções; medir uma série; comprovar aprendizado e ampliar cobertura. A
terceira etapa tinha prioridade explícita; a ordem confirmada começa pela
primeira. [D]

O cartão `founder/2026-11-28-dark-factory-etapa-1.md` estava sem resposta na
leitura inicial de 06-12. Na retomada de 07-12, apareceu removido na árvore por
alteração externa a esta pesquisa. A remoção não comprova aprovação nem
revogação. O registro histórico permanece recuperável pelo Git. A confirmação
geral do programa não demonstra execução ou aprovação daquela versão. Esta
pesquisa não executou a ficha nem alterou o cartão. A comparação de SHA-256
confirmou duas bases divergentes: `scripts/README.md` e `classificar-ativo.md`.
A suíte prevista não está no destino. Rebase altera o hash da ficha; sua
vinculação à decisão precisa ser reconciliada antes do despacho. [E e I; fontes
detalhadas em histórico]

O piloto anterior foi integrado com trabalho adicional do Chief e perdeu o
estado temporário do workflow. Isso não demonstra intervenção humana só pela
palavra Chief. O programa admite coordenação e revisão por Chief agêntico como
parte da linha; aprovações reservadas continuam humanas. Distinguir revisão
prevista, reparo improvisado e intervenção do Founder na medição. [D e I]

As 14 capturas de `study/` estão indexadas em [slides](slides.md). Elas
organizam modelo, especificação, contexto, harness, loop, eval e governança,
além do ciclo execução–lição–memória–skill. A pesquisa anterior já as havia
lido; o ganho atual é recuperar a continuidade e ligá-la a um catálogo público e
ao modelo de negócio vigente. [E e D]

## Três linhas que não devem ser confundidas

A primeira é **a fábrica da própria Elpis**: criar ou modificar uma capacidade
interna, com ficha, escopo, implementação, avaliação, registro e integração. É o
recorte do piloto histórico. O resultado é um ativo executável aceito, não uma
mudança operacional já validada num cliente. [D: pesquisa anterior]

A segunda é **a fábrica de software para uma conta**: construir, testar,
implantar e sustentar a representação e os mecanismos necessários ao problema. A
seleção continua Problem × Account, sem oferta fixa. Reutilização deve preservar
significado, direitos, interface e lifecycle; não autoriza tratar todos os
clientes como variações intercambiáveis de um template. [D e I:
Palantir/orison/README.md; ver orison.md]

A terceira é **a execução de operações empresariais**: receber uma demanda,
decidir o próximo passo dentro da autoridade delegada, produzir efeito,
reconciliar e verificar resultado. Isso inclui funções internas da Orison e pode
incluir operações de clientes, mas cada principal, credencial, scope e domínio
precisa de contrato próprio. Construir uma integração não concede autoridade
para operá-la. [D e I: Elpis/AGENTS.md e Palantir/orison/README.md]

```text
Problema e conta elegíveis
            |
Contrato, caixa e acesso legítimo
            |
Baseline e limiar antes do build
            |
Construção autorizada / spec / build / eval / release
            |
Operação: estado / Function / proposta
            |
Authority gate da Action material
            |
Action / efeito / reconciliação
            |
Adoção e outcome validados no cliente
            |
SUSTAIN   DEEPEN   LEARN e eventual promoção

Elpis: execução e ferramentas sob contrato.
Cliente: acesso, significado, autoridade, adoção e resultado.
Founder: compromissos, construção, sustentação e promoção.
```

O diagrama é síntese interpretativa do percurso de cliente, não arquitetura
implementada. Antes da Action material, a fonte exige delegação por classe,
tier, credencial delimitada, autoridade revalidada no executor, reconciliação
testada e modo de indisponibilidade. A fonte Palantir define instância por conta
e local por padrão como normas, ainda com desenho pendente; a Elpis documenta
Future Bridge, Action substrate e Object Model ainda não implementados nela. O
piloto sintético tem outro escopo e evidência próprios. Não concluir que essas
marcações negam tudo o que existe no piloto, nem que o piloto resolve
automaticamente a integração da Elpis. A fotografia documental de novembro
registra zero loops operados com cliente; não foi consultada a carteira atual.
[D e I]

## O que a pesquisa pública muda

Dark Factory não tem definição operacional única nas fontes. Alguns projetos
automatizam issue até merge; outros preservam aprovação humana do merge; outros
publicam especificações, protocolos ou experimentos de aprendizado. Comparar
número de agentes ou nível declarado mistura objetos diferentes. O
[catálogo](fontes-publicas.md) trata separadamente as sete URLs fornecidas,
inclusive a organização homônima `the-dark-factory`. [D e I]

A hipótese ampla de pioneirismo não se sustenta: existem projetos explícitos de
operações empresariais, orquestração de agentes e execução durável. Isso não
prova que algum deles reproduza a combinação institucional e comercial da
Orison. A hipótese mais defensável, ainda não comprovada, é diferenciação pela
integração entre contrato do problema, autoridade, execução, outcome e
sustentação por conta. Consulte
[operações e avaliação](operacoes-e-avaliacao.md) para os contraexemplos e
limites. [D e I]

Três famílias de referência merecem leitura dirigida: avaliação independente e
cenários; estado durável e reconciliação; orquestração de processos de negócio.
O mecanismo deve ser selecionado depois da falha e do contrato que precisa
resolver. Não há, nesta pesquisa, evidência que justifique substituir
integralmente `wf`, `handoff` ou a Elpis por um desses projetos. [I; comparação
documentada nos dois catálogos]

## Instâncias por cliente: extensão de 07-12

O pedido adicional de Nobel inclui a Elpis como execução customizada de
Function/Logic/Proposal/Action/Mutation/Writeback junto da representação da
conta. O [overview](instancias-de-clientes.md) distingue a oficina interna de um
runtime de produto com pacotes versionados por loop. O paralelo com AIP é
parcial: execução técnica pode ser fornecida pela Elpis; significado, autoridade
e validação continuam com a conta. Não é necessário presumir fork integral,
microserviços ou reescrita de linguagens. [D: pedido; I: desenho proposto]

O frontend proposto integra assistência contextual a objetos, propostas,
aprovação e reconciliação, usando oito telas do marketplace como referências
documentais MOCK. A escolha entre API de modelo, SDK de agente e CLI é tratada
no [catálogo de substratos](substratos-e-contratacao.md), incluindo diferenças
atuais de autenticação, assinatura, distribuição e cobrança dos três
fornecedores. Essa frente não executa nem substitui o piloto histórico da
fábrica interna; prepara uma ficha futura de deployment. [E, D e I]

A clarificação de Nobel fixa a distinção fábrica/produto: a Elpis original
fabrica plataformas; cada instância opera como camada de IA e execução da conta.
O [percurso proposto do código](fabrica-e-produto.md) começa no repo do produto,
passa por build, release e deploy e mantém produção independente da sessão da
fábrica. SUSTAIN trabalha no repo do produto; código e evidência retornam como
candidatos de melhoria, com direitos, teste e decisão de promoção. Não se propõe
sincronização irrestrita de repos nem atualização global silenciosa. [D: pedido;
I: desenho]

## Como transformar previsibilidade em algo verificável

Previsibilidade exige controlar a distribuição de entradas e os critérios de
aceite. Uma linha com entrada delimitada pode ter tempo e qualidade previsíveis
mesmo quando a empresa atende problemas distintos. Uma promessa universal de
prazo para qualquer plataforma empresarial não decorre disso. A Orison já
suspendeu a promessa de 3 a 10 dias até o primeiro loop com relógio nomeado. [I
e D: Palantir/AGENTS.md, decisões de 13-11-2026]

Para software, verificar comportamento, integração, segurança, deploy e
observabilidade da mudança. Para operações, verificar estado e efeito no sistema
de destino, autorização vigente, idempotência/reconciliação e exceções. Para
ambos, o aceite técnico precisa se conectar ao uso e ao resultado do cliente sem
confundir essas etapas. [I, derivada dos contratos da Orison]

Aprendizado deve produzir uma mudança falsificável: uma falha reproduzível, uma
candidata que a corrige e evidência posterior de que o ganho persiste. Retros,
memória e skills são mecanismos de transporte; a melhoria é a propriedade a
demonstrar. Critérios de avaliação e limites de autoridade não podem ser
alterados silenciosamente pelo próprio construtor para atingir a meta. [I;
continuidade da quinta etapa histórica]

## Agenda para o próximo Chief

Atualização de 08-12-2026: a frente de [saúde e entropia](saude-e-entropia.md)
fecha a lacuna de manutenção do harness, e o [programa](programa.md) ordena as
fases até a promoção. A reconciliação pedida abaixo foi feita ali: a ficha de
saúde é a rodada da etapa 1 e absorve a suíte do leitor de recibos. Os itens
seguintes continuam válidos como critérios das fases. [I]

Primeiro, reconciliar o ponto de retomada da etapa 1 com a árvore atual, a
decisão e a restrição de runtime da ficha. A direção já confirmada é provar a
fábrica interna. Persistência mínima é condição dessa próxima rodada; ensaio
deliberado de interrupção pertence à etapa 3 e não deve ser acrescentado
silenciosamente ao escopo da ficha. A avaliação de um único mutante da etapa 1
também não comprova a recorrência exigida pela etapa 2. [D e I]

Segundo, definir se a comparação seguinte pretende melhorar construção de
software, operação interna ou operação de cliente. É possível compartilhar
mecanismos, mas o oráculo de correção e a autoridade não são iguais. Evitar um
único rótulo de autonomia para esconder essa diferença. [I]

Terceiro, usar a matriz de falhas e métricas em
[operações e avaliação](operacoes-e-avaliacao.md) para comparar o mecanismo
existente com alternativas. A comparação deve incluir tempo do Founder, falhas e
abandonos, custo de operação e custo de manutenção. Uma solução tecnicamente
superior pode ser economicamente inadequada à operação solo. [I]

Quarto, testar as premissas de reutilização e sustentação. A fábrica deve
reduzir custo por outcome sustentado sem multiplicar forks, exceções e
obrigações difíceis de manter. Uma biblioteca comum só gera ganho quando o
invariante, os direitos de reuso e a interface estiverem demonstrados. [I;
restrições de LEARN em Palantir/orison/README.md]

As perguntas abertas são: qual classe de entrada será promovida; como medir
resgates separadamente das decisões humanas reservadas; qual evidência torna o
aceite independente; como detectar efeito ambíguo; que condição suspende a
linha; e qual custo máximo por resultado aceito torna a linha útil à meta
comercial. Não são decisões resolvidas pelo catálogo de repositórios. [I]

O critério proposto no estudo anterior é uma série auditável de entradas novas
com entregas corretas aceitas sem resgate humano rotineiro, sob envelope
explícito, falhas contidas e melhoria posterior comprovada. Ampliar o rótulo à
Elpis exige declarar classes e volume cobertos. Isso permanece critério de
pesquisa, não certificação obtida ou limiar numérico ratificado. [D e I]
