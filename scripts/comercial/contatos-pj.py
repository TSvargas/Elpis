"""Minimização e oposição compartilhadas pelos adaptadores de prospecção."""

import ipaddress
import json
import os
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote, urlsplit, urlunsplit


PREFIXOS = (
    "adm administrativo atendimento comercial compras contato empresa escritorio "
    "faleconosco financeiro geral info loja negocios orcamento orcamentos "
    "parcerias recepcao sac secretaria suporte vendas"
).split()
GRATUITOS = frozenset((
    "aol.com bol.com.br fastmail.com gmail.com gmx.com gmx.de googlemail.com "
    "hey.com hotmail.com hotmail.com.br icloud.com ig.com.br live.com live.com.br "
    "mail.com me.com msn.com outlook.com outlook.com.br pm.me proton.me protonmail.com "
    "terra.com.br tutanota.com uol.com.br yahoo.com yahoo.com.br yandex.com zoho.com"
).split())
# Perfil em rede social, vídeo ou link de mensagem não é site da empresa.
PLATAFORMAS = (
    "facebook.com fb.com instagram.com linkedin.com linktr.ee tiktok.com twitter.com "
    "wa.me whatsapp.com x.com youtu.be youtube.com"
).split()
CATEGORIAS_BR = frozenset("adv agr arq art com eco emp eng far imb ind inf log med net srv tec".split())
ROTULO = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
HOST = rf"(?:{ROTULO}\.)+[a-z]{{2,63}}"
EMAIL_PJ = rf"(?:{'|'.join(PREFIXOS)})@{HOST}"
HOST_HTTP = rf"^(?:https?://)?(?:www\.)?({HOST})(?:[/?#]|$)"
EMAIL_TEXTO = re.compile(r"(?<![\w.+%'-])[\w.+%'-]+@[\w.-]+\.[a-z]{2,63}", re.I)


class Falha(Exception):
    def __init__(self, erro, **dados):
        self.dados = {"erro": erro, **dados}
        super().__init__(erro)


def emitir(dados, destino=None):
    print(json.dumps(dados, ensure_ascii=True, allow_nan=False), file=destino or sys.stdout)


def dados_orison():
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "orison"


def normalizar(texto):
    ascii_texto = "".join(c for c in unicodedata.normalize("NFD", (texto or "").lower())
                          if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", ascii_texto).strip()


def identificador_cnpj(texto):
    if not isinstance(texto, str) or not re.fullmatch(r"[a-zA-Z0-9./-]+", texto):
        return None
    limpo = re.sub(r"[./-]", "", texto).upper()
    return limpo if re.fullmatch(r"[A-Z0-9]{12}[0-9]{2}", limpo) else None


def url_publica(valor):
    if (not isinstance(valor, str) or not valor.strip()
            or re.search(r"[\x00-\x20\x7f\\]", valor.strip())):
        return None
    bruto = valor.strip()
    if bruto.startswith("//"):
        bruto = "https:" + bruto
    if "://" not in bruto:
        bruto = "https://" + bruto
    try:
        partes = urlsplit(bruto)
        host = (partes.hostname or "").rstrip(".").encode("idna").decode("ascii").lower()
        if partes.scheme not in {"https", "http"} or partes.username is not None:
            return None
        if partes.port not in {None, 443 if partes.scheme == "https" else 80}:
            return None
        if not re.fullmatch(HOST, host) or host.endswith((".local", ".localhost", ".internal")):
            return None
        return urlunsplit((partes.scheme, host, partes.path or "/", partes.query, ""))
    except (ValueError, UnicodeError):
        return None


def dominio(valor):
    url = url_publica(valor)
    return urlsplit(url).hostname.removeprefix("www.") if url else None


def rotulo_br(host):
    # Rótulo registrado sob categoria do .br: termotecnica em www.termotecnica.ind.br.
    partes = (host or "").split(".")
    if len(partes) >= 3 and partes[-1] == "br" and partes[-2] in CATEGORIAS_BR:
        return partes[-3]
    return None


def mesmo_titular(host, outro):
    # Mesmo host, ou mesmo rótulo sob categorias do .br (empresa.com.br e
    # empresa.ind.br, ou loja.empresa.com.br). Fora do .br, só host igual.
    if not host or not outro:
        return False
    return host == outro or (rotulo_br(host) is not None and rotulo_br(host) == rotulo_br(outro))


def plataforma(valor):
    host = dominio(valor) or ""
    return any(host == nome or host.endswith("." + nome) for nome in PLATAFORMAS)


def site_pj(valor):
    url = url_publica(valor)
    return None if url is None or plataforma(url) else url


def telefone(valor):
    if not isinstance(valor, str):
        return None
    texto = unquote(valor).removeprefix("tel:").strip()
    if not re.fullmatch(r"\+?[0-9 ().-]+", texto):
        return None
    digitos = re.sub(r"\D", "", texto)
    internacional = texto.startswith("+") or digitos.startswith("00")
    digitos = digitos.removeprefix("00") if not texto.startswith("+") else digitos
    if not internacional and len(digitos) in {10, 11}:
        digitos = "55" + digitos
    if not internacional and not (digitos.startswith("55") and len(digitos) in {12, 13}):
        return None
    # DDD não começa por 0: 0800 e 0300 não têm forma E.164.
    if digitos.startswith("55") and len(digitos) in {12, 13} and digitos[2] == "0":
        return None
    return "+" + digitos if re.fullmatch(r"[1-9][0-9]{7,14}", digitos) else None


def itens(valor):
    if isinstance(valor, str):
        return [valor]
    if isinstance(valor, list):
        return [item for item in valor if isinstance(item, str)]
    return []


def emails_pj(valores, sites):
    dominios = {dominio(site) for site in itens(sites)} - {None} - GRATUITOS
    emails = {e.strip().lower() for e in itens(valores)}
    return sorted(e for e in emails if re.fullmatch(EMAIL_PJ, e) and e.split("@")[1] in dominios)


def rede_pj(valor):
    url = url_publica(valor)
    if not url:
        return None
    partes = urlsplit(url)
    host = partes.hostname.removeprefix("www.")
    if host in {"m.facebook.com", "m.youtube.com"}:
        host = host[2:]
    caminho = partes.path.rstrip("/")
    formatos = {
        "linkedin.com": r"/company/[a-zA-Z0-9._%-]+",
        "instagram.com": r"/(?!(?:p|reel|reels|stories|explore|accounts|direct)$)[a-zA-Z0-9._]+",
        "facebook.com": r"/(?!(?:share|sharer|login|groups|events|watch|reel|profile.php)$)[a-zA-Z0-9._-]+",
        "youtube.com": r"/(?:@[a-zA-Z0-9._%-]+|(?:channel|c|user)/[a-zA-Z0-9._%-]+)",
    }
    if host in formatos and re.fullmatch(formatos[host], caminho, re.I):
        return urlunsplit(("https", host, caminho, "", ""))
    return None


def contatos(sites=(), telefones=(), emails=(), redes=()):
    urls = sorted(set(filter(None, (url_publica(x) for x in itens(sites)))))
    sites = [url for url in urls if not plataforma(url)]
    perfis = [url for url in urls if plataforma(url)]
    return {
        "site": sites[0] if sites else None,
        "sites": sites,
        "telefones": sorted(set(filter(None, (telefone(x) for x in itens(telefones))))),
        "emails_institucionais": emails_pj(emails, sites),
        "redes": sorted(set(filter(None, (rede_pj(x) for x in itens(redes) + perfis)))),
    }


CHAVES_OPOSICAO = {"dominios": dominio, "telefones": telefone, "cnpjs": identificador_cnpj}


def arquivo_oposicao():
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return config / "orison/prospeccao-optout.json"


def carregar_oposicao(caminho=None):
    caminho = caminho or arquivo_oposicao()
    funcoes = CHAVES_OPOSICAO
    try:
        bruto = caminho.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {chave: set() for chave in funcoes}
    try:
        dados = json.loads(bruto)
        if not isinstance(dados, dict) or dados.keys() - funcoes.keys():
            raise ValueError
        saida = {}
        for chave, normalizar_valor in funcoes.items():
            valores = dados.get(chave, [])
            if not isinstance(valores, list):
                raise ValueError
            saida[chave] = {normalizar_valor(x) for x in valores}
            if None in saida[chave]:
                raise ValueError
        return saida
    except (UnicodeError, ValueError):
        raise Falha("oposicao_invalida") from None


def em_oposicao(dados, oposicao):
    if identificador_cnpj(dados.get("cnpj")) in oposicao["cnpjs"]:
        return True
    # Número da Receita identifica a empresa só quando não é compartilhado
    # (contador ou escritório); o compartilhado sai da lista de contato.
    proprios = [item.get("numero") for item in dados.get("telefones_receita") or []
                if isinstance(item, dict) and not item.get("compartilhado")]
    if {telefone(x) for x in itens(dados.get("telefones")) + itens(proprios)} & oposicao["telefones"]:
        return True
    sites = itens(dados.get("sites")) + itens(dados.get("site")) + itens(dados.get("dominio"))
    dominios = {dominio(site) for site in sites} - {None}
    return any(d == bloqueado or d.endswith("." + bloqueado)
               for d in dominios for bloqueado in oposicao["dominios"])


def endereco_publico(endereco):
    ip = ipaddress.ip_address(endereco)
    site_local = isinstance(ip, ipaddress.IPv6Address) and ip.is_site_local
    return ip.is_global and not (ip.is_multicast or ip.is_reserved or site_local)
