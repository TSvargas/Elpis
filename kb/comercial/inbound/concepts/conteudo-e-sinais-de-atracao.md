# Conteúdo e sinais de atração orgânica

> **Propósito**: governar a produção de autoridade técnica do Founder no
> LinkedIn em ambiente CLI First e classificar interações recebidas pela
> hierarquia de intenção, sem confundir engajamento com demanda qualificada.
>
> **Confiança**: 0.80 — modelo operacional alinhado aos limites da API oficial
> do LinkedIn (`rest/posts`), às regras de evidência de `comercial/design` e à
> economia de `comercial/inbound`; ainda sem série histórica medida na Orison.
>
> **Fonte**: pedido do Nobel em 19-11-2026; [Microsoft Learn — Posts
> API][posts], [Share on LinkedIn][share] e conceitos vigentes deste domínio.
>
> **Validado em**: 19-11-2026, documental.

## Visão geral

Em mercados B2B de infraestrutura e sistemas críticos, decisores confiam mais em
evidência operacional publicada pelo fundador (_founder-led authority_) do que
em anúncios genéricos ou páginas corporativas. No ambiente CLI First da Orison,
o conteúdo nasce das notas e aprendizados técnicos no terminal, passa por filtro
de confidencialidade e estágio de evidência, e funciona como radar para capturar
sinais de contas dentro do ICP.

## O conceito

### 1. Narrativa decision-first e estágio de evidência

Toda publicação técnica ou institucional derivada do trabalho da Orison segue
três invariantes:

- **Transparência operacional com barreira de dados**: expor o raciocínio de
  arquitetura, o mecanismo determinístico, o trade-off ou a falha aberta, sem
  jamais expor segredos, nomes/dados confidenciais de clientes ou corpus
  estratégico interno.
- **Voz proporcional à prova (`comercial/design`)**: distinguir claramente
  hipótese, teste sintético, piloto local e resultado validado em produção.
- **Preparação separada de publicação**: rascunho em Markdown no terminal é
  operação `read`/local; publicação no perfil do Founder é ato externo
  `reservado` (humano no Desktop PWA ou via API oficial `POST /rest/posts` com
  concessão unitária e readback do URN).

### 2. Hierarquia de sinais de engajamento (Signal Hierarchy)

Interações em publicações orgânicas não são leads prontos; classificam-se em
três faixas de intenção para decidir o próximo passo:

| Faixa de sinal                      | Exemplos observados no LinkedIn                                                                                    | Significado operacional                                 | Ação na Elpis                                                                               |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| **Baixa intenção (Vaidade)**        | Impressões, curtidas avulsas fora do ICP, comentários genéricos ("Parabéns!")                                      | Alcance algorítmico; zero evidência de dor ou orçamento | Nenhuma ação comercial; não contar como lead                                                |
| **Média intenção (Atenção no ICP)** | Comentário técnico detalhado, pergunta de arquitetura ou visita ao perfil por decisor do ICP                       | Interesse temático em conta potencialmente elegível     | Roteamento do `--linkedin <url>` para qualificação em `comercial/outbound`                  |
| **Alta intenção (Hand-Raiser)**     | Dúvida sobre implementação na própria operação, pedido de conexão de decisor do ICP, DM direta ou clique em agenda | Sinal quente de problema ativo na conta                 | Resposta diagnóstica humana do Founder + qualificação/agendamento (`comercial/agendamento`) |

### 3. Ponte Inbound → Outbound sem pitch predatório

Reagir a um comentário técnico com oferta comercial imediata destrói a
autoridade do conteúdo. O protocolo correto separa o diálogo público (sempre
técnico e consultivo) da verificação silenciosa no terminal: o URL do perfil é
verificado e enriquecido seletivamente em `comercial/outbound`, alimentando uma
aproximação contextualizada pelo Founder.

## Errado vs correto

**Errado:**

```text
Agente publica post automaticamente via cookie li_at sem revisão humana e
contabiliza 5.000 impressões e 40 curtidas como "40 leads inbound gerados".
```

**Correto:**

```text
Agente destila aprendizado técnico em Markdown no terminal com estágio de
evidência explícito; Founder revisa e publica no PWA; 2 comentários técnicos de
diretores dentro do ICP são roteados para qualificação em comercial/outbound.
```

## Relacionados

- [Efeito e reconciliação](efeito-e-reconciliacao.md)
- [Evidência e economia de aquisição](evidencia-e-economia.md)
- [Publicação e captura orgânica CLI](../patterns/publicacao-e-captura-organica-cli.md)
- [Sinais e aquecimento relacional](../../outbound/concepts/sinais-e-aquecimento-relacional.md)

[posts]:
  https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api
[share]:
  https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin
