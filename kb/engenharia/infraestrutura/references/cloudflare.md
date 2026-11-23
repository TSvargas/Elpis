# Cloudflare — infraestrutura

> **Propósito**: orientar DNS, Tunnel, Access e R2 na conta própria.
>
> **Fonte**: decisões do Nobel de 19-11-2026 e 21-11-2026; ajuda da CLI `cf`
> 1.0.0-beta.26 e documentação oficial consultadas em 21-11-2026; leitura da
> zona e teste de e-mail do Nobel em 23-11-2026.
>
> **Confiança**: 0,85 para documentação; guarda testado em 21-11-2026 e DNS de
> orison.com.br validado em 23-11-2026.

## Identidade e limites

A CLI `cf` usa sessão local aberta pelo Nobel; não há token no cofre. O shim
remove `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_API_KEY`, `CLOUDFLARE_EMAIL` e
`CLOUDFLARE_ACCOUNT_ID`. `--profile` é reservado. O binding `cloudflare-conta`
ficou DENTRO em 21-11-2026, com o guarda testado e a leitura validada (conta
ativa, ainda sem zonas nem túneis). Em 23-11-2026, o Nobel ativou a autenticação
em dois fatores por e-mail, confirmada pela leitura da conta; os códigos de
recuperação ficam com ele no Bitwarden. O e-mail da conta fica fora de
orison.com.br, o que evita depender da zona que a própria conta gere. Ler sessão
ou valores de segredos é proibido.

Zonas, registros, túneis, conexões, aplicações Access, buckets e objetos são
leituras previstas após ativação. Criar ou alterar recursos de DNS, Tunnel,
Access e R2, incluindo upload e exclusão, exige concessão por operação. Comandos
desconhecidos também são reservados. Email Routing e Registrar ficam fora desta
capacidade. O desenho de backup R2 ainda está pendente.

A API anuncia 1.200 requisições por cinco minutos por usuário ou token de conta
e 200 por segundo por IP. A quota do usuário agrega dashboard e API; limites
específicos podem ser menores. Em 429 respeitar `Retry-After`.

## Migração do DNS de orison.com.br

Decisão 1A de 21-11-2026: operação única, reservada, com concessão do Nobel por
passo. O registro do domínio e a caixa continuam na Hostinger. Antes da mudança,
testar envio e recebimento de e-mail e registrar o resultado. Em sequência:

1. Ler os 10 registros atuais com `hostinger dns records list` e preservar os
   valores para comparação.
2. Criar a zona na Cloudflare, mediante concessão.
3. Recriar os registros com os mesmos valores, incluindo MX, SPF e DKIM,
   mediante concessão para cada passo de escrita.
4. Comparar as duas zonas e resolver diferenças antes de prosseguir.
5. Trocar os nameservers na Hostinger com
   `domains portfolio update-nameservers`, mediante concessão, e ler de volta a
   delegação.
6. Testar novamente envio e recebimento de e-mail e registrar o resultado.

Falha ou divergência interrompe a sequência; reconciliar o estado antes de
repetir qualquer escrita. A decisão de migrar não executa nem autoriza os
passos.

Executada em 21-11-2026 com três concessões do Nobel: zona criada (nameservers
amalia e marvin.ns.cloudflare.com), 11 registros importados de um arquivo BIND
gerado da zona da Hostinger, sem proxy, e comparação 11 a 11 pela API sem
diferença. A consulta direta aos servidores da Cloudflare pela porta 53 foi
recusada pela rede da estação, então a conferência ficou na API. A Hostinger
aceitou a troca e devolveu os novos nameservers; a zona ficou ativa às 18:00
(Brasília) do mesmo dia, segundo `cf zones get`. Em 23-11-2026, o Nobel testou
recebimento e resposta de e-mail no domínio, com sucesso; migração encerrada.
Volta, se precisar: nameservers helios.dns-parking.com e aster.dns-parking.com,
com nova concessão.

## DNS de envio transacional

Em 23-11-2026, o Nobel conectou `envio.orison.com.br` pelo Domain Connect. A
leitura de volta por `cf` observou 14 registros na zona. Os 11 importados
permaneceram intactos, inclusive MX e SPF da raiz na Hostinger. Os três novos
registros, sem proxy, foram criados às 19:41:54 UTC.

| Tipo  | Nome na zona              | Destino ou finalidade       |
| ----- | ------------------------- | --------------------------- |
| TXT   | `resend._domainkey.envio` | DKIM                        |
| CNAME | `send.envio`              | `send.forge.rmta.net`       |
| CNAME | `rsend.envio`             | `rsend-sae1.forge.rmta.net` |

O audit log registrou três `create` de `dns.record` pela UI, sem criação de
token, conforme a ficha da rodada `abstrair-cli-resend-261123`. O Nobel
confirmou o domínio verificado no Resend em `sa-east-1`. O gate de e-mail
reutiliza essa evidência. Nova escrita de DNS segue a concessão do binding de
infraestrutura.

## Túnel

No primeiro túnel, instalar `cloudflared` pelo
[repositório oficial](https://pkg.cloudflare.com/), com versão fixada, conforme
decisão 3A. A criação de túnel, publicação de rota e política do Access são
reservadas e exigem concessão por operação. Não presumir que a instalação ou a
configuração conceda acesso público ou autoridade.

## Fontes e lacunas

[Documentação de Tunnel](https://developers.cloudflare.com/tunnel/downloads/),
[limites da API](https://developers.cloudflare.com/fundamentals/api/reference/limits/)
e [preços R2](https://developers.cloudflare.com/r2/pricing/). Plano efetivo,
quotas específicas, acesso e custos da conta não foram verificados. Consulte
`artefatos/contracts/PLANOS_SERVICOS.yaml#cloudflare` antes de decidir consumo.
