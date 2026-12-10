#!/usr/bin/env python3
"""Regressões autocontidas do contrato de saúde da Elpis, ficha v3 de 09-12-2026.

Usa apenas a biblioteca padrão, o detector ao lado e fixtures próprias. Não lê
política, memória, referências ou outros arquivos da instalação real.
"""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'checar-saude.py'
HOJE = '2026-12-09'


def politica_minima():
    return {
        'formato': 'elpis-saude-politica-v1', 'severidades': {},
        'pesos': {'sempre-carregado': ['AGENTS.md', 'memoria:MEMORY.md'],
                  'regra': ['kb/_index.yaml', 'tasks/*'], 'historico': ['ledger.md']},
        'estrutura': {'timeout_s': 2, 'ferramentas': [], 'comandos': [],
                      'suites': 'scripts/*/testes/*-teste.py'},
        'referencias': {
            'prefixos': ['kb/', 'tasks/', 'workflows/', 'scripts/', 'artefatos/'],
            'ignorar': ['ignorar/'], 'ledgers': ['ledger.md'],
            'estado_runtime': ['workflows/.estado/'],
            'runtime_home': ['~/.local/', '~/.config/', '~/.cache/'],
            'placeholder': r'(<|\{|\*|\$|AAAA|CNPJ|NOME|\bID\b)',
            'mencao_de_ausencia': r'(removid|apagad|não existe|ausente)',
            'repositorios_irmaos': [],
        },
        'frescor': {
            'indice_kb': 'kb/_index.yaml', 'registro_integracoes': 'integracoes.yaml',
            'padrao_pendente': r'(ativa[çc][ãa]o|valida[çc][ãa]o autenticada)[^.\n]{0,20}pendentes?',
            'padrao_ativo': r'(validad[ao]|ativad[ao]) em \d{2}-\d{2}-\d{4}|ceiling DENTRO',
            'validade_evidencia_dias': 30,
            'fatos_com_dono': [{'padrao': r'Orison Design System\s+v?\d',
                               'dono': 'catálogo de design', 'permitido_em': ['permitido/*']}],
        },
        'contexto': {'aviso_fracao': 0.8, 'arquivos': [], 'grupos': []},
        'memoria': {'max_linhas': 40, 'indice_max_linhas': 150},
        'residuos': {'temporarios': 'artefatos/temporarios/', 'temporario_dias': 14,
                     'nao_versionado_dias': 2, 'ignorar_nao_versionado': ['artefatos/temporarios/']},
        'jardinagem': {'codigos': ['REF-QUEBRADA', 'REF-AMBIGUA',
                                  'FRESCOR-ESTADO-CONTRADIZ-REGISTRO', 'FRESCOR-FATO-FORA-DO-DONO'],
                      'fora_do_escopo': ['AGENTS.md', 'protegido/']},
        'excecoes': [],
    }


def digest(codigo, path=None, alvo=None):
    return hashlib.sha256(f'{codigo}\0{path or ""}\0{alvo or ""}'.encode()).hexdigest()[:12]


def snapshot(pasta):
    return {p.relative_to(pasta).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in pasta.rglob('*') if p.is_file()}


class SaudeTeste(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory(prefix='elpis-saude-teste-')
        self.addCleanup(temporario.cleanup)
        self.base = Path(temporario.name)
        self.raiz, self.home, self.memoria = [self.base / n for n in ('raiz', 'home', 'memoria')]
        for p in (self.raiz, self.home, self.memoria):
            p.mkdir()
        self.politica = self.base / 'politica.json'
        self.relatorio = self.base / 'saida.json'
        self.p = politica_minima()
        self.escrever('kb/_index.yaml', json.dumps({'domains': {}}))
        self.escrever('integracoes.yaml', json.dumps({'integrations': []}))
        self.salvar_politica()

    def escrever(self, nome, conteudo, raiz=None):
        path = (raiz or self.raiz) / nome
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(conteudo, encoding='utf-8')
        return path

    def salvar_politica(self):
        self.politica.write_text(json.dumps(self.p), encoding='utf-8')

    def rodar(self, *args, codigo=0, dimensoes=None, cwd=None):
        self.salvar_politica()
        cmd = [sys.executable, '-B', str(SCRIPT), '--raiz', str(self.raiz),
               '--politica', str(self.politica), '--memoria', str(self.memoria),
               '--hoje', HOJE, '--json', str(self.relatorio)]
        if dimensoes:
            cmd += ['--dimensao', *dimensoes]
        resultado = subprocess.run(cmd + list(args), cwd=cwd or self.base,
                                   env={'HOME': str(self.home), 'PATH': os.defpath},
                                   capture_output=True, text=True, timeout=20)
        self.assertEqual(resultado.returncode, codigo, resultado.stderr + resultado.stdout)
        destino_json = self.relatorio
        for i, arg in enumerate(args):
            if arg == '--json':
                nome = args[i+1]
                destino_json = self.home / nome[2:] if nome.startswith('~/') else Path(nome)
        relatorio = json.loads(destino_json.read_text()) if codigo != 2 else None
        return relatorio, resultado

    def achar(self, relatorio, codigo, path=None, alvo=None, severidade='P1', peso='demanda'):
        encontrados = [a for a in relatorio['achados'] if (a['codigo'], a['path'], a['alvo']) == (codigo, path, alvo)]
        self.assertEqual(len(encontrados), 1, relatorio['achados'])
        achado = encontrados[0]
        self.assertEqual(achado['id'], digest(codigo, path, alvo))
        self.assertEqual((achado['severidade'], achado['peso']), (severidade, peso))
        return achado

    def frescor_fixture(self, nota='ativação pendente', ceiling='DENTRO', data='2026-12-01'):
        self.escrever('kb/_index.yaml', json.dumps({'domains': {'teste': {
            'path': 'teste', 'references': [{'name': 'api', 'note': nota}]}}}))
        self.escrever('integracoes.yaml', json.dumps({'integrations': [
            {'id': 'api-b', 'kb_domain': 'teste', 'ceiling': ceiling, 'validated': data},
            {'id': 'api-a', 'kb_domain': 'teste', 'ceiling': ceiling, 'validated': data}]}))

    def base_comparacao(self):
        relatorio, _ = self.rodar(dimensoes=['referencias'])
        path = self.base / 'antes.json'
        path.write_text(json.dumps(relatorio))
        return path

    def test_arvore_limpa_e_schema(self):
        relatorio, _ = self.rodar()
        self.assertEqual(relatorio['achados'], [])
        self.assertEqual(relatorio['resumo'], {'P0': 0, 'P1': 0, 'P2': 0})
        self.assertEqual(set(relatorio), {'formato', 'gerado_em', 'hoje', 'raiz', 'politica',
                         'politica_sha256', 'dimensoes', 'dimensoes_puladas', 'resumo',
                         'achados', 'excecoes_aplicadas', 'pulados'})
        self.assertEqual(relatorio['formato'], 'elpis-saude-v1')
        self.assertEqual(relatorio['dimensoes'], ['estrutura', 'referencias', 'frescor', 'contexto', 'memoria', 'residuos'])
        self.assertEqual(relatorio['politica_sha256'], hashlib.sha256(self.politica.read_bytes()).hexdigest())

    def test_estrutura_codigos(self):
        self.p['estrutura']['ferramentas'] = ['ferramenta-elpis-inexistente']
        self.p['estrutura']['comandos'] = [{'id': 'ruim', 'cmd': [sys.executable, '-c',
                                          'print("primeira"); print("decisiva"); raise SystemExit(7)'], 'severidade': 'P1'}]
        self.escrever('scripts/area/sem.py', 'pass\n')
        self.escrever('scripts/area/testes/falha-teste.py', 'raise SystemExit(1)\n')
        r, _ = self.rodar(dimensoes=['estrutura'])
        self.achar(r, 'EST-FERRAMENTA-AUSENTE', alvo='ferramenta-elpis-inexistente', severidade='P0')
        self.assertEqual(self.achar(r, 'EST-COMANDO-FALHOU', alvo='ruim')['detalhe'], 'decisiva')
        self.achar(r, 'EST-SCRIPT-SEM-TESTE', 'scripts/area/sem.py', severidade='P2')
        self.achar(r, 'EST-SUITE-FALHOU', 'scripts/area/testes/falha-teste.py', severidade='P0')

    def test_timeout_comando_e_suite(self):
        self.p['estrutura']['timeout_s'] = 0.1
        self.p['estrutura']['comandos'] = [{'id': 'lento', 'cmd': [sys.executable, '-c',
                                          'import time; time.sleep(5)'], 'severidade': 'P0'}]
        self.escrever('scripts/area/testes/lento-teste.py', 'import time; time.sleep(5)\n')
        r, _ = self.rodar(dimensoes=['estrutura'])
        self.assertIn('Timeout', self.achar(r, 'EST-COMANDO-FALHOU', alvo='lento', severidade='P0')['detalhe'])
        self.assertIn('Timeout', self.achar(r, 'EST-SUITE-FALHOU', 'scripts/area/testes/lento-teste.py', severidade='P0')['detalhe'])

    def test_comando_python_nao_grava_bytecode_na_raiz(self):
        self.escrever('modulo_saude.py', 'VALOR = 1\n')
        self.p['estrutura']['comandos'] = [{'id': 'importacao',
            'cmd': [sys.executable, '-c', 'import modulo_saude; assert modulo_saude.VALOR == 1'],
            'severidade': 'P0'}]
        antes = snapshot(self.raiz)
        r, _ = self.rodar(dimensoes=['estrutura'])
        self.assertEqual(r['achados'], [])
        self.assertEqual(snapshot(self.raiz), antes, 'Comando Python gravou bytecode na raiz.')

    def test_rapido_nao_executa_e_excecoes_de_checagem_pulada(self):
        marcador = self.base / 'executou'
        cmd = [sys.executable, '-c', f'from pathlib import Path; Path({str(marcador)!r}).touch()']
        self.p['estrutura']['comandos'] = [{'id': 'sentinela', 'cmd': cmd, 'severidade': 'P0'}]
        self.escrever('scripts/area/testes/sentinela-teste.py', cmd[-1])
        self.p['excecoes'] = [{'codigo': 'EST-SUITE-FALHOU', 'path': 'x', 'motivo': 'teste'}]
        r, _ = self.rodar('--rapido', dimensoes=['estrutura'])
        self.assertFalse(marcador.exists())
        self.assertEqual(r['achados'], [])
        self.assertIn('estrutura.comandos', r['dimensoes_puladas'])
        self.assertIn('estrutura.suites', r['dimensoes_puladas'])

    def test_ref_quebrada_identidade_linhas_e_peso(self):
        self.escrever('AGENTS.md', '`kb/morto.md`\n\n`kb/morto.md` e `kb/morto.md`\n')
        r, _ = self.rodar(dimensoes=['referencias'])
        a = self.achar(r, 'REF-QUEBRADA', 'AGENTS.md', 'kb/morto.md', peso='sempre-carregado')
        self.assertEqual(a['linha'], 1)
        self.assertIn('Linhas: 1, 3.', a['detalhe'])
        self.assertEqual(len(r['achados']), 1)
        self.assertEqual(set(a), {'id', 'codigo', 'dimensao', 'severidade', 'peso', 'path', 'linha',
                                  'alvo', 'detalhe', 'sugestao', 'candidatos'})

    def test_alvo_local_ausente_numa_copia_nao_quebra(self):
        self.p['referencias']['ignorar'] = ['artefatos/temporarios/']
        self.escrever('AGENTS.md', '`artefatos/temporarios/x/ficha.md`\n`workflows/.estado/y.md`\n'
                      '`artefatos/local.json`\n`kb/morto.md`\n')
        self.escrever('.gitignore', 'artefatos/local.json\n')
        subprocess.run(['git', 'init', '-q', str(self.raiz)], check=True, timeout=10)
        r, _ = self.rodar(dimensoes=['referencias'])
        self.assertEqual([(a['codigo'], a['alvo']) for a in r['achados']],
                         [('REF-QUEBRADA', 'kb/morto.md')])

    def test_alvo_local_com_pasta_presente_segue_conferido(self):
        self.p['referencias']['ignorar'] = ['artefatos/temporarios/']
        self.escrever('artefatos/temporarios/outro/ficha.md', 'ok')
        self.escrever('AGENTS.md', '`artefatos/temporarios/x/ficha.md`\n')
        r, _ = self.rodar(dimensoes=['referencias'])
        self.achar(r, 'REF-QUEBRADA', 'AGENTS.md', 'artefatos/temporarios/x/ficha.md',
                   peso='sempre-carregado')

    def test_ambigua_e_referencia_completa(self):
        irmao = self.home / 'irmao'
        self.escrever('kb/origem.md', 'ok', irmao)
        self.p['referencias']['repositorios_irmaos'] = ['~/irmao']
        self.escrever('tasks/doc.md', '`kb/origem.md`\n`~/irmao/kb/origem.md`\n')
        r, _ = self.rodar(dimensoes=['referencias'])
        a = self.achar(r, 'REF-AMBIGUA', 'tasks/doc.md', 'kb/origem.md', severidade='P2', peso='regra')
        self.assertEqual(a['sugestao'], '~/irmao/kb/origem.md')
        self.assertEqual(a['candidatos'], [])
        self.assertEqual(len(r['achados']), 1)

    def test_ambigua_varios_irmaos(self):
        for nome in ('a', 'b'):
            self.escrever('kb/x.md', 'ok', self.home / nome)
        self.p['referencias']['repositorios_irmaos'] = ['~/b', '~/a']
        self.escrever('doc.md', '`kb/x.md`')
        r, _ = self.rodar(dimensoes=['referencias'])
        a = self.achar(r, 'REF-AMBIGUA', 'doc.md', 'kb/x.md', severidade='P2')
        self.assertIsNone(a['sugestao'])
        self.assertEqual(a['candidatos'], ['~/a/kb/x.md', '~/b/kb/x.md'])

    def test_falsos_positivos(self):
        self.escrever('kb/existe.md', 'ok')
        (self.raiz / 'kb/pasta').mkdir()
        self.escrever('ledger.md', '`kb/morto.md`')
        self.escrever('ignorar/doc.md', '`kb/morto.md`')
        self.escrever('node_modules/doc.md', '`kb/morto.md`')
        self.escrever('doc.md', '\n'.join([
            '`kb/existe.md:2` `kb/existe.md:2-9` `kb/existe.md#ancora` `kb/pasta/`',
            '`kb/caminho com espaço.md`', '```md', '`kb/na-cerca.md`', '```',
            '`kb/{nome}.md`', 'arquivo removido', '`kb/anterior.md`', '', '',
            '`kb/mesma.md` não existe', '', '', '`kb/seguinte.md`', 'arquivo ausente',
            '`~/.local/estado` `~/.config/config`', str(self.home / '.cache/estado'),
        ]))
        r, _ = self.rodar(dimensoes=['referencias'])
        self.assertEqual(r['achados'], [])
        self.assertGreater(r['pulados']['doc.md'], 0)

    def test_sugestoes_unica_link_definicao_home_absoluto(self):
        self.escrever('kb/novo/unico.md', 'ok')
        self.escrever('docs/doc.md', '[x](../kb/velho/unico.md:2#ancora)\n[r]: ../kb/antes/unico.md\n`kb/velho/unico.md`')
        self.escrever('novo/local.md', 'ok', self.home / 'irmao')
        self.p['referencias']['repositorios_irmaos'] = ['~/irmao']
        self.escrever('home.md', '~/irmao/velho/local.md\n' + str(self.home / 'irmao/outro/local.md'))
        r, _ = self.rodar(dimensoes=['referencias'])
        for alvo in ('../kb/velho/unico.md', '../kb/antes/unico.md'):
            self.assertEqual(self.achar(r, 'REF-QUEBRADA', 'docs/doc.md', alvo)['sugestao'], '../kb/novo/unico.md')
        self.assertEqual(self.achar(r, 'REF-QUEBRADA', 'docs/doc.md', 'kb/velho/unico.md')['sugestao'], 'kb/novo/unico.md')
        self.assertEqual(self.achar(r, 'REF-QUEBRADA', 'home.md', '~/irmao/velho/local.md')['sugestao'], '~/irmao/novo/local.md')
        self.assertEqual(self.achar(r, 'REF-QUEBRADA', 'home.md', str(self.home / 'irmao/outro/local.md'))['sugestao'], str(self.home / 'irmao/novo/local.md'))

    def test_sugestoes_ambiguas_limitadas_e_pastas_ignoradas(self):
        for i in range(7):
            self.escrever(f'kb/{i}/x.md', 'ok')
        self.escrever('ignorar/unico.md', 'ok')
        self.escrever('workflows/.estado/unico.md', 'ok')
        self.escrever('doc.md', '`kb/x.md`\n`kb/unico.md`')
        r, _ = self.rodar(dimensoes=['referencias'])
        a = self.achar(r, 'REF-QUEBRADA', 'doc.md', 'kb/x.md')
        self.assertIsNone(a['sugestao'])
        self.assertEqual(a['candidatos'], [f'kb/{i}/x.md' for i in range(5)])
        self.assertIsNone(self.achar(r, 'REF-QUEBRADA', 'doc.md', 'kb/unico.md')['sugestao'])

    def test_frescor_contradicao_indice_e_paragrafo(self):
        self.frescor_fixture('ATIVAÇÃO PENDENTE')
        self.escrever('kb/teste/index.md', '> **Evidência:** ATIVAÇÃO\n> PENDENTE\n\n- Evidência: ativação pendente\n')
        r, _ = self.rodar(dimensoes=['frescor'])
        self.achar(r, 'FRESCOR-ESTADO-CONTRADIZ-REGISTRO', 'kb/_index.yaml', 'api-a,api-b', peso='regra')
        a = self.achar(r, 'FRESCOR-ESTADO-CONTRADIZ-REGISTRO', 'kb/teste/index.md', 'api-a,api-b')
        self.assertEqual(a['linha'], 1)
        self.assertEqual(len(r['achados']), 2)

    def test_frescor_autoridade_e_grupo_vazio(self):
        self.frescor_fixture('ceiling dentro', ceiling='PENDENTE')
        r, _ = self.rodar(dimensoes=['frescor'])
        self.achar(r, 'FRESCOR-AUTORIDADE-ACIMA-DO-REGISTRO', 'kb/_index.yaml', 'api-a,api-b', peso='regra')
        self.escrever('integracoes.yaml', '{"integrations": []}')
        r, _ = self.rodar(dimensoes=['frescor'])
        self.assertEqual(r['achados'], [])

    def test_frescor_evidencia_data_texto_e_limite(self):
        self.frescor_fixture('sem estado', data='primeira 2026-11-08, outra 2026-12-08')
        r, _ = self.rodar(dimensoes=['frescor'])
        for ident in ('api-a', 'api-b'):
            self.achar(r, 'FRESCOR-EVIDENCIA-VENCIDA', 'integracoes.yaml', ident, severidade='P2')
        self.frescor_fixture('sem estado', data='2026-11-09')
        self.assertEqual(self.rodar(dimensoes=['frescor'])[0]['achados'], [])

    def test_frescor_fato_multilinha_e_exclusoes(self):
        self.escrever('doc.md', 'orison design system\nv4')
        self.escrever('permitido/copia.md', 'Orison Design System v4')
        self.escrever('workflows/.estado/copia.md', 'Orison Design System v4')
        r, _ = self.rodar(dimensoes=['frescor'])
        a = self.achar(r, 'FRESCOR-FATO-FORA-DO-DONO', 'doc.md', 'orison design system v4')
        self.assertIn('catálogo de design', a['detalhe'])
        self.assertEqual(len(r['achados']), 1)

    def test_contexto_orcamentos_bytes_grupos_e_home(self):
        self.escrever('AGENTS.md', 'é' * 6)
        self.escrever('aviso.txt', 'a' * 8)
        self.escrever('global.txt', 'a' * 11, self.home)
        self.p['contexto']['arquivos'] = [{'path': 'AGENTS.md', 'max_bytes': 10},
                                         {'path': 'aviso.txt', 'max_bytes': 10},
                                         {'path': '~/global.txt', 'max_bytes': 10},
                                         {'path': 'ausente', 'max_bytes': 1}]
        self.p['contexto']['grupos'] = [{'nome': 'teste', 'arquivos': ['AGENTS.md', 'ausente', 'memoria:MEMORY.md'],
                                       'max_bytes': 10, 'peso': 'sempre-carregado'}]
        r, _ = self.rodar(dimensoes=['contexto'])
        self.achar(r, 'CTX-ORCAMENTO-EXCEDIDO', 'AGENTS.md', peso='sempre-carregado')
        self.achar(r, 'CTX-ORCAMENTO-EXCEDIDO', '~/global.txt', severidade='P2')
        self.achar(r, 'CTX-ORCAMENTO-EXCEDIDO', 'grupo:teste', peso='sempre-carregado')
        self.achar(r, 'CTX-ORCAMENTO-PROXIMO', 'aviso.txt', severidade='P2')
        self.assertEqual(len(r['achados']), 4)

    def test_memoria_todos_codigos_e_ambiguo_ignorado(self):
        self.escrever('MEMORY.md', '[bom](nota.md)\n[falta](morta.md)\n', self.memoria)
        self.escrever('nota.md', '`kb/morto.md`\n[[nome]]\n`kb/irmao.md`\n', self.memoria)
        self.escrever('solta.md', '\n' * 41, self.memoria)
        self.escrever('kb/irmao.md', 'ok', self.home / 'irmao')
        self.p['referencias']['repositorios_irmaos'] = ['~/irmao']
        r, _ = self.rodar(dimensoes=['memoria'])
        self.achar(r, 'MEM-INDICE-QUEBRADO', 'memoria:MEMORY.md', 'morta.md', peso='sempre-carregado')
        self.achar(r, 'MEM-FORA-DO-INDICE', 'memoria:solta.md', severidade='P2')
        self.achar(r, 'MEM-GRANDE', 'memoria:solta.md', severidade='P2')
        self.achar(r, 'MEM-REF-QUEBRADA', 'memoria:nota.md', 'kb/morto.md')
        self.assertEqual(len(r['achados']), 4)

    def test_memoria_limite_indice_e_pasta_ausente(self):
        self.p['memoria']['indice_max_linhas'] = 2
        self.escrever('MEMORY.md', '1\n2\n3\n', self.memoria)
        r, _ = self.rodar(dimensoes=['memoria'])
        self.achar(r, 'MEM-GRANDE', 'memoria:MEMORY.md', severidade='P2', peso='sempre-carregado')
        r, _ = self.rodar('--memoria', str(self.base / 'nao-existe'), dimensoes=['memoria'])
        self.assertEqual(r['achados'], [])
        self.assertIn('memoria', r['dimensoes_puladas'])
        self.assertNotIn('memoria', r['dimensoes'])

    def test_residuos_antigo_recente_e_estado(self):
        antigo = self.escrever('artefatos/temporarios/antigo/a.txt', 'abc')
        recente = self.escrever('artefatos/temporarios/recente/a.txt', 'abc')
        for p in (antigo, antigo.parent, recente.parent):
            os.utime(p, (0, 0))
        self.escrever('workflows/.estado/velho.md', '`kb/inexistente.md`\n`kb/outra.md`')
        r, _ = self.rodar(dimensoes=['referencias', 'residuos'])
        self.achar(r, 'RES-TEMPORARIO-ANTIGO', 'artefatos/temporarios/antigo', severidade='P2')
        self.achar(r, 'RES-ESTADO-OBSOLETO', 'workflows/.estado/velho.md', severidade='P2')
        self.assertEqual(len(r['achados']), 2)
        self.assertIn('residuos.nao_versionado', r['dimensoes_puladas'])

    def test_residuo_git_nao_versionado_com_espacos(self):
        subprocess.run(['git', 'init', '-q', str(self.raiz)], check=True, capture_output=True,
                       env={'HOME': str(self.home), 'PATH': os.defpath})
        path = self.escrever('pasta com espaço/antigo.txt', 'ok')
        for p in (path, path.parent):
            os.utime(p, (0, 0))
        r, _ = self.rodar(dimensoes=['residuos'])
        self.achar(r, 'RES-NAO-VERSIONADO', 'pasta com espaço', severidade='P2')
        self.assertNotIn('residuos.nao_versionado', r['dimensoes_puladas'])

    def test_residuos_exclusoes_usam_caminho_inteiro_e_glob(self):
        subprocess.run(['git', 'init', '-q', str(self.raiz)], check=True, capture_output=True,
                       env={'HOME': str(self.home), 'PATH': os.defpath})
        self.p['residuos']['ignorar_nao_versionado'] = ['antigo.md', 'ignorar-*.md']
        for nome in ('antigo.md', 'antigo.md.bak', 'ignorar-nota.md'):
            path = self.escrever(nome, 'ok')
            os.utime(path, (0, 0))
        r, _ = self.rodar(dimensoes=['residuos'])
        self.achar(r, 'RES-NAO-VERSIONADO', 'antigo.md.bak', severidade='P2')
        self.assertEqual(len(r['achados']), 1)

    def test_excecao_com_alvo_sem_uso_e_override(self):
        self.escrever('doc.md', '`kb/a.md`\n`kb/b.md`')
        self.p['excecoes'] = [
            {'codigo': 'REF-QUEBRADA', 'path': 'doc.md', 'alvo': 'kb/a.md', 'motivo': 'teste'},
            {'codigo': 'REF-QUEBRADA', 'path': 'inexistente.md', 'motivo': 'teste'},
            {'codigo': 'MEM-GRANDE', 'path': 'memoria:a.md', 'motivo': 'não checado'},
        ]
        self.p['severidades']['REF-QUEBRADA'] = 'P0'
        r, _ = self.rodar(dimensoes=['referencias'])
        self.achar(r, 'REF-QUEBRADA', 'doc.md', 'kb/b.md', severidade='P0')
        self.achar(r, 'POL-EXCECAO-SEM-USO', 'inexistente.md', 'REF-QUEBRADA', severidade='P2')
        self.assertEqual(r['excecoes_aplicadas'], [digest('REF-QUEBRADA', 'doc.md', 'kb/a.md')])
        self.assertEqual(len(r['achados']), 2)

    def test_gate_p0_p1_e_gravacao_antes_do_gate(self):
        self.escrever('doc.md', '`kb/morto.md`')
        self.rodar('--gate', 'P0', dimensoes=['referencias'])
        self.rodar('--gate', 'P1', codigo=3, dimensoes=['referencias'])
        self.p['severidades']['REF-QUEBRADA'] = 'P0'
        r, _ = self.rodar('--gate', 'P0', '--historico', str(self.base / 'hist.jsonl'), codigo=3, dimensoes=['referencias'])
        self.assertEqual(r['resumo']['P0'], 1)
        self.assertTrue((self.base / 'hist.jsonl').is_file())

    def test_gate_novos_sem_base(self):
        for gate in ('novos', 'novos-no-escopo'):
            self.rodar('--gate', gate, codigo=2)
        self.assertFalse(self.relatorio.exists())

    def test_novos_por_escopo(self):
        self.escrever('kb/novo/alvo.md', 'ok')
        self.escrever('dentro.md', '`kb/velho/alvo.md`')
        base = self.base_comparacao()
        self.escrever('fora.md', '`kb/ausente.md`')
        r, saida = self.rodar('--comparar', str(base), '--gate', 'novos-no-escopo', dimensoes=['referencias'])
        self.assertEqual(r['comparacao']['fora_do_escopo'][0]['path'], 'fora.md')
        self.assertIn('fora do escopo', saida.stderr)
        self.escrever('dentro.md', '`kb/velho/alvo.md` `kb/ausente.md`')
        self.rodar('--comparar', str(base), '--gate', 'novos-no-escopo', codigo=3, dimensoes=['referencias'])

    def test_regressoes_por_escopo(self):
        self.escrever('kb/novo/alvo.md', 'ok')
        for nome in ('dentro.md', 'fora.md'):
            self.escrever(nome, '`kb/velho/alvo.md`')
        base = self.base_comparacao()
        dados = json.loads(base.read_text())
        dados['achados'] = [a for a in dados['achados'] if a['path'] != 'fora.md']
        base.write_text(json.dumps(dados))
        self.escrever('fora.md', '`kb/{omitido}.md`')
        r, _ = self.rodar('--comparar', str(base), '--gate', 'novos-no-escopo', dimensoes=['referencias'])
        self.assertTrue(any(x['path'] == 'fora.md' for x in r['comparacao']['fora_do_escopo']))
        self.escrever('dentro.md', '`kb/{omitido}.md`')
        self.rodar('--comparar', str(base), '--gate', 'novos-no-escopo', codigo=3, dimensoes=['referencias'])
        self.escrever('dentro.md', '`kb/velho/alvo.md`')
        self.rodar('--comparar', str(base), '--gate', 'novos', codigo=3, dimensoes=['referencias'])

    def test_agravado_e_politica_divergente(self):
        self.escrever('kb/novo/alvo.md', 'ok')
        self.escrever('doc.md', '`kb/velho/alvo.md`')
        base = self.base_comparacao()
        dados = json.loads(base.read_text())
        dados['achados'][0]['severidade'] = 'P2'
        base.write_text(json.dumps(dados))
        for gate in ('novos', 'novos-no-escopo'):
            r, _ = self.rodar('--comparar', str(base), '--gate', gate, codigo=3, dimensoes=['referencias'])
            self.assertEqual((r['comparacao']['agravados'][0]['antes'],
                              r['comparacao']['agravados'][0]['depois']), ('P2', 'P1'))
        dados['achados'][0]['severidade'] = 'P1'
        dados['politica_sha256'] = 'outra'
        base.write_text(json.dumps(dados))
        for gate in ('novos', 'novos-no-escopo'):
            r, saida = self.rodar('--comparar', str(base), '--gate', gate, codigo=3, dimensoes=['referencias'])
            self.assertTrue(r['comparacao']['politica_divergente'])
            self.assertIn('política mudou entre as medições', saida.stderr)
        _, saida = self.rodar('--comparar', str(base), dimensoes=['referencias'])
        self.assertIn('política mudou entre as medições', saida.stderr)

    def test_comparacao_novos_resolvidos_e_correcao_real(self):
        self.escrever('kb/novo/alvo.md', 'ok')
        self.escrever('doc.md', '`kb/velho/alvo.md`')
        base = self.base_comparacao()
        self.escrever('doc.md', '`kb/novo/alvo.md`\n`kb/novo-erro.md`')
        r, _ = self.rodar('--comparar', str(base), '--gate', 'novos', codigo=3, dimensoes=['referencias'])
        self.assertEqual(r['comparacao']['novos'], [digest('REF-QUEBRADA', 'doc.md', 'kb/novo-erro.md')])
        self.assertEqual(r['comparacao']['resolvidos'], [digest('REF-QUEBRADA', 'doc.md', 'kb/velho/alvo.md')])
        self.assertEqual(r['comparacao']['regressoes'], [])
        self.escrever('doc.md', '`kb/novo/alvo.md`')
        r, _ = self.rodar('--comparar', str(base), '--gate', 'novos', dimensoes=['referencias'])
        self.assertEqual(r['comparacao']['novos'], [])

    def test_comparacao_regressoes_sem_sugestao_e_pulados(self):
        self.escrever('kb/novo/alvo.md', 'ok')
        self.escrever('doc.md', '`kb/velho/alvo.md`')
        base = self.base_comparacao()
        self.escrever('doc.md', '`kb/{silenciado}.md`')
        r, _ = self.rodar('--comparar', str(base), '--gate', 'novos', codigo=3, dimensoes=['referencias'])
        self.assertEqual([x['tipo'] for x in r['comparacao']['regressoes']], ['sem-sugestao', 'pulados'])
        self.assertEqual(r['comparacao']['regressoes'][1], {'tipo': 'pulados', 'path': 'doc.md', 'antes': 0, 'depois': 1})

    def test_dimensao_e_checagem_puladas_nao_resolvem(self):
        self.escrever('doc.md', '`kb/morto.md`')
        base = self.base_comparacao()
        r, _ = self.rodar('--comparar', str(base), dimensoes=['contexto'])
        self.assertEqual(r['comparacao']['resolvidos'], [])
        self.p['estrutura']['comandos'] = [{'id': 'x', 'cmd': [sys.executable, '-c', 'raise SystemExit(1)'], 'severidade': 'P0'}]
        r, _ = self.rodar(dimensoes=['estrutura'])
        base.write_text(json.dumps(r))
        r, _ = self.rodar('--rapido', '--comparar', str(base), dimensoes=['estrutura'])
        self.assertEqual(r['comparacao']['resolvidos'], [])

    def test_escopos_so_json_ordenado_e_vazio(self):
        self.escrever('kb/novo/x.md', 'ok')
        self.escrever('b.md', '`kb/x.md`')
        self.escrever('a.md', '`kb/x.md`')
        self.escrever('AGENTS.md', '`kb/x.md`')
        self.escrever('protegido/a.md', '`kb/x.md`')
        self.escrever('sem.md', '`kb/inexistente-sem-alvo.md`')
        r, resultado = self.rodar('--emitir-escopos', 'jardinar', dimensoes=['referencias'])
        self.assertEqual(json.loads(resultado.stdout), {'jardinar': ['a.md', 'b.md']})
        self.assertIn('Saúde da Elpis:', resultado.stderr)
        self.p['jardinagem']['codigos'] = []
        _, resultado = self.rodar('--emitir-escopos', 'x', dimensoes=['referencias'])
        self.assertEqual(json.loads(resultado.stdout), {'x': []})

    def test_politica_invalida_sem_relatorio_nem_historico(self):
        for tipo in ('formato', 'secao', 'regex', 'codigo', 'severidade', 'orcamento', 'timeout'):
            with self.subTest(tipo=tipo):
                self.p = politica_minima()
                if tipo == 'formato': self.p['formato'] = 'errado'
                elif tipo == 'secao': del self.p['contexto']
                elif tipo == 'regex': self.p['referencias']['placeholder'] = '['
                elif tipo == 'codigo': self.p['severidades']['INEXISTENTE'] = 'P1'
                elif tipo == 'severidade': self.p['severidades']['REF-QUEBRADA'] = 'P7'
                elif tipo == 'orcamento': self.p['contexto']['arquivos'] = [{'path': 'x', 'max_bytes': 0}]
                else: self.p['estrutura']['timeout_s'] = -1
                self.rodar('--historico', str(self.base / 'hist'), codigo=2)
                self.assertFalse(self.relatorio.exists())
                self.assertFalse((self.base / 'hist').exists())

    def test_comparacao_invalida_sem_relatorio(self):
        base = self.base / 'base.json'
        base.write_text('{"formato":"errado"}')
        self.rodar('--comparar', str(base), codigo=2)
        self.assertFalse(self.relatorio.exists())

    def test_sem_mutacao_historico_tilde_e_cwd(self):
        self.escrever('doc.md', '`kb/morto.md`')
        self.escrever('MEMORY.md', '[nota](nota.md)', self.memoria)
        self.escrever('nota.md', 'ok', self.memoria)
        antes = snapshot(self.raiz), snapshot(self.memoria)
        primeiro, _ = self.rodar('--json', '~/relatorios/saida.json', '--historico', '~/hist.jsonl')
        self.assertEqual(primeiro['formato'], 'elpis-saude-v1')
        self.assertEqual(antes, (snapshot(self.raiz), snapshot(self.memoria)))
        self.assertTrue((self.home / 'relatorios/saida.json').is_file())
        self.assertEqual(len((self.home / 'hist.jsonl').read_text().splitlines()), 1)

    def test_saida_tilde_historico_e_determinismo(self):
        self.escrever('doc.md', '`kb/morto.md`')
        self.escrever('MEMORY.md', 'memória', self.memoria)
        antes = snapshot(self.raiz), snapshot(self.memoria)
        r1, _ = self.rodar('--historico', '~/historico.jsonl')
        r2, _ = self.rodar('--historico', '~/historico.jsonl', cwd=self.home)
        for r in (r1, r2):
            r.pop('gerado_em')
        self.assertEqual(r1, r2)
        self.assertEqual(antes, (snapshot(self.raiz), snapshot(self.memoria)))
        historico = [json.loads(l) for l in (self.home / 'historico.jsonl').read_text().splitlines()]
        self.assertEqual(len(historico), 2)
        self.assertEqual(historico[0]['formato'], 'elpis-saude-historico-v1')
        self.assertEqual(historico[0]['achados'], {a['id']: a['severidade'] for a in r1['achados']})
        cmd = [sys.executable, '-B', str(SCRIPT), '--raiz', str(self.raiz), '--politica', str(self.politica),
               '--memoria', str(self.memoria), '--hoje', HOJE, '--json', '~/saida.json', '--rapido']
        resultado = subprocess.run(cmd, env={'HOME': str(self.home), 'PATH': os.defpath}, capture_output=True)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertTrue((self.home / 'saida.json').is_file())

    def test_insumos_ausentes_e_ordem_canonica(self):
        self.p['frescor']['indice_kb'] = 'inexistente'
        r, _ = self.rodar('--dimensao', 'memoria', 'frescor', 'referencias', dimensoes=['contexto'])
        self.assertEqual(r['dimensoes'], ['referencias', 'contexto', 'memoria'])
        self.assertIn('frescor', r['dimensoes_puladas'])
        self.assertEqual(r['achados'], [])

    def test_ordenacao_dos_achados(self):
        self.escrever('z.md', '`kb/z.md`\n`kb/a.md`')
        self.escrever('a.md', '`kb/z.md`')
        self.p['estrutura']['ferramentas'] = ['inexistente-elpis']
        r, _ = self.rodar(dimensoes=['referencias', 'estrutura'])
        self.assertEqual([a['codigo'] for a in r['achados']], ['EST-FERRAMENTA-AUSENTE'] + ['REF-QUEBRADA'] * 3)
        self.assertEqual([a['path'] for a in r['achados'][1:]], ['a.md', 'z.md', 'z.md'])


if __name__ == '__main__':
    unittest.main()
