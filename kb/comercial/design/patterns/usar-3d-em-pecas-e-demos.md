# Usar 3D em peças, demos e mocks comerciais

> **Fonte**: `kb/engenharia/design-3d/`, coleção `tag: 3d` em
> `~/Orison/Tatico/marketplace-design/` (commits `446ecdb` e `cbe4026`),
> `kb/comercial/design/concepts/{custo-de-design,estagio-de-evidencia,narrativa}.md`
> e `kb/comercial/venda/concepts/mock-neutro.md`; decisão do Nobel em 09-12-2026.
>
> **Confiança**: 0.90 (Validado) · **Validado em**: 09-12-2026

## Papel desta ponte

A engenharia de cenas, motores WebGL2 e telas operacionais 3D vive em
`kb/engenharia/design-3d/` e `tasks/engenharia/design-3d/`, sob o
`operador-design-3d`. Este padrão define como o Comercial reaproveita e adapta
esse acervo em **demos consultivas**, **mocks neutros**, **propostas**,
**decks** e **sites** sem quebrar as regras de evidência, narrativa e custo de
design da Orison.

## Quando 3D ajuda (e quando atrapalha) no comercial

| Situação comercial | Decisão | Motivo |
| --- | --- | --- |
| Operação com física, ativos espaciais, plantas, redes ou fluxos encadeados | **Usar 3D (reuso primeiro)** | Mostra topologia + estado + ação em < 10 s, abrindo a conversa pela decisão |
| Problema puramente financeiro, cadastral ou de tabela simples | **Usar 2D** | 3D vira ruído visual e atrasa leitura de números |
| Decoração de capa, hero genérico ou animação sem dado decisório | **Recusar** | Contraria `custo-de-design.md` e a retirada do hero 3D na v4+ do DS |
| Conta sem problema qualificado pedindo cena customizada do zero | **Recusar / reusar prateleira** | Custo em horas do Founder antes de `testar-viabilidade` não se paga |

## Reuso primeiro: mapa comercial da prateleira `tag: 3d`

Antes de encomendar qualquer cena nova, executar `marketplace listar --tag 3d` e
avaliar se um dos quatro produtos prontos já comunica a capacidade com troca
mínima de domínio em instância separada (fora do marketplace, DC-GA-145):

| Produto (`tag: 3d`) | Narrativa comercial pronta | Vertical / caso típico |
| --- | --- | --- |
| `gemeo-digital-operacional` | Monitoramento espacial + Raio-X de equipamento ou prédio com ação imediata | Indústria, predial, energia, *utilities*, facilidades |
| `gestao-de-linhas-3d` | Fluxo contínuo, gargalo de célula, turno e simulação de ritmo em chão de fábrica | Manufatura, logística, expedição, linha de montagem |
| `diagnostico-estrutural-3d` | Inspeção volumétrica por camadas e zonas críticas em ativo complexo | Engenharia de ativos, manutenção preditiva, saúde/biomed |
| `microrrede-de-energia-3d` | Balanço entre geração, armazenamento, carga e tarifa ao longo das 24 h | Energia, agroindustrial, data center, operações distribuídas |

## Quatro formas seguras de usar 3D no comercial

1. **Demo ao vivo e mock neutro (descoberta e proposta).**
   - Abrir em **Nível 1** (modo guiado, uma ação por estado, sem jargão técnico
     e sem barra de telemetria WebGL) para manter foco na decisão do cliente;
     subir para **Nível 2** apenas se o interlocutor pedir visão de operador.
   - Manter visível o rótulo de estágio **`MOCK`** (dado sintético) ou
     **`CAPABILITY`** (função demonstrada, nunca efeito medido) e a faixa
     dourada de ambiente sintético do DS.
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
     e `≤ 18` draw calls, garantindo carregamento fluido no celular do decisor.
4. **Transição de demo comercial para instância de cliente.**
   - A instância de cliente nasce fora do marketplace após fechamento e
     delegação (`paid-first`). Só promover o estágio de `MOCK` para `LIVE` com
     loop em produção e direitos concedidos; `OUTCOME` exige baseline, janela,
     critério e validação (`concepts/estagio-de-evidencia.md`).

## Orçamento, handoff e divisão de gates

- **Custo em horas do Founder:** criar cena 3D inédita para pré-venda exige
  justificativa explícita em `testar-elemento-visual` (`revisor-design`). A
  preferência padrão é adaptar uma instância da tag `3d` existente.
- **Execução técnica (`engenharia/design-3d`):** o `operador-design-3d` executa
  `projetar-cena-3d`, `construir-interface-3d`, `otimizar-motor-3d` e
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
