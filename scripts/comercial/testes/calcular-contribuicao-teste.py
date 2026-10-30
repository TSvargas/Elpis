"""Regressões da contribuição por conta (MAP-GC-07-D), com o ensaio manual.

Os casos usam números fictícios do ensaio manual de 29-10-2026, conferido à mão
antes do script: nenhum é de cliente.
"""

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "calcular-contribuicao.py"
SPEC = importlib.util.spec_from_file_location("contribuicao", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def rodar(*argv):
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = MODULE.main(list(argv))
    return codigo, saida.getvalue()


class EnsaioManual(unittest.TestCase):
    def test_caso_realizado_acima_da_tarifa(self):
        # À mão: 30000 − 6000 = 24000; 40 h × 300 = 12000; 24000 − 12000 = 12000;
        # 24000 ÷ 40 = 600, acima de 300.
        codigo, saida = rodar("--horizonte", "realizado", "--periodo", "2026-11", "--receita", "30000",
                              "--custos", "6000", "--tarifa", "300", "--horas", "descoberta=6",
                              "--horas", "closing=4", "--horas", "checkpoint=5", "--horas", "build=25")
        self.assertEqual(codigo, 0)
        self.assertIn("Margem pré-Founder: 24000.00", saida)
        self.assertIn("Custo-sombra Founder: 12000.00 (40 h × 300.00)", saida)
        self.assertIn("Contribuição econômica: 12000.00", saida)
        self.assertIn("Contribuição por hora Founder: 600.00 (acima da tarifa interna 300.00)", saida)

    def test_caso_projetado_sustain_negativo(self):
        # À mão: 5000 − 800 = 4200; 20 h × 300 = 6000; 4200 − 6000 = −1800;
        # 4200 ÷ 20 = 210, abaixo de 300.
        codigo, saida = rodar("--horizonte", "projetado", "--periodo", "2026-12", "--receita", "5000",
                              "--custos", "800", "--tarifa", "300", "--horas", "sustain=20")
        self.assertEqual(codigo, 0)
        self.assertIn("Contribuição econômica: -1800.00", saida)
        self.assertIn("Contribuição por hora Founder: 210.00 (abaixo da tarifa interna 300.00)", saida)

    def test_zero_horas_nao_se_aplica(self):
        codigo, saida = rodar("--horizonte", "realizado", "--periodo", "2026-11", "--receita", "2000",
                              "--custos", "500")
        self.assertEqual(codigo, 0)
        self.assertIn("Contribuição econômica: 1500.00", saida)
        self.assertIn("NÃO SE APLICA", saida)

    def test_custo_founder_nao_entra_duas_vezes(self):
        r = MODULE.calcular(MODULE.Decimal("30000"), MODULE.Decimal("6000"),
                            {"build": MODULE.Decimal("40")}, MODULE.Decimal("300"))
        self.assertEqual(r["por_hora"], MODULE.Decimal("600"))
        self.assertNotEqual(r["por_hora"], r["contribuicao"] / r["horas"])

    def test_deterministico(self):
        argv = ("--horizonte", "realizado", "--periodo", "2026-11", "--receita", "1000.5", "--custos", "0.25",
                "--tarifa", "33.3", "--horas", "originacao=3")
        self.assertEqual(rodar(*argv), rodar(*argv))


class EntradaInvalida(unittest.TestCase):
    base = ("--horizonte", "realizado", "--periodo", "2026-11", "--receita", "1000", "--custos", "100")

    def falha(self, *extra):
        codigo, saida = rodar(*self.base, *extra)
        self.assertEqual(codigo, 1)
        self.assertTrue(saida.startswith("erro:"), saida)

    def test_horas_sem_tarifa(self):
        self.falha("--horas", "build=10")

    def test_tarifa_zero(self):
        self.falha("--tarifa", "0", "--horas", "build=10")

    def test_negativo(self):
        self.falha("--tarifa", "300", "--horas", "build=-1")

    def test_etapa_desconhecida_ou_repetida(self):
        self.falha("--tarifa", "300", "--horas", "venda=2")
        self.falha("--tarifa", "300", "--horas", "build=2", "--horas", "build=3")

    def test_virgula_recusada(self):
        self.falha("--tarifa", "300,5", "--horas", "build=2")

    def test_nao_finito(self):
        self.falha("--tarifa", "NaN", "--horas", "build=2")

    def test_magnitude_fora_do_limite_tecnico(self):
        codigo, saida = rodar("--horizonte", "realizado", "--periodo", "2026-11", "--receita", "1e28",
                              "--custos", "0")
        self.assertEqual(codigo, 1)
        self.assertTrue(saida.startswith("erro:"), saida)
        self.falha("--tarifa", "300", "--horas", "build=1e28")

    def test_horizonte_obrigatorio(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            MODULE.main(["--periodo", "2026-11", "--receita", "1", "--custos", "0"])


if __name__ == "__main__":
    unittest.main()
