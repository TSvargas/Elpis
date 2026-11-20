#!/usr/bin/env python3
"""Consulta a conta própria no Asaas e executa cobranças, recorrência e NFS-e.

Produção fixa, pagador existente, sem estorno ou transferência. Cada mutação
vincula manifesto, concessão de uso e leitura de volta. Reconcilie o mesmo
digest se o efeito ficar indeterminado.
"""

from datetime import date
from decimal import Decimal
import os
import sys
from urllib.parse import urlencode

import controladoria as c


SERVICE = "asaas-controladoria"
HOST = "api.asaas.com"
READ = "ASAAS_LEITURA_API_KEY"
BILLING = "ASAAS_COBRANCA_API_KEY"
FISCAL = "ASAAS_FISCAL_API_KEY"
REF = r"[A-Za-z0-9_-]{1,64}"
IDS = {"payments": "pay_", "subscriptions": "sub_", "invoices": "inv_",
       "customers": "cus_", "financialTransactions": ""}
DETAIL = {"consultar-cobranca": "payments", "consultar-assinatura": "subscriptions",
          "consultar-nota": "invoices"}
LIST = {"listar-cobrancas": "payments", "listar-assinaturas": "subscriptions",
        "listar-notas": "invoices", "consultar-extrato": "financialTransactions"}
OPERATIONS = {
    "emitir-cobranca": ("payments", "POST", "", BILLING),
    "alterar-cobranca": ("payments", "PUT", "", BILLING),
    "cancelar-cobranca": ("payments", "DELETE", "", BILLING),
    "criar-assinatura": ("subscriptions", "POST", "", BILLING),
    "alterar-assinatura": ("subscriptions", "PUT", "", BILLING),
    "cancelar-assinatura": ("subscriptions", "DELETE", "", BILLING),
    "agendar-nota": ("invoices", "POST", "", FISCAL),
    "emitir-nota": ("invoices", "POST", "/authorize", FISCAL),
    "cancelar-nota": ("invoices", "POST", "/cancel", FISCAL),
}
CREATE = {"emitir-cobranca", "criar-assinatura", "agendar-nota"}
TAXES = ("retainIss", "iss", "pis", "cofins", "csll", "inss", "ir")
CYCLES = r"WEEKLY|BIWEEKLY|MONTHLY|BIMONTHLY|QUARTERLY|SEMIANNUALLY|YEARLY"
DISPLAY = {"payments": ("id", "status", "customer", "value", "billingType", "dueDate", "externalReference", "deleted"),
           "subscriptions": ("id", "status", "customer", "value", "billingType", "nextDueDate", "cycle",
                             "externalReference", "deleted"),
           "invoices": ("id", "status", "customer", "payment", "value", "deductions", "effectiveDate",
                        "externalReference"),
           "financialTransactions": ("id", "type", "value", "balance", "date", "paymentId")}


def entity(value, family):
    return c.identifier(value, IDS[family] + r"[A-Za-z0-9_]{1,80}")


def iso_date(value):
    return date.fromisoformat(c.identifier(value, r"[0-9]{4}-[0-9]{2}-[0-9]{2}")).isoformat()


def number(value, *, zero=False, decimals=2):
    if type(value) not in (int, float):
        raise c.Falha("numero_invalido")
    exact = Decimal(str(value))
    if not exact.is_finite() or not (0 <= exact <= 10**9) or (not exact and not zero):
        raise c.Falha("numero_invalido")
    if exact != round(exact, decimals):
        raise c.Falha("precisao_invalida")
    return float(exact)


def text(value, size, *, empty=False):
    if not isinstance(value, str) or len(value) > size or (not value.strip() and not empty):
        raise c.Falha("texto_invalido")
    if any(ord(char) < 32 and char != "\n" for char in value):
        raise c.Falha("texto_invalido")
    return value


def settings():
    conf = c.fields(c.config("asaas"), ("conta",))
    return {"conta": c.identifier(conf["conta"], REF)}


def fiscal(data):
    mandatory = ("serviceDescription", "observations", "value", "deductions",
                 "effectiveDate", "municipalServiceName", "taxes")
    c.fields(data, mandatory, ("customer", "payment", "municipalServiceId", "municipalServiceCode"))
    if ("customer" in data) == ("payment" in data):
        raise c.Falha("informe_cliente_ou_cobranca")
    if ("municipalServiceId" in data) == ("municipalServiceCode" in data):
        raise c.Falha("informe_id_ou_codigo_municipal")
    data["serviceDescription"] = text(data["serviceDescription"], 2000)
    data["observations"] = text(data["observations"], 2000, empty=True)
    data["municipalServiceName"] = text(data["municipalServiceName"], 240)
    for key in ("municipalServiceCode", "municipalServiceId"):
        if key in data:
            data[key] = c.identifier(data[key], r"[A-Za-z0-9_.-]{1,80}")
    if "payment" in data:
        data["payment"] = entity(data["payment"], "payments")
    data["deductions"] = number(data["deductions"], zero=True)
    if data["deductions"] > number(data["value"]):
        raise c.Falha("deducoes_invalidas")
    c.fields(data["taxes"], TAXES)
    if type(data["taxes"]["retainIss"]) is not bool:
        raise c.Falha("retencao_invalida")
    for name in TAXES[1:]:
        data["taxes"][name] = number(data["taxes"][name], zero=True, decimals=4)


def prepare(manifest, conf, _directory, _command):
    c.fields(manifest, ("operacao", "alvo", "dados"), ("estado",))
    op = c.identifier(manifest["operacao"], r"[a-z-]+")
    if op not in OPERATIONS:
        raise c.Falha("operacao_nao_disponivel")
    family, method, _, _ = OPERATIONS[op]
    new = op in CREATE
    target = c.identifier(manifest["alvo"], REF) if new else entity(manifest["alvo"], family)
    state = None if new else c.identifier(manifest.get("estado"), c.SHA)
    if new and "estado" in manifest:
        raise c.Falha("estado_indevido")
    data = manifest["dados"]
    if op == "agendar-nota":
        fiscal(data)
    elif family == "payments" and method in ("POST", "PUT"):
        c.fields(data, ("billingType", "value", "dueDate", *(("customer",) if new else ())),
                 ("description",))
    elif family == "subscriptions" and method in ("POST", "PUT"):
        mutable = ("billingType", "value", "nextDueDate", "cycle", "description")
        if new:
            c.fields(data, ("customer", *mutable[:-1]), ("description",))
        elif not c.fields(data, (), mutable):
            raise c.Falha("alteracao_vazia")
    else:
        c.fields(data, ())
    if "customer" in data:
        data["customer"] = entity(data["customer"], "customers")
    if "billingType" in data:
        allowed = r"BOLETO|PIX|UNDEFINED" if family == "subscriptions" else r"BOLETO|PIX|UNDEFINED|CREDIT_CARD"
        data["billingType"] = c.identifier(data["billingType"], allowed)
    if "cycle" in data:
        data["cycle"] = c.identifier(data["cycle"], CYCLES)
    if "value" in data:
        data["value"] = number(data["value"])
    for field in ("dueDate", "nextDueDate", "effectiveDate"):
        if field in data:
            data[field] = iso_date(data[field])
    if "description" in data:
        data["description"] = text(data["description"], 500)
    if new:
        data["externalReference"] = target
    if op == "agendar-nota":
        data["updatePayment"] = False
    if op == "alterar-assinatura":
        data["updatePendingPayments"] = False
    return ({"versao": 1, "ambiente": "producao", **conf, "operacao": op, "alvo": target,
             "estado": state, "dados": data}, None)


def variables(operation):
    return (READ,) if operation is None else (READ, OPERATIONS[operation][3])


def read_commands(commands):
    commands.add_parser("validar")
    commands.add_parser("consultar-saldo")
    for command in DETAIL:
        commands.add_parser(command).add_argument("id")
    for command in LIST:
        sub = commands.add_parser(command)
        sub.add_argument("--offset", type=int, default=0)
        sub.add_argument("--limite", type=int, default=20)
        if command == "consultar-extrato":
            sub.add_argument("--inicio")
            sub.add_argument("--fim")
        else:
            sub.add_argument("--referencia")


def read_identity(params):
    command = params["command"]
    if command in DETAIL:
        return command, entity(params["id"], DETAIL[command])
    if command in LIST:
        if not 0 <= params["offset"] or not 1 <= params["limite"] <= 100:
            raise c.Falha("paginacao_invalida")
        if params.get("referencia") is not None:
            c.identifier(params["referencia"], REF)
        for field in ("inicio", "fim"):
            if params.get(field) is not None:
                iso_date(params[field])
        if (params.get("inicio") and params.get("fim") and params["inicio"] > params["fim"]):
            raise c.Falha("periodo_invalido")
    return (command,)


def snapshot(row, family):
    values = {key: row[key] for key in DISPLAY[family] if key in row}
    values["id"] = entity(row.get("id"), family)
    for key, related in (("customer", "customers"), ("payment", "payments"), ("paymentId", "payments")):
        if values.get(key) is not None:
            entity(values[key], related)
    for key in ("value", "balance", "deductions"):
        if key in values and type(values[key]) not in (int, float):
            raise c.Falha("resposta_invalida")
    for key in ("externalReference", "status", "type", "billingType", "cycle",
                "dueDate", "nextDueDate", "effectiveDate", "date"):
        if values.get(key) is not None and not isinstance(values[key], str):
            raise c.Falha("resposta_invalida")
    if "deleted" in values and type(values["deleted"]) is not bool:
        raise c.Falha("resposta_invalida")
    if family != "financialTransactions" and not values.get("status") and values.get("deleted") is not True:
        raise c.Falha("resposta_invalida")
    return values


def state_digest(row, family):
    fields = snapshot(row, family)
    # O digest vincula também os dados operacionais não exibidos.
    for key in ("description", "serviceDescription", "observations", "municipalServiceName",
                "municipalServiceId", "municipalServiceCode", "taxes"):
        if key in row:
            fields[key] = row[key]
    return c.digest(fields)


class Asaas:
    def __init__(self, transport=c.request):
        self.transport = transport

    def call(self, method, path, data=None, *, key=READ):
        row = self.transport(HOST, method, "/v3" + path, os.environ.get(key),
                             "access_token", c.canonical(data) if data is not None else None)
        if row.get("errors"):
            raise c.Falha("asaas_recusou")
        return row

    def page(self, family, query):
        result = self.call("GET", "/" + family + "?" + urlencode(query))
        rows, more = result.get("data"), result.get("hasMore")
        if (not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows)
                or type(more) is not bool or len(rows) > int(query["limit"])):
            raise c.Falha("paginacao_indeterminada")
        return rows, more

    def find(self, family, ref):
        query = {"limit": 2, "externalReference": ref}
        if family in ("payments", "subscriptions"):
            query["includeDeleted"] = "true"
        rows, more = self.page(family, query)
        if more or len(rows) > 1 or any(row.get("externalReference") != ref for row in rows):
            raise c.Falha("referencia_ambigua")
        if not rows:
            return None
        row = self.detail(family, entity(rows[0].get("id"), family))
        if row is None or row.get("externalReference") != ref:
            raise c.Falha("referencia_indeterminada")
        return row

    def detail(self, family, target):
        try:
            row = self.call("GET", f"/{family}/{target}")
        except c.Falha as error:
            if error.recibo.get("http") == 404:
                return None
            raise
        if snapshot(row, family)["id"] != target:
            raise c.Falha("alvo_divergente")
        return row

    def saldo(self):
        value = self.call("GET", "/finance/balance").get("balance")
        if type(value) not in (int, float):
            raise c.Falha("saldo_invalido")
        return value

    def read(self, params):
        action = params["command"]
        if action == "validar":
            for family in LIST.values():
                rows, _ = self.page(family, {"limit": 1})
                for row in rows:
                    snapshot(row, family)
            self.saldo()
            return {"resultado": "LEITURA_VALIDADA", "rotas": 5}
        if action == "consultar-saldo":
            return {"resultado": "CONSULTADO", "saldo": self.saldo()}
        if action in DETAIL:
            family = DETAIL[action]
            row = self.detail(family, params["id"])
            if row is None:
                return {"resultado": "AUSENTE"}
            return {"resultado": "CONSULTADO", "item": snapshot(row, family),
                    "estado": state_digest(row, family)}
        family = LIST[action]
        query = {"offset": params["offset"], "limit": params["limite"]}
        for arg, key in (("referencia", "externalReference"), ("inicio", "startDate"), ("fim", "finishDate")):
            if params.get(arg) is not None:
                query[key] = params[arg]
        rows, more = self.page(family, query)
        return {"resultado": "CONSULTADO", "itens": [snapshot(row, family) for row in rows],
                "mais": more, "offset": params["offset"]}

    def write(self, db, manifest, read_only):
        op, target, data = (manifest[key] for key in ("operacao", "alvo", "dados"))
        family, method, suffix, key = OPERATIONS[op]
        is_new = op in CREATE
        path = f"/{family}" if is_new else f"/{family}/{target}{suffix}"
        invoice_effect = {"emitir-nota": "AUTHORIZED", "cancelar-nota": "CANCELED"}

        def observe(previous):
            if is_new:
                row = (self.detail(family, previous["id"]) if previous and "id" in previous
                       else self.find(family, target))
            else:
                row = self.detail(family, target)
            if row is None:
                if previous and method == "DELETE":
                    return {"resultado": "CONFERIDO", "id": target, "estado_remoto": "AUSENTE"}
                if not previous and not is_new:
                    raise c.Falha("alvo_ausente")
                return None
            view = snapshot(row, family)
            if not previous and not is_new and state_digest(row, family) != manifest["estado"]:
                raise c.Falha("estado_divergente")
            if method == "DELETE":
                matches = view.get("deleted") is True
                remote = "REMOVIDO" if matches else view["status"]
            elif suffix:
                remote = view["status"]
                if previous and remote in ("ERROR", "CANCELLATION_DENIED"):
                    return {"resultado": "RECUSADO", "id": view["id"], "estado_remoto": remote}
                matches = remote == invoice_effect[op]
            else:
                remote = view["status"]
                stable_fields = data.keys() - {"updatePayment", "updatePendingPayments"}
                matches = (view.get("deleted") is not True
                           and all(contains(row.get(field), data[field]) for field in stable_fields))
            if matches:
                return {"resultado": "CONFERIDO" if previous else "SEM_ALTERACAO",
                        "id": view["id"], "estado_remoto": remote}
            if not previous and is_new:
                raise c.Falha("referencia_ja_usada")
            if not previous and op in ("alterar-cobranca", "cancelar-cobranca") and remote not in ("PENDING", "OVERDUE"):
                raise c.Falha("estado_nao_permite_mutacao")
            if not previous and op == "emitir-nota" and remote != "SCHEDULED":
                raise c.Falha("estado_nao_permite_mutacao")
            if not previous and op == "cancelar-nota" and remote not in ("SCHEDULED", "AUTHORIZED"):
                raise c.Falha("estado_nao_permite_mutacao")
            return None

        def run():
            row = self.call(method, path, data or None, key=key)
            remote = entity(row.get("id"), family)
            if not is_new and remote != target:
                raise c.Falha("alvo_divergente")
            ack = {"id": remote}
            if suffix and row.get("status") in ("SCHEDULED", "PROCESSING_CANCELLATION"):
                ack["estado_remoto"] = row["status"]
            return ack

        identity = c.digest((SERVICE, manifest["conta"], family, "ref" if is_new else "id", target))
        return c.reconcile_write(db, manifest, identity, run, observe, read_only=read_only, unique=is_new)


def contains(observed, expected):
    # Taxes pode incluir campos que o provedor preenche por padrão.
    if isinstance(expected, dict):
        return isinstance(observed, dict) and all(observed.get(k) == v for k, v in expected.items())
    return observed == expected


def consumidor():
    payload = c.decode(sys.stdin.buffer.read())
    adapter = Asaas()
    if payload["command"] not in ("executar", "reconciliar"):
        return adapter.read(payload["params"])
    with c.journal(c.state_path()) as db:
        return adapter.write(db, payload["manifest"], payload["command"] == "reconciliar")


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(c.main("asaas", sys.modules[__name__]))
