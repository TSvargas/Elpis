# Iluminação e leitura de forma, material e estado

> **Propósito**: preservar profundidade, reconhecimento e hierarquia visual
> entre temas e distâncias.
>
> **Confiança**: 0.95
>
> **Fonte**: shaders e capturas de `estacao-de-tratamento-3d`,
> `diagnostico-estrutural-3d` e `gemeo-digital-operacional` no Marketplace de
> Design, revisões `cbe4026` e `a873351`.
>
> **Validado em**: 13-12-2026

## Quando usar

Ao modelar e ao trocar de tema, acento ou câmera. Separe três perguntas. A forma
é legível? O material ajuda a distinguir as peças? O operador identifica qual
está selecionada e qual requer atenção? Teste nessa ordem.

## Implementação

1. **Forma.** Comece com material neutro e sem brilho. Fixe uma luz principal
   oblíqua que separe topo, frente e lateral. Use ambiente suficiente para ler o
   lado oposto. Em órbita, a luz da cena permanece estável. Calcule normal,
   direção da luz e direção do observador no mesmo espaço. Sob escala não
   uniforme use a inversa transposta da parte linear e normalize novamente.
2. **Apoio.** Confira onde cada torre, base ou eixo encontra seu suporte.
   Escureça moderadamente as reentrâncias e o contato. Sombreamento por vértice
   pode bastar na maquete. Se a profundidade ainda for ambígua, teste sombra
   direcional. Corrija viés e resolução se houver listras ou pés flutuando. Uma
   sombra jamais deve inventar o contato que falta na geometria.
3. **Material.** Concreto pede reflexo amplo e discreto. Metal precisa de
   highlight que acompanhe a curvatura. Uma faixa de luz na aresta de um chanfro
   revela espessura. Restrinja vidro, água e emissão à superfície correta.
   Verifique a peça em inclinação rasante e de frente.
4. **Separação.** Use contraluz ou Fresnel discreto na borda que se perde contra
   o fundo. Excesso fecha as cavidades e faz todas as peças brilharem por igual.
   Reserve o maior contraste local para a relação sob inspeção.
5. **Estado.** Leia tokens do DS efetivo após a folha carregar e atualize os
   uniforms quando o tema ou acento mudar. A cor semântica entra numa borda,
   anel ou sinal localizado. Diferencie seleção, gravidade e foco de teclado por
   forma e texto. Não deixe a seleção encobrir uma ocorrência crítica.

## Configuração por cena

| Sintoma                              | Experimento barato                                                                                                       | Critério de leitura                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| Crânio plano ou vazado demais        | Reduzir adição da nuvem, graduar sombra nas órbitas, verificar a profundidade da mandíbula                               | O arco e a abertura nasal continuam legíveis em perfil e três quartos   |
| Rotor parece um cilindro             | Conferir normais e torção das pás antes de elevar o especular                                                            | Os estágios e o mancal fixo se distinguem mesmo sem giro                |
| Fachada vibra no celular             | Medir `fwidth` da coordenada contínua antes de `fract`, suavizar com `smoothstep` e fundir o padrão na média à distância | Juntas, grades e ripas param de cintilar sem engrossar em excesso       |
| Pavimento translúcido esconde o alvo | Desenhar opacos primeiro, conferir profundidade e ordem dos transparentes, oferecer corte ou isolamento                  | É possível dizer em qual piso está o objeto e selecioná-lo corretamente |
| Acento da marca parece alarme        | Separar base, seleção e risco nos tokens e no texto                                                                      | O alerta continua identificável com outro acento ou sem cor             |

### Transparência e projeção

No efeito de pontos, adição controlada (`SRC_ALPHA, ONE`) pode revelar densidade
no escuro. No claro, experimente composição alfa convencional com traço mais
escuro. Evite acumular faces traseiras através de osso sólido. Restaure blend,
escrita de profundidade e máscara de cor antes dos próximos passes. Calcule IDs
sem modulação da luz. A transparência exibida e a regra de seleção precisam
concordar sobre o que está acessível.

## Exemplo de uso

Congele a mesma câmera na estação de tratamento. Observe primeiro o perímetro da
bacia e a passagem sobre a água. Aproxime até ver a junta do concreto, afaste
até a grade desaparecer suavemente e troque o tema. Se a passagem sumir, corrija
contraste e contato antes de acrescentar geometria. Repita com alerta e seleção
simultâneos no celular.

## Ver também

- [Modelagem e materiais](modelagem-e-materiais-3d.md)
- [Otimização e auditoria](otimizacao-e-auditoria-webgl2.md)
