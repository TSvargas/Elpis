# {{DOMAIN_NAME}}

<!-- ============================================================
     INSTRUÇÃO GERAL: Substitua todos os {{PLACEHOLDERS}} por
     conteúdo real do domínio. Remova os blocos de comentário
     após preencher. Idioma do conteúdo: português.
     Nomes de arquivo e chaves YAML: inglês/kebab-case.
     ============================================================ -->

> **Propósito**: {{DOMAIN_DESCRIPTION — uma frase: o que este domínio cobre}}
>
> **Fonte**: {{origem do conteúdo: OrisonOS, sistema de origem ou filebase, com data ou revisão}}
>
> **Validado em**: {{DD-MM-AAAA — data da última revisão do conteúdo}}

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

<!-- Conceitos são verdades duradouras do domínio — modelos mentais, definições,
     princípios que mudam raramente. Um arquivo por conceito. -->

| Arquivo                                                | O que cobre                          |
| ------------------------------------------------------ | ------------------------------------ |
| [concepts/{{concept-1}}.md](concepts/{{concept-1}}.md) | {{Uma frase descrevendo o conceito}} |
| [concepts/{{concept-2}}.md](concepts/{{concept-2}}.md) | {{Uma frase descrevendo o conceito}} |

### Padrões (< 200 linhas cada)

<!-- Padrões são receitas de execução — o como, não o o quê. Incluem código,
     sequências de passos, ou critérios de decisão concretos. -->

| Arquivo                                                | O que cobre                        |
| ------------------------------------------------------ | ---------------------------------- |
| [patterns/{{pattern-1}}.md](patterns/{{pattern-1}}.md) | {{Uma frase descrevendo o padrão}} |
| [patterns/{{pattern-2}}.md](patterns/{{pattern-2}}.md) | {{Uma frase descrevendo o padrão}} |

### Referência rápida

| Arquivo                                  | O que cobre                                    |
| ---------------------------------------- | ---------------------------------------------- |
| [quick-reference.md](quick-reference.md) | Cheat sheet — decisões frequentes e restrições |

---

## Conceitos-chave do domínio

<!-- Tabela de orientação rápida: o agente lê isto antes de decidir qual
     arquivo de conceito ou padrão carregar. Não repete o conteúdo dos
     arquivos — apenas ajuda a escolher o certo. -->

| Conceito              | Descrição em uma linha |
| --------------------- | ---------------------- |
| **{{KEY_CONCEPT_1}}** | {{Uma frase}}          |
| **{{KEY_CONCEPT_2}}** | {{Uma frase}}          |

---

## Ordem de carregamento

<!-- Ordem sugerida para um agente que está aprendendo o domínio do zero.
     Importante: agentes NÃO carregam tudo upfront — usam esta ordem
     apenas quando precisam ir mais fundo. -->

| Nível             | Arquivos                    | Quando usar                              |
| ----------------- | --------------------------- | ---------------------------------------- |
| **Básico**        | `quick-reference.md`        | Primeira consulta, tarefa simples        |
| **Intermediário** | `concepts/{{concept-1}}.md` | Quando a quick-ref não resolve           |
| **Avançado**      | `patterns/{{pattern-1}}.md` | Quando precisa executar, não só entender |

---

## Uso por agente

<!-- Tabela que liga este domínio aos agentes que o consomem.
     Permite ao _index.yaml do registry verificar consistência. -->

| Agente           | Arquivos primários  | Quando carrega este domínio |
| ---------------- | ------------------- | --------------------------- |
| `{{agent-name}}` | `{{primary-files}}` | {{Gatilho de carregamento}} |

---

## Dependências externas

<!-- KBs de outros domínios que este domínio referencia com frequência.
     Liste apenas dependências reais — não "pode ser útil". -->

- `kb/{{topico}}/{{outro-dominio}}/` — {{por que referencia}}
- {{ou: "Nenhuma dependência externa"}}
