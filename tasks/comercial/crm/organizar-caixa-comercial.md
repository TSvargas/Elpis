---
id: organizar-caixa-comercial
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/comercial/caixa-comercial.py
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

# Organizar caixa comercial

Marca ou move mensagens da caixa profissional no recorte aprovado.

## Entradas

Pasta de origem, UIDs distintos e flags de adição ou remoção, ou pasta ordinária
aprovada de destino.

## Pré-condições

- O binding está DENTRO no `claude`, com guarda e principal protegido. A decisão
  2A de 23-11-2026 e a aprovação do mapa de pastas sustentam a delegação.
  Organizar só nos caminhos atestados.
- Registrar intenção, alias da caixa, pasta, UIDs e efeito pretendido antes de
  escrever. Confirmar que não há outra organização concorrente sobre as
  mensagens. Encaminhar alvos ou efeitos fora do recorte ao Nobel.

## Action Contract

- **Natureza:** escrita externa (integração).
- **Alvo e mudança:** UIDs de pastas ordinárias aprovadas da mesma caixa,
  add/rem de `\Seen` e `\Flagged` ou movimento para outra pasta atestada.
- **Execution principal:** titular da caixa pela identidade protegida delegada,
  sob o binding hostinger-mail-orison.
- **Right exigido:** EXECUTE no recorte da 2A e da política ativada.
- **Risk tier:** MEDIUM, mutação reversível em caixa própria, com alcance
  externo e token que exige isolamento.
- **Writeback externo:** sim, efeito na caixa própria com elevação a MEDIUM.
- **Execução pelo tier:** Nobel aprovou as classes estreitas, com alvo e guardas
  conferidos na ativação. Operações reservadas ficam com o Nobel.
- **Side effects:** estado de leitura e destaque. Movimento pode trocar UID.
- **Postcondition:** flags esperadas por UID ou ausência na origem e
  correspondência única por Message-ID no destino.
- **Audit:** operação, alvo sanitizado, versão, decisão do guarda, HTTP e
  resultado da reconciliação por UID, sem conteúdo.
- **Reconciliação:** o adaptador relê flags, origem e destino. Timeout, retorno
  parcial ou ambiguidade exigem leitura antes de qualquer repetição.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

Pela entrada protegida, usar `scripts/comercial/caixa-comercial.py` com
`marcar-mensagem`, `marcar-lote`, `mover-mensagem` ou `mover-lote`. Um lote
aceita até 20 UIDs explícitos. Exemplo de flags:

```sh
python3 scripts/comercial/caixa-comercial.py marcar-mensagem INBOX 42 --adicionar '\Seen'
```

Em 207, conferir cada UID classificado como aceito ou falho e sua leitura de
volta. Em 204, stdout fica vazio e a confirmação sanitizada sai em stderr depois
da leitura de volta. Em 429, respeitar `Retry-After` quando disponível. Para
efeito incerto, buscar UIDs na origem e Message-ID no destino antes de decidir
se algum UID exige nova ação. Não reenviar lote integral por padrão.

## Critérios de aceite

- [ ] Mudança no alvo conferido, limitada a flags e pastas aprovadas.
- [ ] Cada UID tem resultado e reconciliação, ou estado indeterminado explícito
      para o operador.

## Saída

Evidência sanitizada de organização e reconciliação. Reversão exige conferir a
mensagem e o UID atual antes de nova operação.
