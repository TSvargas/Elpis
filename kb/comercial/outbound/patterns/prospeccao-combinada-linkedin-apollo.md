# Prospecção combinada LinkedIn e Apollo

> **Propósito**: executar descoberta orientada a sinais, aquecimento relacional
> e enriquecimento seletivo combinando terminal (`apollo` CLI + Markdown) e
> atuação humana no LinkedIn Desktop PWA.
>
> **Confiança**: 0.80 — receita compatível com a Apollo CLI 2.1.0 e com os
> limites contratuais do LinkedIn; ainda sem rodada autenticada medida na
> Orison.
>
> **Fonte**: pedido do Nobel em 19-11-2026; [adaptador Apollo][apollo] e
> [superfície e limites do LinkedIn][linkedin].
>
> **Validado em**: 19-11-2026, documental.

## Quando usar

- Construção de shortlist semanal de contas B2B dentro do ICP da Orison.
- Qualificação e enriquecimento de decisores que interagiram com publicações
  orgânicas do Founder originadas em `comercial/inbound`.
- Preparação de abordagem personalizada após identificação de vaga técnica,
  mudança executiva ou publicação do decisor sobre problema operacional.

## Implementação

### Passo 1 — Descoberta e sinais estruturais no terminal (0 toque no LinkedIn)

Com binding `apollo-outbound` elegível e orçamento conferido, mapear contas,
vagas e candidatos sem consumir créditos de enriquecimento:

```sh
apollo companies jobs --organization-id <id_empresa>
apollo people search --title "CTO" --employees "50,500" --per-page 25 --page 1
```

Deduplicar localmente no workspace comercial por `id` e `linkedin_url`,
descartando contas fora da Selection Function antes de qualquer leitura
profunda.

### Passo 2 — Dossiê de aquecimento relacional em Markdown

Para os candidatos aprovados no filtro inicial (lote recomendado: 5 a 15
decisores por janela), o agente estrutura no workspace local uma ficha de
acompanhamento contendo:

- Identificador da conta, cargo, `linkedin_url` e hipótese de dor operacional.
- Sinal concreto capturado (vaga aberta, movimento da empresa ou tema técnico
  publicado pelo decisor).
- Sugestão de interação pública pré-abordagem (comentário técnico ou pergunta
  sobre o contexto da conta, sem menção a venda).

### Passo 3 — Execução do aquecimento no Desktop PWA (`human`)

O Founder abre os URLs do dossiê no PWA Desktop do LinkedIn (Brave `--app`) e
executa manualmente 1 a 2 interações genuínas ao longo de 7 a 14 dias:

- Comentário substancial em publicação recente do decisor (acrescentando dado,
  trade-off arquitetural ou questão operacional).
- Registro no workspace local de qualquer sinal de reciprocidade (resposta ao
  comentário, reação, visita ao perfil ou conexão espontânea).

### Passo 4 — Enriquecimento seletivo por URL do LinkedIn

Somente para os decisores priorizados que confirmarem aderência e sinal ativo,
reservar créditos dentro do teto aprovado e enriquecer pela URL do perfil:

```sh
apollo people enrich --linkedin "https://www.linkedin.com/in/<slug>"
```

Conferir o consumo antes e depois da chamada (`apollo usage credits`) e gravar o
retorno no workspace comercial autorizado, sem solicitar telefone celular, email
pessoal ou waterfall por padrão.

### Passo 5 — Briefing de abordagem e gate humano de envio

O agente redige no workspace local duas peças curtas ancoradas no sinal:

1. **Nota de conexão (até 250 caracteres)**: referência direta ao tema técnico,
   comentário trocado ou movimento operacional da conta, sem link externo.
2. **Primeira mensagem pós-conexão (40–60 palavras)**: pergunta diagnóstica
   sobre como a operação atual resolve o gargalo identificado, sem pitch
   fechado.

O Founder revisa, ajusta a voz e envia manualmente no PWA. Havendo resposta
qualificada, a oportunidade migra para o percurso de `comercial/venda`.

## Configuração / Parâmetros

| Parâmetro             | Padrão              | Descrição                                                                            |
| --------------------- | ------------------- | ------------------------------------------------------------------------------------ |
| `lote_aquecimento`    | `5–15 decisores`    | Tamanho máximo do shortlist ativo por janela semanal para preservar qualidade humana |
| `janela_warming`      | `7–14 dias`         | Intervalo de familiaridade (1 a 2 toques públicos) antes de abordagem fria           |
| `limite_nota_conexao` | `<= 250 caracteres` | Texto curto sem link nem oferta comercial                                            |
| `limite_dm_inicial`   | `40–60 palavras`    | Mensagem ancorada no sinal concreto, terminando em pergunta diagnóstica              |

## Exemplo de uso

1. Uma conta-alvo do setor logístico abre vaga para integração de sistemas e o
   diretor de operações publica no LinkedIn sobre falhas de reconciliação entre
   ERP e operação de campo.
2. O agente localiza o perfil via `apollo people search`, deduplica no workspace
   e gera o dossiê da conta.
3. O Founder comenta no post do diretor no PWA do LinkedIn destacando a
   separação entre reconciliação determinística e julgamento de exceção.
4. Após resposta do diretor no fio, o operador executa
   `apollo people enrich --linkedin <url>` sob teto autorizado e prepara a
   mensagem diagnóstica curta para envio humano.

## Ver também

- [Sinais e aquecimento relacional](../concepts/sinais-e-aquecimento-relacional.md)
- [Qualificação e orçamento de dados](../concepts/qualificacao-e-orcamento.md)
- [Publicação e captura orgânica CLI](../../inbound/patterns/publicacao-e-captura-organica-cli.md)

[apollo]: ../references/apollo.md
[linkedin]: ../references/linkedin-superficie-e-limites.md
