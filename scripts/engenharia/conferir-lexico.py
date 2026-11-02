#!/usr/bin/env python3
"""Lista suspeitas lexicais para triagem humana, sem alterar arquivos.

Uso: python3 scripts/engenharia/conferir-lexico.py [--lexico JSON] CAMINHO ...
"""
import argparse
import json
import re
import sys
from pathlib import Path

PADRAO = Path.home() / "Palantir/fontes/lexico/entradas-2026-10-19.json"
CONFIG = Path(__file__).with_name("lexico-aliases.yaml")
ESTADOS = {"CANDIDATO", "NÃO TRADUZIDO", "REJEITADO"}


def padrao(termo, sensivel=False):
    return re.compile(r"(?<![\w-])" + re.escape(termo).replace(r"\ ", r"\s+") +
                      r"(?![\w-])", 0 if sensivel else re.IGNORECASE)


def carregar(path):
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    dados = json.loads(path.read_text(encoding="utf-8"))["results"]
    if not isinstance(dados, list):
        raise ValueError("results deve ser uma lista")
    termos = []
    for item in dados:
        nome, estado = item["Termo"], item["Estado"]
        if not isinstance(nome, str) or not isinstance(estado, str):
            raise ValueError("Termo e Estado devem ser strings")
        if estado not in ESTADOS and nome.casefold() != "workflow":
            continue
        for alias in config["aliases"].get(nome, [nome]):
            termos.append((nome, estado, alias, padrao(alias, alias in config["case_sensitive"])))
    termos.sort(key=lambda item: (-len(item[2]), item[2].casefold()))
    return termos, config["gates"]


def partes(linhas):
    """Separa texto visível de declarações locais; preserva números de linha."""
    visiveis, declaracoes = [], []
    cerca = None
    linguagem = False
    declaracao = False
    for linha in linhas:
        abertura = re.match(r"^\s*(`{3,}|~{3,})", linha)
        if abertura:
            marca = abertura.group(1)
            if cerca is None:
                cerca = (marca[0], len(marca))
            elif marca[0] == cerca[0] and len(marca) >= cerca[1]:
                cerca = None
            visiveis.append("")
            continue
        if cerca:
            visiveis.append("")
            continue
        titulo = re.match(r"^\s*#{1,6}\s+(.+?)\s*$", linha)
        if titulo:
            linguagem = bool(re.match(r"Linguagem\b", titulo.group(1), re.I))
            declaracao = False
            visiveis.append("")
            continue
        if linguagem and linha.lstrip().startswith("|"):
            declaracoes.append(linha)
            visiveis.append("")
            continue
        if re.match(r"^Linguagem:", linha, re.I):
            declaracao = True
        if declaracao and not linha.strip():
            declaracao = False
        if declaracao:
            declaracoes.append(linha)
            visiveis.append("")
            continue
        visiveis.append(linha)
    return visiveis, declaracoes


def conferir(path, termos, gates):
    linhas = path.read_text(encoding="utf-8").splitlines()
    visiveis, declaracoes = partes(linhas)
    declarados = set()
    tabela = [linha for linha in declaracoes if linha.lstrip().startswith("|")]
    for linha in tabela:
        celulas = linha.split("|")
        if len(celulas) >= 4:
            for nome, estado, alias, rx in termos:
                if estado == celulas[2].strip().upper() and rx.search(celulas[1]):
                    declarados.add(nome)
    texto = " ".join(linha for linha in declaracoes if linha not in tabela)
    # Cada cláusula com estado declara apenas os termos que a precedem.
    for segmento in re.split(r"[;|]", texto):
        for grupo in re.finditer(r"(.*?)(NÃO TRADUZIDO|CANDIDATO|TRADUZIDO|REJEITADO)\b", segmento, re.I):
            estado = grupo.group(2).upper()
            for nome, esperado, alias, rx in termos:
                if esperado == estado and rx.search(grupo.group(1)):
                    declarados.add(nome)
    achados = {}
    for numero, linha in enumerate(visiveis, 1):
        linha = re.sub(r"(`+).*?\1", " ", linha)
        linha = re.sub(r"https?://\S+|(?<!\w)(?:~?/|\.{1,2}/|[\w.-]+/)[\w./~#?=&%+-]*", " ", linha)
        for gate in gates:
            linha = re.sub(re.escape(gate), " ", linha, flags=re.I)
        ocupados = []
        for nome, estado, alias, rx in termos:
            for match in rx.finditer(linha):
                if any(match.start() < fim and match.end() > inicio for inicio, fim in ocupados):
                    continue
                ocupados.append(match.span())
                if nome.casefold() == "workflow":
                    antes, depois = linha[:match.start()], linha[match.end():]
                    if (re.search(r"(?:Operational|Execution)\s+$", antes, re.I)
                        or re.match(r"\s+(?:da|do|de)\s+Elpis\b", depois, re.I)
                        or re.search(r"(?:qualificad[oa]|qualificar)", linha, re.I)):
                        continue
                    motivo = "workflow sem qualificador"
                elif estado != "REJEITADO" and nome in declarados:
                    continue
                elif estado != "REJEITADO" and re.match(
                        r'[”"’]*\s*\[' + re.escape(estado) + r'\]', linha[match.end():], re.I):
                    continue
                else:
                    motivo = "termo rejeitado" if estado == "REJEITADO" else "sem declaração local"
                chave = (nome, estado, motivo)
                if chave not in achados:
                    achados[chave] = [numero, 0]
                achados[chave][1] += 1
    return [(linha, nome, estado, quantidade, motivo)
            for (nome, estado, motivo), (linha, quantidade) in achados.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lexico", type=Path, default=PADRAO)
    parser.add_argument("caminhos", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        termos, gates = carregar(args.lexico.expanduser())
        arquivos = set()
        for caminho in args.caminhos:
            caminho = caminho.expanduser()
            if caminho.is_file():
                arquivos.add(caminho)
            elif caminho.is_dir():
                arquivos.update(p for p in caminho.rglob("*.md") if p.is_file())
            else:
                raise ValueError(f"caminho inexistente: {caminho}")
        total = ocorrencias = 0
        for arquivo in sorted(arquivos):
            for linha, termo, estado, quantidade, motivo in conferir(arquivo, termos, gates):
                print(f"{arquivo}:{linha}: {termo} | {estado} | {quantidade} ocorrência(s) | {motivo}")
                total += 1
                ocorrencias += quantidade
        print(f"Resumo: {len(arquivos)} arquivo(s), {total} suspeita(s), {ocorrencias} ocorrência(s).")
        return int(total > 0)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
