# Identidade

> **Propósito**: o que é a marca Orison no DS, conforme o catálogo de design,
> onde o crimson pode aparecer
> e como as peças de comunicação se montam.
>
> **Confiança**: 0.85
>
> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.9.0), seções
> Overview, Colors, Typography e Brand Pieces; logo em
> `~/Orison/Tatico/logos/v3/` (rodada 06, 27-11-2026)
>
> **Validado em**: 28-11-2026

---

## Visão geral

A marca da Orison é neutra e recua: quem fala é a operação do cliente. O DS,
conforme o catálogo de design, separa a identidade da semântica do produto. A
marca vive no tema escuro, nas
peças de comunicação e no logo; a tela de produto é clara e não usa cor de marca
para dizer nada. Isso protege o operador: nenhuma cor de identidade pode ser
confundida com ação, perigo ou resultado.

---

## O conceito

### Logo

- **Símbolo D2 "Lâmina":** anéis cortados no eixo, com a linha central passando
  pelo corte. Decidir vem de _de-caedere_, cortar fora.
- **Wordmark v3:** "Orison", caixa baixa com O maiúsculo, Geist 500, tracking de
  −0,01 em e kerning da fonte, em contorno. Não é Hanken nem caixa alta.
- **Descritor:** "AI Engineering", Geist 400 no tom de apoio; só em papel de
  parede e foto de perfil. Usar os arquivos de `~/Orison/Tatico/logos/v3/`.
- **Cor:** uma só. A variante crimson do logo foi feita e retirada pelo Nobel;
  pode voltar por decisão dele.
- **Arquivos:** gerados pelo `exploracao/logo/gerador/` do DS; no site, por
  sprite (`#symbol-full`, `#symbol-small`, `#symbol-favicon`, `#wordmark`).
  Nunca redesenhar à mão.

### Crimson

O crimson `#8b1a1a` é só identidade. Nas peças, aparece como um filete de 3 px,
abrindo o título ou fechando a assinatura. Nunca em ação, erro, risco, dado,
texto ou fundo. O verificador do DS recusa o token fora das seções de marca.

### Dois temas

Um conjunto de tokens com os mesmos nomes nos dois temas. O escuro é marca e
comunicação; o claro, produto. Um componente nunca tem variante "-dark".

### Peças de marca

Toda peça abre pela decisão do cliente, diz o estágio da evidência onde o número
aparece e o que ele não comprova. Marca no escuro, leitura no claro.

| Peça                 | Formato           | Regra principal                      |
| -------------------- | ----------------- | ------------------------------------ |
| Hero do site         | 1440 × 760        | Símbolo em escala, cortado à direita |
| Banner               | 1200 × 627        | Troca-se só rótulo e título          |
| Apresentação         | 1280 × 720        | Capa escura, slides claros com selo  |
| Capa de proposta     | A4                | Quadro da decisão                    |
| Assinatura de e-mail | 600 × 170         | Clara, exportada como imagem         |
| LinkedIn             | 400² e 1584 × 396 | Texto fora da área do avatar         |
| Cartão de visita     | 85 × 55 mm        | Frente só com o símbolo              |

Os textos das peças no DS são provisórios.

### O que não entra

- Hero cinematográfico ou animação de vitrine: movimento só comunica estado.
- Persona de fundador como estratégia de marca, registro civilizacional ou
  merch: mercado e capital da Orison são outros.
- Sistema visual de terceiro importado inteiro, com ícones e componentes.
  Sistema abstraído e aprovado no catálogo pode ser escolhido por superfície;
  preserva a marca Orison e as regras transversais de evidência.

---

## Referência rápida

| Pergunta                            | Resposta                        |
| ----------------------------------- | ------------------------------- |
| Botão primário em crimson?          | Não; ação é azul                |
| Onde o crimson pode aparecer?       | Filete de 3 px na peça de marca |
| Logo colorido?                      | Não; uma cor só, por ora        |
| Peça abre por "IA" ou pela decisão? | Pela decisão do cliente         |
| Redesenhar o símbolo para uma peça? | Não; usar o gerador e o sprite  |

---

## Relacionados

- [Três camadas](tres-camadas.md) — marca separada de estado e risco
- [Narrativa](narrativa.md) — a voz das peças
- [Estágio de evidência](estagio-de-evidencia.md) — o selo na peça
