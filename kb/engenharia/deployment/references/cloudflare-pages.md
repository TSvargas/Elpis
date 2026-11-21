# Cloudflare Pages e Workers

> **Propósito**: orientar build e deployment pelo adaptador Cloudflare.
>
> **Fonte**: decisões do Nobel de 21-11-2026; ajuda `cf` 1.0.0-beta.26 e
> documentação oficial consultadas em 21-11-2026.
>
> **Confiança**: 0,85 para documentação; conexão e deploy não validados.

Pages atende sites e demos comerciais pela decisão 2A. Vercel e Netlify atendem
preview, respeitados seus planos; o Hobby da Vercel veda uso comercial,
inclusive preview. Pages e Workers são adaptadores de deployment técnico, não
prova de adoção ou resultado do cliente.

Pela decisão 4A, `init`, `build` e `dev` locais são livres. Build executa código
do projeto: conferir scripts e entradas antes de rodar. Criação de projeto e
deploy exigem concessão do Nobel por operação. `--dry-run` de deploy também é
reservado: ainda executa build e provisiona. Não tratar preview como privado por
padrão. Logs e variáveis podem conter segredos; não coletar saída bruta
sensível.

O binding `cloudflare-conta` ficou DENTRO em 21-11-2026, com o guarda testado;
confira o ceiling antes de operar. A CLI usa sessão local do Nobel; `--profile`
é reservado. Consultar plano e limites antes de uso: o plano efetivo da conta
ainda não foi confirmado.

Fontes:
[limites Pages](https://developers.cloudflare.com/pages/platform/limits/),
[preços Workers](https://developers.cloudflare.com/workers/platform/pricing/) e
[limites Workers](https://developers.cloudflare.com/workers/platform/limits/).
