# Selecionar os elementos do cenário

> **Propósito**: transformar uma decisão em objetos, relações e restrições
> verificáveis antes de investir na forma.
>
> **Confiança**: 0.90
>
> **Fonte**: seções de cenário, regras e hipóteses dos `produto.md` da tag `3d`
> em `~/Orison/Tatico/marketplace-design/`, revisão `a873351`, e estudo interno
> `digital-twin-orison` de 12-12-2026.
>
> **Validado em**: 13-12-2026

## Quando usar

Antes de construir, adaptar ou ampliar uma cena. Consulte `marketplace buscar` e
`marketplace listar --tag 3d`. Compare a decisão e as relações que o produto
preserva. Dois galpões visualmente semelhantes podem exigir modelos de dados
distintos. Uma esteira e um trajeto entre andares podem compartilhar a mesma
regra de continuidade.

## Implementação

1. Reconstitua com o ator um caso encerrado, um parecido com desfecho diferente
   e uma exceção. Delimite evento inicial, escolha, quem decide, efeito que se
   espera observar e o que fica de fora. Em MOCK identifique as suposições.
2. Liste o alvo, as partes confundíveis, os vizinhos que limitam a escolha, as
   conexões permitidas, as barreiras e o destino. Anote o erro que a retirada de
   cada elemento provocaria. Remova primeiro o que ninguém precisa localizar,
   comparar, evitar ou usar como referência.
3. Construa a melhor lista, planta, grafo ou corte cotado. Só então monte
   volumes simples. Peça a outra pessoa que indique o bloqueio, o sentido, o
   pavimento e a alternativa válida sem instrução sobre a câmera. Se o 2D
   bastar, encerre.
4. Fixe uma vista inicial que exponha a dúvida, um corte para medir, um caminho
   para isolar o alvo e uma volta ao contexto. Detalhe a forma só depois de
   validar posição, orientação, continuidade e oclusão nas duas superfícies.

## Configuração dos elementos

| Papel          | O que guardar                                                                          | Teste de exclusão                                                      |
| -------------- | -------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| Cálculo        | Medidas, eixos, seção, hierarquia, conexões, unidade, revisão, tolerância e restrições | Mudar o zoom ou afastar andares não altera o valor calculado           |
| Reconhecimento | Silhueta, lado, suporte, encaixe, rótulo, âncora e ID                                  | A pessoa distingue duas peças vizinhas sem depender da cor             |
| Contexto       | Piso, entorno, marco de escala e percurso até o alvo                                   | Ocultar o entorno preserva a decisão e permite recuperar a orientação  |
| Estado         | Observação com fonte, validade, incerteza e hipótese separada                          | Trocar de cenário ou vencer a leitura invalida a proposta incompatível |

Use o mesmo inventário para gerar geometria e comparador. Mantenha a
transformação visual de inspeção separada das coordenadas do cálculo. Registre
aproximações. Um envelope que ignora suportes só prova folga dentro daquele
modelo. Se a margem estiver dentro da incerteza, devolva para conferência.

### Escolher a representação

Repita módulos paramétricos para fileiras e pilhas. Em esteiras e tubos, varra
uma seção ao longo de um caminho e confira a continuidade das junções. Em um
modelo recebido, conserve o original e simplifique uma cópia para exibição.
Confira um marco de escala, um de orientação e um de altura. Compare os mesmos
pontos na origem, no cálculo e no desenho. Se alguma referência divergir,
suspenda conclusões métricas até reconciliar o vínculo.

## Exemplos de uso na coleção

As linhas são hipóteses de ensaio. Obtenha o contrato vigente com
`marketplace mostrar ID --json`. Os nomes abaixo apontam para os produtos da tag
`3d` e o comparador explicita o que poderia dispensar a cena.

| Produto                   | O que precisa ficar legível                                         | Contraprova e erro a observar                                                                               |
| ------------------------- | ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Coordenação de obra       | Revisão, eixo, pavimento, seção de viga, duto e vizinhos            | Corte com cotas e lista de conflitos. Conferir se o desvio cria outra interferência ou usa revisão superada |
| Pátio de contêineres      | Baia, fila, altura, bloqueadores, vagas e janelas                   | Sequência em tabela. Contar remanejamentos evitáveis por retirada sem violar a ordem                        |
| Conexões de bagagem       | Lote, leitura, desvio, níveis, junção, fila e doca                  | Diagrama de rede com prazos. Contar trocas de ramal onde há cruzamento sem junção                           |
| Logística hospitalar      | Cadeira, leitura válida, disponibilidade, andar, elevador e destino | Lista por percurso. Contar buscas improdutivas e tempo até coleta confirmada                                |
| Gêmeo digital operacional | Ativo, setor, dependência, alerta e cenário                         | Árvore e planta. Trocar de cenário e detectar ID antigo no inspetor                                         |
| Planta interativa         | Ambientes, passagens e equipamentos adjacentes                      | Planta baixa. Encontrar a sala sem confundir a estação atrás da parede                                      |
| Gestão de linhas          | Estações, alimentação, saída e acúmulo por linha                    | Fluxograma e série do turno. Distinguir fila local de outra linha                                           |
| Estação de tratamento     | Setores, tanques, bombas e percurso conectado                       | Fluxograma de etapas. Conferir setor e sentido no painel                                                    |
| Energia solar residencial | Planos do telhado, orientação, módulos, inversor e circuitos        | Diagrama unifilar. Identificar a fonte do circuito sem depender da fachada                                  |
| Microrrede de energia     | Fontes, carga, armazenamento, hora e sentido                        | Diagrama e curva horária. Separar distância ilustrativa de conexão e sentido real                           |
| Estação de drone          | Base, trechos ordenados, diferenças de altura e área fictícia       | Mapa e perfil do terreno. Conferir correspondência entre ponto e trecho na simulação                        |
| Inspeção de válvula       | Corpo, curva, volante, encaixe e ponto de interesse                 | Vista explodida e planta. Distinguir parte móvel e localização da ocorrência                                |
| Turbina eólica            | Torre, nacele, cubo, pás e pontos monitorados                       | Esquema frontal e lista. Reconhecer a peça com rotor parado                                                 |
| Diagnóstico estrutural    | Região, lado e camada do torso ou estágio, eixo e apoio da turbina  | Corte e lista de achados. Alternar camadas e domínio sem herdar marcadores. Uso ilustrativo                 |

### Um caso completo

A equipe vê duas cadeiras livres. A de menor distância em projeção fica em outro
piso. Modele os trechos percorríveis e a ligação por elevador. Derive distância
e tempo da rota admissível. Afaste visualmente os pisos e confira se a ordem da
lista continua igual. Faça a leitura da primeira vencer entre a seleção e a
proposta. O pedido simulado deve ser bloqueado com motivo visível. Restaure a
referência, escolha uma opção válida, proponha e desfaça. Repita só pela lista.
Se um corredor e um piso bastarem, retire a cena.

### Contraprova de vizinhança

Use `coordenacao-de-obra-3d/dados.js`, caso sintético `INT-014`, revisão `R08`,
ajuste zero. O duto `DT-01` intercepta a viga `V-302` em 150 mm. A opção A
atinge os 50 mm pedidos contra a viga, mas cria interseção de 84 mm com `AG-01`.
A proposta fica bloqueada. A opção B mantém 60 mm na viga e 56 mm no vizinho.
Confirme também o forro, a revisão e a validade. Mesmo quando admissível, a
opção gera apenas uma proposta MOCK para revisão.

Esse caso detecta um erro que o enquadramento perfeito do par isolado pode
esconder. Mostre o vizinho limitante na lista e ofereça a volta do corte ao
conjunto. Faça o dado vencer depois da escolha B e verifique o novo bloqueio.

## Ver também

- [Gêmeo digital e decisão](../concepts/gemeo-digital-e-decisao.md)
- [Arquitetura de uma tela](../concepts/arquitetura-3d-web.md)
- [Modelagem e materiais](modelagem-e-materiais-3d.md)
