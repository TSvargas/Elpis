---
id: abstrair-design-system
version: v1
executor: worker
perfil: profundo
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [design, arquitetura]
effect: write
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Abstrair Design System

Materializa um sistema visual já decidido no molde do catálogo, registra sua
norma na Elpis e prepara seu consumo pelo tema do ambiente. Captura e decisão
são entradas verificáveis; ausência de aprovação devolve a unidade antes de
qualquer mutação governada, sem checkpoint humano durante a execução.

Origem: `~/Orison/Tatico/marketplace-design/README.md`, seção 3, e `catalog.json`,
consultados em 28-11-2026; rodada geral R01 do cursor (27-11-2026), sua R02 e
`~/dotfiles/docs/theme.md`. Consumo técnico em
`kb/engenharia/arquitetura/references/consumir-design-systems.md`.

## Entradas

| Entrada                                   | Origem                   | Obrigatória |
| ----------------------------------------- | ------------------------ | ----------- |
| Id, referência, superfícies e motivo      | Nobel ou Chief           | sim         |
| Captura com evidência e direitos          | repositório da pesquisa  | sim         |
| Rodada geral única e escolhas registradas | Nobel, repositório do DS | sim         |
| Escopo de escrita por repositório e gates | briefing aprovado        | sim         |
| Molde, catálogo e configuração de tema    | catálogo e dotfiles      | sim         |

## Pré-condições

- O id e a superfície estão definidos; não mudar o objetivo nem substituir o
  padrão institucional. O catálogo não contém outro sistema que resolva a
  unidade. A captura separa fatos observados, inferências e decisões propostas.
- Antes da primeira mutação, ter concessão explícita para o diretório do DS,
  `catalog.json`, destinos na Elpis e `theme/temas.toml` no dotfiles. Registrar
  alvos, arquivos e decisões em manifesto de execução fora da Elpis. A task não
  amplia o envelope do agente: se faltar direito em qualquer repositório,
  devolver ao Chief para execução autorizada, sem escrita parcial.
- Rodada geral única concluída no repositório do DS: opções comparáveis, códigos
  curtos e escolha do Nobel registrada. Se ausente, devolver proposta de rodada
  com as lacunas antes de escrever; nova execução recebe a decisão. Não aguardar
  aprovação no meio da task; troca de executor ou espera exige condução externa
  por Execution Workflow.
- Ler `AGENTS.md` dos repositórios, a norma e o verificador do molde escolhido.
  Usar executáveis e dependências já instalados; falta de ferramenta ou acesso
  devolve a unidade. Não enviar dados estratégicos nem dados de cliente a Worker
  restrito. Capturas ficam em scratch fora do versionamento.

## Action Contract

- **Natureza:** escrita de engenharia local; não é Ontology Action
- **Alvo e mudança:** diretório `marketplace-design/sistemas/{id}/`, entrada em
  `catalog.json`, cópia da norma e destilação na Elpis, entrada do tema e
  paletas geradas no dotfiles, apenas nos caminhos aprovados no briefing
- **Execution principal:** o Nobel pela sessão autorizada que executa a unidade;
  identidade do agente não concede permissão de filesystem ou publicação
- **Right exigido:** EXECUTE sob a concessão explícita para cada repositório e
  as escolhas registradas da rodada geral; envelope do agente deve comportar os
  alvos antes da execução
- **Risk tier:** MEDIUM: arquivos reversíveis pelo Git × catálogo e tema com
  vários consumidores; publicação, distribuição ou troca global de tema ficam
  fora e exigem concessão própria
- **Writeback externo:** não; somente arquivos locais aprovados, sem push,
  instalação, criação de remoto ou publicação
- **Execução pelo tier:** MEDIUM: humano aprova alvos e decisões antes da
  execução delegada; nenhuma decisão visual nova durante a materialização
- **Side effects:** paletas derivadas e índices da Elpis; geração pode reaplicar
  tema salvo, então só usar o comando de aplicação se isso estiver autorizado
- **Postcondition:** sistema no catálogo, norma e tokens coerentes, gates do DS
  passam, cópias conferidas e tema gerado a partir dos tokens
- **Audit:** manifesto de arquivos e hashes, decisões e saídas dos gates fora do
  repositório; registro de ativos na Elpis com origem, escopo e limites
- **Reconciliação:** verificador do DS, export determinístico, script de cópia
  com `--todos`, `validar-ativos.py` e `theme --conferir`; divergência
  interrompe a entrega e é devolvida com paths e códigos de saída

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. **Conferir captura e decisão.** O método de captura da seção 3 do catálogo
   usa REA e extração determinística de CSS/JS, propriedades, keyframes, SVGs e
   superfícies reais. Receber artefatos com origem, data e evidência; conferir
   que valores de sintaxe, ANSI, IDE ou tipografia sem origem foram tratados
   como decisões. Excluir logo, nome protegido e fonte proprietária do terceiro.
   Não declarar aprovação por análise automatizada.
2. **Destilar.** Mapear a decisão para tokens semânticos em dois temas,
   movimento reduzido, componentes e estados; contraste de texto ≥ 4,5:1 e
   controle/foco ≥ 3:1. Respeitar as escolhas da rodada geral, sem inventar
   valores por gosto.
3. **Implementar no molde.** Criar a anatomia do catálogo: `DESIGN.md`,
   `src/tokens/tokens.css`, `motion-tokens.css`, fontes licenciadas,
   `tokens/{id}.tokens.json`, verificador, exportador, seções vivas e unidades.
   Unidades exportam `init(ctx)` e são carregadas por `src/load-units.js`; cada
   seção declara atributos de navegação. O código vence o documento.
4. **Verificar na origem.** `npm run verify`, `npm run tokens:export` e
   `npm run build`. Conferir temas e acentos, desktop e celular, teclado,
   movimento reduzido, licenças e `dist/showcase.html` sem rede. Registrar
   resultados; a vitrine não é prova de resultado do cliente.
5. **Registrar e sincronizar.** Adicionar id, versão, raiz, superfícies,
   caminhos de tokens, norma, DTCG e `elpis_ref` no `catalog.json`, com decisão
   e status verdadeiros. Não mudar `canonical_default`. Rodar
   `python3 scripts/comercial/sincronizar-design-system.py --todos --copiar`,
   depois `--todos`; destilar por delta, registrar no índice e no registro de
   ativos. Rodar `python3 scripts/engenharia/validar-ativos.py`.
6. **Preparar tema.** Acrescentar tabela em `~/dotfiles/theme/temas.toml` com
   `ds` e `acento` quando aplicável. Usar `theme/gerar.py` conforme a
   documentação local; `theme --gerar` também reaplica o tema e só roda com esse
   efeito autorizado. Conferir paletas com `theme --conferir`. Não duplicar hex
   nem criar adaptador se o gerador existente já comporta o sistema.
7. **Ler de volta e devolver.** Comparar arquivos e hashes com o manifesto e
   capturar saídas dos gates. Em falha, ler o que foi escrito antes de repetir;
   corrigir apenas dentro do escopo. Pendência de decisão, permissão ou causa
   externa volta ao Chief. Não fazer commit, push nem aceitar a própria entrega.

## Critérios de aceite

- [ ] Captura rastreável, fatos separados de decisões e direitos documentados.
- [ ] Rodada geral única registrada e concluída antes da materialização.
- [ ] Anatomia do molde, norma, tokens e unidades coerentes; gates do DS passam.
- [ ] Catálogo registrado sem trocar o padrão institucional; espelhos iguais.
- [ ] Tema deriva dos tokens, paletas conferidas e nenhum efeito não autorizado.
- [ ] Validador da Elpis em zero erro; origem, escopo e evidência no registro.
- [ ] Chief recebe manifesto exato; aceite e publicação continuam pendentes.

## Saída

Sistema no diretório autorizado, entrada no catálogo, normas sincronizadas,
destilação e registros na Elpis, tema e paletas no dotfiles. Relatório de
execução fora do repositório com decisões, hashes, comandos, resultados,
pendências e lista exata de arquivos por repositório para revisão do Chief.

## Falhas conhecidas

| Falha                                    | Resposta                               |
| ---------------------------------------- | -------------------------------------- |
| Rodada ausente ou aberta                 | Devolver proposta antes de escrever    |
| Permissão cobre só Elpis                 | Devolver alvos externos ao Chief       |
| Fonte não prova valor de ANSI ou sintaxe | Exigir decisão explícita               |
| Hex copiado no consumidor                | Voltar aos tokens e à geração          |
| Verify passa, operador não testado       | Registrar limite; não afirmar adoption |
