---
id: montar-peca
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [design]
effect: write
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Montar peça

Prepara uma instância de produto pronto com dados rastreáveis da conta, fora do
marketplace. O `arquiteto-ativos` mantém a montagem; a entrega segue para o
`revisor-design`, que aplica `testar-peca` em execução independente.

Origem: `~/Orison/Tatico/marketplace-design/AGENTS.md`, `catalog.json`, backend
`~/Orison/Tatico/marketplace-design/scripts/marketplace.py` e manifesto
`produtos/banners/banner-editorial/produto.md`, consultados em 28-11-2026; regras
de evidência da KB `design` e `tasks/comercial/design/testar-peca.md`.

## Entradas

| Entrada                                           | Origem         | Obrigatória    |
| ------------------------------------------------- | -------------- | -------------- |
| Finalidade, superfície e produto por id ou nome      | Quem conduz    | sim            |
| Destino exato da instância e concessão de escrita | Quem conduz    | sim            |
| Dados da conta, fontes e direitos de uso          | Quem conduz    | se disponíveis |
| Manifesto, HTML, exemplo e DS selecionado         | Hub e catálogo | sim            |

## Pré-condições

- Ler o `AGENTS.md` do hub, o manifesto do produto e as instruções do destino.
  Resolver produto por função antes de propor composição nova. Nome ambíguo, produto
  sem HTML montável ou finalidade incompatível volta ao Chief.
- Antes da primeira escrita, registrar destino, produto, DS/versão, arquivos e
  concessão de quem conduz em relatório fora da Elpis. Destino deve ficar fora
  do marketplace; sem destino ou direito, devolver antes de copiar. Não
  sobrescrever instância existente sem concessão específica.
- Conferir `status`: `rascunho` serve somente para preparação interna assim
  identificada, nunca como produto aprovado. Conferir `ds_versao` contra o catálogo
  e a cópia pela sincronização. Mudança de versão maior bloqueia; outra
  divergência exige revisão registrada, sem declarar igualdade.
- O briefing autoriza acesso aos dados usados. Ausências não impedem preparar
  rascunho com `SEM EVIDÊNCIA`; autorização ausente impede usar dado do cliente.
  Não enviar material de cliente a Worker restrito.

## Action Contract

- **Natureza:** escrita de engenharia local; não é Ontology Action
- **Alvo e mudança:** pasta de instância no destino indicado por quem conduz, de
  ausente a cópia preenchida; fonte do marketplace permanece preservada
- **Execution principal:** o Nobel pela sessão autorizada; a identidade do
  agente não concede acesso ao destino ou aos dados
- **Right exigido:** EXECUTE sob concessão explícita para o destino e dados
- **Risk tier:** LOW: cópia local reversível × uma instância interna; envio,
  publicação ou alteração de instância compartilhada exige outro contrato
- **Writeback externo:** não; apenas arquivos locais no destino concedido
- **Execução pelo tier:** LOW delegada com audit; concessão e alvos registrados
  antes de copiar
- **Side effects:** referências de CSS, fontes e sprite podem precisar de ajuste
  local autorizado; não altera produto, DS, catálogo nem tema do ambiente
- **Postcondition:** pasta copiada, campos dentro dos limites, recursos
  resolvidos e fontes/ausências registradas; peça pronta para revisão
- **Audit:** relatório de execução fora da Elpis com produto, DS/versão, paths,
  hashes da origem e cópia, fontes por campo e pendências de claims
- **Reconciliação:** comparar cópia inicial e origem por hashes; depois comparar
  campos e HTML por script com o manifesto, conferindo limites e apenas as
  mudanças concedidas; divergência exige leitura antes de repetir

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. **Resolver e ler.** Rodar `marketplace buscar <termos>`,
   `marketplace mostrar <id>` ou `marketplace mostrar "Nome do produto"`. Usar
   `--json` para obter `caminho`, `manifesto`, campos e limites sem transcrição
   manual; `marketplace codigo <id> --caminho` resolve o HTML. Rodar
   `marketplace verificar --produtos` e
   `python3 scripts/comercial/sincronizar-design-system.py --sistema <id-do-ds>`.
   Falha da fonte volta ao Chief; não corrigir o hub sem concessão própria.
2. **Copiar.** Copiar a pasta inteira ao destino autorizado, fora do marketplace,
   mantendo `produto.md` e `exemplo.json` como procedência MOCK. Conferir hashes
   antes de preencher. Resolver referências relativas de CSS, fontes e sprite
   pelo DS do catálogo, dentro da concessão; se não couber, devolver a
   dependência. O hub continua mostrando o exemplo, não a nova instância.
3. **Preencher.** Trocar somente textos `data-campo` previstos no manifesto, com
   os limites e regras de montagem. Cada valor factual aponta fonte da conta.
   Sem dado, escrever `SEM EVIDÊNCIA`, nunca inferir por analogia nem
   reaproveitar dado sintético como real. Se esse rótulo não couber, registrar o
   bloqueio e devolver, sem alterar o limite. Preservar composição, tokens,
   componentes e marca; registrar a correspondência campo, valor e fonte.
4. **Conferir.** Comparar por script ids de campo, limites e diferenças do HTML
   contra o manifesto. Abrir a instância no destino; conferir formato, recursos
   e rótulos, dois temas quando não fixado e celular quando for tela. Usar as
   perguntas de `testar-peca` como checklist de claims: estágio, rótulo junto da
   promessa, fonte, baseline quando aplicável, autorização e limites no
   artefato. Exemplo ou número sintético permanece MOCK rotulado. Esta
   conferência prepara o gate; não emite seu próprio aceite.
5. **Devolver.** Entregar paths e evidências ao Chief para o `revisor-design`
   aplicar `tasks/comercial/design/testar-peca.md`. A task termina com a
   instância preparada e pendências explícitas; não aguarda o revisor, não
   delega e não publica. Em falha, ler a cópia antes de nova tentativa.

Não há montador de instância no CLI atual: `marketplace construir` gera a API
e as pontes do marketplace; a tela estática lê a API. Automatizar o preenchimento só após o segundo uso igual feito à
mão, conforme o contrato do hub; não criar script nesta execução.

## Critérios de aceite

- [ ] Produto e DS/versão resolvidos por mecanismo; manifesto e cópia conferidos.
- [ ] Instância no destino concedido, fora do marketplace, sem sobrescrita
      indevida.
- [ ] Só campos e referências técnicas autorizados mudaram; limites respeitados.
- [ ] Cada valor tem fonte ou `SEM EVIDÊNCIA`; MOCK não se apresenta como fato.
- [ ] Recursos e superfície conferidos; checklist de claims entregue sem aceite
      próprio.
- [ ] `revisor-design` recebe a instância para o gate independente
      `testar-peca`.

## Saída

Pasta da instância e relatório fora da Elpis: produto e origem, DS/versão, destino,
arquivos alterados, hashes, campo/valor/fonte, comparação com limites, revisão
visual realizada ou pendente e checklist de claims. Aceite, publicação e uso
externo continuam com quem detém a authority.

## Falhas conhecidas

| Falha                           | Resposta                                               |
| ------------------------------- | ------------------------------------------------------ |
| Nome ambíguo ou produto inadequado | Resolver por id ou devolver ao Chief                   |
| Cópia perdeu CSS ou sprite      | Resolver caminhos no destino autorizado                |
| Fonte da conta ausente          | `SEM EVIDÊNCIA`; nunca analogia                        |
| Alteração exige componente novo | Propor rodada no DS                                    |
| Gate do hub falha               | Devolver causa e paths; não reconstruir fora do escopo |
