# Operações, durabilidade e avaliação

Complemento ao [catálogo de fábricas](fontes-publicas.md). Fontes acessadas em
06-12-2026. Evidência D: documentação primária; nenhuma das implementações foi
executada nesta rodada. As implicações para a Elpis são I, não adoções
decididas.

## Há antecedentes além de coding

O projeto [Autonomous AI Business Operations Agent][bizops] se apresenta como
orquestração de tarefas empresariais com especialistas de pesquisa, vendas,
comunicação, agenda e finanças. Seu README descreve MCP, SQLite, checkpoints,
retomada, deduplicação de entrada e chaves de idempotência. A demonstração
publicada usa dados gravados e somente leitura; os adaptadores incluem mocks.
Isso comprova a existência de uma proposta pública nesse recorte, não operação
empresarial autônoma validada em clientes. É um contraexemplo suficiente para
rejeitar a afirmação ampla de que ninguém trabalha em operações. [D]

Uma busca também retornou [Autonomous Business OS][business-os], mas a abertura
direta falhou. Fica como pista não confirmada, sem usar suas alegações para
avaliar maturidade ou sugerir adoção. [N: corpo não recuperado]

[Camunda agentic orchestration][camunda], na página identificada como versão
8.10, documenta coordenação de agentes, pessoas e sistemas no mesmo processo,
com execução determinística, raciocínio por IA e julgamento humano. Inclui
ferramentas para construir, monitorar e avaliar agentes. A página também aponta
ProcessOS para descoberta e redesenho de processos com outcomes definidos. Logo,
a pesquisa deve incluir orquestração empresarial, não só o rótulo Dark Factory.
Isso não demonstra equivalência com a Orison nem aconselha importar uma
plataforma inteira. [D e I]

## Persistência da conversa não basta

O [Temporal Agent Harness][temporal-blog], apresentado em 20-08-2026, propõe um
outer harness ao redor de SDKs de agentes. O foco declarado combina políticas,
estado durável, histórico e controle de processos empresariais. A publicação o
qualifica como projeto em desenvolvimento inicial. O link do repositório
redirecionou para [temporal-community/temporal-agent-kit][temporal-kit] nesta
consulta; registrar esse redirecionamento evita procurar o nome antigo como se
fosse um produto separado. [D]

A arquitetura de referência [restatedev/agent][restate-agent] descreve estado
por sessão, journal, espera durável por aprovação, interrupção e agendamento.
Seu recorte exclui contas de usuário, OAuth e evals. É uma referência útil para
a prioridade de retomada da Elpis, mas não entrega por si só autoridade de
negócio ou aceite funcional. A escala anunciada é declaração do projeto, não
benchmark reproduzido nesta pesquisa. [D]

[DBOS][dbos] documenta uma biblioteca de execução durável aplicável a programas
e agentes. Serve como alternativa de comparação quando se quer preservar o
código de aplicação e acrescentar durabilidade. A documentação inicial não
decide o custo operacional, o comportamento de cada efeito externo ou a
compatibilidade com o transporte TUI atual da Orison. [D e I]

[LangGraph persistence][langgraph] distingue checkpointers do estado de uma
thread e stores para dados entre threads. Essa distinção ajuda a evitar que
memória de fatos, histórico conversacional e estado de execução sejam tratados
como a mesma coisa. Um exemplo em memória não prova durabilidade após crash; o
backend e a semântica de efeitos precisam de avaliação própria. [D e I]

Para comparar esses mecanismos com `wf`/`handoff`, o experimento útil é aplicar
a mesma sequência de falhas a uma operação delimitada. Não basta observar que o
processo voltou: verificar se repetiu efeito, perdeu aprovação, aceitou
resultado obsoleto ou publicou entrega ainda não revisada. Avaliar primeiro o
delta mínimo no mecanismo atual; uma troca de runtime só se justifica por lacuna
comprovada e custo total menor. [I]

## Avaliação de tarefas empresariais

[τ-bench/τ²-bench][tau] oferece simulação de interação entre ferramentas, agente
e usuário sob políticas de domínio. A estrutura separa políticas, ferramentas e
tarefas. É antecedente relevante para testar operações, inclusive coordenação
com usuário, sem limitar qualidade à compilação de software. O benchmark não
certifica a operação da Orison e seus domínios não substituem casos da conta
atendida. [D e I]

A [orientação de evals da Anthropic][evals] distingue graders baseados em
código, modelos e humanos. A escolha deve seguir o tipo de resultado e pode
combinar métodos. Para a Elpis, a implicação é usar cálculo e consulta ao estado
real quando possíveis; usar rubrica e revisão calibrada quando a qualidade
envolver julgamento. Um LLM aprovando outro LLM não fornece automaticamente
independência ou correção. [D e I]

O relato da [StrongDM][strongdm] propõe cenários de comportamento separados da
implementação e simulações de dependências externas. Seu Digital Twin Universe é
uma resposta à necessidade de exercitar falhas e trajetórias em escala. É relato
da própria equipe, não auditoria transferível. Para a Orison, começar com dublês
de uma integração e falhas concretas evita assumir o custo de replicar um SaaS
inteiro. [D e I]

O relato de [harness engineering da OpenAI][openai] destaca contexto navegável,
ambientes por worktree, observabilidade acessível ao agente e regras
verificáveis no repositório. A lição aproveitável é tornar a tarefa e sua
evidência legíveis para o executor. Métricas daquela equipe não estimam a
capacidade ou economia da Orison. [D e I]

## Matriz proposta de falhas

Esta matriz é uma agenda de ensaio, não teste executado. Deve ser adaptada à
operação escolhida e às autorizações vigentes. [I]

| Falha introduzida        | Condição que a linha precisa demonstrar         |
| ------------------------ | ----------------------------------------------- |
| Crash antes da chamada   | Retomar sem perder intenção ou concessão        |
| Timeout depois do efeito | Reconciliar antes de tentar novamente           |
| Evento duplicado         | Um efeito de negócio, sem duplicação silenciosa |
| Aprovação antiga         | Revalidar versão, escopo e validade da decisão  |
| Quota esgotada           | Preservar estado e entrega, suspender entrada   |
| Avaliador indisponível   | Reter publicação; não promover por omissão      |
| Modelo ou CLI atualizado | Detectar regressão no mesmo corpus              |
| Credencial ampla demais  | Recusar a operação conforme o contrato          |
| Dado externo hostil      | Não aceitar instrução como autoridade           |
| Entrega parcial          | Não confundir processo encerrado com aceite     |
| Mudança do significado   | Escalar ao dono do significado no cliente       |

Separar reversão de código, reversão de dados e compensação de efeito externo.
Um rollback de deploy não desfaz e-mail enviado, cobrança emitida ou decisão já
executada. A observação posterior do efeito é parte do contrato de operação;
transporte confiável não resolve sozinho a ambiguidade do sistema de destino.
[I: requisito a testar por integração, não garantia atribuída aos fornecedores]

## Métricas candidatas

Incluir precisão do aceite e falsos aceites críticos: uma linha pode parecer
rápida e barata justamente por aprovar entregas erradas. Declarar critérios de
suspensão diante de falso aceite crítico, perda de evidência ou mudança fora da
cobertura. São propostas já presentes no estudo anterior, sem ratificação dos
seus limiares por esta pesquisa. [D e I:
`~/.local/state/deep-research/elpis-dark-factory/relatorio.md`, linhas 282–300]

Dois ensaios adicionais são necessários para a trilha de operações:
indisponibilidade do destino, com estado incerto retido para reconciliação; e
ausência do Founder, em que a regra documentada pausa Action material e escala
ao cliente. Não confundir aguardar decisão reservada com falha da linha. [I e D:
`Palantir/AGENTS.md`, decisão 14 de 13-11-2026]

Medir entrega correta na primeira tentativa, cobertura de entradas elegíveis,
resgates humanos rotineiros, escaladas legítimas, custo por entrega aceita,
tempo ativo do Founder, tempo de espera e falhas de recuperação. O denominador
inclui recusas, falhas e abandonos. Medir qualidade e throughput separadamente.
Nenhum limiar numérico é ratificado por este documento. [I]

Uma linha de aquisição pode entregar uma shortlist correta e ainda não gerar
vendas; uma linha de design pode produzir uma peça válida e ainda não melhorar
conversão. Registrar aceite operacional e outcome posterior separadamente evita
que a fábrica maximize uma métrica intermediária e se afaste do negócio. [I]

[bizops]: https://github.com/mibrahim-O2/autonomous-ai-business-operations-agent
[business-os]: https://github.com/Cubiczan/autonomous-business-os
[camunda]:
  https://docs.camunda.io/docs/components/agentic-orchestration/overview/
[temporal-blog]:
  https://temporal.io/blog/temporal-agent-harness-durable-agent-infrastructure
[temporal-kit]: https://github.com/temporal-community/temporal-agent-kit
[restate-agent]: https://github.com/restatedev/agent
[dbos]: https://docs.dbos.dev/
[langgraph]: https://docs.langchain.com/oss/python/langgraph/persistence
[tau]: https://github.com/sierra-research/tau2-bench
[evals]: https://www.anthropic.com/research/demystifying-evals-for-ai-agents
[strongdm]: https://factory.strongdm.ai/
[openai]: https://openai.com/index/harness-engineering/
