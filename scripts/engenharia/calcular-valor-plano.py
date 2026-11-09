#!/usr/bin/env python3
"""Calcula cenários de plano sem rede, credenciais ou mutação.

Uso: python3 scripts/engenharia/calcular-valor-plano.py ENTRADA.json
Valores monetários devem usar a mesma moeda e período mensal. Não consulta
preços nem decide compra. Campos ausentes ou inválidos bloqueiam o cálculo.
"""
import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path


def numero(dados, chave):
    valor = dados[chave]
    if isinstance(valor, bool) or not isinstance(valor, (str, int, float)):
        raise ValueError(f'{chave}: número obrigatório')
    valor = Decimal(str(valor))
    if not valor.is_finite() or valor < 0:
        raise ValueError(f'{chave}: número finito não negativo obrigatório')
    return valor


def calcular(dados):
    custo = numero(dados, 'custo-novo') - numero(dados, 'custo-atual')
    custo += numero(dados, 'operacao-adicional')
    hora = numero(dados, 'valor-hora')
    beneficio = numero(dados, 'horas-poupadas') * hora
    beneficio += numero(dados, 'margem-incremental')
    beneficio += numero(dados, 'perda-evitada')
    resultado = {'custo-incremental': str(custo),
                 'beneficio': str(beneficio), 'saldo': str(beneficio-custo),
                 'roi': str((beneficio-custo)/custo) if custo > 0 else None,
                 'horas-equilibrio-sem-outros-beneficios':
                     str(max(custo, Decimal(0))/hora) if hora else None,
                 'decisao': 'CENARIO; não autoriza upgrade'}
    if 'orcamento-creditos' in dados:
        creditos = dados['orcamento-creditos']
        saldo = numero(creditos, 'saldo')
        reserva = numero(creditos, 'reserva')
        unitario = numero(creditos, 'custo-unitario-maximo')
        if reserva > saldo or unitario == 0:
            raise ValueError('reserva excede saldo ou custo unitário é zero')
        resultado['unidades-maximas'] = int((saldo-reserva)//unitario)
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('entrada', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(calcular(json.loads(args.entrada.read_text())),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, InvalidOperation) as exc:
        parser.exit(1, f'erro: entrada inválida: {exc}\n')


if __name__ == '__main__':
    main()
