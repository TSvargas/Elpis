#!/usr/bin/env python3
"""Servidor HTTP local do Elpis CC: só GET/HEAD, só 127.0.0.1, só leitura."""

from __future__ import annotations

import argparse
import errno
import http.client
import json
import os
import socketserver
import sys
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coletor  # noqa: E402

PORTA_PADRAO = 47800
CACHE_S = 2
LIMITE_ARQUIVO = 512 * 1024

CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; "
    "img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; "
    "frame-ancestors 'none'"
)

TIPOS = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
}


def _contido(base, segmentos):
    """Arquivo regular dentro de `base`, ou None. Recusa `..` e links que saem."""
    if not segmentos or any(s in (".", "..") for s in segmentos):
        return None
    try:
        base = Path(base).resolve()
        alvo = base.joinpath(*segmentos).resolve()
        if not alvo.is_relative_to(base) or not alvo.is_file():
            return None
    except (OSError, RuntimeError, ValueError):
        return None
    return alvo


class Manipulador(BaseHTTPRequestHandler):
    server_version = "elpis-cc"
    sys_version = ""

    def log_message(self, formato, *args):  # saída silenciosa
        pass

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", CSP)
        super().end_headers()

    def _responder(self, codigo, tipo, corpo, extras=()):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        for k, v in extras:
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            try:
                self.wfile.write(corpo)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def send_error(self, codigo, message=None, explain=None):
        try:
            frase = HTTPStatus(codigo).phrase
        except ValueError:
            frase = "Erro"
        extras = [("Cache-Control", "no-store")]
        if codigo == 405:
            extras.append(("Allow", "GET, HEAD"))
        self.close_connection = True
        self._responder(codigo, "text/plain; charset=utf-8", f"{codigo} {frase}\n".encode(), extras)

    def _host_valido(self):
        host = (self.headers.get("Host") or "").strip().lower() if self.headers else ""
        return host in self.server.hosts_validos

    def do_GET(self):
        self._tratar()

    def do_HEAD(self):
        self._tratar()

    def __getattr__(self, nome):
        # qualquer outro método (POST, PUT, ...) cai em 405
        if nome.startswith("do_"):
            return self._recusar
        raise AttributeError(nome)

    def _recusar(self):
        if not self._host_valido():
            return self.send_error(403)
        self.send_error(405)

    def _tratar(self):
        if not self._host_valido():
            return self.send_error(403)
        try:
            self._rotear()
        except Exception:
            self.send_error(500)

    def _rotear(self):
        if not self.path.startswith("/") or self.path.startswith("//"):
            return self.send_error(404)
        partes = urlsplit(self.path)
        caminho = unquote(partes.path)
        if "\x00" in caminho or "\\" in caminho:
            return self.send_error(404)
        if caminho == "/api/estado":
            return self._estado()
        if caminho == "/api/arquivo":
            return self._arquivo(partes.query)
        if caminho.startswith("/api/"):
            return self.send_error(404)
        if caminho == "/ds" or caminho.startswith("/ds/"):
            return self._ds(caminho)
        self._estatico(caminho)

    def _enviar_arquivo(self, alvo, cache):
        tipo = TIPOS.get(alvo.suffix.lower())
        if tipo is None:
            return self.send_error(404)
        try:
            corpo = alvo.read_bytes()
        except OSError:
            return self.send_error(404)
        self._responder(200, tipo, corpo, [("Cache-Control", cache)])

    def _estatico(self, caminho):
        segmentos = [s for s in caminho.split("/") if s] or ["index.html"]
        alvo = _contido(self.server.web, segmentos)
        if alvo is None:
            return self.send_error(404)
        self._enviar_arquivo(alvo, "no-cache")

    def _ds(self, caminho):
        segmentos = [s for s in caminho.split("/")[2:] if s]
        if len(segmentos) < 2:
            return self.send_error(404)
        sid, resto = segmentos[0], segmentos[1:]
        catalogo = coletor.caminho_catalogo()
        try:
            dados = json.loads(catalogo.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return self.send_error(404)
        sistema = next(
            (s for s in dados.get("systems", []) if isinstance(s, dict) and s.get("id") == sid),
            None,
        ) if isinstance(dados, dict) else None
        raiz = sistema.get("root") if sistema else None
        if not isinstance(raiz, str) or os.path.isabs(raiz) or ".." in Path(raiz).parts:
            return self.send_error(404)
        alvo = _contido(catalogo.parent / raiz / "src", resto)
        if alvo is None:
            return self.send_error(404)
        self._enviar_arquivo(alvo, "no-cache")

    def _estado(self):
        corpo = json.dumps(self.server.estado(), ensure_ascii=False).encode("utf-8")
        self._responder(200, "application/json; charset=utf-8", corpo, [("Cache-Control", "no-store")])

    def _arquivo(self, query):
        valores = parse_qs(query).get("caminho")
        bruto = valores[0] if valores else ""
        if not bruto or "\x00" in bruto or not os.path.isabs(bruto):
            return self.send_error(404)
        try:
            alvo = Path(bruto).resolve()
        except (OSError, RuntimeError, ValueError):
            return self.send_error(404)
        if not any(alvo.is_relative_to(r) for r in self.server.raizes_arquivo()):
            return self.send_error(403)
        try:
            if not alvo.is_file():
                return self.send_error(404)
            if alvo.stat().st_size > LIMITE_ARQUIVO:
                return self.send_error(403)
            corpo = alvo.read_bytes().decode("utf-8", errors="replace").encode("utf-8")
        except OSError:
            return self.send_error(404)
        self._responder(200, "text/plain; charset=utf-8", corpo, [("Cache-Control", "no-store")])


class Servidor(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        # sem getfqdn: evita consulta de DNS no bind
        socketserver.TCPServer.server_bind(self)
        self.server_name = "127.0.0.1"
        self.server_port = self.server_address[1]

    def __init__(self, porta, projeto, global_, intervalo, web):
        super().__init__(("127.0.0.1", porta), Manipulador)
        self.projeto = projeto
        self.global_ = global_
        self.intervalo = intervalo
        self.web = Path(web)
        self.porta = self.server_address[1]
        self.url = f"http://127.0.0.1:{self.porta}/"
        self.hosts_validos = {f"127.0.0.1:{self.porta}", f"localhost:{self.porta}"}
        self._trava = threading.Lock()
        self._cache = None
        self._cache_em = 0.0

    def estado(self):
        with self._trava:
            if self._cache is None or time.monotonic() - self._cache_em > CACHE_S:
                self._cache = coletor.coletar(self.projeto, self.global_, self.intervalo)
                self._cache_em = time.monotonic()
            return self._cache

    def raizes_arquivo(self):
        extras = []
        if self.global_:  # o founder/ de cada projeto vem dos cartões já listados
            extras = {Path(c["arquivo"]).parent for c in self.estado().get("cartoes", [])}
        return coletor.raizes_arquivo(self.projeto, extras)


def criar_servidor(porta, projeto, global_=False, intervalo=5, web=None):
    if web is None:
        web = os.environ.get("ELPIS_CC_WEB") or Path(__file__).resolve().parent / "web"
    projeto = Path(os.path.abspath(os.path.expanduser(str(projeto))))
    return Servidor(porta, projeto, global_, intervalo, web)


def _e_elpis_cc(porta):
    """A porta já serve um elpis-cc? Pergunta ao /api/estado."""
    try:
        c = http.client.HTTPConnection("127.0.0.1", porta, timeout=2)
        try:
            c.request("GET", "/api/estado")
            r = c.getresponse()
            dados = json.loads(r.read(16 * 1024 * 1024))
        finally:
            c.close()
    except (OSError, ValueError, http.client.HTTPException):
        return False
    return isinstance(dados, dict) and dados.get("formato") == coletor.FORMATO


def _parser():
    p = argparse.ArgumentParser(
        prog="elpis-cc",
        description="Página local que observa o harness da Elpis (somente leitura).",
    )
    p.add_argument("--projeto", default="~/Elpis", help="projeto observado (padrão ~/Elpis)")
    p.add_argument("--global", dest="global_", action="store_true", help="observa todos os projetos")
    p.add_argument("--porta", type=int, default=PORTA_PADRAO, help=f"porta local (padrão {PORTA_PADRAO})")
    p.add_argument("--sem-abrir", action="store_true", help="não abre o navegador")
    p.add_argument("--intervalo", type=int, default=5, help="intervalo de polling sugerido, em s (padrão 5)")
    return p


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    if not 0 <= args.porta <= 65535:
        parser.error("--porta fora do intervalo 0-65535")
    if args.intervalo < 1:
        parser.error("--intervalo precisa ser >= 1")
    projeto = Path(os.path.abspath(os.path.expanduser(args.projeto)))
    if not projeto.is_dir():
        print(f"elpis-cc: projeto não encontrado: {projeto}", file=sys.stderr)
        return 1

    try:
        servidor = criar_servidor(args.porta, projeto, args.global_, args.intervalo)
    except OSError as e:
        if e.errno != errno.EADDRINUSE:
            print(f"elpis-cc: não foi possível abrir a porta {args.porta}: {e.strerror or e}", file=sys.stderr)
            return 1
        url = f"http://127.0.0.1:{args.porta}/"
        if _e_elpis_cc(args.porta):
            if not args.sem_abrir:
                webbrowser.open(url)
            return 0
        print(f"elpis-cc: a porta {args.porta} está ocupada por outro serviço", file=sys.stderr)
        return 1

    print(f"Elpis CC: {servidor.url}", flush=True)
    if not args.sem_abrir:
        webbrowser.open(servidor.url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
