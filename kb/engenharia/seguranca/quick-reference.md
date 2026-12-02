# Segurança — referência rápida

> **Fonte**: decisão do Nobel de 20-11-2026, contrato de integrações da Elpis e
> `~/dotfiles/docs/services.md`.

- Peça a variável pelo nome via `secret-run` e use um comando consumidor
  definido no binding.
- Confirme a titularidade e o alcance de cada conta de máquina contra a
  delegação. Havendo teto PENDENTE ou VIOLADO, suspenda o uso do binding.
- O guarda classifica chamadas de CLI via PATH. O grant do projeto limita os
  dados que a credencial pode alcançar.
- Para ativar, junte evidência de escopo, resultado do guarda e leitura
  autenticada no alvo do consumidor. O recibo contém metadados sanitizados.
- Para transporte e efeitos da primeira integração, consulte o
  [adaptador Bitwarden](references/bitwarden.md).

## Testes de aplicações

Fonte: ficha TestSprite aprovada pelo Nobel em 01-12-2026, recorte 0.16.0.
TestSprite é rota primária; Playwright ou equivalente local fica como rota
secundária planejada em rodada própria, ainda não construída.

- V1: `identificar-workspace` (reservada por concessão), `listar-projetos` e
  `listar-testes` pelo mecanismo `scripts/engenharia/testes-aplicacoes.py`.
- Somente metadados de workspace próprio e projeto atestado sintético.
  `testsprite-orison` começa com ceiling PENDENTE e validated nulo; chave, host,
  projeto, guarda e leituras reais entram em credenciar e ativar.
- Três GETs de host e caminhos fechados; projeção só de IDs e escopos. Todo 3xx
  é recusado sem salto. 401, 403, 404 e 429 devolvem pendência tipada; preservar
  `Retry-After`, sem retry automático nem troca de transporte.
- `OK` técnico não ativa binding. Identidade sem vínculo observável, projeto
  ausente ou lista de testes vazia ficam inconclusivos, mesmo com HTTP 200.
- Execução paga, geração, upload, túnel, CI, billing e conteúdo ficam fora.
  Aplicação de cliente exige DPA antes, contrato e delegação próprios.
- Futuro reteste de proibições exige alvo, versão do teste, resultado e
  evidência por ID; replay estrito comprovado antes de usá-lo como gate.

Consulte a [referência TestSprite](references/testsprite.md) e o
[pattern da conta própria](patterns/verificar-aplicacao-orison.md).
