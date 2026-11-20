---
id: operar-financeiro
version: v1
executor: mecanismo
mecanismo: scripts/controladoria/asaas.py
agents: [operador-controladoria]
requires_tasks: []
kb_domains: [financeiro]
effect: write
integrations: [asaas-controladoria]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Operar financeiro sob concessão

## Entradas

Manifesto JSON da intenção com operação, alvo, dados e, para item existente, o
digest de `estado` da consulta individual. Anexe a referência comercial ou
fiscal no workspace autorizado. Para novo item, use referência externa estável e
um ID de pagador previamente cadastrado no painel.

## Pré-condições

Binding ativo com ceiling DENTRO. O Nobel confere conta, pagador, valor, data,
notificações, tributação e concessão exata antes da mutação. Cadastro, estorno,
transferência e configuração fiscal ficam no painel.

## Action Contract

- **Natureza:** escrita externa financeira ou fiscal.
- **Alvo e mudança:** cobrança, assinatura ou NFS-e da conta própria Asaas. Cada
  manifesto autoriza somente uma operação e o alvo correspondente.
- **Execution principal:** chave de cobrança/assinatura ou fiscal da Orison.
- **Right exigido:** EXECUTE dentro de 2A com concessão do Nobel para o digest.
- **Risk tier:** HIGH, com efeitos em recebíveis, terceiros ou estado fiscal.
- **Writeback externo:** REST v3 pelas rotas tipadas de cada família.
- **Execução pelo tier:** Nobel confere intenção e concede um uso no guarda.
- **Side effects:** notificações possíveis, emissão e tarifa fiscal, alteração
  de cobranças futuras ou remoção de cobranças pendentes em cancelamento.
- **Postcondition:** GET tipado confere ID, estado e campos observáveis.
  Processamento fiscal pendente conta como estado intermediário.
- **Audit:** guarda registra operação e digest. Workspace autorizado guarda
  intenção, concessão, hora e recibo sanitizado, quando aplicável.
- **Reconciliação:** reler por ID ou referência, preservar digest e suspender
  repetição se a pós-condição continuar indeterminada.

Write-back e Audit são CANDIDATO no Léxico.

## Execução

```sh
python3 scripts/controladoria/asaas.py planejar MANIFESTO.json
escrita-externa autorizar asaas-controladoria 'OPERACAO sha256-DIGEST' --validade 10m --usos 1
python3 scripts/controladoria/asaas.py executar MANIFESTO.json --digest sha256-DIGEST
python3 scripts/controladoria/asaas.py reconciliar MANIFESTO.json --digest sha256-DIGEST
```

O comando `autorizar` é do Nobel em terminal humano. Rode `reconciliar` se o
resultado persistido ficar indeterminado. O mecanismo usa só leitura nessa
etapa. Escale divergência que dependa do painel.

## Critérios de aceite

- [ ] A intenção confere com o escopo, a chave selecionada e a concessão.
- [ ] O recibo prova a pós-condição ou preserva a pendência pelo mesmo digest.
- [ ] Estado fiscal intermediário permanece acompanhado até desfecho.

## Saída

Recibo com digest, ID quando conhecido e estado remoto observado.
