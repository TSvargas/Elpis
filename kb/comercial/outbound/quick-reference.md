# Outbound — referência rápida

> **Atualizado**: 23-11-2026.
>
> **Fonte**: decisão 1A do Nobel, [adaptador Apollo](references/apollo.md) e
> [superfície e limites do LinkedIn](references/linkedin-superficie-e-limites.md).
> Decisões de 20 e 23-11-2026 em [Receita CNPJ](references/receita-cnpj.md),
> [Overture](references/overture-maps.md), [Apify](references/apify-locais.md) e
> [sites corporativos](references/sites-empresas.md).

## Inteligência por conta

Use a task
[`montar-shortlist-outbound`](../../../tasks/comercial/outbound/montar-shortlist-outbound.md).
`prospeccao.py montar` busca na Receita (com filtros opcionais `--simples`,
`--capital-min`, `--incluir-cnae-secundario`, `--somente-matriz` e
`--natureza-juridica`), aplica oposição, casa por CNPJ na Overture e complementa
com Apify quando houver orçamento positivo e binding ativo. Use Apify onde nota,
avaliações ou cobertura do Google fizerem diferença. O adaptador limita a
US$ 0,50 por execução e US$ 4,50 por mês no livro-razão.

O mecanismo lê os sites públicos, preserva só e-mail institucional e ordena as
contas por presença de site, e-mail e telefone, depois por porte, nota Google e
capital social decrescentes e CNPJ crescente. Consulta o quadro só dos
selecionados. Registra CNPJ, finalidade, fonte e data antes da consulta. Sócios
ficam na shortlist privada. O resumo inclui ID, contagens, gasto e truncamentos.

`prospeccao.py registrar ID` reaplica oposição, usa o upsert tipado de Contas
por CNPJ e verifica o recibo. O CRM recebe nome, CNPJ, site confirmado pela
leitura, telefone comercial e `place_id` quando houver. Use Apollo para lacunas
de decisores e vínculo com a conta.

Para ligação, a shortlist traz `telefones_contato[]` com a origem de cada
número, nesta ordem: Receita confirmada por outra fonte, público (Overture ou
site), Receita, Google e Receita compartilhada (provável contador). O CRM recebe
o primeiro número de qualquer grupo menos o compartilhado. O do Google, vindo do
Apify, entra por decisão do Nobel em 21-11-2026. Telefone em oposição não entra;
número próprio da empresa em oposição suprime a conta.

Cold calling é manual, cerca de 50 ligações por dia, sem discador (decisão do
Nobel em 21-11-2026). `montar` grava `<id>-ligacoes.md` ao lado da shortlist:
números ligáveis e quem pedir, do quadro da Receita. O compartilhado só aparece,
com a contagem de empresas, em conta sem outro número. Primeiro vêm
sócio-administrador, administrador, titular e diretoria; menor e incapaz ficam
fora. A lista tem o mesmo acesso restrito da shortlist e não vai a CRM nem
planilha. Conta já listada em shortlist anterior fica de fora, e a busca avança
no recorte; `--repetir` desliga o filtro. Pedido de não contato:
`prospeccao.py opor --telefone N` (ou `--cnpj`, `--dominio`), depois
`prospeccao.py ligacoes ID` para regerar a lista.

## Sequência mínima

1. Validar binding e elegibilidade: plano, identidade, ceiling, saldo e reset.
2. Definir ICP, sinais de prioridade, exclusões, teto de páginas e workspace.
3. Buscar pessoas com filtros de empresa quando o endpoint estiver habilitado.
4. Deduplicar localmente por id e identificadores confiáveis; qualificar.
5. Operar aquecimento relacional humano no LinkedIn PWA para o shortlist com
   sinal ativo (comentário técnico substancial; zero bot ou scraping `li_at`).
6. Reservar créditos para o shortlist. Sem teto conhecido, não enriquecer lote.
7. Enriquecer apenas o necessário (`--linkedin <url>`); comparar crédito e
   resultado por chamada e redigir abordagem curta (40–60 palavras) para envio
   humano.

## Limites

- Free primeiro, por decisão do Nobel. Não promover upgrade por conveniência.
- `0 créditos` não significa endpoint habilitado nem chamadas ilimitadas.
- Não solicitar celular, email pessoal ou waterfall por default.
- Não repetir enriquecimento só porque a resposta anterior não chegou ao agente.
- 403 interrompe; 429 respeita servidor; timeout exige reconciliação.
- Nenhum envio de email, inclusão em sequence ou ativação nesta capacidade.
- Proibido usar CLIs/MCPs não oficiais do LinkedIn baseados em cookie `li_at`,
  Voyager API, automação CDP/Playwright ou nuvem de terceiros (Seção 8.2).
- Conexões, comentários de aquecimento e DMs no LinkedIn são ações humanas do
  Founder no Desktop PWA; o agente apenas pesquisa, filtra e redige rascunhos.
- Sem login: Nobel autentica; nunca ler token ou credential store.
- `usage credits` pode ser consumo histórico, não saldo disponível. Sem campo
  inequívoco de saldo/ciclo, solicitar evidência sanitizada ao responsável.

## Consulta

Planos: `artefatos/contracts/PLANOS_SERVICOS.yaml`. Cálculo:
`/task:avaliar-plano-servico`. Tasks: `/task:validar-conexao-outbound`,
`/task:pesquisar-prospects-outbound`, `/task:enriquecer-prospects-outbound`.
