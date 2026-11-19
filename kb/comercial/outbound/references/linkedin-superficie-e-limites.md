# LinkedIn — superfície Desktop, CLI e limites operacionais

> **Propósito**: documentar a configuração Desktop recomendada para a estação
> Linux da Orison, a fronteira técnica entre a API oficial do LinkedIn e CLIs
> não oficiais, e as restrições de segurança e termos de uso.
>
> **Confiança**: 0.85 — validado contra documentação oficial Microsoft Learn,
> Termos de Uso do LinkedIn e inspeção local do sistema Ubuntu 26.04.1 LTS.
>
> **Fonte**: pesquisa técnica de 19-11-2026; [Microsoft Learn — Posts
> API][posts], [Share on LinkedIn][share], [Rate Limits][rates], [LinkedIn User
> Agreement][tos] (Seção 8.2) e [Prohibited Software][prohibited].
>
> **Validado em**: 19-11-2026, documental e inspeção local de pacotes.

## 1. Superfície Desktop no Ubuntu 26.04 LTS (Wayland / i5-4590)

O LinkedIn não distribui aplicativo desktop nativo oficial para Linux. Na
estação principal da Orison (`Ubuntu 26.04.1 LTS`, kernel `7.0.0-43-generic`,
sessão `wayland` no GNOME, CPU `Intel Core i5-4590` 4C/4T, GPU integrada
`Intel HD Graphics 4600`, `15 GiB RAM`), a superfície visual deve rodar como
**Progressive Web App (PWA) nativo do Brave Browser**:

- **Padrão do ambiente**: segue a mesma arquitetura já instalada em
  `~/.local/share/applications/brave-*.desktop` com ícones em
  `~/.local/share/orison-dock/icons/` (como Apollo e Asaas).
- **Eficiência de hardware**: consome ~60–120 MB incrementais por compartilhar o
  processo principal do Brave e a aceleração Wayland, contra ~400–700 MB de
  empacotamentos Electron isolados.
- **Rejeição de wrappers Electron de terceiros**: o pacote Snap
  `linkedin-electron` (`1.5.3`, 117 MB, publicador não verificado,
  `license: unset`) e similares duplicam o runtime Chromium em 4 threads
  físicas, não têm auditoria de supply-chain sobre a sessão autenticada e
  alteram o fingerprint do cliente web.

## 2. Fronteira de CLIs e MCPs: o que é permitido e o que é bloqueado

Não existe CLI oficial mantida pelo LinkedIn. As ferramentas disponíveis no
ecossistema aberto dividem-se por mecanismo de autenticação e risco:

| Categoria / Ferramenta                                                    | Autenticação e transporte                                                    | Status na Orison / Elpis                 | Motivo técnico e contratual                                                                                                             |
| ------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ---------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| **Adaptador `apollo` CLI v2.1.0**                                         | OAuth oficial do Apollo (`apollo people search`, `people enrich --linkedin`) | **Autorizado (sob gates de `outbound`)** | Opera na base B2B do Apollo usando o URL do LinkedIn como chave sem tocar na sessão pessoal do LinkedIn                                 |
| **API REST Oficial (`POST /rest/posts`)**                                 | OAuth 2.0 oficial (`w_member_social`, `openid`, `profile`)                   | **Elegível para futuro wrapper local**   | Risco zero de banimento; permite publicar posts do membro sob guarda `escrita-externa` (`reservado`). Não possui binding instalado hoje |
| **CLIs de leitura pública sem sessão (`tamnd/linkedin-cli`)**             | HTTP público sem cookie `li_at` (Go)                                         | **Restrito a consulta pública avulsa**   | Não expõe credencial da conta, mas sofre bloqueio frequente por authwall/CAPTCHA em perfis fechados                                     |
| **CLIs/MCPs Voyager (`bcharleson/linkedincli`, `linkedin-api`)**          | Extração de cookies `li_at` e `JSESSIONID` do navegador                      | **Proibido (`VIOLADO`)**                 | Viola a Seção 8.2 do LinkedIn, infringe a política de segredos da Elpis (proibição de ler credential store) e aciona bloqueio de conta  |
| **CLIs de automação de browser (`sabania/linkedin-cli` via CDP)**         | Controle headless/CDP sobre sessão autenticada                               | **Proibido (`VIOLADO`)**                 | Automação comportamental proibida pelo LinkedIn; risco elevado de desafio de identidade ou suspensão                                    |
| **CLIs em nuvem de terceiros (`Linked-API/linkedin-cli`, `shapelessai`)** | Delegação da sessão a navegador remoto com IP residencial                    | **Proibido (`VIOLADO`)**                 | Entrega controle total da conta pessoal do Founder a infraestrutura externa fora do ceiling governado                                   |

## 3. Limites da API REST Oficial (`rest/posts`)

Caso o Nobel decida futuramente registrar um aplicativo da Orison no LinkedIn
Developer Portal com o produto self-serve _Share on LinkedIn_:

1. **Escopo funcional**: permite publicar texto, imagens, documentos ou artigos
   em nome do membro autenticado (`w_member_social`) no endpoint
   `https://api.linkedin.com/rest/posts` (com headers `LinkedIn-Version: AAAAmm`
   e `X-Restli-Protocol-Version: 2.0.0`).
2. **O que a API oficial não faz**: não permite busca livre de perfis de
   terceiros, leitura de feed pessoal, envio de pedidos de conexão nem leitura
   ou envio de mensagens diretas (DMs).
3. **Rate limits**: aplicados por janela de 24 horas (reset à meia-noite UTC) em
   dois contadores (`Application Limit` e `Member Limit`). Os tetos exatos só
   aparecem na aba _Analytics_ do Developer Portal após a primeira chamada no
   dia UTC. Resposta `429 Too Many Requests` interrompe imediatamente sem retry
   em loop.
4. **Governança de segredo e escrita**: o token OAuth jamais fica em arquivo
   versionado ou variável global de shell; deve residir no Bitwarden e entrar
   exclusivamente via `secret-run`, com toda chamada `POST`, `PATCH` ou `DELETE`
   classificada como `reservado` em `~/.config/orison/escrita.toml` e
   reconciliada pela leitura do URN retornado (`x-restli-id`).

[posts]:
  https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api
[share]:
  https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin
[rates]:
  https://learn.microsoft.com/en-us/linkedin/shared/api-guide/concepts/rate-limits
[tos]: https://www.linkedin.com/legal/user-agreement
[prohibited]: https://www.linkedin.com/help/linkedin/answer/a1341387
