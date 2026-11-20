---
id: operar-contratos
version: v1
executor: mecanismo
mecanismo: scripts/controladoria/autentique.py
agents: [operador-controladoria]
requires_tasks: []
kb_domains: [contratos]
effect: write
integrations: [autentique-contratos]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Operar contratos sob concessão

## Entradas

Manifesto com operação, alvo e dados. Envio vincula arquivo PDF aprovado,
SHA-256, extensão da cota usada fora do adaptador e endereços de e-mail
conferidos. Reenvio e cancelamento vinculam documento e `estado` consultado.
Reenvio usa um ID de signatário pendente e uma referência UUID da intenção.

## Pré-condições

Binding ativo com ceiling DENTRO. Nobel aprova PDF, destinatários, pasta,
intenção e concessão exata. Antes do envio, confirme mês, reset no painel e
limite agregado de documentos externos ao diário desta instalação.

## Action Contract

- **Natureza:** escrita externa de formalização contratual.
- **Alvo e mudança:** documento da pasta própria. Enviar PDF por e-mail,
  reenviar a um signatário pendente ou bloquear novas assinaturas via prazo.
- **Execution principal:** membro dedicado da organização Autentique.
- **Right exigido:** EXECUTE dentro de 2A após concessão exata do Nobel.
- **Risk tier:** HIGH, com comunicação externa e efeito contratual.
- **Writeback externo:** GraphQL v2 por operações fixas.
- **Execução pelo tier:** Nobel confere intenção e concede um uso no guarda.
- **Side effects:** e-mail ao signatário e reserva de cota na criação. Bloqueio
  preserva assinaturas registradas.
- **Postcondition:** GET lógico via query lê ID, pasta e estado remoto. Aceite
  de reenvio não comprova entrega. Criação confere título e signatários.
- **Audit:** registre intenção, concessão, digest e ID em workspace autorizado.
  O diário contém só digests, IDs, estados, competência e contagens.
- **Reconciliação:** releia pelo ID ou marcador da referência no título. Se
  continuar indeterminado, confira no painel e preserve o bloqueio.
- **Registro pós-assinatura:** o Nobel registra a cobertura contratual no
  cadastro local de reuniões. Confere o documento assinado, a chave do cliente
  e o booleano após gravar. O recibo da formalização guarda o ID do documento
  no workspace autorizado.

Write-back e Audit são CANDIDATO no Léxico.

## Execução

```sh
python3 scripts/controladoria/autentique.py planejar MANIFESTO.json
escrita-externa autorizar autentique-contratos 'OPERACAO sha256-DIGEST' --validade 10m --usos 1
python3 scripts/controladoria/autentique.py executar MANIFESTO.json --digest sha256-DIGEST
python3 scripts/controladoria/autentique.py reconciliar MANIFESTO.json --digest sha256-DIGEST
```

O comando `autorizar` é do Nobel em terminal humano. Use `reconciliar` quando
houver incerteza no envio. Consulte `uso` antes de preparar uma criação nova.

Depois de confirmar a assinatura no Autentique, encaminhe ao Nobel o registro
do cliente em `${XDG_DATA_HOME:-$HOME/.local/share}/orison/reunioes/clientes.toml`.
O Nobel usa uma tabela TOML por domínio ou e-mail confirmado, com
`contrato` igual ao ID do documento no Autentique e `clausula_ia` igual a
`true` apenas quando o contrato prevê IA com suboperadores. Registre
`false` quando a cláusula estiver ausente. Confira cada chave aplicável
antes de consultar conteúdo da reunião. O cadastro fica fora de repositórios.

## Critérios de aceite

- [ ] PDF, signatários e efeito conferidos pelo Nobel.
- [ ] Tentativa cabe no teto conjunto de dez por mês.
- [ ] Recibo comprova o efeito observado ou preserva a pendência.
- [ ] Após assinatura, o Nobel conferiu a entrada no cadastro local.

## Saída

Recibo sanitizado. Encaminhe o digest e a pendência ao Nobel se houver
necessidade de conferência no painel.
