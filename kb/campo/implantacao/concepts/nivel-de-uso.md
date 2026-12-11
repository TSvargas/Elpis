# Nível de uso

> **Propósito**: orientar o Campo a classificar a forma de tela para cada ator
> do loop, pela evidência do trabalho real.
>
> **Confiança**: 0.85 para a decisão provisória; as recomendações de teste
> derivam de pesquisa e ainda não foram validadas na prática.
>
> **Fonte**: decisões provisórias do Nobel em 06-12-2026 e 07-12-2026
> (superfície), item 3 da Fila em
> `~/Orison/Tatico/marketplace-design/AGENTS.md`; pesquisa de 06-12-2026 em
> `~/Palantir/pesquisas/niveis-de-uso/README.md` e
> `~/Palantir/pesquisas/niveis-de-uso/bruta/2026-12-06/relatorio-agy.md`.
>
> **Validado em**: 10-12-2026, contra as fontes e o `marketplace verificar`;
> aplicação em campo pendente.

---

## Visão geral

Nível de uso classifica a familiaridade com software relevante para a forma de
tela que um ator recebe na conta. O Campo julga o resultado observado em campo,
a authority e o conhecimento do ator. A classificação é interna, contextual e
provisória: não é avaliação de pessoa para RH. O cliente conserva access,
meaning, authority e adoption.

## Os níveis

São referências de observação, não diagnósticos por cargo, escolaridade ou
alfabetismo. Uma pessoa pode apresentar sinais diferentes conforme a tarefa.

| Nível | Quem é e o que consegue fazer sozinho                                                                            | O que pode travar                                                                                 |
| ----- | ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| 1     | Leiga em software; pode seguir passos curtos e reconhecer ações explícitas, no celular ou no computador.         | Menus profundos, ícones sem texto, formulários longos e erros sem orientação de correção.         |
| 2     | Familiar com software convencional; pode usar e-mail, planilha, sistema de gestão simples, buscas e formulários. | Configuração técnica, sintaxe formal e erros técnicos sem explicação operacional.                 |
| 3     | Técnica; pode usar API, integrações e automações, inspecionar dados e configurar regras técnicas.                | Passos obrigatórios repetitivos e falta de acesso aos detalhes técnicos necessários à sua tarefa. |

## Classificação no loop

Observe cada ator executar uma tarefa real do loop, incluindo exceções
pertinentes, no aparelho que usa no trabalho. Registre tarefa, aparelho,
resultado sem ajuda, dificuldades e evidência concreta. Considere os sinais da
tabela e o conhecimento demonstrado; não classifique por autodeclaração, como
"quanto você entende de computador?", sujeita a viés de cortesia. Se a evidência
for insuficiente ou conflitante, registre pendência e observe novamente; não
invente nível.

O Campo considera authority para identificar o que o ator pode decidir ou fazer,
separadamente da familiaridade que orienta a forma da tela. Muita authority não
implica nível alto: uma pessoa com alta authority pode estar no nível 1 de uso.
O nível define a forma da tela; a authority define o que ela permite fazer, com
Permission separada de Decision Authority.

O cartão de Actor Coverage registra, por ator, nível, aparelho principal,
tarefas do loop e exceções, além da evidência. A tela de nível 1 precisa cobrir
todas as tarefas atribuídas ao ator, inclusive devolver, corrigir e pedir ajuda
quando aplicáveis. Uma exceção ausente pode impedir o fechamento do loop.

## Entrega e mudança

A decisão provisória prevê no máximo duas telas por produto: passo a passo para
nível 1 e tela operacional para nível 2, com camada técnica também para nível 3.
Superfície é outra dimensão, sem ligação com o nível (decisão do Nobel em
07-12-2026): toda tela existe no celular e no desktop, a web segue o desktop, e
pessoa leiga também usa o desktop; o aparelho principal do ator orienta a
conferência da entrega, não a forma da tela. A instância é feita sob medida para
a conta e entregue com as telas definidas pelo Campo. O nível e rótulos como
"básico" ou "iniciante" não aparecem à pessoa; não há escolha ou troca de nível
na instância.

As telas do marketplace declaram `niveis`, e o `marketplace verificar` exige a
declaração nas interfaces desde 10-12-2026. **NOT IMPLEMENTED**: a montagem de
instância ainda não escolhe as telas por nível de forma automática; o passo
"Como montar" de cada produto manda reduzir `data-niveis` aos níveis dos atores
e retirar a forma que nenhum deles usa.

Quando muda a evidência, por promoção, papel novo ou dificuldade observada, o
Campo classifica novamente e encaminha nova entrega das telas adequadas. Não há
botão de mudança na instância.

## Validar telas de nível 1

O relatório recomenda testar com atores reais e tarefas concretas, no aparelho
de trabalho: primeiro uso sem treinamento, observação em silêncio e entrevista
somente depois. Recomenda pelo menos 85% de conclusão sem ajuda e nenhum erro
crítico sem recuperação. Esses limiares são recomendações da pesquisa, não norma
medida no Brasil. Questionário padrão de usabilidade, como SUS, não serve para o
nível 1; a pesquisa aponta dificuldades de leitura e viés de cortesia. Teste
também as exceções do ator.

## Contexto e limites

Segundo o INAF 2024, 29% das pessoas de 15 a 64 anos são analfabetas funcionais
e 36% estão no nível elementar. Esses dois dados foram conferidos conforme o
README da pesquisa. O nível 1 é comum na ponta operacional, mas os níveis do
INAF não equivalem aos níveis de uso: não se infere a classificação de um ator
desses percentuais. O relatório é síntese de modelo; suas demais estatísticas
não foram conferidas, e o Brasil não participou do PIAAC.

## Referência rápida

| Situação                                  | Conduta                                                |
| ----------------------------------------- | ------------------------------------------------------ |
| Autoridade alta e dificuldade em software | Classificar pela evidência, preservando authority.     |
| Exceção não coberta                       | Registrar e incluir a tarefa na tela antes da entrega. |
| Evidência mudou                           | Reclassificar em campo e encaminhar nova entrega.      |

## Errado vs correto

**Errado:** inferir nível do cargo e esconder a ação de correção do operador.

**Correto:** observar a tarefa e sua exceção, registrar evidência e garantir a
forma de tela que permite ao ator executar o que lhe compete.

## Relacionados

- [Cobertura institucional](cobertura-institucional.md) — funções do cliente.
- [Conduzir implantação](../patterns/conduzir-implantacao.md) — loop e gates.
- `tasks/campo/implantacao/testar-atores.md` — registro no Actor Coverage.
