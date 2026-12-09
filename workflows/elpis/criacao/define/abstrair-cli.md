# DEFINE: Abstrair CLI

Data: 23-11-2026.

Estado: v8. Executa as decisões 1A e 2A do Nobel de 19-11-2026.

| Campo         | Valor            |
| ------------- | ---------------- |
| Clarity Score | 14/15            |
| Condutor      | arquiteto-ativos |

## Problema e destinatário

O Nobel precisa que o software incorporado à Orison possa ser usado com
authority comprovada, guarda por binding e conexão validada. A v2 terminava na
documentação. O levantamento de 19-11-2026 encontrou cinco bindings com ceiling
PENDENTE. A rodada Vercel/Netlify mostrou efeitos incidentais da ajuda, sintaxes
distintas e divergência de skill em 654 capturas.

## Objetivo e fronteira

Transformar uma necessidade operacional em capacidade funcional e binding
operacional pela camada nativa de criação. A sequência passa pela aprovação da
ficha, construção, credenciamento humano, ativação e descarte dos intermediários
após validação.

A ferramenta se encaixa no trabalho: deployment, gestão de projetos, dados ou
comercial conforme o caso. Primeiro buscar capacidades existentes. Só criar
domínio/papel quando a fronteira funcional estiver demonstrada e aprovada.

## Fluxo e contrato de resultado

Pela decisão 1A, o recorte da necessidade precede a captura. O transporte
prioriza CLI adequada, com MCP ou API como alternativas. A ficha aprovada segue
para `criar-capacidade` e retorna para `credenciar`, onde o Nobel confirma a
credencial ou faz o login nativo. O condutor ativa o guarda e obtém a validação
de leitura pela task do operador.

O passo `conferir-ativacao` compara a ficha aprovada, o recibo do operador para
a mesma rodada e o registro canônico. Falta de leitura prevista, identidade
divergente ou alteração do recibo interrompe o fluxo antes do encerramento. O
condutor fornece os arquivos descritos em `ativar-binding`.

Pela decisão 2A, a conta própria da Orison segue a delegação no nível da conta e
a concessão do Nobel por operação reservada, conforme o contrato de integrações.
A conta de cliente segue a delegação comprovada do cliente.

O dossiê vive exclusivamente em `artefatos/temporarios/<id>/`, separando
`bruta/` e `anotacoes/`. Cada software tem dossiê e inventário próprios, num
handoff cada; em 23-11-2026, dois softwares num só handoff voltaram parciais. No
`wf`, `--entrada dossie=ID` resolve o escopo de escrita do inventário. Estado de
retomada registra caminhos e último gate. Fontes brutas podem ser removidas
somente depois de preservar a síntese, origem, versão, limites e hash agregado
no registro. Não manter arquivo por CLI abstraída. Uma interrupção antes da
incorporação conserva o dossiê.

## Fora do escopo

Login por agente, leitura de segredos ou do cofre, instalação de runners, MCP
redundante, compra de plano, deploy real e operação de conta de cliente sem
delegação. O acesso à conta durante a ativação se limita às consultas de
validação autorizadas. Os efeitos incidentais locais da ajuda e da validação
seguem as permissões do runtime.

Skills são opcionais: somente quando uma lacuna demonstrada pagar instalação e
manutenção. Conferir origem, conteúdo completo, revisão e compatibilidade com
Claude Code/Codex; respeitar cópia canônica compartilhada da Orison.

## Aceite

- [ ] Recorte registrado antes da captura, com versão ou revisão, cobertura,
      lacunas e efeitos conhecidos.
- [ ] Cada unidade tem destino funcional ou justificativa de não incorporação.
- [ ] Ficha aprovada e construção feita pelas tasks nativas, sem duplicação.
- [ ] Ativos e commands consistentes; projeções verificadas quando alteradas.
- [ ] Guarda testado, ceiling DENTRO com evidência e `validated` preenchido
      depois do sucesso da task de validação de leitura.
- [ ] Software `operacional` no mapa, registro compacto preservado e dossiê
      removido automaticamente.

## Testes de aceite

1. CLI adequada atende ao recorte. Inventariar apenas o recorte sem operar
   conta. Se a CLI não cobrir a função, justificar MCP ou API na ficha.
2. Ajuda grava estado local. Isolar HOME e diretórios XDG, registrar efeito e
   usar a descoberta própria da CLI quando existir.
3. Função já coberta: atualizar ativo e adaptador, sem agente por fornecedor.
4. Ficha recusada: voltar ao mapa, preservando fontes para correção.
5. Destino alterado ou temporário desconhecido: limpeza recusa sem apagamento.
6. Interrupção da limpeza: retomar manifesto e preservar todos os destinos.
7. Incorporação e ativação aceitas. O software fica `operacional`, o dossiê é
   removido e os destinos permanecem íntegros.
8. Credencial ausente. A rodada para em `credenciar`, sem consulta à conta.
9. Guarda sem teste. O binding pendente não passa a DENTRO e a validação não
   roda.
10. Conta de cliente. A regra 2A não se aplica. Sem delegação comprovada que
    cubra a credencial, não há consulta nem ativação.
11. Fornecedor novo cujo cadastro não fecha na estação, como o Fathom em
    20-11-2026, que exigia app desktop sem versão para Linux. A ficha volta
    antes da construção.
12. A validação retorna 401 ou 403. Registrar o impedimento. O binding pendente
    não passa a DENTRO e `validated` não recebe data.
13. A pilha HTTP do transporte encaminha a credencial em redirecionamento para
    outra origem, como o Go da `hostinger-mail` v1.6.0 em 23-11-2026. O ensaio
    do inventário detecta, e a ficha troca o transporte antes da aprovação.
14. Outra sessão altera um arquivo da ficha durante a rodada, como
    `kb/_index.yaml` em 23-11-2026. A construção no worktree em HEAD preserva a
    base aprovada; a integração mescla os dois lados e regenera o recibo.

## Clarity Score

Problema 3, destinatário 3, objetivos 3, critérios 3, escopo 2. Total 14/15.
Mínimo para executar: 12/15. O método de descoberta e o teste do guarda dependem
da interface e da versão do software.

## Planos e valor

Decisão do Nobel em 09-11-2026: toda abstração pesquisa os limites dos planos e
avalia upgrade pelo valor incremental. O caso Apollo prioriza extrair valor do
Free; Vercel e Netlify recebem revisão retroativa. `avaliar-plano-servico`
separa acesso, quota, saldo, rate limits e efeito, com cenários reproduzíveis.

Em `planos`, o condutor confere os cenários pela calculadora da task e revisa
fontes, limites e lacunas. O executor aguarda o aceite do handoff antes de abrir
a classificação da ficha. A falta de dados pode fundamentar um parecer
inconclusivo se a lacuna e seu efeito estiverem explícitos.

O catálogo datado vive em `artefatos/contracts/PLANOS_SERVICOS.yaml`; não é
telemetria nem prova de entitlement. Mudança de plano comunicada, reset de
ciclo, 403, 429, nova tarifa ou operação custosa reabre a verificação
pertinente. Atualização dos ativos passa pela criação nativa; não há monitor
automático.

Teste adicional: plano Free com endpoint bloqueado deve preservar a capacidade
como pendente e propor verificação, nunca inferir que upgrade resolverá. Plano
alterado exige leitura de volta e delta de limites sem ampliar authority.
