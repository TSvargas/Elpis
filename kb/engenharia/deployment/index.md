# Deployment técnico

> **Propósito**: orientar deploy, alvo e diagnóstico de uma entrega técnica,
> independentemente do fornecedor que a executa.
>
> **Fonte**: decisão do Nobel de 08-11-2026; ajuda local Vercel 65.12.1 e
> Netlify 27.16.2; documentação oficial referenciada por adaptador. Supabase
> v2.107.0 e Management API: ficha aprovada em 01-12-2026, construção com
> transporte falso; credenciar e ativar permanecem pendentes.
>
> **Validado em**: 21-11-2026, identidade e guarda de Vercel e Netlify; deploy
> real ainda não feito.

## Navegação

- [Referência rápida](quick-reference.md): decisão e limites do primeiro uso.
- [Alvo e verificação](concepts/alvo-e-verificacao.md): identidade, efeito,
  preview, produção e reconciliação.
- [Vercel](references/vercel.md): adaptação e diferenças da CLI observada.
- [Netlify](references/netlify.md): adaptação e diferenças da CLI observada.
- [Cloudflare Pages e Workers](references/cloudflare-pages.md): sites e demos.
- [Supabase](references/supabase.md): pré-checagem de um projeto próprio por
  HTTPS direto, com binding PENDENTE.

## Fronteira funcional

Deployment aqui é entrega técnica de software: build, envio, estado remoto e
diagnóstico. O deployment operacional de `campo/implantacao` inclui atores,
adoption e outcome; um deploy READY não satisfaz esses gates institucionais. O
qualificador técnico resolve a colisão de nome sem mudar o canon de campo.

O agente `operador-deploy` consome esta KB nas três tasks de deployment.
`arquiteto-ativos` mantém o conteúdo pela camada de criação. Uma nova CLI entra
como adaptador da função que atende, não como agente ou domínio próprio.
Cloudflare Pages atende sites e demos comerciais com binding pendente. Supabase
entra somente para conferir o projeto que sustenta Postgres, Auth e Storage da
aplicação própria; não incorpora operação de banco ou gestão ampla da conta.
Trello, Apollo.io e Cal.com devem ser classificados pelo trabalho real de gestão
de projetos ou comercial; não entram aqui por serem CLIs. Esses exemplos de
direção não criam ativos nem integrações antecipadamente.

## Maturidade e carregamento

Carregar a referência rápida e somente o adaptador selecionado. Não carregar
inventários inteiros como prompt. Não há patterns operacionais validados nesta
v1: nenhuma conta nem aplicação foi operada para construir a KB.

O registro de integrações mantém os bindings pendentes. Contexto de conta,
projeto e cliente pertence ao workspace operacional, separado desta KB. Decisões
e documentação técnica permanecem no repositório responsável. Ontologia em
código segue o piloto em construção; esta KB não a substitui. Dependências: os
gates de authority em `engenharia/ontologia` e de implantação em
`campo/implantacao`.

A hospedagem Hostinger (`up`, Git e Node.js) e projetos Docker na VPS são
adaptadores de deployment quando houver produto contratado. `up` sobrescreve o
site e é reservado. O ambiente e os gates estão na
[referência de infraestrutura](../infraestrutura/references/hostinger.md).
