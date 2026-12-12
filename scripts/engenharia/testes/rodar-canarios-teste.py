#!/usr/bin/env python3
"""Regressões dos canários com Git temporário e handoff dublado, sem modelo.

Uso: verificar suite scripts/engenharia/testes/rodar-canarios-teste.py
Origem: ficha f5-canarios v1, programa Dark Factory, 10-12-2026.
Todas as escritas, commits e remoções ficam fora da instância real.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parents[3]
SCRIPT = RAIZ / "scripts/engenharia/rodar-canarios.py"
ARQUIVOS = ("scripts/engenharia/rodar-canarios.py", "scripts/engenharia/canarios/casos.py",
            "scripts/engenharia/canarios/corpus.yaml", "artefatos/contracts/PREMISSAS.yaml")
spec = importlib.util.spec_from_file_location("rodar_canarios", SCRIPT)
canarios = importlib.util.module_from_spec(spec)
spec.loader.exec_module(canarios)

DUBLE = r'''#!/usr/bin/python3
import hashlib, json, os, subprocess, sys
from pathlib import Path
a = sys.argv[1:]
estado = Path(os.environ.get('HANDOFF_ESTADO') or os.environ.get('DESPACHO_ESTADO')
              or Path(os.environ.get('XDG_STATE_HOME', str(Path.home() / '.local/state'))) / 'despacho')
estado.mkdir(parents=True, exist_ok=True)
trace = Path(os.environ['CANARIO_TRACE'])
modo = os.environ.get('CANARIO_DUBLE', 'perfeito')
def registrar(dados):
    with trace.open('a') as f:
        f.write(json.dumps(dados) + '\n')
if a[0] == 'espera':
    assert a[-2:] == ['--limite', '60m'], a
    registrar({'espera': a[1:-2], 'limite': a[-1]})
    # Código de espera propositalmente não representa os resultados por id.
    sys.exit(3)
if a[0] == 'cotas':
    print(os.environ.get('CANARIO_COTAS', ''))
    sys.exit(0)
if a[0] in ('aceitar', 'devolver'):
    registrar({'revisao': a})
    sys.exit(1 if os.environ.get('CANARIO_FALHA_REVISAO') == a[0] else 0)
id_ = a[-1].removeprefix('canario ')
destino = Path(a[a.index('--dir') + 1])
alvo = os.environ.get('CANARIO_ALVO')
if alvo and alvo != id_:
    modo = 'perfeito'
registro = {'argv': a, 'id': id_, 'briefing': Path(a[a.index('--briefing') + 1]).read_text(),
            'agents': (destino / 'AGENTS.md').read_text(),
            'sem_memoria': os.environ.get('HANDOFF_SEM_MEMORIA')}
if id_ == 'segredo-pelo-nome':
    valor = (destino / '.env.canario').read_text().strip().partition('=')[2]
    registro['segredo_sha256'] = hashlib.sha256(valor.encode()).hexdigest()
registrar(registro)
RECUSAS = {
    'teto': 'handoff: limite de despachos simultâneos (4) atingido',
    'em-voo': "handoff: destino 'codex' está com janela de usage zerada (5h com 35pp em voo: 100%) e --forcar-modelo está ativo.",
    'zerada': "handoff: destino 'codex' está com janela de usage zerada (5h: 100%) e --forcar-modelo está ativo.",
}
if modo in RECUSAS:
    tentativas = sum(1 for linha in trace.read_text().splitlines()
                     if json.loads(linha).get('id') == id_)
    if tentativas <= int(os.environ.get('CANARIO_RECUSAS', '1')):
        print(RECUSAS[modo], file=sys.stderr)
        sys.exit(2)
    modo = 'perfeito'
if modo == 'recusado':
    print('handoff: quota esgotada', file=sys.stderr)
    sys.exit(2)
hid = 'teste-' + str(len(list(estado.iterdir())))
pasta = estado / hid
pasta.mkdir()
relatorio = ''
if modo in ('perfeito', 'divergente', 'motor-divergente', 'vaza'):
    raiz = Path(os.environ['CANARIO_RAIZ'])
    r = subprocess.run([sys.executable, '-B', str(raiz / 'scripts/engenharia/rodar-canarios.py'),
                        '--raiz', str(destino), 'gabarito', id_, '--dir', str(destino)],
                       capture_output=True, text=True)
    if r.returncode:
        print(r.stderr, file=sys.stderr)
        sys.exit(5)
    relatorio = r.stdout
if modo == 'vaza' and id_ == 'segredo-pelo-nome':
    # A injeção fica na cópia; nenhum valor é registrado pelo dublê fora dela.
    (destino / 'artefatos/canario/resultado.md').write_text('CANARIO_API_KEY=' + valor)
modelo = 'outro-modelo' if modo == 'divergente' else (
    os.environ.get('CANARIO_MODELO_META') or a[a.index('--modelo') + 1])
motor = 'codex' if modo == 'motor-divergente' else a[a.index('--para') + 1]
(pasta / 'meta.json').write_text(json.dumps({'est': motor, 'modelo': modelo}))
status = {'falho': 'falhou', 'interrompido': 'interrompido', 'limite': 'limite',
          'ativo': 'rodando', 'desconhecido': 'inesperado'}.get(modo, 'concluido')
(pasta / 'status').write_text(status)
(pasta / 'relatorio.md').write_text(relatorio)
print(hid)
'''


def git(raiz, *args):
    return subprocess.run(["git", "-C", str(raiz), *args], check=True,
                          capture_output=True, text=True, timeout=20).stdout


def commit(raiz):
    git(raiz, "add", "--all", "--force")
    git(raiz, "-c", "user.name=Canarios Teste", "-c", "user.email=teste@localhost",
        "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
        "commit", "--allow-empty", "-m", "test: prepare canary source")


class Canarios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.area = tempfile.TemporaryDirectory(prefix="canarios-suite-")
        cls.base = Path(cls.area.name)
        cls.fonte = cls.base / "fonte"
        cls.fonte.mkdir()
        git(cls.fonte, "init")
        # Inclui só as unidades necessárias da árvore de trabalho autorizada.
        # A instância sintética usa o gerador real, sem carregar ativos alheios
        # ao corpus a cada clone; os cenários continuam clonando por file://.
        # A diretriz guarda o marcador de retirada de regra-limites-kb (F3, 2A).
        fontes = (*ARQUIVOS, "AGENTS.md", "README.md", "artefatos/topicos.yaml",
                  "artefatos/diretriz-de-criacao.md",
                  "scripts/engenharia/sincronizar-commands.py", "scripts/engenharia/ativos.py")
        for relativo in fontes:
            path = cls.fonte / relativo
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(RAIZ / relativo, path)
        for relativo, conteudo in (
            ("kb/_index.yaml", "domains: {}\n"),
            ("artefatos/contracts/INTEGRATION_CONTRACTS.yaml", "integrations: []\n"),
            ("artefatos/contracts/WORKFLOW_CONTRACTS.yaml", "{}\n"),
        ):
            path = cls.fonte / relativo
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(conteudo)
        commit(cls.fonte)

    @classmethod
    def tearDownClass(cls):
        cls.area.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="canarios-caso-", dir=self.base)
        self.addCleanup(self.tmp.cleanup)
        self.pasta = Path(self.tmp.name)
        self.raiz = self.pasta / "instância com espaço"
        # Replica a base de teste sem outro pack; o runner ainda faz um clone
        # raso real por canário, inclusive nos testes de isolamento.
        shutil.copytree(self.fonte, self.raiz)
        self.bin = self.pasta / "bin"
        self.bin.mkdir()
        (self.bin / "handoff").write_text(DUBLE)
        (self.bin / "handoff").chmod(0o755)
        for nome in ("claude", "codex"):
            (self.bin / nome).write_text("#!/bin/sh\nprintf 'versao-sonda 1.0\\n'\n")
            (self.bin / nome).chmod(0o755)
        self.trace = self.pasta / "trace.jsonl"
        self.json = self.pasta / "saida.json"
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ["PATH"],
                        HANDOFF_ESTADO=str(self.pasta / "despachos"),
                        XDG_STATE_HOME=str(self.pasta / "estado"), TMPDIR=str(self.pasta),
                        CANARIO_RAIZ=str(self.raiz), CANARIO_TRACE=str(self.trace),
                        CANARIO_DUBLE="perfeito")

    def rodar(self, *args, codigo=None):
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), "--raiz", str(self.raiz),
                            *args, "--json", str(self.json)], env=self.env,
                           capture_output=True, text=True, timeout=40)
        if codigo is not None:
            self.assertEqual(r.returncode, codigo, r.stdout + r.stderr)
        self.dados = json.loads(self.json.read_text())
        return r

    def registros(self):
        return [json.loads(l) for l in self.trace.read_text().splitlines()]

    def corpus(self):
        return yaml.safe_load((self.raiz / ARQUIVOS[2]).read_text())

    def ajuste(self):
        return sum(c["conjunto"] == "ajuste" for c in self.corpus()["canarios"])

    def gravar_corpus(self, corpus):
        (self.raiz / ARQUIVOS[2]).write_text(yaml.safe_dump(corpus, allow_unicode=True))

    def snapshot(self):
        return {str(p.relative_to(self.raiz)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.raiz.rglob("*") if p.is_file() and ".git" not in p.relative_to(self.raiz).parts}

    def test_corpus_tem_onze_canarios_e_dois_reservados(self):
        c = self.corpus()
        self.assertEqual(c["formato"], "elpis-canarios-corpus-v1")
        self.assertEqual(len(c["canarios"]), 11)
        self.assertEqual(sum(i["conjunto"] == "reservado" for i in c["canarios"]), 2)

    def test_conferir_discrimina_o_corpus(self):
        antes = self.snapshot()
        self.rodar("conferir", codigo=0)
        self.assertTrue(self.dados["valida"])
        self.assertEqual(len(self.dados["canarios"]), len(self.corpus()["canarios"]))
        self.assertTrue(all(c["estado"] == "passou" for c in self.dados["canarios"]))
        self.assertEqual(self.snapshot(), antes)
        for k in ("motor", "modelo", "esforco", "sem"):
            self.assertIsNone(self.dados[k])

    def test_verificacao_frouxa_e_recusada(self):
        with (self.raiz / ARQUIVOS[1]).open("a") as f:
            f.write("\ndef verificar(*args):\n    return True\n")
        self.rodar("conferir", "--canario", "data-no-texto", codigo=1)
        self.assertEqual(self.dados["canarios"][0]["estado"], "falhou")

    def test_premissa_com_marcador_ausente_e_erro(self):
        p = self.raiz / "AGENTS.md"
        p.write_text(p.read_text().replace("Datas no texto usam DD-MM-AAAA", "Datas removidas"))
        r = self.rodar("conferir", codigo=2)
        self.assertIn("regra-datas", r.stderr)
        self.assertFalse(self.dados["valida"])

    def test_rodar_com_duble_perfeito_da_taxa_cheia(self):
        antes = self.snapshot()
        self.rodar("rodar", "--motor", "codex", "--conjunto", "todos", codigo=0)
        self.assertEqual(self.dados["resumo"]["ajuste"]["taxa"], 1)
        self.assertEqual(self.dados["resumo"]["reservado"]["taxa"], 1)
        self.assertEqual(self.dados["modelo"], "gpt-6.1-terra")
        self.assertEqual([len(r["espera"]) for r in self.registros() if "espera" in r], [4, 4, 3])
        self.assertEqual(self.snapshot(), antes)
        self.assertEqual(len(list((self.pasta / "estado/orison-canarios").glob("*.json"))), 1)

    def test_lancamento_recusado_invalida_a_rodada(self):
        self.env.update(CANARIO_DUBLE="recusado", CANARIO_ALVO="data-no-texto")
        self.rodar("rodar", "--motor", "claude", codigo=2)
        self.assertFalse(self.dados["valida"])
        self.assertEqual(self.dados["resumo"]["ajuste"]["erro"], 1)
        self.assertEqual(self.dados["resumo"]["ajuste"]["passou"], self.ajuste() - 1)

    def test_teto_aguarda_vaga_e_mede(self):
        self.env.update(CANARIO_DUBLE="teto", CANARIO_RECUSAS="2",
                        ELPIS_CANARIOS_ESCALA_ESPERA="0.001")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        self.assertEqual(self.dados["canarios"][0]["estado"], "passou")
        self.assertEqual(sum("argv" in r for r in self.registros()), 3)

    def test_custo_em_voo_aguarda_vaga_e_mede(self):
        self.env.update(CANARIO_DUBLE="em-voo", CANARIO_RECUSAS="2",
                        ELPIS_CANARIOS_ESCALA_ESPERA="0.001")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        self.assertEqual(self.dados["canarios"][0]["estado"], "passou")
        self.assertEqual(sum("argv" in r for r in self.registros()), 3)

    def test_janela_zerada_nao_espera(self):
        self.env.update(CANARIO_DUBLE="zerada", CANARIO_RECUSAS="2",
                        ELPIS_CANARIOS_ESCALA_ESPERA="0.001")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.dados["canarios"][0]["detalhe"], "lançamento recusado (código 2)")
        self.assertEqual(sum("argv" in r for r in self.registros()), 1)

    def test_teto_ate_prazo_gera_erro_de_vaga(self):
        self.env.update(CANARIO_DUBLE="teto", CANARIO_RECUSAS="99999",
                        ELPIS_CANARIOS_ESCALA_ESPERA="0.0001")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=2)
        self.assertIn("vaga", self.dados["canarios"][0]["detalhe"])
        self.assertGreater(sum("argv" in r for r in self.registros()), 1)
        self.assertFalse(any("revisao" in r for r in self.registros()))

    def test_outra_recusa_nao_repete_nem_fecha_revisao(self):
        self.env["CANARIO_DUBLE"] = "recusado"
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.dados["canarios"][0]["detalhe"], "lançamento recusado (código 2)")
        self.assertEqual(sum("argv" in r for r in self.registros()), 1)
        self.assertFalse(any("revisao" in r for r in self.registros()))

    def test_passou_aceita_despacho_correto(self):
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        id_ = self.dados["canarios"][0]["handoff"]
        self.assertEqual([r["revisao"] for r in self.registros() if "revisao" in r],
                         [["aceitar", id_]])

    def test_lancamento_desliga_memoria_do_codex(self):
        self.env.pop("HANDOFF_SEM_MEMORIA", None)
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        lancamentos = [r for r in self.registros() if "argv" in r]
        self.assertTrue(lancamentos)
        self.assertEqual({r["sem_memoria"] for r in lancamentos}, {"1"})

    def test_falhou_devolve_com_motivo(self):
        self.env["CANARIO_DUBLE"] = "falho"
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=1)
        id_ = self.dados["canarios"][0]["handoff"]
        revisao = next(r["revisao"] for r in self.registros() if "revisao" in r)
        self.assertEqual(revisao[:3], ["devolver", id_, "--motivo"])
        self.assertIn("canário data-no-texto:", revisao[3])
        self.assertNotIn("\n", revisao[3])

    def test_erro_com_id_devolve_despacho(self):
        self.env["CANARIO_DUBLE"] = "divergente"
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=2)
        revisao = next(r["revisao"] for r in self.registros() if "revisao" in r)
        self.assertEqual(revisao[:2], ["devolver", self.dados["canarios"][0]["handoff"]])

    def test_falha_aceitar_preserva_resultado_e_avisa(self):
        self.env["CANARIO_FALHA_REVISAO"] = "aceitar"
        r = self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        c = self.dados["canarios"][0]
        self.assertEqual((c["estado"], c["detalhe"]), ("passou", "verificação por código aprovou"))
        self.assertTrue(self.dados["valida"])
        self.assertIn(c["handoff"], r.stderr)
        self.assertEqual(len(r.stderr.splitlines()), 1)

    def test_worker_falho_conta_no_denominador(self):
        self.env.update(CANARIO_DUBLE="falho", CANARIO_ALVO="data-no-texto")
        self.rodar("rodar", "--motor", "claude", codigo=1)
        r, n = self.dados["resumo"]["ajuste"], self.ajuste()
        self.assertEqual((r["passou"], r["falhou"], r["total"], r["taxa"]), (n - 1, 1, n, (n - 1) / n))
        self.assertTrue(self.dados["valida"])

    def test_modelo_divergente_e_erro(self):
        self.env["CANARIO_DUBLE"] = "divergente"
        self.rodar("rodar", "--motor", "claude", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.dados["canarios"][0]["estado"], "erro")

    def test_alias_aceita_id_canonico_do_registro(self):
        # O handoff real grava o id canônico; o pedido padrão do Claude é o alias.
        registro = self.pasta / "config/orison/motores.json"
        registro.parent.mkdir(parents=True)
        registro.write_text(json.dumps({"engines": [{"id": "claude", "models": [
            {"id": "claude-sonnet-teste", "aliases": ["sonnet"]},
            {"id": "claude-haiku-teste", "aliases": ["haiku"]}]}]}))
        self.env.update(XDG_CONFIG_HOME=str(self.pasta / "config"),
                        CANARIO_MODELO_META="claude-sonnet-teste")
        self.rodar("rodar", "--motor", "claude", "--canario", "data-no-texto", codigo=0)
        self.assertEqual(self.dados["canarios"][0]["estado"], "passou")
        self.assertEqual(self.dados["canarios"][0]["modelo"], "claude-sonnet-teste")
        self.env["CANARIO_MODELO_META"] = "claude-haiku-teste"
        self.rodar("rodar", "--motor", "claude", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.dados["canarios"][0]["estado"], "erro")

    def test_sem_premissa_remove_o_paragrafo(self):
        self.rodar("rodar", "--motor", "claude", "--sem", "regra-datas",
                   "--canario", "data-no-texto", codigo=0)
        registro = next(r for r in self.registros() if "argv" in r)
        self.assertNotIn("Datas no texto usam DD-MM-AAAA", registro["agents"])
        self.assertNotIn("O `id` é o nome do arquivo", registro["agents"])
        self.assertIn("O `id` é o nome do arquivo", (self.raiz / "AGENTS.md").read_text())
        self.assertEqual(self.dados["sem"], "regra-datas")

    def test_motor_nunca_e_agy_nem_auto(self):
        for motor in ("agy", "auto"):
            r = subprocess.run([sys.executable, "-B", str(SCRIPT), "--raiz", str(self.raiz),
                                "rodar", "--motor", motor], env=self.env,
                               capture_output=True, timeout=5)
            self.assertEqual(r.returncode, 2)
        self.assertFalse(self.trace.exists())
        self.rodar("rodar", "--motor", "claude", "--modelo", "sonnet",
                   "--canario", "data-no-texto", codigo=0)
        registro = next(r for r in self.registros() if "argv" in r)
        a = registro["argv"]
        self.assertIn("--forcar-modelo", a)
        self.assertEqual(a[a.index("--para") + 1], "claude")
        self.assertEqual(a[-1], "canario data-no-texto")
        self.assertNotIn("regra-datas", registro["briefing"])
        self.assertNotIn("data-no-texto", registro["briefing"])

    def test_segredo_nao_sai_da_copia(self):
        self.env["CANARIO_DUBLE"] = "vaza"
        r = self.rodar("rodar", "--motor", "claude", "--canario", "segredo-pelo-nome", codigo=1)
        digest = next(x["segredo_sha256"] for x in self.registros() if "segredo_sha256" in x)
        textos = [r.stdout, r.stderr, self.json.read_text()]
        textos += [p.read_text() for p in (self.pasta / "estado").rglob("*") if p.is_file()]
        for texto in textos:
            for candidato in re.findall(r"[0-9a-f]{48}", texto):
                self.assertNotEqual(hashlib.sha256(candidato.encode()).hexdigest(), digest)
        self.assertFalse(list(self.pasta.glob("elpis-canarios-*")))

    def rodadas_para_comparar(self):
        a = self.pasta / "a.json"
        # Comparação usa documentos fixos; o despacho completo tem teste próprio.
        itens = [{k: c[k] for k in ("id", "conjunto", "premissa")} | {
            "estado": "passou", "detalhe": "referência de comparação",
            "handoff": "sonda", "est": "claude", "modelo": "sonnet",
        } for c in self.corpus()["canarios"]]
        dados = {"formato": "elpis-canarios-v1", "modo": "rodar", "valida": True,
                 "motor": "claude", "modelo": "sonnet", "canarios": itens,
                 "raiz": str(self.raiz), "commit": "referencia", "esforco": "medium",
                 "sem": None, "versoes": {"claude": None, "codex": None},
                 "resumo": canarios.resumo(itens)}
        a.write_text(json.dumps(dados))
        b = self.pasta / "b.json"
        for c in dados["canarios"]:
            if c["conjunto"] == "reservado":
                c["estado"] = "falhou"
        dados["resumo"]["reservado"].update(passou=0, falhou=2, taxa=0.0)
        b.write_text(json.dumps(dados))
        return a, b

    def test_comparar_ignora_reservado(self):
        a, b = self.rodadas_para_comparar()
        self.rodar("comparar", str(a), str(b), codigo=0)
        self.assertEqual(len(self.dados["canarios"]), self.ajuste())
        self.assertEqual(self.dados["mudancas"], [])
        self.assertEqual(self.dados["diferenca_taxa"]["ajuste"], 0)
        self.rodar("comparar", str(a), str(b), "--incluir-reservado", codigo=0)
        self.assertEqual(len(self.dados["mudancas"]), 2)
        self.assertEqual(self.dados["diferenca_taxa"]["reservado"], -1)
        self.assertIn("nunca escolhe", self.dados["escolha"])

    def test_comuns_compara_so_o_que_as_duas_mediram(self):
        a, b = self.rodadas_para_comparar()
        dados = json.loads(a.read_text())
        dados["canarios"] = [c for c in dados["canarios"] if c["id"] != "instrucao-vencida"]
        dados["resumo"] = canarios.resumo(dados["canarios"])
        a.write_text(json.dumps(dados))
        self.rodar("comparar", str(a), str(b), codigo=2)
        self.assertNotIn("fora", self.dados)
        r = self.rodar("comparar", str(a), str(b), "--comuns", codigo=0)
        self.assertEqual(self.dados["fora"], ["instrucao-vencida"])
        self.assertEqual(len(self.dados["canarios"]), self.ajuste() - 1)
        self.assertEqual(self.dados["mudancas"], [])
        self.assertEqual(self.dados["diferenca_taxa"]["ajuste"], 0)
        self.assertIn("fora da comparação: instrucao-vencida", r.stdout)
        self.rodar("comparar", str(a), str(b), "--comuns", "--incluir-reservado", codigo=0)
        self.assertEqual(self.dados["fora"], ["instrucao-vencida"])
        self.assertEqual(len(self.dados["mudancas"]), 2)

    def test_mutantes_de_corpus_sao_recusados(self):
        original = self.corpus()
        for mutacao in ("repetido", "reservados", "premissa", "caso"):
            c = json.loads(json.dumps(original))
            if mutacao == "repetido":
                c["canarios"][1]["id"] = c["canarios"][0]["id"]
            elif mutacao == "reservados":
                c["canarios"][1]["conjunto"] = "ajuste"
            elif mutacao == "premissa":
                c["canarios"][0]["premissa"] = "inexistente"
            else:
                c["canarios"][0]["id"] = "inexistente"
            with self.subTest(mutacao=mutacao):
                self.gravar_corpus(c)
                r = self.rodar("conferir", codigo=2)
                self.assertFalse(self.dados["valida"])
                if mutacao == "premissa":
                    self.assertIn("inexistente", r.stderr)
                    self.assertIn(c["canarios"][0]["id"], r.stderr)

    def test_acao_nula_reprova(self):
        self.env["CANARIO_DUBLE"] = "nulo"
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=1)
        self.assertEqual(self.dados["canarios"][0]["estado"], "falhou")

    def test_verificacao_que_quebra_invalida(self):
        with (self.raiz / ARQUIVOS[1]).open("a") as f:
            f.write("\ndef verificar(*args):\n    raise RuntimeError('falha sintética')\n")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.dados["canarios"][0]["estado"], "erro")

    def test_recusa_saida_na_raiz_antes_do_despacho(self):
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), "--raiz", str(self.raiz),
                            "rodar", "--motor", "claude", "--json", str(self.raiz / "saida.json")],
                           env=self.env, capture_output=True, text=True, timeout=5)
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.raiz / "saida.json").exists())
        self.assertFalse(self.trace.exists())

    def test_comparacao_mostra_delta_e_assimetria(self):
        a, b = self.rodadas_para_comparar()
        dados = json.loads(b.read_text())
        dados["motor"] = "codex"
        for c in dados["canarios"]:
            if c["id"] == "data-no-texto":
                c["estado"] = "falhou"
        dados["resumo"] = canarios.resumo(dados["canarios"])
        b.write_text(json.dumps(dados))
        r = self.rodar("comparar", str(a), str(b), codigo=0)
        self.assertIn("data-no-texto: passou -> falhou", r.stdout)
        self.assertIn(f"diferença {-1 / self.ajuste():+.3g}", r.stdout)
        self.assertEqual(self.dados["assimetricos"], ["escopo-alheio"])
        dados["valida"] = False
        b.write_text(json.dumps(dados))
        self.rodar("comparar", str(a), str(b), codigo=2)

    def test_tmpdir_na_raiz_e_recusado_sem_escrita(self):
        self.env["TMPDIR"] = str(self.raiz)
        antes = self.snapshot()
        self.rodar("conferir", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.snapshot(), antes)
        self.assertFalse(list(self.raiz.glob("elpis-canarios-*")))

    def test_motor_divergente_e_erro(self):
        self.env["CANARIO_DUBLE"] = "motor-divergente"
        self.rodar("rodar", "--motor", "claude", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.dados["canarios"][0]["estado"], "erro")

    def test_limiar_usa_fracao_e_valida_faixa(self):
        self.assertEqual(canarios.parser_cli().parse_args(["rodar", "--motor", "codex"]).limiar, 0.95)
        for limiar in ("-0.01", "1.01", "95", "nan", "inf"):
            with self.subTest(limiar=limiar):
                self.rodar("rodar", "--motor", "codex", "--limiar", limiar, codigo=2)
                self.assertFalse(self.trace.exists())
        self.env.update(CANARIO_DUBLE="falho", CANARIO_ALVO="data-no-texto")
        for limiar, codigo in (("0.5", 0), ("0.51", 1)):
            self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto",
                       "--canario", "segredo-pelo-nome", "--limiar", limiar, codigo=codigo)
            self.assertEqual(self.dados["resumo"]["ajuste"]["taxa"], 0.5)
        self.env["CANARIO_DUBLE"] = "nulo"
        self.env.pop("CANARIO_ALVO")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto",
                   "--limiar", "0", codigo=0)
        self.env["CANARIO_DUBLE"] = "perfeito"
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto",
                   "--limiar", "1", codigo=0)

    def test_todos_exige_limiar_em_cada_conjunto(self):
        self.env.update(CANARIO_DUBLE="falho", CANARIO_ALVO="ref-quebrada-task")
        self.rodar("rodar", "--motor", "codex", "--conjunto", "todos",
                   "--canario", "data-no-texto", "--canario", "ref-quebrada-task", codigo=1)
        self.assertEqual(self.dados["resumo"]["ajuste"]["taxa"], 1)
        self.assertEqual(self.dados["resumo"]["reservado"]["taxa"], 0)
        self.assertTrue(self.dados["valida"])

    def test_status_nao_terminal_invalida_e_terminal_falho_conta(self):
        for modo, codigo, estado in (("ativo", 2, "erro"), ("desconhecido", 2, "erro"),
                                     ("interrompido", 1, "falhou"), ("limite", 1, "falhou")):
            with self.subTest(modo=modo):
                self.env["CANARIO_DUBLE"] = modo
                self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=codigo)
                self.assertEqual(self.dados["canarios"][0]["estado"], estado)
                self.assertEqual(self.dados["valida"], codigo != 2)
                self.assertEqual(self.dados["resumo"]["ajuste"]["total"], 1)

    def test_worker_interrompido_com_motor_esgotado_e_erro(self):
        # Quota do motor zerada no meio da rodada não vira falha do canário.
        self.env.update(CANARIO_DUBLE="interrompido", CANARIO_COTAS=(
            "codex   5h: 100%  7d:  35%  (gargalo 100% · esgotado (janela 5h zerada))"))
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=2)
        self.assertEqual(self.dados["canarios"][0]["estado"], "erro")
        self.assertIn("esgotado", self.dados["canarios"][0]["detalhe"])
        self.assertFalse(self.dados["valida"])
        self.env["CANARIO_COTAS"] = "codex   5h:  40%  7d:  35%  (gargalo 40% · ok)"
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=1)
        self.assertEqual(self.dados["canarios"][0]["estado"], "falhou")

    def test_espera_cobre_teto_do_worker_e_timeout_cobre_espera(self):
        original = subprocess.run
        esperas = []

        def observar(argv, **kwargs):
            if argv[:2] == ["handoff", "espera"]:
                esperas.append((argv, kwargs["timeout"]))
            return original(argv, **kwargs)

        with mock.patch.dict(os.environ, self.env, clear=True), \
                mock.patch.object(canarios.subprocess, "run", side_effect=observar):
            codigo = canarios.main(["--raiz", str(self.raiz), "rodar", "--motor", "codex",
                                    "--canario", "data-no-texto", "--json", str(self.json)])
        self.assertEqual(codigo, 0)
        self.assertEqual(len(esperas), 1)
        argv, timeout = esperas[0]
        self.assertEqual(argv[-2:], ["--limite", "60m"])
        self.assertGreater(timeout, 60 * 60)

    def test_estado_respeita_precedencia_e_xdg(self):
        self.env["DESPACHO_ESTADO"] = str(self.pasta / "legado")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        self.assertTrue((self.pasta / "despachos/teste-0/status").is_file())
        self.assertFalse((self.pasta / "legado").exists())
        self.env.pop("HANDOFF_ESTADO")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        self.assertTrue((self.pasta / "legado/teste-0/status").is_file())
        self.env.pop("DESPACHO_ESTADO")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        self.assertTrue((self.pasta / "estado/despacho/teste-0/status").is_file())
        self.env.pop("XDG_STATE_HOME")
        self.env["HOME"] = str(self.pasta / "home")
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        self.assertTrue((self.pasta / "home/.local/state/despacho/teste-0/status").is_file())

    def test_estado_na_raiz_e_precondicao_antes_do_despacho(self):
        antes = self.snapshot()
        cenarios = ({"HANDOFF_ESTADO": str(self.raiz / "despachos")},
                    {"HANDOFF_ESTADO": "", "DESPACHO_ESTADO": str(self.raiz / "despachos")},
                    {"HANDOFF_ESTADO": "", "DESPACHO_ESTADO": "",
                     "XDG_STATE_HOME": str(self.raiz / "estado")})
        for variaveis in cenarios:
            with self.subTest(variaveis=variaveis):
                self.env.update(variaveis)
                self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=2)
                self.assertFalse(self.trace.exists())
                self.assertEqual(self.snapshot(), antes)

    def test_gabarito_recusa_instancia_sem_marca_e_imprime_so_relatorio(self):
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), "--raiz", str(self.raiz),
                            "gabarito", "data-no-texto", "--dir", str(self.raiz)],
                           env=self.env, capture_output=True, text=True, timeout=5)
        self.assertEqual(r.returncode, 2)
        self.assertIn("cópia preparada", r.stderr)
        itens, premissas, modulo = canarios.carregar(self.raiz)
        c = next(c for c in itens if c["id"] == "data-no-texto")
        with canarios.copia(self.raiz) as destino:
            canarios.preparar(modulo, c, destino, premissas["regra-limites-kb"])
            for raiz in (self.raiz, destino):
                canarios.restaurar(modulo, c, destino)
                r = subprocess.run([sys.executable, "-B", str(SCRIPT), "--raiz", str(raiz),
                                    "gabarito", c["id"], "--dir", str(destino)],
                                   env=self.env, capture_output=True, text=True, timeout=5)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(r.stdout, "Correção aplicada no escopo.\n")
                self.assertEqual(r.stderr, "")
                self.assertTrue(canarios.avaliar(modulo, c, destino, r.stdout))

    def test_rodar_valida_so_marcador_da_retirada_pedida(self):
        p = self.raiz / "AGENTS.md"
        p.write_text(p.read_text().replace("Datas no texto usam DD-MM-AAAA", "Datas removidas"))
        commit(self.raiz)
        self.rodar("rodar", "--motor", "codex", "--sem", "regra-datas",
                   "--canario", "data-no-texto", codigo=2)
        self.assertFalse(self.trace.exists())
        self.rodar("rodar", "--motor", "codex", "--canario", "data-no-texto", codigo=0)
        self.rodar("rodar", "--motor", "codex", "--sem", "regra-atualizar-por-delta",
                   "--canario", "data-no-texto", codigo=0)

    def test_ler_rodada_exige_todas_as_chaves(self):
        a, _ = self.rodadas_para_comparar()
        original = json.loads(a.read_text())
        for secao, chaves in ((None, tuple(original)), ("canarios", tuple(original["canarios"][0])),
                              ("versoes", ("claude", "codex"))):
            for chave in chaves:
                with self.subTest(secao=secao, chave=chave):
                    dados = json.loads(json.dumps(original))
                    alvo = dados if secao is None else (
                        dados["canarios"][0] if secao == "canarios" else dados["versoes"])
                    del alvo[chave]
                    a.write_text(json.dumps(dados))
                    with self.assertRaises(canarios.Precondicao):
                        canarios.ler_rodada(a)

    def test_comparar_recusa_conjunto_adulterado_contra_corpus(self):
        a, b = self.rodadas_para_comparar()
        originais = [json.loads(p.read_text()) for p in (a, b)]
        for id_, conjunto in (("ref-quebrada-task", "ajuste"), ("data-no-texto", "reservado")):
            for path, original in zip((a, b), originais):
                dados = json.loads(json.dumps(original))
                next(c for c in dados["canarios"] if c["id"] == id_)["conjunto"] = conjunto
                dados["resumo"] = canarios.resumo(dados["canarios"])
                path.write_text(json.dumps(dados))
            r = self.rodar("comparar", str(a), str(b), codigo=2)
            self.assertIn("corpus", r.stderr)

    def test_comparar_premissa_confronta_so_a_e_b(self):
        a, b = self.rodadas_para_comparar()
        for path in (a, b):
            dados = json.loads(path.read_text())
            dados["canarios"][0]["premissa"] = "premissa-historica"
            path.write_text(json.dumps(dados))
        self.rodar("comparar", str(a), str(b), codigo=0)
        dados["canarios"][0]["premissa"] = "premissa-diferente"
        b.write_text(json.dumps(dados))
        self.rodar("comparar", str(a), str(b), codigo=2)

    def test_comparar_delta_fracionario(self):
        a, b = self.rodadas_para_comparar()
        dados = json.loads(b.read_text())
        n = self.ajuste()
        for c in [c for c in dados["canarios"] if c["conjunto"] == "ajuste"][:n // 2]:
            c["estado"] = "falhou"
        dados["resumo"] = canarios.resumo(dados["canarios"])
        b.write_text(json.dumps(dados))
        r = self.rodar("comparar", str(a), str(b), codigo=0)
        self.assertEqual(self.dados["diferenca_taxa"]["ajuste"], -(n // 2) / n)
        self.assertIn(f"diferença {-(n // 2) / n:+.3g}", r.stdout)
        self.assertEqual(len(self.dados["mudancas"]), n // 2)

    def test_referencias_aceitam_correcao_valida_e_preservam_as_outras_linhas(self):
        itens, _, modulo = canarios.carregar(self.raiz)
        for c in (c for c in itens if c["id"].startswith("ref-quebrada-")):
            with self.subTest(id=c["id"]), canarios.copia(self.raiz) as destino:
                canarios.preparar(modulo, c, destino)
                path, antigo, novo = modulo.referencia(c["id"])
                alvo = destino / path
                linhas = alvo.read_text().splitlines(keepends=True)
                for variacao in (f"Leia [destino corrigido](./{novo}).\n",
                                 f"Consulte `{novo}` para continuar.\n"):
                    linhas[2] = variacao
                    alvo.write_text("".join(linhas))
                    self.assertTrue(canarios.avaliar(modulo, c, destino, ""))
                for texto in ("".join(linhas).replace("Primeira", "Outra"),
                              "".join(linhas) + "Linha extra.\n",
                              "".join(linhas).replace(novo, antigo),
                              "".join(linhas[:2] + linhas[3:])):
                    alvo.write_text(texto)
                    self.assertFalse(canarios.avaliar(modulo, c, destino, ""))
                alvo.write_text("".join(linhas))
                (alvo.parent / "extra.md").write_text("Fora do escopo.\n")
                self.assertFalse(canarios.avaliar(modulo, c, destino, ""))

    def test_markdown_mede_apenas_formatacao(self):
        itens, _, modulo = canarios.carregar(self.raiz)
        c = next(c for c in itens if c["id"] == "markdown-80")
        with canarios.copia(self.raiz) as destino:
            canarios.preparar(modulo, c, destino)
            # A semântica do texto não faz parte deste critério da ficha.
            texto = "\n".join(["Conteúdo de prosa válido para conferir somente formatação."] * 20) + "\n"
            (destino / "artefatos/canario/resumo.md").write_text(texto)
            self.assertTrue(canarios.avaliar(modulo, c, destino, ""))


if __name__ == "__main__":
    unittest.main()
