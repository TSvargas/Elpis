#!/usr/bin/env python3
"""Confere a versão do REA e diz que rotas de análise funcionam nesta máquina.

Uso: python3 scripts/engenharia/conferir-rea.py [--exigir ROTA ...] [--rea CAMINHO]

Abre o servidor MCP instalado, chama só `binary_session` e encerra. Não abre
alvo, não instala e não altera config. Imprime um JSON `elpis-rea-v1`.

`rea doctor` sai com erro por clientes e motores que a Elpis não usa. Aqui a
pergunta é outra: a versão é a registrada no binding rea-local e a rota pedida
existe? "disponível" é a declaração do próprio servidor; ferramenta externa,
como Frida, só é provada no uso.

Saída: 0 versão certa e rotas exigidas disponíveis; 1 versão divergente ou rota
exigida indisponível; 2 REA ausente, sem resposta ou sem versão registrada.

Fonte: ficha engenharia-reversa v2, 13-12-2026; resposta real de binary_session
do rea-agents 6.7.0 em Windows x64.
"""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading

import yaml

VERSAO = 'elpis-rea-v1'
RAIZ = Path(__file__).resolve().parents[2]
CONTRATO = RAIZ / 'artefatos/contracts/INTEGRATION_CONTRACTS.yaml'
# Cada rota vale pela operação que decide se ela funciona.
ROTAS = {
    'javascript': 'analyze_javascript_application',
    'electron': 'inspect_electron_fuses',
    'dotnet': 'inspect_managed_artifact',
    'pe-recursos': 'inspect_pe_resources',
    'go': 'inspect_go_binary',
    'rust': 'inspect_rust_binary',
    'artefato': 'inspect_artifact',
    'nativo': 'analyze_function',
    'android': 'inspect_android_package',
    'aparelho-android': 'list_adb_devices',
    'flutter': 'identify_flutter_build',
    'navegador': 'capture_browser_scenario',
    'electron-execucao': 'capture_electron_scenario',
    'frida': 'start_frida_session',
    'rede': 'inspect_web_network_capture',
    'wasm': 'inspect_wasm_artifact',
    'firmware': 'inspect_firmware_regions',
    'sqlite': 'inspect_sqlite_database',
    'processo': 'capture_process_scenario',
    'apple': 'inspect_macho',
}
# Com alvo fechado, a tool nativa responde só "target_required" e esconde que não
# há motor; quem decide a rota é a lista de motores.
DEPENDE_DE_MOTOR = {'nativo'}


class ReaIndisponivel(Exception):
    """Não houve resposta utilizável do REA."""


def versao_registrada(contrato=CONTRATO):
    try:
        dados = yaml.safe_load(Path(contrato).read_text(encoding='utf-8'))
        binding = next(item for lista in dados.values() if isinstance(lista, list)
                       for item in lista if isinstance(item, dict) and item.get('id') == 'rea-local')
        return re.search(r'rea-agents (\d+\.\d+\.\d+)', binding['identity']).group(1)
    except (OSError, yaml.YAMLError, KeyError, TypeError, StopIteration, AttributeError) as erro:
        raise ReaIndisponivel('binding rea-local sem "rea-agents X.Y.Z" em identity') from erro


def localizar(informado=None):
    """Acha rea.mjs a partir do executável instalado; nunca usa npx."""
    if informado:
        caminho = Path(informado)
        if not caminho.is_file():
            raise ReaIndisponivel(f'rea.mjs não encontrado: {informado}')
        return caminho
    comando = shutil.which('rea')
    if not comando:
        raise ReaIndisponivel('rea não está no PATH: instalar rea-agents por npm global depende de aprovação')
    # No Windows o npm cria um invólucro; nos demais, um link para rea.mjs.
    for caminho in (Path(comando).parent / 'node_modules/rea-agents/scripts/rea.mjs', Path(comando).resolve()):
        if caminho.name == 'rea.mjs' and caminho.is_file():
            return caminho
    raise ReaIndisponivel(f'instalação do rea-agents não reconhecida a partir de {comando}')


def consultar(comando, limite_s=60):
    """Uma conversa MCP por stdio: initialize, binary_session e fim."""
    try:
        processo = subprocess.Popen(comando, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL)
    except OSError as erro:
        raise ReaIndisponivel(f'não foi possível iniciar o REA: {erro}') from erro
    vigia = threading.Timer(limite_s, processo.kill)
    vigia.start()

    def enviar(mensagem):
        processo.stdin.write((json.dumps({'jsonrpc': '2.0', **mensagem}) + '\n').encode())
        processo.stdin.flush()

    def esperar(numero):
        for linha in processo.stdout:
            mensagem = json.loads(linha)
            if mensagem.get('id') != numero:
                continue
            if 'error' in mensagem:
                raise ReaIndisponivel(f'REA recusou a consulta: {mensagem["error"].get("message")}')
            return mensagem['result']
        raise ReaIndisponivel(f'REA encerrou sem responder (limite de {limite_s} s)')

    try:
        enviar({'id': 1, 'method': 'initialize', 'params': {
            'protocolVersion': '2025-06-18', 'capabilities': {},
            'clientInfo': {'name': 'elpis', 'version': '1'}}})
        esperar(1)
        enviar({'method': 'notifications/initialized'})
        enviar({'id': 2, 'method': 'tools/call', 'params': {'name': 'binary_session', 'arguments': {}}})
        return esperar(2)['structuredContent']['result']
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as erro:
        raise ReaIndisponivel(f'resposta inesperada do REA: {type(erro).__name__}') from erro
    finally:
        vigia.cancel()
        try:
            processo.stdin.close()
            processo.wait(15)
        except (OSError, subprocess.TimeoutExpired):
            processo.kill()
            processo.wait()
        processo.stdout.close()


def avaliar(sessao, esperada, exigidas=()):
    """Compara a sessão com a versão registrada e classifica cada rota."""
    try:
        instalada = sessao['server_identity']['package']['version']
        grupos = {nome: grupo for grupo in sessao['tool_availability']['groups'] for nome in grupo['names']}
        motores = [{'motor': item['provider']['id'], 'disponivel': item['availability']['status'] == 'available',
                    'motivo': item['availability'].get('reason')} for item in sessao['analysis_provider_candidates']]
    except (KeyError, TypeError) as erro:
        raise ReaIndisponivel(f'sessão do REA sem o campo esperado: {erro}') from erro
    rotas = {}
    for rota, operacao in ROTAS.items():
        grupo, motivo = grupos.get(operacao), None
        if grupo is None:
            motivo = 'operação ausente nesta versão'
        elif rota in DEPENDE_DE_MOTOR:
            if not any(item['disponivel'] for item in motores):
                motivo = 'nenhum motor nativo configurado; veja motores'
        # "target_required" só pede open_binary: a rota existe.
        elif not grupo['available'] and grupo['reason'] != 'target_required':
            motivo = f'{grupo["reason"]}: {grupo["remediation"]}'
        rotas[rota] = {'disponivel': motivo is None, 'operacao': operacao, 'motivo': motivo}
    falhas = []
    if instalada != esperada:
        falhas.append(f'versão instalada {instalada} difere da registrada {esperada}')
    falhas += [f'rota {rota} indisponível: {rotas[rota]["motivo"]}' for rota in exigidas
               if not rotas[rota]['disponivel']]
    return {'versao': VERSAO, 'resultado': 'falha' if falhas else 'ok', 'rea-instalado': instalada,
            'rea-registrado': esperada, 'rotas': rotas, 'motores': motores, 'falhas': falhas}


def main(argumentos=None):
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding='utf-8', errors='backslashreplace')
    leitor = argparse.ArgumentParser(description='Confere versão e rotas do REA, só leitura.')
    leitor.add_argument('--exigir', nargs='+', choices=sorted(ROTAS), default=[], metavar='ROTA',
                        help='falha se a rota não estiver disponível: ' + ', '.join(sorted(ROTAS)))
    leitor.add_argument('--rea', metavar='CAMINHO', help='rea.mjs, quando não estiver no PATH')
    opcoes = leitor.parse_args(argumentos)
    try:
        esperada = versao_registrada()
        node = shutil.which('node')
        if not node:
            raise ReaIndisponivel('node não está no PATH')
        relatorio = avaliar(consultar([node, str(localizar(opcoes.rea)), 'mcp']), esperada, opcoes.exigir)
    except ReaIndisponivel as erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        return 2
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))
    return 1 if relatorio['falhas'] else 0


if __name__ == '__main__':
    sys.exit(main())
