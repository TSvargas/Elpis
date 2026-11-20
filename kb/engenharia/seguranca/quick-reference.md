# Segurança — referência rápida

> **Fonte**: decisão do Nobel de 20-11-2026, contrato de integrações da Elpis e
> `~/dotfiles/docs/services.md`.

- Peça a variável pelo nome via `secret-run` e use um comando consumidor
  definido no binding.
- Confirme a titularidade e o alcance de cada conta de máquina contra a
  delegação. Havendo teto PENDENTE ou VIOLADO, suspenda o uso do binding.
- O guarda classifica chamadas de CLI via PATH. O grant do projeto limita os
  dados que a credencial pode alcançar.
- Para ativar, junte evidência de escopo, resultado do guarda e leitura
  autenticada no alvo do consumidor. O recibo contém metadados sanitizados.
- Para transporte e efeitos da primeira integração, consulte o
  [adaptador Bitwarden](references/bitwarden.md).
