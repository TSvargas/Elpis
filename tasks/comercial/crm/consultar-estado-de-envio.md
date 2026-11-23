---
id: consultar-estado-de-envio
version: v1
executor: mecanismo
mecanismo: scripts/comercial/resend.py
agents: [operador-crm]
requires_tasks: []
kb_domains: [crm]
effect: read
integrations: [resend-orison]
---

# Consultar estado de envio

Consulta o estado de uma mensagem transacional própria pelo ID conhecido.

## Entradas

ID do envio, referência de origem que o associa à Conta ou Oportunidade e
autorização para ler o vínculo. Resolver ambiguidade antes de consultar.

## Pré-condições

O binding `resend-orison` está DENTRO e validado para `claude`. A origem é um
envio próprio de `envio.orison.com.br` com o ID já registrado.

## Execução

Pela entrada protegida aprovada, rodar:

```sh
python3 scripts/comercial/resend.py consultar-envio ID
```

O mecanismo confere domínio, região e metadado da chave. A resposta só projeta
estado quando ID e domínio do remetente conferem. `created_at` é o horário de
criação e `observed_at` é o da observação. Se faltar o último estado, registrar
a ausência sem inferir entrega. Em HTTP 429, respeitar os limites do time e da
quota. Sem confirmação do alvo, parar.

## Critérios de aceite

- [ ] ID observado corresponde ao registro de origem e ao domínio autorizado.
- [ ] Resultado traz ID, `last_event` e horários, sem corpo ou destinatários.

## Saída

JSON de leitura, como insumo para `registrar-crm` sob sua autoridade própria.
