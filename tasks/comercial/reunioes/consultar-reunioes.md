---
id: consultar-reunioes
version: v1
executor: worker
perfil: rapido
mecanismo: scripts/comercial/reunioes.py
agents: [operador-crm]
requires_tasks: []
kb_domains: []
effect: read
integrations: [fireflies-reunioes]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Consultar reuniões comerciais

Lê metadados de reuniões para localizar uma gravação. Recupera conteúdo
permitido quando o pedido exige follow-up.

## Pré-condições

Binding `fireflies-reunioes` ativo, com ceiling DENTRO e recorte de leitura no
pedido. O Nobel mantém o cadastro local em dia com contratos assinados. Antes de
recuperar conteúdo de cliente, confira que os convites cobrem os endereços
registrados e que há cláusula de IA com suboperadores.

## Execução

Na raiz da Elpis, liste no recorte autorizado e use o `recording_id` da
listagem. Exemplos:

```sh
python3 scripts/comercial/reunioes.py listar --desde 2026-11-19 --ate 2026-11-20
python3 scripts/comercial/reunioes.py transcricao ID --desde 2026-11-19 --ate 2026-11-20
python3 scripts/comercial/reunioes.py resumo ID --desde 2026-11-19 --ate 2026-11-20
```

Use o mesmo período no detalhe. Se a busca ficar truncada, reduza o período ou
ajuste `--paginas` até 10. Interrompa em `cliente_sem_clausula_ia`,
`convidados_indisponiveis`, 401 e 403. Consulte os
[limites e a projeção](../../../kb/comercial/reunioes/references/fireflies.md).

## Critérios de aceite

- [ ] Reunião comercial e alvo identificados no recorte.
- [ ] Detalhe entregue somente para venda ou cliente com cobertura contratual.
- [ ] Conteúdo consumido em memória, com só a próxima ação necessária no
      follow-up.

## Saída

JSON da listagem ou do detalhe no stdout do consumidor. Mantenha a transcrição e
o resumo fora de arquivos, logs e repositórios. Se o pedido incluir write-back
para follow-up, use a [task de registro do CRM](../crm/registrar-crm.md) sob o
contrato dela.
