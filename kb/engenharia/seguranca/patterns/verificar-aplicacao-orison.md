# Verificar aplicação própria da Orison

> **Propósito**: preparar a leitura de metadados da rota primária de testes de
> aplicações, sem executar testes ou conceder autoridade por inferência.
>
> **Confiança**: 0.85, documental; conexão real e isolamento PENDENTES.
>
> **Fonte**: ficha TestSprite 0.16.0, rodada `abstrair-cli-testsprite-261123`,
> decisão 2A de 19-11-2026 e aprovação do Nobel em 01-12-2026.

## Quando usar

Na preparação da conexão do binding `testsprite-orison` para workspace próprio e
projeto sintético existente, indicado pelo Nobel. A construção não cria o
projeto, instala chave nem consulta a conta. TestSprite é rota primária;
Playwright ou equivalente local é rota secundária planejada em rodada própria.

## Defaults e atestado

Fixar HTTPS em `api.testsprite.com:443`, runtime `claude`, metadados e os três
escopos de leitura. O atestado protegido proposto em
`/etc/orison/engenharia/testsprite-orison.toml` contém exatamente:

| Campo                        | Evidência ou valor exigido                                        |
| ---------------------------- | ----------------------------------------------------------------- |
| `binding`, `runtime`, `host` | `testsprite-orison`, `claude`, `api.testsprite.com`               |
| `item`                       | Nome `TestSprite Orison — leitura de testes`, sem valor           |
| `estado`                     | `VALIDACAO` apenas na ativação autorizada; `DENTRO` após os gates |
| `key_id`, `user_id`          | IDs da chave e usuário atestados pelo Nobel                       |
| `org_id`                     | ID do workspace próprio, comparável com `org.id` e `orgId`        |
| `project_id`                 | ID do único projeto sintético aprovado                            |
| `principal`                  | `workspace-key:` seguido do `key_id` atestado                     |

IDs aceitam apenas letras ASCII, dígitos, `_` e `-`, até 128 caracteres. O
arquivo e todos os pais devem pertencer a root, sem symlink ou permissão de
escrita por grupo/outros. Não há seletor alternativo por argumento ou
environment. A criação e instalação desse atestado ficam fora da construção.

## Sequência e decisões reservadas

1. Credenciar: Nobel confirma titularidade, projeto, host e chave dedicada
   restrita a `read:me`, `read:projects`, `read:tests`. Role, validade e alcance
   precisam de evidência. Chave ampla mantém o binding PENDENTE até nova
   decisão; aprovação da ficha não elimina essa condição.
2. Ativar: Chief e Nobel provam guarda antes da injeção, consumidor protegido,
   atestado e ausência de bypass. A identidade exige concessão do Nobel por uso;
   não liberar `consultar-uso`, upload ou execução por essa concessão.
3. Após os gates de ativação, usar a task de validação e o mecanismo com as
   operações `identificar-workspace`, `listar-projetos` e `listar-testes`.
   `secret-run` entrega `TESTSPRITE_API_KEY` só ao processo consumidor.
4. Conferir identidade, conjunto exato de escopos e vínculo dos IDs com o
   atestado. `org` ou `orgId` ausente, alvo divergente e lista de testes vazia
   impedem conclusão. Não inventar vínculo pela query enviada.
5. Entregar recibo sanitizado por leitura, com rodada, runtime, principal, alvo,
   operação, data, resultado e limite da evidência. Só o condutor reconcilia e
   aceita a ativação; testes offline não substituem esse gate.

Binding continua `ceiling: PENDENTE`, `validated: null` até essa ativação. O
código em workspace editável não prova isolamento. Conferir à parte o acesso por
binário, REST, MCP, sessão, cofre e `secret-run` direto.

## Proibições e evolução

Sem upload, geração, execução paga, túnel, CI, billing ou conteúdo nesta V1.
Qualquer aplicação de cliente exige DPA antes, além de contrato, conteúdo e
delegação próprios; não ampliar este binding para conta de cliente.

Futuro reteste de proibições registra alvo, versão, resultado e evidência por
ID; replay estrito precisa ser provado. Nova operação abre rodada própria com
contrato de conteúdo e custo. Em 3xx, 401, 403, 404, 429, timeout ou mudança da
fachada, suspender a consulta; preservar erro tipado e `Retry-After`, sem retry
automático, troca de transporte ou execução para diagnosticar leitura.

## Ver também

- [Referência TestSprite](../references/testsprite.md)
- [Referência rápida](../quick-reference.md)
