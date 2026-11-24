#!/usr/bin/env python3
"""Lê e registra o CRM da Orison nos três data sources fixos do Notion.

Cada escrita começa pela chave e termina por leitura de volta. Uma resposta
incerta é reconciliada pela mesma chave, sem reenviar a mutação às cegas.
anotar-conta anexa apenas blocos na página da Conta identificada por CNPJ.
"""

import argparse
from contextlib import contextmanager
from datetime import date
from decimal import Decimal, InvalidOperation
from email.utils import parsedate_to_datetime
import fcntl
import http.client
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlencode, urlsplit
from uuid import UUID


VERSION = "2026-03-11"
CRM = "41e78d0d-0859-8111-af69-e62d741dae69"
SOURCES = {
    "conta": ("41e78d0d-0859-8151-9878-000bcff39303", "41e78d0d-0859-8103-80d2-e8be70eba717"),
    "contato": ("41e78d0d-0859-8130-a1e9-000b57ee67c2", "41e78d0d-0859-8120-a8c0-dff07097712c"),
    "oportunidade": ("41e78d0d-0859-8135-8df5-000bb062dac8", "41e78d0d-0859-8115-98c3-caf006cab880"),
}
STAGES = ("Contato", "Descoberta", "Proposta", "Caixa recebido", "Encerrada")
OPPORTUNITY_CHANGES = {
    "estagio": ("Estágio", "status"),
    "data_contato": ("Data do contato|Data de contato|Contato em", "date"),
    "data_proposta": ("Data da proposta|Data de proposta|Proposta em", "date"),
    "data_caixa": ("Data do caixa|Data de caixa|Data do caixa recebido|Caixa recebido em", "date"),
    "valor_inicial": ("Valor inicial", "number"),
    "valor_mensal": ("Valor mensal", "number"),
    "proxima_acao": ("Próxima ação", "rich_text"),
    "data_proxima_acao": ("Data da próxima ação|Data próxima ação|Próxima ação em", "date"),
    "registro_git": ("Registro no git|Registro no Git", "rich_text|url"),
    "motivo_encerramento": ("Motivo do encerramento|Motivo de encerramento", "rich_text|select"),
}
SCHEMA = {
    "conta": {
        "nome": ("Nome", "title"),
        "cnpj": ("CNPJ", "rich_text"),
        "razao_social": ("Razão social|Razão Social", "rich_text"),
        "cnae_principal": ("CNAE principal|CNAE", "rich_text"),
        "municipio_uf": ("Município/UF|Município / UF", "rich_text"),
        "porte": ("Porte", "select"),
        "site": ("Site", "url"),
        "telefone": ("Telefone", "phone_number"),
        "google_place_id":("Google place_id|Google Place ID|place_id", "rich_text"),
        "origem": ("Origem", "select|rich_text"),
        "relacao": ("Relação", "select"),
        "proximo_passo": ("Próximo passo", "rich_text"),
        "data_proximo_passo": ("Data do próximo passo|Data próximo passo|Próximo passo em", "date"),
    },
    "contato": {
        "nome": ("Nome", "title"),
        "email": ("Email|E-mail", "email"),
        "telefone": ("Telefone", "phone_number"),
        "cargo": ("Cargo", "rich_text"),
        "papel": ("Papel", "select"),
        "linkedin": ("LinkedIn", "url"),
        "conta": ("Conta", "relation"),
        "origem": ("Origem", "select|rich_text"),
        "base_legal": ("Base legal da LGPD|Base legal LGPD|Base legal", "select"),
    },
    "oportunidade": {
        "nome": ("Nome", "title"),
        "conta": ("Conta", "relation"),
        "problema": ("Problema", "rich_text"),
        "origem": ("Origem", "select|rich_text"),
        **OPPORTUNITY_CHANGES,
    },
}
OPTIONS = {
    "porte": ("Microempresa", "Pequeno porte", "Demais", "Não informado"),
    "relacao": ("Prospect", "Cliente", "Ex-cliente", "Parceiro"),
    "papel": ("Sponsor", "Operador", "Decisor", "Técnico", "Outro"),
    "base_legal": ("Legítimo interesse", "Consentimento", "Contrato"),
    "estagio": STAGES,
}
THROTTLED = (429, 529)
ATTEMPTS = 3
MAX_RETRY_AFTER = 30
NOTE_MAX_BLOCKS = 100
NOTE_MAX_BYTES = 500_000
NOTE_HEADINGS = ("heading_1", "heading_2", "heading_3", "heading_4")
CPF_PATTERN = re.compile(
    r"(?<![0-9])(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}"
    r"|\*{3}\.?[0-9]{3}\.?[0-9]{3}-?\*{2})(?![0-9])"
)
UNSUPPORTED_NOTE_LINE = re.compile(
    r"^(?:#|>|\||[+*](?:\s|$)|[0-9]+[.)](?:\s|$)|[-=]+$|"
    r"(?:[-*_]\s*){3,}$|:?-+:?(?: *\| *:?-+:?)+\|?$|"
    r"\[.*?\]:|\[[ xX]\](?:\s|$))"
)
UNSUPPORTED_NOTE_INLINE = re.compile(
    r"`|\[[^]]+\]\s*[\[(]|!\[|<[/!?a-zA-Z][^>]*>|\*\*|~~|"
    r"(?<!\w)(?:\*\S[^*]*\*|_\S[^_]*_|__\S.*?__)(?!\w)"
)


class Failure(Exception):
    def __init__(self, code, *, status=None, retry_at=None, field=None, source=None):
        self.code = code
        self.status = status
        self.retry_at = retry_at
        self.field = field
        self.source = source

    def receipt(self):
        return {key: value for key, value in {
            "resultado": "INDETERMINADO" if self.code == "escrita_indeterminada" else "FALHOU",
            "erro": self.code, "http": self.status,
            "campo": self.field, "fonte": self.source,
        }.items() if value is not None}


def uuid(value, code="id_invalido"):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-fA-F]{32}|[0-9a-fA-F-]{36}", value):
        raise Failure(code)
    try:
        return str(UUID(value))
    except ValueError:
        raise Failure(code) from None


def cnpj(value):
    if not re.fullmatch(r"[A-Za-z0-9./\s-]+", value, re.ASCII):
        raise Failure("cnpj_invalido")
    document = re.sub(r"[./\s-]", "", value, flags=re.ASCII).upper()
    if not re.fullmatch(r"[A-Z0-9]{12}[0-9]{2}", document) or len(set(document)) == 1:
        raise Failure("cnpj_invalido")
    base = document[:12]
    for _ in range(2):
        total = sum((ord(char) - 48) * (2 + index % 8)
                    for index, char in enumerate(reversed(base)))
        base += str(0 if total % 11 < 2 else 11 - total % 11)
    if base != document:
        raise Failure("cnpj_invalido")
    return document


def email(value):
    value = value.strip().lower()
    if len(value) > 254 or not re.fullmatch(r"[^@\s\x00-\x1f\x7f]+@[^@\s\x00-\x1f\x7f]+", value):
        raise Failure("email_invalido")
    return value


def retry_delay(header, attempt):
    if header is None:
        return 2 ** attempt
    try:
        if re.fullmatch(r"[0-9]+", header):
            return int(header)
        return max(0, parsedate_to_datetime(header).timestamp() - time.time())
    except (TypeError, ValueError, OverflowError):
        return 2 ** attempt


@contextmanager
def exclusive_run():
    """Serializa operações do adaptador no mesmo usuário e host."""
    path = Path.home() / ".local/state/orison-notion-crm.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


class Notion:
    def __init__(self, token, connection=None, interval=0.34):
        self.headers = {
            "Authorization": f"Bearer {token}", "Notion-Version": VERSION,
            "Content-Type": "application/json",
        }
        self.connection = connection or (lambda: http.client.HTTPSConnection("api.notion.com", timeout=15))
        self.interval = interval
        self.next_request = time.monotonic() + interval

    def once(self, method, path, body, attempt):
        time.sleep(max(0, self.next_request - time.monotonic()))
        self.next_request = time.monotonic() + self.interval
        connection = self.connection()
        try:
            data = json.dumps(body, ensure_ascii=False, allow_nan=False).encode() if body is not None else None
            connection.request(method, f"/v1{path}", body=data, headers=self.headers)
            response = connection.getresponse()
            status = response.status
            if status in THROTTLED:
                delay = retry_delay(response.getheader("Retry-After"), attempt)
                if delay > MAX_RETRY_AFTER:
                    raise Failure("retry_after_acima_do_teto", status=status)
                retry_at = time.monotonic() + delay
                self.next_request = max(self.next_request, retry_at)
                raise Failure("limite_de_requisicoes", status=status, retry_at=retry_at)
            if not 200 <= status < 300:
                raise Failure("notion_http", status=status)
            raw = response.read()
        except (OSError, http.client.HTTPException, UnicodeError):
            raise Failure("falha_de_transporte") from None
        finally:
            connection.close()
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeError):
            raise Failure("resposta_invalida") from None
        if not isinstance(result, dict):
            raise Failure("resposta_invalida")
        return result

    def read(self, method, path, body=None):
        for attempt in range(ATTEMPTS):
            try:
                return self.once(method, path, body, attempt)
            except Failure as error:
                if error.retry_at is None or attempt == ATTEMPTS - 1:
                    raise

    def listing(self, path, *, size=100, one_page=False, method="POST", **body):
        cursor = None
        seen = set()
        while True:
            data = {"page_size": size, **body}
            if cursor is not None:
                data["start_cursor"] = cursor
            if method == "GET":
                result = self.read(method, f"{path}?{urlencode(data)}")
            else:
                result = self.read(method, path, data)
            if (result.get("object") != "list" or not isinstance(result.get("results"), list)
                    or len(result["results"]) > size or type(result.get("has_more")) is not bool):
                raise Failure("resposta_invalida")
            if (result.get("request_status") or {}).get("type") == "incomplete":
                raise Failure("consulta_truncada")
            yield from result["results"]
            if one_page or result.get("has_more") is False:
                return
            cursor = result.get("next_cursor")
            if result.get("has_more") is not True or not isinstance(cursor, str) or not cursor or cursor in seen:
                raise Failure("paginacao_invalida")
            seen.add(cursor)


def parent_is(parent, kind, expected):
    return (isinstance(parent, dict) and parent.get("type") == kind
            and uuid(parent.get(kind), "parent_invalido") == expected)


def page_id(page, source):
    if (not isinstance(page, dict) or page.get("object") != "page"
            or not parent_is(page.get("parent"), "data_source_id", SOURCES[source][0])
            or page.get("in_trash") is not False or page.get("is_archived", False) is not False):
        raise Failure("pagina_fora_do_escopo", source=source)
    return uuid(page.get("id"), "resposta_invalida")


def clean_input(key, kind, value):
    value = value.strip()
    if not value or len(value) > 2000 or re.search(r"[\x00-\x08\x0b-\x1f\x7f]", value):
        raise Failure("campo_invalido", field=key)
    if key in OPTIONS and value not in OPTIONS[key]:
        raise Failure("opcao_invalida", field=key)
    if kind == "date":
        try:
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError
        except ValueError:
            raise Failure("data_invalida", field=key) from None
    if kind == "number":
        try:
            number = Decimal(value.replace(",", "."))
            if not number.is_finite() or number < 0 or number >= 10 ** 12 or number.as_tuple().exponent < -2:
                raise InvalidOperation
        except InvalidOperation:
            raise Failure("valor_invalido", field=key) from None
        return float(number)
    if kind == "url":
        try:
            url = urlsplit(value)
            if url.scheme not in ("http", "https") or not url.hostname or url.username or url.password:
                raise ValueError
        except ValueError:
            raise Failure("url_invalida", field=key) from None
    return value


def note_blocks(title, path):
    title = clean_input("titulo", "rich_text", title)
    if "\n" in title or "\t" in title:
        raise Failure("campo_invalido", field="titulo")
    if CPF_PATTERN.search(title):
        raise Failure("cpf_na_nota", field="titulo")
    try:
        markdown = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError, ValueError):
        raise Failure("arquivo_nota_invalido", field="arquivo") from None
    if CPF_PATTERN.search(markdown):
        raise Failure("cpf_na_nota", field="arquivo")

    blocks = [(NOTE_HEADINGS[0], title)]
    paragraph = []
    for raw_line in [*markdown.split("\n"), ""]:
        line = raw_line.strip()
        marker = re.fullmatch(r"(#{1,3}|-) +(.+)", line)
        content = marker[2] if marker else line
        bullet = marker is not None and marker[1] == "-"
        if line and (raw_line.startswith(("    ", "\t"))
                     or (marker and raw_line.startswith(" "))
                     or (not marker and UNSUPPORTED_NOTE_LINE.match(line))
                     or (bullet and (UNSUPPORTED_NOTE_LINE.match(content) or content.startswith("- ")))
                     or UNSUPPORTED_NOTE_INLINE.search(content)):
            raise Failure("markdown_nota_invalido", field="arquivo")
        if line and not marker:
            paragraph.append(clean_input("arquivo", "rich_text", line))
            continue
        if paragraph:
            blocks.append(("paragraph", clean_input("arquivo", "rich_text", " ".join(paragraph))))
            paragraph.clear()
        if marker:
            kind = "bulleted_list_item" if bullet else NOTE_HEADINGS[len(marker[1]) - 1]
            blocks.append((kind, clean_input("arquivo", "rich_text", content)))
        if len(blocks) > NOTE_MAX_BLOCKS:
            raise Failure("limite_blocos_nota", field="arquivo")
    if len(blocks) == 1:
        raise Failure("markdown_nota_invalido", field="arquivo")
    return blocks


def block_text(block):
    return "".join(item["plain_text"] for item in block[block["type"]]["rich_text"])


def property_value(page, name, kind):
    prop = page["properties"][name]
    if prop.get("type") != kind:
        raise Failure("tipo_de_propriedade_divergente")
    value = prop[kind]
    if kind in ("title", "rich_text"):
        return "".join(item["plain_text"] for item in value)
    if kind in ("select", "status"):
        return value["name"] if value is not None else None
    if kind == "date":
        return value["start"] if value is not None else None
    if kind == "relation":
        if prop.get("has_more"):
            raise Failure("relacao_truncada")
        return [uuid(item["id"], "resposta_invalida") for item in value]
    return value


class CRMAdapter:
    def __init__(self, notion):
        self.notion = notion
        self.schemas = {}

    def schema(self, source):
        if source in self.schemas:
            return self.schemas[source]
        identifier, database = SOURCES[source]
        obj = self.notion.read("GET", f"/data_sources/{identifier}")
        if (obj.get("object") != "data_source" or uuid(obj.get("id")) != identifier
                or obj.get("in_trash") is not False
                or not parent_is(obj.get("parent"), "database_id", database)
                or not parent_is(obj.get("database_parent"), "page_id", CRM)):
            raise Failure("fonte_fora_do_escopo", source=source)
        props = obj["properties"]
        fields = {}
        for key, (names, kinds) in SCHEMA[source].items():
            candidates = [name for name in names.split("|") if name in props]
            # A base só tem uma propriedade title; seu rótulo não é estrutural.
            if key == "nome":
                candidates = [name for name, prop in props.items() if prop.get("type") == "title"]
            if len(candidates) != 1 or props[candidates[0]].get("type") not in kinds.split("|"):
                raise Failure("esquema_divergente", field=key, source=source)
            name = candidates[0]
            prop = props[name]
            kind = prop["type"]
            config = prop[kind]
            if kind == "relation" and uuid(config.get("data_source_id")) != SOURCES["conta"][0]:
                raise Failure("relacao_fora_do_escopo", field=key, source=source)
            options = {}
            if kind in ("select", "status"):
                for option in config["options"]:
                    option_id = option["id"]
                    if not isinstance(option_id, str) or not option_id:
                        raise Failure("esquema_divergente", field=key, source=source)
                    options[option["name"]] = option_id
            if key in OPTIONS and not set(OPTIONS[key]).issubset(options):
                raise Failure("opcoes_divergentes", field=key, source=source)
            fields[key] = (name, kind, options)
        self.schemas[source] = fields
        return fields

    def value(self, page, source, key):
        name, kind, _ = self.schema(source)[key]
        return property_value(page, name, kind)

    def properties(self, source, values):
        props = {}
        expected = {}
        for key, value in values.items():
            name, kind, options = self.schema(source)[key]
            if kind == "relation":
                encoded = [{"id": value}]
                value = [value]
            else:
                value = clean_input(key, kind, value)
                if kind in ("title", "rich_text"):
                    encoded = [{"type": "text", "text": {"content": value}}]
                elif kind in ("select", "status"):
                    if value not in options:
                        raise Failure("opcao_nao_cadastrada", field=key, source=source)
                    encoded = {"id": options[value]}
                elif kind == "date":
                    encoded = {"start": value}
                else:
                    encoded = value
            props[name] = {kind: encoded}
            expected[key] = value
        return props, expected

    def matches(self, page, source, expected):
        return all(self.value(page, source, key) == value for key, value in expected.items())

    def condition(self, source, key, operator, value):
        name, kind, _ = self.schema(source)[key]
        return {"property": name, kind: {operator: value}}

    def query(self, source, keys, *, size=100, one_page=False, **body):
        schema = self.schema(source)
        path = f"/data_sources/{SOURCES[source][0]}/query"
        if keys:
            path += "?" + urlencode([("filter_properties", schema[key][0]) for key in keys])
        for page in self.notion.listing(path, size=size, one_page=one_page, **body):
            page_id(page, source)
            yield page

    def lookup(self, source, key, value):
        condition = self.condition(source, key, "equals", value)
        return self.unique(self.query(source, (key,), size=2, filter=condition))

    @staticmethod
    def unique(pages):
        first = next(pages, None)
        if next(pages, None) is not None:
            raise Failure("chave_duplicada")
        return first

    def account_id(self, key):
        page = self.lookup("conta", "cnpj", key)
        if page is None:
            raise Failure("conta_ausente")
        if self.value(page, "conta", "cnpj") != key:
            raise Failure("chave_divergente")
        return page_id(page, "conta")

    def read_page(self, source, identifier):
        page = self.notion.read("GET", f"/pages/{identifier}")
        if page_id(page, source) != identifier:
            raise Failure("id_divergente", source=source)
        return page

    def find_note(self, path, title):
        blocks = list(self.notion.listing(path, method="GET"))
        for index, block in enumerate(blocks):
            if block.get("object") != "block" or not isinstance(block.get("type"), str):
                raise Failure("resposta_invalida", source="conta")
            if block.get("in_trash") is True:
                continue
            if block["type"] in NOTE_HEADINGS and block_text(block) == title:
                return uuid(block.get("id"), "resposta_invalida"), blocks[index:]
        return None, []

    def annotate_account(self, key, expected):
        body = {"children": [
            {"object": "block", "type": kind,
             kind: {"rich_text": [{"type": "text", "text": {"content": value}}]}}
            for kind, value in expected
        ], "notifications": {"mode": "silent"}}
        if len(json.dumps(body, ensure_ascii=False).encode()) > NOTE_MAX_BYTES:
            raise Failure("limite_payload_nota", field="arquivo")

        account = self.account_id(key)
        if self.value(self.read_page("conta", account), "conta", "cnpj") != key:
            raise Failure("chave_divergente", source="conta")
        path = f"/blocks/{account}/children"
        title = expected[0][1]
        identifier, _ = self.find_note(path, title)
        if identifier is not None:
            return {"resultado": "JA_ANOTADA", "conta_id": account, "bloco_id": identifier}

        for attempt in range(ATTEMPTS):
            status, retry = None, False
            try:
                self.notion.once("PATCH", path, body, attempt)
            except Failure as error:
                if error.code == "retry_after_acima_do_teto":
                    raise
                if error.status is not None and error.status < 500 and error.status not in (409, 429):
                    raise
                status, retry = error.status, error.retry_at is not None
            try:
                identifier, observed = self.find_note(path, title)
                found = [(block["type"], block_text(block)) for block in observed[:len(expected)]]
            except (Failure, KeyError, TypeError, AttributeError):
                raise Failure("escrita_indeterminada", status=status, source="conta") from None
            if identifier is not None and found == expected:
                return {"resultado": "ANOTADA", "conta_id": account, "bloco_id": identifier,
                        "blocos": len(found)}
            if identifier is not None or not retry or attempt == ATTEMPTS - 1:
                raise Failure("escrita_indeterminada", status=status, source="conta")

    def validate(self):
        user = self.notion.read("GET", "/users/me")
        if user.get("object") != "user" or user.get("type") != "bot" or user.get("name") != "Elpis CRM":
            raise Failure("identidade_divergente")
        found = set()
        allowed_sources = {ids[0]: source for source, ids in SOURCES.items()}
        for item in self.notion.listing("/search"):
            identifier = uuid(item.get("id"))
            if item.get("object") == "page" and identifier == CRM:
                # O Nobel organiza onde a página CRM fica; o alcance é provado
                # pela busca, que não pode trazer nada fora da árvore do CRM.
                if item.get("in_trash") is not False:
                    raise Failure("crm_na_lixeira")
                found.add(CRM)
            elif item.get("object") == "data_source" and identifier in allowed_sources:
                found.add(identifier)
            elif item.get("object") == "page" and isinstance(item.get("parent"), dict):
                source = allowed_sources.get(uuid(item["parent"].get("data_source_id"), "busca_fora_do_escopo"))
                if source is None:
                    raise Failure("busca_fora_do_escopo")
                page_id(item, source)
            else:
                raise Failure("busca_fora_do_escopo")
        if CRM not in found:
            raise Failure("crm_ausente_na_busca")
        sources = {}
        for source, (identifier, _) in SOURCES.items():
            rows = list(self.query(source, ("nome",), size=1, one_page=True))
            sources[source] = {"id": identifier, "linhas_consultadas": len(rows), "esquema": "CONFERIDO"}
        return {"resultado": "VALIDADA", "bot_id": uuid(user.get("id")), "crm_id": CRM,
                "fontes_na_busca": sorted(found - {CRM}), "fontes": sources}

    def reconcile(self, source, find, expected, identifier=None):
        page = find()
        if page is None:
            return None, False
        found = page_id(page, source)
        if identifier is not None and found != identifier:
            raise Failure("id_divergente", source=source)
        page = self.read_page(source, found)
        return found, self.matches(page, source, expected)

    def mutate(self, source, properties, expected, find, identifier=None):
        if identifier is None:
            method, path = "POST", "/pages"
            body = {"parent": {"type": "data_source_id", "data_source_id": SOURCES[source][0]},
                    "properties": properties}
        else:
            method, path = "PATCH", f"/pages/{identifier}"
            body = {"properties": properties}
        for attempt in range(ATTEMPTS):
            try:
                page = self.notion.once(method, path, body, attempt)
            except Failure as error:
                if error.code == "retry_after_acima_do_teto":
                    raise
                if error.status is not None and error.status < 500 and error.status not in (409, 429):
                    raise
                status, retry = error.status, error.retry_at is not None
            else:
                status, retry = None, False
                try:
                    written = page_id(page, source)
                    if identifier is not None and written != identifier:
                        raise Failure("id_divergente", source=source)
                    if self.matches(self.read_page(source, written), source, expected):
                        return written, "CRIADO" if method == "POST" else "ATUALIZADO"
                except (Failure, KeyError, TypeError, AttributeError):
                    # Mesmo com HTTP 2xx, reconciliar se a pós-condição não pôde ser provada.
                    pass
            try:
                observed, matched = self.reconcile(source, find, expected, identifier)
            except (Failure, KeyError, TypeError, AttributeError):
                raise Failure("escrita_indeterminada", status=status, source=source) from None
            if matched:
                return observed, "RECONCILIADO"
            if not retry or observed != identifier or attempt == ATTEMPTS - 1:
                raise Failure("escrita_indeterminada", status=status, source=source)

    def read_key(self, source, key, value):
        page = self.lookup(source, key, value)
        receipt = {key: value, "resultado": "AUSENTE"}
        if page is not None:
            if self.value(page, source, key) != value:
                raise Failure("chave_divergente", source=source)
            receipt.update(id=page_id(page, source), resultado="ENCONTRADO")
        return receipt

    def upsert(self, source, key, value, values, account=None):
        if account is not None:
            values["conta"] = self.account_id(account)
        values[key] = value
        properties, expected = self.properties(source, values)

        def find():
            return self.lookup(source, key, value)

        current = find()
        identifier = None
        if current is not None:
            if self.value(current, source, key) != value:
                raise Failure("chave_divergente", source=source)
            identifier = page_id(current, source)
            if self.matches(self.read_page(source, identifier), source, expected):
                return {"resultado": "SEM_ALTERACAO", "id": identifier, key: value}
        identifier, result = self.mutate(source, properties, expected, find, identifier)
        return {"resultado": result, "id": identifier, key: value}

    def create_opportunity(self, args, values):
        source = "oportunidade"
        account = self.account_id(args.cnpj)
        values.update(conta=account, estagio="Contato")
        properties, expected = self.properties(source, values)
        condition = {"and": [self.condition(source, "conta", "contains", account),
                             self.condition(source, "problema", "equals", expected["problema"])]}

        def find():
            return self.unique(self.query(source, ("conta", "problema"), size=2, filter=condition))

        current = find()
        if current is None:
            identifier, result = self.mutate(source, properties, expected, find)
        else:
            identity = {key: expected[key] for key in ("conta", "problema")}
            if not self.matches(current, source, identity):
                raise Failure("chave_divergente", source=source)
            identifier, result = page_id(current, source), "SEM_ALTERACAO"
        return {"resultado": result, "id": identifier, "conta_id": account, "cnpj": args.cnpj}

    def update_opportunity(self, identifier, values):
        source = "oportunidade"
        if not values:
            raise Failure("nenhum_campo_para_atualizar")
        properties, expected = self.properties(source, values)

        def find():
            # O ID de entrada só vira endpoint de página após prova de pertença.
            return next((page for page in self.query(source, ("nome",))
                         if page_id(page, source) == identifier), None)

        if find() is None:
            raise Failure("oportunidade_ausente_no_escopo")
        if self.matches(self.read_page(source, identifier), source, expected):
            return {"resultado": "SEM_ALTERACAO", "id": identifier}
        _, result = self.mutate(source, properties, expected, find, identifier)
        return {"resultado": result, "id": identifier}

    def opportunities(self, args):
        source = "oportunidade"
        keys = ["conta", "estagio"]
        body = {}
        if args.command == "pipeline":
            body["filter"] = self.condition(source, "estagio", "equals", args.estagio)
        else:
            keys.extend(("proxima_acao", "data_proxima_acao"))
            date_filter = self.condition(source, "data_proxima_acao", "is_not_empty", True)
            conditions = [date_filter, self.condition(source, "proxima_acao", "is_not_empty", True)]
            if args.ate is not None:
                conditions.append(self.condition(source, "data_proxima_acao", "on_or_before", args.ate))
            body["filter"] = {"and": conditions}
            body["sorts"] = [{"property": self.schema(source)["data_proxima_acao"][0], "direction": "ascending"}]
        rows = []
        for page in self.query(source, keys, **body):
            row = {key: self.value(page, source, key) for key in keys}
            if row["estagio"] not in STAGES or len(row["conta"]) != 1:
                raise Failure("linha_divergente", source=source)
            if "proxima_acao" in row:
                row["proxima_acao"] = clean_input("proxima_acao", "rich_text", row["proxima_acao"])
                row["data_proxima_acao"] = clean_input("data_proxima_acao", "date", row["data_proxima_acao"])
            row["conta_id"] = row.pop("conta")[0]
            rows.append({"id": page_id(page, source), **row})
        return {"resultado": "CONSULTADO", "oportunidades": rows}


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, allow_abbrev=False, **kwargs)

    def error(self, message):
        raise Failure("argumentos_invalidos")


def cli(argv):
    parser = Parser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validar", help="conferir bot, busca, esquema e leitura dos três data sources")
    sub.add_parser("pipeline", help="listar oportunidades por estágio").add_argument("--estagio", required=True,
                                                                                     choices=STAGES)
    sub.add_parser("proximas-acoes", help="listar ações com data em ordem crescente").add_argument("--ate")
    sub.add_parser("conta", help="localizar conta pelo CNPJ").add_argument("--cnpj", required=True)
    sub.add_parser("contato", help="localizar contato pelo email").add_argument("--email", required=True)

    for command, fields, required in (
        ("registrar-conta", SCHEMA["conta"], ("nome", "cnpj")),
        ("anotar-conta", ("cnpj", "titulo", "arquivo"), ("cnpj", "titulo", "arquivo")),
        ("registrar-contato", (*SCHEMA["contato"], "cnpj"), ("nome", "email", "cnpj", "base_legal")),
        ("registrar-oportunidade", ("nome", "problema", "cnpj", "origem"), ("nome", "problema", "cnpj")),
        ("atualizar-oportunidade", ("id", *OPPORTUNITY_CHANGES), ("id",)),
    ):
        operation = sub.add_parser(command)
        for key in fields:
            if key != "conta":
                operation.add_argument("--" + key.replace("_", "-"), required=key in required,
                                       choices=OPTIONS.get(key))
    args = parser.parse_args(argv)
    if getattr(args, "cnpj", None) is not None:
        args.cnpj = cnpj(args.cnpj)
    if getattr(args, "email", None) is not None:
        args.email = email(args.email)
    if getattr(args, "id", None) is not None:
        args.id = uuid(args.id)
    if getattr(args, "ate", None) is not None:
        args.ate = clean_input("ate", "date", args.ate)
    if args.command == "anotar-conta":
        args.blocos = note_blocks(args.titulo, args.arquivo)
    return args


def dispatch(adapter, args):
    command = args.command
    if command == "validar":
        return adapter.validate()
    if command in ("pipeline", "proximas-acoes"):
        return adapter.opportunities(args)
    if command == "conta":
        return adapter.read_key("conta", "cnpj", args.cnpj)
    if command == "contato":
        return adapter.read_key("contato", "email", args.email)
    if command == "anotar-conta":
        return adapter.annotate_account(args.cnpj, args.blocos)
    values = {key: value for key, value in vars(args).items()
              if key not in ("command", "id", "cnpj", "email") and value is not None}
    if command == "registrar-conta":
        return adapter.upsert("conta", "cnpj", args.cnpj, values)
    if command == "registrar-contato":
        return adapter.upsert("contato", "email", args.email, values, account=args.cnpj)
    if command == "registrar-oportunidade":
        return adapter.create_opportunity(args, values)
    return adapter.update_opportunity(args.id, values)


def main(argv=None):
    try:
        args = cli(argv)
        token = os.environ.get("NOTION_CRM_API_TOKEN")
        if not token:
            raise Failure("credencial_ausente")
        with exclusive_run():
            result = dispatch(CRMAdapter(Notion(token)), args)
    except Failure as error:
        print(json.dumps(error.receipt(), ensure_ascii=False))
        return 1
    except (KeyError, TypeError, AttributeError, ValueError):
        print(json.dumps(Failure("resposta_invalida").receipt()))
        return 1
    except OSError:
        print(json.dumps(Failure("falha_local").receipt()))
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
