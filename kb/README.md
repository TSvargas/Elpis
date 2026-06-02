# Knowledge Base (KB)

Repositório de conhecimento de primeira classe da Elpis.
Organizado por domínio — cada domínio é um diretório independente.

---

## Princípio de carregamento

KBs são carregadas **on-demand**, não upfront.

O fluxo de um agente ao consultar a KB:

1. Lê `_index.yaml` — verifica se o domínio existe e qual artefato é relevante
2. Lê `{dominio}/index.md` — escaneia apenas os headings (~20 linhas)
3. Carrega o arquivo específico (concept ou pattern) que corresponde à tarefa
4. Não lê mais nada além do necessário

Nunca carregar um domínio inteiro. Nunca carregar KB antes de ter uma tarefa concreta.

---

## Estrutura por domínio

Cada domínio segue o molde em `_template/`:

```
kb/{dominio}/
├── index.md            # porta de entrada: navegação, conceitos-chave, ordem de carregamento
├── quick-reference.md  # cheat sheet — resolve 80% das consultas (limite: 100 linhas)
├── concepts/           # modelos mentais e definições (limite: 150 linhas por arquivo)
└── patterns/           # receitas de execução (limite: 200 linhas por arquivo)
```

---

## Limites de tamanho (lei)

| Tipo | Limite | Propósito |
|------|--------|-----------|
| `quick-reference.md` | 100 linhas | Cheat sheet denso |
| Arquivo em `concepts/` | 150 linhas | Modelo mental, não receita |
| Arquivo em `patterns/` | 200 linhas | Receita de execução |
| `index.md` | Sem limite | Mapa de navegação |

Arquivos que ultrapassam o limite devem ser divididos, não expandidos.

---

## Registry centralizado

`_index.yaml` é a fonte única de verdade sobre quais domínios e artefatos existem.

- Atualizar `_index.yaml` **toda vez** que criar, modificar, ou arquivar um domínio
- Inclui: confidence por artefato, data de validação, agente primário por domínio
- Contém `confidence_scale` — a rubrica canônica que define o que cada faixa de confidence significa (0.70–1.00)
- Permite ao agente decidir o que carregar sem abrir nenhum arquivo de KB

---

## Criando um novo domínio

1. Copie `_template/` para `kb/{nome-do-dominio}/`
2. Preencha os placeholders nos arquivos
3. Adicione o domínio em `_index.yaml`
4. Remova os comentários de instrução dos arquivos

Domínios só são criados quando há conteúdo real para popular.

---

## Domínios mapeados

Domínios mapeiam para departamentos ou cruzamentos cross-department:

| Domínio | Escopo | Status |
|---------|--------|--------|
| `tatico/` | Estratégia, planejamento, desenvolvimento interno | Planejado |
| `aquisicao/` | Geração de leads, conversão, outbound/inbound | Planejado |
| `projetos/` | Delivery, gestão de projetos, clientes | Planejado |
| `controladoria/` | Contábil, financeiro, fiscal | Planejado |
| `cross-cutting/` | Conhecimento compartilhado entre departamentos | Planejado |

Status "Planejado" = mapeado mas sem conteúdo ainda. Criar somente quando houver artefatos reais.
