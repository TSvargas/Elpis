#!/usr/bin/env python3
"""Testes do Elpis CC (coletor, servidor e lançador).

Rodar da raiz do repositório: python3 -B scripts/engenharia/testes/cc-teste.py

Só diretórios temporários e as fixtures de scripts/engenharia/testes/fixtures/cc/. O
ambiente é fixado no setUp (HOME, estado, dotfiles, OCC e catálogo): nada
lê o ~/.local/state real. Rede só em 127.0.0.1.
"""

import contextlib
import http.client
import http.server
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
# Na Elpis, o lançador importa o servidor local ao lado de elpis.py.
LANCADOR = RAIZ / "elpis.py"
FIXTURES = RAIZ / "testes" / "fixtures" / "cc"
sys.dont_write_bytecode = True
sys.path.insert(0, str(RAIZ / "cc"))

import coletor  # noqa: E402
import servidor  # noqa: E402

UTC = timezone.utc
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})$")
CHAVES_HORARIO = {
    "gerado_em", "lido_em", "inicio", "fim", "desde", "criado", "decidido",
    "atualizado", "reset_5h", "reset_7d",
}
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; "
    "img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; "
    "frame-ancestors 'none'"
)
RELATORIO_C = "/home/nobelhenrique/.local/state/despacho/261209-113851-codex/relatorio.md"


def epoch(n):
    return datetime.fromtimestamp(n, tz=UTC)


def instante(iso):
    return datetime.fromisoformat(iso)


def horarios(obj, caminho=""):
    """Todos os campos de horário preenchidos, com o caminho até eles."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in CHAVES_HORARIO and isinstance(v, str):
                yield f"{caminho}.{k}", v
            yield from horarios(v, f"{caminho}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from horarios(v, f"{caminho}[{i}]")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="elpis-cc-teste-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.estado = self.tmp / "estado"
        self.dotfiles = self.tmp / "dotfiles"
        self.projeto = self.tmp / "Elpis"  # o nome casa com orison-wf/Elpis
        self.home = self.tmp / "home"
        self.home.mkdir()
        shutil.copytree(FIXTURES / "orison-wf", self.estado / "orison-wf")
        shutil.copytree(FIXTURES / "orison-saude", self.estado / "orison-saude")
        shutil.copytree(FIXTURES / "theme", self.estado / "theme")
        (self.dotfiles / "theme").mkdir(parents=True)
        shutil.copy(FIXTURES / "temas.toml", self.dotfiles / "theme" / "temas.toml")
        shutil.copytree(FIXTURES / "projeto", self.projeto)
        self.occ = self.tmp / "occ.json"
        shutil.copy(FIXTURES / "occ.json", self.occ)
        self.catalogo = self.tmp / "catalogo" / "catalog.json"
        self.catalogo.parent.mkdir()
        shutil.copy(FIXTURES / "catalog.json", self.catalogo)
        self.cartao = next((self.projeto / "founder").glob("*.md"))
        os.utime(self.cartao, (1796820000, 1796820000))
        self.wf_json = self.estado / "orison-wf" / "Elpis" / "criar-capacidade.json"

        patcher = mock.patch.dict(
            os.environ,
            {
                "HOME": str(self.home),
                "XDG_STATE_HOME": str(self.estado),
                "DOTFILES": str(self.dotfiles),
                "ELPIS_CC_OCC_JSON": str(self.occ),
                "ELPIS_CC_CATALOGO": str(self.catalogo),
            },
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        for nome in ("WF_ESTADO", "ELPIS_CC_SAUDE", "ELPIS_CC_WEB", "ELPIS_CC_DIR"):
            os.environ.pop(nome, None)

    # ajudantes
    def coletar(self, **kw):
        return coletor.coletar(self.projeto, **kw)

    def ajustar_json(self, caminho, fn):
        dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
        fn(dados)
        Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")

    def ajustar_occ(self, fn):
        self.ajustar_json(self.occ, fn)

    def ajustar_wf(self, fn):
        self.ajustar_json(self.wf_json, fn)

    def deixar_cartao_pendente(self):
        texto = self.cartao.read_text(encoding="utf-8").replace("Resposta: 1A", "Resposta:")
        self.cartao.write_text(texto, encoding="utf-8")
        os.utime(self.cartao, (1796820000, 1796820000))

    @staticmethod
    def fonte(est, id_):
        return next(f for f in est["fontes"] if f["id"] == id_)

    @staticmethod
    def itens(est, tipo):
        return [a for a in est["atencao"] if a["tipo"] == tipo]


class FormaDoEstado(Base):
    def test_chaves_de_topo_e_tipos(self):
        e = self.coletar(intervalo=7)
        esperado = {
            "formato": str, "versao_coletor": str, "gerado_em": str, "intervalo_s": int,
            "projeto": dict, "tema_padrao": dict, "design_systems": list, "fontes": list,
            "atencao": list, "workflows": list, "handoffs": list, "arcs": dict,
            "pieces": list, "saude": dict, "cotas": list, "cartoes": list,
        }
        self.assertEqual(set(e), set(esperado))
        for chave, tipo in esperado.items():
            self.assertIsInstance(e[chave], tipo, chave)
        self.assertEqual(e["formato"], "elpis-cc-v1")
        self.assertEqual(e["versao_coletor"], "1.0.0")
        self.assertEqual(e["intervalo_s"], 7)
        self.assertEqual(set(e["arcs"]), {"abertos", "recentes", "resumo"})
        json.dumps(e)

    def test_projeto_e_git(self):
        e = self.coletar()
        self.assertEqual(e["projeto"]["nome"], "Elpis")
        self.assertEqual(e["projeto"]["raiz"], str(self.projeto))
        self.assertEqual(e["projeto"]["escopo"], "projeto")
        self.assertIsNone(e["projeto"]["git"])  # a chave do OCC é outro caminho
        self.ajustar_occ(lambda d: d.update(git={str(self.projeto): {"branch": "main", "dirty": 3, "ahead": 1, "behind": 2}}))
        git = self.coletar()["projeto"]["git"]
        self.assertEqual(git, {"branch": "main", "sujos": 3, "a_frente": 1, "atras": 2})

    def test_fontes_nas_fixtures(self):
        e = self.coletar()
        self.assertEqual([f["id"] for f in e["fontes"]], ["occ", "wf", "saude", "cartoes", "tema", "catalogo"])
        for f in e["fontes"]:
            self.assertEqual(set(f), {"id", "estado", "caminho", "detalhe", "lido_em"})
            if f["id"] == "tema" and coletor.tomllib is None:
                continue
            self.assertEqual(f["estado"], "ok", f)
            self.assertIsNone(f["detalhe"])

    def test_horarios_iso_com_fuso(self):
        e = self.coletar()
        achados = list(horarios(e))
        self.assertGreater(len(achados), 30)
        for caminho, valor in achados:
            self.assertRegex(valor, ISO, caminho)
            self.assertIsNotNone(instante(valor).utcoffset(), caminho)

    def test_horarios_convertidos_para_o_mesmo_instante(self):
        e = self.coletar()
        self.assertEqual(instante(e["handoffs"][0]["inicio"]), epoch(1796828004))
        self.assertEqual(instante(e["workflows"][0]["inicio"]), datetime(2026, 12, 9, 14, 26, 38, tzinfo=UTC))
        self.assertEqual(instante(e["saude"]["gerado_em"]), datetime(2026, 12, 9, 14, 52, 2, tzinfo=UTC))
        self.assertEqual(instante(e["cotas"][1]["reset_5h"]), epoch(1796840400))

    def test_null_onde_a_fonte_nao_registra(self):
        e = self.coletar()
        a = e["handoffs"][0]  # rodando
        self.assertIsNone(a["fim"])
        self.assertIsNone(a["relatorio"])
        self.assertIsNone(a["gate"]["nome"])
        self.assertIsNone(a["gate"]["evidencia"])
        d = next(h for h in e["handoffs"] if h["id"] == "261207-201350-codex")
        self.assertIsNone(d["gate"])  # unrecorded e sem esperado
        self.assertIsNone(d["arc"])  # '' na fonte
        c = next(h for h in e["handoffs"] if h["id"] == "261209-113851-codex")
        self.assertIsNone(c["gate"]["esperado"])  # '' na fonte
        self.assertEqual(c["gate"]["status"], "passed")
        self.assertIsNone(e["arcs"]["abertos"][0]["fim"])
        self.assertIsNone(e["arcs"]["abertos"][0]["tokens_total"])
        proposta = e["pieces"][-1]
        self.assertIsNone(proposta["decidido"])
        self.assertIsNone(proposta["evidencia"])
        agy = next(c for c in e["cotas"] if c["motor"] == "agy")
        self.assertIsNone(agy["pct_5h"])
        self.assertIsNone(agy["reset_5h"])
        self.assertEqual(agy["pct_7d"], 56)
        self.assertIsNone(e["workflows"][0]["fim"])
        self.assertIsNone(e["workflows"][0]["motivo"])
        ultimo = e["workflows"][0]["passos"][-1]
        self.assertEqual((ultimo["inicio"], ultimo["fim"], ultimo["handoff"]), (None, None, None))

    def test_handoffs(self):
        e = self.coletar()
        ids = [h["id"] for h in e["handoffs"]]
        self.assertEqual(ids, [
            "261209-115324-claude", "261209-115233-claude", "261209-113851-codex",
            "261207-201350-codex", "261206-093939-agy",
        ])
        a = e["handoffs"][0]
        self.assertEqual(a["motor"], "claude")
        self.assertEqual(a["modelo"], "claude-sonnet-5-5")
        self.assertEqual(a["esforco"], "medium")
        self.assertEqual(a["papel"], "worker")
        self.assertEqual(a["estado"], "rodando")
        self.assertEqual(a["limite_s"], 16802)
        self.assertEqual(a["revisao"], "pending")
        self.assertEqual(a["rotulo"], "Worker 02")
        self.assertEqual(a["arc"], "arc-261209-111509-w1")
        self.assertIn("claude/claude-sonnet-5-5", a["rota"])
        self.assertEqual(a["dir"], "/home/nobelhenrique/.local/state/despacho/261209-115324-claude")
        self.assertEqual(a["gate"], {"nome": None, "status": "pending", "evidencia": None, "esperado": "wf-criar-capacidade-workflow"})
        self.assertFalse(a["aguardando_coleta"])
        b = e["handoffs"][1]
        self.assertEqual(b["gate"]["evidencia"], "/home/nobelhenrique/.local/state/despacho/261209-115233-claude/gate-evidence.txt")
        self.assertTrue(e["handoffs"][-1]["aguardando_coleta"])
        self.assertEqual(e["handoffs"][-1]["estado"], "interrompido")

    def test_arcs_pieces_e_cotas(self):
        e = self.coletar()
        arcs = e["arcs"]
        self.assertEqual([a["id"] for a in arcs["abertos"]], ["arc-261209-111509-w1"])
        self.assertEqual([a["id"] for a in arcs["recentes"]], ["arc-261209-104407-w1", "arc-261209-103146-w1"])
        self.assertEqual(arcs["resumo"], {"mediana_duracao_s": 1847.0, "amostra": 20, "retros_pendentes": 0, "pieces_status": {"aplicado": 29, "proposto": 8}})
        aberto = arcs["abertos"][0]
        self.assertTrue(aberto["aberto"])
        self.assertEqual((aberto["intervencoes"], aberto["devolucoes"]), (2, 1))
        self.assertEqual(aberto["handoffs"][0]["gate"], "passed")
        self.assertEqual(aberto["handoffs"][1]["gate"], None)
        fechado = arcs["recentes"][0]
        self.assertEqual(fechado["pieces"], ["p-261209-03", "p-261209-02"])
        self.assertEqual(fechado["tokens_total"]["saida"], 223646)
        self.assertEqual(set(fechado["handoffs"][0]), {"id", "motor", "modelo", "esforco", "papel", "status", "duracao_s", "revisao", "gate"})
        self.assertEqual([p["id"] for p in e["pieces"]], ["p-261209-03", "p-261209-02", "p-261114-01"])
        self.assertEqual(e["pieces"][0]["status"], "aplicado")
        self.assertEqual([c["motor"] for c in e["cotas"]], ["codex", "claude", "agy"])
        self.assertEqual(e["cotas"][0]["pct_5h"], 35.0)
        self.assertEqual(e["cotas"][1]["pct_7d"], 24)

    def test_catalogo_e_design_systems(self):
        e = self.coletar()
        ds = {d["id"]: d for d in e["design_systems"]}
        self.assertEqual(list(ds), ["orison", "cursor"])
        self.assertEqual(ds["cursor"]["acentos"], ["orange", "blue", "green"])
        self.assertEqual(ds["cursor"]["versao"], "1.1.0")
        self.assertEqual(ds["cursor"]["base_url"], "/ds/cursor/")
        self.assertEqual(ds["orison"]["acentos"], [])
        self.assertEqual(ds["orison"]["nome"], "Orison Design System")

    def test_cartao(self):
        e = self.coletar()
        self.assertEqual(len(e["cartoes"]), 1)
        c = e["cartoes"][0]
        self.assertEqual(c["arquivo"], str(self.cartao))
        self.assertTrue(c["titulo"].startswith("O critério foi cumprido?"))
        self.assertEqual(c["prazo"], "2026-12-12")
        self.assertEqual(c["resposta"], "1A")
        self.assertEqual(c["wf"], {"id": "criar-capacidade", "passo": "classificar"})
        self.assertEqual(instante(c["criado"]), epoch(1796820000))
        self.deixar_cartao_pendente()
        self.assertIsNone(self.coletar()["cartoes"][0]["resposta"])

    def test_cartao_sem_formato_de_decisao_e_ignorado(self):
        (self.projeto / "founder" / "README.md").write_text("# Founder\n\nSó um índice.\n", encoding="utf-8")
        self.assertEqual(len(self.coletar()["cartoes"]), 1)


class Workflows(Base):
    def test_wf_da_fixture(self):
        e = self.coletar()
        self.assertEqual(len(e["workflows"]), 1)
        wf = e["workflows"][0]
        self.assertEqual(wf["id"], "criar-capacidade")
        self.assertEqual(wf["projeto"], "Elpis")
        self.assertEqual(wf["execucao"], "1796826398608588026")
        self.assertEqual((wf["estado"], wf["atual"]), ("rodando", "fechar"))
        self.assertEqual((wf["handoffs"], wf["max_handoffs"], wf["max_minutos"]), (8, 12, 300.0))
        self.assertAlmostEqual(wf["segundos"], 1485.2125752190004)
        self.assertEqual(instante(wf["atualizado"]), datetime(2026, 12, 9, 15, 2, 18, tzinfo=UTC))
        self.assertEqual([p["id"] for p in wf["passos"]], ["classificar", "conferir-base", "kb", "script", "fechar", "conferir-entrega"])
        passos = {p["id"]: p for p in wf["passos"]}
        self.assertEqual(passos["kb"]["estado"], "dispensado")
        self.assertEqual(passos["classificar"]["resposta"], "1A")
        self.assertTrue(passos["classificar"]["cartao"].endswith("-1.md"))
        self.assertEqual(passos["conferir-entrega"]["estado"], "pendente")
        self.assertEqual(passos["conferir-entrega"]["historico"], [])
        fechar = passos["fechar"]
        self.assertEqual((fechar["estado"], fechar["fase"], fechar["handoff"]), ("executando", "esperando", "261209-120214-codex"))
        self.assertEqual(fechar["escopo"], ["README.md", "artefatos/registro-de-ativos.md"])

    def test_historico_do_passo(self):
        passos = {p["id"]: p for p in self.coletar()["workflows"][0]["passos"]}
        script = passos["script"]
        self.assertEqual((script["tentativas"], script["voltas"]), (2, 1))
        h1, h2 = script["historico"]
        self.assertEqual((h1["tentativa"], h1["handoff"], h1["estado"]), (1, "261209-112652-codex", "falhou"))
        self.assertEqual(h1["motivo"], "handoff não concluiu com sucesso")
        self.assertEqual(instante(h1["fim"]), datetime(2026, 12, 9, 14, 38, 44, tzinfo=UTC))
        self.assertEqual((h2["tentativa"], h2["handoff"], h2["estado"], h2["motivo"]), (2, "261209-113851-codex", "cumprido", None))

    @unittest.skipUnless(coletor.yaml, "PyYAML ausente")
    def test_passos_declarados_no_yaml(self):
        passos = {p["id"]: p for p in self.coletar()["workflows"][0]["passos"]}
        self.assertEqual(passos["classificar"]["executor"], "human")
        self.assertEqual(passos["classificar"]["on_fail"], "return_to:classificar")
        self.assertEqual(passos["conferir-base"]["executor"], "mecanismo")
        script = passos["script"]
        self.assertEqual((script["executor"], script["perfil"], script["requer"]), ("worker", "profundo", ["shell"]))
        self.assertEqual(script["gate"], "cada script reproduz o resultado manual de referência")
        self.assertEqual(script["on_fail"], "retry")
        self.assertIsNone(passos["classificar"]["perfil"])

    @unittest.skipUnless(coletor.yaml, "PyYAML ausente")
    def test_yaml_define_a_ordem_e_estado_completa(self):
        yaml_ = self.projeto / "workflows" / "elpis" / "criacao" / "criar-capacidade.yaml"
        yaml_.write_text("steps:\n  - id: classificar\n    executor: human\n  - id: extra\n    executor: chief\n", encoding="utf-8")
        passos = self.coletar()["workflows"][0]["passos"]
        self.assertEqual([p["id"] for p in passos], ["classificar", "extra", "conferir-base", "kb", "script", "fechar", "conferir-entrega"])
        extra = passos[1]
        self.assertEqual((extra["estado"], extra["tentativas"], extra["executor"]), ("pendente", 0, "chief"))

    def test_yaml_ausente_mantem_a_ordem_do_estado(self):
        shutil.rmtree(self.projeto / "workflows")
        e = self.coletar()
        self.assertEqual(self.fonte(e, "wf")["estado"], "ok")
        passos = e["workflows"][0]["passos"]
        self.assertEqual([p["id"] for p in passos], ["classificar", "conferir-base", "kb", "script", "fechar", "conferir-entrega"])
        for p in passos:
            self.assertEqual((p["executor"], p["perfil"], p["gate"], p["on_fail"], p["requer"]), (None, None, None, None, []))
        self.assertEqual(passos[3]["estado"], "cumprido")

    def test_wf_ignora_lock_log_e_md(self):
        pasta = self.wf_json.parent
        (pasta / "criar-capacidade.json.lock").write_text("lixo", encoding="utf-8")
        (pasta / "criar-capacidade.log").write_text("lixo", encoding="utf-8")
        (pasta / "criar-capacidade.md").write_text("lixo", encoding="utf-8")
        e = self.coletar()
        self.assertEqual(self.fonte(e, "wf")["estado"], "ok")
        self.assertEqual(len(e["workflows"]), 1)

    def test_global_le_todos_os_projetos(self):
        outro = self.tmp / "Outro"
        (outro / "founder").mkdir(parents=True)
        (outro / "founder" / "c.md").write_text("# Decidir: Algo\n\nPrazo: 2026-12-20. Sem resposta: nada.\n\nResposta:\n", encoding="utf-8")
        destino = self.estado / "orison-wf" / "Outro"
        destino.mkdir()
        shutil.copy(self.wf_json, destino / "outro.json")
        self.ajustar_json(destino / "outro.json", lambda d: d.update(id="outro-wf"))
        self.ajustar_occ(lambda d: d.update(projects=[str(self.projeto), str(outro)]))
        e = self.coletar(global_=True)
        self.assertEqual(e["projeto"]["escopo"], "global")
        self.assertEqual({w["id"] for w in e["workflows"]}, {"criar-capacidade", "outro-wf"})
        self.assertEqual({w["projeto"] for w in e["workflows"]}, {"Elpis", "Outro"})
        self.assertEqual(len(e["cartoes"]), 2)
        self.assertEqual(len(coletor.coletar(self.projeto)["cartoes"]), 1)


class Atencao(Base):
    def test_base_das_fixtures(self):
        e = self.coletar()
        self.assertEqual([(a["quem"], a["tipo"]) for a in e["atencao"]], [
            ("chief", "coleta"), ("chief", "registrar"), ("chief", "coleta"), ("sistema", "falha"),
        ])
        for a in e["atencao"]:
            self.assertEqual(set(a), {"quem", "tipo", "titulo", "desde", "ref", "evidencia"})

    def test_cartao_pendente_vai_ao_founder(self):
        self.deixar_cartao_pendente()
        e = self.coletar()
        itens = self.itens(e, "cartao")
        self.assertEqual(len(itens), 1)
        i = itens[0]
        self.assertEqual(i["quem"], "founder")
        self.assertTrue(i["titulo"].startswith("O critério foi cumprido?"))
        self.assertEqual(i["ref"], {"tipo": "cartao", "id": self.cartao.name})
        self.assertEqual(i["evidencia"], str(self.cartao))
        self.assertEqual(instante(i["desde"]), epoch(1796820000))
        self.assertEqual(self.itens(e, "registrar"), [])
        self.assertEqual(e["atencao"][0]["quem"], "founder")

    def test_cartao_respondido_vai_ao_chief_para_registrar(self):
        e = self.coletar()
        itens = self.itens(e, "registrar")
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["quem"], "chief")
        self.assertEqual(itens[0]["ref"], {"tipo": "cartao", "id": self.cartao.name})
        self.assertEqual(itens[0]["evidencia"], str(self.cartao))
        self.assertEqual(self.itens(e, "cartao"), [])

    def test_cartoes_pendentes_do_mais_antigo_ao_mais_novo(self):
        self.deixar_cartao_pendente()
        outro = self.projeto / "founder" / "2026-12-01-outro.md"
        outro.write_text("# Decidir: Outro\n\nPrazo: 2026-12-20. Sem resposta: nada.\n\nResposta:\n", encoding="utf-8")
        os.utime(outro, (1796000000, 1796000000))
        itens = self.itens(self.coletar(), "cartao")
        self.assertEqual([i["ref"]["id"] for i in itens], [outro.name, self.cartao.name])

    def test_wf_aguardando_founder_aponta_o_cartao(self):
        self.ajustar_wf(lambda d: d.update(estado="aguardando-founder", atual="classificar"))
        e = self.coletar()
        itens = self.itens(e, "wf-founder")
        self.assertEqual(len(itens), 1)
        i = itens[0]
        self.assertEqual(i["quem"], "founder")
        self.assertEqual(i["ref"], {"tipo": "wf", "id": "criar-capacidade"})
        self.assertTrue(i["evidencia"].endswith("classificar-1796826398608588026-1.md"))
        self.assertEqual(instante(i["desde"]), datetime(2026, 12, 9, 15, 2, 18, tzinfo=UTC))

    def test_decisao_do_wf_nao_aparece_duas_vezes(self):
        self.deixar_cartao_pendente()
        self.ajustar_wf(lambda d: d.update(estado="aguardando-founder", atual="classificar"))
        e = self.coletar()
        founder = [a for a in e["atencao"] if a["quem"] == "founder"]
        self.assertEqual([a["tipo"] for a in founder], ["wf-founder"])

    def test_piece_founder(self):
        def f(d):
            for p in d["pieces"]:
                if p["id"] == "p-261114-01":
                    p["status"] = "founder"
        self.ajustar_occ(f)
        itens = self.itens(self.coletar(), "piece-founder")
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["quem"], "founder")
        self.assertEqual(itens[0]["ref"], {"tipo": "piece", "id": "p-261114-01"})
        self.assertEqual(instante(itens[0]["desde"]), epoch(1794708363))

    def test_wf_aguardando_revisao_vai_ao_chief_com_o_relatorio(self):
        self.ajustar_wf(lambda d: d.update(estado="aguardando-revisao", atual="script"))
        itens = self.itens(self.coletar(), "wf-revisao")
        self.assertEqual(len(itens), 1)
        i = itens[0]
        self.assertEqual(i["quem"], "chief")
        self.assertEqual(i["ref"], {"tipo": "wf", "id": "criar-capacidade"})
        self.assertEqual(i["evidencia"], RELATORIO_C)
        self.assertIn("script", i["titulo"])

    def test_relatorio_do_wf_cai_no_despacho_quando_o_occ_nao_conhece(self):
        self.ajustar_wf(lambda d: d.update(estado="aguardando-revisao", atual="fechar"))
        self.assertIsNone(self.itens(self.coletar(), "wf-revisao")[0]["evidencia"])
        rel = self.estado / "despacho" / "261209-120214-codex" / "relatorio.md"
        rel.parent.mkdir(parents=True)
        rel.write_text("# Relatório\n", encoding="utf-8")
        self.assertEqual(self.itens(self.coletar(), "wf-revisao")[0]["evidencia"], str(rel))

    def test_wf_falhou_vai_ao_sistema_com_o_motivo(self):
        self.ajustar_wf(lambda d: d.update(estado="falhou", motivo="gate reprovado"))
        e = self.coletar()
        itens = self.itens(e, "falha")
        wf_falha = [a for a in itens if a["ref"]["tipo"] == "wf"]
        self.assertEqual(len(wf_falha), 1)
        self.assertEqual(wf_falha[0]["quem"], "sistema")
        self.assertIn("gate reprovado", wf_falha[0]["titulo"])
        self.assertEqual(wf_falha[0]["ref"], {"tipo": "wf", "id": "criar-capacidade"})
        self.assertEqual(e["workflows"][0]["motivo"], "gate reprovado")

    def test_motivo_do_wf_vem_do_passo_que_falhou(self):
        def f(d):
            d.update(estado="falhou", atual="script")
            d["steps"]["script"]["estado"] = "falhou"
        self.ajustar_wf(f)
        e = self.coletar()
        self.assertEqual(e["workflows"][0]["motivo"], "handoff não concluiu com sucesso")
        wf_falha = [a for a in self.itens(e, "falha") if a["ref"]["tipo"] == "wf"]
        self.assertIn("handoff não concluiu com sucesso", wf_falha[0]["titulo"])

    def test_wf_no_limite_vai_ao_sistema(self):
        self.ajustar_wf(lambda d: d.update(estado="limite"))
        wf_falha = [a for a in self.itens(self.coletar(), "falha") if a["ref"]["tipo"] == "wf"]
        self.assertEqual(len(wf_falha), 1)
        self.assertIn("limite", wf_falha[0]["titulo"])
        self.assertIn("motivo não registrado", wf_falha[0]["titulo"])

    def test_despacho_aguardando_coleta_vai_ao_chief(self):
        itens = self.itens(self.coletar(), "coleta")
        self.assertEqual([i["ref"]["id"] for i in itens], ["261207-201350-codex", "261206-093939-agy"])
        for i in itens:
            self.assertEqual(i["quem"], "chief")
            self.assertEqual(i["ref"]["tipo"], "handoff")
        self.assertEqual(itens[0]["evidencia"], "/home/nobelhenrique/.local/state/despacho/261207-201350-codex/relatorio.md")
        self.assertIsNone(itens[1]["evidencia"])
        self.assertEqual(instante(itens[1]["desde"]), epoch(1796828003.9852738).replace(microsecond=0))

    def test_despacho_concluido_sem_revisao_vai_ao_chief(self):
        def f(d):
            despacho = next(x for x in d["dispatches"] if x["id"] == "261209-115233-claude")
            d["attention"].append({"kind": "dispatch", "key": "k", "since": 1796827998.4, "dispatch": despacho})
        self.ajustar_occ(f)
        itens = self.itens(self.coletar(), "revisao")
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["quem"], "chief")
        self.assertEqual(itens[0]["ref"], {"tipo": "handoff", "id": "261209-115233-claude"})
        self.assertEqual(itens[0]["evidencia"], "/home/nobelhenrique/.local/state/despacho/261209-115233-claude/relatorio.md")

    def test_erros_de_ferramenta_vao_ao_sistema(self):
        i = next(a for a in self.coletar()["atencao"] if a["quem"] == "sistema")
        self.assertEqual(i["tipo"], "falha")
        self.assertEqual(i["ref"], {"tipo": "handoff", "id": "261209-115324-claude"})
        self.assertIn("Bash", i["titulo"])
        self.assertIn("Saúde da Elpis", i["titulo"])
        self.assertIsNone(i["evidencia"])

    def test_retro_pendente_vai_ao_chief(self):
        def f(d):
            for a in d["arcs"]:
                if a["id"] == "arc-261209-104407-w1":
                    a["retro_pendente"] = True
        self.ajustar_occ(f)
        itens = self.itens(self.coletar(), "retro")
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["quem"], "chief")
        self.assertEqual(itens[0]["ref"], {"tipo": "arc", "id": "arc-261209-104407-w1"})
        self.assertEqual(instante(itens[0]["desde"]), epoch(1796825709))

    def test_fonte_em_erro_vai_ao_sistema(self):
        self.occ.write_text("{ruim", encoding="utf-8")
        itens = self.itens(self.coletar(), "fonte")
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["quem"], "sistema")
        self.assertEqual(itens[0]["ref"], {"tipo": "fonte", "id": "occ"})
        self.assertIn("occ", itens[0]["titulo"])
        self.assertIsNone(itens[0]["desde"])

    def test_fonte_ausente_nao_gera_atencao(self):
        self.occ.unlink()
        self.assertEqual(self.itens(self.coletar(), "fonte"), [])

    def test_ordem_dos_grupos_e_do_mais_antigo_ao_mais_novo(self):
        self.deixar_cartao_pendente()
        self.ajustar_wf(lambda d: d.update(estado="falhou", motivo="gate reprovado"))
        self.ajustar_occ(lambda d: d.update(git={}))
        e = self.coletar()
        atencao = e["atencao"]
        quens = [a["quem"] for a in atencao]
        self.assertEqual(set(quens), {"founder", "chief", "sistema"})
        self.assertEqual(quens, sorted(quens, key=["founder", "chief", "sistema"].index))
        for grupo in ("founder", "chief", "sistema"):
            desde = [instante(a["desde"]) for a in atencao if a["quem"] == grupo and a["desde"]]
            self.assertEqual(desde, sorted(desde), grupo)
        sistema = [a["tipo"] for a in atencao if a["quem"] == "sistema"]
        self.assertEqual(sistema, ["falha", "falha"])

    def test_sem_desde_vai_para_o_fim_do_grupo(self):
        self.occ.write_text("{ruim", encoding="utf-8")
        self.ajustar_wf(lambda d: d.update(estado="falhou", motivo="x"))
        sistema = [a for a in self.coletar()["atencao"] if a["quem"] == "sistema"]
        self.assertEqual([a["tipo"] for a in sistema], ["falha", "fonte"])
        self.assertIsNone(sistema[-1]["desde"])


class FontesAusentes(Base):
    def assertEstadoValido(self, e):
        self.assertEqual(e["formato"], "elpis-cc-v1")
        self.assertEqual(len(e["fontes"]), 6)
        json.dumps(e)

    def assertOccVazio(self, e):
        self.assertEqual(e["handoffs"], [])
        self.assertEqual(e["arcs"]["abertos"], [])
        self.assertEqual(e["arcs"]["recentes"], [])
        self.assertEqual(e["pieces"], [])
        self.assertEqual(e["cotas"], [])
        self.assertIsNone(e["projeto"]["git"])
        self.assertEqual(len(e["workflows"]), 1)  # as demais fontes seguem

    def test_occ_ausente(self):
        self.occ.unlink()
        e = self.coletar()
        self.assertEstadoValido(e)
        self.assertEqual(self.fonte(e, "occ")["estado"], "ausente")
        self.assertOccVazio(e)

    def test_occ_com_json_invalido(self):
        self.occ.write_text("{ruim", encoding="utf-8")
        e = self.coletar()
        self.assertEstadoValido(e)
        f = self.fonte(e, "occ")
        self.assertEqual(f["estado"], "erro")
        self.assertIn("JSON inválido", f["detalhe"])
        self.assertOccVazio(e)

    def test_occ_com_json_de_outro_tipo(self):
        self.occ.write_text("[]", encoding="utf-8")
        e = self.coletar()
        self.assertEqual(self.fonte(e, "occ")["estado"], "erro")
        self.assertOccVazio(e)

    def test_occ_que_falha(self):
        os.environ.pop("ELPIS_CC_OCC_JSON")
        with mock.patch.object(coletor, "OCC_COMANDO", [sys.executable, "-c", "import sys; sys.exit(3)"]):
            e = self.coletar()
        self.assertEstadoValido(e)
        f = self.fonte(e, "occ")
        self.assertEqual(f["estado"], "erro")
        self.assertIn("3", f["detalhe"])
        self.assertOccVazio(e)

    def test_occ_que_estoura_o_tempo(self):
        os.environ.pop("ELPIS_CC_OCC_JSON")
        with mock.patch.object(coletor, "OCC_COMANDO", [sys.executable, "-c", "import time; time.sleep(30)"]), \
                mock.patch.object(coletor, "OCC_TIMEOUT_S", 0.5):
            e = self.coletar()
        f = self.fonte(e, "occ")
        self.assertEqual(f["estado"], "erro")
        self.assertIn("tempo esgotado", f["detalhe"])
        self.assertOccVazio(e)

    def test_occ_comando_inexistente(self):
        os.environ.pop("ELPIS_CC_OCC_JSON")
        with mock.patch.object(coletor, "OCC_COMANDO", [str(self.tmp / "nao-existe")]):
            e = self.coletar()
        self.assertEqual(self.fonte(e, "occ")["estado"], "ausente")
        self.assertOccVazio(e)

    def test_occ_executado_com_os_argumentos_do_contrato(self):
        os.environ.pop("ELPIS_CC_OCC_JSON")
        argv = self.tmp / "argv.txt"
        falso = self.tmp / "falso-occ.py"
        falso.write_text(
            "import sys\n"
            f"open({str(argv)!r}, 'w').write(' '.join(sys.argv[1:]))\n"
            f"sys.stdout.write(open({str(self.occ)!r}, encoding='utf-8').read())\n",
            encoding="utf-8",
        )
        with mock.patch.object(coletor, "OCC_COMANDO", [sys.executable, str(falso)]):
            e = self.coletar()
            self.assertEqual(argv.read_text(), f"--json --project {self.projeto}")
            self.assertEqual(self.fonte(e, "occ")["estado"], "ok")
            self.assertEqual(len(e["handoffs"]), 5)
            self.coletar(global_=True)
            self.assertEqual(argv.read_text(), "--json --global")

    def test_wf_sem_pasta_de_estado(self):
        shutil.rmtree(self.estado / "orison-wf")
        e = self.coletar()
        self.assertEstadoValido(e)
        self.assertEqual(self.fonte(e, "wf")["estado"], "ausente")
        self.assertEqual(e["workflows"], [])
        self.assertEqual(len(e["handoffs"]), 5)

    def test_wf_sem_pasta_do_projeto(self):
        shutil.rmtree(self.estado / "orison-wf" / "Elpis")
        e = self.coletar()
        self.assertEqual(self.fonte(e, "wf")["estado"], "ausente")
        self.assertEqual(e["workflows"], [])

    def test_wf_com_json_invalido(self):
        (self.wf_json.parent / "quebrado.json").write_text("{", encoding="utf-8")
        e = self.coletar()
        self.assertEstadoValido(e)
        f = self.fonte(e, "wf")
        self.assertEqual(f["estado"], "erro")
        self.assertIn("quebrado.json", f["detalhe"])
        self.assertEqual([w["id"] for w in e["workflows"]], ["criar-capacidade"])
        self.assertEqual(len(self.itens(e, "fonte")), 1)

    def test_wf_com_json_sem_id(self):
        (self.wf_json.parent / "vazio.json").write_text("{}", encoding="utf-8")
        e = self.coletar()
        self.assertEqual(self.fonte(e, "wf")["estado"], "erro")
        self.assertEqual(len(e["workflows"]), 1)

    def test_wf_estado_por_variavel(self):
        outro = self.tmp / "wf-alternativo"
        shutil.copytree(self.estado / "orison-wf", outro)
        shutil.rmtree(self.estado / "orison-wf")
        with mock.patch.dict(os.environ, {"WF_ESTADO": str(outro)}):
            e = self.coletar()
        self.assertEqual(self.fonte(e, "wf")["estado"], "ok")
        self.assertEqual(len(e["workflows"]), 1)

    def test_cartoes_sem_pasta_founder(self):
        shutil.rmtree(self.projeto / "founder")
        e = self.coletar()
        self.assertEstadoValido(e)
        self.assertEqual(self.fonte(e, "cartoes")["estado"], "ausente")
        self.assertEqual(e["cartoes"], [])
        self.assertEqual(self.itens(e, "registrar"), [])

    def test_saude_sem_pasta(self):
        shutil.rmtree(self.estado / "orison-saude")
        e = self.coletar()
        self.assertEstadoValido(e)
        self.assertEqual(self.fonte(e, "saude")["estado"], "ausente")
        s = e["saude"]
        self.assertEqual(s["estado"], "ausente")
        self.assertIsNone(s["relatorio"])
        self.assertIsNone(s["resumo"])
        self.assertIsNone(s["gerado_em"])
        self.assertEqual((s["achados"], s["por_codigo"], s["dimensoes"], s["dimensoes_puladas"], s["historico"]), ([], [], [], [], []))

    def test_tema_e_catalogo_ausentes(self):
        (self.estado / "theme" / "atual").unlink()
        os.environ["ELPIS_CC_CATALOGO"] = str(self.tmp / "nada" / "catalog.json")
        e = self.coletar()
        self.assertEstadoValido(e)
        self.assertEqual(self.fonte(e, "tema")["estado"], "ausente")
        self.assertEqual(self.fonte(e, "catalogo")["estado"], "ausente")
        self.assertEqual(e["design_systems"], [])

    def test_catalogo_com_json_invalido(self):
        self.catalogo.write_text("{", encoding="utf-8")
        e = self.coletar()
        self.assertEqual(self.fonte(e, "catalogo")["estado"], "erro")
        self.assertEqual(e["design_systems"], [])

    def test_tudo_ausente(self):
        vazio = self.tmp / "vazio"
        vazio.mkdir()
        os.environ.update(
            XDG_STATE_HOME=str(vazio),
            DOTFILES=str(vazio),
            ELPIS_CC_OCC_JSON=str(vazio / "x.json"),
            ELPIS_CC_CATALOGO=str(vazio / "y.json"),
        )
        e = coletor.coletar(vazio / "SemProjeto")
        self.assertEstadoValido(e)
        self.assertEqual({f["estado"] for f in e["fontes"]}, {"ausente"})
        self.assertEqual(e["atencao"], [])
        self.assertEqual((e["workflows"], e["handoffs"], e["pieces"], e["cotas"], e["cartoes"], e["design_systems"]), ([], [], [], [], [], []))
        self.assertEqual(e["tema_padrao"], {"ds": "orison", "acento": None, "origem": "padrao"})


class Saude(Base):
    def escrever(self, pasta, arquivo, gerado_em, achados, resumo=None):
        rel = {
            "formato": "elpis-saude-v1",
            "gerado_em": gerado_em,
            "hoje": gerado_em[:10],
            "raiz": "/x",
            "politica_sha256": "abc",
            "dimensoes": ["estrutura"],
            "dimensoes_puladas": {},
            "resumo": resumo or {"P0": 0, "P1": 0, "P2": 0},
            "achados": achados,
        }
        arq = self.estado / "orison-saude" / pasta / arquivo
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(json.dumps(rel), encoding="utf-8")
        return arq

    @staticmethod
    def achado(id_, sev, codigo, path="a.md"):
        return {"id": id_, "codigo": codigo, "dimensao": "x", "severidade": sev, "path": path, "linha": None, "detalhe": "d"}

    def test_relatorio_da_fixture(self):
        s = self.coletar()["saude"]
        self.assertEqual(s["estado"], "ok")
        self.assertTrue(s["relatorio"].endswith("2026-12-09/antes.json"))
        self.assertEqual(s["hoje"], "2026-12-09")
        self.assertEqual(s["politica_sha256"], "c5daeeba20e09dbf3dfda288bab2e5b8675950af27dbe577ea81348e06dbcaac")
        self.assertEqual(s["resumo"], {"P0": 0, "P1": 4, "P2": 3})
        self.assertEqual(s["dimensoes"], ["estrutura", "referencias", "frescor", "contexto", "memoria", "residuos"])
        self.assertEqual(s["dimensoes_puladas"], [
            "estrutura.comandos: --rapido: execução desativada",
            "estrutura.suites: --rapido: execução desativada",
        ])
        self.assertEqual(len(s["achados"]), 7)
        primeiro = s["achados"][0]
        self.assertEqual(set(primeiro), {"id", "severidade", "codigo", "dimensao", "arquivo", "linha", "detalhe"})
        self.assertEqual((primeiro["arquivo"], primeiro["linha"], primeiro["codigo"]), ("ARCHITECTURE.md", 307, "REF-QUEBRADA"))
        self.assertIsNone(s["achados"][-1]["linha"])
        self.assertEqual(s["por_codigo"], [
            {"severidade": "P1", "codigo": "FRESCOR-ESTADO-CONTRADIZ-REGISTRO", "n": 2},
            {"severidade": "P1", "codigo": "REF-QUEBRADA", "n": 2},
            {"severidade": "P2", "codigo": "EST-SCRIPT-SEM-TESTE", "n": 2},
            {"severidade": "P2", "codigo": "RES-NAO-VERSIONADO", "n": 1},
        ])

    def test_historico(self):
        h = self.coletar()["saude"]["historico"]
        self.assertEqual(len(h), 2)
        self.assertEqual([(x["P0"], x["P1"], x["P2"]) for x in h], [(0, 40, 30), (0, 36, 28)])
        self.assertEqual(instante(h[0]["gerado_em"]), datetime(2026, 12, 9, 1, 10, tzinfo=UTC))
        self.assertEqual(set(h[0]), {"gerado_em", "P0", "P1", "P2"})

    def test_historico_ignora_linha_quebrada(self):
        with open(self.estado / "orison-saude" / "historico.jsonl", "a", encoding="utf-8") as f:
            f.write("{quebrada\n")
        self.assertEqual(len(self.coletar()["saude"]["historico"]), 2)

    def test_o_mais_recente_por_gerado_em_vence_entre_pastas(self):
        # a: 23:00Z; b: 22:00-03:00 = 01:00Z do dia seguinte (mais recente, mas menor como texto)
        self.escrever("a", "depois.json", "2026-12-09T23:00:00+00:00", [])
        venceu = self.escrever("b", "antes.json", "2026-12-09T22:00:00-03:00", [])
        self.escrever("zzz", "antes.json", "2026-12-01T10:00:00-03:00", [])  # último na ordem do nome, mas velho
        s = self.coletar()["saude"]
        self.assertEqual(s["relatorio"], str(venceu))
        self.assertEqual(instante(s["gerado_em"]), datetime(2026, 12, 10, 1, 0, tzinfo=UTC))

    def test_depois_vence_antes_quando_e_mais_novo(self):
        self.escrever("2026-12-09", "depois.json", "2026-12-09T15:30:00-03:00", [])
        s = self.coletar()["saude"]
        self.assertTrue(s["relatorio"].endswith("2026-12-09/depois.json"))

    def test_achados_trazem_todos_p0_p1_e_ate_200_p2(self):
        achados = [self.achado(f"p2-{i}", "P2", "RES-X") for i in range(250)]
        achados += [self.achado(f"p1-{i}", "P1", "REF-Y") for i in range(5)]
        achados += [self.achado(f"p0-{i}", "P0", "EST-Z") for i in range(3)]
        self.escrever("2026-12-11", "depois.json", "2026-12-11T10:00:00-03:00", achados, {"P0": 3, "P1": 5, "P2": 250})
        s = self.coletar()["saude"]
        sev = [a["severidade"] for a in s["achados"]]
        self.assertEqual((sev.count("P0"), sev.count("P1"), sev.count("P2")), (3, 5, 200))
        self.assertEqual(len(s["achados"]), 208)
        self.assertEqual(sev, sorted(sev))
        self.assertEqual([a["id"] for a in s["achados"] if a["severidade"] == "P2"], [f"p2-{i}" for i in range(200)])
        self.assertEqual(s["resumo"], {"P0": 3, "P1": 5, "P2": 250})
        self.assertEqual(s["por_codigo"], [
            {"severidade": "P0", "codigo": "EST-Z", "n": 3},
            {"severidade": "P1", "codigo": "REF-Y", "n": 5},
            {"severidade": "P2", "codigo": "RES-X", "n": 250},
        ])

    def test_resumo_calculado_quando_o_relatorio_nao_traz(self):
        arq = self.escrever("2026-12-12", "depois.json", "2026-12-12T10:00:00-03:00", [self.achado("a", "P1", "X"), self.achado("b", "P2", "Y")])
        self.ajustar_json(arq, lambda d: d.pop("resumo"))
        self.assertEqual(self.coletar()["saude"]["resumo"], {"P0": 0, "P1": 1, "P2": 1})

    def test_sem_pasta_do_relatorio_so_o_historico(self):
        shutil.rmtree(self.estado / "orison-saude" / "2026-12-09")
        e = self.coletar()
        self.assertEqual(e["saude"]["estado"], "ausente")
        self.assertEqual(self.fonte(e, "saude")["estado"], "ausente")
        self.assertEqual(len(e["saude"]["historico"]), 2)

    def test_relatorio_ilegivel(self):
        (self.estado / "orison-saude" / "2026-12-09" / "antes.json").write_text("{", encoding="utf-8")
        e = self.coletar()
        self.assertEqual(e["saude"]["estado"], "erro")
        self.assertEqual(self.fonte(e, "saude")["estado"], "erro")

    def test_relatorio_ilegivel_nao_derruba_um_valido(self):
        self.escrever("b", "depois.json", "2026-12-20T10:00:00-03:00", [])
        (self.estado / "orison-saude" / "2026-12-09" / "antes.json").write_text("{", encoding="utf-8")
        e = self.coletar()
        self.assertEqual(e["saude"]["estado"], "ok")
        self.assertIn("ignorado", self.fonte(e, "saude")["detalhe"])

    def test_pasta_de_saude_por_variavel(self):
        outra = self.tmp / "saude-alternativa"
        shutil.copytree(self.estado / "orison-saude", outra)
        shutil.rmtree(self.estado / "orison-saude")
        with mock.patch.dict(os.environ, {"ELPIS_CC_SAUDE": str(outra)}):
            self.assertEqual(self.coletar()["saude"]["estado"], "ok")


@unittest.skipUnless(coletor.tomllib, "tomllib exige Python 3.11+")
class Tema(Base):
    def test_cursor_blue(self):
        self.assertEqual(self.coletar()["tema_padrao"], {"ds": "cursor", "acento": "blue", "origem": "ambiente"})

    def test_cursor_com_outro_acento(self):
        (self.estado / "theme" / "atual").write_text("cursor-orange\n", encoding="utf-8")
        self.assertEqual(self.coletar()["tema_padrao"], {"ds": "cursor", "acento": "orange", "origem": "ambiente"})

    def test_palantir_vira_orison(self):
        (self.estado / "theme" / "atual").write_text("palantir\n", encoding="utf-8")
        self.assertEqual(self.coletar()["tema_padrao"], {"ds": "orison", "acento": None, "origem": "ambiente"})

    def test_estado_ausente_vira_orison_padrao(self):
        (self.estado / "theme" / "atual").unlink()
        e = self.coletar()
        self.assertEqual(e["tema_padrao"], {"ds": "orison", "acento": None, "origem": "padrao"})
        self.assertEqual(self.fonte(e, "tema")["estado"], "ausente")

    def test_tema_desconhecido_cai_no_padrao_e_avisa(self):
        (self.estado / "theme" / "atual").write_text("inventado\n", encoding="utf-8")
        e = self.coletar()
        self.assertEqual(e["tema_padrao"], {"ds": "orison", "acento": None, "origem": "padrao"})
        self.assertEqual(self.fonte(e, "tema")["estado"], "erro")

    def test_temas_toml_ausente(self):
        (self.dotfiles / "theme" / "temas.toml").unlink()
        e = self.coletar()
        self.assertEqual(e["tema_padrao"]["origem"], "padrao")
        self.assertEqual(self.fonte(e, "tema")["estado"], "ausente")


class ServidorBase(Base):
    def setUp(self):
        super().setUp()
        self.web = self.tmp / "web"
        self.web.mkdir()
        (self.web / "index.html").write_text("<!doctype html><title>cc</title>\n", encoding="utf-8")
        (self.web / "app.js").write_text("console.log(1)\n", encoding="utf-8")
        (self.web / "estilo.css").write_text("body{margin:0}\n", encoding="utf-8")
        (self.web / "notas.txt").write_text("não é servido\n", encoding="utf-8")
        self.fora_css = self.tmp / "fora.css"
        self.fora_css.write_text("x{}\n", encoding="utf-8")
        self.fora_txt = self.tmp / "fora.txt"
        self.fora_txt.write_text("segredo\n", encoding="utf-8")
        cat = self.catalogo.parent
        (cat / "sistemas" / "orison" / "src" / "tokens").mkdir(parents=True)
        (cat / "sistemas" / "orison" / "src" / "tokens" / "tokens.css").write_text(":root{--x:1}\n", encoding="utf-8")
        (cat / "sistemas" / "orison" / "src" / "tokens" / "dados.exe").write_text("x", encoding="utf-8")
        (cat / "segredo.css").write_text("segredo{}\n", encoding="utf-8")
        self.srv = self.subir(self.projeto)
        self.porta = self.srv.porta

    def subir(self, projeto, **kw):
        srv = servidor.criar_servidor(0, projeto, web=self.web, **kw)
        thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        thread.start()

        def parar():
            srv.shutdown()
            srv.server_close()
            thread.join(5)

        self.addCleanup(parar)
        return srv

    def req(self, metodo, caminho, host=None, porta=None, corpo=None, sem_host=False):
        porta = porta or self.porta
        c = http.client.HTTPConnection("127.0.0.1", porta, timeout=10)
        try:
            c.putrequest(metodo, caminho, skip_host=True)
            if not sem_host:
                c.putheader("Host", host or f"127.0.0.1:{porta}")
            if corpo is not None or metodo in ("POST", "PUT", "PATCH"):
                c.putheader("Content-Length", str(len(corpo or b"")))
            c.endheaders(corpo)
            r = c.getresponse()
            return r, r.read()
        finally:
            c.close()

    def get(self, caminho, **kw):
        return self.req("GET", caminho, **kw)

    def arquivo(self, caminho, **kw):
        return self.get("/api/arquivo?caminho=" + quote(str(caminho), safe=""), **kw)


class RotasDoServidor(ServidorBase):
    def test_raiz_serve_o_index(self):
        r, corpo = self.get("/")
        self.assertEqual(r.status, 200)
        self.assertTrue(r.getheader("Content-Type").startswith("text/html"))
        self.assertIn(b"<title>cc</title>", corpo)
        r2, corpo2 = self.get("/index.html")
        self.assertEqual((r2.status, corpo2), (200, corpo))

    def test_arquivos_da_pasta_web(self):
        r, corpo = self.get("/app.js")
        self.assertEqual(r.status, 200)
        self.assertTrue(r.getheader("Content-Type").startswith("text/javascript"))
        self.assertEqual(corpo, b"console.log(1)\n")
        r, _ = self.get("/estilo.css")
        self.assertTrue(r.getheader("Content-Type").startswith("text/css"))

    def test_tipo_fora_da_lista_da_404(self):
        self.assertEqual(self.get("/notas.txt")[0].status, 404)

    def test_head_nao_leva_corpo(self):
        r, corpo = self.req("HEAD", "/")
        self.assertEqual(r.status, 200)
        self.assertEqual(corpo, b"")
        self.assertGreater(int(r.getheader("Content-Length")), 0)

    def test_api_estado(self):
        r, corpo = self.get("/api/estado")
        self.assertEqual(r.status, 200)
        self.assertTrue(r.getheader("Content-Type").startswith("application/json"))
        self.assertEqual(r.getheader("Cache-Control"), "no-store")
        self.assertEqual(r.getheader("Content-Security-Policy"), CSP)
        estado = json.loads(corpo)
        self.assertEqual(estado["formato"], "elpis-cc-v1")
        self.assertEqual(estado["projeto"]["nome"], "Elpis")
        self.assertEqual(estado["intervalo_s"], 5)
        self.assertEqual(len(estado["handoffs"]), 5)

    def test_cabecalhos_de_seguranca_em_toda_resposta(self):
        self.arquivo(self.fora_txt)
        caminhos = ["/", "/nada", "/api/estado", "/api/arquivo?caminho=x", "/ds/orison/tokens/tokens.css", "/../fora.css"]
        respostas = [self.get(c)[0] for c in caminhos]
        respostas.append(self.get("/", host="evil.example")[0])
        respostas.append(self.req("POST", "/")[0])
        for r in respostas:
            self.assertEqual(r.getheader("X-Content-Type-Options"), "nosniff")
            self.assertEqual(r.getheader("Referrer-Policy"), "no-referrer")
            self.assertEqual(r.getheader("Content-Security-Policy"), CSP)
            self.assertIsNone(r.getheader("Access-Control-Allow-Origin"))

    def test_estado_em_cache_por_dois_segundos(self):
        with mock.patch.object(servidor, "CACHE_S", 3600):
            self.assertIs(self.srv.estado(), self.srv.estado())
        with mock.patch.object(servidor, "CACHE_S", -1):
            self.assertIsNot(self.srv.estado(), self.srv.estado())

    def test_ds_serve_o_css_do_catalogo(self):
        r, corpo = self.get("/ds/orison/tokens/tokens.css")
        self.assertEqual(r.status, 200)
        self.assertTrue(r.getheader("Content-Type").startswith("text/css"))
        self.assertEqual(corpo, b":root{--x:1}\n")

    def test_ds_recusa_o_que_nao_e_do_catalogo(self):
        for caminho in (
            "/ds/inexistente/tokens/tokens.css",  # id fora do catálogo
            "/ds/cursor/tokens/tokens.css",  # no catálogo, sem arquivo
            "/ds/orison/tokens/dados.exe",  # tipo fora da lista
            "/ds/orison/tokens/",  # pasta
            "/ds/orison",
            "/ds/",
            "/ds",
        ):
            self.assertEqual(self.get(caminho)[0].status, 404, caminho)

    def test_travessia_em_ds_e_na_raiz_da_404(self):
        self.assertTrue((self.catalogo.parent / "segredo.css").exists())
        self.assertTrue(self.fora_css.exists())
        for caminho in (
            "/ds/orison/../../../segredo.css",
            "/ds/orison/%2e%2e/%2e%2e/%2e%2e/segredo.css",
            "/ds/orison/..%2f..%2f..%2fsegredo.css",
            "/ds/orison/tokens/../../../../segredo.css",
            "/ds/../segredo.css",
            "/ds/orison//etc/passwd",
            "/../fora.css",
            "/%2e%2e/fora.css",
            "/..%2ffora.css",
            "/./fora.css",
            "//fora.css",
            "/etc/passwd",
            "/..\\fora.css",
        ):
            r, corpo = self.get(caminho)
            self.assertEqual(r.status, 404, caminho)
            self.assertNotIn(b"segredo", corpo, caminho)

    def test_link_simbolico_que_sai_da_pasta_da_404(self):
        try:
            os.symlink(self.fora_css, self.web / "link.css")
            os.symlink(self.fora_css, self.catalogo.parent / "sistemas" / "orison" / "src" / "link.css")
        except OSError:
            self.skipTest("sem suporte a link simbólico")
        self.assertEqual(self.get("/link.css")[0].status, 404)
        self.assertEqual(self.get("/ds/orison/link.css")[0].status, 404)

    def test_rota_desconhecida_da_404(self):
        for caminho in ("/nada", "/api/outro", "/api/estado/extra", "/api/", "/app.js/x"):
            self.assertEqual(self.get(caminho)[0].status, 404, caminho)

    def test_host_de_fora_da_403(self):
        for caminho in ("/", "/api/estado", "/api/arquivo?caminho=" + quote(str(self.fora_txt), safe="")):
            self.assertEqual(self.get(caminho, host="evil.example")[0].status, 403, caminho)
        self.assertEqual(self.get("/", host=f"evil.example:{self.porta}")[0].status, 403)
        self.assertEqual(self.get("/", host="127.0.0.1")[0].status, 403)  # sem a porta
        self.assertEqual(self.get("/", sem_host=True)[0].status, 403)

    def test_host_local_e_aceito(self):
        self.assertEqual(self.get("/", host=f"localhost:{self.porta}")[0].status, 200)
        self.assertEqual(self.get("/api/estado", host=f"127.0.0.1:{self.porta}")[0].status, 200)

    def test_so_get_e_head(self):
        for metodo in ("POST", "PUT", "DELETE", "PATCH", "OPTIONS"):
            r, _ = self.req(metodo, "/")
            self.assertEqual(r.status, 405, metodo)
            self.assertEqual(r.getheader("Allow"), "GET, HEAD")
        self.assertEqual(self.req("POST", "/api/estado")[0].status, 405)
        self.assertEqual(self.req("POST", "/", host="evil.example")[0].status, 403)


class ApiArquivo(ServidorBase):
    def setUp(self):
        super().setUp()
        self.despacho = self.estado / "despacho" / "261209-x"
        self.despacho.mkdir(parents=True)
        self.relatorio = self.despacho / "relatorio.md"
        self.relatorio.write_text("# Relatório\nação concluída\n", encoding="utf-8")

    def test_dentro_da_raiz_permitida(self):
        r, corpo = self.arquivo(self.relatorio)
        self.assertEqual(r.status, 200)
        self.assertEqual(r.getheader("Content-Type"), "text/plain; charset=utf-8")
        self.assertEqual(r.getheader("Cache-Control"), "no-store")
        self.assertEqual(corpo.decode("utf-8"), "# Relatório\nação concluída\n")

    def test_todas_as_raizes_do_contrato(self):
        wf_json = self.wf_json
        saude = self.estado / "orison-saude" / "historico.jsonl"
        arc = self.estado / "orison-arc" / "arcs.jsonl"
        arc.parent.mkdir()
        arc.write_text("{}\n", encoding="utf-8")
        for arq in (wf_json, saude, arc, self.cartao):
            self.assertEqual(self.arquivo(arq)[0].status, 200, str(arq))

    def test_html_sai_como_texto_puro(self):
        html = self.despacho / "pagina.html"
        html.write_text("<script>alert(1)</script>", encoding="utf-8")
        r, corpo = self.arquivo(html)
        self.assertEqual(r.status, 200)
        self.assertEqual(r.getheader("Content-Type"), "text/plain; charset=utf-8")
        self.assertEqual(corpo, b"<script>alert(1)</script>")

    def test_fora_da_raiz_da_403(self):
        self.assertEqual(self.arquivo(self.fora_txt)[0].status, 403)
        self.assertEqual(self.arquivo("/etc/passwd")[0].status, 403)
        self.assertEqual(self.arquivo(self.tmp / "nao-existe.txt")[0].status, 403)  # nem revela se existe

    def test_subida_de_pasta_por_ponto_ponto_da_403(self):
        caminho = f"{self.despacho}/../../../fora.txt"
        r, corpo = self.arquivo(caminho)
        self.assertEqual(r.status, 403)
        self.assertNotIn(b"segredo", corpo)

    def test_link_simbolico_que_sai_da_raiz_da_403(self):
        link = self.despacho / "link.txt"
        try:
            os.symlink(self.fora_txt, link)
        except OSError:
            self.skipTest("sem suporte a link simbólico")
        r, corpo = self.arquivo(link)
        self.assertEqual(r.status, 403)
        self.assertNotIn(b"segredo", corpo)

    def test_link_simbolico_que_fica_na_raiz_funciona(self):
        link = self.despacho / "interno.md"
        try:
            os.symlink(self.relatorio, link)
        except OSError:
            self.skipTest("sem suporte a link simbólico")
        self.assertEqual(self.arquivo(link)[0].status, 200)

    def test_dentro_da_raiz_mas_inexistente_ou_pasta_da_404(self):
        self.assertEqual(self.arquivo(self.despacho / "nada.md")[0].status, 404)
        self.assertEqual(self.arquivo(self.despacho)[0].status, 404)

    def test_pedido_mal_formado_da_404(self):
        self.assertEqual(self.get("/api/arquivo")[0].status, 404)
        self.assertEqual(self.get("/api/arquivo?caminho=")[0].status, 404)
        self.assertEqual(self.get("/api/arquivo?caminho=relatorio.md")[0].status, 404)
        self.assertEqual(self.get("/api/arquivo?caminho=%00")[0].status, 404)

    def test_arquivo_acima_de_512_kib_e_recusado(self):
        grande = self.despacho / "grande.txt"
        grande.write_bytes(b"a" * (512 * 1024 + 1))
        self.assertEqual(self.arquivo(grande)[0].status, 403)
        limite = self.despacho / "limite.txt"
        limite.write_bytes(b"a" * (512 * 1024))
        r, corpo = self.arquivo(limite)
        self.assertEqual((r.status, len(corpo)), (200, 512 * 1024))

    def test_so_get_e_head_tambem_aqui(self):
        self.assertEqual(self.req("POST", "/api/arquivo?caminho=" + quote(str(self.relatorio), safe=""))[0].status, 405)

    def test_global_serve_o_founder_dos_projetos_conhecidos(self):
        outro = self.tmp / "Outro"
        (outro / "founder").mkdir(parents=True)
        cartao = outro / "founder" / "c.md"
        cartao.write_text("# Decidir: Algo\n\nPrazo: 2026-12-20. Sem resposta: nada.\n\nResposta:\n", encoding="utf-8")
        self.ajustar_occ(lambda d: d.update(projects=[str(self.projeto), str(outro)]))
        self.assertEqual(self.arquivo(cartao)[0].status, 403)  # projeto único: só o founder dele
        srv = self.subir(self.projeto, global_=True)
        r, corpo = self.arquivo(cartao, porta=srv.porta)
        self.assertEqual(r.status, 200)
        self.assertIn(b"Decidir: Algo", corpo)
        self.assertEqual(self.arquivo(self.fora_txt, porta=srv.porta)[0].status, 403)


class CriacaoDoServidor(ServidorBase):
    def test_pasta_web_padrao_e_variavel(self):
        padrao = servidor.criar_servidor(0, self.projeto)
        self.addCleanup(padrao.server_close)
        self.assertEqual(padrao.web, RAIZ / "cc" / "web")
        alternativa = self.tmp / "web-alternativa"
        with mock.patch.dict(os.environ, {"ELPIS_CC_WEB": str(alternativa)}):
            por_env = servidor.criar_servidor(0, self.projeto)
            self.addCleanup(por_env.server_close)
            explicito = servidor.criar_servidor(0, self.projeto, web=self.web)
            self.addCleanup(explicito.server_close)
        self.assertEqual(por_env.web, alternativa)
        self.assertEqual(explicito.web, self.web)

    def test_liga_so_em_127_0_0_1(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")
        self.assertEqual(self.srv.url, f"http://127.0.0.1:{self.porta}/")

    def test_intervalo_vai_para_o_estado(self):
        srv = self.subir(self.projeto, intervalo=9)
        r, corpo = self.get("/api/estado", porta=srv.porta)
        self.assertEqual(json.loads(corpo)["intervalo_s"], 9)


class PortaOcupada(ServidorBase):
    def main(self, *args):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            codigo = servidor.main(["--projeto", str(self.projeto), *args])
        return codigo, saida.getvalue(), erro.getvalue()

    def test_ocupada_por_outro_elpis_cc_sai_com_zero(self):
        codigo, saida, erro = self.main("--porta", str(self.porta), "--sem-abrir")
        self.assertEqual(codigo, 0)
        self.assertEqual(erro, "")

    def test_ocupada_por_outro_elpis_cc_abre_o_navegador_nele(self):
        with mock.patch.object(servidor.webbrowser, "open") as abrir:
            codigo, _, _ = self.main("--porta", str(self.porta))
        self.assertEqual(codigo, 0)
        abrir.assert_called_once_with(f"http://127.0.0.1:{self.porta}/")

    def test_ocupada_por_outra_coisa_da_erro_claro(self):
        class Outro(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                corpo = b'{"formato": "outra-coisa"}'
                self.send_response(200)
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)

            def log_message(self, *a):
                pass

        outro = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Outro)
        thread = threading.Thread(target=outro.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        thread.start()
        self.addCleanup(lambda: (outro.shutdown(), outro.server_close(), thread.join(5)))
        with mock.patch.object(servidor.webbrowser, "open") as abrir:
            codigo, saida, erro = self.main("--porta", str(outro.server_address[1]), "--sem-abrir")
        self.assertEqual(codigo, 1)
        self.assertIn("ocupada", erro)
        abrir.assert_not_called()

    def test_projeto_inexistente(self):
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            codigo = servidor.main(["--projeto", str(self.tmp / "nada"), "--porta", "0", "--sem-abrir"])
        self.assertEqual(codigo, 1)
        self.assertIn("projeto não encontrado", erro.getvalue())

    def test_argumentos_invalidos(self):
        for args in (["--porta", "70000"], ["--intervalo", "0"], ["--porta", "abc"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ctx:
                servidor.main(args)
            self.assertEqual(ctx.exception.code, 2, args)


class Lancador(Base):
    def rodar(self, env_extra, *args):
        env = dict(os.environ)
        env.update(env_extra)
        return subprocess.run(
            [sys.executable, "-B", str(LANCADOR), "--cc", *args],
            capture_output=True, text=True, timeout=60, env=env, stdin=subprocess.DEVNULL,
        )

    def test_ajuda_do_servidor_local(self):
        r = self.rodar({"ELPIS_CC_DIR": str(RAIZ / "cc")}, "--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        for opcao in ("--projeto", "--global", "--porta", "--sem-abrir", "--intervalo"):
            self.assertIn(opcao, r.stdout)

    def test_codigo_local_independe_de_dotfiles(self):
        env = dict(os.environ)
        env.pop("ELPIS_CC_DIR", None)
        env["DOTFILES"] = str(self.dotfiles)
        r = subprocess.run(
            [sys.executable, "-B", str(LANCADOR), "--cc", "--help"],
            capture_output=True, text=True, timeout=60, env=env, stdin=subprocess.DEVNULL,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--sem-abrir", r.stdout)

    def test_codigo_local_independe_de_elpis_cc_dir(self):
        r = self.rodar({"ELPIS_CC_DIR": str(self.tmp / "nada")}, "--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--projeto", r.stdout)


if __name__ == "__main__":
    unittest.main()
