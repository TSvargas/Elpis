# Digital Twin e interfaces 3D · referência rápida

> **Fonte**: coleção `3d` em `~/Orison/Tatico/marketplace-design/`, revisões
> `446ecdb`, `cbe4026` e `a873351`. [Índice](index.md).
>
> **Validado em**: 13-12-2026

## Antes do código

1. Quem escolhe o quê? Qual erro se torna mais provável sem a cena? Compare com
   a melhor lista, planta, corte ou diagrama. Em empate use 2D.
2. Consulte `marketplace listar --tag 3d` e `marketplace mostrar ID --json`.
   Reuse pela decisão. A chave da coleção Digital Twin continua `3d`.
3. Liste alvo, partes, vizinhos, conexão, obstrução, nível e destino. Separe
   forma de cálculo, reconhecimento e contexto. Confira IDs, unidade, revisão,
   origem, validade e incerteza. Comece pelo
   [cenário](patterns/selecionar-elementos-do-cenario.md).
4. Mantenha referência, hipótese e seleção separadas. Bloqueie proposta com dado
   vencido ou substituído. Em `MOCK` use apenas simulação local reversível. A
   sincronização real exige vínculo conferido com a fonte e a conta.

## Durante a construção

- **Forma.** Silhueta e proporção, depois apoio e encaixe, por fim textura.
  Confira perfil, três quartos e vazios. Separe peças móveis das fixas.
- **Luz.** Teste material neutro, contato e contraste nos dois temas. Reserve
  cor semântica para sinais locais com texto. Filtre padrões finos à distância.
- **Movimento.** Comunique direção e estado. Ofereça a mesma leitura em pausa.
  Câmera recuperável e foco solicitado. Em movimento reduzido, quadro estável.
- **Interação.** Mesmo ID em lista, corte, cena e inspetor. Teclado e clique
  simples sem arrasto. Pinos HTML sem colisão desde o primeiro quadro. Limiar de
  arrasto de 10 px no toque e 3 px no mouse. Raio de 22 px no dedo.
- **Montagem.** Resolva `_ds` e `_3d/cena.js` quando declarado. Sem rede
  externa. Mantenha o nível guiado, o operacional e a camada técnica nas
  superfícies declaradas. Só as formas necessárias seguem para a instância
  autorizada.

## Antes de encerrar

- Metas de projeto de até 18 chamadas por quadro, 10 mil triângulos de malha ou
  4 mil pontos Plexus e pasta até 260 KB. Separe passes, uploads e memória. Meça
  antes e depois com o mesmo backend e o mesmo estado.
- Rode `marketplace verificar --produtos`, `marketplace construir` e
  `marketplace verificar` na atualização autorizada. Verifique a tela pelo
  catálogo nos DS, acentos, temas, níveis, desktop e celular.
- Teste seleção pelos dois caminhos, gestos, inatividade móvel por 20 s e
  retomada, movimento reduzido, perda e restauração do contexto, fallback 2D,
  vencimento, simulação e desfazer. Capturas fora do git.
- Separe contrato, render, fluxo, aprovação visual, adoção e resultado. A
  técnica de [comparação com 2D](concepts/gemeo-digital-e-decisao.md) mede o
  valor adicional da cena. Nova rodada precisa de um erro ou ganho observável.

## Execução

O `operador-design-3d` usa `projetar-cena-3d`, `construir-interface-3d`,
`otimizar-motor-3d` e `auditar-interface-3d` em `tasks/engenharia/digitaltwin/`.
Para demos e peças consulte a
[ponte comercial](../../comercial/design/patterns/usar-3d-em-pecas-e-demos.md).
