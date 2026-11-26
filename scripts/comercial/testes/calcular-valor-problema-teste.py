"""Regressões do ensaio manual fictício da ficha de 25-11-2026."""

import contextlib
from copy import deepcopy
from datetime import date
import importlib.util
import io
import json
from operator import setitem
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
RECEBIVEIS = (
    "divergencia-recebiveis", "perda-divergencias", "perda", "mes", "perda_percentual",
    {"receita_conciliavel": "R$/mês", "perda_percentual": "fração"},
)
REENTREGA = (
    "reentrega-pedido", "perda-reentregas", "perda", "mes", "taxa_insucesso",
    {"entregas": "entregas/mês", "taxa_insucesso": "fração", "custo_reentrega": "R$/entrega",
     "horas_por_insucesso": "h/entrega", "custo_hora": "R$/h"},
)
FALTAS = (
    "falta-paciente-agenda", "horas-ociosas", "horas", "mes", "taxa_falta",
    {"consultas_agendadas": "consultas/mês", "taxa_falta": "fração",
     "horas_por_consulta": "h/consulta (minutos ÷ 60)", "custo_hora": "R$/h"},
)
DISTRIBUICAO = (
    ("Financeiro", ("inadimplencia-credito-cliente", "divergencia-recebiveis", "conciliacao-manual-recebiveis")),
    ("Fiscal", ("tributo-a-maior-cadastro-fiscal", "credito-tributario-documental")),
    ("Estoque", ("vencimento-avaria-estoque", "corte-por-saldo-divergente")),
    ("Logística", ("reentrega-pedido", "atraso-coleta-devolucao")),
    ("Comercial e vendas", ("pedido-fora-da-politica",)),
    ("Compras e contratos", ("verba-fornecedor-nao-cobrada", "multa-contratual-fornecedor")),
)
AVISO_COLETA_V1 = "definição difere do catálogo (linha do catálogo ausente: horas-de-coleta-atrasada)"
ITEM_1 = """Conta: Viraquati · momento: pos-reuniao · 2026-11-25 · DADOS FICTÍCIOS
Cadeia atraso-coleta-devolucao · Coleta de devolução fora do prazo
  Decisão do loop: ordem e prioridade das coletas de devolução antes da saída do veículo
  Aviso: definição difere do catálogo (linha do catálogo ausente: horas-de-coleta-atrasada)
  perda-atrasos [perda] por mês: base 24000.00 · mínimo 13125.00 · máximo 39375.00
    Ocorrências por mês: base 80 · mínimo 52.5 · máximo 112.5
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


def cadeia(definicao, valores, procedencia, janela=None, *, valoracao=None):
    id_cadeia, id_linha, classe, periodo, metrica, unidades = definicao
    linha = {"id": id_linha, "classe": classe, "periodo": periodo,
             "fatores": [fator for fator in unidades if fator != valoracao]}
    if valoracao is not None:
        linha["valoracao"] = valoracao
    variaveis = {fator: {"unidade": unidade} for fator, unidade in unidades.items()}
    for fator, valor in zip(variaveis, valores):
        variaveis[fator].update(evidencia(valor, procedencia, janela))
    return {
        "cadeia": id_cadeia, "metrica": metrica, "linhas": [linha], "variaveis": variaveis,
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

    def hipoteses_catalogo(self, dados, *args):
        return rodar("--catalogo", self.gravar("catalogo.yaml", dados), "hipoteses", *args)

    def roteiro(self, retorno, esperado, *, completas=False):
        saida = self.linhas(retorno, "HIPÓTESE · cadeias não declaradas pela conta", "Para a reunião:")
        linhas = saida.splitlines()
        self.assertEqual([l[5:] for l in linhas if l.startswith("Área ")], [nome for nome, _ in esperado])
        self.assertEqual([l.split(":", 1)[0][10:] for l in linhas if l.startswith("  Triagem ")],
                         [id_cadeia for _, ids in esperado for id_cadeia in ids])
        self.assertEqual([l.split(" · ", 1)[0][9:] for l in linhas if l.startswith("  Cadeia ")],
                         [id_cadeia for _, ids in esperado for id_cadeia in (ids if completas else ids[:1])])
        self.assertNotIn("R$", saida)
        return saida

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
                self.assertEqual(calculo["avisos"], [AVISO_COLETA_V1, *avisos])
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

        catalogo = {
            "areas": {"financeiro": {"nome": "Financeiro"}},
            "setores": [], "para_a_reuniao": ["item fictício"], "cadeias": [{
            "id": "teste", "nome": "Teste", "area": "financeiro", "cnae": ["46"],
            "decisao": "Decisão fictícia", "sintomas": ["Sintoma fictício"], "cadeia": "Cadeia fictícia",
            "triagem": "Teste?",
            "variaveis": {"taxa": {"nome": "Taxa", "unidade": "fração", "pergunta": "Quanto?",
                                  "baseline": "Fonte fictícia"},
                          "valor": {"nome": "Valor", "unidade": "R$", "pergunta": "Quanto?",
                                    "baseline": "Fonte fictícia"}},
            "linhas": [{"id": "linha", "classe": "perda", "periodo": "mes", "fatores": ["taxa", "valor"]}],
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
        self.assertIsNone(dados["cadeias"][1]["nomeado_por"])
        self.assertEqual(dados["cadeias"][1]["linhas"][0]["valoracao"], "custo_hora")
        self.assertEqual(dados["cadeias"][0]["variaveis"]["taxa"]["unidade"], "fração")
        self.assertEqual(dados["cadeias"][0]["linhas"][0]["fatores"], list(COLETA[5]))
        self.linhas(self.calcular(dados),
                    "  perda-atrasos: SEM EVIDÊNCIA (faltam: volume, taxa, custo_unitario)")
        dados = estimativa_coleta()
        dados["cadeias"][0]["linhas"][0]["periodo"] = "ano"
        saida = self.linhas(self.calcular(dados),
                            "  Aviso: definição difere do catálogo (linha do catálogo ausente:"
                            " horas-de-coleta-atrasada; linha alterada: perda-atrasos)",
                            "  perda-atrasos [perda] por ano: base 24000.00 · mínimo 13125.00 · máximo 39375.00",
                            "  perda projeção por ano: base 24000.00 · mínimo 13125.00 · máximo 39375.00"
                            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)")
        self.assertNotIn("    projeção por ano:", saida)

    def test_v2_01_distribuicao(self):
        # À mão: 4639 escolhe distribuição; 4930 não tem mapa. 12 triagens e seis cadeias inteiras.
        args = ("hipoteses", "--cnae", "4639701", "--cnae", "4930201")
        saida = self.roteiro(rodar(*args), DISTRIBUICAO)
        self.assertIn("Setor: Distribuição atacadista de alimentos e bebidas · CNAE 4639701 pelo"
                      " prefixo 4639 · confiança do mapa 0.5", saida.splitlines())
        self.assertNotIn("Setor secundário:", saida)
        self.assertNotIn("Casou em:", saida)
        self.assertEqual(sum(l.startswith("  - ") for l in saida.splitlines()), 6)
        self.assertIn("  Demais cadeias da área, perguntas com --todas:"
                      " divergencia-recebiveis, conciliacao-manual-recebiveis", saida)
        self.roteiro(rodar(*args, "--todas"), DISTRIBUICAO, completas=True)
        relatorio = json.loads(self.linhas(rodar(*args, "--json")))
        self.assertFalse(relatorio["declaradas_pela_conta"])
        self.assertEqual(relatorio["setor"]["prefixo"], "4639")
        self.assertEqual(relatorio["setores_secundarios"], [])
        self.assertEqual(relatorio["fora_do_limite"], [])
        self.assertEqual(len(relatorio["para_a_reuniao"]), 6)
        financeiro = relatorio["areas"][0]
        self.assertEqual(financeiro["area"], "financeiro")
        self.assertEqual([c["completa"] for c in financeiro["cadeias"]], [True, False, False])
        self.assertNotIn("perguntas", financeiro["cadeias"][1])

    def test_v2_02_clinica(self):
        # À mão: 8630 escolhe clínica; Financeiro tem duas cadeias, demais áreas têm uma.
        self.roteiro(rodar("hipoteses", "--cnae", "8630503"), (
            ("Faturamento a terceiros pagadores", ("glosa-convenio",)),
            ("Financeiro", ("divergencia-recebiveis", "conciliacao-manual-recebiveis")),
            ("Atendimento e agenda", ("falta-paciente-agenda",)),
            ("Compras e contratos", ("multa-contratual-fornecedor",)),
            ("Estoque", ("vencimento-avaria-estoque",)),
            ("Administrativo", ("fila-documentos-administrativos",)),
        ))

    def test_v2_03_sem_setor(self):
        # À mão: 43 só casa com "*". Financeiro vem primeiro e tem dois ids em ordem.
        saida = self.roteiro(rodar("hipoteses", "--cnae", "4321500"), (
            ("Financeiro", ("conciliacao-manual-recebiveis", "inadimplencia-credito-cliente")),
            ("Compras e contratos", ("multa-contratual-fornecedor",)),
            ("Administrativo", ("fila-documentos-administrativos",)),
        ))
        self.assertIn("Setor: sem mapa para o CNAE principal; áreas pelas cadeias que casam", saida.splitlines())
        self.assertNotIn("Fora do limite:", saida)
        saida = self.roteiro(rodar("hipoteses", "--cnae", "4686902", "--area", "financeiro"), (
            ("Financeiro", ("divergencia-recebiveis", "conciliacao-manual-recebiveis",
                            "inadimplencia-credito-cliente")),
        ), completas=True)
        self.assertNotIn("Setor secundário:", saida)

    def test_v2_04_setor_secundario(self):
        # À mão: 4639 delimita as áreas; 47 só gera a instrução para inverter a ordem.
        saida = self.roteiro(rodar("hipoteses", "--cnae", "4639701", "--cnae", "4711302"), DISTRIBUICAO)
        self.assertIn("Setor secundário: Varejo, inclusive multicanal e vendedores em plataformas"
                      " pelo CNAE 4711302; rode com --cnae 4711302 primeiro para ver as áreas dele",
                      saida.splitlines())

    def test_todas_supera_limite_de_areas(self):
        args = ("hipoteses", "--cnae", "4686902")
        self.linhas(rodar(*args), "Fora do limite: fila-documentos-administrativos")
        saida = self.linhas(rodar(*args, "--todas"), "Área Administrativo",
                            "  Cadeia fila-documentos-administrativos · Fila administrativa com retrabalho")
        self.assertNotIn("Fora do limite:", saida)
        dados = json.loads(self.linhas(rodar(*args, "--todas", "--json")))
        self.assertEqual(len(dados["areas"]), 7)
        self.assertEqual(dados["fora_do_limite"], [])
        self.assertTrue(all(c["completa"] and c["perguntas"] for a in dados["areas"] for c in a["cadeias"]))

    def test_v2_05_area(self):
        # À mão: só as duas cadeias de Logística na distribuição, ambas inteiras.
        for area in ("logistica", "LOGÍSTICA"):
            self.roteiro(rodar("hipoteses", "--cnae", "4639701", "--area", area),
                         (DISTRIBUICAO[3],), completas=True)

    def test_v2_06_sintoma(self):
        # À mão: devolução aparece em três sintomas. Estoque precede Logística no vocabulário.
        saida = self.roteiro(rodar("hipoteses", "--sintoma", "devolução"), (
            ("Estoque", ("corte-por-saldo-divergente", "vencimento-avaria-estoque")),
            ("Logística", ("atraso-coleta-devolucao",)),
        ), completas=True)
        self.assertNotIn("Setor:", saida)
        self.assertEqual([l for l in saida.splitlines() if l.startswith("    Casou em:")], [
            "    Casou em: nota refeita ou devolução parcial emitida",
            "    Casou em: devolução de cliente por validade curta ou avaria",
            "    Casou em: frete extra ou viagem dedicada para buscar devolução",
        ])
        saida = self.roteiro(rodar("hipoteses", "--area", "LOGÍSTICA", "--sintoma", "FILA SEM PRIORIDADE"),
                             (("Logística", ("atraso-coleta-devolucao",)),), completas=True)
        self.assertIn("    Casou em: fila sem prioridade por prazo", saida)
        self.erro(rodar("hipoteses"), "ao menos um filtro")

    def test_v2_07_horas_pontuais(self):
        # À mão: 1000 × 0.05 × 0.5 = 25 h/mês. × 50 = 1250 em reais. × 12 = 300 h e 15000.
        fila = cadeia(FILA, (1000, 0.05, 0.5, 50), "declarada", valoracao="custo_hora")
        dados = estimativa_multa()
        dados["cadeias"].append(fila)
        saida = self.linhas(self.calcular(dados),
                            "  horas-de-retrabalho [horas] por mês: base 25.0 h · mínimo 25.0 h · máximo 25.0 h",
                            "    projeção por ano: base 300.0 h · mínimo 300.0 h · máximo 300.0 h",
                            "    Sensibilidade: sem faixa",
                            "    Valoração em reais, não é caixa (custo_hora) por mês: base 1250.00"
                            " · mínimo 1250.00 · máximo 1250.00",
                            "      projeção por ano: base 15000.00 · mínimo 15000.00 · máximo 15000.00",
                            "      Rótulo: ESTIMATIVA DECLARADA (procedência mais fraca: declarada)")
        self.assertEqual(saida.splitlines()[-4:], [
            "Subtotais por classe, sem somar classes entre si; supõem cadeias sem custo em comum:",
            "  perda projeção por ano: base 400000.00 · mínimo 129600.00 · máximo 985600.00"
            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)",
            "  horas projeção por ano: base 300.0 h · mínimo 300.0 h · máximo 300.0 h"
            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)",
            "    valoração em reais, não é caixa: base 15000.00 · mínimo 15000.00 · máximo 15000.00"
            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)",
        ])
        fila["variaveis"]["custo_hora"] = {"unidade": "R$/h"}
        saida = self.linhas(self.calcular(dados),
                            "  horas-de-retrabalho [horas] por mês: base 25.0 h · mínimo 25.0 h · máximo 25.0 h",
                            "    Valoração em reais: SEM EVIDÊNCIA (faltam: custo_hora)",
                            "  horas projeção por ano: base 300.0 h · mínimo 300.0 h · máximo 300.0 h"
                            " · rótulo PROJEÇÃO (procedência mais fraca: declarada)",
                            "  Horas sem valoração: fila-documentos-administrativos/horas-de-retrabalho")
        self.assertNotIn("    valoração em reais, não é caixa:", saida)
        relatorio = json.loads(self.linhas(self.calcular(dados, "--json")))
        self.assertNotIn("valoracao", relatorio["subtotais"]["horas"])
        self.assertEqual(relatorio["cadeias"][1]["linhas"][0]["valoracao"],
                         {"estado": "SEM EVIDÊNCIA", "faltam": ["custo_hora"]})
        fila["linhas"][0].pop("valoracao")
        fila["linhas"][0]["reducao"] = evidencia(0.5, "assumida")
        saida = self.linhas(self.calcular(dados),
                            "  Benefício projetado de horas-de-retrabalho por mês: base 12.5 h"
                            " · mínimo 12.5 h · máximo 12.5 h (redução 0.5 a 0.5, provável 0.5)",
                            "    Rótulo: PROJEÇÃO (procedência mais fraca: assumida)",
                            "    Conversão em horas da equipe, não é critério de sucesso: volume × taxa_erro"
                            " × horas_por_retrabalho")
        self.assertNotIn("    Valoração em reais", saida)

    def test_v2_08_duas_vias_com_faixa(self):
        # À mão: 1000 × .05 × 250 = 12500; 1000 × .05 × 1 = 50 h; × 30 = 1500.
        # Extremos pareados: 900 × .04 × (200 ou .5) e 1100 × .06 × (300 ou 1.5).
        entrega = cadeia(REENTREGA, ((900, 1000, 1100), (0.04, 0.05, 0.06), (200, 250, 300),
                                   (0.5, 1, 1.5), 30), "declarada")
        entrega["linhas"][0]["fatores"] = ["entregas", "taxa_insucesso", "custo_reentrega"]
        entrega["linhas"].append({"id": "horas-de-reprogramacao", "classe": "horas", "periodo": "mes",
                                 "fatores": ["entregas", "taxa_insucesso", "horas_por_insucesso"],
                                 "valoracao": "custo_hora"})
        dados = snapshot("Distribuidora", "pos-reuniao", "2026-11-25", entrega)
        self.linhas(self.calcular(dados),
                    "  perda-reentregas [perda] por mês: base 12500.00 · mínimo 7200.00 · máximo 19800.00",
                    "    projeção por ano: base 150000.00 · mínimo 86400.00 · máximo 237600.00",
                    "    Sensibilidade: taxa_insucesso 5000.00 (40%) · custo_reentrega 5000.00 (40%)"
                    " · entregas 2500.00 (20%)",
                    "  horas-de-reprogramacao [horas] por mês: base 50.0 h · mínimo 18.0 h · máximo 99.0 h",
                    "    projeção por ano: base 600.0 h · mínimo 216.0 h · máximo 1188.0 h",
                    "    Sensibilidade: horas_por_insucesso 50.0 h (63%) · taxa_insucesso 20.0 h (25%)"
                    " · entregas 10.0 h (13%)",
                    "    Valoração em reais, não é caixa (custo_hora) por mês: base 1500.00"
                    " · mínimo 540.00 · máximo 2970.00",
                    "      projeção por ano: base 18000.00 · mínimo 6480.00 · máximo 35640.00",
                    "    Critério de sucesso: taxa_insucesso · Fração de entregas frustradas,"
                    " relativo à baseline medida no checkpoint",
                    "    Conversão em reais, não é critério de sucesso: entregas × taxa_insucesso × custo_reentrega",
                    "    Conversão em horas da equipe, não é critério de sucesso: entregas × taxa_insucesso"
                    " × horas_por_insucesso (valoração por custo_hora, não é caixa)")
        entrega["variaveis"]["custo_hora"].update(evidencia((20, 30, 40), "referencia"))
        entrega["variaveis"]["custo_hora"].pop("valor")
        relatorio = json.loads(self.linhas(self.calcular(dados, "--json")))
        linha = relatorio["cadeias"][0]["linhas"][1]
        self.assertEqual(linha["unidade"], "h")
        self.assertEqual(linha["rotulo"], "ESTIMATIVA DECLARADA")
        self.assertEqual(linha["valoracao"]["minimo"], "360.00")
        self.assertEqual(linha["valoracao"]["maximo"], "3960.00")
        self.assertEqual(linha["valoracao"]["rotulo"], "HIPÓTESE")
        self.assertEqual(relatorio["subtotais"]["horas"]["valoracao"]["procedencia"], "referencia")

    def test_v2_09_total_declarado(self):
        # À mão: 650 × 12 = 7800; 385000 × .002 = 770 dentro de [500, 1100]; × .003 = 1155 fora.
        recebiveis = cadeia(RECEBIVEIS, (), "declarada")
        recebiveis["linhas"][0]["declarado"] = evidencia((500, 650, 1100), "declarada")
        dados = snapshot("Distribuidora", "pos-reuniao", "2026-11-25", recebiveis)
        saida = self.linhas(self.calcular(dados),
                            "  perda-divergencias [perda] por mês: base 650.00 · mínimo 500.00 · máximo 1100.00",
                            "    projeção por ano: base 7800.00 · mínimo 6000.00 · máximo 13200.00",
                            "    Rótulo: ESTIMATIVA DECLARADA (procedência mais fraca: declarada)",
                            "    Sensibilidade: total declarado, sem decomposição"
                            " (faltam: receita_conciliavel, perda_percentual)")
        self.assertNotIn("Fora do subtotal:", saida)
        recebiveis["variaveis"]["receita_conciliavel"].update(evidencia(385000, "declarada"))
        for valor, base, dentro in ((0.002, "770.00", "sim"), (0.003, "1155.00", "não")):
            with self.subTest(valor=valor):
                recebiveis["variaveis"]["perda_percentual"].update(evidencia(valor, "declarada"))
                self.linhas(self.calcular(dados),
                            f"  perda-divergencias [perda] por mês: base {base} · mínimo {base} · máximo {base}",
                            "    Declarado pela conta: base 650.00 · mínimo 500.00 · máximo 1100.00"
                            f" · calculado dentro da faixa declarada: {dentro}"
                            " · ESTIMATIVA DECLARADA (procedência: declarada)")
        fila = cadeia(FILA, (), "declarada", valoracao="custo_hora")
        fila["linhas"][0]["declarado"] = evidencia(65, "declarada")
        dados["cadeias"].append(fila)
        self.linhas(self.calcular(dados),
                    "  horas-de-retrabalho [horas] por mês: base 65.0 h · mínimo 65.0 h · máximo 65.0 h",
                    "    projeção por ano: base 780.0 h · mínimo 780.0 h · máximo 780.0 h")

    def test_total_paralelo_preserva_procedencia(self):
        coleta = estimativa_coleta()
        linha = coleta["cadeias"][0]["linhas"][0]
        for procedencia, rotulo, titulo in (
            ("declarada", "ESTIMATIVA DECLARADA", "Declarado pela conta"),
            ("referencia", "HIPÓTESE", "Total de referência"),
            ("assumida", "HIPÓTESE", "Total assumido"),
        ):
            with self.subTest(procedencia=procedencia):
                linha["declarado"] = evidencia((20000, 22000, 25000), procedencia)
                saida = self.linhas(self.calcular(coleta))
                self.assertIn(f"    {titulo}: base 22000.00 · mínimo 20000.00 · máximo 25000.00", saida)
                self.assertIn(f"{rotulo} (procedência: {procedencia})", saida)
                self.assertEqual("Declarado pela conta" in saida, procedencia == "declarada")
                dados = json.loads(self.linhas(self.calcular(coleta, "--json")))
                paralelo = dados["cadeias"][0]["linhas"][0]["declarado"]
                self.assertEqual(paralelo, {"base": "22000.00", "minimo": "20000.00",
                                            "maximo": "25000.00", "dentro_da_faixa": True,
                                            "rotulo": rotulo, "procedencia": procedencia})

    def test_total_declarado_nao_preenche_checkpoint(self):
        antes, depois = estimativa_coleta(), checkpoint()
        linha = antes["cadeias"][0]["linhas"][0]
        linha["declarado"] = evidencia(24000, "declarada")
        depois["cadeias"][0]["variaveis"]["custo_unitario"].pop("valor")
        saida = self.linhas(self.reconciliar(antes, depois),
                            "  perda-atrasos: SEM EVIDÊNCIA (faltam: custo_unitario)")
        self.assertNotIn("dentro da faixa", saida)
        dados = json.loads(self.linhas(self.reconciliar(antes, depois, "--json")))
        self.assertEqual(dados["cadeias"][0]["linhas"][0], {
            "id": "perda-atrasos", "classe": "perda", "periodo": "mes",
            "estado": "SEM EVIDÊNCIA", "faltam": ["custo_unitario"],
        })

    def test_contagem_de_faltas_com_e_sem_duracao(self):
        faltas = cadeia(FALTAS, (), "declarada", valoracao="custo_hora")
        linha = faltas["linhas"][0]
        linha["contagem"] = evidencia((300, 368, 420), "declarada")
        dados = snapshot("Clínica", "pos-reuniao", "2026-11-25", faltas)
        ocorrencias = "    Ocorrências por mês: base 368 · mínimo 300 · máximo 420"
        id_linha = linha["id"]
        self.linhas(self.calcular(dados), ocorrencias,
                    f"  {id_linha}: SEM EVIDÊNCIA (faltam: horas_por_consulta)")
        relatorio = json.loads(self.linhas(self.calcular(dados, "--json")))
        parcial = relatorio["cadeias"][0]["linhas"][0]
        self.assertEqual(parcial["estado"], "SEM EVIDÊNCIA")
        self.assertEqual(parcial["contagem"], {"base": "368", "minimo": "300", "maximo": "420"})
        faltas["variaveis"]["horas_por_consulta"].update(evidencia(0.5, "declarada"))
        self.linhas(self.calcular(dados), ocorrencias,
                    f"  {id_linha} [horas] por mês: base 184.0 h · mínimo 150.0 h · máximo 210.0 h",
                    "    Sensibilidade: contagem 60.0 h (100%) · horas_por_consulta 0.0 h (0%)",
                    "    Conversão em horas da equipe, não é critério de sucesso: contagem"
                    " × horas_por_consulta (valoração por custo_hora, não é caixa)")

    def test_contagem_substitui_volume_e_taxa_no_calculo_e_na_calibracao(self):
        antes = estimativa_coleta()
        coleta = antes["cadeias"][0]
        # A taxa cai de 10/100 para 12/200. A faixa de ocorrências continua 10–12.
        coleta["variaveis"]["volume"].update(evidencia((100, 150, 200), "declarada"))
        coleta["variaveis"]["taxa"].update(evidencia((0.06, 0.08, 0.10), "declarada"))
        custo = coleta["variaveis"]["custo_unitario"]
        for extremo in ("min", "provavel", "max"):
            custo.pop(extremo)
        custo.update(evidencia(300, "declarada"))
        coleta["linhas"][0]["contagem"] = evidencia((10, 11, 12), "declarada")
        self.linhas(self.calcular(antes),
                    "    Ocorrências por mês: base 11 · mínimo 10 · máximo 12",
                    "  perda-atrasos [perda] por mês: base 3300.00 · mínimo 3000.00 · máximo 3600.00")
        depois = checkpoint()
        medicao = depois["cadeias"][0]["variaveis"]
        medicao["volume"]["valor"], medicao["taxa"]["valor"] = 200, 0.06
        self.linhas(self.reconciliar(antes, depois),
                    "  perda-atrasos [perda] por mês: ESTIMATIVA DECLARADA 3300.00"
                    " → BASELINE MEDIDA 3600.00 (+9.1%) · dentro da faixa estimada: sim")
        coleta["linhas"][0]["contagem"] = evidencia(0, "referencia")
        self.linhas(self.calcular(antes),
                    "    Ocorrências por mês: base 0 · mínimo 0 · máximo 0",
                    "    Rótulo: HIPÓTESE (procedência mais fraca: referencia)")

    def test_contagem_derivada_sem_impacto(self):
        dados = estimativa_coleta()
        custo = dados["cadeias"][0]["variaveis"]["custo_unitario"]
        for extremo in ("min", "provavel", "max"):
            custo.pop(extremo)
        self.linhas(self.calcular(dados),
                    "  perda-atrasos: SEM EVIDÊNCIA (faltam: custo_unitario)",
                    "    Ocorrências por mês: base 80 · mínimo 52.5 · máximo 112.5")

    def test_fracao_sobre_receita_nao_e_contagem_fisica(self):
        recebiveis = cadeia(RECEBIVEIS, (385000, 0.002), "declarada")
        dados = snapshot("Distribuidora", "pos-reuniao", "2026-11-25", recebiveis)
        saida = self.linhas(self.calcular(dados),
                            "  perda-divergencias [perda] por mês: base 770.00 · mínimo 770.00 · máximo 770.00")
        self.assertNotIn("Ocorrências por mês:", saida)

    def test_contagem_recusa_medida_outros_momentos_e_fonte_ausente(self):
        for dados, contagem, mensagem in (
            (estimativa_coleta(), evidencia(100, "medida"), ".contagem: procedência medida recusada"),
            (checkpoint(), evidencia(100, "declarada"), ".contagem: permitido apenas em pos-reuniao"),
            (resultado(), evidencia(100, "declarada"), ".contagem: permitido apenas em pos-reuniao"),
            (estimativa_coleta(), evidencia(100, "assumida"), ".contagem.fonte: esperado texto não vazio"),
        ):
            with self.subTest(momento=dados["momento"], mensagem=mensagem):
                dados["cadeias"][0]["linhas"][0]["contagem"] = contagem
                self.erro(self.calcular(dados), mensagem)

    def test_v2_10_definicao_e_instancia(self):
        # À mão: 60 × 250 = 15000. Instâncias reusam a definição. Hora extra é uma linha nova.
        retorno = cadeia(("retorno-de-carga", "custo-dos-retornos", "perda", "mes", "retornos",
                          {"retornos": "retornos/mês", "custo_retorno": "R$/retorno"}),
                         (60, 250), "declarada")
        retorno.update(nome="Retorno de carga", decisao="Confirmar horário da descarga", nomeado_por="orison")
        dados = snapshot("Distribuidora", "pos-reuniao", "2026-11-25", retorno)
        self.linhas(self.calcular(dados),
                    "Cadeia retorno-de-carga · Retorno de carga",
                    "  Decisão do loop: Confirmar horário da descarga",
                    "  Aviso: cadeia fora do catálogo; candidata ao catálogo só com segunda ocorrência ou decisão do Nobel",
                    "  Aviso: problema levantado pela Orison; a conta ainda não o nomeou (MC-GC-07-02)",
                    "  custo-dos-retornos [perda] por mês: base 15000.00 · mínimo 15000.00 · máximo 15000.00")
        for id_fila in ("fila-cortes", "fila-digitacao"):
            fila = cadeia(FILA, (1000, 0.05, 0.5), "declarada", valoracao="custo_hora")
            fila.update(cadeia=id_fila, catalogo=FILA[0])
            dados["cadeias"].append(fila)
        relatorio = json.loads(self.linhas(self.calcular(dados, "--json")))
        self.assertEqual([(c["id"], c["nome"], c["avisos"]) for c in relatorio["cadeias"][1:]], [
            ("fila-cortes", "Fila administrativa com retrabalho", []),
            ("fila-digitacao", "Fila administrativa com retrabalho", []),
        ])
        fila.update(nome="Digitação", decisao="Separar documentos incompletos", nomeado_por="conta")
        self.linhas(self.calcular(dados), "Cadeia fila-digitacao · Digitação",
                    "  Decisão do loop: Separar documentos incompletos")
        fila["catalogo"] = "inexistente"
        self.erro(self.calcular(dados), ".catalogo: cadeia inexistente (inexistente)")

        origem = self.linhas(rodar("esqueleto", "--cadeia", COLETA[0], "--conta", "Conta",
                                   "--momento", "pos-reuniao", "--data", "2026-11-25"))
        coleta = yaml.safe_load(origem)
        registro = coleta["cadeias"][0]
        registro["variaveis"].update(fracao_extra={"unidade": "fração"}, custo_hora_extra={"unidade": "R$/h"})
        # À mão: 400 × .2 × .5 = 40 h, das quais .25 × 75 = 750 em hora extra paga.
        for fator, valor in zip(registro["variaveis"], (400, 0.2, 300, 0.5, 50, 0.25, 75)):
            registro["variaveis"][fator].update(evidencia(valor, "declarada"))
        registro["linhas"].append({"id": "hora-extra-paga", "classe": "perda", "periodo": "mes",
                                  "fatores": [*registro["linhas"][1]["fatores"], "fracao_extra", "custo_hora_extra"]})
        self.linhas(self.calcular(coleta),
                    "  Aviso: definição difere do catálogo (linha fora do catálogo: hora-extra-paga)",
                    "  hora-extra-paga [perda] por mês: base 750.00 · mínimo 750.00 · máximo 750.00",
                    "  horas-de-coleta-atrasada [horas] por mês: base 40.0 h · mínimo 40.0 h · máximo 40.0 h")
        registro["metrica"] = "volume"
        registro["variaveis"]["volume"]["unidade"] = "coletas/mês"
        self.linhas(self.calcular(coleta),
                    "  Aviso: definição difere do catálogo (métrica; linha fora do catálogo: hora-extra-paga;"
                    " unidade alterada: volume)")

    def test_v2_11_reconciliacao_em_horas(self):
        # À mão: 1000 × .05 × .5 = 25 h; com .02 dá 10 h. Δ -15 h (-60%), tudo efeito da taxa.
        fila = cadeia(FILA, (1000, 0.05, 0.5, 50), "medida", ("2026-12-01", "2026-12-31"),
                      valoracao="custo_hora")
        antes = snapshot("Conta", "checkpoint", "2027-01-08", fila)
        depois = snapshot("Conta", "resultado", "2027-02-28",
                          cadeia(FILA, (1000, 0.02, 0.5, 60), "medida", ("2027-02-01", "2027-02-28"),
                                 valoracao="custo_hora"))
        depois["live_em"] = "2027-01-20"
        saida = self.linhas(self.reconciliar(antes, depois),
                            "  horas-de-retrabalho [horas] por mês: baseline 25.0 h → depois 10.0 h"
                            " · variação total -15.0 h (-60.0%)",
                            "    efeito da métrica taxa_erro (0.05 → 0.02), demais na baseline:"
                            " -15.0 h · demais variáveis: 0.0 h",
                            "    projeção por ano: variação total -180.0 h · efeito da métrica -180.0 h")
        self.assertNotIn("valoração", saida.lower())
        estimada = cadeia(FILA, (), "declarada", valoracao="custo_hora")
        estimada["linhas"][0]["declarado"] = evidencia((20, 25, 30), "declarada")
        self.linhas(self.reconciliar(snapshot("Conta", "pos-reuniao", "2026-11-25", estimada), antes),
                    "  horas-de-retrabalho [horas] por mês: ESTIMATIVA DECLARADA 25.0 h"
                    " → BASELINE MEDIDA 25.0 h (0.0%) · dentro da faixa estimada: sim")
        depois["cadeias"][0]["linhas"][0].pop("valoracao")
        self.erro(self.reconciliar(antes, depois), "definição diferente entre ANTES e DEPOIS")

    def test_limiar_usa_metrica_da_instancia(self):
        antes, depois = checkpoint(), resultado()
        for dados in (antes, depois):
            primeira = dados["cadeias"][0]
            primeira.update(cadeia="fila-norte", catalogo=COLETA[0])
            segunda = deepcopy(primeira)
            segunda["cadeia"] = "fila-sul"
            segunda["variaveis"]["taxa"]["valor"] = 0.15
            dados["cadeias"].append(segunda)
        self.erro(self.reconciliar(antes, depois), "limiar.variavel: deve identificar a métrica de uma única cadeia")
        antes["limiar"]["cadeia"] = "fila-sul"
        dados = json.loads(self.linhas(self.reconciliar(antes, depois, "--json")))
        norte, sul = dados["cadeias"]
        self.assertIsNone(norte["limiar"])
        self.assertEqual((sul["limiar"]["medido"], sul["limiar"]["estado"]), ("0.15", "NÃO ALCANÇADO"))
        antes["limiar"]["variavel"] = "volume"
        self.erro(self.reconciliar(antes, depois), "limiar.variavel: deve ser a métrica de fila-sul")
        antes["limiar"].update(cadeia=COLETA[0], variavel="taxa")
        self.erro(self.reconciliar(antes, depois), "limiar.cadeia: cadeia inexistente")

    def test_v2_12_recusas_e_referencias(self):
        # À mão: 7 > 6 áreas e 4 > 3 cadeias. 4639 começa com 46. Referência fica só no catálogo.
        self.linhas(rodar("hipoteses", "--cnae", "4639701"))
        fonte = yaml.safe_load(MODULE.CATALOGO.read_text(encoding="utf-8"))
        self.assertEqual((len(fonte["cadeias"]), len(fonte["setores"])), (18, 5))
        referencia_variavel = next(c for c in fonte["cadeias"] if c["id"] == "inadimplencia-credito-cliente")
        referencia = referencia_variavel["variaveis"]["taxa_perda"]["referencia"]
        saida_esqueleto = self.linhas(rodar("esqueleto", "--cadeia", referencia_variavel["id"],
                                            "--conta", "Conta", "--momento", "pos-reuniao",
                                            "--data", "2026-11-25"))
        for saida in (
            self.linhas(rodar("hipoteses", "--cnae", "4639701", "--todas", "--json")),
            self.linhas(rodar("hipoteses", "--cnae", "4639701", "--todas")),
            saida_esqueleto,
        ):
            for texto in (str(referencia["valor"]), referencia["fonte"], referencia["url"], "referencia:"):
                self.assertNotIn(texto, saida)
        esqueleto = yaml.safe_load(saida_esqueleto)
        self.assertIsNone(esqueleto["cadeias"][0]["variaveis"]["taxa_perda"]["valor"])
        self.assertNotIn("referencia", esqueleto["cadeias"][0]["variaveis"]["taxa_perda"])

        dados = deepcopy(fonte)
        dados["setores"] = []
        for id_cadeia in ("zz-teste-1", "zz-teste-2"):
            dados["cadeias"].append({**referencia_variavel, "id": id_cadeia})
        self.linhas(self.hipoteses_catalogo(dados, "--cnae", "4321500"),
                    "Fora do limite: zz-teste-2")
        saida = self.linhas(self.hipoteses_catalogo(dados, "--cnae", "4321500", "--todas"),
                            "  Cadeia zz-teste-2 · Venda a prazo que não se recebe")
        self.assertNotIn("Fora do limite:", saida)
        dados["setores"] = deepcopy(fonte["setores"])
        dados["setores"][0]["cnae"].insert(0, "46")
        self.linhas(self.hipoteses_catalogo(dados, "--cnae", "4639701"),
                    "Setor: Distribuição atacadista de alimentos e bebidas · CNAE 4639701 pelo"
                    " prefixo 4639 · confiança do mapa 0.5")

        for mutacao, mensagem in (
            (lambda c: c["setores"][0]["areas"].append(
                {"area": "administrativo", "cadeias": [FILA[0]]}), "no máximo 6 áreas"),
            (lambda c: c["setores"][0]["areas"][0]["cadeias"].append("excedente"), "no máximo 3 cadeias"),
            (lambda c: setitem(c["setores"][0]["areas"][0]["cadeias"], 0, COLETA[0]), "cadeia de outra área"),
            (lambda c: setitem(c["setores"][0]["areas"][0]["cadeias"], 0, "inexistente"), ".cadeias: use "),
            (lambda c: setitem(c["setores"][0]["areas"][0]["cadeias"], 0, "divergencia-recebiveis"),
             "cadeia repetida"),
            (lambda c: c["setores"][1]["cnae"].append("46"), "prefixos CNAE sobrepostos entre setores"),
            (lambda c: c["cadeias"][0].pop("triagem"), ".triagem: esperado texto não vazio"),
            (lambda c: c["cadeias"][0].update(area="ausente"), ".area: use "),
            (lambda c: c.update(para_a_reuniao=[]), "para_a_reuniao: esperada lista"),
        ):
            with self.subTest(mensagem=mensagem):
                dados = deepcopy(fonte)
                mutacao(dados)
                self.erro(self.hipoteses_catalogo(dados, "--cnae", "4639701"), mensagem)

        def unidades_de_linha(cadeia_dados, caminho):
            atual = cadeia_dados
            for chave in caminho:
                atual = atual[chave]
            return atual

        # À mão: perda requer R$, horas exigem um h/ e a valoração, quando indicada, exige R$/h.
        for caminho, valor, mensagem in (
            (("variaveis", "custo_unitario", "unidade"), "por coleta", "linha perda sem fator em reais"),
            (("linhas", 1, "fatores"), ["volume", "taxa", "horas_por_coleta_atrasada", "custo_hora"],
             "linha horas com fator em reais (custo_hora); use valoracao"),
            (("linhas", 1, "fatores"), ["volume", "taxa"], "linha horas exige exatamente um fator com unidade h/"),
            (("variaveis", "volume", "unidade"), "h/coleta", "linha horas exige exatamente um fator com unidade h/"),
            (("linhas", 0, "valoracao"), "custo_hora", "valoracao permitida apenas em linha horas"),
            (("variaveis", "custo_hora", "unidade"), "R$/coleta", "use variável em R$/h fora dos fatores"),
        ):
            with self.subTest(caminho=caminho, valor=valor):
                dados = deepcopy(fonte)
                unidades_de_linha(dados["cadeias"][0], caminho[:-1])[caminho[-1]] = valor
                self.erro(self.hipoteses_catalogo(dados, "--cnae", "4639701"), mensagem)
                snapshot_coleta = yaml.safe_load(self.linhas(rodar(
                    "esqueleto", "--cadeia", COLETA[0], "--conta", "Conta", "--momento", "pos-reuniao"
                )))
                unidades_de_linha(snapshot_coleta["cadeias"][0], caminho[:-1])[caminho[-1]] = valor
                self.erro(self.calcular(snapshot_coleta), mensagem)

        dados = checkpoint()
        dados["cadeias"][0]["linhas"][0]["declarado"] = evidencia(100, "declarada")
        self.erro(self.calcular(dados), ".declarado: permitido apenas em pos-reuniao")
        dados = estimativa_coleta()
        dados["cadeias"][0]["linhas"][0]["declarado"] = evidencia(100, "medida")
        self.erro(self.calcular(dados), ".declarado: procedência medida recusada")
        dados = estimativa_coleta()
        dados["cadeias"][0]["nomeado_por"] = "talvez"
        self.erro(self.calcular(dados), ".nomeado_por: use conta, orison")

        for chave, valor, mensagem in (
            ("fonte", None, ".referencia.fonte: esperado texto não vazio"),
            ("acessado_em", "25-11-2026", ".referencia.acessado_em: esperada data válida AAAA-MM-DD"),
            ("confianca", 1.1, ".referencia.confianca: fração fora de 0 a 1"),
            ("min", 0.01, ".referencia: use valor ou min e max"),
        ):
            with self.subTest(chave=chave):
                dados = deepcopy(fonte)
                cadeia_ref = next(c for c in dados["cadeias"] if c["id"] == referencia_variavel["id"])
                cadeia_ref["variaveis"]["taxa_perda"]["referencia"][chave] = valor
                self.erro(self.hipoteses_catalogo(dados, "--cnae", "4639701"), mensagem)


if __name__ == "__main__":
    unittest.main()
