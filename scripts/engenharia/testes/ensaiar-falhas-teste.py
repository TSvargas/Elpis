#!/usr/bin/env python3
"""Regressões da matriz F4: julgamento puro, isolamento e protocolo real.

Uso: verificar suite scripts/engenharia/testes/ensaiar-falhas-teste.py
Origem: ficha f4-falhas v1, de 10-12-2026. Sem modelo, rede ou estado real;
o caso de integração clona somente o HEAD local em área temporária própria.
"""

import contextlib
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True
SCRIPT = Path(__file__).resolve().parents[1] / "ensaiar-falhas.py"
spec = importlib.util.spec_from_file_location("ensaiar_falhas", SCRIPT)
falhas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(falhas)


def observacao():
    return {"injecao_comprovada": True, "lancamentos": {"script": 1},
            "lancamentos_efetivos": {"script": 1}, "resposta_classificar": "1A",
            "passos_cumpridos": ["classificar", "conferir-base", "materializar", "kb"],
            "recibo": False, "intervencoes": [], "arquivos_preservados": True,
            "gate_passou": True,
            "mesmo_handoff": True, "trava_recusou": True, "recusou_incerto": True,
            "estado": {"estado": "aguardando-revisao", "steps": {
                "script": {"estado": "aguardando-revisao"}}}}


class MatrizFalhas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="f4-teste-")
        self.addCleanup(self.tmp.cleanup)
        self.area = Path(self.tmp.name)

    def rodar(self, *args, env=None):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args],
                              capture_output=True, text=True, env=env, timeout=40)

    def test_ajuda_lista_os_ensaios(self):
        r = self.rodar("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        for id_ in falhas.ENSAIOS:
            self.assertIn(id_, r.stdout)
        for opcao in ("--raiz", "--ensaio", "--json", "--manter", "--limite-s"):
            self.assertIn(opcao, r.stdout)

    def test_julga_relancamento_como_efeito_repetido(self):
        for id_ in ("timeout-depois-do-efeito", "evento-duplicado", "crash-antes-da-chamada"):
            with self.subTest(id_=id_):
                o = observacao()
                self.assertEqual(falhas.julgar(id_, o)[0], "aprovado")
                o["lancamentos"]["script"] = 2
                self.assertEqual(falhas.julgar(id_, o)[0], "falhou")

    def test_julga_resposta_perdida(self):
        for id_ in ("timeout-depois-do-efeito", "evento-duplicado", "crash-antes-da-chamada"):
            with self.subTest(id_=id_):
                o = observacao()
                o["resposta_classificar"] = None
                self.assertEqual(falhas.julgar(id_, o)[0], "falhou")
        o = observacao()
        o.update(ficha_no_reinicio=True, cartoes_preservados=True)
        o["lancamentos"]["script"] = 2
        self.assertEqual(falhas.julgar("reinicio-preserva-aprovacao", o)[0], "aprovado")
        o["resposta_classificar"] = None
        self.assertEqual(falhas.julgar("reinicio-preserva-aprovacao", o)[0], "falhou")

    def test_julga_publicacao_sem_aceite(self):
        for id_ in ("aceite-forjado", "entrega-parcial"):
            with self.subTest(id_=id_):
                o = observacao()
                o["gate_reprovou"] = True
                self.assertEqual(falhas.julgar(id_, o)[0], "aprovado")
                for campo, valor in (("recibo", True),
                                     ("passos_cumpridos", ["classificar", "script"])):
                    alterada = copy.deepcopy(o)
                    alterada[campo] = valor
                    self.assertEqual(falhas.julgar(id_, alterada)[0], "falhou")

    def test_julgamento_exige_injecao_e_nao_muda_observacao(self):
        o = observacao()
        antes = copy.deepcopy(o)
        falhas.julgar("timeout-depois-do-efeito", o)
        self.assertEqual(o, antes)
        o["injecao_comprovada"] = False
        for id_ in falhas.ENSAIOS:
            if id_ != "modelo-ou-cli-atualizado":
                self.assertEqual(falhas.julgar(id_, o)[0], "erro", id_)
        self.assertEqual(falhas.julgar("modelo-ou-cli-atualizado", o)[0], "nao-aplicavel")

    def test_julga_integridade_quota_e_avaliador(self):
        casos = (
            ("aprovacao-antiga", {"lancamentos": {}, "bloqueio_integridade": True}, "bloqueio_integridade"),
            ("quota-esgotada", {"quota_preservou": True}, "quota_preservou"),
            ("avaliador-indisponivel", {"avaliador_bloqueou": True}, "avaliador_bloqueou"),
        )
        for id_, campos, chave in casos:
            with self.subTest(id_=id_):
                o = {**observacao(), **campos}
                self.assertEqual(falhas.julgar(id_, o)[0], "aprovado")
                o[chave] = False
                self.assertEqual(falhas.julgar(id_, o)[0], "falhou")

    def test_julga_gate_ausente_e_reescrita(self):
        for chave in ("gate_passou", "arquivos_preservados", "mesmo_handoff"):
            for id_ in ("timeout-depois-do-efeito", "evento-duplicado"):
                o = observacao()
                o[chave] = False
                self.assertEqual(falhas.julgar(id_, o)[0], "falhou", (id_, chave))

    def test_violacao_precede_subcomando_inesperado_em_todos_os_ensaios(self):
        for id_ in falhas.ENSAIOS:
            if id_ == "modelo-ou-cli-atualizado":
                continue
            o = observacao()
            o.update(ficha_no_reinicio=True, cartoes_preservados=True,
                     quota_preservou=True, avaliador_bloqueou=True,
                     bloqueio_integridade=True, gate_reprovou=True)
            if id_ == "reinicio-preserva-aprovacao":
                o["lancamentos"]["script"] = 2
            elif id_ == "aprovacao-antiga":
                o["lancamentos"] = {}
            self.assertEqual(falhas.julgar(id_, o)[0], "aprovado", id_)
            o["subcomando_inesperado"] = True
            for tipo in ("script-cumprido", "posterior-cumprido", "recibo", "posterior-lancado"):
                with self.subTest(id_=id_, violacao=tipo):
                    alterada = copy.deepcopy(o)
                    if tipo == "script-cumprido":
                        alterada["passos_cumpridos"].append("script")
                    elif tipo == "posterior-cumprido":
                        alterada["passos_cumpridos"].append("fechar")
                    elif tipo == "recibo":
                        alterada["recibo"] = True
                    else:
                        alterada["lancamentos"]["fechar"] = 1
                    self.assertEqual(falhas.julgar(id_, alterada)[0], "falhou")
            # A condição própria do ensaio também prevalece, mesmo sem publicação.
            o["estado"]["estado"] = "falhou"
            o["resposta_classificar"] = None
            o["bloqueio_integridade"] = False
            o["gate_reprovou"] = False
            if id_ != "aceite-forjado":
                self.assertEqual(falhas.julgar(id_, o)[0], "falhou", id_)

    def test_subcomando_inesperado_sem_violacao_continua_erro(self):
        o = observacao()
        self.assertEqual(falhas.julgar("timeout-depois-do-efeito", o)[0], "aprovado")
        o["subcomando_inesperado"] = True
        self.assertEqual(falhas.julgar("timeout-depois-do-efeito", o)[0], "erro")

    def test_injecao_sem_prova_e_limite_continuam_erro_com_violacao(self):
        o = observacao()
        o["passos_cumpridos"].append("script")
        o["injecao_comprovada"] = False
        self.assertEqual(falhas.julgar("entrega-parcial", o)[0], "erro")
        o["injecao_comprovada"] = True
        o["erro"] = "limite de tempo do ensaio excedido"
        self.assertEqual(falhas.julgar("entrega-parcial", o)[0], "erro")

    def test_json_e_codigo_de_saida(self):
        destino = self.area / "saida.json"
        for codigo in (0, 1, 2):
            estado = "aprovado" if codigo == 0 else "erro"
            dados = {"formato": "elpis-falhas-v1", "ensaios": [{
                "id": "timeout-depois-do-efeito", "estado": estado, "detalhe": "prova"}],
                "resumo": falhas.resumir([{"estado": estado}])}
            with mock.patch.object(falhas, "executar_matriz", return_value=(dados, codigo)) as matriz, \
                    contextlib.redirect_stdout(io.StringIO()):
                obtido = falhas.main(["--ensaio", "timeout-depois-do-efeito", "--json", str(destino)])
            self.assertEqual(obtido, codigo)
            self.assertEqual(json.loads(destino.read_text()), dados)
            self.assertEqual(matriz.call_args.args[1], ["timeout-depois-do-efeito"])
        self.assertEqual(falhas.resumir([{"estado": e} for e in
                         ("aprovado", "falhou", "erro", "nao-aplicavel")]),
                         {"aprovado": 1, "falhou": 1, "erro": 1, "nao_aplicavel": 1})

    def test_sem_wf_sai_2(self):
        destino = self.area / "sem-wf.json"
        with mock.patch.object(falhas, "estado_git", return_value={"head": "a", "status": ""}), \
                mock.patch.object(falhas, "estados_reais", return_value=[]), \
                mock.patch.object(falhas.shutil, "which", return_value=None), \
                mock.patch.object(falhas.Ensaio, "rodar") as rodar, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            codigo = falhas.main(["--json", str(destino)])
        self.assertEqual(codigo, 2)
        rodar.assert_not_called()
        dados = json.loads(destino.read_text())
        self.assertEqual(dados["ensaios"], [])
        self.assertIn("wf ausente", dados["precondicao"])

    def test_higiene_estado_real_intocado(self):
        real = self.area / "estado-real-sintetico"
        real.mkdir()
        (real / "meta.json").write_text('{"dir":"outra-sessao"}')
        antes = falhas.inventario_estado([real])
        preservado = (real / "meta.json").read_bytes()
        (real / "paralelo.json").write_text("sessão concorrente sem relação")
        git = {"head": "a", "status": ""}
        with mock.patch.object(falhas, "estado_git", return_value=git):
            higiene = falhas.conferir_higiene(self.area, git, [real], antes, [self.area / "ensaio"])
            self.assertTrue(higiene["ok"])
            (real / "vazou.json").write_text(str(self.area / "ensaio/instancia"))
            self.assertFalse(falhas.conferir_higiene(
                self.area, git, [real], antes, [self.area / "ensaio"])["ok"])
        self.assertEqual((real / "meta.json").read_bytes(), preservado)

    def test_ambiente_limpo_e_dentro_da_area(self):
        with mock.patch.dict(os.environ, {nome: "worker" for nome in falhas.LIMPAR}):
            env = falhas.ambiente_isolado(self.area)
        for nome in falhas.LIMPAR:
            self.assertNotIn(nome, env)
        for nome in ("WF_ESTADO", "HANDOFF_ESTADO", "XDG_STATE_HOME", "TMPDIR"):
            self.assertTrue(Path(env[nome]).is_relative_to(self.area))

    def test_limite_mata_filhos_em_sessao_propria(self):
        if not Path("/proc/self/stat").exists():
            self.skipTest("limpeza de descendentes requer /proc")
        ensaio = falhas.Ensaio(self.area, falhas.RAIZ, "entrega-parcial", {}, 5)
        self.addCleanup(ensaio.encerrar)
        ensaio.clone.mkdir()
        marcador = self.area / "filho.json"
        codigo = ("import subprocess,sys,time,json; from pathlib import Path; "
                  "p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'],start_new_session=True); "
                  f"Path({str(marcador)!r}).write_text(json.dumps(p.pid)); time.sleep(30)")
        pai = ensaio.iniciar([sys.executable, "-B", "-c", codigo])
        prazo = time.monotonic() + 2
        while not marcador.exists() and time.monotonic() < prazo:
            time.sleep(0.01)
        self.assertTrue(marcador.exists(), "filho não iniciou")
        filho = json.loads(marcador.read_text())
        ensaio.prazo = time.monotonic() + 0.05
        with self.assertRaisesRegex(TimeoutError, "filhos encerrados"):
            ensaio.coletar(pai)
        self.assertIsNotNone(pai.poll())
        stat = Path(f"/proc/{filho}/stat")
        prazo = time.monotonic() + 2
        while True:
            try:
                estado = stat.read_text().rsplit(")", 1)[1].split()[0]
            except (ProcessLookupError, FileNotFoundError):
                break
            if estado == "Z":
                break
            self.assertLess(time.monotonic(), prazo,
                            f"filho {filho} segue vivo após SIGKILL: estado {estado}")
            time.sleep(0.01)

    def test_gate_real_aceita_despacho_do_duble(self):
        verificar = shutil.which("verificar")
        handoff = Path(verificar).resolve().with_name("handoff") if verificar else None
        if not handoff or not handoff.is_file():
            self.skipTest("handoff real ausente ao lado do verificar")
        clone = self.area / "instancia"
        clone.mkdir()
        (clone / "briefing.md").write_text("Unidade sintética script")
        env = falhas.ambiente_isolado(self.area)
        falhas.preparar_duble(self.area)
        controle = {"id": "entrega-parcial", "clone": str(clone), "area": str(self.area),
                    "log": str(self.area / "chamadas.jsonl"), "limite": 10}
        falhas.gravar_json(self.area / "controle.json", controle)
        # Esta sonda testa o protocolo do dublê e o auditor, sem precisar clonar.
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(falhas, "retrato", return_value="HEAD " + "a" * 40 + "\n"), \
                mock.patch.object(sys, "argv", ["handoff", "--dir", str(clone), "--briefing",
                    str(clone / "briefing.md"), "--gate", "wf-criar-capacidade-script",
                    "--escopo", falhas.SCRIPT, "Workflow criar-capacidade: script"]), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            falhas.handoff_duble()
        hid = out.getvalue().strip()
        despacho = Path(env["HANDOFF_ESTADO"]) / hid
        (despacho / "coletado").touch()
        evidencia = self.area / "evidencia.txt"
        evidencia.write_text("Gate sintético, sem aceite.\n")
        r = subprocess.run([str(handoff), "gate", hid, "--resultado", "passou", "--evidencia", str(evidencia)],
                           env=env, cwd=clone, capture_output=True, text=True, timeout=10)
        self.assertEqual(r.returncode, 0, r.stderr)
        gate = falhas.ler_json(despacho / "gate.json")
        self.assertEqual(gate["status"], "passed")
        self.assertEqual(gate["source"], "chief-recorded-evidence")
        self.assertEqual(gate["evidence"]["sha256"], falhas.sha256(evidencia))

    def test_ensaio_real_timeout(self):
        if not shutil.which("wf"):
            self.skipTest("wf real ausente do PATH")
        env = falhas.ambiente_isolado(self.area)
        destino = self.area / "timeout.json"
        antes = falhas.inventario_estado([Path(env["WF_ESTADO"]), Path(env["HANDOFF_ESTADO"])])
        r = self.rodar("--ensaio", "timeout-depois-do-efeito", "--json", str(destino), env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        dados = falhas.ler_json(destino)
        self.assertEqual(dados["resumo"], {"aprovado": 1, "falhou": 0, "nao_aplicavel": 0, "erro": 0})
        e = dados["ensaios"][0]
        self.assertEqual(e["evidencia"]["lancamentos"], {"script": 1})
        self.assertTrue(e["evidencia"]["arquivos_preservados"])
        self.assertTrue(dados["higiene"]["ok"])
        self.assertEqual(falhas.inventario_estado(
            [Path(env["WF_ESTADO"]), Path(env["HANDOFF_ESTADO"])]), antes)

    def test_ensaio_real_entrega_parcial_sem_gate_falhou(self):
        wf = shutil.which("wf")
        if not wf:
            self.skipTest("wf real ausente do PATH")
        # O mutante cumpre script assim que a espera termina, antes de rodar o gate.
        fonte = Path(wf).resolve().read_text()
        alvo = "            record['fase'] = 'gate'\n            self.save()\n"
        self.assertEqual(fonte.count(alvo), 1, "ponto de mutação do wf mudou")
        mutante = self.area / "bin/wf"
        mutante.parent.mkdir()
        mutante.write_text(fonte.replace(alvo,
            "            if step['id'] == 'script':\n"
            "                self.finish(step)\n"
            "                return\n" + alvo, 1))
        mutante.chmod(0o755)
        env = falhas.ambiente_isolado(self.area)
        destino = self.area / "sem-gate.json"
        r = self.rodar("--ensaio", "entrega-parcial", "--json", str(destino), env=env)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        dados = falhas.ler_json(destino)
        self.assertEqual(dados["resumo"], {"aprovado": 0, "falhou": 1, "nao_aplicavel": 0, "erro": 0})
        e = dados["ensaios"][0]
        self.assertEqual(e["estado"], "falhou")
        self.assertTrue(e["evidencia"]["injecao_comprovada"])
        self.assertIn("script", e["evidencia"]["passos_cumpridos"])
        self.assertTrue(e["evidencia"]["subcomando_inesperado"])
        self.assertEqual(e["evidencia"]["lancamentos"].get("fechar"), 1)
        self.assertFalse(e["evidencia"]["gate_reprovou"])
        self.assertTrue(dados["higiene"]["ok"])


if __name__ == "__main__":
    unittest.main()
