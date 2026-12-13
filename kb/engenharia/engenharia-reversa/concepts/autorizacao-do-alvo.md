# Autorização do alvo

> **Propósito**: definir o que precisa estar resolvido antes de abrir, executar
> ou divulgar a análise de um software.
>
> **Confiança**: 0.85
>
> **Fonte**: `DISCLAIMER.md` do pacote rea-agents 6.7.0, lido em 13-12-2026. Não é
> parecer jurídico; a lei aplicável e a licença do alvo não foram analisadas
>
> **Validado em**: 13-12-2026

---

## Visão geral

Posse do arquivo não é autorização. Ter o instalador, o acesso ao site ou a porta
de depuração aberta não diz o que se pode fazer com o alvo. Analisar, executar e
divulgar são permissões separadas.

---

## O conceito

### Três degraus

| Degrau | O que acontece | O que precisa existir |
| ------ | -------------- | --------------------- |
| Estático | Lê bytes, sem executar | Direito de examinar o alvo e finalidade declarada |
| Execução | Roda o alvo, navega, anexa a processo | O degrau anterior, mais ação, ambiente e limite descritos |
| Divulgação | Relatório, código ou reimplementação sai da casa | O degrau anterior, mais direito sobre a saída |

Autorização de um degrau não vale para o seguinte.

### Quem decide

- **Software da Orison**: o Nobel.
- **Sistema de cliente**: o cliente, por delegação registrada. O Nobel não
  substitui essa delegação.
- **Software de terceiro**: o Nobel decide a finalidade e assume a leitura da
  licença. Dúvida sobre licença ou lei vai a quem responde pelo jurídico.

O agente prepara a decisão e registra a resposta. Não presume autorização pelo
contexto nem pela disponibilidade da tool.

### O que não se autoriza aqui

Contornar DRM, checagem de licença ou anti-trapaça; burlar autenticação ou
controle de acesso de sistema sem permissão de teste; reproduzir código ou
recurso protegido; extrair credencial para uso.

---

## Referência rápida

| Situação | Conduta |
| -------- | ------- |
| Alvo próprio, análise estática | Registre a finalidade e siga |
| Alvo de cliente sem delegação registrada | Pare |
| Licença proíbe engenharia reversa | Pare e leve o trecho ao Nobel |
| A execução pode tocar conta, rede ou dado real | Use conta e dado de teste |
| Segredo encontrado no alvo | Registre local e tipo, nunca o valor |

---

## Errado vs correto

**Errado:** "O app é gratuito, então dá para instrumentar em execução."

**Correto:** "Finalidade: entender o fluxo de exportação. Estático autorizado.
Execução pendente: falta definir conta de teste e limite de rede."

---

## Relacionados

- [Evidência e confiança](evidencia-e-confianca.md)
- [Adaptador REA](../references/rea.md)
