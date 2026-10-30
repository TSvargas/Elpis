# Atlas Palantir: repertório visual e de interface

> **Propósito**: consulta por camada para Nobel e `revisor-design`, sem escolha
> de identidade ou recomendação de adoção para a Orison.
>
> **Confiança**: alta nos valores publicados ou computados no recorte; limitada
> nas interpretações e desconhecida no efeito comercial isolado.
>
> **Fonte**: DR-09 bruta, pesquisa de 28-10-2026, seção “Design System
> Atlas”; Gate DR-09 e KIT-09, fechados em 29-10-2026; REA de
> frontend, design, tokens verificados, manifesto
> de imagens, React, widgets e contratos
> documentais, 26-10-2026; estudo de frontend e
> anexos, 13-10-2026; referência Tatico, 10-10-2026, revisão
> 1.1 de 11-10-2026; README, PRODUCT,
> DESIGN e tokens.js da overview local.
>
> **Validado em**: 30-10-2026.

## Como ler as origens

[KIT · CT-K09-10] Há três sistemas: marca/web, toolkit open source Blueprint e
aplicações Foundry/Workshop/Slate/AIP. Blueprint não é brandbook nem prova de
que o sistema inteiro esteja em uso numa aplicação proprietária. QG09 e
DC-GC-09-016 mantêm este atlas descritivo; o Gate não aprovou paleta, fonte,
logo ou componente para a Orison.

[bruta · método] As marcas abaixo valem para o parágrafo ou item inteiro. `EV`
abrevia EVIDÊNCIA VISUAL da bruta, inclusive código e estilos computados; não
significa screenshot preservada. NARRATIVA CORPORATIVA descreve o que a empresa
declara; DEPOIMENTO EXTERNO identifica mediação de terceiros; INFERÊNCIA,
HIPÓTESE e UNKNOWN preservam os limites da origem. Alta, Média e Baixa são as
confianças registradas, sem promoção de classe nesta referência.

[REA 26-10 · método] `pacote público`, `probe controlado`, `documentação` e
`imagem oficial` distinguem artefato, ensaio sintético, contrato descrito e
aparência publicada. Não houve acesso a aplicação autenticada. Estados propostos
pelo relatório levam `proposta`, sem virar comportamento observado.

[Tatico · método] `C` significa confirmado em código/documentação; `O`,
observado em imagem oficial; `P`, proposta autoral. Nomes semânticos
normalizados pelo estudo não são APIs da Palantir. A reconstrução autoral de
13-10-2026 também fica separada de código extraído. Para os registros da bruta,
ver [índice de evidências](evidencias.md).

## Princípios

[bruta · NARRATIVA CORPORATIVA · Alta] Comunicações declara responsabilidade
pela coerência do site, microsites e componentes compartilhados. Blueprint se
destina a interfaces desktop complexas e densas em dados, com composição, reuso,
acessibilidade e pouca intrusão de CSS. Seu propósito não é mobile-first.
Rationale publicado: aproximar design e engenharia e tornar peças reutilizáveis;
os padrões internos de marca não foram publicados.

[bruta · EV · Alta] Nos documentos de cor do Blueprint, cinza estrutura o
contêiner; intents dirigem atenção e comunicam função. Azul destaca ações, verde
indica sucesso, laranja alerta e vermelho assinala erro/destruição. Esse
rationale funcional não explica a escolha de cada hexadecimal.

[bruta · NARRATIVA CORPORATIVA · Alta] Workshop recomenda até cinco ações
primárias de navegação, até dez componentes visíveis e 30–40% de espaço vazio,
com filtros à esquerda e hierarquia reconhecível pelo squint test. São boas
práticas da aplicação, sem demonstração de efeito universal.

## Cor

[bruta · EV · Alta] A web declara texto `#1e2124`, secundário `#636363` e
discreto `#767676`; fundos `#ffffff`, `#f3f3f3` e `#f9f9f9`. A home examinada
renderizou 16 cores acromáticas. `--accent-color: #2b5945` estava declarado sem
uso nas sete páginas. A AIP usava gradiente com `#9881f3` e `#13c9ba`. Rationale
de marca: sem rationale público.

[Tatico · C] O CSS consultado em 10-10-2026 e 11-10-2026 declara seis temas,
incluindo acentos verde, azul, gold, mint e salmon, além de escalas qualitativas
clara/escura. [bruta · EV · Alta] A inspeção de 28-10-2026 distingue declaração
de uso efetivo. Esses resultados coexistem: paleta disponível não significa
acento renderizado em toda página. A hipótese de derivação da web a partir do
Blueprint é [bruta · INFERÊNCIA · Média], baseada em coincidências parciais de
hex.

[REA 26-10 · pacote público] Blueprint core 6.21.0 e colors 5.1.16 confirmam
primary `#2d72d2`, success `#238551`, warning `#c87619` e danger `#cd4246`.
[bruta · EV · Alta] Os estados BP6 escurecem no hover e no pressionado; warning
usa foreground escuro por contraste. Fundos de aplicação são `#f6f7f9` no claro
e `#1c2127` no escuro; intents mantêm os valores entre temas, com ajuste na
camada de superfície.

[Tatico · C, revisão 1.1] O estudo descreve o preenchimento warning sólido como
tom derivado próximo de `orange.5`. [bruta · EV · Alta] A tabela de intents BP6
registra rest `#c87619` (tom 3). São descrições de saídas/camadas que não devem
ser fundidas: conferir componente e compilação antes de tratar uma como valor
universal. Esta referência mantém a divergência da origem sem nova adjudicação.

[bruta · EV / INFERÊNCIA · Alta] Os aliases dark não são todos equivalentes:
fundo secundário compila como `#111418`, mas aparece como `#1c2127` no export;
elevado compila como `#252a31`, contra `#2f343c` no export. A bruta atribui a
divergência a definições duplicadas com `!default`. Não escolher um valor
silenciosamente ao consultar outra saída.

[Tatico · C] O conjunto BP6 tem 87 cores; a prévia BP7 tem 170, em 17 rampas de
dez passos. [bruta · EV · Alta] BP7 está explicitamente não construída e BP6
segue ativa no pacote examinado. Conjuntos completos: tokens,
tokens.js, inventário UI e “Design System Atlas
→ Átomos → Cor” da bruta. Plottable tem paleta própria; uso atual dessa
paleta no produto permanece UNKNOWN na bruta.

## Tipografia

[bruta · EV · Alta] Alliance No.1 serve ao texto web e No.2 ao display. Raiz de
18 px; texto de 16–18 px; lead de 34 px; display de 50–100 px em desktop;
earmarks de 10 px, caixa alta e tracking de `0.05em`. Peso 400 domina; tracking
de display varia de `-0.02em` a `-0.05em`. Rationale: sem rationale público;
hierarquia por escala é [bruta · INFERÊNCIA]. Apercu Mono Pro e Rosart estavam
declaradas, mas não carregadas nas páginas examinadas.

[bruta · EV · Alta] Blueprint usa pilha de sistema, base de 14 px, pequena de 12
px e grande de 16 px; entrelinha base `1.28581`, aproximadamente 18 px. H1–H6:
36/28/22/18/16/14 px, peso 600. A camada experimental publica outra rampa,
16/20/24/28/46 px; ela não corresponde um a um a H1–H6. Rationale documentado: o
toolkit não fornece fonte própria; entrelinha calibrada no código.

[bruta · NARRATIVA CORPORATIVA · Alta] Workshop documenta Source Sans Pro,
distinta da pilha do Blueprint. [bruta · DEPOIMENTO EXTERNO · Média] Há relatos
de texto pequeno e quebra com zoom acima de 100%. Isso não estabelece defeito
universal nem autoriza transferir o tamanho de uma camada para outra.

[bruta · EV · Alta nos pontos / Baixa na data] Capturas históricas passam de DIN
Next e Blender Pro, em caixa alta, para Alliance até 15-06-2022. A troca ocorreu
entre 30-09-2020 e 15-06-2022; falta bisseção. O desenho tipográfico do wordmark
permanece UNKNOWN; registro nominativo não identifica sua fonte.

## Espaçamento e grid

[bruta · EV · Alta] Web: 12 colunas, `--max-width: 80rem` (1440 px), gutters de
10/15/30 px e espaço vertical de seção de 60/80/100 px. Breakpoints em
35/47.5/60/75/90em equivalem a 560/760/960/1200/1440 px na base inicial do
navegador, distinta da raiz de 18 px. Rationale: sem rationale público; a
derivação de espaço pelo gutter é [bruta · INFERÊNCIA].

[REA 26-10 · pacote público] Correção ao estudo de 13-10-2026: `$pt-spacing` e
`$pt-border-radius` são 4 px; `$pt-grid-size` é 10 px. [bruta · EV · Alta] O
grid de 10 px está deprecated por compatibilidade; migração para espaço de 4 px
aparece em core 6.2.0/6.3.0. A frase histórica “grade e raio de 4 px” confundia
variáveis. Botões padrão/pequeno/grande têm 30/24/40 px.

[bruta · EV · Alta] Workshop oferece Compact 16 px, Regular 24×48 px e Large
40×62 px, além de customização. O valor 62 não segue múltiplo de quatro. [bruta
· NARRATIVA CORPORATIVA · Alta] Compact é recomendado em muitos casos; as boas
práticas citam toque de pelo menos 30 px. Isso não equivale ao alvo autoral de
44 px do Tatico nem a uma auditoria de acessibilidade.

## Formas e raios

[bruta · EV · Alta] Home/AIP/Impact combinam raios 4/6 px e pílulas 48/60 px;
templates explore examinados têm raio zero. Blueprint tem raio-base de 4 px, sem
escala geral de raios; algumas variantes são arredondadas. Rationale: sem
rationale público. Os regimes coexistem por superfície.

[bruta · EV · Alta, medição do pesquisador] O símbolo combina anel e chevron, em
viewBox 300×400: espessuras aproximadas de 31,3 e 32,0, vão de 30,3 e braços a
cerca de 23°. A equivalência óptica monolinear é [bruta · INFERÊNCIA]. Não é
especificação oficial nem instrução para redesenhar a marca Orison.

## Elevação

[bruta · EV · Alta] Blueprint publica níveis 0–4: borda, sutil, padrão,
popover/dialog/tooltip e máximo. No escuro há bordas internas claras e sombras
mais opacas. O rationale documenta o papel dos níveis, sem justificar todos os
números. Fórmulas completas: “Elevação” da bruta e
tokens.js.

[bruta · INFERÊNCIA · Média] Na web, profundidade tonal foi observada; sombras
não foram extraídas. [bruta · NARRATIVA CORPORATIVA · Alta] Workshop recomenda
drop shadow para seções importantes e inner shadow para menores. Não fundir essa
regra com a composição editorial da web.

## Iconografia

[bruta · EV · Alta] Na home há poucos SVG e setas tipográficas; índices como
`/0.1` a `/0.5` organizam produtos. Blueprint icons 6.14.1 contém 706 ícones
clássicos em grids 16/20 px e 719 next icons experimentais, redesenhados num
grid de 16 px; 403 têm variante filled. Rationale dos next: linguagem de desenho
unificada. Catálogo completo em inventário UI e “Iconografia” da
bruta, sem reprodução nesta referência.

## Motion

[bruta · EV · Alta] A web computada em 28-10-2026 mostra transições de 0,25–0,5
s, carrossel com `fadeOutDown` de 0,5 s e marquee de 324 s linear infinito.
Blueprint usa base 100 ms, curva `cubic-bezier(0.4, 1, 0.75, 0.9)` e múltiplos,
como dialog de 300 ms e skeleton de 1 s. Sem rationale público para as curvas.

[Tatico · C] O CSS estudado em 10-10-2026 e 11-10-2026 declara durações de
75–350 ms e redução a `.01ms` sob `prefers-reduced-motion`. [bruta · EV · Alta]
A inspeção posterior conta três regras de redução na web e nenhuma no CSS
Blueprint compilado; `--bp-emphasis-motion-reduced: 0` não tinha consumidor
encontrado. CSS declarado, estilo computado e escopo do pacote são observações
distintas, sem garantia global de movimento reduzido. [KIT · CT-K09-05] Vídeos
da bruta não foram assistidos; não extrair cinemática de transcrições.

## Z-index

[bruta · EV · Alta] Blueprint: base/conteúdo/overlay/cabeçalho de dialog em
0/10/20/30; tokens de superfície chegam a 40. Rationale no código: poucas
camadas bastam. Tabelas têm empilhamento local de corpo, cabeçalhos e menus.
[bruta · UNKNOWN] Z-index web não foi extraído na DR-09.

[Tatico · C] O CSS anterior registra 1/2/500/590/900/915/925/950 para a web;
[Tatico · P] associar esses valores a papéis pelos nomes de classe é leitura
autoral. A lacuna da DR-09 não invalida o snapshot anterior nem o torna medição
da página computada em 28-10-2026.

## Moléculas

[bruta · EV · Alta] Web combina botão-contorno de borda 1 px e raio 4 px,
link-seta, earmark e pílulas de seleção. Blueprint ortogonaliza `variant`
(solid/minimal/outlined), intent e size; inclui Tag, Input, Menu, Callout,
Tooltip, Toast, Tab, Spinner, Skeleton e Progress. Rationale de variantes: ação
principal, sutil e intermediária; toast é feedback efêmero, de 5 s, pausado em
hover/foco. O catálogo e medidas ficam na seção “Moléculas” da bruta.

## Organismos

[bruta · EV · Alta] Web: header sticky, hero de vídeo, carrossel de notícias,
lista indexada e depoimentos nomeados. Blueprint: Navbar de 50 px, Card com
elevação 0–4, Section, Dialog de 500 px, Drawer de 360 px/50%/90%, Tree,
FormGroup e NonIdealState. HTMLTable é só CSS; Table atende interação de
planilha, com virtualização e edição publicadas. Presença no toolkit não prova
uso desses organismos em todo Foundry. Sem rationale público para cada medida.

## Templates e padrões

[bruta · EV · Alta] Home organiza vídeo, notícias, argumento, produtos,
recrutamento, depoimentos e dois CTAs. Explore usa título/lead/seções; AIP
combina vídeo, metadados e UI anotada; Ontology liga diagrama e objetos à
documentação. Workshop organiza header, páginas, seções e overlays; Object View
pode ocupar página ou painel. São estruturas publicadas, sem causalidade
comercial demonstrada.

[bruta · NARRATIVA / DEPOIMENTO · Média–Alta na estrutura] AIPCon reaproveita
clientes no palco, releases e histórias; DevCon organiza lançamentos técnicos;
cartas a acionistas usam ensaio autoral. A descrição do deck 4T25 é de terceiro,
com confiança Baixa. Templates de evento e investidor não são regras de UI.

## Governança

[bruta · EV · Alta] Foco Blueprint usa outline de 2 px e offset de 2 px, com
opacidade `0.752`; o comentário cita contraste WCAG 2.2. Foco de input não é
ocultado. Documentação de cores registra metas WCAG 2.0, com restrições menos
estritas para cores estendidas. Esses fatos não são auditoria completa.

[bruta · NARRATIVA CORPORATIVA · Alta no documento] Foundry declara conformidade
WCAG 2.1 AA condicionada à configuração; nenhum VPAT/ACR público foi encontrado
na pesquisa. [bruta · EV · Alta] Na web há faltas de alt e Careers sem H1; a
home tem H1 visualmente oculto. Limite de amostragem permanece.

[bruta · EV · Alta] Tema Blueprint usa `.bp6-dark` ou
`[data-bp-color-scheme=dark]`, com cascata; popovers detectam o tema do gatilho.
Escuro tem superfícies, bordas e sombras próprias. Densidade usa `compact` e
`size` por componente, sem token global. [bruta · DEPOIMENTO EXTERNO · Média] O
custo de manter paletas acessíveis por tema explica despriorização de dark
segundo respondente comunitário cujo papel não foi verificado.

[bruta · EV · Alta] Naming distingue `$pt-*`, `--bp-*` e classes `bp6`;
namespace versionado permite coexistência de majors. Mudança de variável pública
é breaking change. Lint inclui `@blueprintjs/no-color-literal`,
`prefer-spacing-variable` e `blueprint-html-components`. Rationale: consistência
e compatibilidade. Tokens `--bp-*` são experimentais; BP7 é preview, não norma
estável que substitua silenciosamente Sass compilado.

[bruta · EV / UNKNOWN] O símbolo e o nome têm registros citados pela pesquisa,
sem reivindicação de cor; não foi encontrado guia público de lockup, área de
proteção ou tamanho mínimo. Rationale do desenho e fonte do wordmark continuam
desconhecidos. Ausência encontrada não prova inexistência de guia interno.

## Voz e tom

[bruta · EV · Alta] A fórmula `[modificador] for Every Decision` permanece desde
2023, mudando o modificador entre Operations, Automation e Sovereign AI Systems.
[bruta · INFERÊNCIA] Decisão funciona como eixo verbal estável; efeito em
compreensão/conversão não foi medido.

[bruta · NARRATIVA / DEPOIMENTO · Média] Os registros variam: site declarativo,
CEO ensaístico, recrutamento em manifesto, evento provocativo. A expressão
“sistema operacional da empresa” [NÃO TRADUZIDO] é narrativa da Palantir, sem
importação ao vocabulário Orison. [bruta · EV / UNKNOWN] Há microcopy funcional
de dialog, toast e erro com ação; não foi encontrado guia geral de voz de UI.

## Implementação

[bruta · EV · Alta] Web expõe Next.js, classes `ptcom-design__*`, fontes
auto-hospedadas, Marketo/reCAPTCHA e OneTrust; CMS exato permanece UNKNOWN.
[bruta · NARRATIVA CORPORATIVA · Alta] Vaga descreve TypeScript, React, Next.js,
GitHub e CircleCI para coerência dos pontos de contato.

[bruta · EV · Alta] Blueprint fornece Sass, Less, CSS, JS e ícones SVG/fonte.
Tokens DTCG passam por Style Dictionary, com grupos Palette, Intent, Surface,
Typography, Iconography e Emphasis. [bruta · INFERÊNCIA · Alta] Retematizar em
runtime é leitura da transição; a camada continua experimental. Slate documenta
LESS/Blueprint; a versão efetiva no produto proprietário é UNKNOWN.

## Contratos observados em 26-10-2026

[REA 26-10 · probe controlado] `useObjectSet` preservou resultado anterior ao
trocar filtro do mesmo tipo; antes do primeiro payload, pôde manter
`isLoading: false`. Ao receber loading, reteve dados e indicou carregamento;
trocar tipo apagou os dados. Transporte era sintético; ocorrência visual e
duração no produto real não foram medidas.

[REA 26-10 · proposta] O relatório separa vazio, carregamento inicial, dados
anteriores em atualização, erro, acesso negado e resultado confirmado. Essa
taxonomia é proposta para reconstrução independente, sem afirmar que todas as
telas Palantir já a implementem. Identidade da consulta e frescor são
inferências de interface derivadas do probe.

[REA 26-10 · pacote público] `disabled = props.disabled || loading` bloqueia
interação do botão publicado; AnchorButton remove `href` e expõe
`aria-disabled`. Isso é contrato estático de apresentação, sem execução em
browser nessa frente. Não demonstra idempotência remota nem reconciliação de
escrita. Erro local de refresh pode coexistir com resposta remota já aceita,
conforme a evidência de Actions referenciada pelo relatório React.

[REA 26-10 · documentação] AIP Analyst recebe contexto configurável; object sets
deixam de acompanhar mudanças após iniciar chat até reset/novo chat. Actions
podem ser autônomas ou via formulário. [REA 26-10 · proposta] Foco, seleção e
contexto enviado à IA precisam ser distinguidos no desenho; uma mudança de
filtro não prova que o contexto da conversa mudou.

[REA 26-10 · pacote público / probe controlado] `AipAgentChat` 0.64.0 usa LMS e
`useChat`; não comprova runtime Agent Stack, ferramentas ou editor de agentes. O
probe percorreu submitted/streaming/ready/error; desmontar o hook não abortou o
stream naquele cenário. Stop sinaliza abort, mas transporte customizado não
cooperativo ainda entregou texto. Não generalizar ao LMS real.

[REA 26-10 · pacote público / probe controlado] Widget 3.80.0 usa ponte
`window.__PALANTIR_WIDGET_API__`, `host.update-parameters` e saídas
`widget.ready`, `widget.resize`, `widget.reload`, `widget.emit-event`. Provider
assina antes de ready e limpa listener/observer ao desmontar. O mapa tipado é
completo; mapas parciais fora do contrato podem divergir do estado agregado.
Host, origem, CSP, permissões e negociação efetiva não foram recuperados.

[REA 26-10 · imagem oficial] A Object Table preservada mostra tabela densa,
checkboxes, linha com foco e badges de urgência. Não demonstra navegação por
teclado, virtualização ou seleção entre páginas. A configuração Analyst mostra
editor central, propriedades à direita, entradas de contexto, chat vazio,
seletor de modelo e compositor. Não prova execução de agente nem estado atual de
instalação. URLs, hashes e bytes estão no manifesto.

## Estudo de 10-10-2026 e 11-10-2026: ferramenta de consulta

[Tatico · C/O/P] O estudo v1.1 separa site institucional, aplicação operacional
e campanha. C confirma declaração local; O descreve a imagem examinada; P
transforma repertório em proposta reproduzível. Não houve navegador conectado
para aferir comportamento naquela rodada.

[Tatico · O] AIPCon 11 combina marrom/creme, retrato e expressão editorial;
DevCon 6 combina preto/verde, sans e filetes; Ontology Core usa mint e camadas;
AIP Now admite brilho e volume. São observações de peças oficiais, sem regra
universal que proíba serifas ou efeitos no repertório da empresa.

[Tatico · P] Propostas autorais incluem piso de label de 12 px, alvo de toque 44
px, controles de 32 px, tabela de 36 px, sidebar de 240 px, inspector de 360 px,
até quatro séries simultâneas, coluna de leitura de 68ch e breakpoints
operacionais de 1280/960/600 px. Incluem contratos de borda/foco, estados
operacionais, microcopy em português e movimento de 120–180 ms para feedback.
São escolhas daquele estudo, sem aprovação de tokens Orison.

[Tatico · P] Composição de centro operacional em cerca de dois terços de campo
principal, formatos 16:9/1:1/4:5, margem de transmissão de 5% e esquema de live
também são autorais. As réplicas da overview implementam escolhas de composição,
inclusive transição de tema; não são componentes proprietários recuperados.

[Tatico · ferramenta autoral] Abrir
`~/Orison/Tatico/palantir-overview/index.html` no navegador funciona offline.
Alternativa documentada, sem instalar dependências:

```sh
rtk proxy npm --prefix /home/nobelhenrique/Orison/Tatico/palantir-overview run dev
```

[Tatico · ferramenta autoral] O endereço local é `http://127.0.0.1:4173/`. A
ferramenta exporta `palantir-tokens.css` e `palantir-tokens.tokens.json` (DTCG),
com procedência. Usa fallbacks Arial/Helvetica, réplicas autorais e seis
ocorrências fictícias; atribuições só existem na memória da página. QA histórico
verifica essa página, sem demonstrar fidelidade do produto Palantir.

## Estudo de frontend de 13-10-2026

[estudo 13-10 · documentação / pacote público] O recorte descreve Workshop
configurável, Slate com HTML/CSS/JS e aplicações OSDK React. Lista componentes
de tabela, seleção, formulários, chat e protocolo de widgets. A correspondência
entre catálogo React e Workshop é inferência, sem extração da UI proprietária.
Recuperação detalhada: 38 achados UI, 47 achados
host/PACK e inventário.

[reconstrução autoral 13-10] As 35 páginas, telas interpoladas, dados fictícios
e transições de 120–340 ms pertencem ao HTML do estudo. [REA 26-10 · método] A
rodada posterior preservou artefatos e probes, corrigiu o grid e distinguiu chat
visual de runtime de agente; os ledgers históricos não conservaram todo
corpus/Evidence. Sucesso de inventário não fecha cobertura semântica, que
permanece `unknown` nos recortes REA.

## Direitos e identidade dos artefatos

[Tatico · C / estudo 13-10 · licenças declaradas] Blueprint e seus ícones são
Apache-2.0 nas versões referidas. Isso não estende a licença a toda imagem,
fonte, nome ou biblioteca do ecossistema; o estudo registra licença específica
para `@osdk/workshop-iframe-custom-widget`.

[Tatico · referência, sem autorização de redistribuição] Alliance é fonte
proprietária citada no estudo; símbolo, wordmark e imagens oficiais são ativos
de referência Palantir. A overview usa fallbacks e não redistribui Alliance.
Esta referência não transfere binários nem concede direitos de reutilização.
[REA 26-10 · integridade] Hash confirma identidade dos bytes preservados, não
licença de uso nem autenticidade de uma operação empresarial mostrada.

## Arquivos citados

- DR-09 bruta: `~/Palantir/fontes/drs/dr-09.md`
- Gate DR-09: `~/Palantir/conversao/dr-09.md`
- KIT-09: `~/Palantir/fontes/kits/dr-09.md`
- REA de frontend (README): `~/Palantir/pesquisas/frontend-rea-2026-10-26/README.md`
- relatório de design do REA: `~/Palantir/pesquisas/frontend-rea-2026-10-26/design/relatorio.md`
- tokens verificados: `~/Palantir/pesquisas/frontend-rea-2026-10-26/design/tokens-verificados.json`
- manifesto de imagens: `~/Palantir/pesquisas/frontend-rea-2026-10-26/design/imagens/manifesto.json`
- relatório React: `~/Palantir/pesquisas/frontend-rea-2026-10-26/react/relatorio.md`
- relatório de widgets: `~/Palantir/pesquisas/frontend-rea-2026-10-26/widgets/relatorio.md`
- contratos documentais: `~/Palantir/pesquisas/frontend-rea-2026-10-26/fontes-publicas.md`
- estudo de frontend de 13-10: `~/Palantir/pesquisas/frontend-palantir-2026-10-13.md`
- anexos do estudo de 13-10: `~/Palantir/pesquisas/frontend-anexos/README.md`
- referência Tatico (design-palantir.md): `~/Orison/Tatico/design-palantir.md`
- README da overview: `~/Orison/Tatico/palantir-overview/README.md`
- PRODUCT.md da overview: `~/Orison/Tatico/palantir-overview/PRODUCT.md`
- DESIGN.md da overview: `~/Orison/Tatico/palantir-overview/DESIGN.md`
- tokens.js da overview: `~/Orison/Tatico/palantir-overview/tokens.js`
- inventário de UI: `~/Palantir/pesquisas/frontend-anexos/ui-inventario.md`
- ledger de UI: `~/Palantir/pesquisas/frontend-anexos/ui-ledger.md`
- ledger host↔widget: `~/Palantir/pesquisas/frontend-anexos/host-ledger.md`
