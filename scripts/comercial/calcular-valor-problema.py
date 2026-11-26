#!/usr/bin/env python3
"""Calcula o valor do problema por cadeia causal e reconcilia snapshots.

Uso (python3 scripts/comercial/calcular-valor-problema.py):
  hipoteses [--cnae CODIGO ...] [--area AREA] [--sintoma TEXTO] [--todas] [--json]
  esqueleto --cadeia ID [--cadeia ID ...] --conta NOME --momento MOMENTO
            [--data AAAA-MM-DD]
  calcular SNAPSHOT [--json]
  reconciliar ANTES DEPOIS [--json]

Somente leitura, sem rede nem segredo. Não grava arquivos: esqueleto imprime
YAML em stdout. O condutor grava o snapshot em ~/.local/share/orison/valor/,
fora do git, com permissão 0600. A redução opcional fica na linha, em reducao,
com faixa ou valor e procedência. No pós-reunião, declarado registra o total
e contagem registra as ocorrências por período. No checkpoint, limiar fica
na raiz e identifica a métrica pela variável e, quando indicado, pela
instância em cadeia. A opção global --catalogo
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
MAX_AREAS = 6
MAX_CADEIAS_POR_AREA = 3
TITULOS_TOTAL = {"declarada": "total declarado", "referencia": "total de referência",
                 "assumida": "total assumido"}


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


def indexar(itens, campo, chave, minimo=1):
    resultado = {}
    for item in lista(itens, campo, minimo=minimo):
        id_item = texto(mapa(item, campo).get(chave), f"{campo}.{chave}", ID)
        if id_item in resultado:
            raise EntradaInvalida(f"{campo}: id repetido ({id_item})")
        resultado[id_item] = item
    return resultado


def validar_definicao(cadeia, unidades, campo, *, catalogo=False):
    metrica = texto(cadeia.get("metrica"), f"{campo}.metrica", VARIAVEL)
    linhas = indexar(cadeia.get("linhas"), f"{campo}.linhas", "id")
    for id_linha, linha in linhas.items():
        chave = f"{campo}.{id_linha}"
        classe = escolha(linha.get("classe"), f"{chave}.classe", CLASSES)
        escolha(linha.get("periodo"), f"{chave}.periodo", PERIODOS)
        fatores = lista(linha.get("fatores"), f"{chave}.fatores")
        for fator in fatores:
            texto(fator, f"{chave}.fatores", VARIAVEL)
        if len(fatores) > 8 or len(fatores) != len(set(fatores)):
            raise EntradaInvalida(f"{chave}.fatores: use 1 a 8 variáveis sem repetição")
        if metrica not in fatores:
            raise EntradaInvalida(f"{chave}: métrica {metrica} fora da linha")
        if catalogo:
            for fator in fatores:
                if fator not in unidades:
                    raise EntradaInvalida(f"{chave}: fator não declarado ({fator})")
        reais = [fator for fator in fatores if unidades.get(fator, "").startswith("R$")]
        fator_horas = sum(unidades.get(fator, "").startswith("h/") for fator in fatores)
        if classe == "perda" and not reais:
            raise EntradaInvalida(f"{chave}: linha perda sem fator em reais")
        if classe == "horas" and reais:
            raise EntradaInvalida(f"{chave}: linha horas com fator em reais ({reais[0]}); use valoracao")
        if classe == "horas" and fator_horas != 1:
            raise EntradaInvalida(f"{chave}: linha horas exige exatamente um fator com unidade h/")
        valoracao = linha.get("valoracao")
        if valoracao is not None:
            texto(valoracao, f"{chave}.valoracao", VARIAVEL)
            if classe != "horas":
                raise EntradaInvalida(f"{chave}: valoracao permitida apenas em linha horas")
            if valoracao in fatores or unidades.get(valoracao) != "R$/h":
                raise EntradaInvalida(f"{chave}.valoracao: use variável em R$/h fora dos fatores")
    return linhas


def validar_referencia(dados, campo):
    dados = mapa(dados, campo)
    for chave in ("fonte", "url", "base", "recorte", "nota"):
        texto(dados.get(chave), f"{campo}.{chave}")
    data_iso(dados.get("acessado_em"), f"{campo}.acessado_em")
    numero(dados.get("confianca"), f"{campo}.confianca", fracao=True)
    if dados.get("valor") is not None:
        if any(chave in dados for chave in EXTREMOS):
            raise EntradaInvalida(f"{campo}: use valor ou min e max")
        numero(dados["valor"], f"{campo}.valor")
    else:
        minimo = numero(dados.get("min"), f"{campo}.min")
        maximo = numero(dados.get("max"), f"{campo}.max")
        if "provavel" in dados or minimo > maximo:
            raise EntradaInvalida(f"{campo}: use min ≤ max, sem provável")


def prefixos_cnae(dados, campo, padrao=CNAE):
    return [texto(str(cnae) if type(cnae) is int else cnae, campo, padrao)
            for cnae in lista(dados, campo)]


def validar_setores(dados, areas, cadeias):
    setores = indexar(dados, "catálogo.setores", "id", minimo=0)
    prefixos = {}
    for id_setor, setor in setores.items():
        for campo in ("nome", "origem"):
            texto(setor.get(campo), f"{id_setor}.{campo}")
        confianca = numero(setor.get("confianca"), f"{id_setor}.confianca", fracao=True)
        cnaes = prefixos_cnae(setor.get("cnae"), f"{id_setor}.cnae")
        for prefixo in cnaes:
            for outro, dono in prefixos.items():
                if dono != id_setor and (outro.startswith(prefixo) or prefixo.startswith(outro)):
                    raise EntradaInvalida(
                        f"prefixos CNAE sobrepostos entre setores: {outro} ({dono}) e {prefixo} ({id_setor})"
                    )
            prefixos[prefixo] = id_setor
        mapa_areas = indexar(setor.get("areas"), f"{id_setor}.areas", "area")
        if len(mapa_areas) > MAX_AREAS:
            raise EntradaInvalida(f"{id_setor}.areas: use no máximo {MAX_AREAS} áreas")
        usadas = set()
        for area, item in mapa_areas.items():
            escolha(area, f"{id_setor}.area", areas)
            ids = lista(item.get("cadeias"), f"{id_setor}.{area}.cadeias")
            if len(ids) > MAX_CADEIAS_POR_AREA:
                raise EntradaInvalida(f"{id_setor}.{area}: use no máximo {MAX_CADEIAS_POR_AREA} cadeias")
            for id_cadeia in ids:
                escolha(id_cadeia, f"{id_setor}.{area}.cadeias", cadeias)
                if id_cadeia in usadas:
                    raise EntradaInvalida(f"{id_setor}: cadeia repetida ({id_cadeia})")
                if cadeias[id_cadeia]["area"] != area:
                    raise EntradaInvalida(f"{id_setor}.{area}: cadeia de outra área ({id_cadeia})")
                usadas.add(id_cadeia)
        setores[id_setor] = {**setor, "cnae": cnaes, "confianca": float(confianca),
                            "areas": {area: item["cadeias"] for area, item in mapa_areas.items()}}
    return setores


def validar_catalogo(dados):
    dados = mapa(dados, "catálogo")
    areas = {}
    for area, item in mapa(dados.get("areas"), "catálogo.areas").items():
        texto(area, "catálogo.areas", ID)
        areas[area] = texto(mapa(item, area).get("nome"), f"{area}.nome")
    para_a_reuniao = [texto(item, "para_a_reuniao")
                     for item in lista(dados.get("para_a_reuniao"), "para_a_reuniao")]
    cadeias = indexar(dados.get("cadeias"), "catálogo.cadeias", "id")
    for id_cadeia, cadeia in cadeias.items():
        escolha(cadeia.get("area"), f"{id_cadeia}.area", areas)
        for campo in ("nome", "decisao", "cadeia", "metodo_baseline", "origem", "triagem"):
            texto(cadeia.get(campo), f"{id_cadeia}.{campo}")
        for campo in ("sintomas", "confundidores"):
            chave = f"{id_cadeia}.{campo}"
            for item in lista(cadeia.get(campo), chave, minimo=0 if campo == "confundidores" else 1):
                texto(item, chave)
        cnaes = prefixos_cnae(cadeia.get("cnae"), f"{id_cadeia}.cnae", rf"\*|{CNAE}")
        cadeias[id_cadeia] = {**cadeia, "cnae": cnaes}
        numero(cadeia.get("confianca"), f"{id_cadeia}.confianca", fracao=True)
        variaveis = mapa(cadeia.get("variaveis"), f"{id_cadeia}.variaveis")
        for fator, variavel in variaveis.items():
            texto(fator, f"{id_cadeia}.variaveis", VARIAVEL)
            chave = f"{id_cadeia}.{fator}"
            for campo in ("nome", "unidade", "pergunta", "baseline"):
                texto(mapa(variavel, chave).get(campo), f"{chave}.{campo}")
            if variavel.get("referencia") is not None:
                validar_referencia(variavel["referencia"], f"{chave}.referencia")
        unidades = {fator: variavel["unidade"] for fator, variavel in variaveis.items()}
        validar_definicao(cadeia, unidades, id_cadeia, catalogo=True)
    return {"cadeias": cadeias, "areas": areas, "para_a_reuniao": para_a_reuniao,
            "setores": validar_setores(dados.get("setores"), areas, cadeias)}


def validar_variavel(dados, campo, momento, fracao=False, *, live=None, fonte_obrigatoria=False):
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
    if fonte_obrigatoria or procedencia != "assumida":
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
    id_cadeia = dados.get("cadeia")
    if id_cadeia is None:
        candidatas = [id_cadeia for id_cadeia, cadeia in cadeias.items()
                      if cadeia["metrica"] == variavel]
        if len(candidatas) != 1:
            raise EntradaInvalida("limiar.variavel: deve identificar a métrica de uma única cadeia")
        id_cadeia, = candidatas
    else:
        texto(id_cadeia, "limiar.cadeia", ID)
        if id_cadeia not in cadeias:
            raise EntradaInvalida(f"limiar.cadeia: cadeia inexistente ({id_cadeia})")
        if cadeias[id_cadeia]["metrica"] != variavel:
            raise EntradaInvalida(f"limiar.variavel: deve ser a métrica de {id_cadeia}")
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
        linhas = {}
        for id_linha, linha in validar_definicao(cadeia, unidades, id_cadeia).items():
            reducao = linha.get("reducao")
            if reducao is not None:
                campo = f"{id_cadeia}.{id_linha}.reducao"
                reducao = validar_variavel(mapa(reducao, campo), campo, momento, fracao=True)
            declarado = linha.get("declarado")
            if declarado is not None:
                campo = f"{id_cadeia}.{id_linha}.declarado"
                if momento != "pos-reuniao":
                    raise EntradaInvalida(f"{campo}: permitido apenas em pos-reuniao")
                declarado = mapa(declarado, campo)
                if declarado.get("procedencia") == "medida":
                    raise EntradaInvalida(f"{campo}: procedência medida recusada")
                declarado = validar_variavel(declarado, campo, momento)
            contagem = linha.get("contagem")
            if contagem is not None:
                campo = f"{id_cadeia}.{id_linha}.contagem"
                if momento != "pos-reuniao":
                    raise EntradaInvalida(f"{campo}: permitido apenas em pos-reuniao")
                contagem = validar_variavel(mapa(contagem, campo), campo, momento, fonte_obrigatoria=True)
            linhas[id_linha] = {**linha, "reducao": reducao, "declarado": declarado, "contagem": contagem}

        metadados = {}
        for chave in ("nome", "decisao", "catalogo", "nomeado_por"):
            if cadeia.get(chave) is not None:
                metadados[chave] = texto(cadeia[chave], f"{id_cadeia}.{chave}",
                                         ID if chave == "catalogo" else None)
        if "nomeado_por" in metadados:
            escolha(metadados["nomeado_por"], f"{id_cadeia}.nomeado_por", ("conta", "orison"))
        cadeias[id_cadeia] = {"metrica": cadeia["metrica"], "linhas": linhas,
                             "evidencias": evidencias, "unidades": unidades, **metadados}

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


def setor_cnae(setores, cnae):
    for id_setor, setor in setores.items():
        prefixo = max((p for p in setor["cnae"] if cnae.startswith(p)), key=len, default=None)
        if prefixo:
            return {"id": id_setor, "nome": setor["nome"], "cnae": cnae,
                    "prefixo": prefixo, "confianca": setor["confianca"]}
    return None


def hipoteses(catalogo, cnaes, area, sintoma, todas):
    if not cnaes and area is None and sintoma is None:
        raise EntradaInvalida("hipoteses: informe ao menos um filtro")
    for cnae in cnaes:
        texto(cnae, "--cnae", CNAE)
    if area is not None:
        area = normalizar(texto(area, "--area").strip())
    if sintoma is not None:
        sintoma = normalizar(texto(sintoma, "--sintoma").strip())

    cadeias, setores = catalogo["cadeias"], catalogo["setores"]
    setor = setor_cnae(setores, cnaes[0]) if cnaes else None
    secundarios = [outro for cnae in cnaes[1:] if (outro := setor_cnae(setores, cnae))
                   and (setor is None or outro["id"] != setor["id"])]
    if setor:
        mapa_areas = setores[setor["id"]]["areas"]
    else:
        mapa_areas = {id_area: [] for id_area in catalogo["areas"]}
        candidatas = []
        for id_cadeia, cadeia in cadeias.items():
            prefixo = max((len(p) for p in cadeia["cnae"] if p != "*"
                           and any(cnae.startswith(p) for cnae in cnaes)), default=0)
            transversal = "*" in cadeia["cnae"]
            if not cnaes or prefixo or transversal:
                candidatas.append((-prefixo, transversal, id_cadeia))
        for _, _, id_cadeia in sorted(candidatas):
            mapa_areas[cadeias[id_cadeia]["area"]].append(id_cadeia)

    areas, fora_do_limite = [], []
    for id_area, ids in mapa_areas.items():
        if area is not None and id_area != area:
            continue
        itens = []
        for id_cadeia in ids:
            cadeia = cadeias[id_cadeia]
            casou = None
            if sintoma is not None:
                casou = next((trecho for trecho in [*cadeia["sintomas"], cadeia["cadeia"]]
                              if sintoma in normalizar(trecho)), None)
                if casou is None:
                    continue
            if not todas and (len(areas) == MAX_AREAS or len(itens) == MAX_CADEIAS_POR_AREA):
                fora_do_limite.append(id_cadeia)
                continue
            completa = todas or area is not None or sintoma is not None or not itens
            item = {"id": id_cadeia, "triagem": cadeia["triagem"], "completa": completa}
            if completa:
                item.update(nome=cadeia["nome"], decisao=cadeia["decisao"],
                            sintomas=cadeia["sintomas"], confianca=float(cadeia["confianca"]),
                            perguntas={fator: variavel["pergunta"]
                                       for fator, variavel in cadeia["variaveis"].items()})
            if casou is not None:
                item["casou_em"] = casou
            itens.append(item)
        if itens:
            areas.append({"area": id_area, "nome": catalogo["areas"][id_area], "cadeias": itens})
    return {"rotulo": "HIPÓTESE", "declaradas_pela_conta": False, "setor": setor,
            "setores_secundarios": secundarios, "areas": areas,
            "fora_do_limite": fora_do_limite, "para_a_reuniao": catalogo["para_a_reuniao"]}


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
            "cadeia": id_cadeia, "metrica": cadeia["metrica"], "nomeado_por": None,
            "linhas": [{campo: linha[campo] for campo in ("id", "classe", "periodo", "fatores", "valoracao")
                        if campo in linha}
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


def fatores_de_impacto(linha, unidades):
    return [fator for fator in linha["fatores"] if unidades.get(fator, "").startswith(("R$", "h/"))]


def faixa_produto(valores):
    return tuple(prod(valor[extremo] for valor in valores) for extremo in EXTREMOS)


def calcular_linha(linha, evidencias, unidades):
    impacto = fatores_de_impacto(linha, unidades)
    contagem = linha["contagem"]
    resultado = {}
    if contagem is not None:
        resultado["contagem"] = faixa_produto([contagem])
        pares = [("contagem", contagem)]
        pares.extend((fator, evidencias.get(fator)) for fator in impacto)
    else:
        fatores_contagem = [fator for fator in linha["fatores"] if fator not in impacto]
        tem_volume = any(unidades.get(fator, "fração") != "fração" for fator in fatores_contagem)
        if tem_volume and all(fator in evidencias for fator in fatores_contagem):
            resultado["contagem"] = faixa_produto([evidencias[fator] for fator in fatores_contagem])
        pares = [(fator, evidencias.get(fator)) for fator in linha["fatores"]]

    faltam = [fator for fator, valor in pares if valor is None]
    declarado = linha["declarado"]
    if faltam:
        if declarado is not None:
            return dict(resultado, faixa=faixa_produto([declarado]), sensibilidade=[],
                        procedencia=declarado["procedencia"], antes_do_live=False,
                        fatores_faltantes=faltam)
        return dict(resultado, faltam=faltam)
    valores = [valor for _, valor in pares]
    faixa = faixa_produto(valores)
    oscilacoes = []
    if any(valor["min"] != valor["max"] for valor in valores):
        for indice, (fator, valor) in enumerate(pares):
            demais = valores[:indice] + valores[indice + 1:]
            oscilacao = (valor["max"] - valor["min"]) * prod(outro["provavel"] for outro in demais)
            oscilacoes.append((fator, oscilacao))
    total = sum(oscilacao for _, oscilacao in oscilacoes)
    sensibilidade = [
        (fator, oscilacao, oscilacao * 100 / total if total else Decimal(0))
        for fator, oscilacao in sorted(oscilacoes, key=lambda item: -item[1])
    ]
    resultado.update(faixa=faixa, sensibilidade=sensibilidade,
                     procedencia=mais_fraca(v["procedencia"] for v in valores),
                     antes_do_live=any(v["antes_do_live"] for v in valores))
    if declarado is not None:
        resultado["declarado"] = {
            "faixa": faixa_produto([declarado]),
            "procedencia": declarado["procedencia"],
            "dentro_da_faixa": declarado["min"] <= faixa[0] <= declarado["max"],
        }
    return resultado


def multiplicar_faixa(faixa, procedencia, fator):
    valores = tuple(valor * fator[extremo] for valor, extremo in zip(faixa, EXTREMOS))
    return valores, mais_fraca((procedencia, fator["procedencia"]))


def anualizar(faixa, periodo):
    return tuple(valor * PERIODOS[periodo][1] for valor in faixa)


def precisao_calculo(*snapshots):
    inteiros, decimais, linhas = 0, 0, 0
    for snapshot in snapshots:
        for cadeia in snapshot["cadeias"].values():
            linhas += len(cadeia["linhas"])
            valores = list(cadeia["evidencias"].values())
            valores.extend(linha[campo] for linha in cadeia["linhas"].values()
                           for campo in ("reducao", "declarado", "contagem") if linha[campo] is not None)
            for valor in valores:
                for extremo in EXTREMOS:
                    numero = valor[extremo]
                    inteiros = max(inteiros, numero.adjusted() + 1)
                    decimais = max(decimais, -numero.as_tuple().exponent)
    # Até oito fatores, uma contagem e uma redução. Reserve dígitos para
    # subtotais, anualização e percentuais antes de arredondar a apresentação.
    precisao = max(28, 10 * (inteiros + decimais) + len(str(linhas)) + 8)
    if precisao > MAX_PREC:
        raise EntradaInvalida("valores fora do alcance da aritmética decimal")
    return precisao


def subtotais(linhas):
    por_classe = {}
    for classe in CLASSES:
        grupo = [linha for linha in linhas if linha["classe"] == classe]
        completas = [linha for linha in grupo if "faltam" not in linha]
        if completas:
            por_classe[classe] = somar_projecoes(completas)
            valoracoes = [linha["valoracao"] for linha in completas
                          if "valoracao" in linha and "faltam" not in linha["valoracao"]]
            if valoracoes:
                por_classe[classe]["valoracao"] = somar_projecoes(valoracoes)
    return por_classe


def somar_projecoes(linhas):
    return {"faixa": tuple(map(sum, zip(*(linha["anual"] for linha in linhas)))),
            "procedencia": mais_fraca(linha["procedencia"] for linha in linhas)}


def definicao_linhas(linhas):
    return {id_linha: (l["classe"], l["periodo"], l["fatores"], l.get("valoracao"))
            for id_linha, l in linhas.items()}


def avisos_catalogo(cadeia, referencia):
    if referencia is None:
        return ["cadeia fora do catálogo; candidata ao catálogo só com segunda ocorrência ou decisão do Nobel"]
    detalhes = []
    if cadeia["metrica"] != referencia["metrica"]:
        detalhes.append("métrica")
    linhas = definicao_linhas(cadeia["linhas"])
    originais = definicao_linhas({linha["id"]: linha for linha in referencia["linhas"]})
    detalhes.extend(f"linha fora do catálogo: {id_linha}" for id_linha in linhas if id_linha not in originais)
    detalhes.extend(f"linha do catálogo ausente: {id_linha}" for id_linha in originais if id_linha not in linhas)
    detalhes.extend(f"linha alterada: {id_linha}" for id_linha, linha in linhas.items()
                    if id_linha in originais and linha != originais[id_linha])
    unidades = {fator: v["unidade"] for fator, v in referencia["variaveis"].items()}
    detalhes.extend(f"unidade alterada: {fator}" for fator, unidade in cadeia["unidades"].items()
                    if fator in unidades and unidades[fator] != unidade)
    return [f"definição difere do catálogo ({'; '.join(detalhes)})"] if detalhes else []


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
        id_referencia = cadeia.get("catalogo", id_cadeia)
        referencia = catalogo.get(id_referencia)
        if referencia is None and "catalogo" in cadeia:
            raise EntradaInvalida(f"{id_cadeia}.catalogo: cadeia inexistente ({id_referencia})")
        avisos = avisos_catalogo(cadeia, referencia)
        if cadeia.get("nomeado_por") == "orison":
            avisos.append("problema levantado pela Orison; a conta ainda não o nomeou (MC-GC-07-02)")
        avisos.extend(avisos_evidencia(cadeia["evidencias"], momento))

        linhas = []
        evidencias = cadeia["evidencias"]
        for id_linha, linha in cadeia["linhas"].items():
            calculo = calcular_linha(linha, evidencias, cadeia["unidades"])
            item = {**calculo, "id": id_linha, "classe": linha["classe"], "periodo": linha["periodo"]}
            if "faltam" not in calculo:
                item["anual"] = anualizar(item["faixa"], item["periodo"])
                if linha["reducao"] is not None:
                    faixa, procedencia = multiplicar_faixa(item["faixa"], item["procedencia"], linha["reducao"])
                    item["beneficio"] = {"faixa": faixa, "procedencia": procedencia,
                                        "reducao": linha["reducao"]}
                custo_hora = linha.get("valoracao")
                if custo_hora is not None:
                    custo = evidencias.get(custo_hora)
                    valoracao = {"variavel": custo_hora, "faltam": [custo_hora]}
                    if custo is not None:
                        faixa, procedencia = multiplicar_faixa(item["faixa"], item["procedencia"], custo)
                        valoracao = {"variavel": custo_hora, "faixa": faixa, "procedencia": procedencia,
                                     "anual": anualizar(faixa, item["periodo"]),
                                     "antes_do_live": item["antes_do_live"] or custo["antes_do_live"]}
                    item["valoracao"] = valoracao
            linhas.append(item)

        metrica = cadeia["metrica"]
        metadados = referencia or {}
        proposta = {
            "metrica": metrica,
            "nome": metadados.get("variaveis", {}).get(metrica, {}).get("nome", metrica),
            "formulas": {
                id_linha: (["contagem", *fatores_de_impacto(linha, cadeia["unidades"])]
                           if linha["contagem"] is not None else linha["fatores"])
                for id_linha, linha in cadeia["linhas"].items()
            },
            "valoracoes": {id_linha: linha["valoracao"] for id_linha, linha in cadeia["linhas"].items()
                           if linha.get("valoracao") is not None},
            "metodo_baseline": metadados.get("metodo_baseline", "não disponível no catálogo"),
            "confundidores": metadados.get("confundidores", []),
            "threshold": ("fixado no checkpoint e registrado no First Loop Contract, "
                          "ratificado pela autoridade do cliente"),
        }
        cadeias.append({"id": id_cadeia, "nome": cadeia.get("nome", metadados.get("nome", id_cadeia)),
                        "decisao": cadeia.get("decisao", metadados.get("decisao", "não disponível no catálogo")),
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
            calculo_a = calcular_linha(linha, linha_a, a["unidades"])
            calculo_b = calcular_linha(b["linhas"][id_linha], linha_b, b["unidades"])
            faltam = [fator for fator in linha["fatores"]
                      if fator in calculo_a.get("faltam", ()) or fator in calculo_b.get("faltam", ())]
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


def faixa_formatada(faixa, casas=2):
    return dict(zip(VALORES, (fixo(valor, casas) for valor in faixa)))


def texto_faixa(faixa, sufixo=""):
    return (f"base {faixa['base']}{sufixo} · mínimo {faixa['minimo']}{sufixo}"
            f" · máximo {faixa['maximo']}{sufixo}")


def percentagem(valor):
    return f" ({valor}%)" if valor is not None else ""


def texto_rotulo(item):
    return f"    Rótulo: {item['rotulo']} (procedência mais fraca: {item['procedencia']})"


def texto_lacuna(item):
    return f"  {item['id']}: SEM EVIDÊNCIA (faltam: {', '.join(item['faltam'])})"


def linha_calculada(item, momento):
    comum = {chave: item[chave] for chave in ("id", "classe", "periodo")}
    casas = 2
    if item["classe"] == "horas":
        comum["unidade"] = "h"
        casas = 1
    if "contagem" in item:
        comum["contagem"] = dict(zip(VALORES, map(decimal_texto, item["contagem"])))
    if "faltam" in item:
        return dict(comum, estado="SEM EVIDÊNCIA", faltam=item["faltam"])

    procedencia = item["procedencia"]
    resposta = dict(
        comum, **faixa_formatada(item["faixa"], casas),
        rotulo=rotulo(procedencia, momento, item["antes_do_live"]),
        procedencia=procedencia,
        sensibilidade=[{"fator": fator, "oscilacao": fixo(oscilacao, casas), "percentual": int(fixo(pct, 0))}
                       for fator, oscilacao, pct in item["sensibilidade"]],
    )
    if item["periodo"] != "ano":
        resposta["projecao_ano"] = dict(faixa_formatada(item["anual"], casas), rotulo="PROJEÇÃO")
    if "fatores_faltantes" in item:
        resposta["fatores_faltantes"] = item["fatores_faltantes"]
    if "declarado" in item:
        declarado = item["declarado"]
        procedencia_total = declarado["procedencia"]
        resposta["declarado"] = dict(
            faixa_formatada(declarado["faixa"], casas), dentro_da_faixa=declarado["dentro_da_faixa"],
            rotulo=rotulo(procedencia_total, momento, False), procedencia=procedencia_total,
        )
    if "beneficio" in item:
        valor = item["beneficio"]
        resposta["beneficio"] = dict(
            faixa_formatada(valor["faixa"], casas), rotulo="PROJEÇÃO", procedencia=valor["procedencia"],
            reducao={extremo: decimal_texto(valor["reducao"][extremo]) for extremo in EXTREMOS},
        )
    if "valoracao" in item:
        valor = item["valoracao"]
        if "faltam" in valor:
            resposta["valoracao"] = {"estado": "SEM EVIDÊNCIA", "faltam": valor["faltam"]}
        else:
            resposta["valoracao"] = dict(
                faixa_formatada(valor["faixa"]), variavel=valor["variavel"],
                rotulo=rotulo(valor["procedencia"], momento, valor["antes_do_live"]),
                procedencia=valor["procedencia"],
            )
            if item["periodo"] != "ano":
                resposta["valoracao"]["projecao_ano"] = dict(faixa_formatada(valor["anual"]), rotulo="PROJEÇÃO")
    return resposta


def subtotal_formatado(item, casas=2):
    return dict(faixa_formatada(item["faixa"], casas), rotulo="PROJEÇÃO", procedencia=item["procedencia"])


def relatorio_calculo(snapshot, catalogo):
    with localcontext(prec=precisao_calculo(snapshot)):
        cadeias, classes = calcular(snapshot, catalogo)
    momento = snapshot["momento"]
    for cadeia in cadeias:
        cadeia["linhas"] = [linha_calculada(item, momento) for item in cadeia["linhas"]]
    subtotais_formatados = {}
    for classe, item in classes.items():
        subtotal = subtotal_formatado(item, casas=1 if classe == "horas" else 2)
        if classe == "horas":
            subtotal["unidade"] = "h"
        if "valoracao" in item:
            subtotal["valoracao"] = subtotal_formatado(item["valoracao"])
        subtotais_formatados[classe] = subtotal
    return {
        "conta": snapshot["conta"], "momento": momento, "data": snapshot["data"].isoformat(),
        "dados_ficticios": snapshot["dados_ficticios"], "cadeias": cadeias,
        "subtotais": subtotais_formatados,
        "fora_do_subtotal": [
            f"{cadeia['id']}/{item['id']}" for cadeia in cadeias for item in cadeia["linhas"]
            if "faltam" in item
        ],
        "horas_sem_valoracao": [
            f"{cadeia['id']}/{item['id']}" for cadeia in cadeias for item in cadeia["linhas"]
            if item["classe"] == "horas" and "faltam" not in item
            and ("valoracao" not in item or "faltam" in item["valoracao"])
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
            periodo = PERIODOS[item["periodo"]][0]
            sufixo = " h" if item["classe"] == "horas" else ""
            if "faltam" in item:
                yield texto_lacuna(item)
            else:
                yield f"  {item['id']} [{item['classe']}] por {periodo}: {texto_faixa(item, sufixo)}"
            if "contagem" in item:
                yield f"    Ocorrências por {periodo}: {texto_faixa(item['contagem'])}"
            if "faltam" in item:
                continue
            if "projecao_ano" in item:
                yield f"    projeção por ano: {texto_faixa(item['projecao_ano'], sufixo)}"
            yield texto_rotulo(item)
            sensibilidade = " · ".join(
                f"{f['fator']} {f['oscilacao']}{sufixo} ({f['percentual']}%)" for f in item["sensibilidade"]
            )
            if "fatores_faltantes" in item:
                faltam = ", ".join(item["fatores_faltantes"])
                total = TITULOS_TOTAL[item["procedencia"]]
                sensibilidade = f"{total}, sem decomposição (faltam: {faltam})"
            yield f"    Sensibilidade: {sensibilidade or 'sem faixa'}"
            if "declarado" in item:
                declarado = item["declarado"]
                dentro = "sim" if declarado["dentro_da_faixa"] else "não"
                procedencia = declarado["procedencia"]
                pela_conta = procedencia == "declarada"
                titulo = "Declarado pela conta" if pela_conta else TITULOS_TOTAL[procedencia].capitalize()
                faixa = "faixa declarada" if pela_conta else "faixa do total"
                yield (f"    {titulo}: {texto_faixa(declarado, sufixo)}"
                       f" · calculado dentro da {faixa}: {dentro}"
                       f" · {declarado['rotulo']} (procedência: {procedencia})")
            if "valoracao" in item:
                valor = item["valoracao"]
                if "faltam" in valor:
                    yield f"    Valoração em reais: SEM EVIDÊNCIA (faltam: {', '.join(valor['faltam'])})"
                else:
                    yield (f"    Valoração em reais, não é caixa ({valor['variavel']}) por {periodo}:"
                           f" {texto_faixa(valor)}")
                    if "projecao_ano" in valor:
                        yield f"      projeção por ano: {texto_faixa(valor['projecao_ano'])}"
                    yield f"  {texto_rotulo(valor)}"
            if "beneficio" in item:
                projecao = item["beneficio"]
                r = projecao["reducao"]
                yield (f"  Benefício projetado de {item['id']} por {periodo}: {texto_faixa(projecao, sufixo)}"
                       f" (redução {r['min']} a {r['max']}, provável {r['provavel']})")
                yield texto_rotulo(projecao)

        p = cadeia["proposta"]
        yield "  Para proposta e contrato:"
        yield (f"    Critério de sucesso: {p['metrica']} · {p['nome']}, "
               "relativo à baseline medida no checkpoint")
        for item in cadeia["linhas"]:
            fatores = " × ".join(p["formulas"][item["id"]])
            if item["classe"] == "horas":
                variavel = p["valoracoes"].get(item["id"])
                sufixo = f" (valoração por {variavel}, não é caixa)" if variavel else ""
                yield f"    Conversão em horas da equipe, não é critério de sucesso: {fatores}{sufixo}"
            else:
                yield f"    Conversão em reais, não é critério de sucesso: {fatores}"
        yield f"    Método da baseline: {p['metodo_baseline']}"
        yield f"    Confundidores: {'; '.join(p['confundidores']) or 'nenhum informado'}"
        yield f"    Threshold: {p['threshold']}"

    yield "Subtotais por classe, sem somar classes entre si; supõem cadeias sem custo em comum:"
    for classe, item in resposta["subtotais"].items():
        sufixo = " h" if classe == "horas" else ""
        yield (f"  {classe} projeção por ano: {texto_faixa(item, sufixo)} · rótulo {item['rotulo']}"
               f" (procedência mais fraca: {item['procedencia']})")
        if "valoracao" in item:
            valor = item["valoracao"]
            yield (f"    valoração em reais, não é caixa: {texto_faixa(valor)} · rótulo {valor['rotulo']}"
                   f" (procedência mais fraca: {valor['procedencia']})")
    if resposta["fora_do_subtotal"]:
        yield f"  Fora do subtotal: {', '.join(resposta['fora_do_subtotal'])}"
    if resposta["horas_sem_valoracao"]:
        yield f"  Horas sem valoração: {', '.join(resposta['horas_sem_valoracao'])}"


def desvio_texto(valor):
    return fixo(valor, casas=1, sinal=True) if valor is not None else None


def linha_reconciliada(item):
    resposta = {chave: item[chave] for chave in ("id", "classe", "periodo")}
    casas = 2
    if item["classe"] == "horas":
        resposta["unidade"] = "h"
        casas = 1
    if "faltam" in item:
        return dict(resposta, estado="SEM EVIDÊNCIA", faltam=item["faltam"])

    resposta.update(antes=fixo(item["antes"], casas), depois=fixo(item["depois"], casas),
                    desvio_percentual=desvio_texto(item["desvio"]),
                    rotulo_antes=item["rotulo_antes"], rotulo_depois=item["rotulo_depois"])
    if "dentro_da_faixa" in item:
        resposta["dentro_da_faixa"] = item["dentro_da_faixa"]
    else:
        resposta.update(
            variacao_total=fixo(item["total"], casas, sinal=True),
            efeito_metrica=fixo(item["efeito"], casas, sinal=True),
            demais_variaveis=fixo(item["restante"], casas, sinal=True),
            metrica=item["metrica"], metrica_antes=decimal_texto(item["metrica_antes"]),
            metrica_depois=decimal_texto(item["metrica_depois"]),
        )
        if item["periodo"] != "ano":
            total, efeito = anualizar((item["total"], item["efeito"]), item["periodo"])
            resposta["projecao_ano"] = {"variacao_total": fixo(total, casas, sinal=True),
                                       "efeito_metrica": fixo(efeito, casas, sinal=True),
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
            sufixo = " h" if l["classe"] == "horas" else ""
            if "dentro_da_faixa" in l:
                dentro = "sim" if l["dentro_da_faixa"] else "não"
                yield (f"{prefixo} {l['rotulo_antes']} {l['antes']}{sufixo}"
                       f" → {l['rotulo_depois']} {l['depois']}{sufixo}{desvio_pct}"
                       f" · dentro da faixa estimada: {dentro}")
                continue
            yield (f"{prefixo} baseline {l['antes']}{sufixo} → depois {l['depois']}{sufixo}"
                   f" · variação total {l['variacao_total']}{sufixo}{desvio_pct}")
            yield (f"    efeito da métrica {l['metrica']} ({l['metrica_antes']} → {l['metrica_depois']}),"
                   f" demais na baseline: {l['efeito_metrica']}{sufixo}"
                   f" · demais variáveis: {l['demais_variaveis']}{sufixo}")
            if "projecao_ano" in l:
                p = l["projecao_ano"]
                yield (f"    projeção por ano: variação total {p['variacao_total']}{sufixo}"
                       f" · efeito da métrica {p['efeito_metrica']}{sufixo}")
            if l["rotulo_antes"] != "BASELINE MEDIDA" or l["rotulo_depois"] != "MEDIÇÃO APÓS O LIVE":
                yield (f"    Rótulo em {a['momento']}: {l['rotulo_antes']} "
                       f"· em {b['momento']}: {l['rotulo_depois']}")

        limiar = cadeia["limiar"]
        if limiar:
            medido = limiar["medido"] if limiar["medido"] is not None else "—"
            yield (f"  Limiar: {limiar['variavel']} {limiar['operador']} {limiar['valor']}"
                   f" · medido {medido} → {limiar['estado']}"
                   " (comparação numérica; o veredito é da testar-outcome)")


def texto_hipoteses(resposta, com_cnae):
    yield f"{resposta['rotulo']} · cadeias não declaradas pela conta"
    setor = resposta["setor"]
    if setor:
        yield (f"Setor: {setor['nome']} · CNAE {setor['cnae']} pelo prefixo {setor['prefixo']}"
               f" · confiança do mapa {setor['confianca']}")
    elif com_cnae:
        yield "Setor: sem mapa para o CNAE principal; áreas pelas cadeias que casam"
    for secundario in resposta["setores_secundarios"]:
        cnae = secundario["cnae"]
        yield (f"Setor secundário: {secundario['nome']} pelo CNAE {cnae};"
               f" rode com --cnae {cnae} primeiro para ver as áreas dele")
    for area in resposta["areas"]:
        yield f"Área {area['nome']}"
        for cadeia in area["cadeias"]:
            yield f"  Triagem {cadeia['id']}: {cadeia['triagem']}"
        for cadeia in area["cadeias"]:
            if cadeia["completa"]:
                yield f"  Cadeia {cadeia['id']} · {cadeia['nome']}"
                if "casou_em" in cadeia:
                    yield f"    Casou em: {cadeia['casou_em']}"
                yield f"    Decisão do loop: {cadeia['decisao']}"
                yield f"    Sintomas a observar: {'; '.join(cadeia['sintomas'])}"
                for fator, pergunta in cadeia["perguntas"].items():
                    yield f"    {fator}: {pergunta}"
                yield f"    Confiança: {cadeia['confianca']}"
        demais = [cadeia["id"] for cadeia in area["cadeias"] if not cadeia["completa"]]
        if demais:
            yield f"  Demais cadeias da área, perguntas com --todas: {', '.join(demais)}"
    if resposta["fora_do_limite"]:
        yield f"Fora do limite: {', '.join(resposta['fora_do_limite'])}"
    yield "Para a reunião:"
    for item in resposta["para_a_reuniao"]:
        yield f"  - {item}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--catalogo", type=Path, default=CATALOGO)
    subcomandos = parser.add_subparsers(dest="comando", required=True)

    h = subcomandos.add_parser("hipoteses")
    h.add_argument("--cnae", action="append", default=[])
    h.add_argument("--area")
    h.add_argument("--sintoma")
    h.add_argument("--todas", action="store_true")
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
                print(esqueleto(catalogo["cadeias"], args.cadeia, args.conta, args.momento, data))
                return 0
            if args.comando == "hipoteses":
                resposta = hipoteses(catalogo, args.cnae, args.area, args.sintoma, args.todas)
                renderizar = lambda resposta: texto_hipoteses(resposta, com_cnae=bool(args.cnae))
            else:
                snapshot = validar_snapshot(ler_yaml(args.snapshot))
                resposta = relatorio_calculo(snapshot, catalogo["cadeias"])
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
