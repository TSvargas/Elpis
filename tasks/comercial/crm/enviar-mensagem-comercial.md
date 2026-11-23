---
id: enviar-mensagem-comercial
version: v1
executor: human
agents: [operador-crm]
requires_tasks: []
kb_domains: [crm]
effect: write
integrations: [hostinger-mail-orison]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Enviar mensagem comercial

Orienta envio individual, resposta ou encaminhamento pelo Nobel no Webmail. A
execução está bloqueada até existir e ser validada a rota da nota de
consentimento.

## Entradas

Conta ou Oportunidade, nota persistida e verificável de consentimento prévio
para cada destinatário, caixa, modo, destinatários, assunto, corpo, anexos e
referência à mensagem original quando aplicável.

## Pré-condições

- A decisão 1B de 23-11-2026 fixa a nota na página da Conta ou Oportunidade sem
  mudar o esquema. A rota de nota persistida será construída em escopo próprio.
  A versão atual de `registrar-crm` altera propriedades autorizadas. Próxima
  ação e comentário não substituem a nota.
- Conferir destinatário, origem, momento e alcance do consentimento. Uma ligação
  só serve de origem quando o destinatário pediu explicitamente o follow-up. A
  seção 12 dos termos Hostinger veda contato comercial sem consentimento prévio.
- O Nobel aprova por mensagem o payload final. Registrar a aprovação vinculada a
  caixa, modo, destinatários, assunto, corpo, anexos e referência original, no
  workspace autorizado. Qualquer mudança exige nova aprovação. Manter conteúdo e
  dados de terceiros fora de logs compartilhados.

## Action Contract

- **Natureza:** escrita externa (integração).
- **Alvo e mudança:** destinatários da mensagem final aprovada e respectiva
  cópia na pasta Enviados.
- **Execution principal:** Nobel, titular da caixa e operador do Webmail.
- **Right exigido:** APPROVE e EXECUTE pelo titular por envio, após a nota.
- **Risk tier:** HIGH, entrega irreversível com efeito em terceiros.
- **Writeback externo:** sim, efeito direto em destinatários e na caixa.
- **Execução pelo tier:** Nobel decide e executa. A rota inicial do agente se
  limita a leitura, organização e rascunho local.
- **Side effects:** cópia em Enviados e, em resposta ou encaminhamento,
  possíveis flags na mensagem original.
- **Postcondition:** aceite reconciliado com cópia correspondente em Enviados.
  Entrega só com evidência própria.
- **Audit:** vínculo de consentimento, aprovação da versão final, momento e
  referência de reconciliação sanitizada.
- **Reconciliação:** conferir Enviados e a mensagem original em falha ou
  timeout. Escalar ausência ou duplicidade antes de nova tentativa.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Com autorização para os dados envolvidos, preparar rascunho local, pela
   decisão 3A. Quando necessário, Nobel salva em Rascunhos no Webmail.
2. Após desbloqueio da rota de consentimento, conferir nota, destinatários e
   carga final. Nobel autoriza e executa no Webmail. Mudança invalida a
   aprovação anterior.
3. Conferir Enviados pela mensagem correspondente. Se houver dúvida sobre o
   aceite, suspender a repetição até reconciliar.

Se uma CLI futura executar o ato humano, vincular a aprovação ao digest canônico
da carga final, incluindo hashes dos anexos. Rota delegada futura exige decisão
própria, digest exato, uso único, até 30 minutos e teste concorrente.

## Critérios de aceite

- [ ] Nota persistida verificada por destinatário, dentro do alcance.
- [ ] Nobel aprovou a carga exata e executou o envio depois da aprovação.
- [ ] Aceite reconhecido em Enviados ou indeterminação explícita.

## Saída

Rascunho local quando solicitado. Após desbloqueio e execução humana,
referências autorizadas de consentimento, aprovação e reconciliação, com
evidência de entrega quando observada.
