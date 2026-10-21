# Knowledge Base (KB)

Repositório de conhecimento de primeira classe da Elpis. Organizado por domínio
— cada domínio é um diretório independente.

---

## Princípio de carregamento

KBs são carregadas **on-demand**, não upfront.

O fluxo de um agente ao consultar a KB:

1. Lê `_index.yaml` — verifica se o domínio existe e qual artefato é relevante
2. Lê `{dominio}/index.md` — escaneia apenas os headings (~20 linhas)
3. Carrega o arquivo específico (concept, pattern ou reference) que corresponde
   à tarefa
4. Não lê mais nada além do necessário

Nunca carregar um domínio inteiro. Nunca carregar KB antes de ter uma tarefa
concreta.

---

## Estrutura por domínio

Cada domínio segue o molde em `_template/`:

```
kb/{topico}/{subtopico}/
├── index.md            # porta de entrada: navegação, conceitos-chave, ordem de carregamento
├── quick-reference.md  # cheat sheet — resolve 80% das consultas (limite: 100 linhas)
├── concepts/           # modelos mentais e definições (limite: 150 linhas por arquivo)
└── patterns/           # receitas de execução (limite: 200 linhas por arquivo)
```

---

## Limites de tamanho (lei)

| Tipo                   | Limite     | Propósito                  |
| ---------------------- | ---------- | -------------------------- |
| `quick-reference.md`   | 100 linhas | Cheat sheet denso          |
| Arquivo em `concepts/` | 150 linhas | Modelo mental, não receita |
| Arquivo em `patterns/` | 200 linhas | Receita de execução        |
| `index.md`             | Sem limite | Mapa de navegação          |
| Reference              | Sem limite | Documentação de consulta   |

Arquivos que ultrapassam o limite devem ser divididos, não expandidos.

---

## Registry centralizado

`_index.yaml` é a fonte única de verdade sobre quais domínios e artefatos
existem.

- Atualizar `_index.yaml` **toda vez** que criar, modificar, ou arquivar um
  domínio
- Inclui: confidence por artefato, data de validação, agente primário por
  domínio, **`version`** (maturidade do domínio: v1 = base consciente,
  expandível)
- Contém `confidence_scale` — a rubrica canônica que define o que cada faixa de
  confidence significa (0.70–1.00)
- Contém **`pending_domains:`** — o registro de **débito de KB**: domínios que
  um agente declarou em `kb_domains` mas que ainda não existem. Explícito, nunca
  fingido; criar a KB salda o débito (sai de `pending_domains`)
- Permite ao agente decidir o que carregar sem abrir nenhum arquivo de KB

---

## Criando um novo domínio

Pela task `tasks/engenharia/criacao/criar-kb.md` (ou pelo workflow `criar-capacidade`),
que aplica `artefatos/diretriz-de-criacao.md`:

1. Copie `_template/` para `kb/{topico}/{subtopico}/`: o domínio é um subtópico
   registrado em `artefatos/topicos.yaml`, uma KB por subtópico.
2. Preencha a partir da fonte de verdade (OrisonOS, sistema de origem ou
   filebase): destile, cite a fonte na linha `**Fonte**:` do cabeçalho, não
   copie verbatim. Datas do texto em DD-MM-AAAA.
3. Registre o domínio em `_index.yaml` com `path: {topico}/{subtopico}`,
   `version: v1`, `validated`, `source`, `canon` e `primary_agent`, e salde o
   débito em `pending_domains`, se houver. A chave do domínio é o id do
   subtópico, único na Elpis.
4. Remova os comentários de instrução e rode
   `python3 scripts/engenharia/validar-ativos.py`.

Conhecimento de plataforma (independe de cliente) e aplicação num cliente são
domínios separados. Domínios só nascem quando há conteúdo real; `_index.yaml` é
a lista viva.
