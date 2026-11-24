#!/usr/bin/env python3
"""Monta shortlist e lista de ligação locais e registra contas no CRM por CNPJ.

Apify só roda com orçamento explícito. Sócios ficam nos arquivos locais
privados: a shortlist e a lista de ligação ao lado dela. Conta já listada em
shortlist anterior fica de fora, salvo com --repetir. As escritas externas
passam pelos adaptadores tipados. Em caso de incerteza, reconcilie pelo run_id
do Apify ou pelo CNPJ no CRM antes de retomar.
"""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
from importlib import import_module
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from uuid import uuid4

# A execução da CLI não deve gravar caches Python junto aos mecanismos.
if __name__ == "__main__":
    sys.dont_write_bytecode = True

import apify
import crm
import lugares
from lugares import SUFIXO_SOCIAL


pj = import_module("contatos-pj")
SCRIPTS = Path(__file__).resolve().parent
AMBIENTE = {
    "base_local_ausente", "base_cnpj_ausente", "base_overture_ausente",
    "esquema_simples_ausente_recarregue_a_base",
    "duckdb_falhou", "duckdb_saida_invalida", "sqlite_falhou", "oposicao_invalida",
    "guarda_recusou", "credencial_preinjetada", "credencial_ausente",
    "operacao_apify_indisponivel", "post_anterior_indeterminado", "teto_mensal",
    "falha_local", "io_falhou", "subprocesso_indisponivel",
    "credencial_ou_acesso_recusado", "transporte_crm_indisponivel",
    "fonte_fora_do_escopo", "pagina_fora_do_escopo", "esquema_divergente",
}
FALHAS_INDIVIDUAIS = {
    "cnpj_invalido", "cnpj_ausente_no_recorte_local", "robots_bloqueou",
    "endereco_de_rede_nao_publico", "redirecionamento_fora_do_dominio",
    "site_indisponivel", "tempo_site_excedido", "escrita_indeterminada", "chave_duplicada",
    "cnae_invalido", "nome_invalido",
}
ORDEM_PORTE = {"05": 3, "03": 2, "01": 1}
FINALIDADE = "Qualificar conta da shortlist para inteligência comercial B2B da Orison."
PAGINAS_CNPJ = 50
# Qualificações da Receita com poder de gestão, na ordem de quem pedir na ligação.
DECISORES = ("49", "05", "65", "50", "16", "10", "28", "74", "70", "73", "72")
# Sócio menor ou incapaz não é contato comercial.
FORA_DA_LIGACAO = {"29", "30", "58", "67", "68"}
# Menor pode ser sócio sem administrar (Código Civil, art. 974, § 3º) e entra no
# quadro com qualificação própria, barrada acima. A faixa 1 (0 a 12 anos) também
# fica fora; faixa ausente (base v2) não bloqueia (decisão do Nobel, 24-11-2026).
FAIXA_MENOR = "1"
# Número compartilhado (provável contador) não entra na lista de ligação.
ORIGEM_LIGACAO = {"receita_e_publico": "Receita e fonte pública", "publico": "site ou Overture",
                  "receita": "Receita", "google": "Google"}
PORTES = {"01": "microempresa", "03": "pequeno porte", "05": "demais portes"}
PARTICULAS = {"da", "das", "de", "do", "dos", "e"}
UF_POR_NOME = dict(zip(
    ("acre", "alagoas", "amapa", "amazonas", "bahia", "ceara", "distrito federal",
     "espirito santo", "goias", "maranhao", "mato grosso", "mato grosso do sul",
     "minas gerais", "para", "paraiba", "parana", "pernambuco", "piaui",
     "rio de janeiro", "rio grande do norte", "rio grande do sul", "rondonia",
     "roraima", "santa catarina", "sao paulo", "sergipe", "tocantins"),
    "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split(),
    strict=True,
))


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise pj.Falha("argumentos_invalidos")


def argumentos(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="operacao", required=True)
    busca = sub.add_parser("montar", allow_abbrev=False)
    busca.add_argument("--nome", type=str.strip)
    busca.add_argument("--cnae")
    busca.add_argument("--incluir-cnae-secundario", action="store_true")
    busca.add_argument("--municipio", type=str.strip)
    busca.add_argument("--uf", type=str.upper)
    busca.add_argument("--porte")
    busca.add_argument("--simples", type=str.lower, choices=("s", "n"))
    busca.add_argument("--capital-min")
    busca.add_argument("--somente-matriz", action="store_true")
    busca.add_argument("--natureza-juridica")
    busca.add_argument("--limite", type=int, default=30)
    busca.add_argument("--orcamento-usd", default="0")
    busca.add_argument("--categoria-apify", type=str.strip)
    busca.add_argument("--repetir", action="store_true")
    sub.add_parser("registrar", allow_abbrev=False).add_argument("id")
    sub.add_parser("ligacoes", allow_abbrev=False).add_argument("id")
    alvo = sub.add_parser("opor", allow_abbrev=False).add_mutually_exclusive_group(required=True)
    for chave in ("cnpj", "telefone", "dominio"):
        alvo.add_argument("--" + chave)
    args = parser.parse_args(argv)
    if args.operacao == "montar":
        if not (args.nome or args.cnae) or not 1 <= args.limite <= 100:
            raise pj.Falha("filtros_ou_limite_invalidos")
        args.orcamento = apify.microusd(args.orcamento_usd)
        if args.orcamento > apify.TETO_EXECUCAO:
            raise pj.Falha("teto_por_execucao", etapa="apify")
    elif args.operacao == "opor":
        args.chave, valor = next((chave + "s", valor) for chave, valor in
                                 (("cnpj", args.cnpj), ("telefone", args.telefone), ("dominio", args.dominio))
                                 if valor is not None)
        args.valor = pj.CHAVES_OPOSICAO[args.chave](valor)
        if args.valor is None:
            raise pj.Falha("valor_de_oposicao_invalido")
    elif not re.fullmatch("[0-9a-f]{32}", args.id):
        raise pj.Falha("id_shortlist_invalido")
    return args


def objeto(texto):
    try:
        dado = json.loads(texto)
    except (ValueError, TypeError):
        return {}
    return dado if isinstance(dado, dict) else {}


def executar(etapa, *args):
    comando = [sys.executable, "-B", str(SCRIPTS / f"{etapa}.py"), *args]
    if etapa == "crm":
        comando[:0] = ["secret-run", "NOTION_CRM_API_TOKEN", "--"]
    try:
        resposta = subprocess.run(comando, capture_output=True, text=True,
                                  stdin=subprocess.DEVNULL, timeout=180, errors="replace")
    except subprocess.TimeoutExpired:
        erro = {"crm": "escrita_indeterminada", "apify": "operacao_apify_indisponivel"}
        raise pj.Falha(erro.get(etapa, "tempo_etapa_excedido"), etapa=etapa) from None
    except OSError:
        raise pj.Falha("subprocesso_indisponivel", etapa=etapa) from None
    dado = objeto(resposta.stdout) or objeto(resposta.stderr)
    if not resposta.returncode and dado.get("resultado") not in (None, "FALHOU", "INDETERMINADO"):
        return dado
    erro = dado.get("erro")
    if dado.get("http") in (401, 403) and etapa in {"apify", "crm"}:
        erro = "credencial_ou_acesso_recusado"
    elif not dado and resposta.returncode and etapa == "crm":
        erro = "transporte_crm_indisponivel"
    elif not isinstance(erro, str) or erro not in AMBIENTE | FALHAS_INDIVIDUAIS:
        erro = "falha_etapa"
    raise pj.Falha(erro, etapa=etapa)


def registros(dado, chave, etapa):
    valores = dado.get(chave)
    if not isinstance(valores, list) or any(not isinstance(item, dict) for item in valores):
        raise pj.Falha("resposta_invalida", etapa=etapa)
    return valores


def falha_individual(candidato, etapa, erro):
    if erro.dados["erro"] in AMBIENTE:
        raise erro
    candidato["falhas"][etapa] = erro.dados["erro"]


def combinar_contatos(candidato, fonte):
    dados = pj.contatos(
        pj.itens(candidato.get("sites")) + pj.itens(fonte.get("sites")) + pj.itens(fonte.get("site")),
        pj.itens(candidato.get("telefones")) + pj.itens(fonte.get("telefones")),
        pj.itens(candidato.get("emails_institucionais")) + pj.itens(fonte.get("emails_institucionais")),
        pj.itens(candidato.get("redes")) + pj.itens(fonte.get("redes")),
    )
    dados["site"] = candidato.get("site") or pj.site_pj(fonte.get("site")) or dados["site"]
    candidato.update(dados)


def cruzar_overture(candidatos):
    if not candidatos:
        return None, 0, 0
    dados = executar("lugares", "casar", *candidatos)
    casamentos = {item.get("cnpj"): item for item in registros(dados, "casamentos", "lugares")}
    suprimidos = casados = 0
    for cnpj in list(candidatos):
        item = casamentos.get(cnpj)
        # A Overture omite CNPJs e casamentos sob oposição.
        if item is None or pj.em_oposicao(item, pj.carregar_oposicao()):
            del candidatos[cnpj]
            suprimidos += 1
            continue
        candidato = candidatos[cnpj]
        status = item.get("resultado")
        if status == "CASADO":
            combinar_contatos(candidato, item)
            candidato["overture"] = {campo: item[campo] for campo in
                                     ("id_overture", "confianca", "evidencia_casamento", "fontes")
                                     if campo in item}
            candidato["site_crm"] = candidato["site"]
            candidato["telefones_crm"] = candidato["telefones"]
            casados += 1
        elif status != "SEM_CASAMENTO":
            candidato["falhas"]["lugares"] = {"AMBIGUO": "casamento_ambiguo",
                                             "CNPJ_AUSENTE": "cnpj_ausente_no_recorte_local"}.get(
                                                 status, "resposta_invalida")
    return dados.get("atribuicao"), suprimidos, casados


def nome_comercial(nome):
    return re.sub(SUFIXO_SOCIAL, "", pj.normalizar(nome if isinstance(nome, str) else ""))


def uf_apify(estado):
    nome = pj.normalizar(estado).removeprefix("state of ").removeprefix("estado de ")
    return UF_POR_NOME.get(nome, estado.strip().upper().removeprefix("BR-"))


def nota_apify(lugar, estabelecimento):
    # Mesma régua de lugares.casar. Sem prova de endereço, vale a regra
    # anterior: nome exato, município e UF, com unicidade nos dois lados.
    pontos = lugares.nota(lugar, estabelecimento)[0]
    local = lugar["enderecos"][0]
    if (not pontos and local["uf"] == estabelecimento["uf"]
            and local["municipio_normalizado"] == pj.normalizar(estabelecimento["municipio"])
            and lugares.tipo_de_nome(lugar["nome_normalizado"],
                                     lugares.nomes_cadastrais(estabelecimento)) == "exato"):
        return 60
    return pontos


def cruzar_apify(candidatos, locais):
    # O endereço cadastral serve só ao casamento e não entra na shortlist.
    ficha = lugares.cadastro(pj.dados_orison() / "cnpj/cnpj.sqlite", list(candidatos))
    por_cnpj = {}
    ambiguos = set()
    for lugar in locais:
        if not all(isinstance(lugar.get(c), str) for c in ("nome", "municipio", "uf", "place_id")):
            continue
        texto = {campo: lugar[campo] if isinstance(lugar.get(campo), str) else None for campo in ("cep", "endereco")}
        adaptado = {"nome_normalizado": nome_comercial(lugar["nome"]), "enderecos": [
            {"municipio_normalizado": pj.normalizar(lugar["municipio"]), "uf": uf_apify(lugar["uf"]), **texto}]}
        notas = {cnpj: nota_apify(adaptado, ficha[cnpj]) for cnpj in candidatos if cnpj in ficha}
        maior = max(notas.values(), default=0)
        cnpjs = [cnpj for cnpj, pontos in notas.items() if maior and pontos == maior]
        if len(cnpjs) == 1:
            por_cnpj.setdefault(cnpjs[0], {})[lugar["place_id"]] = (maior, lugar)
        elif cnpjs:
            ambiguos.update(cnpjs)
    for cnpj, achados in por_cnpj.items():
        maior = max(pontos for pontos, _ in achados.values())
        melhores = [lugar for pontos, lugar in achados.values() if pontos == maior]
        if len(melhores) != 1:
            ambiguos.add(cnpj)
        if cnpj in ambiguos:
            continue
        lugar = melhores[0]
        candidato = candidatos[cnpj]
        sites = {pj.dominio(site) for site in pj.itens(lugar.get("sites")) + pj.itens(lugar.get("site"))} - {None}
        telefones = set(pj.itens(lugar.get("telefones")))
        if ((sites and candidato.get("site") and pj.dominio(candidato["site"]) not in sites)
                or (telefones and candidato.get("telefones") and not telefones.intersection(candidato["telefones"]))):
            candidato["falhas"]["apify"] = "contatos_divergentes"
            continue
        combinar_contatos(candidato, lugar)
        candidato["apify"] = {campo: lugar[campo] for campo in
                             ("place_id", "nota_google", "quantidade_avaliacoes") if campo in lugar}
    for cnpj in ambiguos:
        candidatos[cnpj]["falhas"]["apify"] = "casamento_ambiguo"


def consultar_apify(args, candidatos):
    recibo = {"resultado": "SEM_ORCAMENTO", "gasto_usd": 0, "locais": 0, "limite_atingido": False}
    if not args.orcamento or not candidatos:
        if args.orcamento:
            recibo["resultado"] = "SEM_CANDIDATOS"
        return recibo

    # Orçamento positivo habilita também nota/contagem para contas já completas.
    recortes = {(c["municipio"], c["uf"]) for c in candidatos.values()
                if c.get("municipio") and c.get("uf") in apify.UF}
    if len(recortes) != 1:
        raise pj.Falha("apify_recorte_exige_municipio_uf", etapa="apify")
    municipio, uf = recortes.pop()
    descricao = next((c["cnae_descricao"] for c in candidatos.values() if c.get("cnae_descricao")), "")
    categoria = args.categoria_apify or args.nome or descricao
    limite = min(args.limite, len(candidatos), (args.orcamento - apify.PRECO_INICIO) // apify.PRECO_LUGAR)
    if limite < 1:
        raise pj.Falha("orcamento_insuficiente_para_limite", etapa="apify")
    apify.opcoes_busca(categoria, municipio, uf, limite, args.orcamento, "sync")
    dados = executar("apify", "buscar-locais", "--categoria", categoria, "--municipio", municipio,
                     "--uf", uf, "--limite", str(limite), "--orcamento-usd",
                     str(Decimal(args.orcamento) / apify.UNIDADE))
    status = dados["resultado"]
    identificador = apify.atomo(dados.get("run_id"))
    prazo = time.monotonic() + 300
    try:
        while status in apify.EM_CURSO and time.monotonic() < prazo:
            time.sleep(3)
            dados = executar("apify", "consultar-execucao", "--run-id", identificador)
            status = dados["resultado"]
            if dados.get("run_id") != identificador:
                raise pj.Falha("run_divergente", etapa="apify")
        if status == "SUCCEEDED" and "locais" not in dados:
            dados = executar("apify", "obter-resultados", "--run-id", identificador)
            status = dados["resultado"]
            if dados.get("run_id") != identificador:
                raise pj.Falha("run_divergente", etapa="apify")
    except pj.Falha as erro:
        raise pj.Falha(erro.dados["erro"], etapa="apify", run_id=identificador,
                       gasto_usd=dados.get("custo_real_usd")) from None
    if status in {"CACHE", "SUCCEEDED"}:
        locais = registros(dados, "locais", "apify")
        cruzar_apify(candidatos, locais)
    else:
        locais = []
        erro = "apify_execucao_pendente" if status in apify.EM_CURSO else "apify_execucao_falhou"
        for candidato in candidatos.values():
            candidato["falhas"]["apify"] = erro
    return {"resultado": status, "run_id": identificador, "locais": len(locais),
            "limite_atingido": len(locais) >= limite, "limite": limite,
            "reserva_usd": dados.get("reserva_usd"),
            "gasto_usd": 0 if status == "CACHE" else dados.get("custo_real_usd")}


def ler_site(candidato):
    try:
        dados = executar("sites", "enriquecer", "--url", candidato["site"], "--cnpj", candidato["cnpj"])
    except pj.Falha as erro:
        falha_individual(candidato, "sites", erro)
        return "FALHOU"
    if dados["resultado"] == "OK":
        combinar_contatos(candidato, dados)
        candidato["site_crm"] = candidato.get("site_crm") or pj.site_pj(dados.get("site"))
        candidato["telefones_crm"] = sorted(set(pj.itens(candidato.get("telefones_crm"))
                                                  + pj.itens(dados.get("telefones"))))
    elif dados["resultado"] != "SUPRIMIDO":
        candidato["falhas"]["sites"] = "site_em_curso" if dados["resultado"] == "EM_CURSO" else "resposta_invalida"
    return dados["resultado"]


def telefones_compartilhados(candidato):
    return {numero: item.get("empresas_no_numero")
            for item in candidato.get("telefones_receita") or []
            if isinstance(item, dict) and item.get("compartilhado")
            and (numero := pj.telefone(item.get("numero")))}


def telefones_de_contato(candidato, oposicao):
    """Números para ligação, do mais confiável ao menos confiável.

    Ordem: Receita confirmada por outra fonte, público (Overture ou site),
    Receita e Google. O do Google entra no CRM por decisão do Nobel em
    21-11-2026. O bloqueio por compartilhamento ou oposição vale para toda fonte.
    """
    publicos = pj.itens(candidato.get("telefones_crm"))
    todos = pj.itens(candidato.get("telefones"))
    receita = [item for item in candidato.get("telefones_receita") or []
               if isinstance(item, dict) and isinstance(item.get("numero"), str)]
    proprios = [item["numero"] for item in receita if not item.get("compartilhado")]
    contato, vistos = [], telefones_compartilhados(candidato).keys() | oposicao["telefones"]
    grupos = (([n for n in proprios if n in todos], "receita_e_publico"), (publicos, "publico"),
              (proprios, "receita"), (todos, "google"))
    for numeros, origem in grupos:
        for valor in numeros:
            numero = pj.telefone(valor)
            if numero and numero not in vistos:
                vistos.add(numero)
                contato.append({"numero": numero, "origem": origem})
    candidato["telefones_contato"] = contato
    candidato["telefones_crm"] = [item["numero"] for item in contato]


def ordem(candidato):
    nota = candidato.get("apify", {}).get("nota_google")
    capital = candidato.get("capital_social")
    return (not candidato.get("site"), not candidato.get("emails_institucionais"),
            not candidato.get("telefones_contato"), -ORDEM_PORTE.get(candidato.get("porte"), 0),
            -nota if type(nota) in (int, float) and 0 <= nota <= 5 else 1,
            -float(capital) if type(capital) in (int, float) and capital >= 0 else 0.0,
            candidato["cnpj"])


def consultar_quadro(pasta, identificador, candidato):
    cnpj = candidato["cnpj"]
    evento = {"id": identificador, "cnpj": cnpj, "finalidade": FINALIDADE,
              "fonte": "Receita Federal (base local)", "data": datetime.now(timezone.utc).isoformat()}
    caminho = pasta / "auditoria-quadro.jsonl"
    with os.fdopen(os.open(caminho, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600), "a",
                   encoding="utf-8") as log:
        log.write(json.dumps(evento, ensure_ascii=True) + "\n")
        log.flush()
        os.fsync(log.fileno())
    try:
        dados = executar("cnpj", "consultar", "--cnpj", cnpj)
        if (not isinstance(dados.get("cadastro"), dict) or dados["cadastro"].get("cnpj") != cnpj
                or not isinstance(dados.get("competencia"), str)):
            raise pj.Falha("resposta_invalida")
        candidato["quadro"] = {"fonte": evento["fonte"], "competencia": dados["competencia"],
                               **indicacoes_do_quadro(registros(dados, "socios", "cnpj"))}
    except pj.Falha as erro:
        falha_individual(candidato, "quadro", erro)


def gravar(caminho, texto):
    # Arquivo temporário nasce 0600 e substitui o destino de forma atômica.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=caminho.parent, delete=False) as arquivo:
        temporario = Path(arquivo.name)
        try:
            arquivo.write(texto)
            arquivo.flush()
            os.fsync(arquivo.fileno())
            temporario.replace(caminho)
        finally:
            temporario.unlink(missing_ok=True)


def salvar(pasta, identificador, dados):
    gravar(pasta / f"{identificador}.json", json.dumps(dados, ensure_ascii=True, allow_nan=False, indent=2) + "\n")


def ja_listados(pasta):
    """CNPJs que já entraram em alguma shortlist local."""
    vistos = set()
    for arquivo in pasta.glob("*.json"):
        if re.fullmatch("[0-9a-f]{32}", arquivo.stem):
            for candidato in objeto(arquivo.read_text(encoding="utf-8")).get("candidatos") or []:
                if isinstance(candidato, dict) and isinstance(candidato.get("cnpj"), str):
                    vistos.add(candidato["cnpj"])
    return vistos


def buscar_cnpj(filtros, excluir):
    """Até 100 cadastros fora de `excluir`, paginando a busca local por CNPJ."""
    argumentos = []
    for campo, valor in filtros.items():
        flag = "--" + campo.replace("_", "-")
        if valor is True:
            argumentos.append(flag)
        elif valor is not None and valor is not False:
            argumentos.extend((flag, str(valor)))
    encontrados, depois, ignorados = [], [], 0
    for _ in range(PAGINAS_CNPJ):
        busca = executar("cnpj", "buscar", "--limite", "100", *argumentos, *depois)
        lote = registros(busca, "empresas", "cnpj")
        novos = [ficha for ficha in lote if ficha.get("cnpj") not in excluir]
        ignorados += len(lote) - len(novos)
        encontrados += novos
        if len(encontrados) >= 100 or len(novos) == len(lote) or not busca.get("truncado"):
            break
        depois = ["--depois", str(lote[-1].get("cnpj"))]
    truncado = len(encontrados) > 100 or bool(busca.get("truncado"))
    return busca.get("competencia"), encontrados[:100], truncado, ignorados


def nome_proprio(nome):
    return " ".join(p if p in PARTICULAS else p.capitalize() for p in nome.lower().split())


def telefone_nacional(numero):
    digitos = numero.removeprefix("+55")
    if digitos == numero or len(digitos) not in (10, 11):
        return numero
    tipo = "celular" if len(digitos) == 11 else "fixo"
    return f"({digitos[:2]}) {digitos[2:-4]}-{digitos[-4:]}, {tipo}"


def formatar_cnpj(cnpj):
    return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"


def ano(data):
    texto = str(data or "")
    return texto[:4] if re.fullmatch(r"[12][0-9]{3}(-?[0-9]{2}){2}", texto) else None


def codigo_qualificacao(socio):
    return str(socio.get("codigo_qualificacao") or "").zfill(2)


def formatar_capital(valor):
    if type(valor) not in (int, float) or valor <= 0:
        return None
    inteiro, centavos = f"{valor:,.2f}".split(".")
    return f"capital R$ {inteiro.replace(',', '.')},{centavos}"


def pessoas_para_ligar(socios):
    """Sócios pessoa física: quem tem gestão primeiro, depois por antiguidade."""
    pessoas = [s for s in socios if isinstance(s, dict) and s.get("tipo") in ("2", "3")
               and isinstance(s.get("nome"), str) and s["nome"].strip()
               and codigo_qualificacao(s) not in FORA_DA_LIGACAO
               and str(s.get("faixa_etaria") or "") != FAIXA_MENOR]
    return sorted(pessoas, key=lambda s: (
        DECISORES.index(codigo_qualificacao(s)) if codigo_qualificacao(s) in DECISORES else len(DECISORES),
        str(s.get("data_entrada") or "9"), s["nome"]))


def indicacoes_do_quadro(socios):
    pessoas = pessoas_para_ligar(socios)
    return {
        "pessoas_fisicas": [{"nome": s["nome"], "codigo_qualificacao": codigo_qualificacao(s),
                            "qualificacao": s["qualificacao"] if isinstance(s.get("qualificacao"), str) else None,
                            "ano_entrada": ano(s.get("data_entrada"))} for s in pessoas[:3]],
        "outras_pessoas_fisicas": max(0, len(pessoas) - 3),
        "pessoas_juridicas": [s["nome"] for s in socios if isinstance(s, dict) and s.get("tipo") == "1"
                             and isinstance(s.get("nome"), str) and s["nome"].strip()][:2],
    }


def pessoa(socio):
    qualificacao = socio.get("qualificacao")
    entrada = socio.get("ano_entrada")
    detalhe = " ".join(filter(None, (qualificacao, f"desde {entrada}" if entrada else None)))
    return nome_proprio(socio["nome"]) + (f" ({detalhe})" if detalhe else "")


def lista_de_ligacao(dados, oposicao):
    """Projeta a shortlist em lista de ligação, com a oposição corrente reaplicada."""
    recorte = ", ".join(f"{campo} {valor}" for campo, valor in (dados.get("filtros") or {}).items())
    linhas = [f"# Lista de ligação {dados['id'][:8]}", "",
              f"Recorte: {recorte or 'não informado'}. Receita {dados.get('competencia_cnpj')}.",
              f"Gerada em {datetime.now().strftime('%d-%m-%Y %H:%M')} da shortlist {dados['id']}.",
              "Nomes do quadro societário da Receita, para prospecção B2B da Orison.",
              "Não copie a lista para CRM, planilha ou ferramenta de terceiros.", ""]
    contagens = {"contas": 0, "ligaveis": 0, "com_decisor": 0, "oposicao": 0}
    sem_numero = []
    for candidato in registros(dados, "candidatos", "shortlist"):
        if pj.em_oposicao(candidato, oposicao):
            contagens["oposicao"] += 1
            continue
        contagens["contas"] += 1
        nome = candidato.get("nome_fantasia") or candidato.get("razao_social") or candidato["cnpj"]
        compartilhados = telefones_compartilhados(candidato)
        bloqueados = compartilhados.keys() | oposicao["telefones"]
        numeros = [item for item in candidato.get("telefones_contato") or []
                   if isinstance(item, dict) and item.get("origem") in ORIGEM_LIGACAO
                   and (numero := pj.telefone(item.get("numero"))) and numero not in bloqueados]
        if not numeros:
            # Sem outro número, mantenha só a contagem do compartilhamento.
            contagens_uso = [f"em {empresas} empresas" for numero, empresas in compartilhados.items()
                             if numero not in oposicao["telefones"] and type(empresas) is int]
            sem_numero.append(f"- {nome}, CNPJ {formatar_cnpj(candidato['cnpj'])}"
                              + (f"; só número compartilhado ({'; '.join(contagens_uso)})" if contagens_uso else ""))
            continue
        contagens["ligaveis"] += 1
        quadro = candidato.get("quadro")
        if not isinstance(quadro, dict):
            quadro = {}
        elif "socios" in quadro:
            # Shortlists anteriores guardavam o quadro bruto.
            quadro = indicacoes_do_quadro(quadro["socios"] or [])
        pessoas = quadro.get("pessoas_fisicas", [])
        contagens["com_decisor"] += bool(pessoas) and codigo_qualificacao(pessoas[0]) in DECISORES
        local = "/".join(filter(None, (candidato.get("municipio"), candidato.get("uf"))))
        linhas += [f"## {contagens['ligaveis']}. {nome}" + (f" · {local}" if local else ""), ""]
        linhas.append("- Ligar: " + "; ".join(
            f"{telefone_nacional(item['numero'])}, {ORIGEM_LIGACAO[item['origem']]}" for item in numeros))
        if pessoas:
            outras = quadro.get("outras_pessoas_fisicas")
            extra = f"; mais {outras}" if outras else ""
            linhas.append("- Pedir por: " + "; ".join(map(pessoa, pessoas[:3])) + extra)
        else:
            motivo = "sem sócio elegível para indicação" if quadro else "quadro indisponível"
            linhas.append(f"- Pedir por: {motivo}; pergunte pelo responsável")
        empresas = quadro.get("pessoas_juridicas", [])
        if empresas:
            linhas.append("- Sócia pessoa jurídica: " + "; ".join(empresas[:2]))
        abertura = ano(candidato.get("data_inicio_atividade"))
        simples = candidato.get("opcao_pelo_simples")
        regime = "Simples Nacional" if simples is True else ("não optante pelo Simples" if simples is False else None)
        ativos = candidato.get("estabelecimentos_ativos")
        filiais = f"{ativos} estabelecimentos ativos" if type(ativos) is int and ativos > 1 else None
        ficha = (candidato.get("razao_social"), "CNPJ " + formatar_cnpj(candidato["cnpj"]),
                 PORTES.get(candidato.get("porte")), regime, formatar_capital(candidato.get("capital_social")),
                 filiais, f"aberta em {abertura}" if abertura else None)
        linhas.append("- Empresa: " + ", ".join(filter(None, ficha)))
        if isinstance(candidato.get("cnae_descricao"), str):
            linhas.append("- Atividade: " + candidato["cnae_descricao"])
        web = [candidato.get("site") if isinstance(candidato.get("site"), str) else None,
               *pj.itens(candidato.get("emails_institucionais"))]
        if any(web):
            linhas.append("- Site e e-mail: " + " · ".join(filter(None, web)))
        google = candidato.get("apify") if isinstance(candidato.get("apify"), dict) else {}
        if type(google.get("nota_google")) in (int, float):
            avaliacoes = google.get("quantidade_avaliacoes")
            linhas.append(f"- Google: nota {google['nota_google']}"
                          + (f", {avaliacoes} avaliações" if type(avaliacoes) is int else ""))
        linhas.append("")
    if sem_numero:
        linhas += ["## Sem telefone ligável", "",
                   "Número compartilhado costuma ser de contador; com poucas empresas, pode ser do grupo.", "",
                   *sem_numero, ""]
    return "\n".join(linhas), contagens


def ler_shortlist(identificador, pasta):
    try:
        dados = objeto((pasta / f"{identificador}.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise pj.Falha("shortlist_ausente") from None
    if dados.get("id") != identificador:
        raise pj.Falha("shortlist_invalida")
    return dados


def ligacoes(identificador, pasta):
    texto, contagens = lista_de_ligacao(ler_shortlist(identificador, pasta), pj.carregar_oposicao())
    caminho = pasta / f"{identificador}-ligacoes.md"
    gravar(caminho, texto)
    return {"resultado": "GERADA", "id": identificador, "arquivo": str(caminho), "contagens": contagens}


def opor(args):
    caminho = pj.arquivo_oposicao()
    pj.carregar_oposicao(caminho)  # arquivo inválido interrompe antes da escrita
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        dados = {}
    recibo = {"chave": args.chave, "valor": args.valor}
    valores = dados.setdefault(args.chave, [])
    if args.valor in {pj.CHAVES_OPOSICAO[args.chave](valor) for valor in valores}:
        return {"resultado": "JA_CONSTAVA", **recibo}
    valores.append(args.valor)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    gravar(caminho, json.dumps(dados, ensure_ascii=False, indent=2) + "\n")
    return {"resultado": "REGISTRADO", **recibo}


def montar(args, pasta):
    campos_filtro = (
        "nome", "cnae", "incluir_cnae_secundario", "municipio", "uf", "porte",
        "simples", "capital_min", "somente_matriz", "natureza_juridica",
    )
    filtros = {campo: getattr(args, campo) for campo in campos_filtro
               if getattr(args, campo) not in (None, False, "")}
    op = pj.carregar_oposicao()
    competencia, encontrados, truncado, repetidos = buscar_cnpj(
        filtros, set() if args.repetir else ja_listados(pasta))
    candidatos = {}
    suprimidos = invalidos = 0
    for ficha in encontrados:
        cnpj = pj.identificador_cnpj(ficha.get("cnpj"))
        if cnpj is None:
            invalidos += 1
        elif pj.em_oposicao(ficha, op):
            suprimidos += 1
        else:
            candidatos.setdefault(cnpj, dict(ficha, cnpj=cnpj, falhas={}))
    atribuicao, omitidos, casados = cruzar_overture(candidatos)
    suprimidos += omitidos
    apify_recibo = consultar_apify(args, candidatos)

    selecionaveis = []
    sites_ok = sites_tentados = 0
    for candidato in candidatos.values():
        if pj.em_oposicao(candidato, pj.carregar_oposicao()):
            suprimidos += 1
            continue
        if candidato.get("site"):
            sites_tentados += 1
            resultado = ler_site(candidato)
            sites_ok += resultado == "OK"
            if resultado == "SUPRIMIDO" or pj.em_oposicao(candidato, pj.carregar_oposicao()):
                suprimidos += 1
                continue
        telefones_de_contato(candidato, pj.carregar_oposicao())
        selecionaveis.append(candidato)

    identificador = uuid4().hex
    pasta.mkdir(mode=0o700, exist_ok=True, parents=True)
    selecionados, fora_do_limite = [], []
    for candidato in sorted(selecionaveis, key=ordem):
        if pj.em_oposicao(candidato, pj.carregar_oposicao()):
            suprimidos += 1
            continue
        if len(selecionados) == args.limite:
            fora_do_limite.append(candidato)
            continue
        consultar_quadro(pasta, identificador, candidato)
        selecionados.append(candidato)

    contagens = {"cnpj": len(encontrados), "ja_listados": repetidos, "cnpj_invalidos": invalidos,
                 "oposicao": suprimidos,
                 "overture_casados": casados, "apify_casados": sum("apify" in c for c in candidatos.values()),
                 "sites_tentados": sites_tentados, "sites_lidos": sites_ok,
                 "quadro_tentados": len(selecionados), "quadro_consultados": sum("quadro" in c for c in selecionados),
                 "selecionados": len(selecionados), "com_falhas": sum(bool(c["falhas"]) for c in selecionados)}
    resumo = {"resultado": "MONTADO", "id": identificador, "contagens": contagens, "apify": apify_recibo,
              "truncamentos": {"cnpj": truncado, "apify_possivel": apify_recibo["limite_atingido"],
                               "shortlist": bool(fora_do_limite)}}
    salvar(pasta, identificador, {**resumo, "filtros": filtros, "limite_busca_cnpj": 100,
                                  "competencia_cnpj": competencia,
                                  "atribuicao_overture": atribuicao, "candidatos": selecionados,
                                  "falhas_fora_da_shortlist": {c["cnpj"]: c["falhas"] for c in fora_do_limite
                                                              if c["falhas"]}})
    lista = ligacoes(identificador, pasta)
    return {**resumo, "lista_ligacao": {"arquivo": lista["arquivo"], **lista["contagens"]}}


def nota_do_quadro(candidato):
    """Título e Markdown do quadro para a Conta: nomes e qualificações, sem documento nem faixa."""
    quadro = candidato.get("quadro")
    if not isinstance(quadro, dict):
        return None
    if "socios" in quadro:
        # Shortlists anteriores guardavam o quadro bruto.
        quadro = {**quadro, **indicacoes_do_quadro(quadro["socios"] or [])}
    pessoas = [p for p in quadro.get("pessoas_fisicas") or []
               if isinstance(p, dict) and isinstance(p.get("nome"), str) and p["nome"].strip()]
    juridicas = [n for n in quadro.get("pessoas_juridicas") or [] if isinstance(n, str) and n.strip()]
    competencia = quadro.get("competencia")
    if not (pessoas or juridicas) or not isinstance(competencia, str):
        return None
    linhas = []
    if pessoas:
        linhas += ["## Sócios para contato", ""]
        for p in pessoas:
            detalhe = ", ".join(filter(None, (p.get("qualificacao") if isinstance(p.get("qualificacao"), str) else None,
                                              f"desde {p['ano_entrada']}" if p.get("ano_entrada") else None)))
            linhas.append(f"- {nome_proprio(p['nome'])}" + (f", {detalhe}" if detalhe else ""))
        outras = quadro.get("outras_pessoas_fisicas")
        if type(outras) is int and outras > 0:
            linhas += ["", f"Outras pessoas físicas no quadro: {outras}."]
    if juridicas:
        linhas += ["" if linhas else None, "## Sócias pessoas jurídicas", ""] + [f"- {n}" for n in juridicas]
    linhas += ["", f"Fonte: quadro da Receita Federal, competência {competencia}, sem documento nem faixa"
                   " etária (decisão do Nobel em 24-11-2026)."]
    return f"Quadro proprietário · Receita {competencia}", "\n".join(l for l in linhas if l is not None) + "\n"


def anotar_quadro(candidato, pasta, lacunas):
    """Anexa o quadro na página da Conta; falha vira lacuna, sem desfazer o cadastro."""
    nota = nota_do_quadro(candidato)
    if nota is None:
        return None
    titulo, texto = nota
    arquivo = pasta / f".quadro-{candidato['cnpj']}.md"
    try:
        descritor = os.open(arquivo, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descritor, "w", encoding="utf-8") as saida:
            saida.write(texto)
        dados = executar("crm", "anotar-conta", "--cnpj", candidato["cnpj"], "--titulo", titulo,
                         "--arquivo", str(arquivo))
    except pj.Falha as erro:
        if erro.dados["erro"] in AMBIENTE:
            raise
        lacunas["quadro"] = erro.dados["erro"]
        return None
    except OSError:
        lacunas["quadro"] = "arquivo_nota_indisponivel"
        return None
    finally:
        arquivo.unlink(missing_ok=True)
    if dados.get("resultado") not in {"ANOTADA", "JA_ANOTADA"}:
        lacunas["quadro"] = "recibo_nota_invalido"
        return None
    return dados["resultado"]


def registrar_conta(candidato, pasta):
    nome = candidato.get("nome_fantasia") or candidato.get("razao_social")
    if not isinstance(nome, str) or not nome.strip():
        raise pj.Falha("nome_cadastral_ausente")
    cnpj = candidato["cnpj"]
    args = ["registrar-conta", "--cnpj", cnpj, "--nome=" + nome]
    site = pj.site_pj(candidato.get("site_crm"))
    place_id = candidato.get("apify", {}).get("place_id")
    if site:
        args += ["--site", site]
    if place_id:
        args += ["--google-place-id", apify.atomo(place_id)]
    compartilhados = telefones_compartilhados(candidato)
    telefones = [numero for valor in pj.itens(candidato.get("telefones_crm"))
                 if (numero := pj.telefone(valor)) and numero not in compartilhados]
    lacunas = {}
    if telefones:
        args += ["--telefone", telefones[0]]
    elif compartilhados:
        lacunas["telefone"] = "so_numero_compartilhado"
    dados = executar("crm", *args)
    if (dados.get("cnpj") != cnpj or dados["resultado"] not in
            {"CRIADO", "ATUALIZADO", "SEM_ALTERACAO", "RECONCILIADO"} or not dados.get("id")):
        raise pj.Falha("recibo_crm_invalido")
    recibo = {"cnpj": cnpj, "resultado": dados["resultado"], "id": dados["id"], "lacunas": lacunas}
    quadro = anotar_quadro(candidato, pasta, lacunas)
    if quadro:
        recibo["quadro"] = quadro
    return recibo


def registrar(identificador, pasta):
    dados = ler_shortlist(identificador, pasta)
    contas, vistos = [], set()
    for candidato in registros(dados, "candidatos", "shortlist"):
        cnpj = pj.identificador_cnpj(candidato.get("cnpj"))
        if cnpj is None or cnpj != candidato["cnpj"]:
            contas.append({"resultado": "FALHOU", "erro": "cnpj_invalido"})
            continue
        if cnpj in vistos:
            continue
        vistos.add(cnpj)
        op = pj.carregar_oposicao()
        if pj.em_oposicao(candidato, op) or pj.em_oposicao(
                {"site": candidato.get("site_crm"), "telefones": candidato.get("telefones_crm")}, op):
            contas.append({"cnpj": cnpj, "resultado": "SUPRIMIDO"})
            continue
        try:
            contas.append(registrar_conta(candidato, pasta))
        except pj.Falha as erro:
            if erro.dados["erro"] in AMBIENTE:
                raise pj.Falha(erro.dados["erro"], etapa="crm", id=identificador, contas=contas) from None
            contas.append({"cnpj": cnpj, "resultado": "FALHOU", "erro": erro.dados["erro"]})
    parcial = any(c["resultado"] == "FALHOU" or c.get("lacunas") for c in contas)
    return {"resultado": "PARCIAL" if parcial else "REGISTRADO", "id": identificador, "contas": contas}


def main(argv=None):
    try:
        args = argumentos(argv)
        pasta = (pj.dados_orison() / "prospeccao").resolve()
        if pasta.is_relative_to(SCRIPTS.parents[1]):
            raise pj.Falha("diretorio_de_dados_dentro_da_elpis")
        if args.operacao == "montar":
            recibo = montar(args, pasta)
        elif args.operacao == "opor":
            recibo = opor(args)
        elif args.operacao == "ligacoes":
            recibo = ligacoes(args.id, pasta)
        else:
            recibo = registrar(args.id, pasta)
    except pj.Falha as erro:
        pj.emitir({"resultado": "FALHOU", **erro.dados})
        return 1
    except (OSError, ValueError, KeyError, TypeError):
        pj.emitir({"resultado": "FALHOU", "erro": "dados_ou_ambiente_indisponivel"})
        return 1
    except KeyboardInterrupt:
        pj.emitir({"resultado": "FALHOU", "erro": "operacao_interrompida"})
        return 1
    pj.emitir(recibo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
