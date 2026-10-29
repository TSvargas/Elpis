#!/usr/bin/env python3
"""Registra aprendizado interno do piloto com proveniência conferida.

Uso: python3 scripts/engenharia/registrar-aprendizado-piloto.py --entrada ARQUIVO
Acrescente --verificar para conferir sem escrever. Efeito: cria somente um JSON
novo em artefatos/piloto/aprendizados/; nunca altera registro anterior, fonte,
KB, banco do piloto, canon ou sistema externo. Repetir entrada idêntica é seguro;
ID com conteúdo diferente falha. Correção usa novo ID e supersedes. O script
confere bytes e leitura de volta; o julgamento do aprendizado cabe ao revisor.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile


ELPIS = Path(__file__).resolve().parents[2]
PALANTIR = Path.home() / "Palantir"
OUTPUT = ELPIS / "artefatos/piloto/aprendizados"
MAX_BYTES = 8 * 1024 * 1024
KINDS = {"research-observation", "synthetic-test", "operational-observation",
         "design-decision", "hypothesis"}
FIELDS = {"id", "version", "date", "kind", "scope", "claim", "consequence",
          "limitations", "reviewer", "reuse_status", "sources"}


def fail(message):
    raise ValueError(message)


def read_json(path):
    if path.stat().st_size > MAX_BYTES:
        fail("Arquivo excede 8 MiB")
    return json.loads(path.read_text(encoding="utf-8"))


def validate(record, source_root, output):
    if not isinstance(record, dict) or set(record) - FIELDS - {"supersedes"}:
        fail("Campos desconhecidos no registro")
    if not FIELDS <= set(record):
        fail("Registro incompleto")
    if not isinstance(record["id"], str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9]+(?:-[a-z0-9]+)*", record["id"]):
        fail("ID inválido")
    if type(record["version"]) is not int or record["version"] != 1:
        fail("Versão de contrato não suportada")
    if record["date"] != record["id"][:10]:
        fail("Data difere do ID")
    from datetime import date
    date.fromisoformat(record["date"])
    if record["kind"] not in KINDS:
        fail("Tipo de evidência inválido")
    if record["scope"] != "internal-pilot" or record["reuse_status"] != "local":
        fail("Registrador não promove nem recebe dados de cliente")
    for key in ("claim", "consequence", "limitations", "reviewer"):
        value = record[key]
        if not isinstance(value, str) or not value.strip() or len(value) > 6000:
            fail("Texto obrigatório inválido: " + key)
    sources = record["sources"]
    if not isinstance(sources, list) or not 1 <= len(sources) <= 20:
        fail("Informe de 1 a 20 fontes explícitas")
    seen = set()
    root = source_root.resolve()
    for source in sources:
        if not isinstance(source, dict) or set(source) != {"path", "sha256"}:
            fail("Fonte exige somente path e sha256")
        name, expected = source["path"], source["sha256"]
        if not isinstance(name, str) or not name or name in seen:
            fail("Fonte inválida ou repetida")
        seen.add(name)
        relative = Path(name)
        if not relative.parts or relative.is_absolute() or any(p.startswith(".") for p in relative.parts):
            fail("Fonte precisa ser relativa, sem traversal ou arquivo oculto")
        # Entradas humanas/QA revisadas, nunca credenciais, DBs ou código vendorizado.
        research = relative.parts[0] == "pesquisas" and relative.suffix == ".md"
        pilot = (len(relative.parts) >= 3 and relative.parts[:2] in
                 (("piloto", "docs"), ("piloto", "qa")) and
                 relative.suffix in {".md", ".json", ".txt", ".log"})
        if not research and not pilot:
            fail("Fonte fora dos relatórios de pesquisa ou docs/qa do piloto")
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            fail("Fonte ausente ou fora da raiz permitida")
        if path.stat().st_size > MAX_BYTES:
            fail("Fonte excede 8 MiB")
        if not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected):
            fail("SHA-256 inválido")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            fail("Fonte mudou: " + name)
    if "supersedes" in record:
        previous = record["supersedes"]
        if not isinstance(previous, str) or not re.fullmatch(
                r"[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9]+(?:-[a-z0-9]+)*", previous):
            fail("Referência anterior inválida")
        if previous == record["id"] or not (output / (previous + ".json")).is_file():
            fail("Registro anterior ausente")
    return record


def register(record, source_root=PALANTIR, output=OUTPUT, verify=False):
    if output.resolve() != output.absolute():
        fail("Destino não pode atravessar symlink")
    validate(record, source_root, output)
    target = output / (record["id"] + ".json")
    if target.is_symlink():
        fail("Registro não pode ser symlink")
    if target.exists():
        if read_json(target) != record:
            fail("ID já existe com outro conteúdo; use novo ID e supersedes")
        return {"id": record["id"], "status": "unchanged", "written": False}
    if verify:
        return {"id": record["id"], "status": "valid", "written": False}
    output.mkdir(parents=True, exist_ok=True)
    if output.resolve() != output.absolute():
        fail("Destino não pode atravessar symlink")
    payload = json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    descriptor, temporary = tempfile.mkstemp(prefix=".pending-", dir=output)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary, target)  # Publicação atômica sem sobrescrita.
        except FileExistsError:
            if read_json(target) != record:
                fail("ID criado concorrentemente com conteúdo diferente")
        if read_json(target) != record:
            fail("Leitura de volta divergiu")
        directory = os.open(output, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return {"id": record["id"], "status": "recorded", "written": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", required=True, type=Path)
    parser.add_argument("--verificar", action="store_true")
    args = parser.parse_args()
    try:
        result = register(read_json(args.entrada), verify=args.verificar)
    except (ValueError, OSError, TypeError, KeyError) as error:
        parser.exit(1, "Registro recusado: " + str(error) + "\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
