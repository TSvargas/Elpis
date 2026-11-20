# Referência rápida de contratos

**Fonte**: decisão do Nobel em 20-11-2026 e documentação oficial do Autentique.

Use `autentique-contratos` na organização e pasta aprovadas da Orison.
`listar-documentos` pagina IDs e `consultar-status ID` retorna prazo e estado
dos signatários. `uso` conta tentativas locais da competência corrente.

## Manifesto de operação

Campos comuns são `operacao`, `alvo` e `dados`. Nas opções abaixo, o Nobel
confere a intenção e concede o digest por um uso.

- `enviar-pdf` usa UUID único em `alvo`. Os dados são `titulo`, `pdf` (caminho
  absoluto ou a partir do manifesto), `pdf_sha256` em hex, `signatarios` (lista
  de e-mails), `competencia` AAAA-MM e `uso_externo_maximo` (criações máximas
  fora do diário neste ciclo). Use `sha256sum ARQUIVO.pdf` para obter o hash. O
  título recebe um marcador estável da referência para reconciliação.
- `reenviar-assinatura` usa ID de documento em `alvo`, `estado` da consulta,
  UUID da tentativa em `referencia` e `signatario` em `dados`. Reenvie somente a
  um signatário pendente. Aceite da API e entrega são eventos distintos.
- `cancelar-assinaturas` usa ID do documento em `alvo`, `estado` consultado e
  `prazo` em `dados`, com data e fuso explícitos e prazo já atingido no momento
  da execução. A mutação encerra novas assinaturas e preserva o documento e o
  histórico.

O teto agrega dez tentativas locais e documentos externos por competência. Uma
criação de efeito incerto continua contada. Use uma instalação com diário
preservado e confira o reset real antes do primeiro uso da competência. O
adaptador só abre documentos provados na pasta e só envia PDF por e-mail.
