---
id: jardinar-saude
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/validar-ativos.py
agents: [tecnico-elpis]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
---

# Jardinar a saúde da Elpis

Corrige por regra os achados de doc rot que o detector da saúde da Elpis marcou
como elegíveis, só nos arquivos do escopo publicado, e lista o resto com motivo.

## Entradas

| Entrada                                   | Origem                     | Obrigatória |
| ----------------------------------------- | -------------------------- | ----------- |
| `relatorio` (`antes.json`)                | passo `checar`             | sim         |
| Escopo publicado (lista de arquivos)      | passo `checar`             | sim         |
| Relatório `depois.json`, com `comparacao` | passo `rechecar`, na volta | não         |

## Pré-condições

- Escopo publicado pelo `checar` e `antes.json` legível. Sem escopo, não há o
  que fazer: pare e reporte.
- Escrita em arquivo versionado da Elpis: o escopo publicado pelo detector é a
  autorização, e a política `artefatos/contracts/SAUDE.yaml` (decisão do Nobel)
  fixa os códigos elegíveis em `jardinagem.codigos` e os arquivos vedados em
  `jardinagem.fora_do_escopo`. Antes de escrever, leia o achado no relatório; o
  registro é o `antes.json`.

## Action Contract

- **Natureza:** escrita de engenharia (Git, diff, validador)
- **Alvo e mudança:** os trechos citados pelos achados elegíveis, de texto
  apodrecido para texto corrigido pela regra
- **Execution principal:** o Nobel, pela sessão que roda o workflow
- **Right exigido:** EXECUTE dentro do escopo publicado
- **Risk tier:** LOW: reversível por Git × alcance limitado aos arquivos do
  escopo
- **Writeback externo:** não
- **Execução pelo tier:** LOW delegada + audit
- **Side effects:** nenhum fora dos trechos e da linha de versão
- **Postcondition:** o achado corrigido some no `rechecar`, sem P0 ou P1 novo e
  sem regressão
- **Audit:** diff no Git, relatórios `antes.json` e `depois.json` e relatório do
  handoff
- **Reconciliação:** `scripts/engenharia/checar-saude.py --comparar`; divergência
  devolve a task

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Para cada achado de `jardinagem.codigos` em arquivo do escopo, aplique a regra
   da tabela a todas as ocorrências listadas no `detalhe`. Edite só o trecho do
   achado.
2. Arquivo com `version` no frontmatter sobe uma versão, uma vez por entrega,
   como manda a diretriz de criação.
3. Proibido: reescrever parágrafo, apagar frase ou seção, acrescentar menção de
   ausência, cerca ou placeholder para calar achado, editar ledger, criar
   exceção ou tocar arquivo fora do escopo. Fato de frescor é corrigido, nunca
   removido pela exclusão da frase inteira.
4. De volta do `rechecar`, leia `comparacao` em `depois.json` e desfaça ou corrija
   o que regrediu.
5. Rode `python3 scripts/engenharia/validar-ativos.py`; erro causado pela edição
   se corrige antes de entregar.

| Código                            | Regra                                                              | Não corrige e lista                       |
| --------------------------------- | ------------------------------------------------------------------ | ----------------------------------------- |
| REF-QUEBRADA                      | Troca a referência pela `sugestao`                                 | Sugestão muda o sentido da frase          |
| REF-AMBIGUA                       | Troca pelo caminho completo da `sugestao`                          | —                                         |
| FRESCOR-ESTADO-CONTRADIZ-REGISTRO | Troca a frase de pendência por "estado no registro de integrações" | A frase afirma outra coisa além do estado |
| FRESCOR-FATO-FORA-DO-DONO         | Remove o valor e remete ao nome curto do dono, conforme exemplo abaixo | A remoção muda o sentido               |

Para fato com dono, use o nome curto, por exemplo "conforme o catálogo de
design", sem parênteses dentro de parênteses. Mantenha a prosa tocada em até
80 colunas.

## Critérios de aceite

- [ ] Todo achado elegível do escopo está corrigido ou listado com motivo.
- [ ] O diff toca só os trechos dos achados e as linhas de versão.
- [ ] `validar-ativos.py` com 0 erro.

## Saída

Tabela com id, código, `arquivo:linha`, ação (corrigido ou listado) e motivo,
mais as edições nos arquivos do escopo.

## Falhas conhecidas

| Falha                                      | Resposta                                     |
| ------------------------------------------ | -------------------------------------------- |
| Achado elegível sem `sugestao` ou com dois | Liste com motivo; não escolha por julgamento |
| Regra mudaria o sentido da frase           | Não corrija; liste com motivo                |
| Achado em arquivo fora do escopo           | Não toque; liste como fora do escopo         |
| `rechecar` aponta regressão                | Desfaça ou corrija a edição que a causou     |
| Validador acusa erro causado pela edição   | Corrija antes de entregar                    |
