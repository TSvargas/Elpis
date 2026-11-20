#!/usr/bin/env python3
"""Consulta documentos e signatários e prepara envios por e-mail no Autentique.

O binding fixa organização, principal e pasta. Envio de PDF, reenvio de um
signatário pendente e bloqueio de novas assinaturas consomem concessão por uso.
Reserve cada criação no contador Free e reconcilie o mesmo digest após falha.
"""

from base64 import b64decode, b64encode
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import sys
from uuid import uuid4

import controladoria as c


SERVICE = "autentique-contratos"
HOST = "api.autentique.com.br"
TOKEN = "AUTENTIQUE_API_KEY"
UUID = r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}"
DOC_ID = rf"(?:{UUID}|[a-f0-9]{{40}})"
EMAIL = r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
OPERATIONS = {"enviar-pdf", "reenviar-assinatura", "cancelar-assinaturas"}
PAGE_SIZE = 60
PDF_LIMIT = 20 * 1024 * 1024
DOC_FIELDS = """id name sandbox deleted_at deadline_at
    signatures { public_id email signed { created_at } rejected { created_at }
                 signed_unapproved { created_at } email_events { sent delivered } }"""
IDENTITY = "query { me { id organization { id } } }"
IN_FOLDER = """query ($folder: UUID!, $page: Int!) {
    documentsByFolder(folder_id: $folder, limit: 60, page: $page) {
        data { id name sandbox deleted_at } has_more_pages } }"""
DETAIL = "query ($id: UUID!) { document(id: $id) { " + DOC_FIELDS + " } }"
CREATE = """mutation ($document: DocumentInput!, $signers: [SignerInput!]!, $file: Upload!,
                      $org: Int!, $folder: UUID!) {
    createDocument(document: $document, signers: $signers, file: $file,
                   organization_id: $org, folder_id: $folder) { id } }"""
RESEND = "mutation ($ids: [UUID!]!) { resendSignatures(public_ids: $ids) }"
CANCEL = """mutation ($id: UUID!, $document: UpdateDocumentInput!) {
    updateDocument(id: $id, document: $document) { id deadline_at } }"""


def doc_id(value):
    return c.identifier(value, DOC_ID)


def email(value):
    if not isinstance(value, str) or len(value) > 254:
        raise c.Falha("email_invalido")
    return c.identifier(value, EMAIL).lower()


def timestamp(value):
    if not isinstance(value, str):
        raise c.Falha("prazo_invalido")
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise c.Falha("prazo_sem_fuso")
    return result.astimezone(timezone.utc)


def settings():
    conf = c.fields(c.config("autentique"), ("organizacao", "pasta", "principal"))
    if type(conf["organizacao"]) is not int or not 1 <= conf["organizacao"] < 2**31:
        raise c.Falha("organizacao_invalida")
    # A API tipa a pasta como UUID, mas os ids reais têm 40 hexadecimais,
    # como os de documento e de usuário.
    return {**conf, "pasta": c.identifier(conf["pasta"], DOC_ID),
            "principal": doc_id(conf["principal"])}


def prepare(manifest, conf, directory, command):
    c.fields(manifest, ("operacao", "alvo", "dados"), ("estado", "referencia"))
    op = c.identifier(manifest["operacao"], r"[a-z-]+")
    if op not in OPERATIONS:
        raise c.Falha("operacao_nao_disponivel")
    target, data = manifest["alvo"], manifest["dados"]
    pdf = None
    if op == "enviar-pdf":
        if "estado" in manifest or "referencia" in manifest:
            raise c.Falha("campo_indevido")
        target = c.identifier(target, UUID)
        c.fields(data, ("titulo", "pdf", "pdf_sha256", "signatarios", "competencia", "uso_externo_maximo"))
        title = data["titulo"]
        if not isinstance(title, str) or not title.strip() or not title.isprintable() or len(title) > 100:
            raise c.Falha("titulo_invalido")
        signers = data["signatarios"]
        if not isinstance(signers, list) or not 1 <= len(signers) <= 20:
            raise c.Falha("signatarios_invalidos")
        emails = [email(item) for item in signers]
        if len(set(emails)) != len(emails):
            raise c.Falha("signatarios_duplicados")
        mes = c.identifier(data["competencia"], r"[0-9]{4}-(?:0[1-9]|1[0-2])")
        external = data["uso_externo_maximo"]
        if type(external) is not int or not 0 <= external <= 10:
            raise c.Falha("uso_externo_invalido")
        checksum = c.identifier(data["pdf_sha256"], r"[0-9a-f]{64}")
        if command == "executar" and mes != c.month():
            raise c.Falha("competencia_desatualizada")
        if command != "reconciliar":
            path = directory / Path(data["pdf"])
            with path.open("rb") as stream:
                blob = stream.read(PDF_LIMIT + 1)
            if len(blob) > PDF_LIMIT or not blob.startswith(b"%PDF-") or not blob.rstrip().endswith(b"%%EOF"):
                raise c.Falha("pdf_invalido")
            if hashlib.sha256(blob).hexdigest() != checksum:
                raise c.Falha("pdf_divergente")
            if command == "executar":
                pdf = b64encode(blob).decode("ascii")
        data = {"nome": f"{title.strip()} [elpis-{target}]", "signatarios": sorted(emails),
                "pdf_sha256": checksum, "competencia": mes, "uso_externo_maximo": external}
        state = ref = None
    else:
        target, state = doc_id(target), c.identifier(manifest.get("estado"), c.SHA)
        ref = None
        if op == "reenviar-assinatura":
            ref = c.identifier(manifest.get("referencia"), UUID)
            c.fields(data, ("signatario",))
            data = {"signatario": doc_id(data["signatario"])}
        else:
            if "referencia" in manifest:
                raise c.Falha("referencia_indevida")
            c.fields(data, ("prazo",))
            cutoff = timestamp(data["prazo"])
            if command == "executar" and cutoff > datetime.now(timezone.utc):
                raise c.Falha("prazo_de_cancelamento_futuro")
            data = {"prazo": cutoff.isoformat(timespec="milliseconds").replace("+00:00", "Z")}
    return ({"versao": 1, "ambiente": "producao", **conf, "operacao": op, "alvo": target,
             "estado": state, "referencia": ref, "dados": data}, pdf)


def variables(_operation):
    return (TOKEN,)


def read_commands(commands):
    commands.add_parser("validar").add_argument("id")
    commands.add_parser("consultar-status").add_argument("id")
    commands.add_parser("listar-documentos").add_argument("--pagina", type=int, default=1)
    commands.add_parser("uso")


def read_identity(params):
    action = params["command"]
    if action in ("validar", "consultar-status"):
        return action, "doc-" + doc_id(params["id"])
    if action == "listar-documentos" and not 1 <= params["pagina"] < 2**31:
        raise c.Falha("pagina_invalida")
    return (action,)


def multipart(query, variables, blob):
    boundary = "orison-" + uuid4().hex
    marker = b"--" + boundary.encode()
    parts = []
    for name, contents, extra in (
        ("operations", c.canonical({"query": query, "variables": variables}), ""),
        ("map", b'{"file":["variables.file"]}', ""),
        ("file", blob, '; filename="contrato.pdf"\r\nContent-Type: application/pdf'),
    ):
        header = f'Content-Disposition: form-data; name="{name}"{extra}'.encode()
        parts.append(marker + b"\r\n" + header + b"\r\n\r\n" + contents + b"\r\n")
    return b"".join(parts) + marker + b"--\r\n", f"multipart/form-data; boundary={boundary}"


def signer_state(signature):
    if not isinstance(signature, dict):
        raise c.Falha("signatario_invalido")
    events = signature.get("email_events") or {}
    if not isinstance(events, dict):
        raise c.Falha("eventos_invalidos")
    return {"id": doc_id(signature["public_id"]),
            "assinado": bool(signature.get("signed")),
            "rejeitado": bool(signature.get("rejected")),
            "pendente_aprovacao": bool(signature.get("signed_unapproved")),
            "envio_registrado": bool(events.get("sent")),
            "entrega_registrada": bool(events.get("delivered"))}


def projection(doc):
    if not isinstance(doc.get("signatures"), list):
        raise c.Falha("signatarios_indeterminados")
    cutoff = doc.get("deadline_at")
    blocked = cutoff is not None and timestamp(cutoff) <= datetime.now(timezone.utc)
    return {"id": doc_id(doc["id"]), "prazo": cutoff, "bloqueado": blocked,
            "signatarios": [signer_state(signature) for signature in doc["signatures"]]}


def state_digest(doc):
    return c.digest({"id": doc_id(doc["id"]), "nome": doc["name"], "prazo": doc.get("deadline_at"),
                     "signatarios": sorted(doc["signatures"], key=lambda s: doc_id(s["public_id"]))})


class Autentique:
    def __init__(self, settings, transport=c.request):
        self.settings = settings
        self.transport = transport

    def graph(self, query, variables=None, blob=None):
        variables = variables or {}
        if blob is None:
            data = c.canonical({"query": query, "variables": variables})
            content_type = "application/json"
        else:
            data, content_type = multipart(query, variables, blob)
        result = self.transport(HOST, "POST", "/v2/graphql", os.environ.get(TOKEN),
                                "Authorization", data, content_type=content_type)
        if result.get("errors") or not isinstance(result.get("data"), dict):
            raise c.Falha("graphql_recusou_ou_sem_dados")
        return result["data"]

    def identity(self):
        me = self.graph(IDENTITY).get("me")
        if (not isinstance(me, dict) or not isinstance(me.get("organization"), dict)
                or str(me["organization"].get("id")) != str(self.settings["organizacao"])
                or me.get("id") != self.settings["principal"]):
            raise c.Falha("principal_ou_organizacao_divergente")

    def page(self, page):
        result = self.graph(IN_FOLDER, {"folder": self.settings["pasta"], "page": page}).get("documentsByFolder")
        if not isinstance(result, dict):
            raise c.Falha("pasta_indisponivel")
        rows, more = result.get("data"), result.get("has_more_pages")
        if (not isinstance(rows, list) or len(rows) > PAGE_SIZE or type(more) is not bool
                or any(not isinstance(row, dict) or type(row.get("sandbox")) is not bool
                       or "deleted_at" not in row or not isinstance(row.get("name"), str)
                       for row in rows)):
            raise c.Falha("paginacao_indeterminada")
        for row in rows:
            doc_id(row["id"])
        return [row for row in rows if not row["sandbox"] and row["deleted_at"] is None], more

    def find(self, *, identifier=None, reference=None):
        found = None
        suffix = f" [elpis-{reference}]"
        for page in range(1, 101):
            rows, more = self.page(page)
            for row in rows:
                if identifier == row["id"] or (reference and row["name"].endswith(suffix)):
                    if found is not None:
                        raise c.Falha("documento_ambiguo")
                    found = row["id"]
            if not more:
                return found
        raise c.Falha("pasta_excede_limite_de_busca")

    def document(self, identifier):
        doc = self.graph(DETAIL, {"id": identifier}).get("document")
        if (not isinstance(doc, dict) or doc_id(doc.get("id")) != identifier
                or doc.get("sandbox") is not False or "deleted_at" not in doc
                or doc["deleted_at"] is not None or not isinstance(doc.get("name"), str)):
            raise c.Falha("documento_divergente")
        return doc

    def read(self, params):
        self.identity()
        action = params["command"]
        if action == "listar-documentos":
            rows, more = self.page(params["pagina"])
            return {"resultado": "CONSULTADO", "ids": [row["id"] for row in rows], "mais": more}
        identifier = self.find(identifier=params["id"])
        if identifier is None:
            if action == "validar":
                raise c.Falha("documento_de_validacao_fora_da_pasta")
            return {"resultado": "AUSENTE"}
        doc = self.document(identifier)
        if action == "validar":
            return {"resultado": "LEITURA_VALIDADA", "organizacao": self.settings["organizacao"],
                    "pasta": self.settings["pasta"], "documento": identifier,
                    "signatarios": len(projection(doc)["signatarios"])}
        return {"resultado": "CONSULTADO", "item": projection(doc), "estado": state_digest(doc)}

    def write(self, db, manifest, blob, read_only):
        self.identity()
        op, target, data = (manifest[key] for key in ("operacao", "alvo", "dados"))
        send = op == "enviar-pdf"
        resend = op == "reenviar-assinatura"

        def observe(previous):
            if send:
                identifier = (self.find(identifier=previous["id"]) if previous and "id" in previous
                              else self.find(reference=target))
            else:
                identifier = self.find(identifier=target)
            if identifier is None:
                if not send and not previous:
                    raise c.Falha("documento_fora_da_pasta")
                return None
            doc = self.document(identifier)
            view = projection(doc)
            if send:
                expected = sorted(data["signatarios"])
                actual = sorted(email(signature.get("email")) for signature in doc["signatures"])
                if doc["name"] == data["nome"] and actual == expected:
                    status = "CONFERIDO" if previous else "SEM_ALTERACAO"
                    return {"resultado": status, "id": identifier, "signatarios": len(actual)}
                if not previous:
                    raise c.Falha("referencia_ja_usada")
                return None
            if not previous and state_digest(doc) != manifest["estado"]:
                raise c.Falha("estado_divergente")
            if resend:
                signer = next((item for item in view["signatarios"] if item["id"] == data["signatario"]), None)
                if previous and previous.get("aceito") and signer is not None:
                    return {"resultado": "REENVIO_ACEITO", "id": target}
                if not previous and (not signer or view["bloqueado"] or signer["assinado"]
                                     or signer["rejeitado"] or signer["pendente_aprovacao"]):
                    raise c.Falha("signatario_indisponivel")
            elif view["bloqueado"]:
                if not previous or timestamp(view["prazo"]) == timestamp(data["prazo"]):
                    return {"resultado": "CONFERIDO" if previous else "SEM_ALTERACAO",
                            "id": target, "bloqueado": True}
            return None

        def run():
            if send:
                variables = {"document": {"name": data["nome"], "sortable": False},
                             "signers": [{"email": address, "action": "SIGN"} for address in data["signatarios"]],
                             "file": None, "org": self.settings["organizacao"], "folder": self.settings["pasta"]}
                result = self.graph(CREATE, variables, blob)
                return {"id": doc_id(result.get("createDocument", {}).get("id"))}
            if resend:
                if self.graph(RESEND, {"ids": [data["signatario"]]}).get("resendSignatures") is not True:
                    raise c.Falha("reenvio_indeterminado")
                return {"id": target, "aceito": True}
            result = self.graph(CANCEL, {"id": target, "document": {"deadline_at": data["prazo"]}})
            if doc_id(result.get("updateDocument", {}).get("id")) != target:
                raise c.Falha("alvo_divergente")
            return {"id": target}

        # Mesmo teto para todas as pastas da organização. A intenção pendente
        # trava apenas seu documento ou sua referência estável de criação.
        org = self.settings["organizacao"]
        identity = c.digest((SERVICE, org, "ref" if send else "id", target))
        quota = (data["competencia"], str(org), data["uso_externo_maximo"]) if send else None
        return c.reconcile_write(db, manifest, identity, run, observe, quota=quota,
                                 read_only=read_only, unique=send)


def uso(conf):
    path = c.state_path()
    current = c.month()
    count = 0
    if (path / "operacoes.sqlite").is_file():
        with c.journal(path) as db:
            count = db.execute("SELECT count(*) FROM operacoes WHERE competencia = ? AND conta = ?",
                               (current, str(conf["organizacao"]))).fetchone()[0]
    return {"resultado": "CONSULTADO", "competencia": current, "tentativas_locais": count, "teto": 10}


def consumidor():
    payload = c.decode(sys.stdin.buffer.read())
    adapter = Autentique(payload["settings"])
    if payload["command"] not in ("executar", "reconciliar"):
        return adapter.read(payload["params"])
    blob = b64decode(payload["attachment"], validate=True) if payload["attachment"] else None
    if payload["command"] == "executar" and payload["manifest"]["operacao"] == "enviar-pdf":
        if blob is None or hashlib.sha256(blob).hexdigest() != payload["manifest"]["dados"]["pdf_sha256"]:
            raise c.Falha("pdf_divergente")
    with c.journal(c.state_path()) as db:
        return adapter.write(db, payload["manifest"], blob, payload["command"] == "reconciliar")


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(c.main("autentique", sys.modules[__name__]))
