# Outbound — referência rápida

> **Atualizado**: 20-11-2026.
>
> **Fonte**: decisão 1A do Nobel, [adaptador Apollo](references/apollo.md) e
> [superfície e limites do LinkedIn](references/linkedin-superficie-e-limites.md).
> Decisões de 20-11-2026 em [Receita CNPJ](references/receita-cnpj.md) e
> [Google Places](references/google-maps.md).

## Inteligência por conta

Use a base CNPJ para descobrir e qualificar empresas antes de consultar Apollo.
Só consulte sócios por CNPJ da shortlist, com finalidade registrada. Para
conferir localização, use Places IDs Only após a ativação e use perfis maiores
dentro do teto por SKU. Encaminhe só o `place_id` confirmado para eventual
escrita de atributos Google pelo operador-crm. Use Apollo para lacunas de
pessoas e vínculo com a conta.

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
