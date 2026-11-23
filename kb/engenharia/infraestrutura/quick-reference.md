# Infraestrutura — referência rápida

> **Atualizado**: 23-11-2026.
>
> **Fonte**: decisões do Nobel em 21-11-2026; Hostinger CLI 5.3.0 e Cloudflare
> CLI 1.0.0-beta.26.

## Gates e limites

- Cloudflare: binding DENTRO desde 21-11-2026. DNS, túnel, Access e R2 exigem
  concessão por operação; confira a [referência](references/cloudflare.md) para
  migração e limites.
- Binding `hostinger-conta` exige ceiling DENTRO antes de qualquer chamada;
  `validar-conexao-infraestrutura` confere o alvo após a ativação do guarda.
- Somente as 12 escritas listadas na [referência](references/hostinger.md) não
  exigem concessão por uso. Todo comando desconhecido ou reservado exige
  concessão do Nobel; compra permanece com ele.
- Nunca usar `--dry-run`, `--verbose`, `--config`, `config get` ou
  `config list`; podem expor credenciais. Não ler arquivos de sessão nem valores
  de segredos.
- A API limita a 90 requisições por minuto por usuário. Em 429 respeitar
  `Retry-After`; compra 202 é assíncrona: consultar, nunca repetir.
- DNS: a zona de orison.com.br está ativa na Cloudflare desde 21-11-2026, com
  e-mail testado em 23-11-2026; registro e caixa ficam na Hostinger. Mudar
  registro: conferir, aplicar com concessão e ler de volta pela `cf`.
- Compra da VPS pelo Nobel; depois setup, acesso, proteção e dados. Deploy de
  software é `engenharia/deployment`; implantação operacional é
  `campo/implantacao`.
- Domínio e e-mail vencem em 16-11-2027, sem renovação automática, conforme
  observação de 21-11-2026. Ler e enviar e-mail fica para a rodada Resend.
