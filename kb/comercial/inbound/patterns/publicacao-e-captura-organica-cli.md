# Publicação e captura orgânica no LinkedIn em CLI First

> **Propósito**: estruturar a rotina de destilação de rascunhos técnicos no
> terminal, publicação sob gate humano e roteamento de sinais de engajamento
> para qualificação comercial.
>
> **Confiança**: 0.80 — receita fundamentada na arquitetura CLI First da Orison,
> nos limites da API oficial do LinkedIn e nos gates de `inbound` e `outbound`;
> resultado comercial ainda não medido.
>
> **Fonte**: pedido do Nobel em 19-11-2026; [Posts API oficial][posts] e
> [superfície e limites do LinkedIn][linkedin].
>
> **Validado em**: 19-11-2026, documental.

## Quando usar

- Transformação de aprendizados de engenharia, decisões técnicas ou notas do
  Founder em publicações de autoridade no LinkedIn.
- Triagem pós-publicação de comentários, visitas ao perfil e conexões recebidas
  para identificar decisores dentro do ICP.
- Passagem estruturada de um engajamento orgânico (`inbound`) para pesquisa e
  enriquecimento seletivo (`comercial/outbound`) ou compromisso
  (`comercial/agendamento`).

## Implementação

### Passo 1 — Captura e destilação em Markdown no terminal (`read`)

A partir de notas brutas, transcrição curta do Founder (15–30 minutos) ou
aprendizado técnico validado, o agente gera um arquivo de rascunho no workspace
operacional contendo:

1. **Tese e problema operacional**: qual gargalo real de engenharia ou operação
   a peça aborda.
2. **Estágio de evidência (`comercial/design`)**: declaração explícita se o
   conteúdo descreve experimento local, arquitetura em validação ou caso
   confirmado.
3. **Corpo da publicação**: texto direto, sem jargão inflado, estruturado em
   problema → mecanismo/decisão → limite observado → pergunta aberta para
   operadores.

### Passo 2 — Checklist de barreira antes da publicação

Antes de submeter o rascunho ao Founder, conferir obrigatoriamente:

- [ ] Nenhum segredo, nome de variável interna sensível, token ou path privado.
- [ ] Nenhum dado confidencial de cliente nem exposição do corpus estratégico.
- [ ] Nenhuma promessa de resultado sem a respectiva condição de contorno.
- [ ] Separação clara entre preparação do rascunho e autorização de publicação.

### Passo 3 — Gate de publicação (`human` / `reservado`)

A publicação ocorre exclusivamente por uma das duas vias autorizadas:

- **Via padrão (Desktop PWA)**: o Founder revisa o Markdown no Neovim/Glow e
  publica manualmente na janela PWA do LinkedIn no Brave Browser.
- **Via API REST Oficial (quando houver binding OAuth `w_member_social`
  configurado)**: execução de chamada `POST https://api.linkedin.com/rest/posts`
  com token injetado via `secret-run`, precedida de concessão unitária em
  `escrita-externa` (`reservado`) e seguida de leitura de volta do cabeçalho
  `x-restli-id` (URN da publicação) para reconciliação.

### Passo 4 — Triagem de sinais 24h–72h após a publicação

O Founder registra ou exporta para o workspace operacional apenas as interações
de **média e alta intenção** (comentários técnicos substanciais, perguntas
diretas, DMs ou conexões de perfis com cargo decisor):

1. **Verificação de ICP e deduplicação**: cruzar empresa e cargo com os
   critérios de `comercial/outbound` (`apollo people search`).
2. **Enriquecimento seletivo (se aprovado no orçamento)**:
   ```sh
   apollo people enrich --linkedin "https://www.linkedin.com/in/<slug>"
   ```
3. **Resposta contextualizada pelo Founder**: responder ao comentário ou DM com
   uma pergunta diagnóstica ligada ao ponto técnico levantado pelo prospect, sem
   enviar pitch comercial automático.
4. **Encaminhamento**: se o decisor solicitar conversa, consultar
   disponibilidade em `comercial/agendamento`; se entrar em cadência de
   relacionamento, acompanhar pelo dossiê de `comercial/outbound` até os gates
   de `comercial/venda`.

## Configuração / Parâmetros

| Parâmetro                | Padrão             | Descrição                                                                      |
| ------------------------ | ------------------ | ------------------------------------------------------------------------------ |
| `cadencia_publicacao`    | `2–4 posts/semana` | Frequência sustentável para manter autoridade técnica sem diluir densidade     |
| `janela_triagem_sinais`  | `24h e 72h`        | Momentos de revisão humana de comentários e DMs após cada publicação           |
| `filtro_intencao_minimo` | `Média ou Alta`    | Curtidas isoladas e comentários genéricos são descartados da triagem comercial |

## Exemplo de uso

1. O Founder conclui uma melhoria determinística de reconciliação de escrita
   externa e solicita ao agente um rascunho técnico sobre por que respostas de
   API exigem leitura de volta (_readback_) antes de retry.
2. O agente redige o post em Markdown respeitando a barreira de dados e o
   estágio de evidência; o Founder revisa e publica no Brave PWA.
3. Um Head de Engenharia de uma empresa B2B comenta relatando falhas de
   duplicidade em integrações financeiras.
4. O perfil (`--linkedin <url>`) é qualificado via `apollo` CLI em
   `comercial/outbound` e o Founder responde com uma pergunta técnica sobre o
   volume e o mecanismo de idempotência atual da conta.

## Ver também

- [Conteúdo e sinais de atração orgânica](../concepts/conteudo-e-sinais-de-atracao.md)
- [Evidência e economia de aquisição](../concepts/evidencia-e-economia.md)
- [Prospecção combinada LinkedIn e Apollo](../../outbound/patterns/prospeccao-combinada-linkedin-apollo.md)

[posts]:
  https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api
[linkedin]: ../../outbound/references/linkedin-superficie-e-limites.md
