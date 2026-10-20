# Três unidades: loop, conta e contrato

> **Propósito**: separar a unidade causal (Operational Loop), a comercial
> (Account) e a jurídica (Contract), para não medir nem decidir na granularidade
> errada.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-00.1.md`, MAP-GA-00.1-C, DC-GA-002 e
> F-GA-00.1-03 (Gate A, versão pós-Closure de 01-10-2026)
>
> **Validado em**: 19-10-2026

---

## Visão geral

A unidade primária para observar problema, artifacts, atores, tempo, ação e
resultado é o deployment ou operational loop (DC-GA-002 · CONVERTER/ADICIONAR).
Account e Contract continuam existindo, cada um com seu papel. Em 09-2026 a
Ground Truth de Tático não fazia essa distinção (F-GA-00.1-03).

---

## O conceito

### MAP-GA-00.1-C (reproduzido da fonte)

```text
DEPLOYMENT / OPERATIONAL LOOP = unidade causal
ACCOUNT / EMPRESA-ALVO       = unidade comercial
CONTRACT                     = unidade jurídica
```

### O que cada unidade governa

- **Operational Loop (causal):** onde se observam problema, artifacts, atores,
  tempo, ação e resultado.
- **Account (comercial):** a empresa-alvo. Uma conta pode ter vários loops (o
  ramo DEEPEN do loop causal busca o próximo loop da conta).
- **Contract (jurídica):** o instrumento jurídico.

Misturar as unidades leva a medir e decidir na granularidade errada. A falta de
unidades explícitas na Ground Truth segue registrada como lacuna (GP-GA-002, em
[abertos-na-origem.md](../abertos-na-origem.md)).

O Closure Check confirmou a separação como invariante transversal: loop é
causal, conta é comercial, contrato é jurídico.

---

## Referência rápida

| Pergunta                             | Unidade  |
| ------------------------------------ | -------- |
| O problema mudou? Qual o resultado?  | Loop     |
| Qual empresa, que relação comercial? | Account  |
| Qual o instrumento jurídico?         | Contract |

---

## Errado vs correto

**Errado:**

```text
"A conta X deu resultado" como prova de um mecanismo.
```

**Correto:**

```text
"O loop de conciliação da conta X mudou o estado operacional" — a evidência
causal está no loop. Conta e contrato continuam valendo para o que é comercial
e jurídico.
```

---

## Relacionados

- [Loop causal](loop-causal.md)
- [Resultado como produto](resultado-como-produto.md)
