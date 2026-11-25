"""Regressões do ensaio manual fictício da ficha de 25-11-2026."""

import contextlib
from copy import deepcopy
from datetime import date
import importlib.util
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import yaml


SCRIPT = Path(__file__).resolve().parents[1] / "calcular-valor-problema.py"
SPEC = importlib.util.spec_from_file_location("valor_problema", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

COLETA = (
    "atraso-coleta-devolucao", "perda-atrasos", "perda", "mes", "taxa",
    {"volume": "devoluções/mês", "taxa": "fração", "custo_unitario": "R$/coleta"},
)
MULTA = (
    "multa-contratual-fornecedor", "multas", "perda", "trimestre", "taxa_descumprimento",
    {"obrigacoes": "obrigações/trimestre", "taxa_descumprimento": "fração",
     "multa_media": "R$/descumprimento"},
)
FILA = (
    "fila-documentos-administrativos", "horas-de-retrabalho", "horas", "mes", "taxa_erro",
    {"volume": "documentos/mês", "taxa_erro": "fração", "horas_por_retrabalho": "h/retrabalho",
     "custo_hora": "R$/h"},
)
ITEM_1 = """Conta: Viraquati · momento: pos-reuniao · 2026-11-25 · DADOS FICTÍCIOS
Cadeia atraso-coleta-devolucao · Coleta de devolução fora do prazo
  Decisão do loop: ordem e prioridade das coletas de devolução antes da saída do veículo
  perda-atrasos [perda] por mês: base 24000.00 · mínimo 13125.00 · máximo 39375.00
    projeção por ano: base 288000.00 · mínimo 157500.00 · máximo 472500.00
    Rótulo: ESTIMATIVA DECLARADA (procedência mais fraca: declarada)
    Sensibilidade: taxa 12000.00 (46%) · custo_unitario 8000.00 (31%) · volume 6000.00 (23%)
  Benefício projetado de perda-atrasos por mês: base 12000.00 · mínimo 3937.50 · máximo 23625.00 (redução 0.3 a 0.6, provável 0.5)
    Rótulo: PROJEÇÃO (procedência mais fraca: assumida)
  Para proposta e contrato:
    Critério de sucesso: taxa · Taxa de coletas fora do prazo, relativo à baseline medida no checkpoint
    Conversão em reais, não é critério de sucesso: volume × taxa × custo_unitario
    Método da baseline: janelas mensais comparáveis de volume e rota no ERP, com prazo conferido no comprovante
    Confundidores: sazonalidade; mudança de rota, frota ou motorista; mudança na política de crédito
    Threshold: fixado no checkpoint e registrado no First Loop Contract, ratificado pela autoridade do cliente
Subtotais por classe, sem somar classes entre si; supõem cadeias sem custo em comum:
  perda projeção por ano: base 288000.00 · mínimo 157500.00 · máximo 472500.00 · rótulo PROJEÇÃO (procedência mais fraca: declarada)
"""


def rodar(*argv):
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = MODULE.main(list(argv))
    return codigo, saida.getvalue()


def evidencia(valor, procedencia, janela=None):
    entrada = (dict(zip(("min", "provavel", "max"), valor)) if isinstance(valor, tuple)
               else {"valor": valor})
    entrada["procedencia"] = procedencia
    if procedencia != "assumida":
        entrada["fonte"] = "fonte fictícia do ensaio"
    if janela:
        entrada["janela"] = dict(zip(("inicio", "fim"), janela))
    return entrada


def cadeia(definicao, valores, procedencia, janela=None):
    id_cadeia, id_linha, classe, periodo, metrica, unidades = definicao
    return {
        "cadeia": id_cadeia, "metrica": metrica,
        "linhas": [{"id": id_linha, "classe": classe, "periodo": periodo, "fatores": list(unidades)}],
        "variaveis": {
            fator: {"unidade": unidade, **evidencia(valor, procedencia, janela)}
            for (fator, unidade), valor in zip(unidades.items(), valores)
        },
    }


def snapshot(conta, momento, data, *cadeias):
    return {"conta": conta, "momento": momento, "data": data,
            "dados_ficticios": True, "cadeias": list(cadeias)}


def estimativa_coleta():
    coleta = cadeia(COLETA, ((350, 400, 450), (0.15, 0.20, 0.25), (250, 300, 350)), "declarada")
    coleta["linhas"][0]["reducao"] = evidencia((0.30, 0.50, 0.60), "assumida")
    return snapshot("Viraquati", "pos-reuniao", "2026-11-25", coleta)


def estimativa_multa():
    multas = cadeia(MULTA, ((180, 200, 220), (0.06, 0.10, 0.14), (3000, 5000, 8000)), "declarada")
    return snapshot("Clínica", "pos-reuniao", "2026-11-25", multas)


def checkpoint(coleta=True):
    definicao, valores, limiar, conta = (
        (COLETA, (400, 0.20, 300), 0.10, "Viraquati") if coleta else
        (MULTA, (210, 0.12, 4500), 0.06, "Clínica")
    )
    inicio = date(2026, 12, 1) if coleta else date(2026, 10, 1)
    registro = cadeia(definicao, valores, "medida", (inicio, date(2026, 12, 31)))
    dados = snapshot(conta, "checkpoint", date(2027, 1, 8), registro)
    dados["limiar"] = {"variavel": definicao[4], "operador": "<=", "valor": limiar,
                       "acordado_em": date(2027, 1, 5), "por": "responsável fictício"}
    return dados


def resultado(valores=(400, 0.0875, 300), coleta=True):
    definicao, conta = (COLETA, "Viraquati") if coleta else (MULTA, "Clínica")
    fim = "2027-02-28" if coleta else "2027-03-31"
    janela = ("2027-02-01", fim)
    registro = cadeia(definicao, valores, "medida", janela)
    dados = snapshot(conta, "resultado", fim, registro)
    dados["live_em"] = "2027-01-20"
    return dados


class EnsaioManual(unittest.TestCase):
    def setUp(self):
        temporario = TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.pasta = Path(temporario.name)

    def gravar(self, nome, dados):
        caminho = self.pasta / nome
        caminho.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
        return str(caminho)

    def calcular(self, dados, *args):
        return rodar("calcular", self.gravar("snapshot.yaml", dados), *args)

    def reconciliar(self, antes, depois, *args):
        return rodar("reconciliar", self.gravar("antes.yaml", antes),
                     self.gravar("depois.yaml", depois), *args)

    def linhas(self, retorno, *esperado):
        codigo, saida = retorno
        self.assertEqual(codigo, 0, saida)
        for linha in esperado:
            self.assertIn(linha, saida.splitlines())
        return saida

    def erro(self, retorno, mensagem):
        codigo, saida = retorno
        self.assertEqual(codigo, 1, saida)
        self.assertTrue(saida.startswith("erro: "), saida)
        self.assertIn(mensagem, saida)

    def test_01_viraquati_pos_reuniao(self):
        # À mão: 400 × 0.20 × 300 = 24000. Extremos 13125 e 39375.
        # Oscilações 12000, 8000 e 6000 sobre 26000. Benefício é perda × redução.
        self.assertEqual(self.calcular(estimativa_coleta()), (0, ITEM_1))

    def test_02_viraquati_resultado(self):
        # À mão: 400 × 0.0875 × 300 = 10500. Δ -13500, todo efeito da taxa.
        self.linhas(self.calcular(checkpoint()),
                    "    Rótulo: BASELINE MEDIDA (procedência mais fraca: medida)")
        self.linhas(self.reconciliar(checkpoint(), resultado()),
                    "  perda-atrasos [perda] por mês: baseline 24000.00 → depois 10500.00"
                    " · variação total -13500.00 (-56.3%)",
                    "    efeito da métrica taxa (0.2 → 0.0875), demais na baseline: -13500.00"
                    " · demais variáveis: 0.00",
                    "    projeção por ano: variação total -162000.00 · efeito da métrica -162000.00",
                    "  Limiar: taxa <= 0.1 · medido 0.0875 → ALCANÇADO"
                    " (comparação numérica; o veredito é da testar-outcome)")

    def test_03_contraexemplos(self):
        # À mão: metade do volume poupa 12000 sem mudar a taxa. Dobrar volume
        # com metade da taxa preserva 24000: efeito -12000 e restante +12000.
        casos = (
            ((200, 0.20, 300), "12000.00 · variação total -12000.00 (-50.0%)",
             "0.2), demais na baseline: 0.00 · demais variáveis: -12000.00", "0.2 → NÃO ALCANÇADO"),
            ((800, 0.10, 300), "24000.00 · variação total 0.00 (0.0%)",
             "0.1), demais na baseline: -12000.00 · demais variáveis: +12000.00", "0.1 → ALCANÇADO"),
        )
        for valores, total, efeito, limiar in casos:
            with self.subTest(valores=valores):
                self.linhas(self.reconciliar(checkpoint(), resultado(valores)),
                            f"  perda-atrasos [perda] por mês: baseline 24000.00 → depois {total}",
                            f"    efeito da métrica taxa (0.2 → {efeito}",
                            f"  Limiar: taxa <= 0.1 · medido {limiar}"
                            " (comparação numérica; o veredito é da testar-outcome)")

    def test_04_clinica_pos_reuniao(self):
        # À mão: 200 × 0.10 × 5000 = 100000. Extremos 32400 e 246400.
        # Oscilações 100000, 80000 e 20000 sobre 200000.
        self.linhas(self.calcular(estimativa_multa()),
                    "  multas [perda] por trimestre: base 100000.00 · mínimo 32400.00 · máximo 246400.00",
                    "    projeção por ano: base 400000.00 · mínimo 129600.00 · máximo 985600.00",
                    "    Sensibilidade: multa_media 100000.00 (50%) · taxa_descumprimento 80000.00 (40%)"
                    " · obrigacoes 20000.00 (10%)")

    def test_05_clinica_calibracao(self):
        # À mão: 210 × 0.12 × 4500 = 113400, dentro de [32400, 246400].
        # (113400 ÷ 100000 - 1) × 100 = 13.4%.
        self.linhas(self.reconciliar(estimativa_multa(), checkpoint(coleta=False)),
                    "  Calibração do declarado contra o medido:",
                    "    obrigacoes: 200 → 210 (+5.0%)",
                    "    taxa_descumprimento: 0.1 → 0.12 (+20.0%)",
                    "    multa_media: 5000 → 4500 (-10.0%)",
                    "  multas [perda] por trimestre: ESTIMATIVA DECLARADA 100000.00"
                    " → BASELINE MEDIDA 113400.00 (+13.4%)"
                    " · dentro da faixa estimada: sim")

    def test_calibracao_com_custo_declarado(self):
        dados = checkpoint()
        custo = dados["cadeias"][0]["variaveis"]["custo_unitario"]
        custo["procedencia"] = "declarada"
        custo["valor"] = 320
        saida = self.linhas(self.reconciliar(estimativa_coleta(), dados),
                            "  perda-atrasos [perda] por mês: ESTIMATIVA DECLARADA 24000.00"
                            " → ESTIMATIVA DECLARADA 25600.00 (+6.7%)"
                            " · dentro da faixa estimada: sim")
        self.assertNotIn("    custo_unitario:", saida)

    def test_06_clinica_resultado(self):
        # À mão: 205 × 0.04 × 4500 = 36900. Δ -76500.
        # 210 × (0.04 - 0.12) × 4500 = -75600, restante -900.
        self.linhas(self.reconciliar(checkpoint(coleta=False), resultado((205, 0.04, 4500), coleta=False)),
                    "  multas [perda] por trimestre: baseline 113400.00 → depois 36900.00"
                    " · variação total -76500.00 (-67.5%)",
                    "    efeito da métrica taxa_descumprimento (0.12 → 0.04), demais na baseline: -75600.00"
                    " · demais variáveis: -900.00",
                    "    projeção por ano: variação total -306000.00 · efeito da métrica -302400.00",
                    "  Limiar: taxa_descumprimento <= 0.06 · medido 0.04 → ALCANÇADO"
                    " (comparação numérica; o veredito é da testar-outcome)")

    def test_07_classes_separadas(self):
        # À mão: 1000 × 0.05 × 0.5 × 50 = 1250 por mês, ou 15000 por ano.
        # Multas do item 4 permanecem no subtotal de perdas.
        dados = estimativa_multa()
        dados["cadeias"].append(cadeia(FILA, (1000, 0.05, 0.5, 50), "declarada"))
        saida = self.linhas(self.calcular(dados),
                            "  horas-de-retrabalho [horas] por mês: base 1250.00 · mínimo 1250.00"
                            " · máximo 1250.00", "    Sensibilidade: sem faixa")
        self.assertEqual(saida.splitlines()[-3:], [
            "Subtotais por classe, sem somar classes entre si; supõem cadeias sem custo em comum:",
            "  perda projeção por ano: base 400000.00 · mínimo 129600.00 · máximo 985600.00"
            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)",
            "  horas projeção por ano: base 15000.00 · mínimo 15000.00 · máximo 15000.00"
            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)",
        ])

    def test_08_hipoteses(self):
        # À mão: prefixos 46 e 86 dão as cadeias setoriais, 43 não dá nenhuma.
        # Transversais vêm depois, por id. Só a cadeia de fornecedor tem multa.
        coleta = "Cadeia atraso-coleta-devolucao · Coleta de devolução fora do prazo"
        credito = ("Cadeia credito-tributario-documental · Crédito tributário perdido por nota de"
                   " entrada inconsistente (PIS e Cofins hoje; CBS e IBS a partir de 2027)")
        recebiveis = "Cadeia divergencia-recebiveis · Divergência em recebíveis de cartão, Pix e plataformas"
        fila = "Cadeia fila-documentos-administrativos · Fila administrativa com retrabalho"
        multa = "Cadeia multa-contratual-fornecedor · Multa em contrato com fornecedor"
        casos = (
            (("--cnae", "4686902"), [coleta, credito, recebiveis, fila, multa]),
            (("--cnae", "8630503"), [recebiveis, fila, multa]),
            (("--cnae", "4321500"), [fila, multa]),
            (("--sintoma", "MULTA"), [multa]),
            (("--area", "LOGÍSTICA", "--sintoma", "FILA SEM PRIORIDADE"), [coleta]),
            (("--cnae", "8630503", "--cnae", "4686902"), [coleta, credito, recebiveis, fila, multa]),
        )
        for filtros, esperado in casos:
            with self.subTest(filtros=filtros):
                saida = self.linhas(rodar("hipoteses", *filtros),
                                    "HIPÓTESE · cadeias não declaradas pela conta")
                self.assertEqual([l for l in saida.splitlines() if l.startswith("Cadeia ")], esperado)
                self.assertNotIn("R$", saida)
        self.erro(rodar("hipoteses"), "ao menos um filtro")

    def test_09_datas_do_limiar(self):
        # À mão: 2027-01-25 e 2027-01-22 são posteriores ao live (2027-01-20).
        # Taxa declarada no resultado também não permite comparação conclusiva.
        casos = ("janela", "acordado_em", "procedencia")
        for caso in casos:
            with self.subTest(caso=caso):
                antes, depois = checkpoint(), resultado()
                medido = "0.0875"
                estado = "EVIDÊNCIA INSUFICIENTE (datas)"
                if caso == "janela":
                    antes["cadeias"][0]["variaveis"]["taxa"]["janela"]["fim"] = "2027-01-25"
                elif caso == "acordado_em":
                    antes["limiar"]["acordado_em"] = "2027-01-22"
                else:
                    depois["cadeias"][0]["variaveis"]["taxa"]["procedencia"] = "declarada"
                    medido, estado = "—", "SEM EVIDÊNCIA (métrica não medida)"
                saida = self.linhas(self.reconciliar(antes, depois),
                                    f"  Limiar: taxa <= 0.1 · medido {medido} → {estado}"
                                    " (comparação numérica; o veredito é da testar-outcome)")
                if caso == "procedencia":
                    self.assertIn("  Aviso: fatores sem procedência medida em resultado: taxa", saida)
                    self.assertIn("em resultado: ESTIMATIVA DECLARADA", saida)

    def test_janela_da_metrica_no_resultado(self):
        for inicio, fim, rotulo, estado in (
            ("2027-01-10", "2027-01-15", "MEDIÇÃO", "EVIDÊNCIA INSUFICIENTE (datas)"),
            ("2027-01-10", "2027-01-25", "MEDIÇÃO", "EVIDÊNCIA INSUFICIENTE (datas)"),
            ("2027-01-20", "2027-02-28", "MEDIÇÃO APÓS O LIVE", "ALCANÇADO"),
        ):
            with self.subTest(inicio=inicio, fim=fim):
                dados = resultado()
                taxa = dados["cadeias"][0]["variaveis"]["taxa"]
                taxa["janela"] = {"inicio": inicio, "fim": fim}
                codigo, saida = self.calcular(dados, "--json")
                self.assertEqual(codigo, 0, saida)
                calculo = json.loads(saida)["cadeias"][0]
                linha = calculo["linhas"][0]
                self.assertEqual(linha["rotulo"], rotulo)
                self.assertEqual(linha["procedencia"], "medida")
                codigo, saida = self.reconciliar(checkpoint(), dados, "--json")
                self.assertEqual(codigo, 0, saida)
                reconciliacao = json.loads(saida)["cadeias"][0]
                self.assertEqual(reconciliacao["linhas"][0]["rotulo_depois"], rotulo)
                self.assertEqual(reconciliacao["limiar"]["estado"], estado)
                avisos = ["fatores com janela iniciada antes do live: taxa"] if rotulo == "MEDIÇÃO" else []
                self.assertEqual(calculo["avisos"], avisos)
                self.assertEqual(reconciliacao["avisos"], avisos)

    def test_janela_anterior_ao_live_em_outro_fator(self):
        dados = resultado()
        custo = dados["cadeias"][0]["variaveis"]["custo_unitario"]
        custo["janela"] = {"inicio": "2027-01-10", "fim": "2027-01-15"}
        self.linhas(self.reconciliar(checkpoint(), dados),
                    "  Aviso: fatores com janela iniciada antes do live: custo_unitario",
                    "    Rótulo em checkpoint: BASELINE MEDIDA · em resultado: MEDIÇÃO",
                    "  Limiar: taxa <= 0.1 · medido 0.0875 → ALCANÇADO"
                    " (comparação numérica; o veredito é da testar-outcome)")

    def test_10_recusas(self):
        # À mão: ausência de fator torna a linha uma lacuna (0). Entradas
        # inválidas ou snapshots de definições e momentos incompatíveis dão 1.
        dados = estimativa_coleta()
        del dados["cadeias"][0]["variaveis"]["volume"]
        self.linhas(self.calcular(dados), "  perda-atrasos: SEM EVIDÊNCIA (faltam: volume)",
                    "  Fora do subtotal: atraso-coleta-devolucao/perda-atrasos")
        for chave, valor, esperado in (
            ("min", 0.22, "esperado mínimo ≤ provável ≤ máximo"),
            ("max", 1.2, "fração fora de 0 a 1"),
            ("max", True, "esperado número"),
            ("procedencia", "documentada", ".procedencia: use "),
            ("fonte", None, ".fonte: esperado texto não vazio"),
            ("procedencia", "medida", "procedência medida recusada em pos-reuniao"),
        ):
            with self.subTest(chave=chave, valor=valor):
                dados = estimativa_coleta()
                dados["cadeias"][0]["variaveis"]["taxa"][chave] = valor
                self.erro(self.calcular(dados), esperado)
        dados = checkpoint()
        del dados["cadeias"][0]["variaveis"]["taxa"]["janela"]
        self.erro(self.calcular(dados), ".janela: esperado mapa YAML")
        dados = estimativa_coleta()
        dados["momento"] = "pre-reuniao"
        self.erro(self.calcular(dados), "momento: use pos-reuniao, checkpoint, resultado")

        catalogo = {"cadeias": [{
            "id": "teste", "nome": "Teste", "area": "teste", "cnae": ["46"],
            "decisao": "Decisão fictícia", "sintomas": ["Sintoma fictício"], "cadeia": "Cadeia fictícia",
            "variaveis": {"taxa": {"nome": "Taxa", "unidade": "fração", "pergunta": "Quanto?",
                                  "baseline": "Fonte fictícia"}},
            "linhas": [{"id": "linha", "classe": "perda", "periodo": "mes", "fatores": ["taxa"]}],
            "metrica": "taxa", "metodo_baseline": "Método fictício",
            "confundidores": ["Confundidor fictício"], "origem": "Fixture", "confianca": 0.5,
        }]}
        for fatores, esperado in ((["taxa", "nao_declarado"], "fator não declarado"),
                                 (["outra"], "métrica taxa fora da linha")):
            with self.subTest(fatores=fatores):
                dados = deepcopy(catalogo)
                dados["cadeias"][0]["linhas"][0]["fatores"] = fatores
                self.erro(rodar("--catalogo", self.gravar("catalogo.yaml", dados), "hipoteses",
                                "--cnae", "4686902"), esperado)
        catalogo["cadeias"][0]["confianca"] = True
        self.erro(rodar("--catalogo", self.gravar("catalogo.yaml", catalogo), "hipoteses",
                        "--cnae", "4686902"), ".confianca: esperado número")

        self.erro(self.reconciliar(estimativa_coleta(), resultado()), "reconciliação: use pos-reuniao")
        dados = resultado()
        del dados["live_em"]
        self.erro(self.reconciliar(checkpoint(), dados), "live_em: esperada data válida AAAA-MM-DD")
        for data in ("2027-01-08", "2027-01-07"):
            with self.subTest(data=data):
                dados = resultado()
                dados["data"] = data
                self.erro(self.reconciliar(checkpoint(), dados), "DEPOIS: data deve ser posterior")
        dados = resultado()
        dados["cadeias"][0]["linhas"][0]["periodo"] = "trimestre"
        self.erro(self.reconciliar(checkpoint(), dados), "definição diferente entre ANTES e DEPOIS")

    def test_json(self):
        codigo, saida = self.calcular(estimativa_coleta(), "--json")
        self.assertEqual(codigo, 0, saida)
        dados = json.loads(saida)
        linha = dados["cadeias"][0]["linhas"][0]
        self.assertEqual((linha["base"], linha["minimo"], linha["maximo"]),
                         ("24000.00", "13125.00", "39375.00"))
        self.assertEqual(linha["projecao_ano"]["maximo"], "472500.00")
        self.assertEqual(linha["beneficio"]["base"], "12000.00")
        self.assertEqual(linha["sensibilidade"][0],
                         {"fator": "taxa", "oscilacao": "12000.00", "percentual": 46})
        self.assertEqual(dados["subtotais"]["perda"], {
            "base": "288000.00", "minimo": "157500.00", "maximo": "472500.00",
            "rotulo": "PROJEÇÃO", "procedencia": "declarada",
        })
        codigo, saida = self.calcular(checkpoint(), "--json")
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(json.loads(saida)["subtotais"]["perda"], {
            "base": "288000.00", "minimo": "288000.00", "maximo": "288000.00",
            "rotulo": "PROJEÇÃO", "procedencia": "medida",
        })
        codigo, saida = self.reconciliar(checkpoint(), resultado(), "--json")
        self.assertEqual(codigo, 0, saida)
        cadeia_resultado = json.loads(saida)["cadeias"][0]
        self.assertEqual(cadeia_resultado["linhas"][0]["efeito_metrica"], "-13500.00")
        self.assertEqual(cadeia_resultado["limiar"]["estado"], "ALCANÇADO")

    def test_preserva_centavos_do_produto_decimal(self):
        # À mão: (10²⁰ − 1)² ÷ 10 termina em .10.
        fator = "99999999999999999999"
        coleta = cadeia(COLETA, (fator, "0.1", fator), "declarada")
        dados = snapshot("Viraquati", "pos-reuniao", "2026-11-25", coleta)
        codigo, saida = self.calcular(dados, "--json")
        self.assertEqual(codigo, 0, saida)
        linha = json.loads(saida)["cadeias"][0]["linhas"][0]
        self.assertEqual(linha["base"], "999999999999999999980000000000000000000.10")

    def test_limiar_com_decimal_yaml_sem_aspas(self):
        antes = self.gravar("antes.yaml", checkpoint())
        depois = Path(self.gravar("depois.yaml", resultado()))
        original = depois.read_text(encoding="utf-8")
        for literal in ("0.100000000000000001", "0:00.100000000000000001"):
            with self.subTest(literal=literal):
                entrada = original.replace("valor: 0.0875\n", f"valor: {literal}\n")
                depois.write_text(entrada, encoding="utf-8")
                self.linhas(rodar("reconciliar", antes, str(depois)),
                            "  Limiar: taxa <= 0.1 · medido 0.100000000000000001 → NÃO ALCANÇADO"
                            " (comparação numérica; o veredito é da testar-outcome)")

    def test_recusa_decimal_yaml_nao_finito(self):
        for valor in (float("inf"), float("-inf"), float("nan")):
            with self.subTest(valor=valor):
                self.erro(self.calcular(resultado((400, valor, 300))), "número YAML finito")

    def test_esqueleto_e_definicao_congelada(self):
        saida = self.linhas(
            rodar("esqueleto", "--conta", "Conta: teste # &", "--momento", "pos-reuniao",
                  "--cadeia", COLETA[0], "--cadeia", FILA[0], "--data", "2026-11-25"),
            "        # De cada dez coletas, quantas saem depois do prazo combinado?",
        )
        dados = yaml.safe_load(saida)
        self.assertEqual(dados["conta"], "Conta: teste # &")
        self.assertIsNone(dados["cadeias"][1]["variaveis"]["volume"]["valor"])
        self.assertEqual(dados["cadeias"][0]["variaveis"]["taxa"]["unidade"], "fração")
        self.assertEqual(dados["cadeias"][0]["linhas"][0]["fatores"], list(COLETA[5]))
        self.linhas(self.calcular(dados),
                    "  perda-atrasos: SEM EVIDÊNCIA (faltam: volume, taxa, custo_unitario)")
        dados = estimativa_coleta()
        dados["cadeias"][0]["linhas"][0]["periodo"] = "ano"
        saida = self.linhas(self.calcular(dados),
                            "  Aviso: definição do snapshot difere do catálogo",
                            "  perda-atrasos [perda] por ano: base 24000.00 · mínimo 13125.00 · máximo 39375.00",
                            "  perda projeção por ano: base 24000.00 · mínimo 13125.00 · máximo 39375.00"
                            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)")
        self.assertNotIn("    projeção por ano:", saida)


if __name__ == "__main__":
    unittest.main()
