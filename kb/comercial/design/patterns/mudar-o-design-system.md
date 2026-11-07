# Mudar o design system

> **Propósito**: o caminho de uma mudança visual, do pedido à rodada de
> aprovação, ao código do DS e à KB, sem token nascer fora de decisão.
>
> **Confiança**: 0.85
>
> **Fonte**: instruções do repositório do DS (`~/Orison/Tatico/designSystem/`,
> `CLAUDE.md`, seções "Design norm" e "Commands"), o fluxo usado nas rodadas do
> v4 (06-11-2026) e `scripts/comercial/sincronizar-design-system.py`
>
> **Validado em**: 07-11-2026

---

## Quando usar

Sempre que alguém quiser um componente, padrão, ícone, cor, tamanho, movimento
ou peça que o DS v4.7 não tem, ou mudar um que tem. Correção que só alinha o
documento ao código não precisa de rodada: o código vence, e o `DESIGN.md` se
corrige.

---

## Passos

1. **Filtrar.** Rodar a `testar-elemento-visual`. ADIAR ou alternativa simples
   encerra aqui.
2. **Montar a rodada.** No repositório do DS, uma página em `exploracao/fusao/`
   com as opções lado a lado, usando o CSS real do site, cada opção com um
   código curto (como C1, C2) para o Nobel escolher.
3. **Decidir.** O Nobel escolhe item a item. Combinação de opções vale; a
   escolha dele é a decisão.
4. **Implementar.** Tokens em `src/tokens/`, site em `src/sections/` e o
   `DESIGN.md` com a nova regra, versão subida no `package.json`.
5. **Verificar.** `npm run verify` (as dez invariantes) e `npm run build`;
   conferir a página nos dois temas, em 1440 e 390 px.
6. **Registrar e commitar** no repositório do DS. O push é do Nobel.
7. **Atualizar a Elpis.** Rodar
   `python3 scripts/comercial/sincronizar-design-system.py --copiar`; se a
   mudança alterar uma regra destilada, corrigir o concept em delta, a
   quick-reference e a data de validação no `kb/_index.yaml`; validar com
   `python3 scripts/engenharia/validar-ativos.py`.

---

## Regras

- Nenhum token nasce sem rodada. Uma rodada fecha antes da próxima abrir.
- Crimson, peso 300, Cormorant, texto abaixo de 12 px e cor fora de token são
  recusados pelo verificador do DS; mudar isso é decisão do Nobel, não ajuste.
- A v3.0 vive só na tag `ds-v3.0`; nada dela volta sem decisão.
- O `revisor-design` não decide nem edita o DS: aplica os gates e propõe.

---

## Saída esperada

| Etapa   | Evidência                                       |
| ------- | ----------------------------------------------- |
| Filtro  | Veredito da `testar-elemento-visual`            |
| Decisão | Escolha do Nobel registrada na página da rodada |
| Código  | Commit no DS com `npm run verify` limpo         |
| Elpis   | Cópia igual à origem e validador em 0 erro      |

---

## Falhas comuns

| Falha                             | Resposta                      |
| --------------------------------- | ----------------------------- |
| Token novo direto no `tokens.css` | Voltar à rodada               |
| `DESIGN.md` mudado sem o código   | O código vence; alinhar       |
| Cópia da Elpis esquecida          | Rodar o script com `--copiar` |
| Concept citando valor antigo      | Delta no concept e na data    |

---

## Relacionados

- [Custo de design](../concepts/custo-de-design.md) — o gate que filtra
- [Identidade](../concepts/identidade.md) — o que a marca não faz
