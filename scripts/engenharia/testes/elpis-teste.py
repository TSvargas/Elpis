#!/usr/bin/env python3
"""Regressões do comando elpis sobre instâncias-sonda temporárias.

Uso: verificar suite scripts/engenharia/testes/elpis-teste.py
Somente biblioteca padrão e Node.js já instalado; sem rede, segredo ou escrita
na instância real. Origem: ficha elpis-cli v1, de 09-12-2026.
"""

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
CLI = Path(__file__).resolve().parents[1] / "elpis.py"
spec = importlib.util.spec_from_file_location("elpis", CLI)
elpis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elpis)


class Elpis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="elpis-teste-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.raiz = self.base / "instância com espaço"
        self.raiz.mkdir()
        self.trace = self.base / "trace.jsonl"
        for pasta in ("scripts/engenharia", ".claude/agents", ".claude/commands",
                      ".codex/tools", ".codex/agents", ".codex/commands", "artefatos/contracts"):
            (self.raiz / pasta).mkdir(parents=True)
        for nome in ("AGENTS.md", "artefatos/contracts/SAUDE.yaml"):
            (self.raiz / nome).write_text("fixture\n")
        for nome in ("checar-saude.py", "validar-ativos.py", "sincronizar-commands.py", "ensaiar-falhas.py", "rodar-canarios.py"):
            self.sonda(nome)
        for nome in elpis.CONVERSORES:
            self.conversor(nome)
        (self.raiz / ".claude/commands/agente.md").write_text("atual\n")
        (self.raiz / ".codex/commands/agente.md").write_text("atual\n")

    def sonda(self, nome, codigo=0):
        (self.raiz / "scripts/engenharia" / nome).write_text(
            "import json, os, sys\n"
            f"with open({str(self.trace)!r}, 'a') as f:\n"
            f"    f.write(json.dumps({{'script': {nome!r}, 'argv': sys.argv[1:], "
            "'cwd': os.getcwd(), 'bytecode': sys.dont_write_bytecode}) + '\\n')\n"
            f"sys.exit({codigo})\n"
        )

    def conversor(self, nome, codigo=0):
        (self.raiz / ".codex/tools" / nome).write_text(
            "const fs = require('fs'), path = require('path');\n"
            f"fs.appendFileSync({json.dumps(str(self.trace))}, "
            f"JSON.stringify({{script: {json.dumps(nome)}}}) + '\\n');\n"
            f"if ({codigo}) process.exit({codigo});\n"
            "const root = path.resolve(__dirname, '../..');\n"
            + ("fs.mkdirSync(path.join(root, '.codex/commands'), {recursive:true});\n"
               "fs.copyFileSync(path.join(root, '.claude/commands/agente.md'), "
               "path.join(root, '.codex/commands/agente.md'));\n"
               if nome == elpis.CONVERSORES[1] else "")
        )

    def rodar(self, *args, raiz=None, cwd=None):
        return subprocess.run(
            [sys.executable, "-B", str(CLI), "--raiz", str(raiz or self.raiz), *args],
            cwd=cwd or self.base, capture_output=True, text=True, timeout=10,
            stdin=subprocess.DEVNULL,
        )

    def registros(self):
        return [json.loads(l) for l in self.trace.read_text().splitlines()]

    def snapshot(self):
        return {str(p.relative_to(self.raiz)): (p.read_bytes(), p.stat().st_mtime_ns,
                                                p.stat().st_mode)
                for p in self.raiz.rglob("*") if p.is_file()}

    def test_ajuda_lista_os_comandos(self):
        r = self.rodar("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        for comando in ("--cc", "saude", "validar", "ativos", "sincronizar", "doctor", "falhas", "canarios"):
            self.assertIn(comando, r.stdout)

    def test_comando_desconhecido_sai_2(self):
        r = self.rodar("inexistente")
        self.assertEqual(r.returncode, 2)
        self.assertIn("comando desconhecido", r.stderr)

    def test_subcomando_usa_o_script_da_raiz(self):
        for comando, script in elpis.SCRIPTS.items():
            with self.subTest(comando=comando):
                r = self.rodar(comando, "--opcao", "valor", "--help")
                self.assertEqual(r.returncode, 0, r.stderr)
                registro = self.registros()[-1]
                self.assertEqual(registro["script"], script)
                self.assertEqual(registro["cwd"], str(self.raiz))
                self.assertTrue(registro["bytecode"])
                self.assertEqual(registro["argv"], ["--raiz", str(self.raiz),
                                 *(["--listar"] if comando == "ativos" else []),
                                 "--opcao", "valor", "--help"])

    def test_codigo_de_saida_repassado(self):
        self.sonda("checar-saude.py", 7)
        self.assertEqual(self.rodar("saude").returncode, 7)

    def test_sincronizar_para_na_primeira_falha(self):
        self.sonda("sincronizar-commands.py", 9)
        self.assertEqual(self.rodar("sincronizar").returncode, 9)
        self.assertEqual([r["script"] for r in self.registros()], ["sincronizar-commands.py"])

    def test_sincronizar_ordem_e_podar(self):
        r = self.rodar("sincronizar", "--podar")
        self.assertEqual(r.returncode, 0, r.stderr)
        registros = self.registros()
        self.assertEqual([r["script"] for r in registros],
                         ["sincronizar-commands.py", *elpis.CONVERSORES])
        self.assertEqual(registros[0]["argv"], ["--raiz", str(self.raiz), "--podar"])

    def test_sincronizar_para_no_conversor_com_falha(self):
        self.conversor(elpis.CONVERSORES[0], 8)
        self.assertEqual(self.rodar("sincronizar").returncode, 8)
        self.assertEqual([r["script"] for r in self.registros()],
                         ["sincronizar-commands.py", elpis.CONVERSORES[0]])

    def test_verificar_nao_escreve_e_acusa_espelho(self):
        (self.raiz / ".codex/commands/agente.md").write_text("desatualizado\n")
        antes = self.snapshot()
        r = self.rodar("sincronizar", "--verificar")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(".codex/commands/agente.md", r.stdout)
        self.assertEqual(self.snapshot(), antes)
        self.assertIn("--verificar", self.registros()[0]["argv"])

    def test_verificar_espelho_ausente(self):
        (self.raiz / ".codex/commands/agente.md").unlink()
        antes = self.snapshot()
        r = self.rodar("sincronizar", "--verificar", "--podar")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(".codex/commands/agente.md", r.stdout)
        self.assertEqual(self.snapshot(), antes)
        self.assertIn("--podar", self.registros()[0]["argv"])

    def test_verificar_alinhado_e_idempotente(self):
        antes = self.snapshot()
        for _ in range(2):
            r = self.rodar("sincronizar", "--verificar")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(self.snapshot(), antes)

    def test_doctor_json_e_raiz_vazia(self):
        vazio = self.base / "vazio"
        vazio.mkdir()
        r = self.rodar("doctor", "--json", raiz=vazio)
        self.assertEqual(r.returncode, 1, r.stderr)
        dados = json.loads(r.stdout)
        self.assertEqual(dados["formato"], "elpis-doctor-v1")
        self.assertEqual(dados["raiz"], str(vazio))
        checks = {c["id"]: c for c in dados["checks"]}
        self.assertEqual(checks["raiz"]["estado"], "falha")
        self.assertEqual(checks["commands"]["estado"], "aviso")
        self.assertEqual(set(checks), {"python", "yaml", "node", "git", "raiz", "oficina", "commands"})
        self.assertEqual(list(vazio.iterdir()), [])

    def test_doctor_commands_e_aviso_sem_poluir_json(self):
        (self.raiz / ".codex/commands/agente.md").write_text("antigo\n")
        r = self.rodar("doctor", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        checks = {c["id"]: c for c in json.loads(r.stdout)["checks"]}
        self.assertEqual(checks["commands"]["estado"], "aviso")

    def test_doctor_yaml_ausente_e_falha(self):
        saida = io.StringIO()
        with mock.patch.object(elpis.importlib, "import_module", side_effect=ImportError), \
                mock.patch.object(elpis, "sincronizar", return_value=0), \
                contextlib.redirect_stdout(saida):
            codigo = elpis.doctor(self.raiz, True)
        self.assertEqual(codigo, 1)
        checks = {c["id"]: c for c in json.loads(saida.getvalue())["checks"]}
        self.assertEqual(checks["yaml"]["estado"], "falha")

    def test_cc_mapeia_raiz_para_projeto(self):
        servidor = types.SimpleNamespace(main=mock.Mock(return_value=6))
        for args, esperado in (
            (["--porta", "0", "--sem-abrir"], ["--projeto", str(self.raiz), "--porta", "0", "--sem-abrir"]),
            (["--global"], ["--global"]),
            (["--projeto", "/outro"], ["--projeto", "/outro"]),
            (["--projeto=/outro"], ["--projeto=/outro"]),
        ):
            with self.subTest(args=args), mock.patch.dict(sys.modules, {"servidor": servidor}), \
                    mock.patch.object(sys, "path", list(sys.path)):
                self.assertEqual(elpis.main(["--raiz", str(self.raiz), "--cc", *args]), 6)
                servidor.main.assert_called_with(esperado)
                self.assertEqual(sys.path[0], str(CLI.parent / "cc"))

    def test_raiz_padrao_e_a_do_script(self):
        with mock.patch.object(elpis, "executar", return_value=0) as executar:
            self.assertEqual(elpis.main(["validar"]), 0)
        self.assertEqual(executar.call_args.args[1], CLI.parents[2])

    def test_erro_de_executavel_tem_mensagem(self):
        erro = io.StringIO()
        with mock.patch.object(elpis.subprocess, "run", side_effect=FileNotFoundError("node ausente")), \
                contextlib.redirect_stderr(erro):
            self.assertEqual(elpis.executar(["node"], self.raiz), 1)
        self.assertIn("node ausente", erro.getvalue())


if __name__ == "__main__":
    unittest.main()
