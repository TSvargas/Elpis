---
id: encerrar-abstracao-cli
version: v2
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/limpar-artefatos-temporarios.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [ciclo-de-vida]
effect: write
integrations: []
---

# Encerrar abstração de CLI

Remove automaticamente o material intermediário de uma rodada incorporada, após
preservar conhecimento útil e proveniência compacta nos ativos duráveis. Não
arquiva cópias integrais das ajudas nem apaga governança da Elpis.

## Entradas

Id de dossiê direto em `artefatos/temporarios/`, ficha aprovada, destinos
criados/atualizados incluindo `artefatos/tech-stack.yaml`, evidência de
cobertura, recibos de ativação e dos gates, marca única de fechamento.

## Pré-condições

O condutor aceitou a incorporação e a ativação e registrou origem, versão, hash
do manifesto de captura, recorte, lacunas e testes em
`artefatos/registro-de-ativos.md`. O binding tem guarda testado, ceiling DENTRO
com evidência e data em `validated`. Nenhuma pendência depende exclusivamente do
material que será removido. Links nos ativos não apontam para o dossiê. Se o
material não foi incorporado, preservar para retomada e declarar pendência,
nunca apagar por idade.

A decisão do Nobel de 08-11-2026 autoriza a remoção desses intermediários após o
uso; não pedir confirmação de rotina. A autorização não abrange outras pastas,
dados de cliente, contratos, moldes ou registros append-only.

## Action Contract

- **Natureza:** escrita de engenharia local; exclusão de intermediários.
- **Alvo e mudança:** entrada do software em `artefatos/tech-stack.yaml` para
  `operacional`, fila atualizada e remoção dos arquivos inventariados em
  `artefatos/temporarios/<id>/`.
- **Execution principal:** Nobel pela sessão do arquiteto-ativos.
- **Right exigido:** EXECUTE para atualizar a entrada e a fila conforme a ficha
  aprovada e para limpar sob a política e o aceite documentado.
- **Risk tier:** MEDIUM: descarte irreversível de dados intermediários, com
  alcance estreito e conteúdo útil já preservado.
- **Writeback externo:** não; não acessa contas nem credenciais.
- **Execução pelo tier:** humano já aprovou a regra; condutor verifica seus
  critérios e executa sem nova confirmação.
- **Side effects:** remoção de diretórios vazios do dossiê, inclusive do
  manifesto de encerramento; estado da rodada passa a encerrado.
- **Postcondition:** software `operacional`, dossiê ausente, destinos íntegros e
  registro compacto preservado.
- **Audit:** manifesto de encerramento antes da exclusão e resultado compacto no
  registro de ativos depois; inventário completo não vira arquivo eterno.
- **Reconciliação:** o limpador confere os destinos suportados pelo manifesto. O
  hash do mapa é conferido pelo recibo do fechamento.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Revisar cobertura semântica: cada unidade teve destino funcional ou decisão
   de não incorporar. Conferir projeções Codex quando houver mudança de agente.
   Marcar o software como `operacional` e atualizar a fila conforme a ficha.
   Registrar proveniência, aceite e hash do mapa no registro de ativos com uma
   marca exclusiva, para retomar a limpeza.
2. Preparar manifesto pelo mecanismo existente:
   `python3 scripts/engenharia/limpar-artefatos-temporarios.py --preparar <id> --closure-id <marca> --destino <ativo>`.
   Repetir `--destino` para os arquivos duráveis afetados, inclusive contracts e
   projeções relevantes. Para `artefatos/tech-stack.yaml`, que o manifesto não
   aceita, conferir com `sha256sum artefatos/tech-stack.yaml` contra o hash
   registrado e verificar que a entrada não referencia o dossiê.
3. Conferir sem mutação usando
   `--manifesto artefatos/temporarios/<id>/encerramento.json`. Revisar o
   inventário e reconferir o hash do mapa antes de executar a mesma chamada com
   `--aplicar`. O script só remove o conjunto explicitamente inventariado e
   recusa symlink, arquivo novo ou hash alterado.
4. Ler de volta ausência do dossiê e integridade dos destinos, inclusive hash e
   estado do mapa. Acrescentar resultado compacto ao registro e encerrar o
   estado. Manter somente o último checkpoint por workflow.

Se o manifesto já existir, conferir e retomar; não regenerá-lo para aceitar
mudanças desconhecidas. Em divergência, revisar o que mudou antes de preparar
novo encerramento. Arquivo removido antes de interrupção não é recriado.

## Critérios de aceite

- [ ] Conteúdo útil e proveniência mínima sobrevivem fora do dossiê.
- [ ] Gates de ativos e commands passam; projeção Codex conferida se alterada.
- [ ] Software `operacional` no mapa, com fila atualizada e hash conferido.
- [ ] Dossiê removido, destinos íntegros, recibo compacto no registro.
- [ ] Nenhuma limpeza ampla de `artefatos/` ou de material ainda em uso.

## Saída

Software `operacional`, ativos duráveis e registro de fechamento. Erro na
limpeza mantém o fechamento pendente.
