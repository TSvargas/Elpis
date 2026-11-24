#!/usr/bin/env python3
"""Gates offline da prospecção, com os processos dos adaptadores substituídos."""

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prospeccao as fluxo


A, B, C = "12345678000195", "11222333000181", "04252011000110"
X = "33000167000101"
SOCIO = "Pessoa Sintética do Quadro"
AT = "https://metal-agil.example/"
BT = "https://forja-leste.example/"
XT = "https://empresa-em-oposicao.example/"
FONE = "+551130001234"
SOCIOS = [{"tipo": "2", "nome": SOCIO, "documento": "***123456**", "codigo_qualificacao": "22",
           "qualificacao": "Sócio", "data_entrada": "20100105", "faixa_etaria": "5"},
          {"tipo": "2", "nome": "GESTORA SINTETICA DA SILVA", "documento": "***654321**",
           "codigo_qualificacao": "49", "qualificacao": "Sócio-Administrador", "data_entrada": "20150302",
           "faixa_etaria": "4"},
          {"tipo": "2", "nome": "HERDEIRO SINTETICO", "documento": None, "codigo_qualificacao": "30",
           "qualificacao": "Sócio Menor (Assistido/Representado)", "data_entrada": "20200101"},
          {"tipo": "1", "nome": "HOLDING SINTETICA LTDA", "documento": "11444777000161",
           "codigo_qualificacao": "22", "qualificacao": "Sócio", "data_entrada": "20100105"}]


def empresa(cnpj, nome, porte="03"):
    return {"cnpj": cnpj, "nome_fantasia": nome, "razao_social": nome + " Ltda",
            "municipio": "São Paulo", "uf": "SP", "cnae_descricao": "Metalúrgica", "porte": porte}


def resposta(dados, erro=False, *, stderr=False):
    bruto = json.dumps(dados)
    return subprocess.CompletedProcess([], 2 if erro else 0, "" if stderr else bruto, bruto if stderr else "")


class Prospeccao(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.raiz = Path(temporario.name)
        ambiente = patch.dict(os.environ, {"XDG_DATA_HOME": str(self.raiz / "data"),
                                          "XDG_CONFIG_HOME": str(self.raiz / "config")})
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.pasta = fluxo.pj.dados_orison() / "prospeccao"
        self.oposicao = self.raiz / "config/orison/prospeccao-optout.json"
        self.oposicao.parent.mkdir(parents=True)
        self.chamadas = []
        self.contas = {}
        self.notas = {}
        self.cadastros = [empresa(B, "Forja Leste", "05"), empresa(A, "Metal Ágil"),
                          empresa(C, "Aço Norte")]
        self.casamentos = [{"cnpj": A, "resultado": "CASADO", "id_overture": "overture-a", "confianca": "alta",
                            "fonte_fora_do_contrato": "irrelevante", "site": AT, "telefones": [FONE]},
                           {"cnpj": B, "resultado": "SEM_CASAMENTO"},
                           {"cnpj": C, "resultado": "SEM_CASAMENTO"}]
        self.locais = [{"place_id": "google-b", "nome": "Forja Leste", "municipio": "São Paulo",
                        "uf": "State of São Paulo", "site": BT, "nota_google": 4.9,
                        "quantidade_avaliacoes": 12}]
        self.falhas = {}
        self.apify_status = "RUNNING"
        self.enderecos = {}
        self.socios = SOCIOS
        ficha = patch.object(fluxo.lugares, "cadastro", side_effect=self.cadastro_falso)
        ficha.start()
        self.addCleanup(ficha.stop)
        dublê = patch.object(fluxo.subprocess, "run", side_effect=self.executar_falso)
        dublê.start()
        self.addCleanup(dublê.stop)
        espera = patch.object(fluxo.time, "sleep")
        espera.start()
        self.addCleanup(espera.stop)

    def cadastro_falso(self, caminho, cnpjs):
        self.assertEqual(caminho, fluxo.pj.dados_orison() / "cnpj/cnpj.sqlite")
        fichas = {}
        for c in self.cadastros:
            if c["cnpj"] in cnpjs:
                endereco = self.enderecos.get(c["cnpj"], {"cep": "01010000", "logradouro": "SUL", "numero": "7"})
                fichas[c["cnpj"]] = {"cnpj": c["cnpj"], "razao_social": c["razao_social"],
                                     "nome_fantasia": c["nome_fantasia"], "municipio": "SAO PAULO",
                                     "uf": c["uf"], "tipo_logradouro": "RUA", **endereco}
        return fichas

    def executar_falso(self, comando, **opcoes):
        crm = comando[0] == "secret-run"
        if crm:
            self.assertEqual(comando[:3], ["secret-run", "NOTION_CRM_API_TOKEN", "--"])
            comando = comando[3:]
        etapa, operacao = Path(comando[2]).stem, comando[3]
        args = comando[4:]
        self.assertEqual(crm, etapa == "crm")
        self.assertEqual(opcoes["stdin"], subprocess.DEVNULL)
        self.chamadas.append((etapa, operacao, args))
        falha = self.falhas.get((etapa, operacao, tuple(args))) or self.falhas.get((etapa, operacao))
        if falha:
            return falha
        if (etapa, operacao) == ("cnpj", "buscar"):
            if "--depois" in args:
                depois = args[args.index("--depois") + 1]
                lote = [c for c in sorted(self.cadastros, key=lambda c: c["cnpj"]) if c["cnpj"] > depois]
                return resposta({"resultado": "CONSULTADO", "empresas": lote,
                                 "competencia": "2026-11", "truncado": False})
            return resposta({"resultado": "CONSULTADO", "empresas": self.cadastros,
                             "competencia": "2026-11", "truncado": True})
        if (etapa, operacao) == ("lugares", "casar"):
            return resposta({"resultado": "OK", "atribuicao": {"licenca": "teste"},
                             "casamentos": [item for item in self.casamentos if item["cnpj"] in args]})
        if (etapa, operacao) == ("cnpj", "consultar"):
            cnpj = args[1]
            log = [json.loads(linha) for linha in (self.pasta / "auditoria-quadro.jsonl").read_text().splitlines()]
            self.assertEqual(log[-1]["cnpj"], cnpj, "o audit deve preceder a consulta")
            return resposta({"resultado": "CONSULTADO", "competencia": "2026-11",
                             "cadastro": {"cnpj": cnpj},
                             "socios": self.socios})
        if etapa == "apify":
            dados = {"resultado": "SUCCEEDED", "run_id": "run-1", "custo_real_usd": 0.009, "reserva_usd": 0.02}
            if operacao == "buscar-locais":
                dados["resultado"] = self.apify_status
                if self.apify_status == "CACHE":
                    dados["locais"] = self.locais
                else:
                    dados["custo_real_usd"] = None
            elif operacao == "obter-resultados":
                dados["locais"] = self.locais
            return resposta(dados)
        if etapa == "sites":
            url = args[args.index("--url") + 1]
            host = fluxo.pj.dominio(url)
            return resposta({"resultado": "OK", "site": url, "telefones": [FONE] if url == AT else [],
                             "emails_institucionais": [f"contato@{host}", f"pessoa@{host}", "contato@gmail.com"]})
        if etapa == "crm" and operacao == "anotar-conta":
            cnpj, titulo = args[args.index("--cnpj") + 1], args[args.index("--titulo") + 1]
            arquivo = Path(args[args.index("--arquivo") + 1])
            self.assertEqual(arquivo.stat().st_mode & 0o777, 0o600)
            repetida = self.notas.get(cnpj, (None,))[0] == titulo
            self.notas[cnpj] = (titulo, arquivo.read_text())
            return resposta({"resultado": "JA_ANOTADA" if repetida else "ANOTADA", "conta_id": "crm-" + cnpj,
                             "bloco_id": "bloco-" + cnpj})
        if etapa == "crm":
            self.assertEqual(operacao, "registrar-conta")
            cnpj = args[args.index("--cnpj") + 1]
            estado = "SEM_ALTERACAO" if cnpj in self.contas else "CRIADO"
            self.contas[cnpj] = args
            return resposta({"resultado": estado, "cnpj": cnpj, "id": "crm-" + cnpj})
        self.fail(f"Chamada inesperada {comando}")

    def cli(self, *args, codigo=0):
        saida = io.StringIO()
        with redirect_stdout(saida):
            self.assertEqual(fluxo.main(list(args)), codigo)
        return json.loads(saida.getvalue())

    def montar(self, *args, codigo=0):
        recibo = self.cli("montar", "--cnae", "2511000", "--municipio", "7107", "--uf", "sp",
                          "--limite", "2", *args, codigo=codigo)
        if codigo:
            return recibo
        return recibo, json.loads((self.pasta / (recibo["id"] + ".json")).read_text())

    def fases(self):
        return [(etapa, operacao) for etapa, operacao, _ in self.chamadas]

    def test_encadeamento_completo_e_truncamentos(self):
        recibo, shortlist = self.montar("--orcamento-usd", "0.02")
        self.assertEqual(self.fases(), [("cnpj", "buscar"), ("lugares", "casar"),
                                        ("apify", "buscar-locais"), ("apify", "consultar-execucao"),
                                        ("apify", "obter-resultados"), ("sites", "enriquecer"),
                                        ("sites", "enriquecer"), ("cnpj", "consultar"), ("cnpj", "consultar")])
        self.assertIn("São Paulo", self.chamadas[2][2])
        self.assertIn("Metalúrgica", self.chamadas[2][2])
        self.assertEqual(recibo["apify"]["gasto_usd"], 0.009)
        self.assertEqual(recibo["contagens"]["quadro_consultados"], 2)
        self.assertEqual(recibo["truncamentos"], {"cnpj": True, "apify_possivel": False, "shortlist": True})
        contas = shortlist["candidatos"]
        self.assertEqual([c["cnpj"] for c in contas], [A, B])
        self.assertEqual(contas[0]["emails_institucionais"], ["contato@metal-agil.example"])
        self.assertEqual(contas[1]["apify"]["nota_google"], 4.9)
        self.assertEqual(contas[0]["quadro"]["pessoas_fisicas"][1]["nome"], SOCIO)
        self.assertEqual((self.pasta / (recibo["id"] + ".json")).stat().st_mode & 0o777, 0o600)

    def test_orcamento_zero_sem_apify(self):
        recibo, _ = self.montar()
        self.assertEqual(recibo["apify"]["gasto_usd"], 0)
        self.assertNotIn("apify", [etapa for etapa, _ in self.fases()])

    def test_cache_apify_e_respeito_ao_orcamento(self):
        self.apify_status = "CACHE"
        recibo, _ = self.montar("--orcamento-usd", "0.005")
        self.assertEqual(recibo["apify"]["gasto_usd"], 0)
        self.assertTrue(recibo["truncamentos"]["apify_possivel"])
        self.assertEqual(recibo["apify"]["limite"], 1)
        self.assertEqual([op for etapa, op in self.fases() if etapa == "apify"], ["buscar-locais"])
        self.chamadas.clear()
        erro = self.montar("--orcamento-usd", "0.51", codigo=1)
        self.assertEqual(erro["erro"], "teto_por_execucao")
        self.assertEqual(self.chamadas, [])

    def test_ordenacao_porte_nota_e_cnpj(self):
        comuns = {"site": AT, "emails_institucionais": ["geral@metal-agil.example"],
                  "telefones_contato": [{"numero": FONE, "origem": "publico"}]}
        a = {**comuns, "cnpj": A, "porte": "03", "apify": {"nota_google": 5}}
        b = {**comuns, "cnpj": B, "porte": "05", "apify": {"nota_google": 4}}
        c = {**comuns, "cnpj": C, "porte": "05", "apify": {"nota_google": 4}}
        x = {**comuns, "cnpj": X, "porte": "05"}
        self.assertEqual([c["cnpj"] for c in sorted([x, b, a, c], key=fluxo.ordem)], [C, B, X, A])
        # Desempate por capital_social numérico antes do CNPJ
        b_cap = {**b, "capital_social": 500000.0}
        c_cap = {**c, "capital_social": 100000.0}
        self.assertEqual([item["cnpj"] for item in sorted([c_cap, b_cap], key=fluxo.ordem)], [B, C])

    def test_filtros_v3_faixa_etaria_menor_e_ficha_na_lista_de_ligacao(self):
        self.cadastros[1].update({
            "opcao_pelo_simples": True,
            "capital_social": 250000.0,
            "estabelecimentos_ativos": 3,
        })
        socios_com_menor_faixa = [
            *SOCIOS,
            {"tipo": "2", "nome": "MENOR POR FAIXA ETARIA", "documento": "***999999**",
             "codigo_qualificacao": "22", "qualificacao": "Sócio", "data_entrada": "20210101",
             "faixa_etaria": "1"},
        ]
        self.assertNotIn("MENOR POR FAIXA ETARIA", [s["nome"] for s in fluxo.pessoas_para_ligar(socios_com_menor_faixa)])
        recibo, _ = self.montar(
            "--simples", "s",
            "--capital-min", "100000",
            "--somente-matriz",
            "--incluir-cnae-secundario",
            "--natureza-juridica", "2062",
        )
        busca_args = self.chamadas[0][2]
        for esperado in ("--simples", "s", "--capital-min", "100000", "--somente-matriz",
                         "--incluir-cnae-secundario", "--natureza-juridica", "2062"):
            self.assertIn(esperado, busca_args)
        texto = Path(recibo["lista_ligacao"]["arquivo"]).read_text()
        self.assertIn("Simples Nacional, capital R$ 250.000,00, 3 estabelecimentos ativos", texto)

    def test_apify_ambiguidade_e_uf_divergente(self):
        self.cadastros.append(empresa(X, "Forja Leste"))
        self.casamentos.append({"cnpj": X, "resultado": "SEM_CASAMENTO"})
        self.locais.append({"place_id": "google-a", "nome": "Metal Ágil", "municipio": "São Paulo",
                            "uf": "Amazonas", "nota_google": 5})
        _, shortlist = self.montar("--orcamento-usd", "0.02")
        a, b = shortlist["candidatos"]
        self.assertNotIn("apify", a)
        self.assertEqual(b["falhas"]["apify"], "casamento_ambiguo")
        self.assertNotIn("apify", b)

    def test_apify_casa_por_prefixo_com_endereco_e_exige_prova(self):
        self.locais += [{"place_id": "google-c", "nome": "Aço Norte Industrial", "municipio": "São Paulo",
                         "uf": "SP", "cep": "01010-000", "endereco": "Rua Sul, 7 - Centro", "nota_google": 4.1},
                        {"place_id": "google-x", "nome": "Metal Ágil Usinagem", "municipio": "São Paulo",
                         "uf": "SP", "cep": "04000-000", "endereco": "Av. Norte, 1", "nota_google": 3.0}]
        self.enderecos[A] = {"cep": "02020000", "logradouro": "LESTE", "numero": "9"}
        _, shortlist = self.montar("--orcamento-usd", "0.02", "--limite", "3")
        por_cnpj = {c["cnpj"]: c for c in shortlist["candidatos"]}
        self.assertEqual(por_cnpj[C]["apify"]["place_id"], "google-c")
        self.assertEqual(por_cnpj[B]["apify"]["place_id"], "google-b")
        self.assertNotIn("apify", por_cnpj[A])

    def test_telefones_de_contato_por_origem_crm_e_oposicao(self):
        proprio_c, contador = "+551160006000", "+551150005000"
        self.cadastros[1]["telefones_receita"] = [
            {"numero": FONE, "empresas_no_numero": 1, "compartilhado": False},
            {"numero": contador, "empresas_no_numero": 37, "compartilhado": True}]
        self.cadastros[2]["telefones_receita"] = [
            {"numero": proprio_c, "empresas_no_numero": 1, "compartilhado": False}]
        recibo, shortlist = self.montar("--limite", "3")
        por_cnpj = {c["cnpj"]: c for c in shortlist["candidatos"]}
        self.assertEqual(por_cnpj[A]["telefones_contato"], [
            {"numero": FONE, "origem": "receita_e_publico"}])
        self.assertEqual(por_cnpj[A]["telefones_crm"], [FONE])
        self.assertEqual(por_cnpj[C]["telefones_contato"], [{"numero": proprio_c, "origem": "receita"}])
        self.cli("registrar", recibo["id"])
        self.assertEqual(self.contas[C][-2:], ["--telefone", proprio_c])
        self.assertNotIn(contador, json.dumps(self.contas))
        # Contador em oposição sai só da lista; número próprio suprime a empresa.
        self.oposicao.write_text(json.dumps({"telefones": [contador, proprio_c]}))
        _, shortlist = self.montar("--limite", "3", "--repetir")
        por_cnpj = {c["cnpj"]: c for c in shortlist["candidatos"]}
        self.assertNotIn(C, por_cnpj)
        self.assertEqual(por_cnpj[A]["telefones_contato"], [{"numero": FONE, "origem": "receita_e_publico"}])

    def test_telefone_do_google_vai_ao_crm_e_a_lista(self):
        google = "+5511912345678"
        self.locais[0]["telefones"] = [google]
        recibo, shortlist = self.montar("--orcamento-usd", "0.02")
        forja = next(c for c in shortlist["candidatos"] if c["cnpj"] == B)
        self.assertEqual(forja["telefones_contato"], [{"numero": google, "origem": "google"}])
        self.assertEqual(forja["telefones_crm"], [google])
        self.assertEqual(self.cli("registrar", recibo["id"])["resultado"], "REGISTRADO")
        self.assertEqual(self.contas[B][-2:], ["--telefone", google])
        self.assertIn("- Ligar: (11) 91234-5678, celular, Google\n",
                      Path(recibo["lista_ligacao"]["arquivo"]).read_text())

    def test_compartilhado_bloqueia_numero_do_google_e_da_overture_antes_da_prioridade(self):
        contador, google = "+551133334444", "+5511912345678"
        marcador = {"numero": contador, "empresas_no_numero": 5, "compartilhado": True}
        self.cadastros[0]["telefones_receita"] = [marcador]
        self.cadastros[1]["telefones_receita"] = [marcador]
        self.casamentos[0]["telefones"] = [contador]
        self.locais[0]["telefones"] = ["(11) 3333-4444", google]
        recibo, shortlist = self.montar("--orcamento-usd", "0.02")
        por_cnpj = {c["cnpj"]: c for c in shortlist["candidatos"]}
        for documento, seguro, origem in ((A, FONE, "publico"), (B, google, "google")):
            candidato = por_cnpj[documento]
            self.assertEqual(candidato["telefones_contato"], [{"numero": seguro, "origem": origem}])
            self.assertEqual(candidato["telefones_crm"], [seguro])
            # Shortlist anterior podia ter dado prioridade à fonte pública.
            candidato["telefones_crm"].insert(0, "(11) 3333-4444")
            candidato["telefones_contato"].insert(0, {"numero": contador, "origem": "google"})
        fluxo.salvar(self.pasta, recibo["id"], shortlist)
        lista = self.cli("ligacoes", recibo["id"])
        self.assertNotIn("3333-4444", Path(lista["arquivo"]).read_text())
        self.assertEqual(self.cli("registrar", recibo["id"])["resultado"], "REGISTRADO")
        self.assertEqual(self.contas[A][-2:], ["--telefone", FONE])
        self.assertEqual(self.contas[B][-2:], ["--telefone", google])

    def test_lista_rotula_so_estados_conhecidos_do_simples(self):
        self.cadastros[0].update({"opcao_pelo_simples": False, "telefones_receita": [
            {"numero": "+5511987654321", "empresas_no_numero": 1, "compartilhado": False}]})
        self.cadastros[1]["opcao_pelo_simples"] = None
        recibo, _ = self.montar()
        linhas = Path(recibo["lista_ligacao"]["arquivo"]).read_text().splitlines()
        empresas = [linha for linha in linhas if linha.startswith("- Empresa:")]
        self.assertEqual(len(empresas), 2)
        por_nome = dict(zip((linha.split(": ", 1)[1].split(", CNPJ")[0] for linha in empresas), empresas))
        self.assertNotIn("Simples", por_nome["Metal Ágil Ltda"])
        self.assertIn("não optante pelo Simples", por_nome["Forja Leste Ltda"])
        self.assertNotIn("regime regular", "\n".join(empresas))

    def test_quadro_projeta_so_indicacoes_sem_documento_faixa_ou_dados_de_excluidos(self):
        gestor = SOCIOS[1]
        self.socios = [
            *SOCIOS,
            {**gestor, "nome": "FAIXA UM", "faixa_etaria": "1"},
            {**SOCIOS[0], "nome": "FAIXA DOIS", "data_entrada": "20210105", "faixa_etaria": "2"},
            {**SOCIOS[0], "nome": "FAIXA AUSENTE", "data_entrada": "20210106", "faixa_etaria": None},
            {**gestor, "nome": "INCAPAZ", "codigo_qualificacao": "58"},
            {**gestor, "nome": "GESTORA ANTIGA", "data_entrada": "20110101", "faixa_etaria": "3",
             "faixa_etaria_descricao": "21 a 30 anos", "pais_descricao": "Brasil"},
            {**SOCIOS[0], "nome": "QUARTO NOME", "data_entrada": "20200105"},
        ]
        recibo, shortlist = self.montar()
        quadro = shortlist["candidatos"][0]["quadro"]
        pessoas = quadro["pessoas_fisicas"]
        self.assertEqual([p["nome"] for p in pessoas], ["GESTORA ANTIGA", gestor["nome"], SOCIO])
        self.assertEqual(quadro["outras_pessoas_fisicas"], 3)
        self.assertEqual(set(pessoas[0]), {"nome", "codigo_qualificacao", "qualificacao", "ano_entrada"})
        self.assertEqual(pessoas[0]["ano_entrada"], "2011")
        bruto = json.dumps(shortlist)
        for proibido in ("***", "documento", "faixa_etaria", "pais_descricao", "FAIXA", "INCAPAZ", "QUARTO NOME"):
            self.assertNotIn(proibido, bruto)
        texto = Path(recibo["lista_ligacao"]["arquivo"]).read_text()
        self.assertIn("Gestora Antiga (Sócio-Administrador desde 2011); Gestora Sintetica", texto)
        self.assertIn("Pessoa Sintética do Quadro (Sócio desde 2010); mais 3", texto)
        self.cli("registrar", recibo["id"])
        self.assertNotIn("GESTORA ANTIGA", json.dumps(self.contas))
        self.assertNotIn("Gestora Antiga", json.dumps(self.contas))

    def test_quadro_v2_sem_faixa_etaria_indica_pela_qualificacao(self):
        # A base v2 não traz faixa etária: a qualificação de menor ou incapaz decide.
        estrangeiro = {**SOCIOS[0], "tipo": "3", "nome": "SOCIO ESTRANGEIRO", "documento": None,
                       "data_entrada": "20230101"}
        self.socios = [{**s, "faixa_etaria": None} for s in [*SOCIOS, estrangeiro]]
        recibo, shortlist = self.montar()
        quadro = shortlist["candidatos"][0]["quadro"]
        self.assertEqual([p["nome"] for p in quadro["pessoas_fisicas"]],
                         [SOCIOS[1]["nome"], SOCIO, "SOCIO ESTRANGEIRO"])
        self.assertEqual(quadro["pessoas_juridicas"], [SOCIOS[-1]["nome"]])
        arquivo = Path(recibo["lista_ligacao"]["arquivo"])
        self.assertIn("Gestora Sintetica", arquivo.read_text())
        self.assertNotIn("HERDEIRO", json.dumps(shortlist))
        shortlist["candidatos"][0]["quadro"] = {"socios": self.socios}
        fluxo.salvar(self.pasta, recibo["id"], shortlist)
        self.cli("ligacoes", recibo["id"])
        self.assertIn("Gestora Sintetica", arquivo.read_text())
        self.assertNotIn("Herdeiro", arquivo.read_text())

    def test_lista_de_ligacao_com_decisores_numeros_e_oposicao(self):
        celular, contador = "+5511987654321", "+551133334444"
        self.cadastros[0]["telefones_receita"] = [
            {"numero": celular, "empresas_no_numero": 1, "compartilhado": False},
            {"numero": contador, "empresas_no_numero": 7, "compartilhado": True}]
        self.cadastros[2]["telefones_receita"] = [
            {"numero": "+551155556666", "empresas_no_numero": 92, "compartilhado": True}]
        recibo, _ = self.montar("--limite", "3")
        lista = recibo["lista_ligacao"]
        arquivo = Path(lista.pop("arquivo"))
        self.assertEqual(lista, {"contas": 3, "ligaveis": 2, "com_decisor": 2, "oposicao": 0})
        self.assertEqual((arquivo.parent, arquivo.stat().st_mode & 0o777), (self.pasta, 0o600))
        texto = arquivo.read_text()
        self.assertIn("- Ligar: (11) 3000-1234, fixo, site ou Overture\n", texto)
        self.assertIn("- Ligar: (11) 98765-4321, celular, Receita\n", texto)
        self.assertIn("- Pedir por: Gestora Sintetica da Silva (Sócio-Administrador desde 2015); "
                      "Pessoa Sintética do Quadro (Sócio desde 2010)\n", texto)
        self.assertIn("- Sócia pessoa jurídica: HOLDING SINTETICA LTDA\n", texto)
        self.assertIn("- Aço Norte, CNPJ 04.252.011/0001-10; só número compartilhado (em 92 empresas)\n", texto)
        for ausente in ("HERDEIRO", "Herdeiro", "3333-4444", "5555-6666", "***"):
            self.assertNotIn(ausente, texto)
        # Pedido de não contato registrado por comando sai da lista regerada.
        self.assertEqual(self.cli("opor", "--telefone", "(11) 98765-4321"),
                         {"resultado": "REGISTRADO", "chave": "telefones", "valor": celular})
        self.assertEqual(self.cli("opor", "--telefone", celular)["resultado"], "JA_CONSTAVA")
        self.assertEqual(self.cli("opor", "--telefone", "123", codigo=1)["erro"], "valor_de_oposicao_invalido")
        self.assertEqual(self.oposicao.stat().st_mode & 0o777, 0o600)
        regerada = self.cli("ligacoes", recibo["id"])
        self.assertEqual(regerada["contagens"], {"contas": 2, "ligaveis": 1, "com_decisor": 1, "oposicao": 1})
        self.assertNotIn("98765", arquivo.read_text())

    def test_conta_ja_listada_fica_de_fora_salvo_repetir(self):
        self.cadastros.sort(key=lambda c: c["cnpj"])
        _, primeira = self.montar()
        self.assertEqual([c["cnpj"] for c in primeira["candidatos"]], [A, B])
        self.chamadas.clear()
        recibo, segunda = self.montar()
        self.assertEqual([c["cnpj"] for c in segunda["candidatos"]], [C])
        self.assertEqual(recibo["contagens"]["ja_listados"], 2)
        self.assertFalse(recibo["truncamentos"]["cnpj"])
        buscas = [args for etapa, op, args in self.chamadas if (etapa, op) == ("cnpj", "buscar")]
        self.assertEqual([busca[-2:] for busca in buscas], [["--uf", "SP"], ["--depois", A]])
        _, terceira = self.montar("--repetir")
        self.assertEqual([c["cnpj"] for c in terceira["candidatos"]], [A, B])

    def test_oposicao_antes_de_enriquecer_e_antes_do_crm(self):
        self.cadastros.append(empresa(X, "Empresa omitida pela Overture"))
        self.oposicao.write_text(json.dumps({"cnpjs": [C]}))
        recibo, shortlist = self.montar("--orcamento-usd", "0.02")
        self.assertEqual(recibo["contagens"]["oposicao"], 2)
        self.assertNotIn(C, self.chamadas[1][2])
        self.assertNotIn(X, [c["cnpj"] for c in shortlist["candidatos"]])
        self.oposicao.write_text(json.dumps({"dominios": [BT], "telefones": [FONE]}))
        crm = self.cli("registrar", recibo["id"])
        self.assertEqual([c["resultado"] for c in crm["contas"]], ["SUPRIMIDO", "SUPRIMIDO"])
        self.assertEqual(self.contas, {})

    def test_oposicao_de_dominio_antes_do_site_e_de_telefone_antes_do_quadro(self):
        self.casamentos.append({"cnpj": X, "resultado": "CASADO", "site": XT})
        self.cadastros.append(empresa(X, "Empresa excluída"))
        self.casamentos[0]["telefones"] = []
        self.oposicao.write_text(json.dumps({"dominios": [XT], "telefones": [FONE]}))
        recibo, shortlist = self.montar()
        self.assertEqual(recibo["contagens"]["oposicao"], 2)
        self.assertEqual([c["cnpj"] for c in shortlist["candidatos"]], [B, C])
        sites = [args for etapa, _, args in self.chamadas if etapa == "sites"]
        self.assertEqual(sites, [["--url", AT, "--cnpj", A]])

    def test_falhas_de_site_e_quadro_isoladas(self):
        self.falhas[("sites", "enriquecer", ("--url", AT, "--cnpj", A))] = resposta(
            {"erro": "robots_bloqueou", "diagnostico": SOCIO}, erro=True, stderr=True)
        self.falhas[("cnpj", "consultar", ("--cnpj", A))] = resposta(
            {"resultado": "FALHOU", "erro": "cnpj_ausente_no_recorte_local"}, erro=True)
        recibo, shortlist = self.montar()
        self.assertEqual(recibo["contagens"]["quadro_consultados"], 1)
        candidato = next(c for c in shortlist["candidatos"] if c["cnpj"] == A)
        self.assertEqual(candidato["falhas"], {"sites": "robots_bloqueou",
                                               "quadro": "cnpj_ausente_no_recorte_local"})

    def test_falha_de_base_local_em_stdout(self):
        self.falhas[("cnpj", "buscar")] = resposta({"resultado": "FALHOU", "erro": "base_local_ausente"}, erro=True)
        erro = self.montar(codigo=1)
        self.assertEqual(erro, {"resultado": "FALHOU", "erro": "base_local_ausente", "etapa": "cnpj"})
        self.assertEqual(self.fases(), [("cnpj", "buscar")])

    def test_filtro_simples_v2_retorna_motivo_de_recarga_sem_continuar(self):
        codigo = "esquema_simples_ausente_recarregue_a_base"
        self.falhas[("cnpj", "buscar")] = resposta({"resultado": "FALHOU", "erro": codigo}, erro=True)
        for filtro in ("s", "n"):
            self.chamadas.clear()
            erro = self.montar("--simples", filtro, codigo=1)
            self.assertEqual(erro, {"resultado": "FALHOU", "erro": codigo, "etapa": "cnpj"})
            self.assertEqual(self.fases(), [("cnpj", "buscar")])
            self.assertFalse(self.pasta.exists())

    def test_falha_de_guarda_em_stderr(self):
        self.falhas[("apify", "buscar-locais")] = resposta({"erro": "guarda_recusou"}, erro=True, stderr=True)
        erro = self.montar("--orcamento-usd", "0.02", codigo=1)
        self.assertEqual(erro, {"resultado": "FALHOU", "erro": "guarda_recusou", "etapa": "apify"})
        self.assertFalse(self.pasta.exists())
        self.assertEqual(self.fases()[-1], ("apify", "buscar-locais"))

    def test_crm_idempotente_com_apenas_contas_e_auditoria_sem_socios(self):
        recibo, _ = self.montar("--orcamento-usd", "0.02")
        primeiro = self.cli("registrar", recibo["id"])
        segundo = self.cli("registrar", recibo["id"])
        self.assertEqual(primeiro["resultado"], "REGISTRADO")
        self.assertEqual([c["resultado"] for c in primeiro["contas"]], ["CRIADO", "CRIADO"])
        self.assertEqual([c["resultado"] for c in segundo["contas"]], ["SEM_ALTERACAO", "SEM_ALTERACAO"])
        self.assertEqual(primeiro["contas"][0]["lacunas"], {})
        self.assertEqual(self.contas[A], ["--cnpj", A, "--nome=Metal Ágil", "--site", AT, "--telefone", FONE])
        self.assertEqual(self.contas[B], ["--cnpj", B, "--nome=Forja Leste", "--site", BT,
                                         "--google-place-id", "google-b"])
        arquivo = self.pasta / "auditoria-quadro.jsonl"
        bruto = arquivo.read_text()
        self.assertEqual(arquivo.stat().st_mode & 0o777, 0o600)
        self.assertNotIn(SOCIO, bruto)
        self.assertNotIn("123456**", bruto)
        for linha in bruto.splitlines():
            entrada = json.loads(linha)
            self.assertEqual(set(entrada), {"id", "cnpj", "finalidade", "fonte", "data"})
            self.assertEqual(entrada["id"], recibo["id"])
            self.assertEqual(entrada["finalidade"], fluxo.FINALIDADE)
        self.assertNotIn(SOCIO, json.dumps(self.contas))
        self.assertNotIn("123456**", json.dumps(self.contas))
        self.assertEqual([c.get("quadro") for c in primeiro["contas"]], ["ANOTADA", "ANOTADA"])
        self.assertEqual([c.get("quadro") for c in segundo["contas"]], ["JA_ANOTADA", "JA_ANOTADA"])
        titulo, nota = self.notas[A]
        self.assertEqual(titulo, "Quadro proprietário · Receita 2026-11")
        self.assertIn("- Gestora Sintetica da Silva, Sócio-Administrador, desde 2015", nota)
        self.assertIn("## Sócias pessoas jurídicas", nota)
        for proibido in ("***", "123456", "faixa_etaria", "Herdeiro", "HERDEIRO"):
            self.assertNotIn(proibido, nota)
        self.assertEqual(list(self.pasta.glob(".quadro-*")), [])
        self.assertGreater(len(fluxo.crm.note_blocks("Quadro", self.escrever_nota(nota))), 1)

    def escrever_nota(self, texto):
        arquivo = self.raiz / "nota.md"
        arquivo.write_text(texto)
        return arquivo

    def test_crm_erro_individual_e_falha_de_ambiente(self):
        recibo, _ = self.montar()
        args_a = ("--cnpj", A, "--nome=Metal Ágil", "--site", AT, "--telefone", FONE)
        args_seguinte = ("--cnpj", B, "--nome=Forja Leste")
        self.falhas[("crm", "registrar-conta", args_a)] = resposta(
            {"resultado": "INDETERMINADO", "erro": "escrita_indeterminada"}, erro=True)
        resultado = self.cli("registrar", recibo["id"])
        self.assertEqual(resultado["contas"][0]["erro"], "escrita_indeterminada")
        self.assertEqual(resultado["contas"][1]["resultado"], "CRIADO")
        self.falhas[("crm", "registrar-conta", args_seguinte)] = resposta(
            {"resultado": "FALHOU", "erro": "fonte_fora_do_escopo"}, erro=True)
        erro = self.cli("registrar", recibo["id"], codigo=1)
        self.assertEqual(erro["erro"], "fonte_fora_do_escopo")
        self.assertEqual(len(erro["contas"]), 1)

    def test_contrato_real_crm_aceita_telefone_em_contas(self):
        args = fluxo.crm.cli(["registrar-conta", "--cnpj", A, "--nome", "Metal Ágil", "--telefone", FONE])
        self.assertEqual(args.telefone, FONE)


if __name__ == "__main__":
    unittest.main()
