---
id: ativar-binding
version: v3
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/validar-ativos.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
---

# Ativar binding

Ativa um binding com guarda de escrita testado e validação de leitura pela task
do operador. Origem nas decisões 1A e 2A do Nobel de 19-11-2026.

## Entradas

Ficha e alvo aprovados, confirmação de credencial ou login pelo Nobel,
titularidade, alcance e delegação comprováveis, entrada do binding, entrada do
software e task indicada em `validation`.

## Pré-condições

Leia o estado vigente do binding, do mapa e de `~/dotfiles/docs/services.md`.
Registre alvo, principal, steward, autorização para as alterações locais e
autorização de leitura antes da primeira mutação. Para conta de cliente, obtenha
a delegação do cliente. Se faltar evidência, preserve a pendência.

Use apenas a referência da credencial via `secret-run` ou o login nativo feito
pelo Nobel. O condutor não faz login, não lê o cofre nem acessa valores. Chave
nova no Secrets Manager precisa da rota `NOME = "área"` em
`~/dotfiles/servicos/.config/orison/segredos.toml` antes da primeira leitura;
sem ela, o `secret-run` procura o nome no Password Manager e falha.

## Action Contract

- **Natureza:** escrita de engenharia local com validação remota de leitura.
- **Alvo e mudança:** entrada do binding no contrato de integrações, seção do
  guarda e shim aplicável nos dotfiles, e referência ao binding na entrada do
  software em `artefatos/tech-stack.yaml`.
- **Execution principal:** Nobel pela sessão de engenharia e principal delegado
  do binding pela task do operador.
- **Right exigido:** EXECUTE para os deltas aprovados e READ no alvo delegado
  para validar conexão.
- **Risk tier:** MEDIUM. Ativação local reversível com efeito sobre o acesso
  futuro à conta.
- **Writeback externo:** não. A leitura da conta cabe à task de validação.
- **Execução pelo tier:** o Nobel aprova o plano e o alvo. O condutor instala e
  testa a barreira e coordena a validação pelo operador.
- **Side effects:** política local ativa e efeitos incidentais de cache ou
  configuração previstos na task do operador e já autorizados.
- **Postcondition:** guarda testado no caminho em uso, binding DENTRO com
  evidência e data em `validated`, referência no mapa e 0 erro no validador.
- **Audit:** registrar delegação, comparação de escopo, versão do transporte,
  resultado dos testes do guarda e recibo sanitizado da consulta.
- **Reconciliação:** reler política, binding e mapa, comparar com a ficha e
  rodar `python3 scripts/engenharia/validar-ativos.py`. Em divergência,
  preservar a evidência e reconciliar o estado antes de retomar.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Compare o alcance da credencial com a delegação conforme
   `tasks/engenharia/ontologia/testar-authority.md`. A decisão 2A vale somente
   para a conta própria com delegação no nível da conta, conforme o cabeçalho de
   `INTEGRATION_CONTRACTS.yaml`. Escopo comprovadamente maior bloqueia como
   VIOLADO. Escopo ou delegação sem evidência fica PENDENTE.
2. Configure a seção do guarda para este binding e o shim ou hook do transporte
   conforme `services.md`. Confirme que a rota usada pelo operador no runtime
   passa pelo guarda antes da operação. Teste sem acessar a conta, pelo
   mecanismo dos dotfiles, operações de leitura, escrita delegada quando houver,
   bloqueio de cada classe reservada sem concessão e operação desconhecida.
   Registre seção, rota e resultado no campo `barrier`. Se a rota permitir
   execução reservada sem concessão do Nobel ou o teste faltar, pare.
3. Prepare uma cópia de trabalho do registro no dossiê com a entrada candidata.
   Forneça essa cópia somente à task indicada em `validation`, com o ceiling
   DENTRO demonstrado pelos gates anteriores. Se a task ler o registro por
   caminho fixo, dê a ela um workspace isolado com a cópia nesse caminho
   relativo e mantenha a rota de execução testada. A task confere identidade,
   alvo e acesso de leitura no recorte autorizado. Com 401, 403, alvo errado ou
   resultado inconclusivo, registre a falha e mantenha a ativação pendente.
4. Após sucesso, grave no registro canônico a entrada conferida, com
   `ceiling: DENTRO`, `ceiling_evidence` e a data da consulta em `validated`
   (AAAA-MM-DD). Em `connection-check`, preserve o método da consulta e grave
   `result: VALIDADA`, `date` e `receipt-sha256` dos bytes do recibo sanitizado.
   Atualize a referência ao binding na entrada do software e rode o validador.
   Se houver falha na finalização, reconcilie os deltas locais antes de liberar
   o uso ou avançar para `encerrar`.

### Comprovante de leitura

Antes da consulta, o condutor extrai da ficha aprovada as leituras esperadas em
um JSON com `rodada` e `leituras`. Cada leitura identifica `binding`, `runtime`,
`principal`, `alvo` e `operacao` por strings. Para um serviço com vários
bindings, inclua todo o recorte da ficha. Use identificadores sanitizados e
estáveis que a resposta da consulta permita conferir. Para fonte pública,
identifique o principal sem credencial e o alvo público.

O operador entrega separadamente a projeção de suas leituras efetivas. Usa o
mesmo formato, com `data` (AAAA-MM-DD) e `resultado` em cada leitura. Só
registre `VALIDADA` quando a task de leitura observar identidade, alvo e acesso
esperados. Uma consulta sem registros pode confirmar acesso quando a identidade
e o alvo forem observáveis. Um erro, um teste sintético ou uma declaração do
executor não serve como recibo operacional.

O condutor recolhe a projeção diretamente da execução do operador, confere sua
origem e mantém a ficha e o recibo fora do escopo de escrita do executor de
ativação. Preserve esses arquivos sanitizados com a evidência de aceite. No
`wf`, use o identificador `execucao` da rodada corrente como `rodada`. Na
condução interativa, use o identificador único da rodada no briefing. Ao retomar
após o aceite de `ativar`, forneça `--entrada ficha-leituras=CAMINHO` e
`--entrada recibo-leituras=CAMINHO`. O verificador lê o ID do estado corrente. O
mesmo gate local está disponível na condução interativa:

```sh
python3 scripts/engenharia/validar-ativos.py --conferir-ativacao ID FICHA.json RECIBO.json
```

## Critérios de aceite

- [ ] Delegação, alcance e titularidade sustentam o teto.
- [ ] Guarda registrado e testado no caminho do binding.
- [ ] Consulta do operador confirma conexão e alvo, com recibo sanitizado.
- [ ] A conferência reproduz a ficha da rodada inteira e o hash do recibo.
- [ ] Entrada canônica tem DENTRO, evidência e data de validação. Mapa aponta
      para o binding e o validador retorna 0 erro.

## Saída

Binding ativado, evidências dos testes do guarda e da consulta, e entrada do
software ligada ao binding. O estado `operacional` é registrado no fechamento.
