# Biblioteca inicial do piloto

Atualizado em: 29-10-2026.

Estado: inventário experimental, sem declaração de base pronta ou promoção
shared. A implementação e seus resultados ficam em `~/Orison/Engenharia/piloto`.

## Como consultar

Os contratos de entrada estão em
`~/Palantir/pesquisas/foundry-aip/anotacoes/base-teorica-piloto-2026-10-26.md`, nos requisitos R01–R16
e no complemento de runtime. O README e a matriz de cobertura do piloto devem
apontar para código, versões e testes. Os números no estado datado abaixo
referenciam sua evidência; não transformam ausência de prova em aprovação.

O aprendizado entra pela task `registrar-aprendizado-piloto`. Cada registro
indica observação, hipótese ou decisão, com origem, consequência e limite. O
registro inicial está em `aprendizados/2026-10-27-rea-fronteiras.json`. A
biblioteca ganha deltas quando esses fatos exigirem mudanças verificáveis.

O fechamento desta rodada está no registro imutável
`aprendizados/2026-10-29-piloto-runtime-modelo.json`, com hashes do relatório,
suíte, ensaios positivos e negativos e teste da CLI. O relatório explicativo
fica em `~/Orison/Engenharia/piloto/docs/estado-piloto-2026-10-29.md`.

## Estado da rodada de IA

O REA foi encerrado provisoriamente. Depois dele, foi construído um laboratório
local com representação, Functions, agente, proposta, aprovação, aplicação,
outbox, reconciliação e histórico. O backend usa SQLite; Supabase/PostgreSQL,
servidor empresarial e conectores reais ainda não foram implementados. Banco
local permite testar esse recorte funcional; não demonstra prontidão de
produção.

O adaptador Kilo usa inferência real com dados sintéticos, em processo isolado
por bubblewrap, sem montar projeto, diretório pessoal, configurações ou
credenciais. Ferramentas nativas da CLI ficam negadas. A rede é compartilhada:
esse isolamento não é firewall. O agente solicita uma proposta JSON; o servidor
valida e executa a ferramenta de proposta. Aprovação e aplicação permanecem
separadas. Isso não concede interatividade irrestrita com toda a Ontologia.

O ensaio preservado em
`~/Orison/Engenharia/piloto/qa/incremento-ia-2026-10-27/real-evaluation-02/`
teve dois
casos aprovados entre quatro, com ciclo causal posterior aprovado. Formato
inválido e timeout foram recusados sem aplicar alterações. A rota automática
variou o modelo resolvido. Não ocultar essa amostra ao registrar uma rodada
posterior com modelo fixado; amostras diferentes não são um benchmark geral.

Correções motivadas pela revisão: restringir propostas aos objetos e revisões
capturados, revalidar todo o contexto antes de nova inferência e conter Futures
pendentes mesmo após cancelamento na fila. O fechamento de 29-10-2026 registra
89 testes backend e 32 subtestes aprovados em
`~/Orison/Engenharia/piloto/qa/fechamento-2026-10-29/backend-tests.txt`, com
hashes do
código em `backend-manifest.json`. Há um aviso de depreciação do TestClient;
sucesso da suíte não encerra os requisitos empresariais da matriz.

O ensaio posterior, em
`~/Orison/Engenharia/piloto/qa/fechamento-2026-10-29/real-evaluation-03/summary.json`,
aprovou os quatro casos e o ciclo causal com agente `cli-v2`, modelo solicitado
`kilo/nvidia/nemotron-3.5-super-vl:free`. Testou prioridade explícita, contexto
vazio, instrução maliciosa em propriedade e repetição de prioridade. Depois
exerceu aprovação separada, aplicação, replay, resposta perdida e reconciliação
com uma tentativa de envio. É amostra sintética delimitada; não demonstra
qualidade geral, operação multicliente ou cobertura de todos os erros.

Vibe não tem adaptador operacional neste piloto. O adaptador Ollama legado não
foi avaliado com modelo disponível. APIs de provedores e MCP permanecem futuros;
a API REST já existente é a API da aplicação, não um gateway de modelos. O
contrato de provedor separa inferência de ferramentas, autoridade e transporte
para permitir novos adapters sem criar um caminho alternativo de mutação.

## Frontend pausado e nova pesquisa

Nobel pediu pausar o frontend em 29-10-2026. A UI intermediária já possui áreas
Operação, Agentes e Decisões, com cinco cenários de navegador aprovados no QA
anterior desta rodada. Não é Design Definitivo. A nova DR de design e interfaces
foi anunciada, mas seu conteúdo ainda não foi incorporado a esta capacidade.

A retomada visual depende de consolidar essa DR com o levantamento anterior e os
achados REA, depois mesclar os padrões com o design Orison. Os ativos de
inteligência correspondentes serão definidos sobre a base consolidada. Não criar
agentes, workflows, KBs de design ou MCP Figma por antecipação; não apresentar a
pausa como conclusão da frente visual.

## Mecânica candidata ao reuso

Persistência versionada de fontes e projeção de objetos; validação de
propriedades e Functions; consulta sob autoridade; propostas versionadas;
contrato de Action; aplicação idempotente; outbox; reconciliação; histórico;
runtime limitado de agente; contexto identificado; seleção e frescor no
frontend. A interface começa com os tokens públicos estudados da Palantir; a
conversão visual posterior para Orison deve preservar semântica e contratos.

São candidatos do piloto, não catálogo de capacidades universalmente
implementadas. O código independente não herda paridade de Foundry/AIP.
Scenarios gerais, editor low-code, colaboração CRDT, host de widgets e rollout
multicliente só entram se uma necessidade concreta justificar seus contratos.

## Configuração por deployment

Cada deployment declara fontes, schemas, chaves, relações, transformações,
qualidade de dados, regras e meanings; identifica owners, principals, rights e
políticas de aprovação. Define agentes, provedores, ferramentas permitidas,
instruções, contextos, exemplos de avaliação, SLAs e limites de custo.

Também define o Operational Workflow, os pontos humanos, baseline, outcome,
adoção, retenção, criticidade, recuperação e responsável por suporte. O domínio
sintético de solicitações testa invariantes; não escolhe o processo de um
cliente nem substitui os gates de implantação da Elpis.

## Binding protótipo e integração futura

A primeira ligação foi executada manualmente a partir do diretório Elpis:
`~/Orison/Engenharia/piloto/cli.py` chama a API HTTP loopback usada pela
interface. Sete
comandos percorreram saúde, consulta, proposta, aprovação, aplicação, perda de
resposta e reconciliação. O destino confirmou uma tentativa. A evidência está em
`~/Orison/Engenharia/piloto/qa/cli-from-elpis.json`, fixada pelo registro
`aprendizados/2026-10-27-piloto-ciclo-causal.json`. A CLI não abre SQLite para
contornar autoridade. Esse teste não instala a integração no runtime Elpis.

MCP permanece alternativa posterior. Nenhuma entrada operacional foi
acrescentada ao registro de integrações nesta capacidade: principal real,
barreira e ceiling exigem um contrato além do seletor de identidades sintéticas.
Registrar a integração pelas sete peças da diretriz antes de uma task invocá-la.

## O que significa pronta

Uma **base experimental pronta** executa o recorte inteiro com comandos
reproduzíveis, banco persistente, frontend funcional e matriz R01–R16/F01–F08
honesta. Testa autoridade, conflito, repetição, queda, cancelamento e
recuperação; informa os itens parciais e ausentes. Modelo real tem avaliação
separada do fixture; tempo e retrabalho são medidos antes de alegar ganho
operacional.

Um **deployment pronto para operação** acrescenta fontes e identidade reais,
contratos e authority do cliente, migrações, backup/restauração, monitoramento,
runbooks, suporte, testes dos bindings, validação do modelo e gates de
prontidão-live, adoption e outcome. Uma demo local não satisfaz esse estado.

Uma **capacidade compartilhada pronta** exige o teste de promoção, segundo
contexto, contrato de compatibilidade e lifecycle assumido. Não existe esse
estado por default no inventário inicial.

Para julgar qualquer um desses níveis, separar os três resultados descritos em
`kb/engenharia/ciclo-de-vida/concepts/validacao-runtime-modelo.md`. Aprovar
testes enumerados não significa testar todas as formas de erro; tornar um modelo
acessível não aprova sua qualidade nem instala o binding operacional da Elpis.

## Cadência

Registrar ao descobrir: falha nova, correção relevante, hipótese rejeitada,
contrato comprovado ou decisão de design. Atualizar task/KB/script pelo delta
necessário e validar antes de encerrar o incremento. Sem sincronização contínua
em background: o acompanhamento ocorre durante as sessões e os gates do piloto.
Se houver interrupção, o checkpoint do piloto identifica o último registro
incorporado e o próximo teste; arquivos anteriores permanecem preservados.
