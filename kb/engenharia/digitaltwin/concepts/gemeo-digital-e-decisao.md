# Gêmeo digital e decisão operacional

> **Propósito**: decidir quando representar o espaço, o que vincula um modelo à
> operação e qual evidência sustenta seu uso.
>
> **Confiança**: 0.90
>
> **Fonte**: estudo interno
> `~/.local/state/deep-research/digital-twin-orison/relatorio.md`, seções 1 a 4,
> iniciado em 12-12-2026, e contratos MOCK da coleção `3d` em
> `~/Orison/Tatico/marketplace-design/`, revisão `a873351`.
>
> **Validado em**: 13-12-2026

## Visão geral

Se eu ocultar a cena, que erro fica mais provável? Procure uma resposta
observável, como confundir a cadeira livre no mesmo piso com outra mais perto em
projeção, mas do outro lado de um elevador. Se a prioridade depende só do prazo,
experimente primeiro uma fila ordenada. A seleção continua por problema e conta.
Digital Twin é o nome da coleção no catálogo.

Uma vista 2D pode representar um gêmeo sincronizado. Uma cena 3D pode mostrar
apenas dados inventados. Classifique a relação com a realidade em separado da
técnica de desenho, da aprovação visual e do estágio comercial da evidência.

## O conceito

| Uso                    | O que pode afirmar                                                             | Prova exigida para o uso                                                                |
| ---------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| Demonstração           | Uma pessoa pode ensaiar uma tarefa com dados sintéticos                        | `MOCK` visível, cenário repetível e efeitos locais reversíveis                          |
| Vista sincronizada     | Uma fonte identificada descreve um ativo ou processo real até certa referência | Identidades correspondentes, atualização, precisão e tolerância verificadas com a conta |
| Simulação para decisão | Dadas certas premissas, o modelo estima uma alternativa                        | Entradas rastreáveis, restrições, incerteza, casos conhecidos e limites explícitos      |

Uma simulação pode usar dados fictícios ou uma referência sincronizada. Mostre
qual usou. Uma revisão de obra pode valer até a substituição do projeto. Uma
leitura de localização pode vencer antes da próxima atualização. Defina a regra
com o dono do dado. Uma animação contínua nada informa sobre seu frescor.

### O contrato mínimo por objeto

- Registre ID de origem, ID local, parte, pai, vizinhos, sistema de coordenadas,
  unidade, orientação e revisão. A transformação entre referenciais deve ser
  conferível por pontos conhecidos. Registre precisão suficiente para a tarefa.
- Separe hora da observação, ingestão e exibição. Identifique origem, fuso,
  sequência, versão e limite de validade. Exiba ausência, conflito e atraso.
  Nunca transforme leitura ausente em zero ou posição passada em certeza atual.
- Identifique quem interpreta, propõe, decide, executa e verifica. O cliente
  conserva acesso, significado, autoridade e validação. A possibilidade técnica
  de desenhar um botão ou calcular uma rota não concede execução.

### Da exceção ao retorno

1. Mostre a referência, a exceção, seu impacto e as alternativas admissíveis.
   Preserve a observação original. Calcule a hipótese numa cópia identificada.
2. Revalide o ID, a revisão, a disponibilidade e os limites na confirmação.
   Diante de dado vencido, conflito ou troca de alvo, explique o bloqueio e
   ofereça revisão. Preserve consulta e caminho 2D. Descarte hipóteses antigas.
3. Em MOCK, registre a proposta só na sessão, permita desfazer e restaurar o
   cenário. Nenhum envio, reserva, orientação clínica ou atuação em equipamento.
4. Em instância autorizada, separe proposta, aprovação, execução e confirmação
   pela fonte com o mesmo objeto e identificador da solicitação. Sem retorno,
   mostre pendência. Reconcilie antes de tentar de novo. Desfazer uma hipótese
   local jamais garante reversão de efeito externo.

### Como testar o valor incremental

Fixe com a equipe o início, o desfecho correto, a população elegível, um erro
grave, o ganho mínimo e a condição de parada. Observe o método atual no turno e
no aparelho da equipe. Use o sistema já adotado como comparador quando existir.

- **Compreensão.** A oferece a melhor lista, planta ou corte disponível. B
  acrescenta a cena sincronizada sobre os mesmos fatos e permissões. Alterne A/B
  e B/A com casos equivalentes distintos. Inclua alvo oculto, dado vencido e
  tarefa simples. Peça que a pessoa explique a decisão e como sabe que acabou.
- **Execução.** Calcule acertos sem ajuda sobre todas as tentativas, incluindo
  abandonos. Separe erros graves, trocas de alvo e pedidos de ajuda. Compare
  mediana e p90 de tempo entre acertos. Empate ou risco maior favorece A.
- **Adoção.** Meça ocorrências elegíveis levadas até confirmação, repetição por
  turno, desvios e treinamento. Registre uso opcional do 3D à parte. Concluir
  pela lista também conta como adoção do fluxo.
- **Resultado.** Compare o indicador operacional com a linha de base e o limiar
  acordado. Anote mudanças de equipe, demanda e processo. Isole a contribuição
  da vista espacial da mudança de fluxo. O cliente valida o resultado.

### Sustentação e limite de retorno

Estime o valor adicional pela frequência de casos e pelos erros evitáveis. Conte
somente tempo reaproveitável e evite somar de novo o mesmo retrabalho. Desconte
preparação do modelo, integração, treino, atualização de vínculos, suporte e
horas do Founder. Se o ganho estiver no encaminhamento da ocorrência, preserve
esse fluxo na lista. Reavalie a cena quando mudarem os dados, o aparelho, a
tarefa ou o custo de manutenção.

Defina quem corrige uma peça com ID divergente, quem valida a nova revisão e
como operar durante indisponibilidade. Dê ao operador um meio de contestar o
vínculo físico. Em caso de ambiguidade, mostre a última leitura com aviso e
suspenda a proposta dependente. Uma eventual ação material segue o contrato de
execução autorizado da conta, com revalidação e reconciliação próprias. As telas
da coleção não implementam essa integração.

## Referência rápida

Escolha 2D quando ele resolver a tarefa com igual precisão e esforço. Prossiga
com 3D quando houver uma relação espacial a testar e um caminho de conferência.
Sem fonte, responsável ou retorno verificável, limite a entrega a ensaio
explícito ou resolva a lacuna antes de propor uso operacional.

## Relacionados

- [Selecionar elementos do cenário](../patterns/selecionar-elementos-do-cenario.md)
- [Estágio de evidência](../../../comercial/design/concepts/estagio-de-evidencia.md)
- [Uso em peças e demos](../../../comercial/design/patterns/usar-3d-em-pecas-e-demos.md)
