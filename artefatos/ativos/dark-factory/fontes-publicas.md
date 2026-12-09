# Catálogo público de fábricas

Consulta em 06 e 07-12-2026. O catálogo distingue produto executável,
especificação, protocolo e relato. Capacidades abaixo são D, declaradas pela
fonte, salvo indicação explícita. Não houve instalação, benchmark ou validação
de produção. As recomendações de transferência são I. A pesquisa abrange as sete
URLs indicadas; `godarkfactory.com` e `peter-stratton/dark-factory` são
superfícies do mesmo projeto, confirmado pelo link GitHub do site.

## godark e peter-stratton/dark-factory

[Site](https://godarkfactory.com/) e
[repositório](https://github.com/peter-stratton/dark-factory). CLI Go orientada
a Claude Code e GitHub. Documenta implementador, revisor de qualidade e revisor
funcional com permissões separadas, cenários, branches isoladas, dependências
entre issues, ciclos de correção e merge configurável. O site mostrava v0.27.0 e
declara Elastic License 2.0. Isso não equivale a licença permissiva sem
restrições; a licença precisa ser conferida antes de incorporação.

Transferência: decompor issue e cenários, separar avaliação funcional da revisão
de código, medir retries e preservar evidência por execução. Limite: o recorte é
entrega de software em GitHub, não reconciliação de efeitos em ERP, cobrança ou
CRM. A alegação de ter sido construído pelo próprio pipeline é autodeclaração,
não auditoria desta pesquisa. [D e I]

## Fabro

[Repositório](https://github.com/fabro-sh/fabro). Orquestração de processos de
software em grafos Graphviz DOT, com loops, paralelismo, gates humanos e
roteamento entre modelos. Documenta checkpoints Git, eventos duráveis, API/UI e
sandboxes, incluindo integração com Daytona. A página declara MIT.

Transferência: estudar contrato de nó, transição, checkpoint, retomada e
evidência exportável. Limite: preservar snapshots de código não demonstra
reconciliação de efeitos empresariais. Seu desenho em cloud precisa ser
confrontado com a norma local por padrão da Orison. A presença de gates
configuráveis mostra que Dark Factory não significa retirar toda decisão humana.
A afirmação de qualidade garantida é linguagem do fornecedor, não conclusão
deste catálogo. [D e I]

## sancovp/dark-factory

[Repositório](https://github.com/sancovp/dark-factory). Experimento de agentes
que desenvolvem skills e mantêm o repositório por gates de CI/CD. O README
também descreve uma linha de conhecimento com Prolog, crescimento de módulos,
publicação e correções por issues. Declara MIT e ressalva que coerência do grafo
não prova verdade factual.

Transferência: separar candidato, teste e promoção; manter registro de
supersessão e comparar efeito da melhoria. Limite: economia de jogo, score de
skill e consistência lógica não demonstram outcome empresarial. É uma referência
experimental de aprendizado e produção de conhecimento, não prova de que
operação de cliente pode funcionar sem governança semântica. [D e I]

## the-dark-factory

[Organização](https://github.com/the-dark-factory), não um único produto. Além
de bindings e métodos formais, inclui
[Crucible_AGPL](https://github.com/the-dark-factory/Crucible_AGPL), fábrica
experimental Ada/SPARK cujo README declara encerramento do desenvolvimento,
resultado abaixo da expectativa e ausência de suporte. Geração acompanhada de
verificação formal não eliminou limitações do processo. O projeto declara AGPL;
licença da organização não substitui a de cada repositório. [D]

O
[proven-modbus-gateway](https://github.com/the-dark-factory/proven-modbus-gateway)
propõe limitar comandos Modbus aos permitidos pelo local, usando SPARK/Ada. É
referência de boundary operacional verificável, sem demonstrar fábrica geral de
tarefas empresariais. Transferência: estudar recusas explícitas, invariantes e
evidências de falha, além de relatos de sucesso. A primeira leitura da
organização foi ampliada: não se limita a bindings nem deve ser descartada como
mero homônimo. [D e I]

## AWS Open Agentic Platform

[Documento Dark Factory](https://github.com/awslabs/open-agentic-platform/blob/main/docs/dark-factory/README.md).
Descreve issue rotulada, agente de coding, avaliação holdout, revisão de
segurança/ops, PR, aprovação humana e merge com teardown. A topologia usa Argo
Workflows, isolamento e infraestrutura AWS. A fonte declara fases P0–P3b em
execução e trabalho adicional P4/P5; isso permanece relato da fonte.

Transferência: separar infraestrutura de sandbox do consumidor pipeline,
evidência de review, revisão limitada por comentário e limpeza de recursos.
Limite: o documento preserva aprovação humana de merge e sua escala de níveis
não é a mesma da apresentação em `study/`. Complexidade de cluster não é
pré-requisito para a Elpis. A licença da solução não foi inferida da marca AWS;
requer leitura do arquivo aplicável antes de reuso. [D e I]

A inspeção dos
[defaults do chart](https://github.com/awslabs/open-agentic-platform/blob/main/gitops/addons/charts/dark-factory/values.yaml)
encontrou `blocking: false` para holdout e deploy-test, descritos como advisory.
A existência do avaliador não implica que sua falha impeça promoção. Isso é
inspeção estática dos defaults, não configuração de um deployment observado. O
arquivo também declara reaper habilitado; fases do README e recursos do chart
não devem ser confundidos com comprovação conjunta de funcionamento. [E e I]

## DUBSOpenHub/dark-factory

[Repositório](https://github.com/DUBSOpenHub/dark-factory). Skill para GitHub
Copilot CLI, com worktree descartável, papéis especializados e avaliação
sealed-envelope fora do repositório do construtor. Documenta separação de
famílias de modelos, análise de ambiguidade, red team, hardening e entrega
sempre aprovada por humano. Declara MIT.

Transferência: critérios antes de construir, proteção do avaliador e tratamento
explícito de especificações contraditórias. Limite: modelos de famílias
diferentes ainda podem compartilhar erros; testes ocultos também podem estar
errados. O score de falhas nos cenários mede aquele corpus, não confiabilidade
universal nem aprovação institucional. A independência deve ser verificada nas
permissões e no acesso efetivos, não presumida pelo nome dos papéis. [D e I]

O [ADR](https://github.com/DUBSOpenHub/dark-factory/blob/main/docs/ADR.md)
explica a escolha de skill em Markdown/YAML. As instruções dependem do runtime
hospedeiro para isolamento efetivo; conformidade textual não demonstra que o
construtor ficou impedido de acessar o avaliador. [D e I]

## StrongDM e Attractor

[Attractor](https://github.com/strongdm/attractor) publica NLSpecs para
orquestração, coding-agent loop e cliente de LLM unificado. A página declara
Apache-2.0. É material para construir uma implementação, não um runtime pronto
comprovado apenas por existir o repositório.

Transferência: contratos de execução legíveis e implementáveis, separando
especificação de implementação. O relato da equipe sobre cenários e Digital Twin
Universe está discutido em [operações e avaliação](operacoes-e-avaliacao.md),
junto de suas limitações. [D e I]

## Como comparar sem escolher por rótulo

| Referência       | Unidade central       | Pergunta útil para a Elpis                      |
| ---------------- | --------------------- | ----------------------------------------------- |
| godark           | Issue até merge       | Avaliador independente encontra erro funcional? |
| Fabro            | Grafo de execução     | Estado e resultado sobrevivem à interrupção?    |
| sancovp          | Skill e módulo        | Melhoria persiste fora do próprio score?        |
| the-dark-factory | Provas e experimentos | Quais limites persistem com verificação formal? |
| AWS OAP          | Pipeline e sandbox    | Há isolamento e teardown verificáveis?          |
| DUBS             | Spec e testes selados | O construtor consegue influenciar o oráculo?    |
| Attractor        | NLSpec                | O contrato especifica parada e retomada?        |

A tabela é interpretação, não ranking. O melhor padrão depende da lacuna da
linha. Portabilidade de modelo, licença, integração com TUI, tratamento de
segredos, testes e custo de manutenção precisam de inspeção própria antes de
incorporar código. A pesquisa atual autoriza leitura e comparação, não adoção.

## Fontes complementares e limites de coleta

O [catálogo de operações e avaliação](operacoes-e-avaliacao.md) inclui Temporal,
Restate, DBOS, LangGraph, Camunda, um projeto de business operations, τ²-bench e
práticas de evals. Ele amplia o recorte além de coding.

A obtenção direta de SHA pela API pública do GitHub falhou para o Chief: o shell
não resolveu DNS e a ferramenta web não abriu os endpoints tentados. O
[relatório público do Worker][publico] contém candidatos a pins, versões e
licenças; esses metadados não foram todos reconfirmados independentemente e não
são apresentados aqui como baseline validada. URLs de branch são mutáveis; data
de acesso e qualificação D são parte da proveniência. Licenças declaradas na
interface/README não substituem revisão do texto e das dependências da versão
selecionada. Stars e volume de commits não medem confiabilidade operacional.

## Bibliografia temática para aprofundamento

As referências abaixo ampliam a descoberta; não receberam a mesma profundidade
de inspeção dos projetos acima. São pistas de leitura do relatório público, não
recomendações de adoção ou evidência de runtime validado.

- [CXDB](https://github.com/strongdm/cxdb): armazenamento de contexto e
  histórico de execução; comparar com evidência durável e reconstrução de uma
  run.
- [Hatchet](https://github.com/hatchet-dev/hatchet) e
  [Inngest](https://github.com/inngest/inngest): pesquisar execução de jobs,
  eventos, retries e recuperação, incluindo limites dos efeitos externos.
- [n8n](https://github.com/n8n-io/n8n): integração e automação de processos;
  comparar fronteira entre workflow de negócio e harness agêntico.
- [OPA](https://github.com/open-policy-agent/opa) e
  [Cedar](https://github.com/cedar-policy/cedar): políticas de autorização;
  política técnica não estabelece autoridade institucional por si.
- [Kubernetes controllers](https://kubernetes.io/docs/concepts/architecture/controller/):
  estudar reconciliação de estado desejado e observado, sem presumir transações
  de negócio ou rollback de efeitos externos.
- [METR, reward hacking](https://metr.org/blog/2025-06-05-recent-reward-hacking/):
  investigar como detectar otimização do score que viola o objetivo.
- [Stripe Minions](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents):
  relato industrial de agentes de coding, a confrontar com seus limites de
  escopo e supervisão.
- [Dan Shapiro, cinco níveis](https://www.danshapiro.com/blog/2026/01/the-five-levels-from-spicy-autocomplete-to-the-software-factory/):
  taxonomia para comparação, não norma nem certificação da Elpis.

[publico]:
  /home/nobelhenrique/.local/state/despacho/261206-214121-agy/relatorio.md
