---
id: abstrair-ativo-de-design
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/validar-ativos.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [design, arquitetura]
effect: write
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Abstrair ativo de design

Cria produto reutilizável no marketplace a partir de peça de DS ou padrão observado
em referência de terceiro. Entrega composição no DS com manifesto e exemplo
MOCK, em `rascunho` para decisão posterior do Nobel.

Origem: `~/Orison/Tatico/marketplace-design/AGENTS.md`, `catalog.json`,
`~/Orison/Tatico/marketplace-design/scripts/marketplace.py` e modelo `produtos/banners/banner-editorial/`,
consultados em 28-11-2026; consumo técnico em
`kb/engenharia/arquitetura/references/consumir-design-systems.md`.

## Entradas

| Entrada                                        | Origem           | Obrigatória |
| ---------------------------------------------- | ---------------- | ----------- |
| Peça de DS ou captura rastreável de terceiro   | Quem conduz      | sim         |
| Padrão, finalidade, categoria, id e DS escolhido    | Briefing         | sim         |
| Alvos de escrita e concessão sobre o hub       | Quem conduz      | sim         |
| Catálogo, modelo e componentes disponíveis     | Hub e DS         | sim         |
| Decisão do Nobel ou rodada anterior, se houver | Fonte da decisão | se houver   |

## Pré-condições

- Ler o `AGENTS.md` do hub e do DS escolhido. Buscar produto existente com
  `marketplace buscar <termos>`; se já resolver, devolver reuso em vez de
  duplicar. Não criar categoria ou tópico sem decisão de quem detém essa authority.
- Antes da primeira escrita, registrar produto, destino `produtos/<categoria>/<id>/`,
  arquivos gerados (API e pontes em `produtos/_ds/`) e concessão para o
  hub em relatório fora da Elpis. Esta task na Elpis não concede escrita no hub
  nem no DS. Sem direito, devolver os alvos ao Chief antes de mutar.
- A captura informa composição e padrão com origem e data; dados da conta,
  marca, logo, nome de produto, texto e dados do terceiro não entram no produto.
- Componentes e tokens necessários já existem no DS. Ausência devolve proposta
  de rodada por `kb/comercial/design/patterns/mudar-o-design-system.md` antes de
  escrever o produto; a implementação dessa rodada não cabe nesta task.
- Dependências já instaladas. Não instalar ferramenta nem copiar DS, marca ou
  fonte proprietária para resolver a unidade.

## Action Contract

- **Natureza:** escrita de engenharia local; não é Ontology Action
- **Alvo e mudança:** pasta autorizada do marketplace, de ausente a produto em
  `rascunho`, e regeneração da API e das pontes do marketplace
- **Execution principal:** o Nobel pela sessão autorizada, sem permissão
  derivada da identidade do agente
- **Right exigido:** EXECUTE com concessão explícita para produto e gerados do hub
- **Risk tier:** MEDIUM: arquivos reversíveis × API e pontes compartilhadas;
  não inclui mudar DS, aprovar produto ou publicar
- **Writeback externo:** não; somente filesystem local autorizado
- **Execução pelo tier:** MEDIUM: humano aprova alvos e recorte antes da
  execução delegada; status permanece `rascunho` nesta unidade
- **Side effects:** API passa a expor o rascunho à tela estática;
  `systems`, padrão institucional e tokens não mudam
- **Postcondition:** produto atende ao contrato, gates passam e API e pontes
  correspondem à fonte, sem dado de cliente ou marca de terceiro
- **Audit:** relatório fora da Elpis com origem, padrão abstraído, arquivos,
  hashes, comandos, resultados e pendência de aprovação
- **Reconciliação:** `marketplace verificar --produtos`, `marketplace construir` e
  `marketplace verificar`; ler estado após falha antes de qualquer repetição

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. **Destilar o padrão.** Identificar o que a composição resolve, seus campos
   variáveis, limites e componentes do DS escolhido. Referência de terceiro
   informa o padrão, nunca conteúdo ou alegação de capacidade. Registrar
   observação e decisão separadas, com paths da origem.
2. **Compor no DS.** Criar `produtos/<categoria>/<id>/` pelo modelo do hub. Usar
   classes e tokens existentes, `../../_ds/ds.js` com `data-ds`,
   fallback CSS em `noscript` e `item.css`,
   `body.item` (ou `item item-tela`), tamanho real e `@page`; marca pelo sprite
   oficial. Marcar textos variáveis com `data-campo`. Página múltipla usa
   `.piece` ou `.item-pagina`. Sem hex solto nem componente novo no produto.
3. **Declarar o contrato.** `produto.md` traz os campos obrigatórios do `AGENTS.md`
   do hub, incluindo id igual à pasta, `categoria`, etiquetas, `ds`, `ds_versao`
   resolvida no catálogo, `status: rascunho`, `evidencia: MOCK`, formato,
   prévia, resumo, campos com limites e origem. Corpo: Quando usar, Como montar
   e Regras. Departamento só em conteúdo/etiqueta, nunca pasta ou campo
   departamental. `exemplo.json` cobre os campos com dados sintéticos; números e
   resultados mostram MOCK na própria superfície.
4. **Verificar e construir.** Rodar `marketplace verificar --produtos`, depois
   `marketplace construir` e `marketplace verificar`. Equivalente na raiz do hub:
   `python3 scripts/marketplace.py <comando>`. O primeiro gate valida os produtos; o
   segundo gera API e pontes; o último compara também os gerados. Falha em produto
   alheio ou causa fora do escopo volta ao Chief, sem reparo amplo. Versão maior
   divergente bloqueia; divergência menor exige revisão.
5. **Conferir a superfície.** Pela tela central (`marketplace abrir`), conferir o
   produto nos dois temas quando não fixado e no celular quando for tela. Registrar
   o que foi observado; gate automatizado não substitui revisão visual nem
   aprovação do Nobel. Nenhum teste demonstra outcome da conta.
6. **Ler de volta e devolver.** Conferir paths, hashes, manifesto, campos e
   gerados. Entregar o produto em `rascunho` ao Chief; aprovação posterior é do
   Nobel, fora desta task e sem espera no meio da execução. A origem pode citar
   rodada aprovada, mas esta unidade não promove automaticamente o status.

O CLI não monta instâncias: a peça de conta usa
`tasks/comercial/design/montar-peca.md` no destino indicado por quem conduz,
fora do marketplace (DC-GA-145). Preenchimento automático só após o segundo uso
igual feito à mão, conforme o contrato do hub.

## Critérios de aceite

- [ ] Reuso conferido; fonte, padrão e componentes rastreáveis.
- [ ] Produto compõe o DS sem componente, token, marca ou conteúdo de terceiro.
- [ ] Manifesto completo, campos e exemplo coerentes; MOCK explícito.
- [ ] Gates `verificar --produtos`, `construir` e `verificar` passam.
- [ ] Revisão visual registrada com seus limites e pendências.
- [ ] Produto continua `rascunho`; Chief recebe evidências para decisão do Nobel.

## Saída

Produto no marketplace e API/pontes regeneradas, somente nos alvos autorizados.
Relatório fora da Elpis com fontes, padrão, DS/versão, hashes, arquivos e gates;
aprovação do Nobel pendente. Não cria instância de conta nem publica o hub.

## Falhas conhecidas

| Falha                          | Resposta                                         |
| ------------------------------ | ------------------------------------------------ |
| Falta componente no DS         | Devolver proposta de rodada antes de criar produto  |
| Marca ou texto de terceiro     | Remover da proposta; compor com conteúdo próprio |
| Gate acusa produto fora do escopo | Devolver causa e paths ao Chief                  |
| Build passa sem aprovação      | Manter `rascunho`                                |
| Concessão cobre somente Elpis  | Devolver alvos do hub; não escrever              |
