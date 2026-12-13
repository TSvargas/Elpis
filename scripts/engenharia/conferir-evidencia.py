#!/usr/bin/env python3
"""Confere um pacote de evidência do REA e o relatório que o cita.

Uso: python3 scripts/engenharia/conferir-evidencia.py PACOTE.json [--relatorio RELATORIO.md]

Refaz o `evidence_id` de cada registro, confere vínculos e incógnitas e, com
--relatorio, confere os achados. Só leitura, sem rede e sem depender do REA.
Imprime um JSON `elpis-evidencia-v1`.

O ID é `ev_` mais o SHA-256 do JSON canônico (RFC 8785) do registro, sem
`evidence_id` e sem `name` e `local_path` do `subject`. Conferir o ID prova que
o registro não mudou; não prova quem o produziu nem que a interpretação do
relatório está certa.

Formato de achado no relatório, um por título:

    ### A1 — título
    - **Confiança:** observed | derived | inferred
    - **Evidência:** ev_<12 a 64 hexadecimais>[, ev_...]

Saída: 0 íntegro; 1 divergência; 2 pacote ou relatório ilegível.

Fonte: ficha engenharia-reversa v2, 13-12-2026; derivação do ID lida em
dist/domain/evidence.js e canonicalDigest.js do rea-agents 6.7.0.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

VERSAO = 'elpis-evidencia-v1'
PESO = {'inferred': 0, 'derived': 1, 'observed': 2}
LISTAS_INCOGNITA = ('mutation_evidence_ids', 'supporting_evidence_ids', 'contradicting_evidence_ids')
ID_COMPLETO = re.compile(r'ev_[0-9a-f]{64}')
CITACAO = re.compile(r'\b(ev|unk)_([0-9a-f]+)')
TITULO_ACHADO = re.compile(r'^###\s+(A\d+)\b.*$', re.M)
MINIMO_PREFIXO = 12


class PacoteInvalido(Exception):
    """O arquivo não pode ser lido como pacote de evidência."""


def numero_es(valor):
    """Número no formato do ECMAScript, exigido pela RFC 8785."""
    if isinstance(valor, int):
        return str(valor)
    if not math.isfinite(valor):
        raise PacoteInvalido('número não finito no pacote')
    if valor == 0:
        return '0'
    mantissa, _, expoente = repr(abs(valor)).partition('e')
    inteiro, _, fracao = mantissa.partition('.')
    digitos = (inteiro + fracao).lstrip('0')
    # Casas antes da vírgula, contadas a partir do primeiro dígito significativo.
    ponto = len(inteiro) + int(expoente or 0) - (len(inteiro + fracao) - len(digitos))
    digitos = digitos.rstrip('0')
    quantos = len(digitos)
    if quantos <= ponto <= 21:
        texto = digitos + '0' * (ponto - quantos)
    elif 0 < ponto <= 21:
        texto = digitos[:ponto] + '.' + digitos[ponto:]
    elif -6 < ponto <= 0:
        texto = '0.' + '0' * -ponto + digitos
    else:
        potencia = ponto - 1
        texto = digitos[0] + ('.' + digitos[1:] if quantos > 1 else '')
        texto += 'e' + ('+' if potencia > 0 else '-') + str(abs(potencia))
    return ('-' if valor < 0 else '') + texto


def texto_es(valor):
    """String como JSON.stringify: substituto isolado vira escape."""
    texto = json.dumps(valor, ensure_ascii=False)
    return re.sub('[\ud800-\udfff]', lambda achado: f'\\u{ord(achado.group()):04x}', texto)


def canonico(valor):
    if valor is None or isinstance(valor, bool):
        return json.dumps(valor)
    if isinstance(valor, (int, float)):
        return numero_es(valor)
    if isinstance(valor, str):
        return texto_es(valor)
    if isinstance(valor, list):
        return '[' + ','.join(map(canonico, valor)) + ']'
    chaves = sorted(valor, key=lambda chave: chave.encode('utf-16-be', 'surrogatepass'))
    return '{' + ','.join(texto_es(chave) + ':' + canonico(valor[chave]) for chave in chaves) + '}'


def calcular_id(registro):
    conteudo = {chave: valor for chave, valor in registro.items() if chave != 'evidence_id'}
    if isinstance(conteudo.get('subject'), dict):
        conteudo['subject'] = {chave: valor for chave, valor in conteudo['subject'].items()
                               if chave not in ('name', 'local_path')}
    return 'ev_' + hashlib.sha256(canonico(conteudo).encode('utf-8')).hexdigest()


def sem_repetir(pares):
    """Chave repetida deixaria este leitor e o REA vendo registros diferentes."""
    saida = {}
    for chave, valor in pares:
        if chave in saida:
            raise PacoteInvalido(f'chave repetida no JSON: {chave}')
        saida[chave] = valor
    return saida


def ler_pacote(conteudo):
    try:
        pacote = json.loads(conteudo.decode('utf-8'), object_pairs_hook=sem_repetir)
    except (ValueError, RecursionError) as erro:
        raise PacoteInvalido(f'pacote ilegível: {erro}') from erro
    if not isinstance(pacote, dict) or not all(isinstance(pacote.get(nome), list) for nome in ('records', 'unknowns')):
        raise PacoteInvalido('pacote sem as listas records e unknowns')
    if not pacote['records']:
        raise PacoteInvalido('pacote sem registro de evidência')
    if not all(isinstance(item, dict) for item in pacote['records'] + pacote['unknowns']):
        raise PacoteInvalido('registro que não é objeto')
    return pacote


def conferir_pacote(pacote):
    """Devolve (registros por ID, lista de falhas)."""
    registros, falhas = {}, []
    for posicao, registro in enumerate(pacote['records'], 1):
        declarado = registro.get('evidence_id')
        if not isinstance(declarado, str) or not ID_COMPLETO.fullmatch(declarado):
            falhas.append(f'registro {posicao}: evidence_id ausente ou malformado')
            continue
        if declarado in registros:
            falhas.append(f'{declarado}: registro repetido')
        if calcular_id(registro) != declarado:
            falhas.append(f'{declarado}: conteúdo alterado, o ID não confere')
        if registro.get('confidence') not in PESO:
            falhas.append(f'{declarado}: confidence inválida')
        registros[declarado] = registro
    for identificador, registro in registros.items():
        for vinculo in registro.get('evidence_links') or []:
            if vinculo not in registros:
                falhas.append(f'{identificador}: vínculo quebrado com {vinculo}')
    for incognita in pacote['unknowns']:
        nome = incognita.get('unknown_id', 'incógnita sem ID')
        for lista in LISTAS_INCOGNITA:
            for vinculo in incognita.get(lista) or []:
                if vinculo not in registros:
                    falhas.append(f'{nome}: vínculo quebrado com {vinculo}')
    return registros, falhas


def resolver(citacao, conhecidos):
    """Devolve (ID único que começa pela citação, None) ou (None, razão)."""
    if len(citacao.split('_', 1)[1]) < MINIMO_PREFIXO:
        return None, f'{citacao}: citação curta demais, use ao menos {MINIMO_PREFIXO} hexadecimais'
    achados = [item for item in conhecidos if item.startswith(citacao)]
    if len(achados) == 1:
        return achados[0], None
    return None, f'{citacao}: ' + ('citação ambígua' if achados else 'não existe no pacote')


def campo(bloco, nome):
    achado = re.search(rf'^- \*\*{nome}:\*\*[ \t]*(.*(?:\n[ \t]+\S.*)*)', bloco, re.M)
    return achado.group(1).strip() if achado else ''


def conferir_relatorio(texto, registros, incognitas):
    """Devolve (achados, falhas). Achado não pode prometer mais que a evidência."""
    falhas, achados, citadas, vistos = [], [], set(), set()
    ids_incognita = {item.get('unknown_id', ''): item for item in incognitas}
    for tipo, resto in CITACAO.findall(texto):
        completo, razao = resolver(f'{tipo}_{resto}', registros if tipo == 'ev' else ids_incognita)
        if razao:
            falhas.append(razao)
        elif tipo == 'unk':
            citadas.add(completo)
    titulos = list(TITULO_ACHADO.finditer(texto))
    if not titulos:
        falhas.append('relatório sem achado no formato "### A1 — título"')
    for titulo in titulos:
        nome, resto = titulo.group(1), texto[titulo.end():]
        if nome in vistos:
            falhas.append(f'{nome}: achado repetido')
        vistos.add(nome)
        proximo = re.search(r'^#{1,3}\s', resto, re.M)
        bloco = resto[:proximo.start()] if proximo else resto
        confianca = campo(bloco, 'Confiança').strip('`.')
        evidencias = []
        for tipo, sufixo in CITACAO.findall(campo(bloco, 'Evidência')):
            completo = resolver(f'{tipo}_{sufixo}', registros)[0] if tipo == 'ev' else None
            if completo:
                evidencias.append(completo)
        achados.append({'achado': nome, 'confianca': confianca, 'evidencias': evidencias})
        if confianca not in PESO:
            falhas.append(f'{nome}: confiança ausente ou fora de observed, derived e inferred')
        if not evidencias:
            falhas.append(f'{nome}: sem evidência válida')
        elif confianca in PESO:
            maior = max(PESO.get(registros[item].get('confidence'), -1) for item in evidencias)
            if PESO[confianca] > maior:
                falhas.append(f'{nome}: declara {confianca}, acima da evidência citada')
    for identificador, item in ids_incognita.items():
        if item.get('status') == 'open' and identificador not in citadas:
            falhas.append(f'{identificador}: incógnita aberta fora do relatório')
    return achados, falhas


def main(argumentos=None):
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding='utf-8', errors='backslashreplace')
    leitor = argparse.ArgumentParser(description='Confere pacote de evidência do REA, só leitura.')
    leitor.add_argument('pacote')
    leitor.add_argument('--relatorio', metavar='MD')
    opcoes = leitor.parse_args(argumentos)
    achados = None
    try:
        conteudo = Path(opcoes.pacote).read_bytes()
        pacote = ler_pacote(conteudo)
        registros, falhas = conferir_pacote(pacote)
        if opcoes.relatorio:
            texto = Path(opcoes.relatorio).read_text(encoding='utf-8')
            achados, novas = conferir_relatorio(texto, registros, pacote['unknowns'])
            falhas += novas
    except (PacoteInvalido, OSError, UnicodeError, RecursionError) as erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        return 2
    falhas = list(dict.fromkeys(falhas))
    print(json.dumps({
        'versao': VERSAO,
        'resultado': 'falha' if falhas else 'integro',
        'pacote-sha256': hashlib.sha256(conteudo).hexdigest(),
        'registros': [{'id': item, 'operacao': registro.get('operation'), 'confianca': registro.get('confidence'),
                       'autoridade': registro.get('authority')} for item, registro in registros.items()],
        'incognitas-abertas': [item.get('unknown_id') for item in pacote['unknowns'] if item.get('status') == 'open'],
        'achados': achados,
        'falhas': falhas,
    }, ensure_ascii=False, indent=2))
    return 1 if falhas else 0


if __name__ == '__main__':
    sys.exit(main())
