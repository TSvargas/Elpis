# Sinais e aquecimento relacional

> **Propósito**: converter sinais públicos e interações cirúrgicas no LinkedIn
> em familiaridade pré-abordagem sem violar termos de plataforma nem expor a
> conta a bloqueio.
>
> **Confiança**: 0.80 — método operacional derivado de documentação primária de
> limites (Seção 8.2 do LinkedIn) e práticas B2B CLI First; retorno comercial na
> Orison ainda não medido.
>
> **Fonte**: pedido do Nobel em 19-11-2026; [LinkedIn User Agreement][tos]
> (Seção 8.2), [Prohibited Software][prohibited] e [adaptador Apollo][apollo].
>
> **Validado em**: 19-11-2026, documental.

## Visão geral

Prospecção B2B de ticket alto falha quando trata o LinkedIn como canal de
disparo frio automatizado. Em ambiente CLI First, o terminal executa a
descoberta determinística, o cruzamento de sinais e a síntese de contexto,
enquanto a conta pessoal do Founder preserva atuação estritamente humana para
construir familiaridade antes do convite ou mensagem direta.

## O conceito

### 1. Sinais precedem a abordagem

Listas estáticas por cargo e porte desperdiçam créditos e atenção. A priorização
do shortlist combina dados estruturados de fornecedor (`apollo`) com gatilhos
observáveis de momento:

- **Sinal estrutural da conta**: abertura de vagas técnicas ou operacionais
  (`apollo companies jobs`), mudança recente de liderança ou expansão de área.
- **Sinal comportamental no LinkedIn**: publicação técnica do decisor sobre dor
  operacional, comentário substancial em discussão do setor ou interação
  receptiva em conteúdo do Founder (`comercial/inbound`).
- **Sinal de prontidão**: convergência entre conta elegível pela Selection
  Function (`comercial/venda`) e evidência pública de problema ativo.

### 2. Janela de aquecimento relacional (Social Warming)

Antes de enviar pedido de conexão ou abordar um decisor frio do shortlist,
opera-se uma janela curta de familiaridade (7 a 21 dias, 1 a 3 toques reais):

1. **Triagem no terminal**: o agente organiza os sinais das contas prioritárias
   sem autenticar na sessão pessoal do LinkedIn.
2. **Interação pública com substância**: o Founder comenta em post técnico do
   decisor acrescentando perspectiva operacional real ou pergunta diagnóstica,
   sem oferta comercial.
3. **Abordagem ancorada em evidência**: após sinal de reciprocidade (resposta,
   visita ao perfil ou novo gatilho), o agente redige rascunho curto (40–60
   palavras) citando o problema concreto observado; o Founder revisa e envia
   manualmente no PWA Desktop.

### 3. Fronteira técnica e transição para venda

A Seção 8.2 do User Agreement do LinkedIn proíbe bots, scraping autenticado,
extração de cookie `li_at` e automação de conexões ou mensagens. Na Elpis,
nenhuma CLI não oficial ou servidor MCP baseado na API interna Voyager ou em
automação de navegador (CDP/Playwright) é autorizado sobre a conta do Founder.

Quando o prospect aceita a conexão e responde ao diagnóstico inicial, o contato
deixa de ser prospecção (`outbound`) e passa aos gates de descoberta consultiva
e economia da relação (`SUSTAIN`, `DEEPEN`, `LEARN`) em `comercial/venda`.

## Referência rápida

| Condição / Sinal observado                     | Ação operacional                                      | Executor                             |
| ---------------------------------------------- | ----------------------------------------------------- | ------------------------------------ |
| Conta no ICP sem sinal de momento              | Manter em monitoramento barato; não enriquecer lote   | Agente / CLI (`apollo`)              |
| Conta no ICP + vaga ou post de dor ativa       | Enriquecer decisor (`--linkedin`) e abrir aquecimento | Agente prepara · Founder interage    |
| Reciprocidade após comentário ou gatilho forte | Redigir nota curta (40–60 palavras) sem pitch         | Agente redige · Founder envia no PWA |
| Resposta consultiva do decisor                 | Encerrar etapa outbound e transferir para `venda`     | Founder + `revisor-comercial`        |

## Errado vs correto

**Errado:**

```text
Importar cookie li_at do navegador para uma CLI não oficial, raspar 200 perfis
e disparar convites padronizados com pitch da Orison no primeiro contato.
```

**Correto:**

```text
Filtrar contas e vagas pela CLI oficial do Apollo, selecionar 10 decisores com
sinal ativo, preparar briefing em Markdown para aquecimento humano no PWA e só
enriquecer email/dados dos candidatos que avançarem no filtro.
```

## Relacionados

- [Qualificação e orçamento](qualificacao-e-orcamento.md)
- [Prospecção combinada LinkedIn e Apollo](../patterns/prospeccao-combinada-linkedin-apollo.md)
- [LinkedIn — superfície e limites](../references/linkedin-superficie-e-limites.md)
- [Inbound — conteúdo e sinais de atração](../../inbound/concepts/conteudo-e-sinais-de-atracao.md)

[tos]: https://www.linkedin.com/legal/user-agreement
[prohibited]: https://www.linkedin.com/help/linkedin/answer/a1341387
[apollo]: ../references/apollo.md
