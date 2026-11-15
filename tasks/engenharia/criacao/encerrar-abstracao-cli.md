---
id: encerrar-abstracao-cli
version: v1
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

Id de dossiê direto em `artefatos/temporarios/`; ficha aprovada; destinos
criados/atualizados; evidência de revisão semântica e cobertura; marca única de
fechamento no registro de ativos; resultado de validação e projeções.

## Pré-condições

O condutor aceitou a incorporação e registrou origem, versão, hash do manifesto
de captura, recorte, lacunas e testes em `artefatos/registro-de-ativos.md`.
Nenhuma pendência depende exclusivamente do material que será removido. Links
nos ativos não apontam para o dossiê. Se o material não foi incorporado,
preservar para retomada e declarar pendência, nunca apagar por idade.

A decisão do Nobel de 08-11-2026 autoriza a remoção desses intermediários após o
uso; não pedir confirmação de rotina. A autorização não abrange outras pastas,
dados de cliente, contratos, moldes ou registros append-only.

## Action Contract

- **Natureza:** escrita de engenharia local; exclusão de intermediários.
- **Alvo e mudança:** apenas arquivos inventariados em
  `artefatos/temporarios/<id>/`, de consumidos para removidos.
- **Execution principal:** Nobel pela sessão do arquiteto-ativos.
- **Right exigido:** EXECUTE sob a política de limpeza aprovada e aceite
  documentado da rodada; scope diferente volta ao Nobel.
- **Risk tier:** MEDIUM: descarte irreversível de dados intermediários, com
  alcance estreito e conteúdo útil já preservado.
- **Writeback externo:** não; não acessa contas nem credenciais.
- **Execução pelo tier:** humano já aprovou a regra; condutor verifica seus
  critérios e executa sem nova confirmação.
- **Side effects:** remoção de diretórios vazios do dossiê, inclusive do
  manifesto de encerramento; estado da rodada passa a encerrado.
- **Postcondition:** dossiê ausente, destinos intactos e registro compacto
  preservado; nenhuma outra pasta foi afetada.
- **Audit:** manifesto de encerramento antes da exclusão e resultado compacto no
  registro de ativos depois; inventário completo não vira arquivo eterno.
- **Reconciliação:** script confere hashes de fontes/destinos, registro,
  ausência de links diretos nos destinos, validador e commands antes de apagar;
  erro preserva o restante e permite retomada sem repetir exclusões concluídas.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Revisar cobertura semântica: cada unidade teve destino funcional ou decisão
   de não incorporar. Registrar proveniência compacta, limites e aceite no
   registro com uma marca exclusiva. Conferir projeções Codex quando houver
   mudança de agente. Atualizar estado para permitir retomada da limpeza.
2. Preparar manifesto pelo mecanismo existente:
   `python3 scripts/engenharia/limpar-artefatos-temporarios.py --preparar <id> --closure-id <marca> --destino <ativo>`.
   Repetir `--destino` para todos os arquivos duráveis afetados, inclusive
   contracts e projeções relevantes.
3. Conferir sem mutação usando
   `--manifesto artefatos/temporarios/<id>/encerramento.json`. Revisar o
   inventário e então executar a mesma chamada com `--aplicar`. O script só
   remove o conjunto explicitamente inventariado e recusa symlink, arquivo novo
   ou hash alterado.
4. Ler de volta ausência do dossiê e integridade dos destinos. Acrescentar
   resultado compacto ao registro e encerrar o estado; manter somente último
   checkpoint por workflow, sem copiar a captura para outro arquivo.

Se o manifesto já existir, conferir e retomar; não regenerá-lo para aceitar
mudanças desconhecidas. Em divergência, revisar o que mudou antes de preparar
novo encerramento. Arquivo removido antes de interrupção não é recriado.

## Critérios de aceite

- [ ] Conteúdo útil e proveniência mínima sobrevivem fora do dossiê.
- [ ] Gates de ativos e commands passam; projeção Codex conferida se alterada.
- [ ] Dossiê removido, destinos íntegros, recibo compacto no registro.
- [ ] Nenhuma limpeza ampla de `artefatos/` ou de material ainda em uso.

## Saída

Ativos duráveis, registro de fechamento e dossiê ausente. Erro retorna pendência
de limpeza, não conclusão fictícia da abstração.
