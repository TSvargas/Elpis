# DEFINE: Abstrair CLI

Data: 08-11-2026.

Estado: v2 documental, derivada da rodada manual Vercel/Netlify.

| Campo         | Valor            |
| ------------- | ---------------- |
| Clarity Score | 14/15            |
| Condutor      | arquiteto-ativos |

## Problema e destinatário

O Nobel precisa incorporar ferramentas instaladas à produção da Orison sem
organizar a inteligência pelo nome do fornecedor ou acumular dossiês depois da
destilação. A rodada manual conferiu 654 ajudas Vercel/Netlify e mostrou efeitos
incidentais, subcomandos com sintaxes distintas e divergência de skill.

## Objetivo e fronteira

Transformar necessidade operacional e evidência de CLI em ativos funcionais,
pela camada nativa de criação, com aprovação da ficha e descarte automático dos
intermediários após incorporação. É Execution Workflow porque atravessa
aprovação externa, construção e aceite. Não é inventário autônomo sem
julgamento.

A ferramenta se encaixa no trabalho: deployment, gestão de projetos, dados ou
comercial conforme o caso. Primeiro buscar capacidades existentes. Só criar
domínio/papel quando a fronteira funcional estiver demonstrada e aprovada.

## Fluxo e contrato de resultado

Captura local delimitada; planos, limites e valor; mapa funcional e ficha;
aprovação do Nobel; `criar-capacidade`; retorno com ativos validados e registro;
limpeza pelo script de encerramento. A aprovação transportada não é solicitada
novamente.

O dossiê vive exclusivamente em `artefatos/temporarios/<id>/`, separando
`bruta/` e `anotacoes/`. Estado de retomada registra caminhos e último gate.
Fontes brutas podem ser removidas somente depois de preservar a síntese, origem,
versão, limites e hash agregado no registro. Não manter arquivo por CLI
abstraída. Uma interrupção antes da incorporação conserva o dossiê.

## Fora do escopo

Login, leitura de credential store, operação de conta, instalação de runners,
MCP redundante, deploy real e ativação de binding. Ajuda pode inicializar
configuração: conferir o efeito antes e usar autorização de filesystem do
runtime quando necessário. Falha de permissão não justifica contorno.

Skills são opcionais: somente quando uma lacuna demonstrada pagar instalação e
manutenção. Conferir origem, conteúdo completo, revisão e compatibilidade com
Claude Code/Codex; respeitar cópia canônica compartilhada da Orison.

## Aceite

- [ ] Versão, superfície descoberta, aliases, gaps e efeitos conhecidos claros.
- [ ] Cada unidade tem destino funcional ou justificativa de não incorporação.
- [ ] Ficha aprovada e construção feita pelas tasks nativas, sem duplicação.
- [ ] Ativos e commands consistentes; projeções verificadas quando alteradas.
- [ ] Registro compacto preservado e dossiê removido automaticamente.
- [ ] Conexão operacional não é inferida de ajuda nem do validador.

## Testes de aceite

1. CLI instalada: inventariar ajuda sem operar conta e preservar evidência.
2. CLI com inicialização gravável: registrar efeito, respeitar sandbox; não
   classificar automaticamente como leitura pura.
3. Função já coberta: atualizar ativo e adaptador, sem agente por fornecedor.
4. Ficha recusada: voltar ao mapa, preservando fontes para correção.
5. Destino alterado ou temporário desconhecido: limpeza recusa sem apagamento.
6. Interrupção da limpeza: retomar manifesto e preservar todos os destinos.
7. Incorporação aceita: nenhum dossiê remanescente nem referência quebrada.

## Clarity Score

Problema 3; destinatário 3; objetivos 3; critérios 3; escopo 2. Total 14/15. A
lacuna é a variabilidade das CLIs: o método não presume um parser universal nem
que `--help` seja livre de efeitos. A captura permanece adaptativa; o script
determinístico cobre somente fechamento e descarte comprováveis.

## Planos e valor

Decisão do Nobel em 09-11-2026: toda abstração pesquisa os limites dos planos e
avalia upgrade pelo valor incremental. O caso Apollo prioriza extrair valor do
Free; Vercel e Netlify recebem revisão retroativa. `avaliar-plano-servico`
separa acesso, quota, saldo, rate limits e efeito, com cenários reproduzíveis.

O catálogo datado vive em `artefatos/contracts/PLANOS_SERVICOS.yaml`; não é
telemetria nem prova de entitlement. Mudança de plano comunicada, reset de
ciclo, 403, 429, nova tarifa ou operação custosa reabre a verificação
pertinente. Atualização dos ativos passa pela criação nativa; não há monitor
automático.

Teste adicional: plano Free com endpoint bloqueado deve preservar a capacidade
como pendente e propor verificação, nunca inferir que upgrade resolverá. Plano
alterado exige leitura de volta e delta de limites sem ampliar authority.
