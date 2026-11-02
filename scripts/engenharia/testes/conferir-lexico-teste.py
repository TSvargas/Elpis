#!/usr/bin/env python3
"""Regressões do conferidor lexical assistivo."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "conferir-lexico.py"
spec = importlib.util.spec_from_file_location("conferir_lexico", SCRIPT)
modulo = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(modulo)


class Conferencia(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        self.lexico = self.raiz / "lexico.json"
        self.lexico.write_text(json.dumps({"results": [
            {"Termo": nome, "Estado": estado} for nome, estado in [
                ("outcome", "CANDIDATO"), ("write-back / webhook writeback", "CANDIDATO"),
                ("mock demo", "CANDIDATO"), ("Provenance", "CANDIDATO"),
                ("workflow", "TRADUZIDO"), ("Link", "CANDIDATO"),
                ("Deployment Strategist / Echo", "REJEITADO"),
                ("FDSE / Delta", "REJEITADO"), ("ambiente / environment", "NÃO TRADUZIDO"),
                ("reuse / reutilização", "CANDIDATO")]]}), encoding="utf-8")
        self.termos, self.gates = modulo.carregar(self.lexico)

    def conferir(self, texto):
        arquivo = self.raiz / "entrada.md"
        arquivo.write_text(texto, encoding="utf-8")
        return modulo.conferir(arquivo, self.termos, self.gates)

    def test_achados_reportados(self):
        # Trechos mínimos reconstituídos dos pareceres; o estado de revisão
        # anterior à correção não foi registrado nos commits disponíveis.
        casos = [
            ("Prova social só com outcome sustentado e autorização do cliente.\n", "outcome"),
            ("Sem writeback, adoption nem result claim.\n", "write-back / webhook writeback"),
            ("O mock demo não é resultado real.\n", "mock demo"),
            ("Provenance e owner do erro ou da ação.\n", "Provenance"),
            ("o estado do workflow (o do cliente)\n", "workflow"),
        ]
        for trecho, termo in casos:
            with self.subTest(termo=termo):
                self.assertEqual(self.conferir(trecho)[0][1], termo)

    def test_declaracao_por_arquivo_e_agregacao(self):
        self.assertEqual(self.conferir("outcome e outcome\noutcome\n")[0][:4],
                         (1, "outcome", "CANDIDATO", 3))
        self.assertEqual(self.conferir("Linguagem: outcome e writeback são\nCANDIDATO.\n\noutcome e write-back.\n"), [])
        self.assertEqual(self.conferir("## Linguagem\n| Termo | Estado |\n| outcome | CANDIDATO |\n\n## Uso\noutcome.\n"), [])
        self.assertEqual(len(self.conferir("outcome [CANDIDATO] e outcome.\n")), 1)

    def test_exclusoes_mecanicas(self):
        texto = ('# outcome\n`outcome` https://example.org/outcome kb/outcome.md\n'
                 '```text\noutcome\n```\nVisual Reuse Gate.\n'
                 'link de cor, delta e ambiente.\n'
                 'Operational Workflow e Execution Workflow.\n'
                 'workflow da Elpis; workflow deve ser qualificado.\n'
                 '`workflows/` e `/wf:teste`.\n')
        self.assertEqual(self.conferir(texto), [])

    def test_rejeitado_e_workflow(self):
        achados = self.conferir('Echo é rejeitado. workflow paralelo e workflows locais.\n')
        self.assertEqual({x[1] for x in achados}, {"Deployment Strategist / Echo", "workflow"})
        self.assertEqual(next(x[3] for x in achados if x[1] == "workflow"), 2)

    def test_saida_cli(self):
        arquivo = self.raiz / "a.md"
        arquivo.write_text("outcome outcome\n", encoding="utf-8")
        cmd = [sys.executable, str(SCRIPT), "--lexico", str(self.lexico), str(arquivo)]
        resultado = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("1 suspeita(s), 2 ocorrência(s)", resultado.stdout)
        arquivo.write_text("texto comum\n", encoding="utf-8")
        self.assertEqual(subprocess.run(cmd, capture_output=True, check=False).returncode, 0)
        self.assertEqual(subprocess.run(cmd[:-1] + [str(self.raiz / "ausente")], capture_output=True, check=False).returncode, 2)


if __name__ == "__main__":
    unittest.main()
