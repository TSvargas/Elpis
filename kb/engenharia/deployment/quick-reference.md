# Deployment — referência rápida

> **Atualizado**: 01-12-2026, delta Supabase construído offline.
>
> **Fonte**: decisão do Nobel de 08-11-2026; ajuda Vercel 65.12.1 e Netlify
> 27.16.2, referências oficiais nos adaptadores deste domínio.

## Decisões

- Dono operacional: `operador-deploy`; manutenção: `arquiteto-ativos`.
- Conexão: `validar-conexao-deploy` confere identidade, alvo e ceiling.
- Preview: `publicar-preview` envia apenas conteúdo e destino autorizados.
- Diagnóstico: `diagnosticar-deployment` entrega evidência e hipótese; não faz
  rerun, rollback, correção ou promoção implícitos.
- Binding PENDENTE ou VIOLADO: não chamar a conta, inclusive em leitura.
- Vercel e Netlify: sessão local da CLI aberta pelo Nobel; sem token no cofre.
- Supabase: PAT granular `SUPABASE_ORISON_READ_PAT` por `secret-run`, somente no
  consumidor controlado após credenciar e ativar; nunca usar a sessão da CLI.
- Autenticação válida não prova projeto correto nem autoridade suficiente.
- Preview/draft é escrita externa e pode ficar público. Exige autorização.
- Não usar produção, publicação anônima ou criação de projeto como fallback.
- Build executa código do projeto. Conferir scripts e entradas antes de rodar.
- Timeout de deploy: reconciliar pelo alvo, horário e identificador antes de
  repetir; resultado desconhecido não significa que nada foi publicado.
- Saída da CLI não basta: conferir deployment remoto e critério funcional
  acordado. Preservar proteção de acesso na verificação.
- Logs podem conter segredos. Sem canal de filtragem seguro, pedir evidência já
  sanitizada; não ler o valor para depois escondê-lo.

## Diferenças de adaptador

- Supabase: `supabase-deployment` admite somente `consultar-projeto`, por
  `python3 scripts/engenharia/supabase-deployment.py consultar-projeto`. Alvo
  vem do atestado protegido; host e GET fixos, todo 3xx recusado. A saída limita
  `ref`, `organization_slug`, nome, região e status. Projeto pausado não é
  retomado. Binding PENDENTE; veja [Supabase](references/supabase.md).
- Cloudflare Pages: sites e demos comerciais; `init`, `build` e `dev` locais são
  livres. Deploy, projeto e `--dry-run` exigem concessão. Binding pendente; veja
  [Cloudflare](references/cloudflare-pages.md).

- Vercel: `deploy --environment preview` explicita destino; `inspect` oferece
  `--json`, `--wait` e timeout. `--verify` pode criar segredo de bypass: não
  usar como verificação automática nesta capacidade.
- Netlify: deploy faz build por padrão; `--no-build` só para artefato pronto.
  `--context` controla contexto de variáveis; não equivale a publicar produção.
  `--prod` e `--prod-if-unlocked` ficam fora de preview.
- Netlify inicializa configuração local até em consultas de ajuda. As tasks
  declaram `write` para não ocultar esse efeito incidental.

## Referências sob demanda

[Alvo e verificação](concepts/alvo-e-verificacao.md),
[Vercel](references/vercel.md) e [Netlify](references/netlify.md).

## Plano antes do deploy

- Hobby Vercel: somente pessoal não comercial; preview comercial também exige
  plano elegível. Não escolher upgrade sem decisão do Nobel.
- Netlify Free: confirmar modelo legado/atual e saldo; preview não cobra deploy,
  mas tráfego/compute podem consumir créditos e pausa atinge toda a equipe.
- Supabase: MANTER Free, decisão de 01-12-2026. Projeto próprio em us-east-1 e
  pausado é declaração anterior, a conferir na ativação. Pausar, retomar,
  provisionar, migrar região ou fazer upgrade exigem concessão própria.
- Catálogo: `artefatos/contracts/PLANOS_SERVICOS.yaml`; atualização e cálculo:
  `/task:avaliar-plano-servico`. Plano mudado invalida retrato anterior.

- Hostinger: hospedagem e Docker na VPS são adaptadores com produto contratado;
  `up` sobrescreve o site e é reservado. Ambiente e gates na
  [referência de infraestrutura](../infraestrutura/references/hostinger.md).
