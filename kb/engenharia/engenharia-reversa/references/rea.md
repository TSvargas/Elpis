# Adaptador REA

> **Propósito**: o que o REA oferece, do que depende e que efeito cada família de
> operação tem.
>
> **Confiança**: 0.90
>
> **Fonte**: pacote npm rea-agents 6.7.0 (MIT, github.com/morluto/rea), README,
> skill v42 e `DISCLAIMER.md`; `binary_session`, `rea doctor` e `rea providers` em
> Windows x64 em 13-12-2026

REA (Reverse Engineer Anything) é um servidor MCP local com CLI equivalente. Nos
registros da Elpis, "rodada REA" é uma pesquisa feita com a ferramenta, não a
ferramenta.

## Conexão

- Versão registrada: rea-agents 6.7.0, instalada por npm global. Exige Node 22.19+,
  24.11+ ou 26+.
- Transporte: `stdio`, `node .../rea-agents/scripts/rea.mjs mcp`. Sem conta e sem
  credencial.
- Tools no Claude Code: prefixo `mcp__rea__`. São mais de 200 e pesam no contexto;
  onde estiverem desligadas, ligue pelo `/mcp` só na sessão que precisa delas.
- `npx rea-agents` baixa código a cada uso: proibido pela regra de runners
  dinâmicos do `AGENTS.md`.
- `rea update` e `rea setup` mudam a instalação ou a config dos clientes. São
  decisão do Nobel; a versão nova passa antes por `conferir-rea.py`.

`rea doctor` audita todos os clientes e motores e sai com código 1 se algum
faltar, mesmo com as rotas em uso funcionando. `conferir-rea.py` pergunta ao
próprio servidor, por `binary_session`, e resume cerca de 70 KB de resposta em
rotas. Com alvo fechado, as tools nativas respondem `target_required` e não dizem
que falta motor; o script cruza com a lista de motores.

## Motores

| Motor | Habilita | Em 13-12-2026 |
| ----- | -------- | ------------- |
| Embutidos | JavaScript, .NET, artefatos, Go, Rust, recursos PE | Disponível |
| Navegador com CDP | Página e Electron em execução | Disponível |
| Ghidra 12.1, Hopper, IDA, Kuna | Pseudocódigo, funções e chamadas nativas | Ausente |
| JADX | Classes e métodos de APK | Ausente |
| adb | Aparelho Android | Ausente |
| WABT, Binwalk, TShark, sigrok | WASM, firmware, pacotes, sinais | Não configurado |

## Efeito por família

| Efeito | Operações | Degrau de autorização |
| ------ | --------- | --------------------- |
| Só lê o arquivo | `inspect_managed_*`, `inspect_pe_resources`, `inspect_go_binary`, `inspect_rust_binary` | Estático |
| Lê e abre processo auxiliar próprio, sem executar o alvo | `analyze_javascript_application`, `open_binary`, `inspect_artifact` | Estático |
| Grava em disco | `export_evidence_bundle`, `export_web_scripts` no destino pedido; `extract_artifact` em pasta temporária própria | Estático, com destino fora do repositório |
| Observa algo que já roda | `inspect_web_page`, `observe_web_session`, `inspect_electron_page`, `observe_javascript_runtime` | Execução |
| Executa ou interage | `capture_browser_scenario`, `capture_electron_scenario`, `observe_web_execution` | Execução |

`capture_browser_scenario` em modo de conexão navega a página escolhida até a URL
inicial e pode apagar formulário não salvo. Prefira o modo que abre um perfil
temporário.

## Operações invasivas

Alteram ou controlam processo, aparelho ou banco de análise. A authority delegada
em 13-12-2026 as inclui, sem bloqueio técnico. Por isso cada uso entra nominalmente
na autorização de execução:

| Família | Operações | Risco |
| ------- | --------- | ----- |
| Frida | `start_frida_session`, `load_frida_script`, `instrument_with_frida`, `resume_frida_session` | Injeta código em processo vivo |
| GDB e Rizin | `start_gdb_session`, `gdb_console`, `start_rizin_debug_session`, `rizin_debug_command`, `execute_rizin_command` | Console irrestrito |
| Aparelho Android | `install_adb_package`, `uninstall_adb_package`, `push_adb_file`, `start_adb_app`, `stop_adb_app`, `start_adb_activity` | Muda o aparelho |
| Cutter | `cutter_command` | Comando irrestrito na interface aberta |

O servidor declara as tools de Frida como disponíveis nesta máquina; nenhuma foi
testada. Não anexe a processo do sistema, do navegador pessoal nem de terceiro
fora do alvo.

## Falhas de conexão

| Observação | Significado |
| ---------- | ----------- |
| Nenhuma tool do REA na sessão | MCP desligado ou registrado em outra pasta; confira pelo `/mcp` |
| `target_required` | Falta `open_binary` |
| `provider_missing` ou `provider_unavailable` | Motor ausente; afeta só aquela rota |
| `unsupported_host` | A rota não existe neste sistema operacional |
| `resource_constraint` com `transport` | Resposta grande demais: peça uma visão ou exporte |

O registro MCP no Claude Code é por pasta de projeto. Sessão aberta numa pasta
acima não enxerga o que foi registrado na pasta da Elpis, e vice-versa.

## Limites do resultado

`compare_application_versions` não tem modo resumido: dois aplicativos de três
arquivos geraram 114 mil caracteres em 13-12-2026. O registro sai como `inferred`
e abre sozinho uma incógnita para os itens não pareados.

Pseudocódigo e fonte recuperada são reconstrução, não o original. Captura de
processo não é sandbox de segurança. Uma verificação aprovada cobre só as
afirmações declaradas nela.
