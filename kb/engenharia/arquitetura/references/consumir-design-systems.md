# Consumir Design Systems no código

> **Propósito**: integrar sistemas visuais por superfície sem duplicar tokens,
> normas ou paletas e sem atribuir authority operacional à aparência.
>
> **Confiança**: 0.90
>
> **Fonte**: `~/Orison/Tatico/marketplace-design/catalog.json` e `README.md`,
> `AGENTS.md`, `package.json` e `src/load-units.js` dos sistemas `orison` e
> `cursor`; `sistemas/orison/docs/fusao-palantir.md` (F17, 27 e 28-11-2026);
> `sistemas/cursor/docs/rodadas.md` (R01 e R02); `~/dotfiles/docs/theme.md`; contrato
> `AGENTS.md` do hub e `~/Orison/Tatico/marketplace-design/scripts/marketplace.py` (28-11-2026).
>
> **Validado em**: 28-11-2026

## Fronteira da referência

Aplicação técnica solicitada pelo Nobel em 28-11-2026, separada da fonte DR-02
deste domínio. Não altera os gates constitucionais nem promove a vitrine a
produto de cliente. Papel: Tooling/Deployment; escopo: Shared Orison Mechanism;
lifecycle: Orison Shared Lifecycle. O consumidor é mantido no repositório da
superfície; o DS conserva tokens e norma; o cliente conserva meaning e
authority.

## Resolver pelo catálogo

`~/Orison/Tatico/marketplace-design/catalog.json` resolve id, versão, raiz,
`design_md`, `tokens_css`, `motion_css`, `tokens_dtcg` e `elpis_ref`. Caminhos
são relativos ao diretório do catálogo. Os sistemas, inclusive `orison`, ficam
em `sistemas/{id}/`. Não fixar caminho por marca quando o catálogo já o descreve.

Escolher sistema pela superfície e registrar id, versão e eventual acento no
consumidor. Sem decisão específica, usar `canonical_default`: hoje `orison`
4.9.0, institucional, produto, marca, proposta, deck e mock. `cursor` 1.1.0
serve terminal, CLI, agentes, editor e docs; seu catálogo também admite produto
operacional, sem substituir o padrão institucional. Uma superfície técnica pode
usar os padrões F17 no Orison sem passar ao cursor.

A norma para revisão local fica em
`kb/comercial/design/references/systems/{id}.md`; o alias `design-system.md` é
do padrão Orison. `sincronizar-design-system.py --sistema <id>` compara a cópia
antes de citar regras. Divergência exige corrigir a origem e sincronizar, sem
editar o espelho à mão.

## Marketplace: norma, prateleira e instância

`catalog.json` declara `marketplace` e `systems`. A tela estática `index.html`
lê a API e exige servidor (`marketplace abrir`). `api/indice.json` é o índice
compacto; `api/produtos/<id>.json` contém a especificação do produto, incluindo
campos, arquivos, dependências, tasks da Elpis, origem e instruções. O CLI é
`~/Orison/Tatico/marketplace-design/scripts/marketplace.py`, disponível como `marketplace`. Produto é pacote
reutilizável; não é o estágio Product da Orison nem prova productization.

Antes de desenhar outra peça, usar `marketplace buscar <termos>` e
`marketplace mostrar <id>` ou `marketplace mostrar "Nome do produto"`. `listar`
filtra categoria, etiqueta e DS; `codigo <id> --caminho` resolve o HTML. `buscar`,
`mostrar` e `listar` têm `--json`. Departamento só entra no conteúdo ou como
etiqueta do hub, nunca como pasta, namespace ou campo departamental na Elpis. A
prateleira se organiza em `produtos/<categoria>/<id>/`.

O contrato completo está em `~/Orison/Tatico/marketplace-design/AGENTS.md`:
`produto.md` contém campos, limites, DS, versão, origem e instruções; `index.html`
compõe classes do DS e marca textos com `data-campo`; `exemplo.json` fornece
dados MOCK. Produtos da categoria `design-systems` são entradas de navegação dos DS; não
presumir que sejam peças copiáveis. Componente ou token ausente volta ao DS por
rodada, sem redesenho dentro do item.

Copiar a pasta do produto para o destino explicitamente indicado por quem conduz,
fora do marketplace (DC-GA-145), preservando a procedência e os limites. A cópia
deve resolver CSS, fontes e sprite do DS no destino: os caminhos relativos do
hub não se tornam portáveis só por copiar a pasta. Ajustar apenas referências de
recursos autorizadas; não duplicar paleta nem transformar o marketplace em
depósito de dados da conta. Montagem e revisão seguem
`tasks/comercial/design/montar-peca.md` e `testar-peca.md`; sem dado da conta,
`SEM EVIDÊNCIA`, nunca o valor sintético do exemplo como fato.

`marketplace verificar --produtos` confere produtos. Após alterá-los,
`marketplace construir` gera API e pontes; `marketplace verificar` confere
também os gerados e as conexões com a Elpis. Equivalente na raiz: 
`python3 scripts/marketplace.py ...`. Construir exige alvo autorizado. Esses
gates não validam instância, claims da conta nem aprovação do Nobel.
Método de criação: `tasks/elpis/criacao/abstrair-ativo-de-design.md`.

## Tokens e export

`src/tokens/tokens.css` é a verdade executável. Nomes semânticos iguais têm
valores nos temas claro e escuro; componentes consomem `var(--token)`. Atributos
`data-theme` delimitam o tema; cursor oferece `data-accent="blue"` e `"green"`,
com laranja padrão. Não copiar hex para o componente nem misturar famílias dos
sistemas para resolver desvio local.

`motion-tokens.css` guarda durações, curvas e keyframes; movimento reduzido
colapsa animações no CSS e no JavaScript. Famílias e pesos seguem cada norma;
fontes são auto-hospedadas com licenças OFL. O nome no logo v3, "Orison" em
Geist 500, é independente da tipografia de interface. Usar o sprite oficial; o
descritor vigente é "AI Engineering" nos usos previstos.

`npm run tokens:export` gera `tokens/{id}.tokens.json` no formato DTCG 2025.10,
deterministicamente a partir de `tokens.css`; não editar o JSON gerado à mão.
Consumidores usam exports do `package.json` do sistema (`./tokens`, `./motion`,
`./tokens.json`, `./fonts` e componentes disponíveis) e respeitam a ordem de
camadas declarada no `AGENTS.md` local. Export não concede licença para copiar
marca ou fonte proprietária da referência estudada.

## Seções e unidades

A vitrine usa HTML, CSS e JavaScript sem framework. Cada arquivo em
`src/sections/` declara `id`, `aria-labelledby`, `data-nav-group` e
`data-nav-label`; navegação e paleta saem desses atributos. Valores e contraste
exibidos vêm de `getComputedStyle`, não de números digitados na documentação.

Padrões novos são unidades: seção, `src/units/{unidade}.js` e
`src/styles/units/{unidade}.css`, carregados por glob em `src/load-units.js`
após as camadas do sistema. O módulo exporta `init(ctx)`, usa apenas suas seções
e não registra atalho global. O contexto exato vem do carregador local; não
aumentar `main.js` para cada padrão nem supor que os dois DS têm a mesma API
interna. F17 levou essa organização e os padrões técnicos ao Orison, preservando
seu design original.

## Gates por sistema e consumidor

Na raiz do DS, rodar `npm run verify`, `npm run tokens:export` e
`npm run build`. As invariantes e sua contagem pertencem ao verificador local:
contraste em ambos os temas, tipografia, consumo e declaração de tokens,
movimento reduzido, ausência de hex solto e semântica HTML/ARIA. No cursor,
conferir também todas as variantes de acento. Registrar comando, versão,
resultado e arquivo/linha de falhas; gate limpo não comprova decisão do Nobel.

Conferir a vitrine em desktop e celular, foco e teclado, movimento reduzido e
`dist/showcase.html` sem rede. Orison inclui seção Movimento com demonstrações
por papel; ambos entregam vitrine autocontida. Build não substitui verificação
com operador real nem valida baseline, adoption ou outcome.

Na Elpis, rodar
`python3 scripts/comercial/sincronizar-design-system.py --todos --copiar`,
depois `--todos` e `python3 scripts/engenharia/validar-ativos.py`. Os gates de
`tasks/comercial/design/` revisam contra o DS selecionado; estado, risco,
authority e estágio de evidência continuam transversais.

## Tema do ambiente

`~/dotfiles/theme/gerar.py` resolve `ds` no catálogo e lê `tokens.css`,
inclusive blocos de acento, para gerar paletas. `theme/temas.toml` registra
temas e as escolhas de ambiente que não são tokens. Sistema novo ganha uma
tabela com `ds` e, quando aplicável, `acento`; o gerador existente vem antes de
adaptador novo. Seguir `~/dotfiles/docs/theme.md` e as permissões daquele
repositório.

`theme --palantir` usa Orison; `--cursor` retoma a última variante (laranja na
primeira seleção); `--cursor-orange`, `--cursor-blue` e `--cursor-green`
escolhem explicitamente. `theme --gerar` regenera e reaplica o tema salvo;
`theme --conferir` acusa paleta desatualizada. Não executar troca de tema como
efeito colateral de revisão na Elpis.

A geração alimenta Kitty, prompt, editores, painéis, Obsidian, Neovim, Yazi,
Glow, delta, Fastfetch, occ, Codex e Windows Terminal pelos adaptadores do
dotfiles. Não manter segunda paleta manual na Elpis.

## Entrada de sistema novo

Método em `tasks/elpis/criacao/abstrair-design-system.md`, derivado da
seção 3 do README do catálogo: captura com evidência, destilação, rodada geral
única, implementação no molde, gates, registro no catálogo, cópia por script e
tema no dotfiles. A task exige autorização sobre cada repositório antes de
mutar; preparar o método não ativa novo sistema nem concede escrita externa.
