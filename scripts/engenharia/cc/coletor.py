#!/usr/bin/env python3
"""Coleta e projeta o estado do harness da Elpis (elpis-cc-v1). Só leitura.

Cada fonte vive num bloco isolado: falha ou ausência vira item em `fontes` e
a seção correspondente fica vazia. Contrato: ref/contrato.md.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

try:  # opcional: sem PyYAML os passos seguem a ordem do estado
    import yaml
except ImportError:
    yaml = None
try:
    import tomllib
except ImportError:
    tomllib = None

FORMATO = "elpis-cc-v1"
VERSAO = "1.0.0"

OCC_COMANDO = ["orison-command-center"]  # troca em teste
OCC_TIMEOUT_S = 15
MAX_P2 = 200
MAX_RECENTES = 20
MAX_HISTORICO_SAUDE = 200
LIMITE_CARTAO = 64 * 1024

DS_EXIBIDOS = ("orison", "cursor")
ACENTOS = ("orange", "blue", "green")
EXECUTORES = ("human", "mecanismo", "worker", "chief")
GATES = ("pending", "passed", "failed", "blocked")
REVISOES = ("pending", "accepted", "returned")
GRUPOS = {"founder": 0, "chief": 1, "sistema": 2}
SEVERIDADES = {"P0": 0, "P1": 1, "P2": 2}


# --- utilidades -----------------------------------------------------------


def _dic(v):
    return v if isinstance(v, dict) else {}


def _lista(v):
    return v if isinstance(v, list) else []


def _texto(v):
    """String não vazia ou None; '' significa não registrado."""
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return None


def _como_texto(v):
    if v is None or isinstance(v, (dict, list)):
        return None
    return _texto(str(v))


def _num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        try:
            f = float(v)
        except ValueError:
            return None
        return int(f) if f.is_integer() else f
    return None


def _datetime(v):
    """Epoch ou ISO 8601 (UTC ou local) para datetime com fuso local."""
    if v is None or isinstance(v, bool):
        return None
    try:
        if isinstance(v, (int, float)):
            dt = datetime.fromtimestamp(v, tz=timezone.utc)
        elif isinstance(v, str):
            s = v.strip()
            if not s:
                return None
            try:
                dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
            except ValueError:
                dt = datetime.fromtimestamp(float(s), tz=timezone.utc)
        else:
            return None
        return dt.astimezone()
    except (ValueError, OverflowError, OSError):
        return None


def _iso(v):
    dt = _datetime(v)
    return dt.isoformat(timespec="seconds") if dt else None


def _ts(iso):
    dt = _datetime(iso)
    return dt.timestamp() if dt else None


def _agora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _fonte(id_, estado, caminho, detalhe=None):
    return {
        "id": id_,
        "estado": estado,
        "caminho": None if caminho is None else str(caminho),
        "detalhe": detalhe,
        "lido_em": _agora(),
    }


def _erro(e):
    return f"{type(e).__name__}: {e}"


# --- caminhos -------------------------------------------------------------


def raiz_estado():
    xdg = os.environ.get("XDG_STATE_HOME", "")
    if xdg and os.path.isabs(xdg):
        return Path(xdg)
    return Path.home() / ".local" / "state"


def raiz_wf():
    v = os.environ.get("WF_ESTADO")
    return Path(v).expanduser() if v else raiz_estado() / "orison-wf"


def raiz_saude():
    v = os.environ.get("ELPIS_CC_SAUDE")
    return Path(v).expanduser() if v else raiz_estado() / "orison-saude"


def caminho_catalogo():
    v = os.environ.get("ELPIS_CC_CATALOGO")
    if v:
        return Path(v).expanduser()
    return Path.home() / "Orison" / "Tatico" / "marketplace-design" / "catalog.json"


def raiz_dotfiles():
    v = os.environ.get("DOTFILES")
    return Path(v).expanduser() if v else Path.home() / "dotfiles"


def raizes_arquivo(projeto, extras=()):
    """Raízes que /api/arquivo pode servir: despacho, wf, arc, saúde e founder/."""
    estado = raiz_estado()
    raizes = [
        estado / "despacho",
        raiz_wf(),
        estado / "orison-arc",
        raiz_saude(),
        Path(projeto) / "founder",
    ]
    raizes.extend(Path(e) for e in extras)
    out = []
    for r in raizes:
        try:
            out.append(r.resolve())
        except (OSError, RuntimeError):
            continue
    return out


# --- occ ------------------------------------------------------------------


def _ler_occ(projeto, global_):
    alvo = os.environ.get("ELPIS_CC_OCC_JSON")
    if alvo:
        caminho = alvo
        try:
            texto = Path(alvo).expanduser().read_text(encoding="utf-8")
        except FileNotFoundError:
            return None, _fonte("occ", "ausente", caminho, "arquivo não encontrado")
        except (OSError, UnicodeDecodeError) as e:
            return None, _fonte("occ", "erro", caminho, _erro(e))
    else:
        cmd = list(OCC_COMANDO) + ["--json"]
        cmd += ["--global"] if global_ else ["--project", str(projeto)]
        caminho = " ".join(cmd)
        if shutil.which(cmd[0]) is None:
            return None, _fonte("occ", "ausente", caminho, f"{cmd[0]} não encontrado")
        try:
            r = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=OCC_TIMEOUT_S,
                stdin=subprocess.DEVNULL,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return None, _fonte("occ", "erro", caminho, f"tempo esgotado ({OCC_TIMEOUT_S} s)")
        except (OSError, UnicodeDecodeError) as e:
            return None, _fonte("occ", "erro", caminho, _erro(e))
        if r.returncode != 0:
            fim = " ".join((r.stderr or "").split())[-200:]
            return None, _fonte("occ", "erro", caminho, f"saiu com código {r.returncode}: {fim}".strip(": "))
        texto = r.stdout
    try:
        dados = json.loads(texto)
    except ValueError as e:
        return None, _fonte("occ", "erro", caminho, f"JSON inválido: {e}")
    if not isinstance(dados, dict):
        return None, _fonte("occ", "erro", caminho, "JSON inesperado: esperava objeto")
    return dados, _fonte("occ", "ok", caminho)


def _gate(g):
    g = _dic(g)
    status = g.get("status") if g.get("status") in GATES else None
    ev = g.get("evidence")
    evidencia = _texto(ev.get("path")) if isinstance(ev, dict) else _texto(ev)
    out = {
        "nome": _texto(g.get("name")),
        "status": status,
        "evidencia": evidencia,
        "esperado": _texto(g.get("expected")),
    }
    return None if all(v is None for v in out.values()) else out


def _handoff(d, estado_raiz):
    origem = _texto(d.get("source"))
    dir_ = str(Path(origem).parent) if origem else str(estado_raiz / "despacho" / str(d.get("id")))
    revisao = d.get("review_state") if d.get("review_state") in REVISOES else None
    return {
        "id": d.get("id"),
        "titulo": _texto(d.get("title")),
        "motor": _texto(d.get("engine")),
        "modelo": _texto(d.get("model")),
        "esforco": _texto(d.get("effort")),
        "papel": _texto(d.get("role")),
        "estado": _texto(d.get("state")),
        "inicio": _iso(d.get("started")),
        "fim": _iso(d.get("finished")),
        "limite_s": _num(d.get("limit_seconds")),
        "aguardando_coleta": d.get("awaiting_collection") is True,
        "revisao": revisao,
        "gate": _gate(d.get("gate")),
        "relatorio": _texto(d.get("report")),
        "arc": _texto(d.get("arc")),
        "rota": _texto(_dic(d.get("route")).get("reason")),
        "dir": dir_,
        "rotulo": _texto(d.get("runtime_label")),
    }


def _arc(a):
    hs = []
    for h in _lista(a.get("handoffs")):
        h = _dic(h)
        hs.append(
            {
                "id": h.get("id"),
                "motor": _texto(h.get("motor")),
                "modelo": _texto(h.get("modelo")),
                "esforco": _texto(h.get("esforco")),
                "papel": _texto(h.get("papel")),
                "status": _texto(h.get("status")),
                "duracao_s": _num(h.get("duracao_s")),
                "revisao": _texto(h.get("revisao")),
                "gate": _texto(h.get("gate")),
            }
        )
    pieces = []
    for p in _lista(a.get("pieces")):
        pid = p.get("id") if isinstance(p, dict) else p
        if isinstance(pid, str) and pid:
            pieces.append(pid)
    tokens = a.get("tokens_total")
    return {
        "id": a.get("id"),
        "motor": _texto(a.get("motor")),
        "inicio": _iso(a.get("inicio")),
        "fim": _iso(a.get("fim")),
        "duracao_s": _num(a.get("duracao_s")),
        "aberto": a.get("aberto") is True,
        "retro_pendente": a.get("retro_pendente") is True,
        "intervencoes": _num(a.get("intervencoes")),
        "devolucoes": _num(a.get("devolucoes")),
        # repassa o objeto da fonte (entrada, saida, cache_*); sem soma inventada
        "tokens_total": tokens if isinstance(tokens, (dict, int, float)) and not isinstance(tokens, bool) else None,
        "handoffs": hs,
        "pieces": pieces,
    }


def _piece(p):
    return {
        "id": p.get("id"),
        "arc": _texto(p.get("arc")),
        "tipo": _texto(p.get("tipo")),
        "alvo": _texto(p.get("alvo")),
        "problema": _texto(p.get("problema")),
        "mudanca": _texto(p.get("mudanca")),
        "metrica": _texto(p.get("metrica")),
        "status": _texto(p.get("status")),
        "evidencia": _texto(p.get("evidencia")),
        "criado": _iso(p.get("criado")),
        "decidido": _iso(p.get("decidido")),
    }


def _ordem_desc(itens, chave):
    return sorted(itens, key=lambda x: _num(chave(x)) or 0, reverse=True)


def _secoes_vazias():
    return {
        "handoffs": [],
        "arcs": {
            "abertos": [],
            "recentes": [],
            "resumo": {
                "mediana_duracao_s": None,
                "amostra": None,
                "retros_pendentes": None,
                "pieces_status": {},
            },
        },
        "pieces": [],
        "cotas": [],
        "git": None,
        "atencao": [],
        "projetos": [],
    }


def _projetar_occ(occ, projeto, estado_raiz):
    s = _secoes_vazias()

    brutos = [d for d in _lista(occ.get("dispatches")) if isinstance(d, dict) and d.get("id")]
    s["handoffs"] = [_handoff(d, estado_raiz) for d in _ordem_desc(brutos, lambda d: d.get("started"))]
    por_id = {h["id"]: h for h in s["handoffs"]}

    arcs = [a for a in _lista(occ.get("arcs")) if isinstance(a, dict) and a.get("id")]
    abertos = [a for a in arcs if a.get("aberto") is True]
    fechados = [a for a in arcs if a.get("aberto") is not True]
    s["arcs"]["abertos"] = [_arc(a) for a in _ordem_desc(abertos, lambda a: a.get("inicio"))]
    fechados = _ordem_desc(fechados, lambda a: a.get("fim") or a.get("inicio"))
    s["arcs"]["recentes"] = [_arc(a) for a in fechados[:MAX_RECENTES]]
    resumo = _dic(occ.get("arcs_summary"))
    s["arcs"]["resumo"] = {
        "mediana_duracao_s": _num(resumo.get("mediana_duracao_s")),
        "amostra": _num(resumo.get("amostra")),
        "retros_pendentes": _num(resumo.get("retros_pendentes")),
        "pieces_status": _dic(resumo.get("pieces_status")),
    }

    pieces = [p for p in _lista(occ.get("pieces")) if isinstance(p, dict) and p.get("id")]
    s["pieces"] = [_piece(p) for p in _ordem_desc(pieces, lambda p: p.get("criado"))]

    for motor, q in _dic(occ.get("quotas")).items():
        q = _dic(q)
        s["cotas"].append(
            {
                "motor": motor,
                "pct_5h": _num(q.get("five_hour_pct")),
                "pct_7d": _num(q.get("seven_day_pct")),
                "reset_5h": _iso(q.get("five_hour_resets")),
                "reset_7d": _iso(q.get("seven_day_resets")),
                "lido_em": _iso(q.get("time")),
            }
        )

    git = _dic(occ.get("git"))
    for chave in (str(projeto), os.path.realpath(projeto)):
        g = git.get(chave)
        if isinstance(g, dict):
            s["git"] = {
                "branch": _texto(g.get("branch")),
                "sujos": _num(g.get("dirty")),
                "a_frente": _num(g.get("ahead")),
                "atras": _num(g.get("behind")),
            }
            break

    s["projetos"] = [p for p in _lista(occ.get("projects")) if isinstance(p, str) and p]
    s["atencao"] = _atencao_occ(_lista(occ.get("attention")), por_id)
    return s


def _atencao_occ(itens, handoffs):
    out = []
    for it in itens:
        it = _dic(it)
        kind = it.get("kind")
        if kind == "dispatch":
            d = _dic(it.get("dispatch"))
            hid = d.get("id")
            if not hid:
                continue
            rotulo = _texto(d.get("title")) or hid
            relatorio = _texto(d.get("report"))
            if d.get("awaiting_collection") is True:
                out.append(_item("chief", "coleta", f"Coletar {hid}: {rotulo}", it.get("since"), "handoff", hid, relatorio))
            elif d.get("state") == "concluido" and d.get("review_state") == "pending":
                out.append(_item("chief", "revisao", f"Revisar {hid}: {rotulo}", it.get("since"), "handoff", hid, relatorio))
        elif kind == "errors":
            sessao = _dic(it.get("session"))
            n = _num(it.get("count"))
            tools = ", ".join(str(t) for t in _lista(it.get("tools")))
            quem = _texto(sessao.get("title")) or _texto(sessao.get("id")) or "sem título"
            titulo = f"{n} erro(s) de ferramenta" if n is not None else "Erros de ferramenta"
            titulo += f" ({tools})" if tools else ""
            titulo += f" na sessão {quem}"
            hid = _texto(sessao.get("handoff_id"))
            ref = ("handoff", hid) if hid and hid in handoffs else ("fonte", "occ")
            # o log da sessão fica fora das raízes de /api/arquivo: sem evidência
            out.append(_item("sistema", "falha", titulo, it.get("since"), ref[0], ref[1], None))
    return out


# --- workflows ------------------------------------------------------------


def _passos_declarados(d, projeto):
    if yaml is None:
        return None
    arquivo = _texto(d.get("arquivo"))
    if not arquivo:
        return None
    candidatos = [Path(arquivo)]
    raiz = _texto(d.get("raiz"))
    if raiz and projeto is not None:
        try:
            candidatos.append(Path(projeto) / Path(arquivo).relative_to(raiz))
        except ValueError:
            pass
    for c in candidatos:
        try:
            if not c.is_file():
                continue
            doc = yaml.safe_load(c.read_text(encoding="utf-8"))
        except Exception:
            continue
        passos = _dic(doc).get("steps")
        if isinstance(passos, list):
            return [p for p in passos if isinstance(p, dict) and p.get("id") is not None]
    return None


def _passo(pid, s, y):
    executor = y.get("executor")
    executor = executor if isinstance(executor, str) and executor in EXECUTORES else None
    historico = []
    for i, h in enumerate(_lista(s.get("historico")), 1):
        h = _dic(h)
        historico.append(
            {
                "tentativa": i,
                "handoff": _texto(h.get("handoff")),
                "estado": _texto(h.get("estado")),
                "motivo": _texto(h.get("motivo")),
                "inicio": _iso(h.get("inicio")),
                "fim": _iso(h.get("fim")),
            }
        )
    handoff = _texto(s.get("handoff")) or next((h["handoff"] for h in reversed(historico) if h["handoff"]), None)
    estado = "dispensado" if s.get("dispensado") is True else (_texto(s.get("estado")) or "pendente")
    return {
        "id": pid,
        "executor": executor,
        "perfil": _como_texto(y.get("perfil")),
        "requer": [str(x) for x in _lista(y.get("requer"))],
        "gate": _como_texto(y.get("gate")),
        "on_fail": _como_texto(y.get("on_fail")),
        "estado": estado,
        "fase": _texto(s.get("fase")),
        "tentativas": _num(s.get("tentativas")) or 0,
        "voltas": _num(s.get("voltas")) or 0,
        "inicio": _iso(s.get("inicio")),
        "fim": _iso(s.get("fim")),
        "handoff": handoff,
        "cartao": _texto(s.get("cartao")),
        "resposta": _como_texto(s.get("resposta")),
        "escopo": [str(x) for x in _lista(s.get("escopo"))],
        "historico": historico,
    }


def _motivo_derivado(steps, atual):
    """Motivo da última tentativa do passo que falhou, quando o wf não o grava."""
    ordem = ([atual] if atual in steps else []) + [k for k in reversed(list(steps)) if k != atual]
    for k in ordem:
        s = _dic(steps[k])
        if s.get("estado") != "falhou":
            continue
        for h in reversed(_lista(s.get("historico"))):
            m = _texto(_dic(h).get("motivo"))
            if m:
                return m
    return None


def _projetar_wf(d, nome_projeto, projeto):
    if not isinstance(d, dict) or not d.get("id"):
        raise ValueError("estado sem id")
    steps = _dic(d.get("steps"))
    declarados = _passos_declarados(d, projeto) or []
    decl = {str(p["id"]): p for p in declarados}
    ids = list(decl) + [k for k in steps if k not in decl]
    passos = [_passo(k, _dic(steps.get(k)), decl.get(k, {})) for k in ids]
    estado = _texto(d.get("estado"))
    atual = _texto(d.get("atual"))
    motivo = _texto(d.get("motivo"))
    if motivo is None and estado in ("falhou", "limite"):
        motivo = _motivo_derivado(steps, atual)
    return {
        "id": str(d["id"]),
        "projeto": nome_projeto,
        "arquivo": _texto(d.get("arquivo")),
        "execucao": _como_texto(d.get("execucao")),
        "estado": estado,
        "atual": atual,
        "inicio": _iso(d.get("inicio")),
        "fim": _iso(d.get("fim")),
        "atualizado": _iso(d.get("atualizado")),
        "segundos": _num(d.get("segundos")),
        "max_minutos": _num(d.get("max_minutos")),
        "handoffs": _num(d.get("handoffs")),
        "max_handoffs": _num(d.get("max_handoffs")),
        "motivo": motivo,
        "passos": passos,
    }


def _ler_wf(projeto, global_):
    raiz = raiz_wf()
    if not raiz.is_dir():
        return [], _fonte("wf", "ausente", raiz, "pasta de estado dos workflows não encontrada")
    if global_:
        pastas = sorted(p for p in raiz.iterdir() if p.is_dir())
        caminho = raiz
    else:
        caminho = raiz / projeto.name
        if not caminho.is_dir():
            return [], _fonte("wf", "ausente", caminho, "sem estado de workflow para o projeto")
        pastas = [caminho]
    wfs, erros = [], []
    for pasta in pastas:
        for arq in sorted(pasta.glob("*.json")):
            try:
                dados = json.loads(arq.read_text(encoding="utf-8"))
                wfs.append(_projetar_wf(dados, pasta.name, None if global_ else projeto))
            except Exception as e:
                erros.append(f"{pasta.name}/{arq.name}: {type(e).__name__}")
    wfs.sort(key=lambda w: _ts(w["atualizado"] or w["inicio"]) or 0, reverse=True)
    if erros:
        return wfs, _fonte("wf", "erro", caminho, "estado ilegível: " + "; ".join(erros))
    return wfs, _fonte("wf", "ok", caminho)


# --- saúde ----------------------------------------------------------------


def _saude_vazia(estado):
    return {
        "estado": estado,
        "relatorio": None,
        "gerado_em": None,
        "hoje": None,
        "politica_sha256": None,
        "resumo": None,
        "dimensoes": [],
        "dimensoes_puladas": [],
        "por_codigo": [],
        "achados": [],
        "historico": [],
    }


def _historico_saude(raiz):
    arq = raiz / "historico.jsonl"
    out = []
    try:
        linhas = arq.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return out
    for linha in linhas:
        try:
            r = json.loads(linha)
        except ValueError:
            continue
        r = _dic(r)
        res = _dic(r.get("resumo"))
        if not r.get("gerado_em"):
            continue
        out.append(
            {
                "gerado_em": _iso(r.get("gerado_em")),
                "P0": _num(res.get("P0")),
                "P1": _num(res.get("P1")),
                "P2": _num(res.get("P2")),
            }
        )
    return out[-MAX_HISTORICO_SAUDE:]


def _projetar_saude(rel, caminho):
    achados_brutos = [a for a in _lista(rel.get("achados")) if isinstance(a, dict)]
    contagem = {}
    for a in achados_brutos:
        k = (_texto(a.get("severidade")) or "", _texto(a.get("codigo")) or "")
        contagem[k] = contagem.get(k, 0) + 1
    por_codigo = [
        {"severidade": sev, "codigo": cod, "n": n}
        for (sev, cod), n in sorted(contagem.items(), key=lambda kv: (SEVERIDADES.get(kv[0][0], 9), -kv[1], kv[0][1]))
    ]

    ordenados = sorted(achados_brutos, key=lambda a: SEVERIDADES.get(a.get("severidade"), 9))
    achados, p2 = [], 0
    for a in ordenados:
        if a.get("severidade") == "P2":
            if p2 >= MAX_P2:
                continue
            p2 += 1
        achados.append(
            {
                "id": a.get("id"),
                "severidade": _texto(a.get("severidade")),
                "codigo": _texto(a.get("codigo")),
                "dimensao": _texto(a.get("dimensao")),
                "arquivo": _texto(a.get("path")),
                "linha": _num(a.get("linha")),
                "detalhe": _texto(a.get("detalhe")),
            }
        )

    resumo = rel.get("resumo")
    if isinstance(resumo, dict):
        resumo = {k: _num(resumo.get(k)) or 0 for k in ("P0", "P1", "P2")}
    else:
        resumo = {k: sum(n for (sev, _), n in contagem.items() if sev == k) for k in ("P0", "P1", "P2")}

    puladas = rel.get("dimensoes_puladas")
    if isinstance(puladas, dict):
        puladas = [f"{k}: {v}" if v else str(k) for k, v in puladas.items()]
    else:
        puladas = [str(x) for x in _lista(puladas)]

    return {
        "estado": "ok",
        "relatorio": str(caminho),
        "gerado_em": _iso(rel.get("gerado_em")),
        "hoje": _texto(rel.get("hoje")),
        "politica_sha256": _texto(rel.get("politica_sha256")),
        "resumo": resumo,
        "dimensoes": [str(x) for x in _lista(rel.get("dimensoes"))],
        "dimensoes_puladas": puladas,
        "por_codigo": por_codigo,
        "achados": achados,
        "historico": [],
    }


def _ler_saude():
    raiz = raiz_saude()
    if not raiz.is_dir():
        return _saude_vazia("ausente"), _fonte("saude", "ausente", raiz, "pasta de saúde não encontrada")
    arquivos = sorted(raiz.glob("*/antes.json")) + sorted(raiz.glob("*/depois.json"))
    if not arquivos:
        s = _saude_vazia("ausente")
        s["historico"] = _historico_saude(raiz)
        return s, _fonte("saude", "ausente", raiz, "sem relatório antes.json ou depois.json")
    validos, ignorados = [], []
    for arq in arquivos:
        try:
            rel = json.loads(arq.read_text(encoding="utf-8"))
            if not isinstance(rel, dict) or rel.get("formato") != "elpis-saude-v1":
                raise ValueError("formato diferente de elpis-saude-v1")
            dt = _datetime(rel.get("gerado_em"))
            if dt is None:
                raise ValueError("gerado_em ausente ou inválido")
            validos.append((dt.timestamp(), arq.stat().st_mtime, arq, rel))
        except Exception as e:
            ignorados.append(f"{arq.parent.name}/{arq.name}: {e}")
    if not validos:
        s = _saude_vazia("erro")
        return s, _fonte("saude", "erro", raiz, "nenhum relatório legível: " + "; ".join(ignorados))
    _, _, arq, rel = max(validos, key=lambda v: (v[0], v[1]))
    s = _projetar_saude(rel, arq)
    s["historico"] = _historico_saude(raiz)
    detalhe = f"{len(ignorados)} relatório(s) ignorado(s)" if ignorados else None
    return s, _fonte("saude", "ok", raiz, detalhe)


# --- cartões --------------------------------------------------------------

_RE_TITULO = re.compile(r"^#\s*Decidir:\s*(.*?)\s*$", re.M)
_RE_CABECALHO = re.compile(r"^#+\s*(.+?)\s*$", re.M)
_RE_PRAZO = re.compile(r"^Prazo:\s*(\d{4}-\d{2}-\d{2})", re.M)
_RE_RESPOSTA = re.compile(r"^Resposta:[ \t]*(.*)\Z", re.M | re.S)
_RE_WF = re.compile(r"^Workflow:\s*(.+?);\s*passo:\s*([^\s;]+?)\.?\s*$", re.M)


def _ler_cartao(arq):
    with arq.open("rb") as f:
        texto = f.read(LIMITE_CARTAO).decode("utf-8", errors="replace")
    t = _RE_TITULO.search(texto)
    r = _RE_RESPOSTA.search(texto)
    if t is None and r is None:
        return None  # não é cartão de decisão
    titulo = t.group(1) if t else None
    if not titulo:
        c = _RE_CABECALHO.search(texto)
        titulo = c.group(1) if c else arq.stem
    p = _RE_PRAZO.search(texto)
    w = _RE_WF.search(texto)
    return {
        "arquivo": str(arq),
        "titulo": titulo,
        "prazo": p.group(1) if p else None,
        "resposta": _texto(r.group(1)) if r else None,
        "wf": {"id": Path(w.group(1).strip()).stem, "passo": w.group(2)} if w else None,
        "criado": _iso(arq.stat().st_mtime),
    }


def _ler_cartoes(projeto, global_, projetos):
    pastas = [projeto / "founder"]
    if global_:
        pastas += [Path(p) / "founder" for p in projetos]
    vistas, existentes = set(), []
    for p in pastas:
        chave = os.path.realpath(p)
        if chave in vistas:
            continue
        vistas.add(chave)
        if p.is_dir():
            existentes.append(p)
    if not existentes:
        return [], _fonte("cartoes", "ausente", pastas[0], "pasta founder/ não encontrada")
    cartoes, erros = [], []
    for pasta in existentes:
        for arq in sorted(pasta.glob("*.md")):
            try:
                c = _ler_cartao(arq)
            except Exception as e:
                erros.append(f"{arq.name}: {type(e).__name__}")
                continue
            if c:
                cartoes.append(c)
    cartoes.sort(key=lambda c: _ts(c["criado"]) or 0)
    caminho = pastas[0]
    if erros:
        return cartoes, _fonte("cartoes", "erro", caminho, "cartão ilegível: " + "; ".join(erros))
    return cartoes, _fonte("cartoes", "ok", caminho)


# --- tema e catálogo ------------------------------------------------------


def _ler_tema():
    padrao = {"ds": "orison", "acento": None, "origem": "padrao"}
    atual = raiz_estado() / "theme" / "atual"
    try:
        nome = atual.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return padrao, _fonte("tema", "ausente", atual, "tema do ambiente não registrado")
    except (OSError, UnicodeDecodeError) as e:
        return padrao, _fonte("tema", "erro", atual, _erro(e))
    if not nome:
        return padrao, _fonte("tema", "ausente", atual, "arquivo vazio")
    toml = raiz_dotfiles() / "theme" / "temas.toml"
    if tomllib is None:
        return padrao, _fonte("tema", "erro", toml, "tomllib indisponível (Python < 3.11)")
    try:
        tabelas = tomllib.loads(toml.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return padrao, _fonte("tema", "ausente", toml, "temas.toml não encontrado")
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return padrao, _fonte("tema", "erro", toml, _erro(e))
    t = tabelas.get(nome)
    if not isinstance(t, dict) or t.get("ds") not in DS_EXIBIDOS:
        return padrao, _fonte("tema", "erro", toml, f"tema '{nome}' sem ds conhecido em temas.toml")
    acento = t.get("acento") if t.get("ds") == "cursor" and t.get("acento") in ACENTOS else None
    return {"ds": t["ds"], "acento": acento, "origem": "ambiente"}, _fonte("tema", "ok", atual)


def _ler_catalogo():
    caminho = caminho_catalogo()
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [], _fonte("catalogo", "ausente", caminho, "catalog.json não encontrado")
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return [], _fonte("catalogo", "erro", caminho, _erro(e))
    sistemas = {s.get("id"): s for s in _lista(_dic(dados).get("systems")) if isinstance(s, dict)}
    ds = []
    for sid in DS_EXIBIDOS:
        s = sistemas.get(sid)
        if not s:
            continue
        ds.append(
            {
                "id": sid,
                "nome": _texto(s.get("name")) or sid,
                "versao": _texto(s.get("version")),
                "acentos": [str(a) for a in _lista(s.get("accents"))],
                "base_url": f"/ds/{sid}/",
            }
        )
    if not ds:
        return ds, _fonte("catalogo", "erro", caminho, "orison e cursor ausentes do catálogo")
    return ds, _fonte("catalogo", "ok", caminho)


# --- atenção --------------------------------------------------------------


def _item(quem, tipo, titulo, desde, ref_tipo, ref_id, evidencia):
    return {
        "quem": quem,
        "tipo": tipo,
        "titulo": titulo,
        "desde": _iso(desde),
        "ref": {"tipo": ref_tipo, "id": ref_id},
        "evidencia": evidencia,
    }


def _passo_foco(wf, estado_passo):
    for p in wf["passos"]:
        if p["estado"] == estado_passo:
            return p
    for p in wf["passos"]:
        if p["id"] == wf["atual"]:
            return p
    return None


def _atencao(workflows, handoffs, cartoes, pieces, arcs, itens_occ, fontes):
    relatorios = {h["id"]: h["relatorio"] for h in handoffs}
    despacho = raiz_estado() / "despacho"

    def relatorio(hid):
        if not hid:
            return None
        if relatorios.get(hid):
            return relatorios[hid]
        arq = despacho / hid / "relatorio.md"
        return str(arq) if arq.is_file() else None

    founder, chief, sistema = [], [], []

    wf_founder = set()
    for wf in workflows:
        if wf["estado"] == "aguardando-founder":
            p = _passo_foco(wf, "aguardando-founder")
            cartao = p["cartao"] if p else None
            if cartao:
                wf_founder.add(Path(cartao).name)
            quando = wf["atualizado"] or wf["inicio"]
            passo = f" no passo {wf['atual']}" if wf["atual"] else ""
            founder.append(_item("founder", "wf-founder", f"Decisão pendente{passo}: workflow {wf['id']}", quando, "wf", wf["id"], cartao))

    for c in cartoes:
        nome = Path(c["arquivo"]).name
        if c["resposta"] is None and nome not in wf_founder:  # o wf-founder já cobre este cartão
            founder.insert(0, _item("founder", "cartao", c["titulo"], c["criado"], "cartao", nome, c["arquivo"]))
    for p in pieces:
        if p["status"] == "founder":
            founder.append(_item("founder", "piece-founder", f"Piece {p['id']} aguarda decisão: {p['mudanca'] or p['problema'] or p['alvo']}", p["criado"], "piece", p["id"], p["evidencia"]))

    for wf in workflows:
        if wf["estado"] == "aguardando-revisao":
            p = _passo_foco(wf, "aguardando-revisao")
            quando = wf["atualizado"] or wf["inicio"]
            passo = f"passo {wf['atual']} do " if wf["atual"] else ""
            chief.append(_item("chief", "wf-revisao", f"Revisar {passo}workflow {wf['id']}", quando, "wf", wf["id"], relatorio(p["handoff"] if p else None)))
    chief.extend(i for i in itens_occ if i["quem"] == "chief")
    for c in cartoes:
        if c["resposta"] is not None:
            chief.append(_item("chief", "registrar", f"Registrar a decisão e apagar o cartão: {c['titulo']}", c["criado"], "cartao", Path(c["arquivo"]).name, c["arquivo"]))
    for a in arcs:
        if a["retro_pendente"]:
            chief.append(_item("chief", "retro", f"Retro pendente do arc {a['id']}", a["fim"] or a["inicio"], "arc", a["id"], None))

    for wf in workflows:
        if wf["estado"] in ("falhou", "limite"):
            verbo = "falhou" if wf["estado"] == "falhou" else "atingiu o limite"
            sistema.append(_item("sistema", "falha", f"Workflow {wf['id']} {verbo}: {wf['motivo'] or 'motivo não registrado'}", wf["atualizado"] or wf["fim"] or wf["inicio"], "wf", wf["id"], None))
    sistema.extend(i for i in itens_occ if i["quem"] == "sistema")
    for f in fontes:
        if f["estado"] == "erro":
            sistema.append(_item("sistema", "fonte", f"Fonte {f['id']} com erro: {f['detalhe'] or 'sem detalhe'}", None, "fonte", f["id"], None))

    todos = founder + chief + sistema
    todos.sort(key=lambda i: (GRUPOS[i["quem"]], _ts(i["desde"]) if i["desde"] else float("inf")))
    return todos


# --- coleta ---------------------------------------------------------------


def coletar(projeto, global_=False, intervalo=5):
    """Lê todas as fontes e devolve o estado `elpis-cc-v1`. Não escreve nada."""
    projeto = Path(os.path.abspath(os.path.expanduser(str(projeto))))
    estado_raiz = raiz_estado()
    fontes = []

    occ, fonte_occ = _ler_occ(projeto, global_)
    secoes = _secoes_vazias()
    if occ is not None:
        try:
            secoes = _projetar_occ(occ, projeto, estado_raiz)
        except Exception as e:
            fonte_occ = _fonte("occ", "erro", fonte_occ["caminho"], f"OCC com formato inesperado: {_erro(e)}")
    fontes.append(fonte_occ)

    def isolado(id_, caminho, fn, vazio):
        try:
            return fn()
        except Exception as e:
            return vazio, _fonte(id_, "erro", caminho, _erro(e))

    workflows, f = isolado("wf", raiz_wf(), lambda: _ler_wf(projeto, global_), [])
    fontes.append(f)
    saude, f = isolado("saude", raiz_saude(), _ler_saude, _saude_vazia("erro"))
    fontes.append(f)
    cartoes, f = isolado("cartoes", projeto / "founder", lambda: _ler_cartoes(projeto, global_, secoes["projetos"]), [])
    fontes.append(f)
    tema, f = isolado("tema", raiz_estado() / "theme" / "atual", _ler_tema, {"ds": "orison", "acento": None, "origem": "padrao"})
    fontes.append(f)
    design_systems, f = isolado("catalogo", caminho_catalogo(), _ler_catalogo, [])
    fontes.append(f)

    arcs = secoes["arcs"]["abertos"] + secoes["arcs"]["recentes"]
    try:
        atencao = _atencao(workflows, secoes["handoffs"], cartoes, secoes["pieces"], arcs, secoes["atencao"], fontes)
    except Exception as e:
        atencao = [_item("sistema", "fonte", f"Falha ao montar a atenção: {_erro(e)}", None, "fonte", "occ", None)]

    return {
        "formato": FORMATO,
        "versao_coletor": VERSAO,
        "gerado_em": _agora(),
        "intervalo_s": int(intervalo),
        "projeto": {
            "nome": projeto.name or str(projeto),
            "raiz": str(projeto),
            "escopo": "global" if global_ else "projeto",
            "git": secoes["git"],
        },
        "tema_padrao": tema,
        "design_systems": design_systems,
        "fontes": fontes,
        "atencao": atencao,
        "workflows": workflows,
        "handoffs": secoes["handoffs"],
        "arcs": secoes["arcs"],
        "pieces": secoes["pieces"],
        "saude": saude,
        "cotas": secoes["cotas"],
        "cartoes": cartoes,
    }


if __name__ == "__main__":  # inspeção manual: imprime o estado do projeto atual
    import sys

    alvo = sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Elpis"
    print(json.dumps(coletar(alvo), ensure_ascii=False, indent=2))
