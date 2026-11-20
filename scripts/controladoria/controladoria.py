"""Transporte, manifesto e diário local dos adaptadores da Controladoria."""

import argparse
from contextlib import closing, contextmanager
from datetime import datetime
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tomllib
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
CONFIG = "orison"
FUSO = ZoneInfo("America/Sao_Paulo")
SHA = r"sha256-[a-f0-9]{64}"


class Falha(Exception):
    def __init__(self, codigo, **details):
        self.recibo = {"resultado": "FALHOU", "erro": codigo, **details}


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, allow_abbrev=False, **kwargs)

    def error(self, _message):
        raise Falha("argumentos_invalidos")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":")).encode()


def digest(value):
    return "sha256-" + hashlib.sha256(canonical(value)).hexdigest()


def distinct(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("chave duplicada")
    return obj


def decode(raw):
    return json.loads(raw, object_pairs_hook=distinct, parse_constant=invalid_constant)


def invalid_constant(_name):
    raise ValueError("número não finito")


def identifier(value, pattern):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise Falha("identificador_invalido")
    return value


def fields(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() or value.keys() - set(required) - set(optional):
        raise Falha("campos_invalidos")
    return value


def load_manifest(path):
    with Path(path).open("rb") as stream:
        data = stream.read(64 * 1024 + 1)
    if len(data) > 64 * 1024:
        raise Falha("manifesto_excede_limite")
    return decode(data)


def config_path():
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / CONFIG


def config(service):
    try:
        with (config_path() / "controladoria.toml").open("rb") as stream:
            return tomllib.load(stream)[service]
    except (OSError, ValueError, KeyError):
        raise Falha("binding_local_pendente") from None


def check_bindings(names):
    try:
        with (config_path() / "segredos.toml").open("rb") as stream:
            bindings = tomllib.load(stream)["bindings"]
        if not all(bindings.get(name) == "controladoria" for name in names):
            raise Falha("mapeamento_bws_pendente")
    except (OSError, ValueError, KeyError, AttributeError):
        raise Falha("mapeamento_bws_pendente") from None


def guard(service, action, *, reserved=False):
    # A classe esperada precisa estar configurada. A classe reservada padrão
    # do guarda não basta para habilitar um binding ausente.
    try:
        policy_path = Path(os.environ.get("ESCRITA_EXTERNA_POLITICA") or config_path() / "escrita.toml")
        with policy_path.open("rb") as stream:
            section = tomllib.load(stream)[service]
        level = "reservado" if reserved else "leitura"
        if not any(re.fullmatch(pattern, " ".join(action)) for pattern in section[level]):
            raise Falha("operacao_fora_da_politica")
        result = subprocess.run(["escrita-externa", "guarda", service, *action],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=15, check=False)
    except (OSError, ValueError, KeyError, TypeError, re.error, subprocess.TimeoutExpired):
        raise Falha("guarda_indisponivel") from None
    if result.returncode:
        raise Falha("guarda_recusou", operacao=" ".join(action))


def month():
    return datetime.now(FUSO).strftime("%Y-%m")


def state_path():
    path = (Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
            / "orison/controladoria").resolve()
    if path.is_relative_to(ROOT.parents[1]):
        raise Falha("estado_dentro_da_elpis")
    return path


@contextmanager
def journal(path):
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        with closing(sqlite3.connect(path / "operacoes.sqlite")) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS operacoes (
                digest TEXT PRIMARY KEY, alvo TEXT NOT NULL, competencia TEXT,
                conta TEXT, recibo TEXT NOT NULL
            ) STRICT""")
            yield db
    except sqlite3.Error:
        raise Falha("diario_indisponivel") from None
    finally:
        os.close(fd)


def reconcile_write(db, manifest, target, run, observe, *, quota=None, read_only=False, unique=False):
    """Grava a intenção antes da chamada e conserva o bloqueio se o efeito for incerto."""
    mark = digest(manifest)
    found = db.execute("SELECT recibo FROM operacoes WHERE digest = ?", (mark,)).fetchone()
    previous = json.loads(found[0]) if found else None
    if previous and previous["resultado"] != "INDETERMINADO":
        return previous
    if not previous:
        for (receipt,) in db.execute("SELECT recibo FROM operacoes WHERE alvo = ?", (target,)):
            if json.loads(receipt)["resultado"] == "INDETERMINADO":
                raise Falha("outra_intencao_pendente_no_alvo")
            if unique:
                raise Falha("referencia_ja_usada")
        if read_only:
            raise Falha("tentativa_ausente")
    try:
        status = observe(previous)
    except Falha:
        if not previous:
            raise
        status = None
    if previous and status is None:
        return previous
    if not previous and status is None:
        mes, conta = None, None
        if quota:
            mes, conta, external = quota
            if mes != month():
                raise Falha("competencia_desatualizada")
            local = db.execute("SELECT count(*) FROM operacoes WHERE competencia = ? AND conta = ?",
                               (mes, conta)).fetchone()[0]
            if local + external >= 10:
                raise Falha("teto_mensal_atingido", competencia=mes)
        previous = {"resultado": "INDETERMINADO", "digest": mark}
        db.execute("INSERT INTO operacoes VALUES (?, ?, ?, ?, ?)",
                   (mark, target, mes, conta, canonical(previous).decode()))
        db.commit()
        try:
            ack = run()
            if ack:
                previous.update(ack)
                db.execute("UPDATE operacoes SET recibo = ? WHERE digest = ?",
                           (canonical(previous).decode(), mark))
                db.commit()
        except Falha as error:
            previous["erro"] = error.recibo["erro"]
            if "http" in error.recibo:
                previous["http"] = error.recibo["http"]
        except (KeyError, TypeError, ValueError, AttributeError):
            previous["erro"] = "resposta_invalida"
        try:
            status = observe(previous)
        except Falha as error:
            status = None
            if "erro" not in previous:
                previous.update({k: v for k, v in error.recibo.items() if k in ("erro", "http")})
        except (KeyError, TypeError, ValueError, AttributeError):
            status = None
            previous.setdefault("erro", "resposta_invalida")
        if status is None:
            db.execute("UPDATE operacoes SET recibo = ? WHERE digest = ?",
                       (canonical(previous).decode(), mark))
            db.commit()
            return previous
    receipt = {"digest": mark, **status}
    db.execute("""INSERT INTO operacoes VALUES (?, ?, NULL, NULL, ?)
        ON CONFLICT (digest) DO UPDATE SET recibo = excluded.recibo""",
               (mark, target, canonical(receipt).decode()))
    db.commit()
    return receipt


def request(host, method, path, token, header, body=None, *,
            content_type="application/json", connect=http.client.HTTPSConnection):
    if not isinstance(token, str) or not re.fullmatch(r"[!-~]+", token):
        raise Falha("credencial_ausente_ou_invalida")
    headers = {"Accept": "application/json", "User-Agent": "orison-controladoria/1.0",
               header: f"Bearer {token}" if header == "Authorization" else token}
    if body is not None:
        headers["Content-Type"] = content_type
    try:
        with closing(connect(host, timeout=20)) as connection:
            connection.request(method, path, body=body, headers=headers)
            with connection.getresponse() as response:
                if not 200 <= response.status < 300:
                    raise Falha("http_falhou", http=response.status)
                data = response.read(2 * 1024 * 1024 + 1)
    except (OSError, http.client.HTTPException):
        raise Falha("transporte_indeterminado") from None
    if len(data) > 2 * 1024 * 1024 or token.encode() in data:
        raise Falha("resposta_invalida")
    try:
        decoded = decode(data)
    except (ValueError, UnicodeError):
        raise Falha("resposta_invalida") from None
    if not isinstance(decoded, dict):
        raise Falha("resposta_invalida")
    return decoded


def receipt(function):
    try:
        result = function()
    except Falha as error:
        result = error.recibo
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        result = Falha("entrada_resposta_ou_estado_invalido").recibo
    print(canonical(result).decode())
    return int(result["resultado"] in ("FALHOU", "INDETERMINADO", "RECUSADO"))


def injected(module, names, payload):
    """O sub-processo recebe só as variáveis do binding e dados pelo stdin."""
    check_bindings(names)
    code = (f"import os; os.umask(0o077); import {module} as adapter; import controladoria as c; "
            "raise SystemExit(c.receipt(adapter.consumidor))")
    return subprocess.run(["secret-run", *names, "--", sys.executable, "-B", "-c", code],
                          input=canonical(payload), cwd=ROOT, check=False).returncode


def cli(module, provider, argv=None):
    parser = Parser(description=provider.__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    provider.read_commands(commands)
    for command in ("planejar", "executar", "reconciliar"):
        sub = commands.add_parser(command)
        sub.add_argument("manifesto", type=Path)
        if command != "planejar":
            sub.add_argument("--digest", required=True)
    args = parser.parse_args(argv)
    command = args.command
    settings = provider.settings()
    if command in ("planejar", "executar", "reconciliar"):
        manifest, attachment = provider.prepare(load_manifest(args.manifesto), settings,
                                                args.manifesto.parent, command)
        mark = digest(manifest)
        operation = manifest["operacao"]
        if command == "planejar":
            print(canonical({"resultado": "PLANEJADO", "servico": provider.SERVICE,
                             "operacao": operation, "digest": mark}).decode())
            return 0
        if mark != args.digest:
            raise Falha("manifesto_divergente")
        mutate = command == "executar"
        names = provider.variables(operation if mutate else None)
        check_bindings(names)
        guard(provider.SERVICE, (operation, mark) if mutate else ("reconciliar",),
              reserved=mutate)
        return injected(module, names, {"command": command, "manifest": manifest,
                                        "attachment": attachment, "settings": settings})
    params = vars(args)
    action = provider.read_identity(params)
    if command == "uso":
        return receipt(lambda: provider.uso(settings))
    guard(provider.SERVICE, action)
    return injected(module, provider.variables(None), {"command": command, "params": params,
                                                        "settings": settings})


def main(module, provider):
    try:
        return cli(module, provider)
    except Falha as error:
        print(canonical(error.recibo).decode(), file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        print(canonical(Falha("entrada_ou_estado_invalido").recibo).decode(), file=sys.stderr)
    return 1
