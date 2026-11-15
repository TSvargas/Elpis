# Cartões de design

Cartão preenchível do domínio de design. O cartão de peça guarda, por versão, o
estágio de evidência, o rótulo, a evidência, o consentimento e os limites de
cada claim de uma peça externa.

Fonte: `kb/comercial/design/` (regras de evidência da Orison e o Orison Design
System v4.7). Canon na Ontology em código: pendente.

## O cartão

| Cartão    | Base                               | Task que confere |
| --------- | ---------------------------------- | ---------------- |
| `peca.md` | `concepts/estagio-de-evidencia.md` | `testar-peca`    |

O registro versionado completo de mock, evidência visual, claims, consentimento
e recortes de caso ainda não existe; este cartão é o mínimo para uma peça.

## Regras de uso

1. Um cartão por versão de peça; nova versão, novo cartão ou nova linha de
   revisão.
2. Campo sem evidência fica `SEM EVIDÊNCIA`, nunca em branco nem presumido.
3. O estágio vem do loop (os gates de implantação passados), nunca da aparência
   da peça.
4. A task propõe o conteúdo; quem conduz grava. O `revisor-design` não edita
   cartão preenchido.
5. Cartão preenchido pertence à peça ou à conta, não à KB nem a esta pasta; o
   lugar físico das instâncias está adiado (DC-GA-145). Dado, tela e nome de
   cliente não vão a Worker restrito (agy).
