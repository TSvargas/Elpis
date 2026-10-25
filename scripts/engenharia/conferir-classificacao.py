#!/usr/bin/env python3
"""Confere a completude de um cartão preenchido de classificação de artifacts.

Uso: python3 scripts/engenharia/conferir-classificacao.py CARTAO.md
Somente leitura, biblioteca padrão. Confere presença e forma dos campos de
cada entrada (MAP-GA-06-A, PG-GA-06-01, 03 e 04); não julga se a resposta
é verdadeira, o que continua com quem classifica.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

PAPEL = ("Access/Integration", "Representation/State", "Logic", "Authority/Action",
         "Application/Workflow", "Tooling/Deployment")
ESCOPO = ("Shared Orison Mechanism", "Domain Pattern", "Customer Instantiation", "External Binding",
          "Temporary/Deployment-specific")
LIFECYCLE = ("Orison Shared Lifecycle", "Orison Domain Lifecycle",
             "Orison Customer-Specific Technical Stewardship", "Customer Semantic/Operational Authority",
             "External/System Owner", "Temporary Deployment Owner")
SEM = "SEM RESPOSTA"
CAMPOS = ("Paths", "Eixo A · B · C", "Semantic authority", "Operational authority", "Mantém tecnicamente",
          "Absorve incompatibilidade e external change", "Decide deprecation", "Specificity", "Binding",
          "Evidência")
STEWARDSHIP = "Stewardship customer-specific"
BINDING = re.compile(r"^(NÃO SE APLICA|É BINDING|NÃO É BINDING|SEM EVIDÊNCIA)(?![\wÀ-ÿ])")
STEWARD = re.compile(r"^(STEWARDSHIP ORISON|EXCEÇÃO PROPOSTA)(?![\wÀ-ÿ])")
# Marcador do molde: fora de código, qualquer chave; dentro de código, chave sem
# a forma de glob (`{a,b}`, sem espaço depois da vírgula).
GLOB = re.compile(r"\{[^{}\s,]+(?:,[^{}\s,]+)+\}")


def entradas(texto: str) -> list[tuple[str, dict[str, str]]]:
    """Cada `### {id} · {nome}` da seção Artifacts, com os campos `- Chave: valor`."""
    texto = re.sub(r"^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[ \t]*$", "", texto, flags=re.M | re.S)
    if "## Artifacts" not in texto:
        return []
    corpo = texto.split("## Artifacts", 1)[1].split("\n## ", 1)[0]
    saida = []
    for bloco in re.split(r"^### ", corpo, flags=re.M)[1:]:
        titulo, _, resto = bloco.partition("\n")
        campos: dict[str, str] = {}
        atual = None
        for linha in resto.splitlines():
            m = re.match(r"^- ([^:]+?)(?: \([^)]*\))?: ?(.*)$", linha)
            if m:
                atual = m[1].strip()
                campos[atual] = m[2].strip()
            elif linha.startswith("  ") and atual:
                campos[atual] += " " + linha.strip()
            elif linha.strip():
                atual = None
        saida.append((titulo.strip(), campos))
    return saida


def marcador(valor: str) -> bool:
    for trecho in re.findall(r"`([^`]*)`", valor):
        if "{" in GLOB.sub("", trecho):
            return True
    return "{" in re.sub(r"`[^`]*`", "", valor)


def valor_do_eixo(bruto: str, opcoes: tuple) -> bool:
    valor = re.split(r"[,;]", bruto, maxsplit=1)[0].strip()
    valor = re.sub(r"\s+pelo uso$", "", valor)
    return valor == SEM or valor in opcoes


def conferir(texto: str) -> tuple[list[str], int]:
    problemas = []
    lista = entradas(texto)
    if not lista:
        return ["cartão sem entradas em ## Artifacts"], 0
    for titulo, campos in lista:
        nome = titulo.split(" · ", 1)[0]
        if any(marcador(v) for v in (titulo, *campos.values())):
            problemas.append(f"{nome}: campo com marcador do molde não preenchido")
        for campo in CAMPOS:
            if not campos.get(campo):
                problemas.append(f"{nome}: falta '{campo}'")
        eixos = [p.strip() for p in campos.get("Eixo A · B · C", "").split(" · ")]
        if len(eixos) < 3:
            problemas.append(f"{nome}: eixos A · B · C incompletos")
        else:
            a, b, c = eixos[0], eixos[1], " · ".join(eixos[2:])
            for rotulo, bruto, opcoes in (("A", a, PAPEL), ("B", b, ESCOPO), ("C", c, LIFECYCLE)):
                if not valor_do_eixo(bruto, opcoes):
                    problemas.append(f"{nome}: eixo {rotulo} fora do MAP-GA-06-A ({bruto[:40]})")
            aplica = b.startswith("Customer Instantiation") or c.startswith("Orison Customer-Specific")
            if aplica and not STEWARD.match(campos.get(STEWARDSHIP, "")):
                problemas.append(f"{nome}: representação customer-specific sem resultado do PG-GA-06-03")
        especificidade = campos.get("Specificity", "")
        if especificidade and not re.match(r"^([A-E]\b.*—\s*\S|SEM RESPOSTA|NÃO SE APLICA\s+—\s*\S)", especificidade):
            problemas.append(f"{nome}: specificity sem classe A–E, SEM RESPOSTA ou NÃO SE APLICA com motivo")
        binding = campos.get("Binding", "")
        if binding and not BINDING.match(binding):
            problemas.append(f"{nome}: binding sem resultado do PG-GA-06-04")
        if binding.startswith("É BINDING"):
            for rotulo in ("dono do sistema externo", "binding steward"):
                m = re.search(rotulo + r":\s*([^;.]*)", binding, re.I)
                if not m or not m[1].strip():
                    problemas.append(f"{nome}: binding sem {rotulo} nomeado")
    return problemas, len(lista)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartao", type=Path)
    args = parser.parse_args()
    try:
        texto = args.cartao.expanduser().read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"erro: leitura inválida ({exc})")
        return 1
    problemas, total = conferir(texto)
    for problema in problemas:
        print(f"erro: {problema}")
    print(f"{total} entrada(s); {len(problemas)} problema(s)")
    return int(bool(problemas))


if __name__ == "__main__":
    sys.exit(main())
