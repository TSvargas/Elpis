#!/usr/bin/env python3
"""Checa a saúde da Elpis: estrutura, referências, frescor, contexto, memória e resíduos.

Uso:
    python3 scripts/engenharia/checar-saude.py [--raiz DIR] [--politica ARQ] [--memoria DIR]
        [--dimensao NOME ...] [--rapido] [--hoje AAAA-MM-DD] [--json ARQ] [--historico ARQ]
        [--comparar RELATORIO] [--gate P0|P1|novos|novos-no-escopo] [--emitir-escopos PASSO]
Fonte: ficha saude-elpis v3, 09-12-2026, e artefatos/contracts/SAUDE.yaml.
Efeito: leitura local, sem rede ou credencial; executa apenas git e os comandos
explicitados pela política. Escreve somente --json e --historico. Para retomar,
repita a leitura; cada execução acrescenta uma linha ao histórico solicitado.
"""

import argparse
from collections import Counter
from datetime import date, datetime
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import yaml

DIMENSOES = ('estrutura', 'referencias', 'frescor', 'contexto', 'memoria', 'residuos')
# Código, dimensão e severidade padrão; comandos e orçamento ajustam por política.
CODIGOS = {
    'EST-COMANDO-FALHOU': ('estrutura', 'P0'),
    'EST-SUITE-FALHOU': ('estrutura', 'P0'),
    'EST-SCRIPT-SEM-TESTE': ('estrutura', 'P2'),
    'EST-FERRAMENTA-AUSENTE': ('estrutura', 'P0'),
    'REF-QUEBRADA': ('referencias', 'P1'),
    'REF-AMBIGUA': ('referencias', 'P2'),
    'FRESCOR-ESTADO-CONTRADIZ-REGISTRO': ('frescor', 'P1'),
    'FRESCOR-AUTORIDADE-ACIMA-DO-REGISTRO': ('frescor', 'P1'),
    'FRESCOR-EVIDENCIA-VENCIDA': ('frescor', 'P2'),
    'FRESCOR-FATO-FORA-DO-DONO': ('frescor', 'P1'),
    'CTX-ORCAMENTO-EXCEDIDO': ('contexto', 'P2'),
    'CTX-ORCAMENTO-PROXIMO': ('contexto', 'P2'),
    'MEM-INDICE-QUEBRADO': ('memoria', 'P1'),
    'MEM-FORA-DO-INDICE': ('memoria', 'P2'),
    'MEM-REF-QUEBRADA': ('memoria', 'P1'),
    'MEM-GRANDE': ('memoria', 'P2'),
    'RES-TEMPORARIO-ANTIGO': ('residuos', 'P2'),
    'RES-ESTADO-OBSOLETO': ('residuos', 'P2'),
    'RES-NAO-VERSIONADO': ('residuos', 'P2'),
    'POL-EXCECAO-SEM-USO': ('politica', 'P2'),
}
SECOES = ('severidades', 'pesos', *DIMENSOES, 'jardinagem', 'excecoes')
PASTAS_PULADAS = {'.git', 'node_modules', '__pycache__'}
LINK = re.compile(r'\]\(([^)]+)\)')
DEFINICAO = re.compile(r'^\s*\[[^\]]+\]:\s*(\S+)')
INLINE = re.compile(r'`([^`\s]+)`')
HOME_REF = re.compile(r'''~/[^\s`"')\]>,;]+''')


def absoluto(nome):
    return Path(nome).expanduser().resolve()


def casa(nome, padrao):
    return nome.startswith(padrao) if padrao.endswith('/') else fnmatch.fnmatchcase(nome, padrao)


def algum(nome, padroes):
    return any(casa(nome, p) for p in padroes)


def texto(path):
    return path.read_text(encoding='utf-8')


def ler_yaml(path):
    dados = yaml.safe_load(texto(path))
    if not isinstance(dados, dict):
        raise ValueError(f'{path}: esperado mapa YAML')
    return dados


def validar_politica(p):
    if p.get('formato') != 'elpis-saude-politica-v1':
        raise ValueError('formato de política inválido')
    for chave in SECOES:
        tipo = list if chave == 'excecoes' else dict
        if not isinstance(p.get(chave), tipo):
            raise ValueError(f'seção ausente ou inválida: {chave}')
    for codigo, severidade in p['severidades'].items():
        if codigo not in CODIGOS or severidade not in ('P0', 'P1', 'P2'):
            raise ValueError(f'código ou severidade desconhecidos: {codigo}: {severidade}')
    r, f = p['referencias'], p['frescor']
    for chave in ('placeholder', 'mencao_de_ausencia'):
        re.compile(r[chave])
    for chave in ('padrao_pendente', 'padrao_ativo'):
        re.compile(f[chave], re.I)
    for fato in f['fatos_com_dono']:
        re.compile(fato['padrao'], re.I)
    for comando in p['estrutura']['comandos']:
        if (comando['severidade'] not in ('P0', 'P1', 'P2')
                or not isinstance(comando['cmd'], list) or not comando['cmd']
                or not all(isinstance(x, str) for x in comando['cmd'])):
            raise ValueError('comando inválido na política')
    for exc in p['excecoes']:
        if exc['codigo'] not in CODIGOS:
            raise ValueError(f"código desconhecido na exceção: {exc['codigo']}")
    if any(c not in CODIGOS for c in p['jardinagem']['codigos']):
        raise ValueError('código desconhecido em jardinagem')
    for chave in ('timeout_s',):
        valor = p['estrutura'][chave]
        if not isinstance(valor, (int, float)) or not 0 < valor < float('inf'):
            raise ValueError(f'limiar inválido: estrutura.{chave}')
    fracao = p['contexto']['aviso_fracao']
    if not isinstance(fracao, (int, float)) or not 0 < fracao <= 1:
        raise ValueError('contexto.aviso_fracao deve estar entre 0 e 1')
    for item in p['contexto']['arquivos'] + p['contexto']['grupos']:
        if not isinstance(item['max_bytes'], int) or item['max_bytes'] <= 0:
            raise ValueError('max_bytes deve ser inteiro positivo')
    # Acesso às chaves obrigatórias antes de produzir qualquer saída.
    for secao, chaves in {
        'pesos': ('sempre-carregado', 'regra', 'historico'),
        'estrutura': ('timeout_s', 'ferramentas', 'suites'),
        'referencias': ('prefixos', 'ignorar', 'ledgers', 'estado_runtime', 'runtime_home', 'repositorios_irmaos'),
        'frescor': ('indice_kb', 'registro_integracoes', 'validade_evidencia_dias'),
        'contexto': ('aviso_fracao', 'arquivos', 'grupos'),
        'memoria': ('max_linhas', 'indice_max_linhas'),
        'residuos': ('temporarios', 'temporario_dias', 'nao_versionado_dias', 'ignorar_nao_versionado'),
        'jardinagem': ('fora_do_escopo',),
    }.items():
        for chave in chaves:
            if chave not in p[secao]:
                raise ValueError(f'chave ausente: {secao}.{chave}')


def arquivos(pasta, ignorar=()):
    """Percorre em ordem estável; não segue symlinks nem diretórios de runtime."""
    if not pasta.is_dir():
        return []
    encontrados = []
    for atual, dirs, nomes in os.walk(pasta, followlinks=False):
        base = Path(atual)
        dirs[:] = sorted(d for d in dirs if d not in PASTAS_PULADAS
                         and not (base / d).is_symlink()
                         and not algum((base / d).relative_to(pasta).as_posix() + '/', ignorar))
        for nome in sorted(nomes):
            path = base / nome
            rel = path.relative_to(pasta).as_posix()
            if not path.is_symlink() and path.is_file() and not algum(rel, ignorar):
                encontrados.append(path)
    return sorted(encontrados)


def limpar(ref):
    ref = ref.rstrip('.:,;').split('#', 1)[0]
    return re.sub(r':\d+(?:-\d+)?$', '', ref)


def ids_texto(grupo):
    return ','.join(sorted(i['id'] for i in grupo))


class Checagem:
    def __init__(self, raiz, memoria, politica, hoje, dimensoes, rapido=False):
        self.raiz, self.memoria, self.p, self.hoje = raiz, memoria, politica, hoje
        self.dimensoes = list(dimensoes)
        self.rapido = rapido
        self.puladas = {d: 'dimensão não selecionada' for d in DIMENSOES if d not in dimensoes}
        self.ignorados_git = {}
        self.achados, self.linhas, self.pulados = {}, {}, Counter()
        self.checados = set()
        self.r = politica['referencias']
        self.irmaos = [absoluto(x) for x in self.r['repositorios_irmaos']]
        self.home = Path.home()
        self.home_absoluto = re.compile(re.escape(str(self.home)) + r'''/[^\s`"')\]>,;]+''')
        self.catalogos = {}
        self.documentos = None

    def peso(self, path):
        if path:
            for peso in ('sempre-carregado', 'regra', 'historico'):
                if algum(path, self.p['pesos'][peso]):
                    return peso
        return 'demanda'

    def marcar(self, *codigos):
        self.checados.update(codigos)

    def adicionar(self, codigo, path=None, alvo=None, linha=None, detalhe='',
                  sugestao=None, candidatos=None, severidade=None, peso=None):
        ident = hashlib.sha256(f'{codigo}\0{path or ""}\0{alvo or ""}'.encode()).hexdigest()[:12]
        if ident in self.achados:
            if linha is not None:
                self.linhas[ident].add(linha)
            return
        self.linhas[ident] = {linha} if linha is not None else set()
        self.achados[ident] = {
            'id': ident, 'codigo': codigo, 'dimensao': CODIGOS[codigo][0],
            'severidade': self.p['severidades'].get(codigo, severidade or CODIGOS[codigo][1]),
            'peso': peso or self.peso(path), 'path': path, 'linha': linha, 'alvo': alvo,
            'detalhe': detalhe, 'sugestao': sugestao, 'candidatos': candidatos or [],
        }

    def documentos_raiz(self):
        if self.documentos is None:
            self.documentos = [p for p in arquivos(self.raiz, self.r['ignorar'] + self.r['ledgers']
                                                  + self.r['estado_runtime'])
                               if p.suffix in ('.md', '.yaml', '.yml')]
        return self.documentos

    def candidatos_linha(self, linha, pasta):
        candidatos = []
        for m in INLINE.finditer(linha):
            if any(m[1].startswith(x) for x in self.r['prefixos']):
                candidatos.append((m[1], 'inline', self.raiz))
        for m in LINK.finditer(linha):
            candidatos.append((m[1], 'link', pasta))
        m = DEFINICAO.match(linha)
        if m:
            candidatos.append((m[1], 'link', pasta))
        for regex in (HOME_REF, self.home_absoluto):
            for m in regex.finditer(linha):
                candidatos.append((m[0], 'home' if m[0].startswith('~/') else 'absoluto', pasta))
        vistos = set()
        for ref, origem, base in candidatos:
            if ref.startswith(('http', 'mailto:', '#')):
                continue
            ref = limpar(ref)
            if not ref:
                continue
            expandido = Path(ref).expanduser()
            destino = (base / expandido).resolve()
            # HOME e caminho absoluto dominam a origem, inclusive dentro de links.
            if ref.startswith('~/'):
                origem = 'home'
            elif ref.startswith('/'):
                origem = 'absoluto'
            chave = (ref, destino)
            if chave not in vistos:
                vistos.add(chave)
                yield ref, origem, destino

    def formato_sugestao(self, path, origem, pasta):
        if origem == 'inline':
            return path.relative_to(self.raiz).as_posix()
        if origem == 'link':
            return os.path.relpath(path, pasta)
        if origem == 'home':
            return '~/' + path.relative_to(self.home).as_posix()
        return str(path)

    def sugerir(self, ref, origem, destino, pasta):
        if origem in ('inline', 'link'):
            base = self.raiz
            ignorar = self.r['ignorar'] + self.r['estado_runtime']
        else:
            base = next((p for p in self.irmaos if destino.is_relative_to(p)), None)
            ignorar = []
        if base is None:
            return None, []
        if base not in self.catalogos:
            indice = {}
            for path in arquivos(base, ignorar):
                indice.setdefault(path.name, []).append(path)
            self.catalogos[base] = indice
        opcoes = sorted(self.formato_sugestao(p, origem, pasta)
                        for p in self.catalogos[base].get(Path(ref).name, []))
        return (opcoes[0], []) if len(opcoes) == 1 else (None, opcoes[:5])

    def referencias_arquivo(self, path, nome, registrar_pulados=True):
        linhas = texto(path).splitlines()
        cerca = False
        for i, linha in enumerate(linhas):
            if linha.strip().startswith('```'):
                cerca = not cerca
                continue
            janela = ' '.join(' '.join(linhas[max(0, i-1):i+2]).split())
            for ref, origem, destino in self.candidatos_linha(linha, path.parent):
                runtime = any(casa(ref, p) or casa(str(destino), str(Path(p).expanduser()) + ('/' if p.endswith('/') else ''))
                              for p in self.r['runtime_home'])
                if runtime or destino.exists() or self.alvo_local(destino):
                    continue
                if (cerca or re.search(self.r['placeholder'], ref)
                        or re.search(self.r['mencao_de_ausencia'], janela, re.I)):
                    if registrar_pulados:
                        self.pulados[nome] += 1
                    continue
                ambiguos = []
                if origem == 'inline':
                    ambiguos = sorted('~/' + (p / ref).relative_to(self.home).as_posix()
                                      for p in self.irmaos if (p / ref).exists()
                                      and (p / ref).is_relative_to(self.home))
                if ambiguos:
                    yield {'codigo': 'REF-AMBIGUA', 'path': nome, 'alvo': ref, 'linha': i+1,
                           'sugestao': ambiguos[0] if len(ambiguos) == 1 else None,
                           'candidatos': ambiguos[:5] if len(ambiguos) > 1 else [],
                           'detalhe': 'Referência existe em repositório irmão.'}
                else:
                    sugestao, candidatos = self.sugerir(ref, origem, destino, path.parent)
                    yield {'codigo': 'REF-QUEBRADA', 'path': nome, 'alvo': ref, 'linha': i+1,
                           'sugestao': sugestao, 'candidatos': candidatos,
                           'detalhe': 'Referência sem arquivo ou pasta.'}

    def alvo_local(self, destino):
        """Alvo que só existe na máquina: numa cópia limpa ele falta sem enganar ninguém.

        Vale para caminho sob pasta declarada em `ignorar` ou `estado_runtime` quando a
        própria pasta falta, e para caminho que o git ignora. Com a pasta presente, a
        referência segue conferida, como na instância real.
        """
        try:
            rel = destino.relative_to(self.raiz.resolve()).as_posix()
        except ValueError:
            return False
        for prefixo in self.r['ignorar'] + self.r['estado_runtime']:
            if (prefixo.endswith('/') and (rel + '/').startswith(prefixo)
                    and not (self.raiz / prefixo).exists()):
                return True
        if rel not in self.ignorados_git:
            try:
                r = subprocess.run(['git', '-C', str(self.raiz), 'check-ignore', '-q', '--', rel],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
                self.ignorados_git[rel] = r.returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                self.ignorados_git[rel] = False
        return self.ignorados_git[rel]

    def estrutura(self):
        p = self.p['estrutura']
        self.marcar('EST-FERRAMENTA-AUSENTE', 'EST-SCRIPT-SEM-TESTE')
        for ferramenta in p['ferramentas']:
            if shutil.which(ferramenta) is None:
                self.adicionar('EST-FERRAMENTA-AUSENTE', alvo=ferramenta, detalhe='Ausente do PATH.')
        for path in sorted(self.raiz.glob('scripts/*/*.py')):
            if not (path.parent / 'testes' / (path.stem + '-teste.py')).is_file():
                self.adicionar('EST-SCRIPT-SEM-TESTE', path=path.relative_to(self.raiz).as_posix(),
                               detalhe='Script sem suíte própria.')
        if self.rapido:
            for chave in ('comandos', 'suites'):
                self.puladas['estrutura.' + chave] = '--rapido: execução desativada'
            return
        self.marcar('EST-COMANDO-FALHOU', 'EST-SUITE-FALHOU')
        for comando in p['comandos']:
            self.rodar(comando['cmd'], 'EST-COMANDO-FALHOU', alvo=comando['id'],
                       severidade=comando['severidade'])
        for path in sorted(self.raiz.glob(p['suites'])):
            if path.is_file():
                self.rodar([sys.executable, '-B', str(path)], 'EST-SUITE-FALHOU',
                           path=path.relative_to(self.raiz).as_posix())

    def rodar(self, cmd, codigo, **kwargs):
        # Comandos Python da política também precisam preservar a árvore lida.
        if re.fullmatch(r'python(?:\d+(?:\.\d+)*)?', Path(cmd[0]).name):
            cmd = [cmd[0], '-B', *cmd[1:]]
        try:
            resultado = subprocess.run(cmd, cwd=self.raiz, stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT, timeout=self.p['estrutura']['timeout_s'],
                                       env={'HOME': str(self.home), 'PATH': os.environ.get('PATH', '')})
            if resultado.returncode == 0:
                return
            linhas = resultado.stdout.decode('utf-8', errors='replace').splitlines()
            detalhe = next((x.strip() for x in reversed(linhas) if x.strip()),
                           f'Código de saída {resultado.returncode}.')
        except subprocess.TimeoutExpired as exc:
            linhas = (exc.stdout or b'').decode('utf-8', errors='replace').splitlines()
            ultima = next((x.strip() for x in reversed(linhas) if x.strip()), '')
            detalhe = f"Timeout após {self.p['estrutura']['timeout_s']} s. {ultima}".strip()
        except OSError as exc:
            detalhe = str(exc)
        self.adicionar(codigo, detalhe=detalhe, **kwargs)

    def referencias(self):
        self.marcar('REF-QUEBRADA', 'REF-AMBIGUA')
        for path in self.documentos_raiz():
            for achado in self.referencias_arquivo(path, path.relative_to(self.raiz).as_posix()):
                self.adicionar(**achado)

    def frescor(self):
        p = self.p['frescor']
        indice, registro = self.raiz / p['indice_kb'], self.raiz / p['registro_integracoes']
        if not indice.is_file() or not registro.is_file():
            self.puladas['frescor'] = 'índice de KB ou registro de integrações ausente'
            self.dimensoes.remove('frescor')
            return
        self.marcar(*(c for c, (d, _) in CODIGOS.items() if d == 'frescor'))
        dominios = ler_yaml(indice).get('domains', {})
        integracoes = ler_yaml(registro).get('integrations', [])
        datas = {}
        for item in integracoes:
            m = re.search(r'\d{4}-\d{2}-\d{2}', str(item.get('validated', '')))
            datas[item['id']] = date.fromisoformat(m[0]) if m else None
            data = datas[item['id']]
            if data and (self.hoje - data).days > p['validade_evidencia_dias']:
                self.adicionar('FRESCOR-EVIDENCIA-VENCIDA', p['registro_integracoes'], item['id'],
                               detalhe=f'Evidência de {data.isoformat()}; idade {(self.hoje-data).days} dias.')
        def em_dia(item):
            return item.get('ceiling') == 'DENTRO' and datas[item['id']] is not None
        def pendente(nota):
            return re.search(p['padrao_pendente'], nota, re.I)
        for dominio, dados in sorted(dominios.items()):
            grupo = [x for x in integracoes if x.get('kb_domain') == dominio]
            for ref in dados.get('references', []):
                subgrupo = [x for x in grupo if x['id'].startswith(ref['name'])]
                if not subgrupo:
                    continue
                nota = str(ref.get('note', ''))
                if pendente(nota) and all(em_dia(x) for x in subgrupo):
                    self.adicionar('FRESCOR-ESTADO-CONTRADIZ-REGISTRO', p['indice_kb'],
                                   ids_texto(subgrupo), detalhe=nota)
                elif (not pendente(nota) and re.search(p['padrao_ativo'], nota, re.I)
                      and any(not em_dia(x) for x in subgrupo)):
                    self.adicionar('FRESCOR-AUTORIDADE-ACIMA-DO-REGISTRO', p['indice_kb'],
                                   ids_texto([x for x in subgrupo if not em_dia(x)]), detalhe=nota)
            entrada = self.raiz / 'kb' / dados['path'] / 'index.md'
            if not entrada.is_file() or not grupo or not all(em_dia(x) for x in grupo):
                continue
            paragrafo, inicio = [], None
            for numero, linha in enumerate(texto(entrada).splitlines() + [''], 1):
                limpa = linha.lstrip(' >\t')
                if limpa:
                    if inicio is None:
                        inicio = numero
                    paragrafo.append(limpa)
                else:
                    nota = ' '.join(' '.join(paragrafo).split())
                    if re.match(r'^(?:\*\*)?Evidência:', nota) and pendente(nota):
                        self.adicionar('FRESCOR-ESTADO-CONTRADIZ-REGISTRO',
                                       entrada.relative_to(self.raiz).as_posix(), ids_texto(grupo),
                                       linha=inicio, detalhe=nota)
                    paragrafo, inicio = [], None
        for path in self.documentos_raiz():
            nome = path.relative_to(self.raiz).as_posix()
            conteudo = texto(path)
            for fato in p['fatos_com_dono']:
                if algum(nome, fato['permitido_em']):
                    continue
                for m in re.finditer(fato['padrao'], conteudo, re.I):
                    self.adicionar('FRESCOR-FATO-FORA-DO-DONO', nome, ' '.join(m[0].split()),
                                   linha=conteudo.count('\n', 0, m.start()) + 1,
                                   detalhe=f"Dono: {fato['dono']}.")

    def path_contexto(self, nome):
        if nome.startswith('memoria:'):
            return self.memoria / nome[len('memoria:'):]
        return self.raiz / Path(nome).expanduser()

    def contexto(self):
        self.marcar('CTX-ORCAMENTO-EXCEDIDO', 'CTX-ORCAMENTO-PROXIMO')
        p = self.p['contexto']
        def conferir(nome, tamanho, limite, peso):
            detalhe = f'{tamanho} bytes; máximo {limite}; fração {tamanho/limite:.6f}.'
            if tamanho > limite:
                self.adicionar('CTX-ORCAMENTO-EXCEDIDO', nome, detalhe=detalhe, peso=peso,
                               severidade='P1' if peso == 'sempre-carregado' else 'P2')
            elif tamanho >= p['aviso_fracao'] * limite:
                self.adicionar('CTX-ORCAMENTO-PROXIMO', nome, detalhe=detalhe, peso=peso)
        for item in p['arquivos']:
            path = self.path_contexto(item['path'])
            if path.is_file():
                conferir(item['path'], path.stat().st_size, item['max_bytes'], self.peso(item['path']))
        for grupo in p['grupos']:
            tamanho = sum(path.stat().st_size for path in map(self.path_contexto, grupo['arquivos'])
                          if path.is_file())
            conferir('grupo:' + grupo['nome'], tamanho, grupo['max_bytes'], grupo['peso'])

    def memoria_dimensao(self):
        if not self.memoria.is_dir():
            self.puladas['memoria'] = 'pasta de memória ausente'
            self.dimensoes.remove('memoria')
            return
        self.marcar(*(c for c, (d, _) in CODIGOS.items() if d == 'memoria'))
        indice = self.memoria / 'MEMORY.md'
        indexados = set()
        if indice.is_file():
            for numero, linha in enumerate(texto(indice).splitlines(), 1):
                for m in LINK.finditer(linha):
                    ref = limpar(m[1])
                    if ref.startswith(('http', 'mailto:')) or not ref:
                        continue
                    alvo = (self.memoria / Path(ref).expanduser()).resolve()
                    indexados.add(alvo)
                    if not alvo.is_file():
                        self.adicionar('MEM-INDICE-QUEBRADO', 'memoria:MEMORY.md', ref,
                                       linha=numero, detalhe='Arquivo do índice ausente.')
        for path in sorted(self.memoria.iterdir()):
            if not path.is_file() or path.is_symlink():
                continue
            nome = 'memoria:' + path.name
            limite = self.p['memoria']['indice_max_linhas' if path.name == 'MEMORY.md' else 'max_linhas']
            linhas = len(texto(path).splitlines())
            if linhas > limite:
                self.adicionar('MEM-GRANDE', nome, detalhe=f'{linhas} linhas; máximo {limite}.')
            if path == indice:
                continue
            if path.suffix == '.md' and path.resolve() not in indexados:
                self.adicionar('MEM-FORA-DO-INDICE', nome, detalhe='Arquivo fora do índice de memória.')
            for achado in self.referencias_arquivo(path, nome):
                if achado['codigo'] == 'REF-QUEBRADA':
                    achado['codigo'] = 'MEM-REF-QUEBRADA'
                    self.adicionar(**achado)

    def idade_tamanho(self, path):
        paths = [path]
        if path.is_dir() and not path.is_symlink():
            for atual, dirs, nomes in os.walk(path, followlinks=False):
                base = Path(atual)
                paths.extend(base / x for x in dirs + nomes)
                dirs[:] = [x for x in dirs if not (base / x).is_symlink()]
        recente = max(p.lstat().st_mtime for p in paths)
        tamanho = sum(p.lstat().st_size for p in paths if p.is_file() and not p.is_symlink())
        return (self.hoje - datetime.fromtimestamp(recente).date()).days, tamanho

    def residuos(self):
        self.marcar('RES-TEMPORARIO-ANTIGO', 'RES-ESTADO-OBSOLETO')
        p = self.p['residuos']
        temporarios = self.raiz / p['temporarios']
        if temporarios.is_dir():
            for path in sorted(temporarios.iterdir()):
                if not path.is_dir() or path.is_symlink():
                    continue
                idade, tamanho = self.idade_tamanho(path)
                if idade > p['temporario_dias']:
                    self.adicionar('RES-TEMPORARIO-ANTIGO', path.relative_to(self.raiz).as_posix(),
                                   detalhe=f'{idade} dias; {tamanho} bytes.')
        for path in arquivos(self.raiz, self.r['ignorar'] + self.r['ledgers']):
            nome = path.relative_to(self.raiz).as_posix()
            if path.suffix not in ('.md', '.yaml', '.yml') or not algum(nome, self.r['estado_runtime']):
                continue
            achados = [a for a in self.referencias_arquivo(path, nome, False) if a['codigo'] == 'REF-QUEBRADA']
            if achados:
                self.adicionar('RES-ESTADO-OBSOLETO', nome,
                               detalhe=f"{len(achados)} referências sem alvo: " + ', '.join(a['alvo'] for a in achados[:5]))
        env = {'HOME': str(self.home), 'PATH': os.environ.get('PATH', '')}
        try:
            probe = subprocess.run(['git', '--no-optional-locks', 'rev-parse', '--show-toplevel'],
                                   cwd=self.raiz, env=env, capture_output=True)
        except FileNotFoundError:
            self.puladas['residuos.nao_versionado'] = 'git ausente'
            return
        if probe.returncode or Path(os.fsdecode(probe.stdout).strip()).resolve() != self.raiz:
            self.puladas['residuos.nao_versionado'] = 'raiz fora do git'
            return
        self.marcar('RES-NAO-VERSIONADO')
        resultado = subprocess.run(['git', '--no-optional-locks', 'status', '--porcelain', '-z'],
                                   cwd=self.raiz, env=env, capture_output=True, check=True)
        entradas = resultado.stdout.split(b'\0')
        i = 0
        while i < len(entradas):
            entrada = entradas[i]
            i += 1
            if not entrada:
                continue
            if b'R' in entrada[:2] or b'C' in entrada[:2]:
                i += 1
            if not entrada.startswith(b'?? '):
                continue
            nome = os.fsdecode(entrada[3:])
            if algum(nome, p['ignorar_nao_versionado']):
                continue
            path = self.raiz / nome
            idade, tamanho = self.idade_tamanho(path)
            if idade > p['nao_versionado_dias']:
                self.adicionar('RES-NAO-VERSIONADO', nome.rstrip('/'),
                               detalhe=f'{idade} dias; {tamanho} bytes.')

    def executar(self):
        for dimensao in tuple(self.dimensoes):
            getattr(self, 'memoria_dimensao' if dimensao == 'memoria' else dimensao)()
        aplicadas = set()
        usadas = set()
        for ident, achado in list(self.achados.items()):
            for i, exc in enumerate(self.p['excecoes']):
                if (exc['codigo'] == achado['codigo'] and exc['path'] == achado['path']
                        and ('alvo' not in exc or exc['alvo'] == achado['alvo'])):
                    usadas.add(i)
                    aplicadas.add(ident)
                    del self.achados[ident]
        for i, exc in enumerate(self.p['excecoes']):
            if i not in usadas and exc['codigo'] in self.checados:
                self.adicionar('POL-EXCECAO-SEM-USO', exc['path'], exc['codigo'],
                               detalhe=f"Exceção sem uso: {exc.get('motivo', '')}")
        for ident, achado in self.achados.items():
            if self.linhas[ident]:
                achado['detalhe'] += ' Linhas: ' + ', '.join(map(str, sorted(self.linhas[ident]))) + '.'
        ordem = {d: i for i, d in enumerate((*DIMENSOES, 'politica'))}
        achados = sorted(self.achados.values(), key=lambda a: (
            a['severidade'], ordem[a['dimensao']], a['path'] or '',
            a['linha'] or 0, a['codigo'], a['alvo'] or ''))
        return achados, sorted(aplicadas)


def codigos_checados(relatorio):
    puladas = relatorio['dimensoes_puladas']
    codigos = {c for c, (d, _) in CODIGOS.items()
               if d in relatorio['dimensoes'] and d not in puladas}
    for chave, codigo in (('estrutura.comandos', 'EST-COMANDO-FALHOU'),
                          ('estrutura.suites', 'EST-SUITE-FALHOU'),
                          ('residuos.nao_versionado', 'RES-NAO-VERSIONADO')):
        if chave in puladas:
            codigos.discard(codigo)
    # A verificação de exceções roda em toda execução.
    codigos.add('POL-EXCECAO-SEM-USO')
    return codigos


def comparar(atual, base, path_base, raiz):
    comuns = codigos_checados(atual) & codigos_checados(base)
    antes = {a['id']: a for a in base['achados'] if a['codigo'] in comuns}
    depois = {a['id']: a for a in atual['achados'] if a['codigo'] in comuns}
    novos, resolvidos = sorted(depois.keys() - antes.keys()), sorted(antes.keys() - depois.keys())
    agravados = [{'id': ident, 'antes': antes[ident]['severidade'],
                  'depois': depois[ident]['severidade']}
                 for ident in sorted(antes.keys() & depois.keys())
                 if depois[ident]['severidade'] < antes[ident]['severidade']]
    regressoes = []
    for ident in resolvidos:
        achado = antes[ident]
        if not achado['codigo'].startswith('REF-') or not achado.get('sugestao'):
            continue
        path = raiz / achado['path']
        if not path.is_file() or achado['sugestao'] not in texto(path):
            regressoes.append({'tipo': 'sem-sugestao', 'id': ident, 'path': achado['path'],
                               'sugestao': achado['sugestao']})
    for path, depois_n in sorted(atual['pulados'].items()):
        antes_n = base['pulados'].get(path, 0)
        if depois_n > antes_n:
            regressoes.append({'tipo': 'pulados', 'path': path, 'antes': antes_n, 'depois': depois_n})
    return {'base': str(path_base), 'novos': novos, 'resolvidos': resolvidos,
            'regressoes': regressoes, 'agravados': agravados,
            'politica_divergente': base['politica_sha256'] != atual['politica_sha256']}


def escopos(relatorio, raiz, politica):
    elegiveis = set()
    for a in relatorio['achados']:
        nome = a['path']
        if not nome or a['codigo'] not in politica['jardinagem']['codigos']:
            continue
        path = raiz / nome
        if (path.is_file() and path.resolve().is_relative_to(raiz)
                and not algum(nome, politica['jardinagem']['fora_do_escopo'])
                and (not a['codigo'].startswith('REF-') or a['sugestao'])):
            elegiveis.add(nome)
    return sorted(elegiveis)


def resumo_humano(relatorio, saida):
    r = relatorio['resumo']
    print(f"Saúde da Elpis: P0={r['P0']} P1={r['P1']} P2={r['P2']}; dimensões: "
          + ', '.join(relatorio['dimensoes']), file=saida)
    for a in relatorio['achados']:
        if a['severidade'] == 'P2':
            continue
        local = a['path'] or '—'
        if a['linha'] is not None:
            local += ':' + str(a['linha'])
        print(f"{a['severidade']} {a['codigo']} {local} → {a['alvo'] or '—'} [{a['peso']}]", file=saida)
    contagem = Counter(a['codigo'] for a in relatorio['achados'] if a['severidade'] == 'P2')
    for codigo, n in sorted(contagem.items()):
        print(f'P2 {codigo}: {n}', file=saida)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--raiz', default=str(Path(__file__).resolve().parents[2]))
    parser.add_argument('--politica')
    parser.add_argument('--memoria')
    parser.add_argument('--dimensao', nargs='+', choices=DIMENSOES, action='extend')
    parser.add_argument('--rapido', action='store_true')
    parser.add_argument('--hoje', type=date.fromisoformat, default=date.today())
    for nome in ('json', 'historico', 'comparar', 'emitir-escopos'):
        parser.add_argument('--' + nome)
    parser.add_argument('--gate', choices=('P0', 'P1', 'novos', 'novos-no-escopo'),
                        help='limite de severidade ou novidade; gates de novidade exigem --comparar')
    args = parser.parse_args()
    if args.gate in ('novos', 'novos-no-escopo') and not args.comparar:
        parser.error(f'--gate {args.gate} exige --comparar')
    try:
        raiz = absoluto(args.raiz)
        if not raiz.is_dir():
            raise ValueError('raiz não é diretório')
        politica = absoluto(args.politica) if args.politica else raiz / 'artefatos/contracts/SAUDE.yaml'
        memoria = (absoluto(args.memoria) if args.memoria else
                   Path.home() / '.claude/projects' / str(raiz).replace('/', '-') / 'memory')
        p = ler_yaml(politica)
        validar_politica(p)
        base_path = absoluto(args.comparar) if args.comparar else None
        base = json.loads(texto(base_path)) if base_path else None
        if base_path and (not isinstance(base, dict) or base.get('formato') != 'elpis-saude-v1'):
            raise ValueError('formato do relatório base inválido')
        dimensoes = [d for d in DIMENSOES if args.dimensao is None or d in args.dimensao]
        checagem = Checagem(raiz, memoria, p, args.hoje, dimensoes, args.rapido)
        achados, excecoes = checagem.executar()
        relatorio = {
            'formato': 'elpis-saude-v1', 'gerado_em': datetime.now().astimezone().isoformat(),
            'hoje': args.hoje.isoformat(), 'raiz': str(raiz), 'politica': str(politica),
            'politica_sha256': hashlib.sha256(politica.read_bytes()).hexdigest(),
            'dimensoes': checagem.dimensoes, 'dimensoes_puladas': checagem.puladas,
            'resumo': {s: sum(a['severidade'] == s for a in achados) for s in ('P0', 'P1', 'P2')},
            'achados': achados, 'excecoes_aplicadas': excecoes,
            'pulados': dict(sorted(checagem.pulados.items())),
        }
        if base_path:
            relatorio['comparacao'] = comparar(relatorio, base, base_path, raiz)
            comp = relatorio['comparacao']
            escopo = set(escopos(base, raiz, p))
            por_id = {a['id']: a for a in achados}
            fora = []
            for tipo in ('novos', 'agravados'):
                for item in comp[tipo]:
                    ident = item if tipo == 'novos' else item['id']
                    if por_id[ident]['path'] not in escopo:
                        fora.append({'tipo': tipo, 'path': por_id[ident]['path'], 'id': ident})
            fora.extend({'tipo': 'regressao', **item} for item in comp['regressoes']
                        if item['path'] not in escopo)
            comp['fora_do_escopo'] = fora
            if comp['politica_divergente']:
                print('aviso: política mudou entre as medições', file=sys.stderr)
            for item in fora:
                print(f"aviso: fora do escopo: {item}", file=sys.stderr)
        destinos = {nome: absoluto(getattr(args, nome)) for nome in ('json', 'historico') if getattr(args, nome)}
        # Evita transformar a checagem em edição de insumos, inclusive por symlink.
        for destino in destinos.values():
            if destino.is_relative_to(raiz) or destino.is_relative_to(memoria) or destino == politica or destino == base_path:
                raise ValueError('saída deve ficar fora da raiz, memória, política e relatório base')
        if len(set(destinos.values())) != len(destinos):
            raise ValueError('--json e --historico exigem arquivos distintos')
        serializado = json.dumps(relatorio, ensure_ascii=False, indent=2) + '\n'
        historico = {k: relatorio[k] for k in ('gerado_em', 'hoje', 'politica_sha256', 'dimensoes', 'resumo')}
        historico['formato'] = 'elpis-saude-historico-v1'
        historico['achados'] = {a['id']: a['severidade'] for a in achados}
        # Confere destinos existentes antes de iniciar as escritas pedidas.
        for destino in destinos.values():
            if destino.exists() and not destino.is_file():
                raise ValueError(f'saída não é arquivo regular: {destino}')
            pai = destino.parent
            while not pai.exists():
                pai = pai.parent
            if not pai.is_dir() or not os.access(pai, os.W_OK):
                raise ValueError(f'pasta de saída não gravável: {pai}')
        for nome, destino in destinos.items():
            destino.parent.mkdir(parents=True, exist_ok=True)
            if nome == 'json':
                destino.write_text(serializado, encoding='utf-8')
            else:
                with destino.open('a', encoding='utf-8') as arquivo:
                    arquivo.write(json.dumps(historico, ensure_ascii=False) + '\n')
        if args.emitir_escopos:
            print(json.dumps({args.emitir_escopos: escopos(relatorio, raiz, p)}, ensure_ascii=False))
        resumo_humano(relatorio, sys.stderr if args.emitir_escopos else sys.stdout)
        if args.gate == 'P0' and relatorio['resumo']['P0']:
            return 3
        if args.gate == 'P1' and (relatorio['resumo']['P0'] or relatorio['resumo']['P1']):
            return 3
        if args.gate in ('novos', 'novos-no-escopo'):
            comp = relatorio['comparacao']
            ids = set(comp['novos']) | {a['id'] for a in comp['agravados']}
            no_escopo = lambda path: args.gate == 'novos' or path in escopo
            if (comp['politica_divergente']
                    or any(no_escopo(r['path']) for r in comp['regressoes'])
                    or any(a['id'] in ids and a['severidade'] in ('P0', 'P1')
                           and no_escopo(a['path']) for a in achados)):
                return 3
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError,
            yaml.YAMLError, re.error, subprocess.SubprocessError) as exc:
        print(f'erro: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
