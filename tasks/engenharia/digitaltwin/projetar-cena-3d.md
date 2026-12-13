---
id: projetar-cena-3d
version: v2
executor: chief
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [operador-design-3d]
requires_tasks: []
kb_domains: [digitaltwin, design]
effect: read
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Projetar cena 3D

Avalia se a decisão exige uma vista espacial. Entrega uma recomendação 2D, reuso
ou uma especificação de cena WebGL2 para operação ou demonstração.

Origem em `~/Orison/Tatico/marketplace-design/`, tag `3d`, revisões `446ecdb`,
`cbe4026` e `a873351`, e no estudo interno `digital-twin-orison` de 12-12-2026.

## Entradas

| Entrada                                                                                           | Origem              | Obrigatória |
| ------------------------------------------------------------------------------------------------- | ------------------- | ----------- |
| Ator, decisão e problema operacional ou demonstração pretendida                                   | Nobel ou Chief      | sim         |
| Cenários, fontes, limites de validade e alternativa 2D ou hipótese MOCK                           | Briefing            | sim         |
| DS padrão, superfície alvo e níveis de uso (`[1, 2, 3]`)                                          | Catálogo / briefing | sim         |
| Finalidade e destino (tela operacional, demo/mock comercial, marketplace `rascunho` ou instância) | Quem conduz         | sim         |

## Pré-condições

- Consultar `marketplace buscar <termos>` e `marketplace listar --tag 3d` antes
  de propor interface nova; se um produto da prateleira já resolve o problema,
  recomendar reuso ou adaptação em vez de duplicar.
- Rodar `python3 scripts/comercial/sincronizar-design-system.py --todos` para
  conferir que as normas locais dos DS (`orison` e `cursor`) estão em dia.
- Ler na KB `digitaltwin` os arquivos `concepts/gemeo-digital-e-decisao.md`,
  `patterns/selecionar-elementos-do-cenario.md`,
  `concepts/arquitetura-3d-web.md` e `concepts/modelagem-procedural-3d.md`.
  Consultar na KB `design` `concepts/custo-de-design.md` e, quando houver uso
  comercial (demo, mock, deck ou site), `patterns/usar-3d-em-pecas-e-demos.md`.
- Garantir que o uso de 3D responde a uma incerteza espacial real (ou, no
  comercial, a uma demonstração de capacidade que uma imagem 2D não explica no
  mesmo tempo); sem função decisória clara, devolver recomendação de interface
  2D.

## Execução

1. **Testar a necessidade.** Reconstituir uma ocorrência, outra parecida e uma
   exceção. Identificar observador, decisor, executor e verificador. Escolher o
   melhor comparador 2D, o erro grave, o denominador de acerto e a evidência que
   justificaria o 3D. Se a cena for dispensável, entregar a alternativa 2D e
   encerrar aqui. Em uso comercial, testar custo e reuso.
2. **Inventariar o mínimo.** Descrever alvo, partes confundíveis, relação
   espacial, unidades, coordenadas, vizinhos, caminhos e oclusões. Para cada
   elemento declarar se afeta cálculo, reconhecimento ou contexto. Vincular ID,
   origem, revisão, tempo, tolerância e condição de bloqueio. Distinguir
   observação, estimativa e hipótese. Declarar exclusões e autoridade.
3. **Escolher composição.** Comparar lista com volume simples antes de detalhar.
   Escolher planta, camadas, rede, inspeção, corte ou comparação de revisões
   conforme a ambiguidade. Especificar silhueta, encaixes, vazios, grupos móveis
   e detalhe em shader. Definir luz, contato e destaque por tema em
   `patterns/iluminacao-e-leitura-3d.md`. Descrever a vista inicial e a volta ao
   contexto em retrato e paisagem.
4. **Especificar interação.** Declarar pivôs, limites, presets, sentido de
   movimento e equivalente estático. Mapear ID em lista, cena e painel, seleção
   por teclado, mouse e dedo, âncoras e recuperação de alvo oculto. Prever
   leitura vencida entre seleção e confirmação, troca de domínio, proposta
   local, desfazer e retorno verificável quando autorizado.
5. **Fixar orçamento e prova.** Usar `patterns/otimizacao-e-auditoria-webgl2.md`
   para definir metas, modos, backend, fallback e matriz de DS, acento, tema,
   superfície e nível. Prever nível 1 guiado, bancada operacional e camada
   técnica. Para demo ou captura delimitar a evidência, o primeiro clique,
   enquadramento estático e custo em horas do Founder.

## Critérios de aceite

- [ ] Reuso, alternativa 2D, erro, indicador e critério de parada explícitos.
- [ ] Para 3D, inventário mínimo, fonte, validade, autoridade e hipótese claros.
- [ ] Para 3D, forma, luz, movimento, seleção e acesso sem arrasto definidos.
- [ ] Para 3D, orçamento, variantes, estado de falha e retorno de teste
      definidos.

## Saída

Responder ao Chief sem criar arquivo no repositório. Se bastar 2D, registrar a
justificativa e encerrar sem construção 3D. Caso contrário, entregar
especificação, caminho de reuso e plano de teste para
`tasks/engenharia/digitaltwin/construir-interface-3d.md`.

## Falhas conhecidas

| Falha                                      | Resposta                                                            |
| ------------------------------------------ | ------------------------------------------------------------------- |
| 3D proposto apenas por estética decorativa | Devolver alternativa 2D e citar `custo-de-design`                   |
| Referência contém marca/texto de terceiro  | Limpar domínio e rótulos antes do projeto                           |
| Cena excede orçamento de GPU no papel      | Substituir detalhe geométrico por `aMat` no shader ou SDF/Plexus    |
| Câmera sem plano para celular `390×844`    | Definir compensação de `aspect < 1` e barra inferior antes de codar |
