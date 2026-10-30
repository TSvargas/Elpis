#!/usr/bin/env python3
"""Calcula a contribuição de uma conta ou loop pela fórmula do MAP-GC-07-D.

Uso:
  python3 scripts/comercial/calcular-contribuicao.py \\
    --horizonte realizado --periodo 2026-11 \\
    --receita 30000 --custos 6000 --tarifa 300 \\
    --horas descoberta=6 --horas closing=4 --horas build=25

Somente leitura, biblioteca padrão. Devolve margem antes do Founder,
custo-sombra da hora Founder, contribuição econômica e contribuição por hora,
comparada à tarifa interna. O custo Founder entra uma vez só: a contribuição
por hora usa a margem antes do Founder, não a contribuição. Caixa não entra: a
conta usa a receita alocável. Receita, custos e horas são do mesmo horizonte e
período. Não escolhe tarifa, não reconhece receita nem decide alocação; a
tarifa é a que o Nobel declarou (provisória até a DR-12).
"""

from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import sys

ETAPAS = ("originacao", "descoberta", "closing", "checkpoint", "build", "sustain", "deepen")
HORIZONTES = ("realizado", "projetado")
CENTAVO = Decimal("0.01")
# Limites técnicos locais, só para manter a aritmética exata; não são
# thresholds econômicos (esses são da DR-12).
TETO_VALOR = Decimal("1e12")
TETO_HORAS = Decimal("1e6")


class EntradaInvalida(ValueError):
    pass


def numero(texto: str, nome: str, teto: Decimal = TETO_VALOR) -> Decimal:
    if "," in texto:
        raise EntradaInvalida(f"{nome}: '{texto}' tem vírgula; use ponto decimal, sem separador de milhar")
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        raise EntradaInvalida(f"{nome}: '{texto}' não é número") from None
    if not valor.is_finite() or valor < 0:
        raise EntradaInvalida(f"{nome}: '{texto}' precisa ser número finito e não negativo")
    if valor > teto:
        raise EntradaInvalida(f"{nome}: '{texto}' passa do limite técnico de {teto:,.0f}")
    return valor


def horas_por_etapa(itens: list[str]) -> dict[str, Decimal]:
    horas: dict[str, Decimal] = {}
    for item in itens:
        etapa, sep, valor = item.partition("=")
        etapa = etapa.strip()
        if not sep or etapa not in ETAPAS:
            raise EntradaInvalida(f"--horas '{item}': use etapa=horas, com etapa em {', '.join(ETAPAS)}")
        if etapa in horas:
            raise EntradaInvalida(f"--horas: etapa '{etapa}' repetida")
        horas[etapa] = numero(valor, f"horas de {etapa}", TETO_HORAS)
    return horas


def calcular(receita: Decimal, custos: Decimal, horas: dict[str, Decimal], tarifa: Decimal | None) -> dict:
    total = sum(horas.values(), Decimal(0))
    if total > 0 and tarifa is None:
        raise EntradaInvalida("--tarifa ausente: com horas Founder, a tarifa interna declarada é obrigatória")
    margem = receita - custos
    sombra = total * (tarifa or Decimal(0))
    por_hora = margem / total if total > 0 else None
    return {
        "horas": total,
        "margem": margem,
        "sombra": sombra,
        "contribuicao": margem - sombra,
        "por_hora": por_hora,
    }


def reais(valor: Decimal) -> str:
    return str(valor.quantize(CENTAVO, rounding=ROUND_HALF_UP))


def relatorio(args, horas: dict[str, Decimal], r: dict) -> list[str]:
    detalhe = " · ".join(f"{etapa} {horas[etapa]}" for etapa in ETAPAS if etapa in horas) or "nenhuma"
    linhas = [
        f"Horizonte: {args.horizonte} · período: {args.periodo}",
        f"Horas Founder: {r['horas']} ({detalhe})",
        f"Margem pré-Founder: {reais(r['margem'])}",
    ]
    if r["horas"] > 0:
        linhas.append(f"Custo-sombra Founder: {reais(r['sombra'])} ({r['horas']} h × {reais(args.tarifa)})")
    else:
        linhas.append("Custo-sombra Founder: 0.00 (sem horas Founder)")
    linhas.append(f"Contribuição econômica: {reais(r['contribuicao'])}")
    if r["por_hora"] is None:
        linhas.append("Contribuição por hora Founder: NÃO SE APLICA (zero horas)")
    else:
        comparacao = ("acima" if r["por_hora"] > args.tarifa
                      else "abaixo" if r["por_hora"] < args.tarifa else "igual")
        linhas.append(f"Contribuição por hora Founder: {reais(r['por_hora'])} "
                      f"({comparacao} da tarifa interna {reais(args.tarifa)})")
    return linhas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--horizonte", required=True, choices=HORIZONTES)
    parser.add_argument("--periodo", required=True, help="mês ou intervalo das receitas, custos e horas")
    parser.add_argument("--receita", required=True, help="receita alocável do período (não o caixa)")
    parser.add_argument("--custos", required=True, help="custos não-Founder do período")
    parser.add_argument("--tarifa", help="tarifa interna da hora Founder, declarada pelo Nobel")
    parser.add_argument("--horas", action="append", default=[], help="etapa=horas; repita por etapa")
    args = parser.parse_args(argv)
    try:
        if not args.periodo.strip():
            raise EntradaInvalida("--periodo vazio")
        receita = numero(args.receita, "--receita")
        custos = numero(args.custos, "--custos")
        args.tarifa = numero(args.tarifa, "--tarifa") if args.tarifa is not None else None
        if args.tarifa is not None and args.tarifa == 0:
            raise EntradaInvalida("--tarifa zero: declare a tarifa interna ou omita sem horas")
        horas = horas_por_etapa(args.horas)
        resultado = calcular(receita, custos, horas, args.tarifa)
    except EntradaInvalida as exc:
        print(f"erro: {exc}")
        return 1
    print("\n".join(relatorio(args, horas, resultado)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
