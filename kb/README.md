# Knowledge Base (KB)

Repositório de conhecimento de primeira classe da Elpis.
Organizado por domínio — cada domínio é um diretório independente.

## Princípio de carregamento

KBs são carregadas **on-demand**, não upfront.
Agentes referenciam o domínio relevante no momento da execução.
Nenhuma KB é carregada automaticamente na ativação de um agente.

## Estrutura por domínio

Cada domínio segue o molde em `_template/`:

```
kb/{dominio}/
├── index.md           # porta de entrada: o que é o domínio, quando usar, links internos
├── quick-reference.md # referência rápida: cheat sheet, decisões frequentes, padrões chave
├── concepts/          # conceitos fundamentais do domínio (um arquivo por conceito)
└── patterns/          # padrões de execução recorrentes (um arquivo por padrão)
```

## Mapeamento de domínios futuros

Domínios mapeiam para departamentos ou cruzamentos cross-department:

| Domínio | Escopo |
|---|---|
| `tatico/` | Estratégia, planejamento, desenvolvimento interno |
| `aquisicao/` | Geração de leads, conversão, outbound/inbound |
| `projetos/` | Delivery, gestão de projetos, clientes |
| `controladoria/` | Contábil, financeiro, fiscal |
| `cross-cutting/` | Conhecimento compartilhado entre departamentos |

Domínios só são criados quando há conteúdo real para popular.
Use `_template/` como ponto de partida ao criar um novo domínio.
