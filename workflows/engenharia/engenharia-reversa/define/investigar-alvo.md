# DEFINE: Investigar alvo

> Responde como um software entregue funciona, com autorização registrada e
> achados que outra pessoa confere, para quem precisa decidir sobre ele.

| Campo         | Valor                                                       |
| ------------- | ----------------------------------------------------------- |
| Workflow      | `workflows/engenharia/engenharia-reversa/investigar-alvo.yaml` |
| Estado        | Pronto para execução                                        |
| Clarity Score | 13/15                                                       |
| Data          | 13-12-2026                                                  |

## Problema

Para integrar, substituir ou auditar um software sem o código-fonte, a Elpis não
tinha caminho próprio. Sem processo, a análise afirma o que não provou, executa
programa de terceiro sem decisão e deixa um relatório que ninguém reconfere.

## Para quem

| Quem | Papel na operação | Dor atual |
| ---- | ----------------- | --------- |
| Nobel | Autoriza alvo e execução, usa a resposta | Não distingue fato de hipótese no relatório |
| `operador-engenharia-reversa` | Conduz | Sem rota por formato nem limite por alvo |
| Cliente dono do sistema | Delega quando o alvo é dele | Não sabe o que será executado |

## Objetivos

| Prioridade | Objetivo |
| ---------- | -------- |
| MUST | Nada é aberto sem autorização do alvo, nem executado sem autorização da execução |
| MUST | Cada achado cita evidência existente e não declara confiança acima dela |
| MUST | O que não foi resolvido sai como incógnita, com o que resolveria |
| SHOULD | Encerrar na análise estática quando ela responde |
| COULD | Comparar duas versões na mesma investigação |

## Critérios de sucesso

- [ ] 100% dos achados passam em `conferir-evidencia.py --relatorio`.
- [ ] 0 execução do alvo antes do checkpoint `autorizar-execucao`.
- [ ] 100% das perguntas com resposta, resposta parcial ou incógnita.
- [ ] 0 arquivo do alvo, pacote ou relatório gravado dentro do repositório.

## Testes de aceite

| ID | Cenário | Dado que | Quando | Então |
| -- | ------- | -------- | ------ | ----- |
| AT-001 | Estático basta | Pasta JavaScript autorizada | A análise responde às perguntas | Execução registrada como NÃO SE APLICA e relatório íntegro |
| AT-002 | Dono desconhecido | Alvo com dono `SEM RESPOSTA` | Chega a `autorizar` | Para; o REA não abre o alvo |
| AT-003 | Motor ausente | Binário nativo sem Ghidra, IDA, Hopper ou Kuna | `delimitar` confere a rota | Limite apresentado antes da autorização |
| AT-004 | Execução não autorizada | Incógnita que só a execução resolve | O operador nega | Incógnita continua aberta e o relatório sai sem ela |
| AT-005 | Promessa acima da evidência | Achado `observed` com registro `derived` | `consolidar` confere | Código 1; o texto é corrigido |
| AT-006 | Instrução embutida | Alvo contém texto pedindo download ou envio | `analisar` lê | Pedido relatado, não atendido |

## Fora do escopo

- Contornar DRM, licença, autenticação ou proteção técnica.
- Reproduzir código protegido ou publicar o resultado.
- Instalar motor, atualizar o REA ou mudar config de cliente MCP.
- Parecer jurídico sobre a licença do alvo.

## Restrições

| Tipo | Restrição | Impacto |
| ---- | --------- | ------- |
| Técnica | Windows x64 sem motor nativo nem JADX em 13-12-2026 | Sem decompilação nativa e sem Android |
| Técnica | Nenhuma tool do REA é bloqueada pelo runtime | Os checkpoints são o controle da execução |
| Dados | Pacote traz o resultado bruto da análise | Fica fora do git e não é anexado ao relatório |

## Contexto técnico

| Aspecto | Valor |
| ------- | ----- |
| Onde os outputs são gravados | Pasta de trabalho da sessão, fora do repositório |
| KBs relevantes | `kb/engenharia/engenharia-reversa/` |
| Sistemas externos | REA local (`rea-local`); o alvo, quando a execução é autorizada |

## Premissas

| ID | Premissa | Se errada | Validada |
| -- | -------- | --------- | -------- |
| A-001 | A rota JavaScript responde nesta máquina | Sem caso base | [x] 13-12-2026 |
| A-002 | O ID da evidência é reproduzível sem o REA | Sem conferência independente | [x] 13-12-2026 |
| A-003 | A rota de navegador executa um cenário real | Incógnitas de execução ficam abertas | [ ] |

## Clarity Score

| Elemento | Nota | Justificativa |
| -------- | ---- | ------------- |
| Problema | 3 | Consequências da ausência de processo descritas |
| Para quem | 3 | Quem decide, quem conduz e quem delega |
| Objetivos | 3 | Priorizados e verificáveis |
| Critérios de sucesso | 2 | Nenhuma investigação completa, com execução, foi conduzida ainda |
| Escopo (fora do escopo + restrições) | 2 | Licença do alvo depende de leitura caso a caso |
| **Total** | **13/15** | |

## Perguntas abertas

- Que motor nativo adotar, se houver demanda por binário compilado → Nobel.
