# Modelagem procedural 3D

> **Propósito**: decidir o que precisa de geometria, articulação ou superfície
> para ser reconhecido em mais de uma vista.
>
> **Confiança**: 0.95
>
> **Fonte**: contratos, `AGENTS.md` e motores da coleção `3d` em
> `~/Orison/Tatico/marketplace-design/`, revisões `446ecdb`, `cbe4026` e
> `a873351`.
>
> **Validado em**: 13-12-2026

---

## O problema que este conceito resolve

Geometria procedural ingênua falha por três razões recorrentes:

1. **Silhueta de caixa pura:** empilhar cubos e cilindros lisos cria aparência
   de brinquedo mesmo com boa iluminação.
2. **Cor semântica chapada:** pintar um ativo inteiro de azul ou vermelho
   saturado destrói a leitura de volume e material.
3. **Topologia de cilindro em formas orgânicas:** usar anéis horizontais e tubos
   separados para corpo humano ou órgãos produz um "boneco de arame" com juntas
   artificiais entre tronco, pescoço e braços.

---

## Forma, apoio e movimento

Na câmera inicial, esconda cor, rótulos e efeitos. Verifique a silhueta de
frente, em perfil e três quartos. Um vazio entre peças é tão informativo quanto
uma face. Aproxime e inspecione encaixes. Se o modelo só funciona na captura
frontal, corrija a forma antes de iluminar.

### 1. Hierarquia de três escalas (Macro × Meso × Micro)

Todo objeto 3D legível de longe e convincente de perto combina três escalas:

- **Macro (silhueta principal):** proporção correta, plataformas octogonais
  chanfradas (em vez de paralelepípedos retos), recuos (_setbacks_) em torres,
  telhados de duas águas ou _shed_ (dente-de-serra) e cúpulas hemisféricas.
- **Meso (articulação funcional):** elementos que o olho reconhece de imediato —
  saia cônica e plataformas com guarda-corpos em torres, _pipe-racks_ em 2
  níveis, pórticos em U/H em linhas de máquinas, ponte rolante, cabos catenários
  entre torres de alta tensão, marquises em balanço, veículos com perfil
  _fastback_ extrudado e unidades HVAC em rooftops.
- **Micro.** Resolva costuras, caixilhos, grades e aletas no shader se não
  alterarem o contorno. Isso poupa triângulos e custa trabalho por fragmento.
  Reserve malha para detalhes que mudam perfil, sombra, contato ou seleção.

### 2. Base e destaque

Use grafite e metal acetinado no escuro, concreto claro e metal no claro, a
partir dos tokens. Reserve borda, brilho ou halo local para estado e seleção.
Leia o [padrão de iluminação](../patterns/iluminacao-e-leitura-3d.md) antes de
aumentar a saturação. Um alerta deve deixar visíveis as juntas que localizam a
peça.

### 3. Continuidade orgânica e cavidades

Use a cabeça como referência de proporção visual no torso ilustrativo. Um campo
de distância (SDF) com união suave pode ligar pescoço, trapézio, peitoral,
deltoide e braço. Reserve superfícies separadas para estruturas que precisam de
isolamento. Uma rede local de vizinhos (Plexus) comunica densidade e orientação.
Sozinha, ela deixa pontes indevidas sobre os vazios.

No crânio, modele calota, têmporas e face por seções que mudam de largura e
profundidade. Esculpa órbitas e abertura nasal com paredes internas. Ligue os
arcos zigomáticos, dê espessura à mandíbula em U e assente a base sobre a coluna
cervical. Confira o perfil, os dentes em escala e a ligação com a nuca. Preserve
a leitura das costelas à frente dos pulmões. Todo o modelo é sintético e
ilustrativo, sem validade anatômica para uso clínico.

### 4. Apoios fixos e peças móveis

Desenhe o eixo e os apoios antes das carenagens. Na turbina industrial da
coleção, o acoplamento flangeado dá a referência de contagem. Quatro estágios de
discos e pás torcidas crescem ao longo do eixo. Carcaças dos mancais, suportes e
base ficam fixos. Eixo, cubos, discos e pás acompanham o rotor. Na eólica,
confira a união das pás ao cubo e a orientação da nacele. Na válvula
ilustrativa, só o volante acompanha o giro.

Aplique uma transformação por grupo móvel em torno do pivô local. Use o mesmo
referencial em render, seleção e âncoras móveis. Teste a posição de repouso e um
quarto de volta. Se um suporte acompanha a peça ou um ponto escapa da
superfície, reveja a hierarquia e a ordem das matrizes.

---

## Relacionados

- [Arquitetura 3D na Web](arquitetura-3d-web.md) — estrutura de 7 arquivos e DS.
- [Modelagem e materiais 3D](../patterns/modelagem-e-materiais-3d.md) —
  primitivas e tabela `aMat`.
- [Otimização e auditoria WebGL2](../patterns/otimizacao-e-auditoria-webgl2.md)
  — limites de tris e draw calls.
