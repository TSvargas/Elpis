# Hostinger — referência do adaptador

> **Propósito**: delimitar a CLI e as evidências para infraestrutura própria.
>
> **Confiança**: 0.9; guarda testado e leitura validada em 21-11-2026.
>
> **Fonte**: Hostinger CLI 5.3.0, ajuda capturada e decisões do Nobel em
> 21-11-2026; [CLI oficial](https://github.com/hostinger/api-cli) e
> [API oficial](https://docs.hostinger.com/api-reference/overview).

## Sessão e superfície

A CLI 5.3.0 foi instalada pelo instalador oficial; a sessão OAuth local foi
aberta pelo Nobel. Token de API por `HOSTINGER_API_TOKEN` ou configuração
precede OAuth. Não ler sessão, environment ou valores de credenciais. O binding
`hostinger-conta` ficou DENTRO em 21-11-2026, com o guarda de três palavras
testado; confira o ceiling antes de operar.

O recorte tem 307 folhas: hosting 85, vps 67, domains 42, wordpress 40, mail 38,
billing 9, dns 8, sessão/configuração 14 e deploy 4. Classificação: 118 leitura,
12 escrita e 177 reservado. Leitura inclui listas, detalhes, métricas, catálogos
e validação DNS que não exponham credenciais. O guarda é a barreira efetiva,
após teste; uma classificação documental não o substitui.

## Escritas e reservas

As 12 escritas sem concessão por uso são `link`, `unlink`,
`vps virtual-machines start`, `vps docker start`, `hosting cache clear-website`,
`hosting cache toggle-cacheless`, `hosting cache toggle-website`,
`hosting cdn purge-cache`, `hosting nodejs build-settings-from-archive`,
`wordpress litespeed-cache purge-lite-speed`, `domains portfolio enable-lock` e
`domains portfolio enable-privacy-protection`. `link` e `unlink` gravam
configuração local; `--global` altera a configuração padrão.

Reservados: compra, renovação e pagamento; parar, reiniciar, recriar, restaurar
e apagar; alteração de DNS, nameservers, encaminhamento e WHOIS; EPP, senhas,
JWT, links de login e variáveis de ambiente; chaves SSH, firewall e acesso
remoto a banco; `up`, `preview`, deploy por Git ou build; escrita de e-mail,
login, logout e `config`. Compra é do Nobel. Comandos que retornam credenciais
ou dados sensíveis incluem código EPP, JWT e links de login WordPress,
phpMyAdmin, URL de upload, variáveis Node.js, conteúdo de arquivo, token Mail
API e `config get` ou `list`; não coletar essas saídas.

Nunca usar `--dry-run`, `--verbose` ou `--config`: o mascaramento não foi
comprovado. Não ler sessão. Há 62 comandos que pedem confirmação, e sem terminal
exigem `--yes`. Entre as escritas sem concessão, só a limpeza de cache e a de
CDN aceitam `--yes`; nos demais casos a operação já é reservada. `up`
sobrescreve o site e pode criar site no plano; importação WordPress substitui
banco. `preview` expõe URL pública sem controle de acesso, por uma hora a sete
dias, 24 horas por padrão, via TCP 7844. Ambos são reservados.

API: 90 requisições por minuto por usuário; em 429 observar `Retry-After`.
Compra responde 202: consultar conclusão, nunca repetir. Para DNS, validar,
listar snapshot, aplicar com concessão e conferir leitura de volta.

## Lacunas e fontes

Leitura de 21-11-2026: nenhuma VPS nem hospedagem; orison.com.br usa os
nameservers de DNS da Hostinger, com 10 registros (MX da Hostinger, um A, seis
CNAME e dois TXT); o .com.br não aceita trava e está sem proteção de
privacidade, então as duas escritas de domínio não se aplicam a ele. A renovação
está liberada, com carência até 28-02-2028; a API não devolve o preço. A
disponibilidade de domínio tem quota separada não publicada. Desde 21-11-2026 o
DNS está na Cloudflare e a Hostinger mantém registro e e-mail. Domínio e e-mail
vencem em 16-11-2027, sem renovação automática.

Em 23-11-2026, a ficha da rodada Resend atribuiu leitura e organização à Mail
API pelo binding `hostinger-mail-orison`. O entitlement efetivo no Starter
permanece pendente.

O envio comercial individual aprovado usa a caixa e é executado pelo Nobel.

Resend não lê a caixa. Seu recorte é envio transacional por sistemas e consulta
de estado.
[Hostinger Mail API](../../../comercial/crm/references/hostinger-mail.md).

[Documentação de VPS](https://www.hostinger.com/br/hospedagem-vps),
[e-mail](https://www.hostinger.com/br/email-profissional) e
[SDKs de e-mail](https://docs.hostinger.com/api-reference/email-sdks).
