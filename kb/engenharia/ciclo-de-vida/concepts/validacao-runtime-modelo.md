# Validação do runtime, do modelo e da integração

> **Propósito**: distinguir funcionamento do motor, qualidade da inferência e
> conexão operacional antes de declarar um piloto pronto.
>
> **Confiança**: 0.70; orientação aplicada ao laboratório, sem validação em
> deployment de cliente ou segundo domínio operacional.
>
> **Fonte**: pedido de Nobel em 29-10-2026; matriz em
> `~/Orison/Engenharia/piloto/docs/cobertura.md`; critérios e resultados em
> `~/Orison/Engenharia/piloto/qa/incremento-ia-2026-10-27/real-evaluation-02/`;
> diretriz de criação da Elpis, seção Integração com sistemas externos.
>
> **Validado em**: 29-10-2026, leitura das evidências e revisão documental.

## Visão geral

Um motor pode executar corretamente o contrato e receber uma resposta inválida
do modelo. Recusar essa resposta sem mutação é sucesso da barreira e falha da
tarefa de inferência. Não unir os dois resultados numa afirmação de que a IA
passou ou de que o sistema inteiro falhou.

## O conceito

**Runtime:** testa invariantes executáveis, como identidade, escopo, versão,
schema, política de aprovação, idempotência, cancelamento, limite da fila,
recuperação e reconciliação. A evidência fixa versão do código, cenário,
resultado e limite. Suíte aprovada não demonstra ausência de todos os erros;
mudança de banco, concorrência ou conector exige validação específica.

**Modelo:** testa inferência com entradas, expectativas e repetições definidas
antes da chamada. Fixture prova o contrato sem custo de inferência; modelo real
mede comportamento observado. Timeout, formato inválido e resposta inadequada
permanecem no relatório, mesmo quando outra tentativa passa. Rota automática não
identifica um modelo estável: registrar modelo solicitado e modelo resolvido
quando informado, além de duração, uso e custo; ausente não equivale a zero.

**Integração:** testa identidade executora, alvo, escopo, authority, barreira,
credential ceiling e leitura de volta no runtime que consumirá o sistema.
Executar uma CLI a partir do diretório Elpis não instala o binding nas tasks.
API, CLI e MCP são transportes; cada entrada preserva o mesmo contrato de
autoridade. Registro, config ou arquivo de tools não provam conexão efetiva.

Functions executam código sob um contrato. Uma Function pode usar inferência,
mas não recebe mutation authority por isso. O agente só usa ferramentas
permitidas. Uma proposta deve permanecer vinculada aos objetos e revisões
autorizados, inclusive após mudança de contexto ou permissão durante a chamada.
O servidor, não o prompt, impõe essa restrição e a política da Action.

Desabilitar ferramentas nativas de uma CLI e ocultar o filesystem reduzem o
alcance daquele processo. Não provam isolamento de rede, autorização da
aplicação ou segurança empresarial. Cada barreira declara o que efetivamente
bloqueia, com um teste que tenta ultrapassá-la.

Um banco local persistente permite um piloto funcional. A migração para
PostgreSQL ou um serviço gerenciado não é requisito para chamar esse recorte de
funcional, nem confere prontidão por si só. Transações, concorrência,
migrations, backup, restauração e recuperação precisam ser testados no banco
escolhido.

## Referência rápida

| Evidência        | Permite afirmar       | Não prova         |
| ---------------- | --------------------- | ----------------- |
| Fixture          | Contrato no cenário   | Qualidade de IA   |
| Inferência real  | Resultado observado   | Generalização     |
| CLI manual       | Transporte exercitado | Binding Elpis     |
| Suíte local      | Casos aprovados       | Ausência de erros |
| Banco gerenciado | Serviço contratado    | Operação pronta   |

## Errado vs correto

**Errado:** o modelo criou uma proposta e os testes passaram; ele pode operar
toda a Ontologia e o backend está protegido contra qualquer falha.

**Correto:** o modelo produziu uma proposta no escopo testado. O servidor
revalidou contexto e autoridade; a aprovação continuou separada. Outras
ferramentas, dados, bancos, cargas e falhas permanecem fora dessa evidência.

## Relacionados

- [Base experimental e deployment](base-e-deployment.md).
- [Binding externo](binding-externo.md).
- [Produtização](produtizacao.md).
