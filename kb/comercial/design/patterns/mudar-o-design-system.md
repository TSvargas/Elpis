# Mudar o design system

> **Propósito**: levar mudança visual da proposta à decisão no DS, ao código, ao
> catálogo, à cópia na Elpis e ao tema do ambiente.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Orison/Tatico/marketplace-design/README.md` e `catalog.json`,
> `sistemas/cursor/docs/rodadas.md` (R01 e R02),
> `~/Orison/Tatico/marketplace-design/sistemas/orison/docs/fusao-palantir.md` (F17),
> `~/dotfiles/docs/theme.md` e `scripts/comercial/sincronizar-design-system.py`.
>
> **Validado em**: 28-11-2026

## Quando usar

Quando faltar ou mudar componente, padrão, ícone, cor, tamanho, movimento ou
peça no DS escolhido para a superfície. Identifique id, versão e repositório
pelo catálogo: o Orison 4.9.0 é padrão institucional; cursor 1.1.0 atende as
superfícies técnicas escolhidas. Correção documental para alinhar ao código não
inventa decisão visual: o código vence, e a divergência fica registrada.

## Passos

1. **Filtrar e identificar.** Rodar `testar-elemento-visual` contra a norma
   sincronizada do sistema escolhido. ADIAR ou alternativa simples encerra.
2. **Montar rodada no DS.** Abrir página HTML no repositório do sistema, com CSS
   real, opções comparáveis e códigos curtos, recomendada A. No Orison, seguir
   `exploracao/fusao/`; no cursor, `exploracao/` e `docs/rodadas.md`. Para
   sistema novo, captura com evidência e uma rodada geral única antes de
   implementar, conforme `tasks/engenharia/criacao/abstrair-design-system.md`.
3. **Decidir.** O Nobel escolhe e a escolha fica no registro do DS. Não declarar
   aprovação por captura, implementação ou teste. Decisão derivada de pedido já
   autorizado fica rastreável, como F17 e R02; não inventar votação.
4. **Implementar na origem.** Tokens, movimento, unidades e `DESIGN.md`
   acompanham a decisão. Atualizar versão no pacote e no `catalog.json`. Logo
   v3: "Orison" em Geist 500, O maiúsculo; descritor "AI Engineering" nos usos
   previstos; arquivos em `~/Orison/Tatico/logos/v3/`. F17 preserva o design
   Orison; acentos laranja, azul e verde pertencem à norma cursor.
5. **Verificar.** No DS, `npm run verify`, export DTCG por
   `npm run tokens:export` e `npm run build`. Conferir ambos os temas, acentos
   existentes, 1440 e 390 px, movimento reduzido e `dist/showcase.html` sem
   rede. A contagem de invariantes vem do verificador daquele sistema.
6. **Registrar.** Guardar decisões e evidência no DS. Commit e publicação seguem
   a autorização daquela execução; esta receita não autoriza push.
7. **Sincronizar Elpis.** Rodar
   `python3 scripts/comercial/sincronizar-design-system.py --todos --copiar`,
   depois `--todos`. Atualizar por delta conceitos, referência rápida e índice;
   `python3 scripts/engenharia/validar-ativos.py` confere a consistência.
8. **Atualizar tema, com escopo no dotfiles.** Sistema novo entra em
   `theme/temas.toml` com `ds` e `acento`, quando houver. `theme/gerar.py` lê os
   tokens pelo catálogo; `theme --gerar` regenera e reaplica, e
   `theme --conferir` detecta paleta obsoleta. Não copiar cores manualmente.

## Regras e evidência

Uma rodada fecha antes da próxima. Valores novos exigem decisão; regras
específicas de tipografia, cor e movimento vêm do DS selecionado, sem impor as
do Orison ao cursor. O revisor só aplica gates e propõe; não muda o DS, o tema
nem a identidade institucional.

| Etapa    | Evidência                                         |
| -------- | ------------------------------------------------- |
| Filtro   | Veredito da `testar-elemento-visual`, id e versão |
| Decisão  | Registro do Nobel no DS                           |
| Código   | Gates do sistema e inspeção da vitrine            |
| Elpis    | Cópias iguais à origem e validador                |
| Ambiente | Entrada em `temas.toml` e paletas conferidas      |

## Falhas comuns

| Falha                                     | Resposta                                  |
| ----------------------------------------- | ----------------------------------------- |
| Token sem decisão                         | Voltar à rodada                           |
| Norma divergente do código                | Registrar e alinhar o documento na origem |
| Cópia da Elpis obsoleta                   | Script com `--copiar`, depois conferência |
| Cursor julgado por regra cromática Orison | Reabrir contra seu DS e acento            |
| Paleta digitada no consumidor             | Consumir tokens e gerar pelo catálogo     |

## Relacionados

- [Custo de design](../concepts/custo-de-design.md) — filtro de necessidade.
- [Catálogo](../concepts/catalogo-de-sistemas.md) — escolha por superfície.
