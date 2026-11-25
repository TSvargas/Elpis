#!/usr/bin/env python3
"""Calcula o valor do problema por cadeia causal e reconcilia snapshots.

Uso (python3 scripts/comercial/calcular-valor-problema.py):
  hipoteses [--cnae CODIGO ...] [--area AREA] [--sintoma TEXTO] [--json]
  esqueleto --cadeia ID [--cadeia ID ...] --conta NOME --momento MOMENTO
            [--data AAAA-MM-DD]
  calcular SNAPSHOT [--json]
  reconciliar ANTES DEPOIS [--json]

Somente leitura, sem rede nem segredo. Não grava arquivos: esqueleto imprime
YAML em stdout. O condutor grava o snapshot em ~/.local/share/orison/valor/,
fora do git, com permissão 0600. A redução opcional fica na linha, em reducao,
com faixa ou valor e procedência. No checkpoint, limiar fica na raiz do
snapshot e identifica a métrica pela variável. A opção global --catalogo
ARQUIVO precede o subcomando. Reconciliar usa as definições dos snapshots.
Não define preço, captura ou threshold nem valida outcome.
"""

from __future__ import annotations

import argparse
from datetime import date
from decimal import MAX_PREC, Decimal, DecimalException, ROUND_HALF_UP, localcontext
import json
from math import prod
import operator
from pathlib import Path
import re
import sys
import unicodedata

import yaml


CATALOGO = (Path(__file__).resolve().parents[2] / "kb/comercial/valor-do-problema"
            / "references/cadeias-causais.yaml")
MOMENTOS = ("pos-reuniao", "checkpoint", "resultado")
PROCEDENCIAS = ("assumida", "referencia", "declarada", "medida")
CLASSES = ("perda", "horas")
PERIODOS = {"mes": ("mês", 12), "trimestre": ("trimestre", 4), "ano": ("ano", 1)}
OPERADORES = {"<=": operator.le, ">=": operator.ge, "<": operator.lt, ">": operator.gt}
EXTREMOS = ("provavel", "min", "max")
VALORES = ("base", "minimo", "maximo")
ID = r"[a-z0-9]+(?:-[a-z0-9]+)*"
VARIAVEL = r"[a-z_][a-z0-9_]*"
CNAE = r"[0-9]{2,7}"


class EntradaInvalida(ValueError):
    pass


class DecimalSafeLoader(yaml.SafeLoader):
    def construir_decimal(self, no):
        valor = self.construct_scalar(no).replace("_", "")
        try:
            if ":" in valor:
                # Preserve a notação sexagesimal do SafeLoader sem passar por float.
                sinal = "-" if valor.startswith("-") else ""
                inteiro, ponto, fracao = valor.lstrip("+-").partition(".")
                segundos = 0
                for parte in inteiro.split(":"):
                    segundos = segundos * 60 + int(parte)
                valor = f"{sinal}{segundos}{ponto}{fracao}"
            numero = Decimal(valor)
        except (DecimalException, ValueError):
            numero = None
        if numero is None or not numero.is_finite():
            raise yaml.constructor.ConstructorError(
                None, None, "esperado número YAML finito", no.start_mark
            )
        return numero


DecimalSafeLoader.add_constructor("tag:yaml.org,2002:float", DecimalSafeLoader.construir_decimal)


def mapa(valor, campo):
    if not isinstance(valor, dict):
        raise EntradaInvalida(f"{campo}: esperado mapa YAML")
    return valor


def lista(valor, campo, minimo=1):
    if not isinstance(valor, list) or len(valor) < minimo:
        raise EntradaInvalida(f"{campo}: esperada lista com ao menos {minimo} item(ns)")
    return valor


def texto(valor, campo, padrao=None):
    if not isinstance(valor, str) or not valor.strip():
        raise EntradaInvalida(f"{campo}: esperado texto não vazio")
    if padrao and not re.fullmatch(padrao, valor):
        raise EntradaInvalida(f"{campo}: formato inválido ({valor})")
    return valor


def escolha(valor, campo, opcoes):
    if texto(valor, campo) not in opcoes:
        raise EntradaInvalida(f"{campo}: use {', '.join(opcoes)}")
    return valor


def numero(valor, campo, fracao=False):
    if isinstance(valor, bool) or not isinstance(valor, (str, int, float, Decimal)):
        raise EntradaInvalida(f"{campo}: esperado número")
    try:
        valor = Decimal(str(valor))
    except DecimalException:
        raise EntradaInvalida(f"{campo}: esperado número com ponto decimal") from None
    if not valor.is_finite() or valor < 0:
        raise EntradaInvalida(f"{campo}: esperado número finito e não negativo")
    if fracao and valor > 1:
        raise EntradaInvalida(f"{campo}: fração fora de 0 a 1")
    return valor if valor else Decimal(0)


def data_iso(valor, campo):
    if type(valor) is date:
        return valor
    if isinstance(valor, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valor):
        try:
            return date.fromisoformat(valor)
        except ValueError:
            pass
    raise EntradaInvalida(f"{campo}: esperada data válida AAAA-MM-DD")


def indexar(itens, campo, chave, padrao=ID):
    resultado = {}
    for item in lista(itens, campo):
        id_item = texto(mapa(item, campo).get(chave), f"{campo}.{chave}", padrao)
        if id_item in resultado:
            raise EntradaInvalida(f"{campo}: id repetido ({id_item})")
        resultado[id_item] = item
    return resultado


def validar_definicao(cadeia, campo):
    metrica = texto(cadeia.get("metrica"), f"{campo}.metrica", VARIAVEL)
    linhas = indexar(cadeia.get("linhas"), f"{campo}.linhas", "id")
    for id_linha, linha in linhas.items():
        chave = f"{campo}.{id_linha}"
        escolha(linha.get("classe"), f"{chave}.classe", CLASSES)
        escolha(linha.get("periodo"), f"{chave}.periodo", PERIODOS)
        fatores = lista(linha.get("fatores"), f"{chave}.fatores")
        for fator in fatores:
            texto(fator, f"{chave}.fatores", VARIAVEL)
        if len(fatores) > 8 or len(fatores) != len(set(fatores)):
            raise EntradaInvalida(f"{chave}.fatores: use 1 a 8 variáveis sem repetição")
        if metrica not in fatores:
            raise EntradaInvalida(f"{chave}: métrica {metrica} fora da linha")
    return linhas


def validar_catalogo(dados):
    cadeias = indexar(mapa(dados, "catálogo").get("cadeias"), "catálogo.cadeias", "id")
    for id_cadeia, cadeia in cadeias.items():
        for campo in ("nome", "area", "decisao", "cadeia", "metodo_baseline", "origem"):
            texto(cadeia.get(campo), f"{id_cadeia}.{campo}")
        for campo in ("sintomas", "confundidores"):
            chave = f"{id_cadeia}.{campo}"
            for item in lista(cadeia.get(campo), chave, minimo=0 if campo == "confundidores" else 1):
                texto(item, chave)
        campo_cnae = f"{id_cadeia}.cnae"
        cnaes = [
            texto(str(cnae) if type(cnae) is int else cnae, campo_cnae, rf"\*|{CNAE}")
            for cnae in lista(cadeia.get("cnae"), campo_cnae)
        ]
        cadeias[id_cadeia] = {**cadeia, "cnae": cnaes}
        numero(cadeia.get("confianca"), f"{id_cadeia}.confianca", fracao=True)
        variaveis = mapa(cadeia.get("variaveis"), f"{id_cadeia}.variaveis")
        for fator, variavel in variaveis.items():
            texto(fator, f"{id_cadeia}.variaveis", VARIAVEL)
            chave = f"{id_cadeia}.{fator}"
            for campo in ("nome", "unidade", "pergunta", "baseline"):
                texto(mapa(variavel, chave).get(campo), f"{chave}.{campo}")
        for id_linha, linha in validar_definicao(cadeia, id_cadeia).items():
            for fator in linha["fatores"]:
                if fator not in variaveis:
                    raise EntradaInvalida(f"{id_cadeia}.{id_linha}: fator não declarado ({fator})")
    return cadeias


def validar_variavel(dados, campo, momento, fracao=False, *, live=None):
    tem_valor = dados.get("valor") is not None
    tem_faixa = any(dados.get(extremo) is not None for extremo in EXTREMOS)
    if tem_valor and tem_faixa:
        raise EntradaInvalida(f"{campo}: declare valor ou faixa, sem combinar os dois")
    if tem_valor:
        valor = numero(dados["valor"], f"{campo}.valor", fracao)
        provavel = minimo = maximo = valor
    else:
        provavel, minimo, maximo = (
            numero(dados.get(extremo), f"{campo}.{extremo}", fracao)
            for extremo in EXTREMOS
        )
    if not minimo <= provavel <= maximo:
        raise EntradaInvalida(f"{campo}: esperado mínimo ≤ provável ≤ máximo")

    procedencia = escolha(dados.get("procedencia"), f"{campo}.procedencia", PROCEDENCIAS)
    if procedencia != "assumida":
        texto(dados.get("fonte"), f"{campo}.fonte")
    janela = None
    if procedencia == "medida":
        if momento == "pos-reuniao":
            raise EntradaInvalida(f"{campo}: procedência medida recusada em pos-reuniao")
        intervalo = mapa(dados.get("janela"), f"{campo}.janela")
        inicio = data_iso(intervalo.get("inicio"), f"{campo}.janela.inicio")
        fim = data_iso(intervalo.get("fim"), f"{campo}.janela.fim")
        if inicio > fim:
            raise EntradaInvalida(f"{campo}.janela: início posterior ao fim")
        janela = {"inicio": inicio, "fim": fim}
    antes_do_live = janela is not None and live is not None and janela["inicio"] < live
    return dict(zip(EXTREMOS, (provavel, minimo, maximo)),
                procedencia=procedencia, janela=janela, antes_do_live=antes_do_live)


def validar_limiar(dados, momento, cadeias):
    if dados is None:
        return None
    if momento != "checkpoint":
        raise EntradaInvalida("limiar: permitido apenas no checkpoint")
    dados = mapa(dados, "limiar")
    variavel = texto(dados.get("variavel"), "limiar.variavel", VARIAVEL)
    candidatas = [id_cadeia for id_cadeia, cadeia in cadeias.items()
                  if cadeia["metrica"] == variavel]
    if len(candidatas) != 1:
        raise EntradaInvalida("limiar.variavel: deve identificar a métrica de uma única cadeia")
    id_cadeia, = candidatas
    unidade = cadeias[id_cadeia]["unidades"].get(variavel)
    return {
        "cadeia": id_cadeia,
        "variavel": variavel,
        "operador": escolha(dados.get("operador"), "limiar.operador", OPERADORES),
        "valor": numero(dados.get("valor"), "limiar.valor", fracao=unidade == "fração"),
        "acordado_em": data_iso(dados.get("acordado_em"), "limiar.acordado_em"),
        "por": texto(dados.get("por"), "limiar.por"),
    }


def validar_snapshot(dados):
    dados = mapa(dados, "snapshot")
    conta = texto(dados.get("conta"), "conta")
    momento = escolha(dados.get("momento"), "momento", MOMENTOS)
    data = data_iso(dados.get("data"), "data")
    ficticios = dados.get("dados_ficticios", False)
    if not isinstance(ficticios, bool):
        raise EntradaInvalida("dados_ficticios: esperado booleano")
    live = dados.get("live_em")
    if momento == "resultado" or live is not None:
        live = data_iso(live, "live_em")
    live_resultado = live if momento == "resultado" else None

    cadeias = {}
    for id_cadeia, cadeia in indexar(dados.get("cadeias"), "snapshot.cadeias", "cadeia").items():
        linhas = {}
        for id_linha, linha in validar_definicao(cadeia, id_cadeia).items():
            reducao = linha.get("reducao")
            if reducao is not None:
                campo = f"{id_cadeia}.{id_linha}.reducao"
                reducao = validar_variavel(mapa(reducao, campo), campo, momento, fracao=True)
            linhas[id_linha] = {**linha, "reducao": reducao}

        evidencias, unidades = {}, {}
        for fator, variavel in mapa(cadeia.get("variaveis"), f"{id_cadeia}.variaveis").items():
            texto(fator, f"{id_cadeia}.variaveis", VARIAVEL)
            if variavel is None:
                continue
            campo = f"{id_cadeia}.{fator}"
            variavel = mapa(variavel, campo)
            unidade = texto(variavel.get("unidade"), f"{campo}.unidade")
            unidades[fator] = unidade
            if any(variavel.get(chave) is not None for chave in ("valor", *EXTREMOS)):
                evidencias[fator] = validar_variavel(
                    variavel, campo, momento, unidade == "fração", live=live_resultado
                )
        cadeias[id_cadeia] = {"metrica": cadeia["metrica"], "linhas": linhas,
                             "evidencias": evidencias, "unidades": unidades}

    return {"conta": conta, "momento": momento, "data": data, "dados_ficticios": ficticios,
            "live_em": live, "cadeias": cadeias,
            "limiar": validar_limiar(dados.get("limiar"), momento, cadeias)}


def ler_yaml(caminho):
    try:
        return yaml.load(Path(caminho).read_text(encoding="utf-8"), Loader=DecimalSafeLoader)
    except (OSError, UnicodeError, yaml.YAMLError, ValueError) as exc:
        raise EntradaInvalida(f"{caminho}: {exc}") from None


def normalizar(texto):
    return "".join(letra for letra in unicodedata.normalize("NFD", texto.casefold())
                   if not unicodedata.combining(letra))


def hipoteses(catalogo, cnaes, area, sintoma):
    if not cnaes and area is None and sintoma is None:
        raise EntradaInvalida("hipoteses: informe ao menos um filtro")
    for cnae in cnaes:
        texto(cnae, "--cnae", CNAE)
    if area is not None:
        area = normalizar(texto(area, "--area").strip())
    if sintoma is not None:
        sintoma = normalizar(texto(sintoma, "--sintoma").strip())

    candidatas = []
    for id_cadeia, cadeia in catalogo.items():
        if area is not None and area != normalizar(cadeia["area"]):
            continue
        if sintoma is not None and not any(
            sintoma in normalizar(trecho) for trecho in [*cadeia["sintomas"], cadeia["cadeia"]]
        ):
            continue
        prefixo = max((len(p) for p in cadeia["cnae"] if p != "*"
                       and any(cnae.startswith(p) for cnae in cnaes)), default=0)
        transversal = "*" in cadeia["cnae"]
        if cnaes and not prefixo and not transversal:
            continue
        candidatas.append((-prefixo, transversal, id_cadeia))
    return [{
        "id": id_cadeia, "nome": catalogo[id_cadeia]["nome"],
        "decisao": catalogo[id_cadeia]["decisao"], "sintomas": catalogo[id_cadeia]["sintomas"],
        "perguntas": {fator: variavel["pergunta"]
                      for fator, variavel in catalogo[id_cadeia]["variaveis"].items()},
        "confianca": float(catalogo[id_cadeia]["confianca"]),
    } for _, _, id_cadeia in sorted(candidatas)]


def esqueleto(catalogo, ids, conta, momento, data):
    cabecalho = {"conta": texto(conta, "conta"), "momento": momento, "data": data,
                 "dados_ficticios": False}
    if momento == "resultado":
        cabecalho["live_em"] = None
    if momento == "checkpoint":
        cabecalho["limiar"] = None
    saida = [yaml.safe_dump(cabecalho, allow_unicode=True, sort_keys=False).rstrip(), "cadeias:"]
    for id_cadeia in ids:
        if id_cadeia not in catalogo:
            raise EntradaInvalida(f"esqueleto: cadeia desconhecida ({id_cadeia})")
    if len(ids) != len(set(ids)):
        raise EntradaInvalida("esqueleto: cadeia repetida")
    for id_cadeia in ids:
        cadeia = catalogo[id_cadeia]
        variaveis = cadeia["variaveis"]
        definicao = {
            "cadeia": id_cadeia, "metrica": cadeia["metrica"],
            "linhas": [{campo: linha[campo] for campo in ("id", "classe", "periodo", "fatores")}
                       for linha in cadeia["linhas"]],
            "variaveis": {fator: {"unidade": v["unidade"], "valor": None, "procedencia": None,
                                 "fonte": None} for fator, v in variaveis.items()},
        }
        for linha in yaml.safe_dump([definicao], allow_unicode=True, sort_keys=False).splitlines():
            saida.append(f"  {linha}")
            chave = re.fullmatch(r"    ([a-z_][a-z0-9_]*):", linha)
            if chave and chave[1] in variaveis:
                pergunta = " ".join(variaveis[chave[1]]["pergunta"].split())
                saida.append(f"        # {pergunta}")
    return "\n".join(saida)


def mais_fraca(procedencias):
    return min(procedencias, key=PROCEDENCIAS.index)


def rotulo(procedencia, momento, antes_do_live):
    if procedencia == "medida":
        if antes_do_live:
            return "MEDIÇÃO"
        return "BASELINE MEDIDA" if momento == "checkpoint" else "MEDIÇÃO APÓS O LIVE"
    return "ESTIMATIVA DECLARADA" if procedencia == "declarada" else "HIPÓTESE"


def calcular_linha(linha, evidencias):
    fatores = linha["fatores"]
    faltam = [fator for fator in fatores if fator not in evidencias]
    if faltam:
        return {"faltam": faltam}
    valores = [evidencias[fator] for fator in fatores]
    faixa = tuple(prod(v[extremo] for v in valores) for extremo in EXTREMOS)
    oscilacoes = {}
    for fator, valor in zip(fatores, valores):
        if valor["min"] != valor["max"]:
            oscilacoes[fator] = (valor["max"] - valor["min"]) * prod(
                evidencias[outro]["provavel"] for outro in fatores if outro != fator
            )
    if oscilacoes:
        oscilacoes = {fator: oscilacoes.get(fator, Decimal(0)) for fator in fatores}
    total = sum(oscilacoes.values())
    sensibilidade = [
        (fator, oscilacao, oscilacao * 100 / total if total else Decimal(0))
        for fator, oscilacao in sorted(oscilacoes.items(), key=lambda item: -item[1])
    ]
    return {
        "faixa": faixa, "sensibilidade": sensibilidade,
        "procedencia": mais_fraca(v["procedencia"] for v in valores),
        "antes_do_live": any(v["antes_do_live"] for v in valores),
    }


def beneficio(faixa, procedencia, reducao):
    valores = tuple(valor * reducao[extremo] for valor, extremo in zip(faixa, EXTREMOS))
    return valores, mais_fraca((procedencia, reducao["procedencia"]))


def anualizar(faixa, periodo):
    return tuple(valor * PERIODOS[periodo][1] for valor in faixa)


def precisao_calculo(*snapshots):
    inteiros, decimais, linhas = 0, 0, 0
    for snapshot in snapshots:
        for cadeia in snapshot["cadeias"].values():
            linhas += len(cadeia["linhas"])
            valores = list(cadeia["evidencias"].values())
            valores.extend(linha["reducao"] for linha in cadeia["linhas"].values()
                           if linha["reducao"] is not None)
            for valor in valores:
                for extremo in EXTREMOS:
                    numero = valor[extremo]
                    inteiros = max(inteiros, numero.adjusted() + 1)
                    decimais = max(decimais, -numero.as_tuple().exponent)
    # Até oito fatores e uma redução. Reserve dígitos para subtotais,
    # anualização e percentuais antes de arredondar a apresentação.
    precisao = max(28, 9 * (inteiros + decimais) + len(str(linhas)) + 8)
    if precisao > MAX_PREC:
        raise EntradaInvalida("valores fora do alcance da aritmética decimal")
    return precisao


def subtotais(linhas):
    por_classe = {}
    for classe in CLASSES:
        grupo = [linha for linha in linhas if linha["classe"] == classe]
        completas = [linha for linha in grupo if "faltam" not in linha]
        if completas:
            por_classe[classe] = {
                "faixa": tuple(map(sum, zip(*(l["anual"] for l in completas)))),
                "procedencia": mais_fraca(l["procedencia"] for l in completas),
            }
    return por_classe


def definicao_linhas(linhas):
    return {id_linha: (l["classe"], l["periodo"], l["fatores"])
            for id_linha, l in linhas.items()}


def diverge_catalogo(cadeia, referencia):
    if referencia is None or cadeia["metrica"] != referencia["metrica"]:
        return True
    linhas = {linha["id"]: linha for linha in referencia["linhas"]}
    unidades = {fator: v["unidade"] for fator, v in referencia["variaveis"].items()}
    return (definicao_linhas(cadeia["linhas"]) != definicao_linhas(linhas)
            or any(unidades.get(fator) != unidade
                   for fator, unidade in cadeia["unidades"].items()))


def avisos_evidencia(evidencias, momento):
    if momento == "pos-reuniao":
        return []
    avisos = []
    nao_medidas = [fator for fator, valor in evidencias.items() if valor["procedencia"] != "medida"]
    if nao_medidas:
        avisos.append(f"fatores sem procedência medida em {momento}: {', '.join(nao_medidas)}")
    anteriores = [fator for fator, valor in evidencias.items() if valor["antes_do_live"]]
    if anteriores:
        avisos.append(f"fatores com janela iniciada antes do live: {', '.join(anteriores)}")
    return avisos


def calcular(snapshot, catalogo):
    cadeias = []
    momento = snapshot["momento"]
    for id_cadeia, cadeia in snapshot["cadeias"].items():
        referencia = catalogo.get(id_cadeia)
        avisos = []
        if diverge_catalogo(cadeia, referencia):
            avisos.append("definição do snapshot difere do catálogo")
        avisos.extend(avisos_evidencia(cadeia["evidencias"], momento))

        linhas = []
        for id_linha, linha in cadeia["linhas"].items():
            calculo = calcular_linha(linha, cadeia["evidencias"])
            item = {**calculo, "id": id_linha, "classe": linha["classe"], "periodo": linha["periodo"]}
            if "faltam" not in calculo:
                item["anual"] = anualizar(item["faixa"], item["periodo"])
                if linha["reducao"] is not None:
                    faixa, procedencia = beneficio(item["faixa"], item["procedencia"], linha["reducao"])
                    item["beneficio"] = {"faixa": faixa, "procedencia": procedencia,
                                        "reducao": linha["reducao"]}
            linhas.append(item)

        metrica = cadeia["metrica"]
        metadados = referencia or {}
        proposta = {
            "metrica": metrica,
            "nome": metadados.get("variaveis", {}).get(metrica, {}).get("nome", metrica),
            "formulas": {id_linha: linha["fatores"] for id_linha, linha in cadeia["linhas"].items()},
            "metodo_baseline": metadados.get("metodo_baseline", "não disponível no catálogo"),
            "confundidores": metadados.get("confundidores", []),
            "threshold": ("fixado no checkpoint e registrado no First Loop Contract, "
                          "ratificado pela autoridade do cliente"),
        }
        cadeias.append({"id": id_cadeia, "nome": metadados.get("nome", id_cadeia),
                        "decisao": metadados.get("decisao", "não disponível no catálogo"),
                        "avisos": avisos, "linhas": linhas, "proposta": proposta})
    todas_linhas = [linha for cadeia in cadeias for linha in cadeia["linhas"]]
    return cadeias, subtotais(todas_linhas)


def desvio(antes, depois):
    return (depois - antes) * 100 / antes if antes else None


def calibrar(antes, depois, linha):
    fatores = {}
    for fator in linha["fatores"]:
        a, b = antes.get(fator), depois.get(fator)
        if a and b and a["procedencia"] == "declarada" and b["procedencia"] == "medida":
            fatores[fator] = (a["provavel"], b["provavel"], desvio(a["provavel"], b["provavel"]))
    return fatores


def efeito_metrica(antes, depois, fatores, metrica):
    return (depois[metrica]["provavel"] - antes[metrica]["provavel"]) * prod(
        antes[fator]["provavel"] for fator in fatores if fator != metrica
    )


def comparar_limiar(limiar, antes, depois, live):
    a, b = antes.get(limiar["variavel"]), depois.get(limiar["variavel"])
    medido = b["provavel"] if b and b["procedencia"] == "medida" else None
    if not a or a["procedencia"] != "medida" or medido is None:
        estado = "SEM EVIDÊNCIA (métrica não medida)"
    elif b["antes_do_live"] or a["janela"]["fim"] >= live or limiar["acordado_em"] >= live:
        estado = "EVIDÊNCIA INSUFICIENTE (datas)"
    elif OPERADORES[limiar["operador"]](medido, limiar["valor"]):
        estado = "ALCANÇADO"
    else:
        estado = "NÃO ALCANÇADO"
    return {"variavel": limiar["variavel"], "operador": limiar["operador"],
            "valor": limiar["valor"], "medido": medido, "estado": estado}


def reconciliar(antes, depois):
    par = (antes["momento"], depois["momento"])
    if par not in (MOMENTOS[:2], MOMENTOS[1:]):
        raise EntradaInvalida("reconciliação: use pos-reuniao → checkpoint ou checkpoint → resultado")
    if depois["data"] <= antes["data"]:
        raise EntradaInvalida("DEPOIS: data deve ser posterior à do ANTES")
    if antes["conta"] != depois["conta"]:
        raise EntradaInvalida("reconciliação: ANTES e DEPOIS devem ser da mesma conta")
    if antes["cadeias"].keys() != depois["cadeias"].keys():
        raise EntradaInvalida("definição diferente entre ANTES e DEPOIS: cadeias")

    calibracao = par == MOMENTOS[:2]
    resultado = []
    for id_cadeia, a in antes["cadeias"].items():
        b = depois["cadeias"][id_cadeia]
        if (a["metrica"] != b["metrica"]
                or definicao_linhas(a["linhas"]) != definicao_linhas(b["linhas"])
                or any(a["unidades"][fator] != b["unidades"][fator]
                       for fator in a["unidades"].keys() & b["unidades"].keys())):
            raise EntradaInvalida(f"definição diferente entre ANTES e DEPOIS: {id_cadeia}")

        linha_a, linha_b = a["evidencias"], b["evidencias"]
        avisos = avisos_evidencia(linha_a, antes["momento"])
        avisos.extend(avisos_evidencia(linha_b, depois["momento"]))
        fatores_calibrados = {}
        linhas = []
        for id_linha, linha in a["linhas"].items():
            item = {chave: linha[chave] for chave in ("id", "classe", "periodo")}
            calculo_a = calcular_linha(linha, linha_a)
            calculo_b = calcular_linha(linha, linha_b)
            faltam = [fator for fator in linha["fatores"] if fator not in linha_a or fator not in linha_b]
            if calibracao:
                fatores_calibrados.update(calibrar(linha_a, linha_b, linha))
            if faltam:
                item["faltam"] = faltam
            else:
                base, minimo, maximo = calculo_a["faixa"]
                depois_base = calculo_b["faixa"][0]
                item.update(antes=base, depois=depois_base, desvio=desvio(base, depois_base),
                            rotulo_antes=rotulo(calculo_a["procedencia"], antes["momento"],
                                               calculo_a["antes_do_live"]),
                            rotulo_depois=rotulo(calculo_b["procedencia"], depois["momento"],
                                                calculo_b["antes_do_live"]))
                if calibracao:
                    item["dentro_da_faixa"] = minimo <= depois_base <= maximo
                else:
                    metrica = a["metrica"]
                    efeito = efeito_metrica(linha_a, linha_b, linha["fatores"], metrica)
                    total = depois_base - base
                    item.update(total=total, efeito=efeito, restante=total - efeito,
                                metrica=metrica, metrica_antes=linha_a[metrica]["provavel"],
                                metrica_depois=linha_b[metrica]["provavel"])
            linhas.append(item)

        limiar = antes["limiar"]
        comparacao = None
        if not calibracao and limiar and limiar["cadeia"] == id_cadeia:
            comparacao = comparar_limiar(limiar, linha_a, linha_b, depois["live_em"])
        resultado.append({"id": id_cadeia, "avisos": avisos, "calibracao": fatores_calibrados,
                          "linhas": linhas, "limiar": comparacao})
    return resultado


def decimal_texto(valor):
    if not valor:
        return "0"
    texto = format(valor, "f")
    return texto.rstrip("0").rstrip(".") if "." in texto else texto


def fixo(valor, casas=2, sinal=False):
    with localcontext() as contexto:
        contexto.rounding = ROUND_HALF_UP
        numero = format(valor.copy_abs(), f".{casas}f")
    if not Decimal(numero):
        return numero
    prefixo = "-" if valor < 0 else "+" if sinal else ""
    return prefixo + numero


def faixa_em_reais(faixa):
    return dict(zip(VALORES, (fixo(valor) for valor in faixa)))


def texto_faixa(faixa):
    return f"base {faixa['base']} · mínimo {faixa['minimo']} · máximo {faixa['maximo']}"


def percentagem(valor):
    return f" ({valor}%)" if valor is not None else ""


def texto_rotulo(item):
    return f"    Rótulo: {item['rotulo']} (procedência mais fraca: {item['procedencia']})"


def texto_lacuna(item):
    return f"  {item['id']}: SEM EVIDÊNCIA (faltam: {', '.join(item['faltam'])})"


def linha_calculada(item, momento):
    comum = {chave: item[chave] for chave in ("id", "classe", "periodo")}
    if "faltam" in item:
        return dict(comum, estado="SEM EVIDÊNCIA", faltam=item["faltam"])

    procedencia = item["procedencia"]
    resposta = dict(
        comum, **faixa_em_reais(item["faixa"]), rotulo=rotulo(procedencia, momento, item["antes_do_live"]),
        procedencia=procedencia,
        sensibilidade=[{"fator": fator, "oscilacao": fixo(oscilacao), "percentual": int(fixo(pct, 0))}
                       for fator, oscilacao, pct in item["sensibilidade"]],
    )
    if item["periodo"] != "ano":
        resposta["projecao_ano"] = dict(faixa_em_reais(item["anual"]), rotulo="PROJEÇÃO")
    if "beneficio" in item:
        valor = item["beneficio"]
        resposta["beneficio"] = dict(
            faixa_em_reais(valor["faixa"]), rotulo="PROJEÇÃO", procedencia=valor["procedencia"],
            reducao={extremo: decimal_texto(valor["reducao"][extremo]) for extremo in EXTREMOS},
        )
    return resposta


def relatorio_calculo(snapshot, catalogo):
    with localcontext(prec=precisao_calculo(snapshot)):
        cadeias, classes = calcular(snapshot, catalogo)
    momento = snapshot["momento"]
    for cadeia in cadeias:
        cadeia["linhas"] = [linha_calculada(item, momento) for item in cadeia["linhas"]]
    return {
        "conta": snapshot["conta"], "momento": momento, "data": snapshot["data"].isoformat(),
        "dados_ficticios": snapshot["dados_ficticios"], "cadeias": cadeias,
        "subtotais": {
            classe: dict(faixa_em_reais(item["faixa"]), rotulo="PROJEÇÃO", procedencia=item["procedencia"])
            for classe, item in classes.items()
        },
        "fora_do_subtotal": [
            f"{cadeia['id']}/{item['id']}" for cadeia in cadeias for item in cadeia["linhas"]
            if "faltam" in item
        ],
    }


def texto_calculo(resposta):
    marca = " · DADOS FICTÍCIOS" if resposta["dados_ficticios"] else ""
    yield f"Conta: {resposta['conta']} · momento: {resposta['momento']} · {resposta['data']}{marca}"
    for cadeia in resposta["cadeias"]:
        yield f"Cadeia {cadeia['id']} · {cadeia['nome']}"
        yield f"  Decisão do loop: {cadeia['decisao']}"
        for aviso in cadeia["avisos"]:
            yield f"  Aviso: {aviso}"
        for item in cadeia["linhas"]:
            if "faltam" in item:
                yield texto_lacuna(item)
                continue
            periodo = PERIODOS[item["periodo"]][0]
            yield f"  {item['id']} [{item['classe']}] por {periodo}: {texto_faixa(item)}"
            if "projecao_ano" in item:
                yield f"    projeção por ano: {texto_faixa(item['projecao_ano'])}"
            yield texto_rotulo(item)
            sensibilidade = " · ".join(
                f"{f['fator']} {f['oscilacao']} ({f['percentual']}%)" for f in item["sensibilidade"]
            )
            yield f"    Sensibilidade: {sensibilidade or 'sem faixa'}"
            if "beneficio" in item:
                projecao = item["beneficio"]
                r = projecao["reducao"]
                yield (f"  Benefício projetado de {item['id']} por {periodo}: {texto_faixa(projecao)}"
                       f" (redução {r['min']} a {r['max']}, provável {r['provavel']})")
                yield texto_rotulo(projecao)

        p = cadeia["proposta"]
        yield "  Para proposta e contrato:"
        yield (f"    Critério de sucesso: {p['metrica']} · {p['nome']}, "
               "relativo à baseline medida no checkpoint")
        for fatores in p["formulas"].values():
            yield f"    Conversão em reais, não é critério de sucesso: {' × '.join(fatores)}"
        yield f"    Método da baseline: {p['metodo_baseline']}"
        yield f"    Confundidores: {'; '.join(p['confundidores']) or 'nenhum informado'}"
        yield f"    Threshold: {p['threshold']}"

    yield "Subtotais por classe, sem somar classes entre si; supõem cadeias sem custo em comum:"
    for classe, item in resposta["subtotais"].items():
        yield (f"  {classe} projeção por ano: {texto_faixa(item)} · rótulo {item['rotulo']}"
               f" (procedência mais fraca: {item['procedencia']})")
    if resposta["fora_do_subtotal"]:
        yield f"  Fora do subtotal: {', '.join(resposta['fora_do_subtotal'])}"


def desvio_texto(valor):
    return fixo(valor, casas=1, sinal=True) if valor is not None else None


def linha_reconciliada(item):
    resposta = {chave: item[chave] for chave in ("id", "classe", "periodo")}
    if "faltam" in item:
        return dict(resposta, estado="SEM EVIDÊNCIA", faltam=item["faltam"])

    resposta.update(antes=fixo(item["antes"]), depois=fixo(item["depois"]),
                    desvio_percentual=desvio_texto(item["desvio"]),
                    rotulo_antes=item["rotulo_antes"], rotulo_depois=item["rotulo_depois"])
    if "dentro_da_faixa" in item:
        resposta["dentro_da_faixa"] = item["dentro_da_faixa"]
    else:
        resposta.update(
            variacao_total=fixo(item["total"], sinal=True),
            efeito_metrica=fixo(item["efeito"], sinal=True),
            demais_variaveis=fixo(item["restante"], sinal=True),
            metrica=item["metrica"], metrica_antes=decimal_texto(item["metrica_antes"]),
            metrica_depois=decimal_texto(item["metrica_depois"]),
        )
        if item["periodo"] != "ano":
            total, efeito = anualizar((item["total"], item["efeito"]), item["periodo"])
            resposta["projecao_ano"] = {"variacao_total": fixo(total, sinal=True),
                                       "efeito_metrica": fixo(efeito, sinal=True),
                                       "rotulo": "PROJEÇÃO"}
    return resposta


def relatorio_reconciliacao(antes, depois):
    with localcontext(prec=precisao_calculo(antes, depois)):
        cadeias = reconciliar(antes, depois)
        for cadeia in cadeias:
            cadeia["linhas"] = [linha_reconciliada(item) for item in cadeia["linhas"]]
    for cadeia in cadeias:
        cadeia["calibracao"] = {
            fator: {"antes": decimal_texto(a), "depois": decimal_texto(b),
                    "desvio_percentual": desvio_texto(desvio)}
            for fator, (a, b, desvio) in cadeia["calibracao"].items()
        }
        limiar = cadeia["limiar"]
        if limiar:
            limiar["valor"] = decimal_texto(limiar["valor"])
            if limiar["medido"] is not None:
                limiar["medido"] = decimal_texto(limiar["medido"])
    return {
        "conta": antes["conta"], "dados_ficticios": antes["dados_ficticios"] or depois["dados_ficticios"],
        "antes": {"momento": antes["momento"], "data": antes["data"].isoformat()},
        "depois": {"momento": depois["momento"], "data": depois["data"].isoformat()},
        "cadeias": cadeias,
    }


def texto_reconciliacao(resposta):
    a, b = resposta["antes"], resposta["depois"]
    marca = " · DADOS FICTÍCIOS" if resposta["dados_ficticios"] else ""
    yield (f"Conta: {resposta['conta']} · reconciliação {a['momento']} {a['data']} "
           f"→ {b['momento']} {b['data']}{marca}")
    for cadeia in resposta["cadeias"]:
        yield f"Cadeia {cadeia['id']}"
        for aviso in cadeia["avisos"]:
            yield f"  Aviso: {aviso}"
        if a["momento"] == "pos-reuniao":
            yield "  Calibração do declarado contra o medido:"
            for fator, valor in cadeia["calibracao"].items():
                yield (f"    {fator}: {valor['antes']} → {valor['depois']}"
                       f"{percentagem(valor['desvio_percentual'])}")
        for l in cadeia["linhas"]:
            if "faltam" in l:
                yield texto_lacuna(l)
                continue
            prefixo = f"  {l['id']} [{l['classe']}] por {PERIODOS[l['periodo']][0]}:"
            desvio_pct = percentagem(l["desvio_percentual"])
            if "dentro_da_faixa" in l:
                dentro = "sim" if l["dentro_da_faixa"] else "não"
                yield (f"{prefixo} {l['rotulo_antes']} {l['antes']}"
                       f" → {l['rotulo_depois']} {l['depois']}{desvio_pct}"
                       f" · dentro da faixa estimada: {dentro}")
                continue
            yield (f"{prefixo} baseline {l['antes']} → depois {l['depois']}"
                   f" · variação total {l['variacao_total']}{desvio_pct}")
            yield (f"    efeito da métrica {l['metrica']} ({l['metrica_antes']} → {l['metrica_depois']}),"
                   f" demais na baseline: {l['efeito_metrica']} · demais variáveis: {l['demais_variaveis']}")
            if "projecao_ano" in l:
                p = l["projecao_ano"]
                yield (f"    projeção por ano: variação total {p['variacao_total']}"
                       f" · efeito da métrica {p['efeito_metrica']}")
            if l["rotulo_antes"] != "BASELINE MEDIDA" or l["rotulo_depois"] != "MEDIÇÃO APÓS O LIVE":
                yield (f"    Rótulo em {a['momento']}: {l['rotulo_antes']} "
                       f"· em {b['momento']}: {l['rotulo_depois']}")

        limiar = cadeia["limiar"]
        if limiar:
            medido = limiar["medido"] if limiar["medido"] is not None else "—"
            yield (f"  Limiar: {limiar['variavel']} {limiar['operador']} {limiar['valor']}"
                   f" · medido {medido} → {limiar['estado']}"
                   " (comparação numérica; o veredito é da testar-outcome)")


def texto_hipoteses(resposta):
    yield f"{resposta['rotulo']} · cadeias não declaradas pela conta"
    for cadeia in resposta["cadeias"]:
        yield f"Cadeia {cadeia['id']} · {cadeia['nome']}"
        yield f"  Decisão do loop: {cadeia['decisao']}"
        yield f"  Sintomas a observar: {'; '.join(cadeia['sintomas'])}"
        for fator, pergunta in cadeia["perguntas"].items():
            yield f"  {fator}: {pergunta}"
        yield f"  Confiança: {cadeia['confianca']}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--catalogo", type=Path, default=CATALOGO)
    subcomandos = parser.add_subparsers(dest="comando", required=True)

    h = subcomandos.add_parser("hipoteses")
    h.add_argument("--cnae", action="append", default=[])
    h.add_argument("--area")
    h.add_argument("--sintoma")
    h.add_argument("--json", action="store_true")

    e = subcomandos.add_parser("esqueleto")
    e.add_argument("--cadeia", action="append", required=True)
    e.add_argument("--conta", required=True)
    e.add_argument("--momento", choices=MOMENTOS, required=True)
    e.add_argument("--data")

    c = subcomandos.add_parser("calcular")
    c.add_argument("snapshot", type=Path)
    c.add_argument("--json", action="store_true")

    r = subcomandos.add_parser("reconciliar")
    r.add_argument("antes", type=Path)
    r.add_argument("depois", type=Path)
    r.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.comando == "reconciliar":
            antes = validar_snapshot(ler_yaml(args.antes))
            depois = validar_snapshot(ler_yaml(args.depois))
            resposta = relatorio_reconciliacao(antes, depois)
            renderizar = texto_reconciliacao
        else:
            catalogo = validar_catalogo(ler_yaml(args.catalogo))
            if args.comando == "esqueleto":
                data = date.today() if args.data is None else data_iso(args.data, "--data")
                print(esqueleto(catalogo, args.cadeia, args.conta, args.momento, data))
                return 0
            if args.comando == "hipoteses":
                cadeias = hipoteses(catalogo, args.cnae, args.area, args.sintoma)
                resposta = {"rotulo": "HIPÓTESE", "declaradas_pela_conta": False, "cadeias": cadeias}
                renderizar = texto_hipoteses
            else:
                snapshot = validar_snapshot(ler_yaml(args.snapshot))
                resposta = relatorio_calculo(snapshot, catalogo)
                renderizar = texto_calculo
        print(json.dumps(resposta, ensure_ascii=False, indent=2) if args.json
              else "\n".join(renderizar(resposta)))
        return 0
    except EntradaInvalida as exc:
        print(f"erro: {exc}")
    except DecimalException:
        print("erro: valores fora do alcance da aritmética decimal")
    return 1


if __name__ == "__main__":
    sys.exit(main())
