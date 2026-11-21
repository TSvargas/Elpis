"""Descoberta complementar de estabelecimentos no Apify, com teto em USD."""

import argparse
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_CEILING
import hashlib
import http.client
from importlib import import_module
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from urllib.parse import urlencode


pj = import_module("contatos-pj")
HOST = "api.apify.com"
ACTOR = "compass~crawler-google-places"
BASE = "/v2/acts/" + ACTOR
SERVICO, CHAVE = "apify-locais", "APIFY_TOKEN"
UNIDADE = 1_000_000
TETO_EXECUCAO, TETO_MENSAL = 500_000, 4_500_000
PRECO_LUGAR, PRECO_INICIO = 4_000, 50
TERMINAIS = {"SUCCEEDED", "FAILED", "TIMED-OUT", "ABORTED"}
EM_CURSO = {"READY", "RUNNING", "TIMING-OUT", "ABORTING"}
UF = set("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split())
SCHEMA = """
CREATE TABLE IF NOT EXISTS execucoes (
    id INTEGER PRIMARY KEY, consulta TEXT NOT NULL, criado INTEGER NOT NULL,
    limite INTEGER NOT NULL, reserva INTEGER NOT NULL, status TEXT NOT NULL,
    run_id TEXT UNIQUE, dataset_id TEXT, custo INTEGER, coletado INTEGER
);
CREATE INDEX IF NOT EXISTS execucoes_consulta ON execucoes(consulta, id);
CREATE TABLE IF NOT EXISTS locais (place_id TEXT PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS resultados (
    execucao INTEGER NOT NULL REFERENCES execucoes(id),
    ordem INTEGER NOT NULL, place_id TEXT NOT NULL REFERENCES locais(place_id),
    PRIMARY KEY (execucao, ordem), UNIQUE (execucao, place_id)
);
"""
ATOMO = r"[A-Za-z0-9_-]{1,180}"
CAMPOS_API = "placeId,title,categoryName,address,city,state,postalCode,countryCode,website,phone,phoneUnformatted,totalScore,reviewsCount,emails"


def abrir(caminho):
    caminho.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    banco = sqlite3.connect(caminho, timeout=15)
    banco.row_factory = sqlite3.Row
    banco.execute("PRAGMA foreign_keys = ON")
    banco.execute("PRAGMA journal_mode = WAL")
    banco.executescript(SCHEMA)
    return banco


def tempo_atual():
    return datetime.now(timezone.utc)


def em_usd(micros):
    return float(Decimal(micros) / UNIDADE) if micros is not None else None


def microusd(valor):
    try:
        custo = Decimal(str(valor))
        if custo.is_finite() and 0 <= custo <= 1_000_000:
            return int((custo * UNIDADE).to_integral_value(rounding=ROUND_CEILING))
    except InvalidOperation:
        pass
    raise pj.Falha("orcamento_ou_custo_invalido")


def consumo(banco, agora):
    inicio = min(agora.replace(day=1, hour=0, minute=0, second=0, microsecond=0), agora - timedelta(days=31))
    return banco.execute("""
        SELECT COALESCE(sum(COALESCE(custo, reserva)), 0) FROM execucoes
        WHERE criado >= ? OR custo IS NULL
    """, (int(inicio.timestamp()),)).fetchone()[0]


def consulta_hash(categoria, municipio, uf):
    chave = [pj.normalizar(categoria), pj.normalizar(municipio), uf]
    return hashlib.sha256(json.dumps(chave).encode()).hexdigest()


def opcoes_busca(categoria, municipio, uf, limite, reserva, modo):
    if not all(isinstance(x, str) and pj.normalizar(x) and re.fullmatch(r"[\w .&'()+-]{1,120}", x)
               for x in (categoria, municipio)):
        raise pj.Falha("categoria_ou_municipio_invalido")
    if uf not in UF or type(limite) is not int or not 1 <= limite <= 500 or modo not in {"sync", "async"}:
        raise pj.Falha("uf_limite_ou_modo_invalido")
    if type(reserva) is not int or not 0 < reserva <= TETO_EXECUCAO:
        raise pj.Falha("teto_por_execucao")
    if limite * PRECO_LUGAR + PRECO_INICIO > reserva:
        raise pj.Falha("orcamento_insuficiente_para_limite")
    query = {
        "maxItems": limite, "maxTotalChargeUsd": str(Decimal(reserva) / UNIDADE),
        "waitForFinish": 60 if modo == "sync" and limite <= 50 else 0,
        "forcePermissionLevel": "LIMITED_PERMISSIONS",
    }
    entrada = {
        "searchStringsArray": [categoria], "locationQuery": f"{municipio}, {uf}, Brasil",
        "maxCrawledPlacesPerSearch": limite, "language": "pt-BR",
        "scrapeContacts": False, "scrapePlaceDetailPage": False,
        "maxReviews": 0, "scrapeReviewsPersonalData": False, "maxImages": 0,
        "scrapeSocialMediaProfiles": {rede: False for rede in ("facebooks", "instagrams", "youtubes", "tiktoks", "twitters")},
        "maximumLeadsEnrichmentRecords": 0, "verifyLeadsEnrichmentEmails": False, "enableCompetitorAnalysis": False,
    }
    return query, entrada


def atomo(valor):
    if not isinstance(valor, str) or not re.fullmatch(ATOMO, valor):
        raise pj.Falha("id_invalido")
    return valor


def run_projetada(dados, *, esperado=None):
    run_id = atomo(dados["id"])
    if esperado and run_id != esperado:
        raise pj.Falha("run_divergente")
    status = dados["status"]
    if status not in TERMINAIS | EM_CURSO:
        raise pj.Falha("status_apify_desconhecido")
    custo = dados.get("usageTotalUsd")
    return {"run_id": run_id, "dataset_id": atomo(dados["defaultDatasetId"]),
            "status": status, "custo": microusd(custo) if custo is not None and status in TERMINAIS else None}


def projetar(dados):
    if not isinstance(dados, dict):
        return None
    place_id = dados.get("placeId")
    if not isinstance(place_id, str) or not re.fullmatch(ATOMO, place_id):
        return None
    if dados.get("countryCode") not in {None, "BR", "br"}:
        return None
    campos = {"nome": "title", "categoria": "categoryName", "endereco": "address",
              "municipio": "city", "uf": "state", "cep": "postalCode"}
    saida = {nome: dados[campo].strip()[:500] for nome, campo in campos.items()
             if isinstance(dados.get(campo), str)}
    nota, avaliacoes = dados.get("totalScore"), dados.get("reviewsCount")
    if type(nota) in {int, float} and 0 <= nota <= 5:
        saida["nota_google"] = nota
    if type(avaliacoes) is int and avaliacoes >= 0:
        saida["quantidade_avaliacoes"] = avaliacoes
    telefones = pj.itens(dados.get("phone")) + pj.itens(dados.get("phoneUnformatted"))
    return {"place_id": place_id, **saida, **pj.contatos(dados.get("website"), telefones, dados.get("emails"))}


def requisicao(chave, metodo, rota, *, dados=None, timeout=15):
    conexao = http.client.HTTPSConnection(HOST, timeout=timeout)
    try:
        cabecalhos = {"Authorization": "Bearer " + chave, "Accept": "application/json",
                      "Content-Type": "application/json"}
        conexao.request(metodo, rota, body=json.dumps(dados) if dados is not None else None, headers=cabecalhos)
        resposta = conexao.getresponse()
        if not 200 <= resposta.status < 300:
            raise pj.Falha("http_apify", http=resposta.status)
        bruto = resposta.read(8_000_001)
        if len(bruto) > 8_000_000:
            raise pj.Falha("resposta_apify_grande")
        return json.loads(bruto)
    finally:
        conexao.close()


def online(chave, operacao, params, request=None):
    request = request or requisicao
    if operacao == "validar":
        conta = request(chave, "GET", "/v2/users/me")["data"]
        ator = request(chave, "GET", BASE)["data"]
        if not conta.get("id") or (ator.get("username"), ator.get("name")) != ("compass", "crawler-google-places"):
            raise pj.Falha("conta_ou_actor_divergente")
        return {"conexao": "VALIDADA", "actor": ACTOR}
    if operacao == "buscar-locais":
        query, dados = opcoes_busca(**params)
        rota = f"{BASE}/runs?{urlencode(query)}"
        resposta = request(chave, "POST", rota, dados=dados, timeout=75)["data"]
        return run_projetada(resposta)
    if operacao == "consultar-execucao":
        run_id = atomo(params["run_id"])
        return run_projetada(request(chave, "GET", f"/v2/actor-runs/{run_id}")["data"], esperado=run_id)
    if operacao == "obter-resultados":
        dataset = atomo(params["dataset_id"])
        limite = params["limite"]
        if type(limite) is not int or not 1 <= limite <= 500:
            raise pj.Falha("limite_invalido")
        query = urlencode({"format": "json", "clean": "true", "limit": limite, "fields": CAMPOS_API})
        brutos = request(chave, "GET", f"/v2/datasets/{dataset}/items?{query}")
        if not isinstance(brutos, list) or len(brutos) > limite:
            raise pj.Falha("dataset_apify_invalido")
        locais = {}
        for bruto in brutos:
            if dado := projetar(bruto):
                locais.setdefault(dado["place_id"], dado)
        return {"locais": list(locais.values())}
    raise pj.Falha("operacao_reservada")


def consumidor():
    try:
        chave = os.environ.get(CHAVE)
        if not chave or not re.fullmatch(r"[!-~]+", chave):
            raise pj.Falha("credencial_ausente_ou_invalida")
        operacao, params = json.load(sys.stdin)
        resposta = json.dumps(online(chave, operacao, params), ensure_ascii=True, allow_nan=False)
        if chave in resposta or json.dumps(chave)[1:-1] in resposta:
            raise pj.Falha("resposta_apify_invalida")
        print(resposta)
        return 0
    except pj.Falha as erro:
        pj.emitir(erro.dados, sys.stderr)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, http.client.HTTPException):
        pj.emitir({"erro": "comunicacao_apify_indisponivel"}, sys.stderr)
    return 2


def guarda(operacao):
    comandos = ["escrita-externa"]
    esperada = b"escrita" if operacao == "buscar-locais" else b"leitura"
    args = [SERVICO, operacao]
    nivel = subprocess.run([*comandos, "nivel", *args], capture_output=True, stdin=subprocess.DEVNULL, timeout=15)
    if nivel.returncode or nivel.stdout.strip() != esperada:
        raise pj.Falha("guarda_recusou")
    decisao = subprocess.run([*comandos, "guarda", *args], capture_output=True, stdin=subprocess.DEVNULL, timeout=15)
    if decisao.returncode:
        raise pj.Falha("guarda_recusou")


def enviar(operacao, params):
    codigo = (
        "import sys; sys.path.insert(0, sys.argv[1]); "
        "from apify import consumidor; raise SystemExit(consumidor())"
    )
    processo = subprocess.run(
        ["secret-run", CHAVE, "--", sys.executable, "-I", "-B", "-c", codigo, str(Path(__file__).resolve().parent)],
        input=json.dumps([operacao, params]), text=True, capture_output=True, timeout=110,
    )
    if processo.returncode == 0:
        return json.loads(processo.stdout)
    # Não encaminha saída do injetor ou mensagem do fornecedor.
    try:
        dados = json.loads(processo.stderr)
        if dados.get("erro") == "http_apify" and type(dados.get("http")) is int and 300 <= dados["http"] <= 599:
            raise pj.Falha("http_apify", http=dados["http"])
    except (ValueError, AttributeError):
        pass
    raise pj.Falha("operacao_apify_indisponivel")


def atualizar_execucao(banco, linha, run):
    if linha["dataset_id"] is not None and linha["dataset_id"] != run["dataset_id"]:
        raise pj.Falha("dataset_divergente")
    banco.execute("""
        UPDATE execucoes SET run_id=?, dataset_id=?,
            status=CASE WHEN status IN ('SUCCEEDED','FAILED','TIMED-OUT','ABORTED') THEN status ELSE ? END,
            custo=COALESCE(?, custo) WHERE id=?
    """, (run["run_id"], run["dataset_id"], run["status"], run["custo"], linha["id"]))
    return banco.execute("SELECT * FROM execucoes WHERE id=?", (linha["id"],)).fetchone()


def resumo(linha):
    return {"resultado": linha["status"], "run_id": linha["run_id"], "limite": linha["limite"],
            "reserva_usd": em_usd(linha["reserva"]), "custo_real_usd": em_usd(linha["custo"])}


def locais_cache(banco, linha, limite, oposicao):
    dados = banco.execute("""
        SELECT l.payload FROM resultados r JOIN locais l USING (place_id)
        WHERE r.execucao=? ORDER BY r.ordem
    """, (linha["id"],))
    locais = [dado for (payload,) in dados if not pj.em_oposicao(dado := json.loads(payload), oposicao)]
    return locais[:limite]


class Adaptador:
    def __init__(self, banco, oposicao, *, verificar=guarda, transmitir=enviar, relogio=tempo_atual):
        self.banco = banco
        self.oposicao = oposicao
        self.verificar = verificar
        self.transmitir = transmitir
        self.relogio = relogio

    def remoto(self, operacao, **params):
        self.verificar(operacao)
        return self.transmitir(operacao, params)

    def validar(self, conectar):
        if self.banco.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise pj.Falha("livro_razao_integro_esperado")
        usado = consumo(self.banco, self.relogio())
        dados = {"resultado": "OK", "conexao": "PENDENTE", "comprometido_usd": em_usd(usado),
                 "teto_mensal_usd": em_usd(TETO_MENSAL), "saldo_local_usd": em_usd(max(0, TETO_MENSAL - usado)),
                 "execucoes_sem_id": self.banco.execute("SELECT count(*) FROM execucoes WHERE run_id IS NULL").fetchone()[0]}
        if conectar:
            dados.update(self.remoto("validar"))
        return dados

    def buscar(self, categoria, municipio, uf, limite, reserva, modo, forcar):
        params = dict(categoria=categoria, municipio=municipio, uf=uf, limite=limite, reserva=reserva, modo=modo)
        opcoes_busca(**params)
        chave = consulta_hash(categoria, municipio, uf)
        agora = self.relogio()
        instante = int(agora.timestamp())
        banco = self.banco
        with banco:
            banco.execute("BEGIN IMMEDIATE")
            cache = banco.execute("""
                SELECT * FROM execucoes WHERE consulta=? AND coletado>=? AND limite>=?
                ORDER BY coletado DESC, id DESC LIMIT 1
            """, (chave, instante - 30 * 86400, limite)).fetchone()
            if cache and not forcar:
                return {**resumo(cache), "resultado": "CACHE", "custo_consulta_usd": 0,
                        "locais": locais_cache(banco, cache, limite, self.oposicao)}
            anterior = banco.execute("""
                SELECT * FROM execucoes WHERE consulta=? ORDER BY id DESC LIMIT 1
            """, (chave,)).fetchone()
            if anterior and (anterior["status"] in EM_CURSO | {"RESERVADA", "INDETERMINADA"}
                             or anterior["status"] == "SUCCEEDED" and not anterior["coletado"]):
                if not anterior["run_id"]:
                    raise pj.Falha("post_anterior_indeterminado")
                return resumo(anterior)
            if consumo(banco, agora) + reserva > TETO_MENSAL:
                raise pj.Falha("teto_mensal")
            self.verificar("buscar-locais")
            linha_id = banco.execute("""
                INSERT INTO execucoes (consulta, criado, limite, reserva, status) VALUES (?,?,?,?,'RESERVADA')
            """, (chave, instante, limite, reserva)).lastrowid
        try:
            run = self.transmitir("buscar-locais", params)
            with banco:
                linha = banco.execute("SELECT * FROM execucoes WHERE id=?", (linha_id,)).fetchone()
                linha = atualizar_execucao(banco, linha, run)
        except (pj.Falha, OSError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.SubprocessError):
            with banco:
                banco.execute("UPDATE execucoes SET status='INDETERMINADA' WHERE id=? AND run_id IS NULL", (linha_id,))
            raise
        if modo == "sync" and linha["status"] == "SUCCEEDED":
            return self.coletar(linha)
        return resumo(linha)

    def consultar(self, run_id, coletar=False):
        linha = self.banco.execute("SELECT * FROM execucoes WHERE run_id=?", (atomo(run_id),)).fetchone()
        if linha is None:
            raise pj.Falha("execucao_fora_do_livro_razao")
        if not (coletar and linha["coletado"]):
            run = self.remoto("consultar-execucao", run_id=run_id)
            with self.banco:
                linha = atualizar_execucao(self.banco, linha, run)
        return self.coletar(linha) if coletar and linha["status"] == "SUCCEEDED" else resumo(linha)

    def coletar(self, linha):
        if not linha["coletado"]:
            dados = self.remoto("obter-resultados", dataset_id=linha["dataset_id"], limite=linha["limite"])
            with self.banco:
                self.banco.execute("BEGIN IMMEDIATE")
                atual = self.banco.execute("SELECT * FROM execucoes WHERE id=?", (linha["id"],)).fetchone()
                if not atual["coletado"]:
                    for ordem, local in enumerate(dados["locais"]):
                        if pj.em_oposicao(local, self.oposicao):
                            continue
                        self.banco.execute("""
                            INSERT INTO locais VALUES (?,?) ON CONFLICT(place_id) DO UPDATE SET payload=excluded.payload
                        """, (local["place_id"], json.dumps(local, ensure_ascii=True)))
                        self.banco.execute("INSERT INTO resultados VALUES (?,?,?)", (linha["id"], ordem, local["place_id"]))
                    self.banco.execute("UPDATE execucoes SET coletado=? WHERE id=?",
                                       (int(self.relogio().timestamp()), linha["id"]))
        return {**resumo(linha), "locais": locais_cache(self.banco, linha, linha["limite"], self.oposicao)}


def argumentos(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="operacao", required=True)
    subs.add_parser("validar").add_argument("--online", action="store_true")
    busca = subs.add_parser("buscar-locais")
    busca.add_argument("--categoria", required=True)
    busca.add_argument("--municipio", required=True)
    busca.add_argument("--uf", required=True, type=str.upper, choices=sorted(UF))
    busca.add_argument("--limite", type=int, default=50)
    busca.add_argument("--orcamento-usd", default="0.50")
    busca.add_argument("--modo", choices=("sync", "async"), default="sync")
    busca.add_argument("--forcar-atualizacao", action="store_true")
    for operacao in ("consultar-execucao", "obter-resultados"):
        subs.add_parser(operacao).add_argument("--run-id", required=True)
    return parser.parse_args(argv)


def main(argv=None):
    args = argumentos(argv)
    try:
        if CHAVE in os.environ:
            raise pj.Falha("credencial_preinjetada")
        with closing(abrir(pj.dados_orison() / "prospeccao/apify.sqlite")) as banco:
            adaptador = Adaptador(banco, pj.carregar_oposicao())
            if args.operacao == "validar":
                resultado = adaptador.validar(args.online)
            elif args.operacao == "buscar-locais":
                resultado = adaptador.buscar(args.categoria, args.municipio, args.uf, args.limite,
                                             microusd(args.orcamento_usd), args.modo, args.forcar_atualizacao)
            else:
                resultado = adaptador.consultar(args.run_id, coletar=args.operacao == "obter-resultados")
        pj.emitir(resultado)
        return 0
    except pj.Falha as erro:
        pj.emitir(erro.dados, sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.SubprocessError):
        pj.emitir({"erro": "operacao_apify_indisponivel"}, sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
