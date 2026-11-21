# Contatos publicados em sites corporativos

> Fonte: decisão 2A do Nobel em 20-11-2026 e Robots Exclusion Protocol (RFC
> 9309).

Passe um `site` encontrado na Overture ou no Apify. Inclua o CNPJ quando
conhecido. A leitura pública consulta o `robots.txt` e visita a home e os dois
primeiros links de contato do mesmo domínio. Sob categoria do `.br`, o mesmo
rótulo conta como mesmo titular (`empresa.com.br` redireciona para
`empresa.ind.br`); fora disso, redirecionamento para outro host falha. Perfil de
rede social, vídeo ou link de mensagem não é site: vai para `redes[]` e
`sites.py` o recusa como URL. O agente HTTP usa `Orison-Elpis/1.0`, timeout de
até oito segundos por requisição, pausa entre requisições, máximo de 2 MB por
página e cache de sucesso de 60 dias, reprojetado pelas regras atuais a cada
leitura. Número 0800 ou 0300 não tem forma E.164 e fica fora de `telefones[]`.

```bash
python3 scripts/comercial/sites.py enriquecer --url https://empresa.example --cnpj 12345678000195
```

`OK` devolve `site`, `dominio`, `emails_institucionais[]`, `telefones[]`,
`whatsapp[]`, `redes[]` e `origem` (`SITE` ou `CACHE`). `SUPRIMIDO` omite todo
dado da empresa. `EM_CURSO` indica outra visita ao mesmo domínio. A extração usa
canais publicados na home ou nas páginas de contato. Perfis LinkedIn exigem
`/company/`. Links de WhatsApp preservam somente o número, sem mensagem ou
parâmetros de rastreamento. A leitura limita-se ao HTML entregue pelo site.
E-mail de decisor segue pelo Apollo.

O módulo comum aceita endereços departamentais da lista de prefixos (como
`contato@`, `comercial@`, `vendas@` e `atendimento@`), no domínio do site da
empresa. Provedores gratuitos e caixas nominais são descartados.

A lista local de oposição fica em
`$XDG_CONFIG_HOME/orison/prospeccao-optout.json`, ou em
`~/.config/orison/prospeccao-optout.json` por padrão. Aceita as chaves
`dominios`, `telefones` e `cnpjs`, cada uma com uma lista. Domínios incluem os
subdomínios. Telefones usam forma internacional na comparação. CNPJ suprime os
fluxos em que o identificador está disponível, incluindo `lugares.py casar` e
`sites.py enriquecer --cnpj`. Ao registrar oposição também para descoberta sem
CNPJ, inclua o domínio ou o telefone conhecido. Um arquivo inválido interrompe
as consultas. Para registrar um pedido de não contato, use
`prospeccao.py opor --cnpj X`, `--telefone N` ou `--dominio D`: o comando
normaliza o valor, confere o arquivo atual e grava de forma atômica, com
permissão 0600.

Fonte técnica: [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html).
