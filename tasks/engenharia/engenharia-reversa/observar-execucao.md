---
id: observar-execucao
version: v1
executor: chief
perfil: profundo
agents: [operador-engenharia-reversa]
requires_tasks:
  - tasks/engenharia/engenharia-reversa/delimitar-alvo.md
kb_domains: [engenharia-reversa]
effect: write
integrations: [rea-local]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Observar execução

Executa ou anexa ao alvo, dentro do que foi autorizado, para responder o que a
análise estática deixou aberto.

Origem: `kb/engenharia/engenharia-reversa/references/rea.md` (efeito por família)
e `DISCLAIMER.md` do rea-agents 6.7.0.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Incógnitas que só a execução responde | `analisar-artefato` | sim |
| Autorização de execução do operador | Conversa ou checkpoint | sim |
| Ambiente: perfil, conta e dados de teste | Operador | sim |

## Pré-condições

- A autorização nomeia alvo e SHA-256, operação do REA, ações, ambiente, limite
  de rede e quando parar. Autorização para analisar não vale para executar.
- Tool invasiva (Frida, GDB, Rizin, Cutter ou ADB) é citada pelo nome na
  autorização. Não há bloqueio técnico; sem o nome, não usar.
- Alvo de cliente tem delegação registrada do cliente.
- O SHA-256 atual é igual ao autorizado.

## Action Contract

- **Natureza:** escrita externa no estado do alvo em execução; não é Ontology
  Action
- **Alvo e mudança:** processo, página ou aparelho autorizado; mudança limitada
  às ações listadas na autorização
- **Execution principal:** a pessoa da sessão, pelo processo local do REA
- **Right exigido:** EXECUTE, delegado por alvo e por ação
- **Risk tier:** MEDIUM para cenário em perfil temporário e observação passiva;
  HIGH para tool invasiva, conta real ou sistema de cliente
- **Writeback externo:** sim, o que o próprio alvo gravar ou enviar ao executar
- **Execução pelo tier:** MEDIUM após autorização do cenário; HIGH exige
  autorização nominal da tool e do alvo, uma execução por autorização
- **Side effects:** o alvo pode abrir rede, gravar arquivo ou mudar conta; o modo
  de conexão do navegador navega a página e pode apagar formulário não salvo
- **Postcondition:** incógnitas atualizadas com evidência `observed` e nenhum
  processo, sessão ou aparelho deixado alterado sem registro
- **Audit:** autorização, operação, parâmetros, horário, IDs de evidência e estado
  final no relatório
- **Reconciliação:** ler o estado do alvo e dos processos abertos antes de
  qualquer nova tentativa; resultado incerto fica INDETERMINADO

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Conferir as Pré-condições. Faltando uma, parar e pedir a decisão.
2. Escolher a operação de menor efeito que responde à incógnita: observação
   passiva, depois cenário em perfil temporário, depois tool invasiva.
3. Na web, preferir `mcp__rea__capture_browser_scenario` abrindo um navegador com
   perfil próprio. Conectar a uma página aberta só se a autorização disser.
4. Executar uma vez. Sem repetição automática, nem quando a captura falhar.
5. Atualizar cada incógnita com `mcp__rea__update_unknown` e a evidência nova.
   O que não foi exercitado continua aberto.
6. Encerrar toda sessão que a task abriu (Frida, GDB, Rizin, navegador) e conferir
   que encerrou. Não encerrar processo que já existia.
7. Exportar o pacote para a pasta de trabalho, fora do repositório.

Segredo de teste entra só por variável de ambiente no campo `secrets` do cenário,
nunca em ação, argumento ou relatório.

## Critérios de aceite

- [ ] Autorização citada cobre alvo, operação e ações usadas.
- [ ] Cada conclusão vale só para o cenário observado e diz qual foi.
- [ ] Sessões abertas pela task encerradas e conferidas.
- [ ] Efeito fora do previsto relatado, mesmo que reversível.

## Saída

Cenário executado, observações com ID de evidência, incógnitas resolvidas e
abertas, efeitos causados, estado final do alvo e path do pacote.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| `unsupported_host` em captura de processo | Rota inexistente no Windows; registrar a incógnita |
| Electron sem Inspector | Conferir os fuses na análise estática; não alterar o binário |
| Captura incompleta | Ler o estado e devolver; nova execução pede nova autorização |
| Alvo pede credencial real | Parar; só conta de teste definida pelo operador |
