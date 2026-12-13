# Otimização e auditoria WebGL2

> **Propósito**: reduzir o custo demonstrável de uma cena sem perder decisão,
> leitura ou interação e delimitar o que os testes provam.
>
> **Confiança**: 0.95
>
> **Fonte**: `AGENTS.md`, `produtos/_3d/cena.js` e motores da tag `3d` em
> `~/Orison/Tatico/marketplace-design/`, revisões `cbe4026` e `a873351`.
> Protocolo local em
> `~/.local/state/deep-research/digital-twin-orison/evidencias/`.
>
> **Validado em**: 13-12-2026

## Quando usar

Antes de polir, identifique o gargalo. Se o alvo já está legível e dentro do
orçamento, só mude o motor diante de erro reproduzível ou ganho mensurável. Fixe
o cenário, os dados, a semente, o enquadramento e a API pública. Use a mesma
máquina, navegador, backend, tamanho, DPR, DS, estado e movimento nos dois lados
da comparação. Registre revisões e repetições.

## O que medir

As metas de projeto da coleção são até 18 chamadas de desenho por quadro, 10.000
triângulos de geometria ou 4.000 pontos Plexus, pasta local até 260 KB e zero
requisição externa. Declare exceções e a unidade medida. Valide também as
dependências locais e o custo total de abrir a tela no destino.

| Medida             | Como separar                                                                                                                                                                                   |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Geometria          | Conte triângulos da malha uma vez, além de vértices, linhas e pontos por tipo. Em `TRIANGLES` divida índices ou vértices não indexados por três. Não aplique a regra a tiras, linhas ou pontos |
| Trabalho submetido | Instrumente `drawArrays`, `drawElements` e versões instanciadas por quadro e passe. Conte as instâncias e repetições de sombra, cor e seleção. VAOs e chamadas são grandezas distintas         |
| Memória e tráfego  | Some bytes de alocação ou envio em `bufferData` por alvo e fase, distinguindo reserva de carga. Separe `bufferSubData`, texturas e anexos de FBO. O total submetido não informa VRAM residente |
| Latência           | Separe montagem a frio, primeiro quadro útil, troca de domínio, arraste, clique e repouso. Declare janela e amostra. Informe mediana e p95 dos intervalos medidos, pausas e alocações          |
| Tamanho            | Some bytes dos arquivos, declare KB ou KiB e liste dependências à parte. Não confunda bytes de disco, transferência e custo em execução                                                        |

Delimite o início e o fim de cada render. Dois quadros de inicialização
agregados parecem o dobro do custo. No diagnóstico, o painel pode exibir
vértices. Confira a primitiva no desenho. No repouso, confirme que uma entrada
volta a provocar desenho e separa uma pausa deliberada de um travamento.

## Implementação conforme o gargalo

1. **Malha.** Reduza segmentos onde a curvatura já é indistinguível na câmera
   mais próxima. Preservar orifícios, espessura e juntas vale mais que dividir
   discos uniformemente. Confira contorno, sombras e picking em vários ângulos.
2. **Atributos.** O layout simples usa oito floats (32 B). O auxiliar
   `produtos/_3d/cena.js` empacota posição `float32×3`, normal `snorm16×3`,
   material `int16` e sombra `float32` em 24 B. Confira stride, offset,
   normalização e a declaração GLSL. Formatos menores exigem teste de precisão e
   caminho compatível em dispositivos sem o tipo usado na autoria.
3. **Índices.** Elimine duplicatas apenas entre tuplas idênticas depois da
   quantização. Verifique igualdade completa em colisões de hash. Preserve
   normais, material, sombra e costuras. Remapeie todos os índices e offsets em
   bytes. Use `Uint16Array` com `UNSIGNED_SHORT` dentro do limite do lote (o
   auxiliar usa menos de 65.535 entradas). Acima dele use `Uint32Array` com
   `UNSIGNED_INT`.
4. **Chamadas.** Agrupe estáticos e fluxos com programa e estado compatíveis.
   Uma faixa por objeto preserva seleção. Um índice de fluxo pode escolher cor e
   velocidade em uniforms dentro do limite do dispositivo. Separe partes móveis,
   materiais transparentes e passes que exigem ordem própria.
5. **Fragmentos.** Compare área preenchida, transparência acumulada e custo de
   shader antes de trocar triângulos por cálculos. Teste `fwidth` para linhas
   finas. Em sombras estáticas, experimente mapa de `1024²` ou `768²` compacto e
   PCF com quatro amostras. Invalide ao mudar luz, projeção da sombra, geometria
   relevante ou contexto. Alocar seleção só no primeiro uso reduz o custo
   inicial e pede medição da latência desse clique.
6. **Loop.** Reaproveite matrizes e buffers. Redesenhe quadros estáticos apenas
   quando houver mudança. Suspenda animação em aba oculta, fora da área visível
   e em prévias inativas. No celular suspenda o ambiente após 20 s sem entrada e
   retome na interação, respeitando movimento reduzido. Cancele callbacks
   duplicados e restaure o relógio ao voltar.
7. **Resolução.** Um ponto de partida é limitar DPR a 1,75 no desktop e 1,5 no
   celular. Se houver lentidão persistente, experimente reduzir resolução
   durante movimento e restaurar nitidez ao estabilizar. Use janelas diferentes
   de queda e recuperação para evitar oscilação. Reconfira picking e texto.
   `powerPreference` é uma preferência. Nunca deduza consumo elétrico dela.

### Exemplos de escolha

Na válvula, os 16 B reúnem posição em três floats, normal em três bytes
normalizados e um byte de material. No diagnóstico, o motor escolhe
`Float16Array` quando disponível e mantém alternativa `Float32Array` para os
atributos compatíveis. Inspecione a declaração do atributo e repita o teste de
proximidade. Um scanner de linhas pode dispensar o mapa de sombras. Uma mudança
que reduz o upload com as mesmas chamadas pode valer a pena se a leitura e a
latência continuarem adequadas.

## Auditoria reproduzível

- Rode os gates do catálogo. Abra pelo marketplace em HTTP local. Registre
  backend, URL, viewport, DPR, entrada e estado efetivamente selecionado. Colete
  erros JS, rede, compilação e link GLSL, recursos de framebuffer e erros GL.
  Confirme pixels úteis. Um canvas vazio também pode ter zero erros.
- Cruze DS e acentos válidos do catálogo, temas, superfícies (`1440×900` e
  `390×844`) e níveis declarados. Exercite domínios e estados críticos. Espere
  folha, fonte, dimensões, primeiro desenho e estado final observáveis.
  Inspecione também o primeiro quadro após a troca. Não dependa só de espera
  fixa.
- Meça overflow do documento e dos painéis, rótulos, área de toque, conectores e
  colisões. Inspecione silhueta, contraste e estado real nas capturas. Guarde
  PNGs, medições e scripts de sessão fora do git. Informe separadamente o que
  foi automatizado e o que recebeu inspeção visual.
- Faça os caminhos inversos lista e cena. Teste toque deslocado, tremor abaixo
  do limiar, arraste, pinça, teclado, foco, restauração, dado vencido, troca de
  revisão, simulação e desfazer. Compare dois quadros em movimento reduzido.
  Espere além de 20 s no celular e teste retomada.
- Force abertura sem WebGL2 e execute a tarefa por lista e Canvas 2D. Simule
  perda e restauração quando disponível. Interrompa o loop na perda, trate
  `webglcontextlost` e recrie programas, buffers, texturas e FBOs em
  `webglcontextrestored`. Confirme seleção, novo desenho e nova interação sem
  listeners duplicados. Se necessário use outro canvas para o fallback.
- Relate passou, falhou ou não executado por teste. SwiftShader comprova o
  comportamento observado no renderizador por software. FPS em aparelho físico,
  bateria, compreensão, adoção e resultado exigem provas próprias.

## Ver também

- [Movimento e interação](movimentacao-e-interatividade-3d.md)
- [Luz e materiais](iluminacao-e-leitura-3d.md)
- [Auditar interface 3D](../../../../tasks/engenharia/digitaltwin/auditar-interface-3d.md)
