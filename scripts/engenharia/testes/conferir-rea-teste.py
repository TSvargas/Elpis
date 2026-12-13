#!/usr/bin/env python3
"""Testes autocontidos de conferir-rea.py.

Fonte: ficha engenharia-reversa v2, 13-12-2026. Um servidor MCP falso responde no
formato de binary_session do rea-agents 6.7.0; o REA real não é chamado.
"""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / 'conferir-rea.py'
especificacao = importlib.util.spec_from_file_location('conferir_rea', SCRIPT)
modulo = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(modulo)

SERVIDOR = '''
import json, sys, time
sessao = json.loads(open(sys.argv[1], encoding="utf-8").read())
recebidas = []
for linha in sys.stdin:
    pedido = json.loads(linha)
    recebidas.append([pedido["method"], pedido.get("params", {}).get("name")])
    if pedido["method"] == "initialize":
        print(json.dumps({"jsonrpc": "2.0", "method": "notifications/message", "params": {}}), flush=True)
        print(json.dumps({"jsonrpc": "2.0", "id": pedido["id"], "result": {}}), flush=True)
    elif pedido["method"] == "tools/call":
        if sessao == "mudo":
            time.sleep(60)
        if sessao == "encerra":
            sys.exit(0)
        if sessao == "recusa":
            corpo = {"error": {"code": -1, "message": "negado"}}
        else:
            corpo = {"result": {"structuredContent": {"result": sessao}}}
        print(json.dumps({"jsonrpc": "2.0", "id": pedido["id"], **corpo}), flush=True)
open(sys.argv[1] + ".pedidos", "w", encoding="utf-8").write(json.dumps(recebidas))
'''


def sessao(versao='6.7.0', motor=False, **motivos):
    """Sessão com todas as rotas disponíveis, salvo as de `motivos`."""
    grupos = []
    for rota, operacao in modulo.ROTAS.items():
        motivo = motivos.get(rota, 'available')
        if motivo != 'ausente':
            grupos.append({'names': [operacao], 'available': motivo == 'available', 'reason': motivo,
                           'remediation': None if motivo == 'available' else 'Configure o motor.'})
    return {
        'server_identity': {'package': {'name': 'rea-agents', 'version': versao}},
        'tool_availability': {'groups': grupos},
        'analysis_provider_candidates': [{
            'provider': {'id': 'ghidra'},
            'availability': {'status': 'available' if motor else 'unavailable', 'reason': None if motor else 'ausente'}}],
    }


class ConferirReaTeste(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory(prefix='elpis-rea-teste-')
        self.addCleanup(temporario.cleanup)
        self.base = Path(temporario.name)
        self.servidor = self.base / 'servidor.py'
        self.servidor.write_text(SERVIDOR, encoding='utf-8')
        self.dados = self.base / 'sessao.json'

    def comando(self, conteudo):
        self.dados.write_text(json.dumps(conteudo), encoding='utf-8')
        return [sys.executable, str(self.servidor), str(self.dados)]

    def contrato(self, identity):
        caminho = self.base / 'contrato.yaml'
        caminho.write_text(f'version: v1\nbindings:\n- id: outro\n- id: rea-local\n  identity: {identity}\n', encoding='utf-8')
        return caminho

    def principal(self, conteudo, *argumentos):
        """Executa main() contra o servidor falso; devolve (código, saída, erro)."""
        comando, consultar = self.comando(conteudo), modulo.consultar
        saida, erro = (io.TextIOWrapper(io.BytesIO(), encoding='utf-8') for _ in range(2))
        with mock.patch.object(modulo, 'versao_registrada', return_value='6.7.0'), \
                mock.patch.object(modulo, 'localizar', return_value=Path('rea.mjs')), \
                mock.patch.object(modulo.shutil, 'which', return_value='node'), \
                mock.patch.object(modulo, 'consultar', lambda _: consultar(comando)), \
                contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            codigo = modulo.main(list(argumentos))
        textos = []
        for fluxo in (saida, erro):
            fluxo.flush()
            textos.append(fluxo.buffer.getvalue().decode('utf-8'))
        return codigo, *textos

    def test_rotas_disponiveis_e_motor_ausente(self):
        relatorio = modulo.avaliar(sessao(nativo='target_required', artefato='target_required',
                                          android='provider_missing', wasm='ausente'), '6.7.0')
        rotas = relatorio['rotas']
        self.assertEqual(relatorio['resultado'], 'ok')
        self.assertTrue(rotas['javascript']['disponivel'])
        self.assertTrue(rotas['artefato']['disponivel'], 'falta só open_binary')
        self.assertFalse(rotas['nativo']['disponivel'], 'target_required não pode esconder a falta de motor')
        self.assertIn('provider_missing', rotas['android']['motivo'])
        self.assertIn('ausente nesta versão', rotas['wasm']['motivo'])

    def test_motor_configurado_libera_a_rota_nativa(self):
        relatorio = modulo.avaliar(sessao(motor=True, nativo='target_required'), '6.7.0', ['nativo'])
        self.assertEqual((relatorio['resultado'], relatorio['falhas']), ('ok', []))

    def test_versao_diferente_e_rota_exigida(self):
        relatorio = modulo.avaliar(sessao(versao='6.8.0', android='provider_missing'), '6.7.0', ['android'])
        self.assertEqual(relatorio['resultado'], 'falha')
        self.assertEqual(len(relatorio['falhas']), 2)
        self.assertIn('6.8.0', relatorio['falhas'][0])
        self.assertIn('android', relatorio['falhas'][1])

    def test_sessao_sem_campo_esperado(self):
        with self.assertRaises(modulo.ReaIndisponivel):
            modulo.avaliar({'server_identity': {}}, '6.7.0')

    def test_conversa_chama_so_binary_session(self):
        esperado = sessao()
        self.assertEqual(modulo.consultar(self.comando(esperado)), esperado)
        pedidos = json.loads(Path(str(self.dados) + '.pedidos').read_text(encoding='utf-8'))
        self.assertEqual(pedidos, [['initialize', None], ['notifications/initialized', None], ['tools/call', 'binary_session']])

    def test_servidor_que_recusa_encerra_ou_trava(self):
        for conteudo, limite in (('recusa', 30), ('encerra', 30), ('mudo', 2)):
            with self.subTest(conteudo):
                inicio = time.monotonic()
                with self.assertRaises(modulo.ReaIndisponivel):
                    modulo.consultar(self.comando(conteudo), limite)
                self.assertLess(time.monotonic() - inicio, 25)
        with self.assertRaises(modulo.ReaIndisponivel):
            modulo.consultar([str(self.base / 'inexistente')])

    def test_codigos_de_saida(self):
        codigo, saida, _ = self.principal(sessao(), '--exigir', 'javascript')
        self.assertEqual((codigo, json.loads(saida)['versao']), (0, 'elpis-rea-v1'))
        codigo, saida, _ = self.principal(sessao(versao='6.6.0'))
        self.assertEqual((codigo, json.loads(saida)['resultado']), (1, 'falha'))
        codigo, saida, erro = self.principal('recusa')
        self.assertEqual((codigo, saida), (2, ''))
        self.assertIn('negado', erro)

    def test_versao_vem_do_binding(self):
        self.assertEqual(modulo.versao_registrada(self.contrato('node com rea-agents 1.2.3 instalado')), '1.2.3')
        for identity in ('sem versão', '[lista]'):
            with self.subTest(identity), self.assertRaises(modulo.ReaIndisponivel):
                modulo.versao_registrada(self.contrato(identity))
        self.assertRegex(modulo.versao_registrada(), r'^\d+\.\d+\.\d+$')

    def test_localizar_nas_duas_formas_de_instalacao(self):
        instalado = self.base / 'npm/node_modules/rea-agents/scripts/rea.mjs'
        instalado.parent.mkdir(parents=True)
        instalado.write_text('', encoding='utf-8')
        with mock.patch.object(modulo.shutil, 'which', return_value=str(self.base / 'npm/rea.cmd')):
            self.assertEqual(modulo.localizar(), instalado)
        with mock.patch.object(modulo.shutil, 'which', return_value=str(instalado)):
            self.assertEqual(modulo.localizar(), instalado.resolve())
        for achado in (None, str(self.base / 'estranho/rea')):
            with self.subTest(achado), mock.patch.object(modulo.shutil, 'which', return_value=achado), \
                    self.assertRaises(modulo.ReaIndisponivel):
                modulo.localizar()
        with self.assertRaises(modulo.ReaIndisponivel):
            modulo.localizar(str(self.base / 'nada.mjs'))


if __name__ == '__main__':
    unittest.main()
