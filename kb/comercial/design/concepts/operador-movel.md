# Operador móvel

> **Propósito**: por que a interface que o operador de PME usa no celular é
> julgada pelo custo de adoção e de erro, como testá-la e por que nenhum tamanho
> novo é fixado antes do teste.
>
> **Confiança**: 0.75
>
> **Fonte**: `~/Palantir/conversao/dr-09.md`, F-GC-09-07, DC-GC-09-010,
> PG-GC-09-03 e HP-GC-09-004 (Bloco II, FECHADA em 29-10-2026 por aprovação
> Founder após adversarial Opus; captura de 29-10-2026)
>
> **Validado em**: 30-10-2026

---

## Visão geral

O operador decide a adoption (DR-04). Uma interface operacional que ele não lê
no celular, sob a luz e o tempo reais do trabalho, custa erro e abandono,
qualquer que seja a qualidade visual dela. A DR-09 trata a tipografia e a
densidade como custo de adoção, não como gosto, e não declara violação de WCAG
por inferência. O caminho é testar com operador e aparelho reais e, se falhar,
flexibilizar a escala por contexto e acessibilidade. O Blueprint da Palantir se
declara "not a mobile-first UI toolkit": a referência dela não resolve o
problema da Orison.

Linguagem: operator, adoption e outcome são CANDIDATO no Léxico.

---

## O conceito

### O finding

**F-GC-09-07:** os tokens Orison de 11, 9 e 8 px podem pesar no mobile e na
execução do operador. A avaliação é custo de adoção e de erro, não juízo de
gosto, e não é violação WCAG automaticamente provada.

### A decisão

**DC-GC-09-010 · Mobile Operator Adoption Gate** (ADAPTAR · ADICIONAR): testar
tipografia, densidade, labels, interação e risco no smartphone do operador, sem
fixar arbitrariamente tamanhos novos. Se falhar, flexibilizar a escala por
contexto e acessibilidade.

### PG-GC-09-03 · Mobile Operator Adoption Gate

Seis perguntas, resumidas: qual aparelho, viewport e contexto real de uso do
operador de PME brasileira; ele lê body, label, micro e a consequência da Action
sem zoom forçado; encontra status, tier e o botão certo sem explicação longa;
completa a tarefa, reconhece falha, revisa e interrompe ação de risco; há touch
targets e foco claros, contraste, redundância não cromática e resposta a reduced
motion; erros, tempo, tentativas e atrito ficam registrados, sem benchmark
universal inventado. Falha: revisar tipo, hierarquia, contraste e interação por
contexto; nenhum tamanho canônico novo é fixado agora. Execução em
`tasks/comercial/design/testar-interface.md`, ao lado do PG-GC-09-01.

### A hipótese (não executada)

**HP-GC-09-004:** ajuste contextual de corpo e label no mobile melhora a
conclusão da tarefa; observar antes e depois, aparelho e papel do usuário.

### Insumo do KIT-09 (não adjudicado)

Hipótese operacional C do KIT: o critério do teste é o operador completar a
tarefa, identificar o risco, consentir ou rejeitar a Action e ler a falha sem
confusão nem zoom obrigatório, com variações realistas de iluminação e viewport.

---

## Na Elpis

Leitura da conversão, não da fonte. **Observação sobre a origem:** os tokens de
11, 9 e 8 px que a DR-09 e o KIT-09 citam não são os do repositório do DS. O KIT
cita como fonte a página "Design System Orison" do Notion. O `orisonDesign.md`
v3.0 (`~/Orison/Tatico/designSystem/`, commit `3ac95ae` de 10-08-2026) fixa piso
de 12 px, prosa a 16 px, alvo de toque de 44 px e rampa de texto que não encolhe
a 360 px, e descreve a v2.0 que substituiu com os valores pequenos. Decisão do
Nobel em 30-10-2026: a baseline revisável da Elpis é a v3.0 do repositório, com
a variante grafite como alternativa registrada
(`references/baseline-orison.md`); o texto da DR fica como está. O gate continua
valendo inteiro: piso tipográfico não é teste com operador, e nenhum dos
documentos testou o celular de um operador de PME.

---

## Referência rápida

| Pergunta                      | Resposta                        |
| ----------------------------- | ------------------------------- |
| Texto pequeno viola WCAG?     | Não se infere; mede-se o uso    |
| Fixar um tamanho novo agora?  | Não; flexibilizar por contexto  |
| Quem diz se a tela serve?     | O teste com operador e aparelho |
| O que registrar no teste?     | Erros, tempo, tentativas        |
| O Blueprint resolve o mobile? | Não; é desktop-first declarado  |

---

## Relacionados

- [Três camadas](tres-camadas.md) — status e tier legíveis
- [Custo de design](custo-de-design.md) — design como custo de adoption
- `kb/campo/implantacao/concepts/adoption.md` — o operador e a adoption
