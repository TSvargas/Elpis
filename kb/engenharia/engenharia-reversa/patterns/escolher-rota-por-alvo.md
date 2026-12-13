# Escolher a rota por alvo

> **Propósito**: ir do formato do alvo à primeira operação, sabendo de antemão o
> que esta máquina não consegue responder.
>
> **Confiança**: 0.90
>
> **Fonte**: `SKILL.md` da skill `reverse-engineer-anything` v42 (rea-agents
> 6.7.0); disponibilidade lida por `binary_session` em Windows x64 em 13-12-2026
>
> **Validado em**: 13-12-2026 (rota JavaScript executada; as demais, só
> disponibilidade)

---

## Quando usar

- Alvo novo, já autorizado para análise estática.
- Uma rota falhou por motor ausente e é preciso saber o que ainda dá para ler.

---

## Implementação

1. `python3 scripts/engenharia/identificar-alvo.py ALVO` devolve SHA-256, formato
   e rota.
2. `python3 scripts/engenharia/conferir-rea.py` diz se a rota está disponível.
3. Comece pela operação da tabela. Para operação marcada com "abrir antes", chame
   `open_binary` com o caminho absoluto.

| Formato | Primeira operação | Motor externo |
| ------- | ----------------- | ------------- |
| ASAR ou pasta JavaScript/Electron | `analyze_javascript_application` | Não |
| .NET (PE com cabeçalho CLR) | `inspect_managed_artifact`, depois `inspect_managed_members` | Não |
| Recursos de PE (ícone, versão) | `inspect_pe_resources` | Não |
| Executável Go | `inspect_go_binary` | Não |
| Executável Rust com cargo-auditable | `inspect_rust_binary` | Não |
| ZIP, IPA, MSIX, APPX | `inspect_artifact` (abrir antes) | Não |
| App Electron empacotado | `inspect_electron_fuses` antes de tentar o Inspector | Não |
| Captura HAR, SAZ ou mitmproxy | `inspect_web_network_capture` | Não |
| Página já aberta no navegador | `list_browser_targets` | Navegador com CDP em loopback |
| PE, ELF ou Mach-O nativo, com decompilação | `open_binary`, depois `analyze_function` | Ghidra, Hopper, IDA ou Kuna |
| APK, classes e métodos | `inspect_android_package` | JADX e Java |
| WebAssembly | `inspect_wasm_artifact` | WABT 1.0.42 |
| Firmware | `inspect_firmware_regions` | Binwalk ou Unblob, em Linux |

### Motor ausente

Ausência de motor é limite da máquina, não propriedade do alvo. Registre a
incógnita com o motor que a resolveria. Instalar motor é decisão do Nobel. Nunca
troque de rota em silêncio para entregar uma resposta mais fraca.

### Limites desta instalação

Em 13-12-2026, no Windows x64, sem Ghidra, Hopper, IDA, JADX ou Kuna: não há
decompilação nativa nem Android. `capture_process_scenario` e as rotas de macOS
não existem neste sistema. Confira sempre por `conferir-rea.py`; este parágrafo
envelhece.

---

## Exemplo de uso

Painel da Elpis, 13-12-2026: pasta JavaScript, rota
`analyze_javascript_application` com `detail: "summary"`. Um arquivo JavaScript,
158.212 bytes lidos, quatro achados de rede e armazenamento conferidos no código.

---

## Ver também

- [Investigar funcionalidade](investigar-funcionalidade.md)
- [Adaptador REA](../references/rea.md)
