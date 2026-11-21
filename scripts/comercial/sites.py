"""Lê a home e até duas páginas de contato de um site corporativo público."""

import argparse
from contextlib import closing
import http.client
from html.parser import HTMLParser
from importlib import import_module
import json
import re
import socket
import sqlite3
import sys
import time
from urllib.parse import parse_qs, quote, unquote, urljoin, urlsplit, urlunsplit


pj = import_module("contatos-pj")
AGENTE = "Orison-Elpis/1.0"
MAX_HTML, MAX_ROBOTS = 2_000_000, 512_000
MAX_REQUISICOES = 14
TIMEOUT, PRAZO = 8, 40
EXPIRA_CACHE, EXPIRA_RESERVA = 60 * 86400, 120
REDIRECTS = {301, 302, 303, 307, 308}
CAMINHO_CONTATO = set("contato contatos fale-conosco faleconosco contact contact-us atendimento".split())
FONE_ROTULADO = re.compile(
    r"(?:telefone comercial|whatsapp|central de atendimento|telefone|tel\.?)\s*[:\-]?\s*"
    r"(\+?\s*(?:55[ -]?)?\(?[1-9]\d\)?[ -]?\d{4,5}[ -]?\d{4})(?!\d)", re.I
)
SCHEMA = """
CREATE TABLE IF NOT EXISTS sites (
    dominio TEXT PRIMARY KEY, payload TEXT, expira_em INTEGER NOT NULL
);
"""


def requisicao(url, timeout, max_bytes):
    partes = urlsplit(url)
    porta = 443 if partes.scheme == "https" else 80
    enderecos = socket.getaddrinfo(partes.hostname, porta, type=socket.SOCK_STREAM)
    if not enderecos or any(not pj.endereco_publico(linha[4][0]) for linha in enderecos):
        raise pj.Falha("endereco_de_rede_nao_publico")

    def conectar(_endereco, limite, _origem=None):
        # Fixa os IPs validados. O nome original continua no Host e no TLS.
        fim = time.monotonic() + limite
        for familia, tipo, protocolo, _, destino in enderecos:
            restante = fim - time.monotonic()
            if restante <= 0:
                break
            canal = socket.socket(familia, tipo, protocolo)
            try:
                canal.settimeout(restante)
                canal.connect(destino)
                return canal
            except OSError:
                canal.close()
        raise OSError("conexao indisponivel")

    classe = http.client.HTTPSConnection if partes.scheme == "https" else http.client.HTTPConnection
    conexao = classe(partes.hostname, timeout=timeout)
    conexao._create_connection = conectar
    fim = time.monotonic() + timeout
    caminho = urlunsplit(("", "", quote(partes.path, safe="/%:;@!$&'()*+,=-._~"),
                         quote(partes.query, safe="%/?;:@!$&'()*+,=-._~"), ""))
    try:
        conexao.request("GET", caminho, headers={"User-Agent": AGENTE, "Accept-Encoding": "identity"})
        resposta = conexao.getresponse()
        cabecalhos = {nome.lower(): valor for nome, valor in resposta.getheaders()}
        if resposta.status != 200:
            return resposta.status, cabecalhos, b""
        tamanho = cabecalhos.get("content-length", "")
        if tamanho.isdigit() and int(tamanho) > max_bytes:
            raise pj.Falha("resposta_site_grande")
        if cabecalhos.get("content-encoding", "identity").lower() != "identity":
            raise pj.Falha("codificacao_site_nao_suportada")
        bruto = bytearray()
        while len(bruto) <= max_bytes:
            restante = fim - time.monotonic()
            if restante <= 0:
                raise pj.Falha("tempo_site_excedido")
            if conexao.sock is not None:
                conexao.sock.settimeout(restante)
            bloco = resposta.read1(min(65536, max_bytes + 1 - len(bruto)))
            if not bloco:
                return resposta.status, cabecalhos, bytes(bruto)
            bruto.extend(bloco)
        raise pj.Falha("resposta_site_grande")
    finally:
        conexao.close()


def caminho_robots(caminho):
    def decodificar(match):
        codigo = match[0]
        letra = chr(int(codigo[1:], 16))
        return letra if re.fullmatch(r"[A-Za-z0-9._~-]", letra) else codigo.upper()

    normal = re.sub(r"%[0-9a-fA-F]{2}", decodificar, caminho)
    return quote(normal, safe="/%?:;@!$&'()*+,=-._~")


def regras_robots(texto):
    grupos = []
    agentes, regras, atraso, houve_regra = [], [], 0, False
    for linha in texto.splitlines():
        campo, _, valor = linha.split("#", 1)[0].partition(":")
        campo, valor = campo.strip().lower(), valor.strip()
        if campo == "user-agent" and valor:
            if houve_regra:
                grupos.append((agentes, regras, atraso))
                agentes, regras, atraso, houve_regra = [], [], 0, False
            agentes.append(valor.lower())
        elif agentes and campo in {"allow", "disallow", "crawl-delay"}:
            if campo == "crawl-delay" and re.fullmatch(r"[0-9]{1,5}(?:\.[0-9]{1,3})?", valor):
                atraso = max(atraso, float(valor))
            elif campo in {"allow", "disallow"}:
                houve_regra = True
                if not valor.startswith("/"):
                    continue
                final = valor.endswith("$")
                padrao = caminho_robots(valor[:-1] if final else valor)
                regras.append((len(padrao.replace("*", "")), campo == "allow", padrao, final))
    grupos.append((agentes, regras, atraso))
    especificos = [grupo for grupo in grupos if "orison-elpis" in grupo[0]]
    selecionados = especificos or [grupo for grupo in grupos if "*" in grupo[0]]
    return [r for grupo in selecionados for r in grupo[1]], max((g[2] for g in selecionados), default=0)


def corresponde_robots(padrao, caminho, final):
    partes = padrao.split("*")
    if not caminho.startswith(partes[0]):
        return False
    if len(partes) == 1:
        return not final or caminho == padrao
    restante = caminho[len(partes[0]):]
    ultimo = partes.pop() if final else ""
    if ultimo:
        if not restante.endswith(ultimo):
            return False
        restante = restante[:-len(ultimo)]
    for parte in partes[1:]:
        indice = restante.find(parte)
        if indice < 0:
            return False
        restante = restante[indice + len(parte):]
    return True


def permitido(url, regras):
    partes = urlsplit(url)
    caminho = caminho_robots(partes.path + ("?" + partes.query if partes.query else ""))
    aplicaveis = [(tamanho, allow) for tamanho, allow, padrao, final in regras
                  if corresponde_robots(padrao, caminho, final)]
    return max(aplicaveis, default=(0, True))[1]


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.texto = []
        self.ignorar = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "template", "noscript"}:
            self.ignorar += 1
        if tag == "a" and not self.ignorar:
            href = dict(attrs).get("href")
            if href and len(href) <= 2048:
                self.links.append(href)

    def handle_endtag(self, tag):
        if self.ignorar and tag in {"script", "style", "template", "noscript"}:
            self.ignorar -= 1

    def handle_data(self, data):
        if not self.ignorar and data.strip():
            self.texto.append(data.strip())


def whatsapp(url):
    partes = urlsplit(url)
    host = partes.hostname.removeprefix("www.")
    numero = None
    if host == "wa.me":
        numero = partes.path.strip("/")
    elif host in {"api.whatsapp.com", "web.whatsapp.com", "whatsapp.com"} and partes.path.rstrip("/") == "/send":
        numero = parse_qs(partes.query).get("phone", [None])[0]
    if not numero or not re.fullmatch(r"\+?[0-9]{8,15}", numero):
        return None
    return pj.telefone("+" + numero.lstrip("+"))


def html(bruto, tipo):
    codificacao = re.search(r"charset\s*=\s*['\"]?([\w.-]+)", tipo, re.I)
    try:
        texto = bruto.decode(codificacao[1] if codificacao else "utf-8", errors="replace")
    except LookupError:
        texto = bruto.decode("utf-8", errors="replace")
    parser = Pagina()
    parser.feed(texto)
    return parser


class Visita:
    def __init__(self, url, request=None):
        self.dominio = pj.dominio(url)
        self.request = request or requisicao
        self.robots = {}
        self.vistas = set()
        self.restantes = MAX_REQUISICOES
        self.fim = time.monotonic() + PRAZO
        self.proxima = 0
        self.atraso = 0.5

    def baixar(self, url, *, robots=False):
        for _ in range(4):
            if not pj.mesmo_titular(pj.dominio(url), self.dominio):
                raise pj.Falha("redirecionamento_fora_do_dominio")
            partes = urlsplit(url)
            if (re.search(r"%2f|%5c", partes.path, re.I)
                    or any(p in {".", ".."} for p in unquote(partes.path).split("/"))):
                raise pj.Falha("caminho_site_invalido")
            if not robots:
                if url in self.vistas:
                    raise pj.Falha("pagina_ja_visitada")
                origem = urlunsplit((partes.scheme, partes.netloc, "", "", ""))
                if origem not in self.robots:
                    status, _, bruto, _ = self.baixar(origem + "/robots.txt", robots=True)
                    if status in {404, 410}:
                        self.robots[origem] = []
                    elif status == 200:
                        regras, atraso = regras_robots(bruto.decode("utf-8-sig", errors="replace"))
                        self.atraso = max(self.atraso, atraso)
                        self.proxima = max(self.proxima, time.monotonic() + atraso)
                        self.robots[origem] = regras
                    else:
                        raise pj.Falha("robots_indisponivel")
                if not permitido(url, self.robots[origem]):
                    raise pj.Falha("robots_bloqueou")
                self.vistas.add(url)
            espera = max(0, self.proxima - time.monotonic())
            if self.restantes <= 0 or time.monotonic() + espera >= self.fim:
                raise pj.Falha("limite_por_dominio")
            time.sleep(espera)
            self.restantes -= 1
            timeout = min(TIMEOUT, max(0.01, self.fim - time.monotonic()))
            status, cabecalhos, bruto = self.request(url, timeout, MAX_ROBOTS if robots else MAX_HTML)
            self.proxima = time.monotonic() + self.atraso
            if status not in REDIRECTS:
                return status, cabecalhos, bruto, url
            destino = pj.url_publica(urljoin(url, cabecalhos.get("location", "")))
            if not destino or (url.startswith("https:") and not destino.startswith("https:")):
                raise pj.Falha("redirecionamento_invalido")
            url = destino
        raise pj.Falha("limite_redirecionamentos")

    def ler(self, url):
        status, cabecalhos, bruto, final = self.baixar(url)
        tipo = cabecalhos.get("content-type", "")
        if status != 200 or tipo.split(";")[0].strip().lower() not in {"text/html", "application/xhtml+xml"}:
            raise pj.Falha("html_indisponivel")
        return html(bruto, tipo), final

    def extrair(self, url):
        partes = urlsplit(url)
        home = urlunsplit((partes.scheme, partes.netloc, "/", "", ""))
        pagina, final = self.ler(home)
        candidatos = []
        for href in pagina.links:
            link = pj.url_publica(urljoin(final, href))
            if not link or not pj.mesmo_titular(pj.dominio(link), self.dominio):
                continue
            caminho = urlsplit(link)
            if {p.lower() for p in unquote(caminho.path).split("/")} & CAMINHO_CONTATO:
                candidatos.append(urlunsplit((caminho.scheme, caminho.netloc, caminho.path, "", "")))
        paginas = [(pagina, final)]
        for contato in list(dict.fromkeys(candidatos))[:2]:
            try:
                paginas.append(self.ler(contato))
            except (pj.Falha, OSError, ValueError, http.client.HTTPException):
                continue
        emails, telefones, redes, numeros_whatsapp = [], [], [], set()
        for registro, origem in paginas:
            texto = " ".join(registro.texto)
            emails.extend(pj.EMAIL_TEXTO.findall(texto))
            telefones.extend(FONE_ROTULADO.findall(texto))
            for href in registro.links:
                if href.lower().startswith("mailto:"):
                    emails.extend(pj.EMAIL_TEXTO.findall(unquote(href[7:].split("?", 1)[0])))
                    continue
                if href.lower().startswith("tel:"):
                    telefones.append(href[4:])
                    continue
                link = pj.url_publica(urljoin(origem, href))
                if link:
                    redes.append(link)
                    if numero := whatsapp(link):
                        numeros_whatsapp.add(numero)
        dados = pj.contatos([final], telefones + list(numeros_whatsapp), emails, redes)
        return {**dados, "dominio": self.dominio, "paginas_lidas": len(paginas),
                "whatsapp": ["https://wa.me/" + n[1:] for n in sorted(numeros_whatsapp)]}


def enriquecer(url, cnpj, oposicao, banco, *, visitar=None, agora=time.time):
    host = pj.dominio(url)
    if pj.em_oposicao({"dominio": host, "cnpj": cnpj}, oposicao):
        return {"resultado": "SUPRIMIDO"}
    visitar = visitar or (lambda endereco: Visita(endereco).extrair(endereco))
    instante = int(agora())
    reserva = instante + EXPIRA_RESERVA
    with banco:
        banco.execute("BEGIN IMMEDIATE")
        cache = banco.execute("SELECT payload, expira_em FROM sites WHERE dominio=?", (host,)).fetchone()
        if cache and cache[1] > instante:
            if cache[0] is None:
                return {"resultado": "EM_CURSO"}
            dados = json.loads(cache[0])
            # O cache guarda a coleta; a projeção segue as regras atuais.
            dados.update(pj.contatos(dados.get("sites"), dados.get("telefones"),
                                     dados.get("emails_institucionais"), dados.get("redes")))
            origem = "CACHE"
        else:
            banco.execute("INSERT OR REPLACE INTO sites VALUES (?,NULL,?)", (host, reserva))
            dados, origem = None, "SITE"
    if dados is None:
        try:
            dados = visitar(url)
        except (pj.Falha, OSError, ValueError, http.client.HTTPException):
            with banco:
                banco.execute("DELETE FROM sites WHERE dominio=? AND payload IS NULL AND expira_em=?",
                              (host, reserva))
            raise
        with banco:
            if pj.em_oposicao(dados, oposicao):
                banco.execute("DELETE FROM sites WHERE dominio=? AND payload IS NULL AND expira_em=?",
                              (host, reserva))
                return {"resultado": "SUPRIMIDO"}
            banco.execute("UPDATE sites SET payload=?, expira_em=? WHERE dominio=? AND payload IS NULL AND expira_em=?",
                          (json.dumps(dados, ensure_ascii=True), int(agora()) + EXPIRA_CACHE, host, reserva))
    if pj.em_oposicao(dados, oposicao):
        return {"resultado": "SUPRIMIDO"}
    return {"resultado": "OK", "origem": origem, **dados}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operacao", required=True).add_parser("enriquecer")
    sub.add_argument("--url", required=True)
    sub.add_argument("--cnpj")
    args = parser.parse_args(argv)
    try:
        url = pj.site_pj(args.url)
        cnpj = pj.identificador_cnpj(args.cnpj)
        if not url or (args.cnpj is not None and not cnpj):
            raise pj.Falha("url_ou_cnpj_invalido")
        oposicao = pj.carregar_oposicao()
        caminho = pj.dados_orison() / "prospeccao/sites.sqlite"
        caminho.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
        with closing(sqlite3.connect(caminho, timeout=15)) as banco:
            banco.executescript(SCHEMA)
            pj.emitir(enriquecer(url, cnpj, oposicao, banco))
        return 0
    except pj.Falha as erro:
        pj.emitir(erro.dados, sys.stderr)
    except (OSError, ValueError, sqlite3.Error, http.client.HTTPException):
        pj.emitir({"erro": "site_indisponivel"}, sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
