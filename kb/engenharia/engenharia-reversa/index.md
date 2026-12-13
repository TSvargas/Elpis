# Engenharia reversa

> **Propósito**: entender como um software entregue funciona, sem o código-fonte,
> com achados que outra pessoa consegue conferir.
>
> **Fonte**: skill `reverse-engineer-anything` v42 e `DISCLAIMER.md` do pacote
> rea-agents 6.7.0; sessões reais sobre o painel da Elpis e duas
> versões de uma amostra JavaScript em 13-12-2026
>
> **Validado em**: 13-12-2026

---

## Navegação rápida

### Conceitos

| Arquivo | O que cobre |
| ------- | ----------- |
| [concepts/evidencia-e-confianca.md](concepts/evidencia-e-confianca.md) | O que um registro de evidência prova e o que deixa em aberto |
| [concepts/autorizacao-do-alvo.md](concepts/autorizacao-do-alvo.md) | O que precisa estar resolvido antes de abrir ou executar um alvo |

### Padrões

| Arquivo | O que cobre |
| ------- | ----------- |
| [patterns/escolher-rota-por-alvo.md](patterns/escolher-rota-por-alvo.md) | Do formato do alvo à primeira operação |
| [patterns/investigar-funcionalidade.md](patterns/investigar-funcionalidade.md) | Da pergunta ao achado, sem inundar o contexto |

### Referências

| Arquivo | O que cobre |
| ------- | ----------- |
| [quick-reference.md](quick-reference.md) | Decisões frequentes e o que não fazer |
| [references/rea.md](references/rea.md) | Adaptador REA: versão, rotas, motores e efeitos |

---

## Ordem de carregamento

| Nível | Arquivos | Quando usar |
| ----- | -------- | ----------- |
| **Básico** | `quick-reference.md` | Toda investigação |
| **Intermediário** | `patterns/escolher-rota-por-alvo.md` | Alvo novo |
| **Avançado** | `references/rea.md` | Execução do alvo, motor ausente ou erro de conexão |

---

## Uso por agente

| Agente | Arquivos primários | Quando carrega este domínio |
| ------ | ------------------ | --------------------------- |
| `operador-engenharia-reversa` | `quick-reference.md`, `patterns/` | Toda task do domínio |

---

## Dependências externas

- `kb/engenharia/seguranca/`: segredo encontrado num alvo é tratado pelas regras
  de lá; nunca é copiado para relatório.
