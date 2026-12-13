#!/usr/bin/env python3
"""Testes autocontidos de conferir-evidencia.py.

Fonte: ficha engenharia-reversa v2, 13-12-2026. Os pacotes são montados aqui, no
formato exportado pelo rea-agents 6.7.0; os IDs usam uma conta independente da
do script.
"""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'conferir-evidencia.py'
especificacao = importlib.util.spec_from_file_location('conferir_evidencia', SCRIPT)
modulo = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(modulo)


def registro(operacao, confianca='derived', vinculos=(), **resultado):
    """Registro com ID calculado só por json.dumps, válido para chave e valor simples."""
    corpo = {
        'subject': {'digest': {'sha256': 'a' * 64}, 'format': 'directory', 'architecture': None},
        'operation': operacao, 'confidence': confianca, 'authority': 'shipped-artifact',
        'normalized_result': resultado, 'limitations': ['Só leitura.'], 'evidence_links': list(vinculos),
    }
    texto = json.dumps(corpo, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    corpo['subject'].update(name='web', local_path='C:\\alvo\\web')
    return {**corpo, 'evidence_id': 'ev_' + hashlib.sha256(texto.encode()).hexdigest()}


class ConferirEvidenciaTeste(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory(prefix='elpis-evidencia-teste-')
        self.addCleanup(temporario.cleanup)
        self.base = Path(temporario.name)
        self.mae = registro('analyze_javascript_application', acao='análise')
        self.visao = registro('inspect_analysis_view', vinculos=[self.mae['evidence_id']], linha=2054)
        self.replay = registro('capture_browser_scenario', 'observed', status=200)
        self.incognita = {'unknown_id': 'unk_' + 'c' * 64, 'status': 'open',
                          'mutation_evidence_ids': [self.mae['evidence_id']],
                          'supporting_evidence_ids': [], 'contradicting_evidence_ids': []}
        self.pacote = {'records': [self.mae, self.visao, self.replay], 'unknowns': [self.incognita]}

    def rodar(self, pacote=None, relatorio=None, codigo=0):
        arquivo = self.base / 'pacote.json'
        conteudo = pacote if isinstance(pacote, str) else json.dumps(pacote or self.pacote, ensure_ascii=False)
        arquivo.write_text(conteudo, encoding='utf-8')
        argumentos = []
        if relatorio is not None:
            (self.base / 'relatorio.md').write_text(relatorio, encoding='utf-8')
            argumentos = ['--relatorio', str(self.base / 'relatorio.md')]
        processo = subprocess.run([sys.executable, '-B', str(SCRIPT), str(arquivo), *argumentos],
                                  capture_output=True, text=True, encoding='utf-8', timeout=60)
        self.assertEqual(processo.returncode, codigo, processo.stdout + processo.stderr)
        return json.loads(processo.stdout) if processo.stdout else processo.stderr

    def achado(self, nome='A1', confianca='derived', evidencia=None):
        evidencia = evidencia or self.visao['evidence_id'][:20]
        return f'### {nome} — título\n\n- **Confiança:** {confianca}\n- **Evidência:** `{evidencia}`,\n  linha 2054\n\nTexto.\n\n'

    def relatorio(self, *achados):
        return '# Relatório\n\n## Achados\n\n' + ''.join(achados) + f'## Incógnitas\n\n- {self.incognita["unknown_id"]}\n'

    def falhas(self, **opcoes):
        return ' | '.join(self.rodar(codigo=1, **opcoes)['falhas'])

    def test_pacote_integro(self):
        saida = self.rodar()
        self.assertEqual((saida['versao'], saida['resultado'], len(saida['registros'])), ('elpis-evidencia-v1', 'integro', 3))
        self.assertEqual(saida['incognitas-abertas'], [self.incognita['unknown_id']])

    def test_renomear_o_alvo_nao_quebra_e_alterar_o_resultado_quebra(self):
        pacote = copy.deepcopy(self.pacote)
        pacote['records'][0]['subject'].update(name='outro', local_path='/tmp/outro')
        self.rodar(pacote)
        for campo, valor in (('normalized_result', {'acao': 'outra'}), ('confidence', 'observed'), ('limitations', [])):
            with self.subTest(campo):
                alterado = copy.deepcopy(self.pacote)
                alterado['records'][0][campo] = valor
                self.assertIn('conteúdo alterado', self.falhas(pacote=alterado))

    def test_vinculo_quebrado_repetido_e_id_malformado(self):
        self.assertIn('vínculo quebrado', self.falhas(pacote={'records': [self.visao], 'unknowns': []}))
        self.assertIn('unk_', self.falhas(pacote={'records': [self.replay], 'unknowns': [self.incognita]}))
        self.assertIn('repetido', self.falhas(pacote={'records': [self.mae, self.mae], 'unknowns': []}))
        self.assertIn('malformado', self.falhas(pacote={'records': [{**self.mae, 'evidence_id': 'ev_1'}], 'unknowns': []}))

    def test_relatorio_coerente(self):
        texto = self.relatorio(self.achado(), self.achado('A2', 'observed', self.replay['evidence_id']),
                               self.achado('A3', 'inferred'))
        achados = self.rodar(relatorio=texto)['achados']
        self.assertEqual([item['achado'] for item in achados], ['A1', 'A2', 'A3'])
        self.assertEqual(achados[0]['evidencias'], [self.visao['evidence_id']])

    def test_relatorio_que_promete_demais_ou_cita_mal(self):
        casos = {
            'acima da evidência': self.relatorio(self.achado(confianca='observed')),
            'não existe no pacote': self.relatorio(self.achado(evidencia='ev_' + '0' * 64)),
            'curta demais': self.relatorio(self.achado(evidencia='ev_abc')),
            'confiança ausente': self.relatorio(self.achado(confianca='certeza')),
            'achado repetido': self.relatorio(self.achado(), self.achado()),
            'sem evidência válida': self.relatorio('### A1 — título\n\n- **Confiança:** inferred\n\n'),
            'sem achado no formato': self.relatorio(),
            'incógnita aberta fora': '# R\n\n' + self.achado(),
        }
        for esperado, texto in casos.items():
            with self.subTest(esperado):
                self.assertIn(esperado, self.falhas(relatorio=texto))

    def test_evidencia_de_um_achado_nao_vale_para_o_anterior(self):
        texto = self.relatorio('### A1 — sem fonte\n\n- **Confiança:** derived\n\n', self.achado('A2'))
        self.assertIn('A1: sem evidência válida', self.falhas(relatorio=texto))

    def test_citacao_ambigua(self):
        iguais = {'ev_' + '1' * 63 + fim: {'confidence': 'derived'} for fim in '23'}
        self.assertIn('ambígua', modulo.resolver('ev_' + '1' * 20, iguais)[1])

    def test_entrada_ilegivel(self):
        for conteudo in ('{', '[]', '{"records": []}', '{"records": [], "unknowns": []}',
                         '{"records": [1], "unknowns": []}', '{"records": [], "records": [], "unknowns": []}'):
            with self.subTest(conteudo):
                self.assertIn('ERRO', self.rodar(conteudo, codigo=2))

    def test_canonico_rfc_8785(self):
        # Esperados conferidos com JSON.stringify do Node 24.14.0.
        numeros = {0.1: '0.1', 1.0: '1', -2.5: '-2.5', 1e-7: '1e-7', 1.5e-7: '1.5e-7', 0.000001: '0.000001',
                   1e20: '100000000000000000000', 1e21: '1e+21', 1.25e300: '1.25e+300', 123.456: '123.456',
                   -0.0: '0', 5e-324: '5e-324', 333333333.33333329: '333333333.3333333'}
        for valor, esperado in numeros.items():
            with self.subTest(valor):
                self.assertEqual(modulo.numero_es(valor), esperado)
        # U+1F600 vem antes de U+FB33 em UTF-16, e depois em ordem de código.
        self.assertEqual(modulo.canonico({'\ufb33': 1, '\U0001f600': 2, 'a': [True, None, 'é\n']}),
                         '{"a":[true,null,"é\\n"],"\U0001f600":2,"\ufb33":1}')
        self.assertEqual(modulo.canonico('\ud800'), '"\\ud800"')


if __name__ == '__main__':
    unittest.main()
