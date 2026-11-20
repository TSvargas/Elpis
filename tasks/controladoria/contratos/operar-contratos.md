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

## Critérios de aceite

- [ ] PDF, signatários e efeito conferidos pelo Nobel.
- [ ] Tentativa cabe no teto conjunto de dez por mês.
- [ ] Recibo comprova o efeito observado ou preserva a pendência.

## Saída

Recibo sanitizado. Encaminhe o digest e a pendência ao Nobel se houver
necessidade de conferência no painel.
