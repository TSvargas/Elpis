# Usar 3D em peças, demos e mocks comerciais

> **Propósito**: escolher quando usar uma cena na conversa comercial e delimitar
> a evidência apresentada.
>
> **Fonte**: `kb/engenharia/digitaltwin/`, coleção `tag: 3d` em
> `~/Orison/Tatico/marketplace-design/` (revisões `446ecdb`, `cbe4026` e
> `a873351`),
> `kb/comercial/design/concepts/{custo-de-design,estagio-de-evidencia,narrativa}.md`
> e `kb/comercial/venda/concepts/mock-neutro.md`; decisão do Nobel em
> 09-12-2026.
>
> **Confiança**: 0.90 (Validado) · **Validado em**: 13-12-2026

## Papel desta ponte

A engenharia de cenas, motores WebGL2 e telas operacionais 3D vive em
`kb/engenharia/digitaltwin/` e `tasks/engenharia/digitaltwin/`, sob o
`operador-design-3d`. Este padrão define como o Comercial reaproveita e adapta
esse acervo em **demos consultivas**, **mocks neutros**, **propostas**,
**decks** e **sites** sem quebrar as regras de evidência, narrativa e custo de
design da Orison.

## Quando 3D ajuda (e quando atrapalha) no comercial

| Situação comercial                                                         | Decisão                         | Motivo                                                                     |
| -------------------------------------------------------------------------- | ------------------------------- | -------------------------------------------------------------------------- |
| Operação com física, ativos espaciais, plantas, redes ou fluxos encadeados | **Comparar com 2D**             | Reusar se a dimensão espacial esclarecer uma decisão ou um erro específico |
| Problema puramente financeiro, cadastral ou de tabela simples              | **Usar 2D**                     | 3D vira ruído visual e atrasa leitura de números                           |
| Decoração de capa, hero genérico ou animação sem dado decisório            | **Recusar**                     | Contraria `custo-de-design.md` e a retirada do hero 3D na v4+ do DS        |
| Conta sem problema qualificado pedindo cena customizada do zero            | **Recusar / reusar prateleira** | Custo em horas do Founder antes de `testar-viabilidade` não se paga        |

## Reuso pela decisão

Consulte `marketplace listar --tag 3d` e `marketplace mostrar ID --json`. A
coleção Digital Twin contém modelos sintéticos. Uma aprovação de design não
demonstra integração com a conta. Aponte o objeto, a exceção, a validade do dado
e o que a pessoa pode propor. Mostre também como conferir o mesmo caso sem girar
a cena. A
[seleção de elementos](../../../engenharia/digitaltwin/patterns/selecionar-elementos-do-cenario.md)
descreve o comparador de cada caso.

| Pergunta do interlocutor                  | Produto para ensaio                            | Limite a explicitar                                                     |
| ----------------------------------------- | ---------------------------------------------- | ----------------------------------------------------------------------- |
| Qual ativo ou setor está envolvido?       | Gêmeo operacional, planta, tratamento e linhas | Uma indicação visual não confirma atuação no ativo                      |
| O que impede a retirada ou a passagem?    | Pátio e coordenação de obra                    | A hipótese depende do inventário, da revisão e das restrições modeladas |
| A rota é contínua e a leitura ainda vale? | Bagagem e logística hospitalar                 | O ensaio não reserva equipamento nem envia instruções                   |
| Qual parte está em foco?                  | Válvula, turbina e diagnóstico industrial      | Modelo ilustrativo sem laudo ou decisão de manutenção                   |
| Como o sentido muda com o horário?        | Microrrede e solar                             | Compare com o diagrama e a curva, sem alegar economia                   |

Na conversa, parta de uma ocorrência difícil. Peça ao interlocutor que aponte o
que faltaria para agir, qual vínculo estaria errado e quem verificaria o efeito.
Registre o próximo teste. O Founder aprova a apresentação externa e os claims. A
evidência visual do catálogo não autoriza mostrar uma peça nem concede acesso à
conta.

## Quatro formas seguras de usar 3D no comercial

1. **Demo ao vivo e mock neutro (descoberta e proposta).**
   - Abrir em **Nível 1** (modo guiado, uma ação por estado, sem jargão técnico
     e sem barra de telemetria WebGL) para manter foco na decisão do cliente;
     subir para **Nível 2** apenas se o interlocutor pedir visão de operador.
   - Manter visível o rótulo de estágio **`MOCK`** (dado sintético) ou
     **`CAPABILITY`** (função demonstrada, nunca efeito medido) e a faixa
     dourada de ambiente sintético do DS. Se a função for demonstrável mas os
     dados forem gerados, preserve `MOCK` junto aos dados. Para alegar
     sincronização, valide identidade, origem, precisão e frequência com a
     conta.
   - Nunca inserir nome, logo, dado real ou marca do prospect (ou de terceiros)
     em mock neutro sem autorização expressa e contrato de confidencialidade.
2. **Capturas estáticas para decks e propostas.**
   - Gerar em Chrome Headless WebGL2 (`1440×900`) via `auditar-interface-3d`:
     tema **`orison` escuro** para decks/marca e **`orison` claro** para mostrar
     tela de produto.
   - Conferir que não há pin sobreposto, texto truncado nem linha cruzando
     painel, e preservar legenda explícita com o estágio (`MOCK` ou
     `CAPABILITY`) e o que a imagem **não** comprova.
3. **Páginas institucionais e vitrine web.**
   - Embutir o motor somente com fallback Canvas 2D funcional, respeito integral
     a `prefers-reduced-motion`, pausa fora da viewport (`IntersectionObserver`)
     e meta de até 18 chamadas por quadro. Testar no aparelho do decisor.
4. **Transição de demo comercial para instância de cliente.**
   - A instância de cliente nasce fora do marketplace após fechamento e
     delegação (`paid-first`). Só promover o estágio de `MOCK` para `LIVE` com
     loop em produção e direitos concedidos; `OUTCOME` exige baseline, janela,
     critério e validação (`concepts/estagio-de-evidencia.md`).

## Orçamento, handoff e divisão de gates

- **Custo em horas do Founder:** criar cena 3D inédita para pré-venda exige
  justificativa explícita em `testar-elemento-visual` (`revisor-design`). A
  preferência padrão é adaptar uma instância da tag `3d` existente.
- **Execução técnica (`engenharia/digitaltwin`):** o `operador-design-3d`
  executa `projetar-cena-3d`, `construir-interface-3d`, `otimizar-motor-3d` e
  `auditar-interface-3d`, recebendo do Comercial o objetivo da reunião/peça, o
  estágio de evidência e o nível inicial desejado.
- **Gates independentes (nunca emitidos pelo construtor):**
  - `revisor-design`: `testar-interface` (norma do DS e celular), `testar-peca`
    (estágio de evidência e claims) e `testar-elemento-visual` (custo/reuso).
  - `revisor-comercial`: `testar-mock` quando a tela 3D atua como mock neutro no
    percurso de venda (`kb/comercial/venda/concepts/mock-neutro.md`).

## Checklist comercial rápido antes de mostrar ao cliente

- [ ] A tela responde a uma decisão espacial real do prospect (não é enfeite)?
- [ ] Foi conferido reuso na `tag: 3d` antes de construir algo novo?
- [ ] O selo `MOCK` ou `CAPABILITY` está visível na tela e na legenda da peça?
- [ ] Zero marca, logo, número real ou dado confidencial de terceiro aparece?
- [ ] A demo abre em Nível 1 limpo e roda sem travar no celular (`390×844`)?
- [ ] Passou por `auditar-interface-3d` e pelos gates do `revisor-design` (e
      `revisor-comercial`, se mock neutro)?
