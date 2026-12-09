# Modelagem procedural 3D

> **Propósito**: por que modelos 3D gerados por código caem no aspecto de
> "blocos de montar" ou "boneco simples" e o método de 3 camadas que produz
> silhueta arquitetônica, industrial e orgânica convincente sem pesar a GPU.
>
> **Confiança**: 0.95
>
> **Fonte**: iterações v1→v3 das 4 interfaces da tag `3d` em
> `~/Orison/Tatico/marketplace-design/` (commits `446ecdb` e `cbe4026`),
> cânones anatômicos de Loomis e técnicas WebGL2 de SDF + Plexus, validados em
> 09-12-2026.
>
> **Validado em**: 09-12-2026

---

## O problema que este conceito resolve

Geometria procedural ingênua falha por três razões recorrentes:

1. **Silhueta de caixa pura:** empilhar cubos e cilindros lisos cria aparência de
   brinquedo mesmo com boa iluminação.
2. **Cor semântica chapada:** pintar um ativo inteiro de azul ou vermelho saturado
   destrói a leitura de volume e material.
3. **Topologia de cilindro em formas orgânicas:** usar anéis horizontais e tubos
   separados para corpo humano ou órgãos produz um "boneco de arame" com juntas
   artificiais entre tronco, pescoço e braços.

---

## Os 4 pilares da modelagem procedural sofisticada

### 1. Hierarquia de três escalas (Macro × Meso × Micro)

Todo objeto 3D legível de longe e convincente de perto combina três escalas:

- **Macro (silhueta principal):** proporção correta, plataformas octogonais
  chanfradas (em vez de paralelepípedos retos), recuos (*setbacks*) em torres,
  telhados de duas águas ou *shed* (dente-de-serra) e cúpulas hemisféricas.
- **Meso (articulação funcional):** elementos que o olho reconhece de imediato —
  saia cônica e plataformas com guarda-corpos em torres, *pipe-racks* em 2 níveis,
  pórticos em U/H em linhas de máquinas, ponte rolante, cabos catenários entre
  torres de alta tensão, marquises em balanço, veículos com perfil *fastback*
  extrudado e unidades HVAC em rooftops.
- **Micro (detalhe em shader, custo zero de triângulos):** costuras de chapas
  metálicas, caixilhos de cortina de vidro e janelas acesas, grade de células
  fotovoltaicas e venezianas/aletas industriais resolvidos no fragment shader por
  atributo de material (`aMat`), somados a *Baked Vertex AO* (base 0.88× → topo
  1.04×).

### 2. Paleta arquitetônica + destaque cirúrgico

A base das maquetes usa **aço grafite / alumínio escuro** no tema escuro e
**porcelana / concreto acetinado** no tema claro. Estados (`normal`, `atenção`,
`crítico`, `selecionado`) não substituem o material por tinta opaca: aplicam
*tint* discreto (`14–26%`), *rim-light* Fresnel forte, arestas iluminadas,
faixas LED (`mat=6`) e halo/matriz luminosa no piso.

### 3. Formas orgânicas: SDF + Plexus + Espaço Negativo

Para anatomia e estruturas orgânicas, substituir lofts cilíndricos por:

- **Proporções canônicas (Loomis):** cabeça como unidade mestre; largura
  biacromial ≈ 2,0–2,3× largura craniana; têmporas planas e mandíbula em U com
  ângulo mandibular (nunca esfera oval).
- **Campo implícito SDF (`smin` polinomial):** fundir pescoço, trapézios,
  esternocleidomastoideos, tórax, peitoral, deltoides e braços numa única
  superfície contínua projetada por Newton — elimina costuras e tubos soltos.
- **Triangulação Plexus 3D por spatial hash:** amostrar pontos estocasticamente
  sobre a superfície e conectar k-vizinhos mais próximos em O(N), eliminando
  anéis regulares e produzindo estética de escaneamento LiDAR/CT.
- **Espaço negativo estrutural:** omitir pontos dentro de cavidades reais
  (órbitas oculares e abertura nasal piriforme) faz o cérebro reconhecer o
  crânio instantaneamente.
- **Blending aditivo no escuro (`SRC_ALPHA, ONE`):** áreas mais densas (coluna,
  pulmões, esterno) acumulam luminosidade radiográfica natural; no tema claro,
  `ONE_MINUS_SRC_ALPHA` em grafite técnico mantém contraste de prancha científica.

### 4. Separação estator × rotor (movimento estrutural na GPU)

Em máquinas rotativas (turbinas, bombas, eólicas), separar a malha estática
(carcaça, flanges, injetores) da malha móvel (spinner, eixo, mancais, pás
aerodinâmicas torcidas) e girar o rotor apenas via `uniform mat4 uModel` na GPU —
realismo mecânico imediato a custo zero de CPU.

---

## Relacionados

- [Arquitetura 3D na Web](arquitetura-3d-web.md) — estrutura de 7 arquivos e DS.
- [Modelagem e materiais 3D](../patterns/modelagem-e-materiais-3d.md) — primitivas e tabela `aMat`.
- [Otimização e auditoria WebGL2](../patterns/otimizacao-e-auditoria-webgl2.md) — limites de tris e draw calls.
