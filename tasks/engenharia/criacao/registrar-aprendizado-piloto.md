---
id: registrar-aprendizado-piloto
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/registrar-aprendizado-piloto.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [ciclo-de-vida, ontologia]
effect: write
integrations: []
---

# Registrar aprendizado do piloto

Acumula, no momento da descoberta, um aprendizado interno verificável do piloto
em código próprio. Preserva sua origem e seus limites para orientar a próxima
mudança da Elpis. O registro não promove um mecanismo a produto compartilhado.

## Entradas

Receba um JSON com `id`, `version`, `date`, `kind`, `scope`, `claim`,
`consequence`, `limitations`, `reviewer`, `reuse_status` e `sources`. Cada fonte
traz `path` relativo a `~/Palantir` e `sha256`. A referência inicial está em
`artefatos/piloto/aprendizados/2026-10-27-rea-fronteiras.json`.

O registro discrimina observação de pesquisa, teste sintético, observação
operacional, decisão de design e hipótese. Mesmo que a execução passe, o escopo
inicial é `internal-pilot` e o estado de reuso é `local`.

Para inferência real, separar o resultado do modelo do resultado da barreira:
formato inválido recusado pode provar contenção, mas não aprova a tarefa de IA.
Consultar `kb/engenharia/ciclo-de-vida/concepts/validacao-runtime-modelo.md`.
Identificar modelo solicitado e resolvido quando informado, versão do agente,
critérios prévios, tentativas que falharam e efeitos observados. Uso ou custo
ausente permanece desconhecido. Não registrar raciocínio interno do modelo.

## Pré-condições

O Nobel autorizou o acompanhamento do piloto e a atualização dos ativos da Elpis
na sessão de 27-10-2026. Essa autorização cobre registros internos revisados,
sem dados ou efeitos de cliente. Outra frente exige autorização que nomeie seu
escopo; a task não a inventa.

Em 29-10-2026, Nobel pediu fechar a rodada, atualizar os ativos e fazer o commit
da inserção do piloto na Elpis. Pediu também pausar o frontend até consolidar a
nova pesquisa de interfaces com o corpus anterior e o design Orison. Registrar
essa decisão não incorpora uma DR que ainda não foi recebida nem ativa um MCP.

Antes da escrita, o executor revisa o JSON, as fontes declaradas e o destino.
Fontes permitidas: relatórios Markdown em `pesquisas/` e documentos ou saídas de
QA em `piloto/docs/` e `piloto/qa/`. Nunca incluir segredo, dump de banco ou
dados de cliente. Falta de evidência mantém a afirmação como hipótese; não
preencher sucesso por analogia com SDK público.

## Action Contract

- **Natureza:** escrita de engenharia, limitada ao registro interno.
- **Alvo e mudança:** criar um JSON novo em `artefatos/piloto/aprendizados/`.
- **Execution principal:** Nobel, pela sessão que executa a task.
- **Right exigido:** EXECUTE sob a autorização do piloto, com entrada revisada.
- **Risk tier:** LOW; registro interno aditivo, alcance de um arquivo.
- **Writeback externo:** não; não chama servidor, CLI do piloto ou banco.
- **Execução pelo tier:** delegada com registro e leitura de volta.
- **Side effects:** nenhum; KB, regras, registry e runtime não mudam pelo
  script.
- **Postcondition:** registro lido de volta, fontes conferidas e ID preservado.
- **Audit:** JSON imutável, hashes e diff Git; correção usa `supersedes`.
- **Reconciliação:** o script compara fontes e conteúdo existente; conflito
  interrompe antes da escrita. Ler o registro antes de repetir a operação.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Confira a afirmação contra a evidência e seus limites. Use
   `testar-aprendizado` para aprendizado de campo, com suas entradas próprias; o
   piloto sintético não possui cliente ou meaning validado por cliente.
2. Calcule o SHA-256 das fontes revisadas e preencha o JSON. Identifique a
   decisão técnica que muda e o teste que poderá rejeitá-la. Cite a versão do
   código no relatório de QA quando a afirmação depender de execução.
3. Confira e registre com os comandos abaixo, usando o arquivo preparado.
4. Informe o ID incorporado e o encaminhamento. Mudança de ativo governado usa a
   camada `criar-*`, conforme a autorização vigente. Classificação usa
   `classificar-artifact`; promoção usa `testar-promocao`. Nenhum desses gates é
   dispensado porque o registro entrou na Elpis.

```sh
python3 scripts/engenharia/registrar-aprendizado-piloto.py --entrada ARQUIVO.json --verificar
python3 scripts/engenharia/registrar-aprendizado-piloto.py --entrada ARQUIVO.json
```

O script não procura fontes automaticamente. Confere exatamente as entradas
nomeadas, recusa traversal/symlink externo, limita tamanho e não sobrescreve
IDs. A mesma entrada é idempotente. Mudança de entendimento cria outro ID com
`supersedes` apontando ao anterior; os dois permanecem disponíveis.

## Critérios de aceite

- [ ] Afirmação, consequência, limite, tipo e revisor estão explícitos.
- [ ] Fontes existem e hashes conferem; execução sintética está qualificada.
- [ ] Registro foi lido de volta e não alterou registros anteriores.
- [ ] Não há alegação de shared pronto, eficácia de IA ou resultado de cliente
      sem a evidência específica.
- [ ] Teste do runtime, inferência e binding são resultados separados; falhas
      anteriores e limitações conhecidas permanecem rastreáveis.
- [ ] Eventual delta da Elpis possui destino e gate próprio, separado da
      captura.

## Saída

`artefatos/piloto/aprendizados/{id}.json` e resposta JSON do registrador.
Enquanto faltarem evidências, a biblioteca continua um inventário de candidatos
em `artefatos/piloto/biblioteca-inicial.md`.

## Falhas conhecidas

Fonte mudou: preservar o registro existente, identificar a nova versão e criar
correção explícita. ID conflitante: não editar o arquivo antigo. Sem segundo
contexto: manter local. Fonte com segredo ou cliente: não usar este registrador;
manter evidência no ambiente autorizado e encaminhar pela governança própria.
