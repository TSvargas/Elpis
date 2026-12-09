# Elpis como Dark Factory

Pesquisa de continuidade em 06 e 07-12-2026, preparada para Nobel e para o
próximo Chief Claude Opus. Material de pesquisa da camada Chief; não constitui
capacidade promovida, autorização operacional, mudança de arquitetura ou
certificação de autonomia. Origem: pedido de reunir estudo local, histórico,
referências públicas e modelo de negócio da Orison.

A pesquisa anterior foi localizada em
`~/.local/state/deep-research/elpis-dark-factory/`. O programa de cinco etapas
está registrado na Elpis desde 28-11-2026. O ponto de retomada documental é
provar uma linha completa com avaliação independente e evidência durável; não
recomeçar pelo catálogo de ferramentas. Consulte a reconciliação abaixo antes de
tratar planos antigos como estado atual.

## Ordem de leitura

1. [Síntese e perguntas para o Chief](sintese.md): enquadramento, conclusões,
   fronteiras e agenda de investigação.
2. [Histórico e estado atual](historico.md): até onde a pesquisa avançou,
   decisões, implementações, ensaios e lacunas.
3. [Catálogo público](fontes-publicas.md): projetos indicados, referências
   adicionais, mecanismos aproveitáveis e limites de comparação.
4. [Orison e operações](orison.md): cruzamento com o modelo de negócio e com
   software e operação de clientes.
5. [Mapa dos slides](slides.md): índice das 14 capturas em `study/` e perguntas
   que os conceitos geram para a Elpis.
6. [Instâncias de clientes](instancias-de-clientes.md): oficina interna versus
   runtime por conta, pacote do loop, integração com Ontology e encaixe nas
   telas.
7. [Substratos e contratação](substratos-e-contratacao.md): Claude, Codex e
   Antigravity/Gemini; CLI, SDK, API, planos, titularidade e limites de uso.

8. [Fábrica e produto](fabrica-e-produto.md): código no repo da conta, build,
   release, live, independência operacional, manutenção e retorno por LEARN.
   Inclui a clarificação de separação do código e marketplaces paralelos de
   design e engenharia, com consumo e contribuição pela Elpis.
9. [Saúde e entropia](saude-e-entropia.md): saúde do harness, context rot e doc
   rot; fontes públicas, diagnóstico medido em 08-12 e mecanismos.
10. [Programa de promoção](programa.md): fases, gate permanente de saúde,
    critérios de promoção e de suspensão por classe de trabalho.

Leitura complementar:
[operações, durabilidade e avaliação](operacoes-e-avaliacao.md). O
[manifesto das fontes locais](fontes-locais.json) registra caminho, tamanho e
SHA-256 do lote inicial de 27 arquivos e da extensão de instanciações para
reconhecer mudanças posteriores; não certifica verdade, vigência ou execução.

## Como interpretar a evidência

**D**: documentação ou afirmação publicada pela fonte. **E**: inspeção estática
de arquivo/código. **R-hist**: execução relatada por evidência histórica, sem
repetição nesta pesquisa. **R**: execução observada nesta rodada, com escopo
explicitado. **I**: inferência ou proposta do pesquisador. **N**: não localizado
no recorte; nunca significa inexistente. Uma declaração do README de fornecedor
continua D mesmo quando diz que algo foi testado em produção.

Fontes locais são apontadas no lugar de origem. Relatórios de Workers e
evidências de execução permanecem fora do git. O estudo anterior fica
preservado; este dossiê registra o delta e oferece uma porta de retomada. As
páginas públicas foram consultadas nesta rodada, mas branches, documentação e
licenças podem mudar. Nenhum software externo foi instalado ou executado para a
comparação.

## Instrução de retomada

Leia este índice e a síntese, depois siga as fontes necessárias. Reconcilie o
estado atual antes de executar qualquer ficha de novembro. Preserve a separação
entre autorização geral do programa e aprovação de uma ficha concreta. O
objetivo desta rodada foi pesquisa e organização, não execução da etapa 1,
migração de runtime ou conversão de novas DRs. Não trate recomendações deste
dossiê como decisões ratificadas do Founder.

## Revisão e proveniência da síntese

As unidades delegadas ficaram preservadas nos relatórios de [recuperação
histórica][hist], [Orison e Palantir][ori], [pesquisa pública][pub] e [revisão
independente][rev]. Esses arquivos são material de apoio fora do git. As
conclusões canônicas desta rodada são as páginas deste dossiê; os relatórios
mantêm alegações e hipóteses que não foram integralmente acolhidas.

A revisão independente examinou uma versão intermediária. Foram incorporadas as
correções sobre bases obsoletas, restrição de runtime, Chief agêntico versus
intervenção humana, sequência do programa e métricas de falso aceite. A
integração posterior de histórico e Orison foi conferida pelo Chief condutor.
Não foi adotada exigência automática de nova autorização: primeiro se
reconciliam instrução vigente, versão e escopo. A coleta pública ampliou o
catálogo; maturidade, rankings e garantias amplas de execução não foram
promovidos a fatos sem evidência correspondente.

[hist]:
  /home/nobelhenrique/.local/state/despacho/261206-214119-codex/relatorio.md
[ori]:
  /home/nobelhenrique/.local/state/despacho/261206-214120-codex/relatorio.md
[pub]: /home/nobelhenrique/.local/state/despacho/261206-214121-agy/relatorio.md
[rev]:
  /home/nobelhenrique/.local/state/despacho/261206-214649-claude/relatorio.md

## Extensão: instanciações de clientes

O pedido de 07-12 ampliou a pesquisa para execução customizada da Elpis junto da
representação da conta. A oficina interna permanece distinta do runtime de
produto proposto. O estudo de compatibilidade de 27-11 foi recuperado e
reutilizado; seus diagnósticos estáticos antigos não foram promovidos a defeitos
atuais sem reconferência. As telas do marketplace foram consultadas por seus
contratos, sem renderização nesta extensão. Fontes comerciais foram verificadas
em páginas oficiais; disponibilidade e autorização por conta não foram testadas.

A extensão oferece um overview e perguntas para o próximo desenho, sem criar
instância, publicar contrato, contratar plano ou executar a segunda REA.

A clarificação posterior de Nobel fixa os dois papéis desejados: a Elpis
original fabrica plataformas e a instância atua como camada de IA/execução da
conta. O capítulo fábrica e produto trata repo, release, separação operacional e
retorno de código com direitos e avaliação. A direção vem do pedido; os detalhes
de implementação permanecem propostas.

A extensão usou [inspeção do piloto][inst-local], [pesquisa de
provedores][inst-publico] e [revisão independente][inst-revisao]. A revisão
levou a explicitar autoridade entre commit e envio, impedir caminhos
alternativos de escrita pelas tools do harness e separar segunda instalação de
segundo contexto de promoção.

O relatório público foi utilizado como descoberta, com correções na síntese: não
se acolheram “somente API paga suporta B2B”, proibição universal de OAuth, “BYOK
isola totalmente quotas” nem herança automática de todas as proteções do
cliente. A pesquisa direta do Chief verificou as nuances de Sign in with
ChatGPT, planos Claude, SDKs e Linked billing. As páginas do dossiê prevalecem
sobre generalizações nos relatórios auxiliares.

[inst-local]:
  /home/nobelhenrique/.local/state/despacho/261207-101334-codex/relatorio.md
[inst-publico]:
  /home/nobelhenrique/.local/state/despacho/261207-101344-agy/relatorio.md
[inst-revisao]:
  /home/nobelhenrique/.local/state/despacho/261207-101920-codex/relatorio.md

A [revisão de fábrica e produto][fabrica-revisao] não encontrou bloqueador
material no recorte documental. Foi incorporado o vínculo à arquitetura da
Orison e preservado o conjunto de gatilhos para reabrir o control plane. O
parecer não verificou condições comerciais, builds, restauração ou runtime.

[fabrica-revisao]:
  /home/nobelhenrique/.local/state/despacho/261207-201429-codex/relatorio.md

A extensão sobre marketplaces e separação física do código foi integrada pelo
Chief após novo esclarecimento do Founder, com consulta à DR-06, às regras de
aprendizado, ao catálogo de design e à documentação pública do Marketplace. Essa
extensão é posterior ao parecer de fábrica/produto acima e não foi objeto
daquele parecer. É pesquisa e proposta, sem implantação ou migração de acervos.

## Extensão: saúde e programa

O pedido de 08-12 apontou a lacuna restante: manter a saúde da Elpis como
harness e impedir context rot e doc rot, para então implementar e testar até a
promoção. O Chief Claude Opus consultou fontes públicas e mediu a Elpis em
leitura; os scripts de varredura ficaram fora do repositório e servem de
referência manual para o mecanismo. O [programa](programa.md) reconcilia a ficha
da etapa 1 de 28-11: a suíte de `conferir-recibo.py` entra na ficha de saúde,
com o critério de aceite original. Recomendações continuam pendentes de decisão
do Founder; a ficha só vale depois do cartão do workflow.
