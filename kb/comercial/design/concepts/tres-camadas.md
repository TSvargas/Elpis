# Três camadas

> **Propósito**: por que marca, semântica operacional e evidência têm
> autoridades diferentes, e como o DS, conforme o catálogo de design, impede que
> estado, risco e cor de marca virem o mesmo sinal.
>
> **Confiança**: 0.85
>
> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.9.0), seções
> Overview, Operational State, Risk Tier, Evidence Stage e Do's and Don'ts;
> regra própria da Orison mantida pelo Nobel em 07-11-2026
>
> **Validado em**: 28-11-2026

---

## Visão geral

Uma tela que decide precisa dizer quatro coisas sem confusão: quem é a Orison,
em que estado está a Action, quanto risco ela carrega e quanto a evidência
sustenta. São eixos diferentes, com donos diferentes. Quando a cor da marca
marca risco, ou quando "aprovado" e "executado" viram um "success" só, o
operador erra e a Orison promete o que não provou.

---

## O conceito

### As camadas e quem decide cada uma

- **Marca:** identidade e reconhecimento. Decide a Orison. Nenhuma cor confere
  legitimidade.
- **Semântica operacional:** estado funcional e risco por Action. Os direitos de
  operação e o significado são do cliente; a Orison implementa a representação
  sob delegação.
- **Evidência:** a cadeia da baseline ao outcome. Decide a evidência, com a
  validação legítima do cliente. O design nunca preenche lacuna de dados.

Separação: marca ≠ estado; estado ≠ risco; autorização ≠ execução; reconciliação
≠ outcome; demo ≠ prova.

### Como o DS separa

- **Estado:** oito estados (Proposta, Aguardando aprovação, Aprovada, Writeback
  enviado, Reconciliando, Reconciliada, Divergente, Falhou). Tag com ícone e
  texto; em andamento é neutro, só o resultado ganha cor. No inspetor, cadeia
  vertical com hora e ator em cada etapa.
- **Falha:** fica aberta, com motivo, owner e remediação na própria etapa. Nunca
  some sozinha nem vira "success" por apresentação.
- **Risco:** acromático, por forma. Baixo em texto, médio com contorno, alto
  preenchido com escudo, irreversível preenchido com cadeado. Sem contrato de
  risco, "Não classificado", nunca um nível inferido.
- **Confirmação:** proporcional ao risco; irreversível pede confirmação digitada
  e nunca entra em lote.
- **Evidência:** faixa dourada na tela sintética; selo tracejado em cada número
  quando estágios se misturam.
- **Cor:** azul só para ação; verde, laranja e vermelho só para resultado;
  crimson fora do produto.

### O gate de semântica operacional

Antes de um componente ir à UI operacional:

1. Qual decisão ou Action, qual usuário e qual authority estão representados?
2. O risk tier está separado do status de execução e da identidade visual?
3. Proposta, aprovação, writeback, reconciliação, falha e outcome se distinguem
   por texto, ícone ou estrutura, sem depender só de vermelho e verde?
4. A irreversibilidade tem destaque e confirmação conforme a authority, sem
   limiar inventado?
5. Proveniência e owner do erro ou da ação aparecem, e a reversão quando existe?
6. A leitura do risco foi testada com usuário sem instrução e com percepção de
   cores variada?

Falha: o componente não vai à UI operacional. Execução em
`tasks/comercial/design/testar-interface.md`.

---

## Na Elpis

O risk tier vem do Action Contract (`kb/engenharia/ontologia/`, PG-GA-03-04,
reversibilidade × alcance, writeback externo um nível acima): a interface o
mostra e não o decide. O DS desenha a bancada e a página do objeto; nada disso é
produto implementado num loop de cliente.

---

## Referência rápida

| Pergunta                                   | Resposta                  |
| ------------------------------------------ | ------------------------- |
| A cor da marca pode marcar risco?          | Não                       |
| "Aprovado" e "executado" são um estado só? | Não; são etapas distintas |
| Quem define o risk tier?                   | O Action Contract         |
| Sem contrato, que risco mostrar?           | "Não classificado"        |
| Vermelho e verde bastam?                   | Não; texto e ícone sempre |
| Reconciliado é outcome?                    | Não; são fatos separados  |

---

## Relacionados

- [Loop visível](loop-visivel.md) — a cadeia inteira na tela
- [Estágio de evidência](estagio-de-evidencia.md) — demo ≠ prova
- `kb/engenharia/ontologia/` — Action Contract e risk tier
