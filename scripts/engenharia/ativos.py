"""Leitura comum dos ativos Orison, portada dos scripts do repositório anterior.

YAML é lido com safe_load. Toda raiz é explícita, permitindo fixtures sem
alterar o workspace. Moldes e READMEs não entram no inventário.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[2]
NAMESPACE = {"agente": "agente", "workflow": "wf"}
MARCA = "<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->"
MARCA_ANTIGA = "<!-- gerado por scripts/sincronizar-commands.py; edite o ativo de origem -->"
ID = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def command_gerado(conteudo: str) -> bool:
    # Reconhece a marca histórica para migrar os commands existentes com segurança.
    return MARCA in conteudo or MARCA_ANTIGA in conteudo


def ler_yaml(texto: str) -> dict:
    dados = yaml.safe_load(texto)
    if not isinstance(dados, dict):
        raise ValueError("YAML deve conter um mapa")
    return dados


def separar_frontmatter(texto: str) -> tuple[dict, str]:
    texto = re.sub(r"\A\s*<!--.*?-->\s*", "", texto, flags=re.S)
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)(.*)\Z", texto, re.S)
    if not match:
        raise ValueError("frontmatter ausente ou não delimitado por ---")
    return ler_yaml(match[1]), match[2]


def caminho_local(base: Path, valor: object) -> Path:
    """Resolve uma referência relativa sem permitir escape da base."""
    if not isinstance(valor, str) or not valor.strip() or Path(valor).is_absolute():
        raise ValueError("caminho relativo não vazio esperado")
    destino = (base / valor).resolve()
    if not destino.is_relative_to(base.resolve()):
        raise ValueError("caminho fora da base permitida")
    return destino


@dataclass
class Ativo:
    tipo: str
    nome: str
    caminho: Path
    raiz: Path
    meta: dict
    corpo: str = ""

    @property
    def relativo(self) -> str:
        return self.caminho.relative_to(self.raiz).as_posix()

    @property
    def command(self) -> Path:
        return self.raiz / ".claude/commands" / NAMESPACE[self.tipo] / f"{self.nome}.md"

    @property
    def topico(self) -> str | None:
        return None if self.tipo == "agente" else self.caminho.relative_to(self.raiz).parts[1]

    @property
    def subtopico(self) -> str | None:
        # A pasta é a fonte: {tasks,workflows}/{topico}/{subtopico}/{id}.
        partes = self.caminho.relative_to(self.raiz).parts
        return partes[2] if self.tipo != "agente" and len(partes) == 4 else None


@dataclass
class Inventario:
    raiz: Path
    agentes: list[Ativo] = field(default_factory=list)
    tasks: list[Ativo] = field(default_factory=list)
    workflows: list[Ativo] = field(default_factory=list)
    topicos: dict = field(default_factory=dict)
    kb: dict = field(default_factory=dict)
    integracoes: dict = field(default_factory=dict)
    contratos: dict = field(default_factory=dict)
    erros: list[str] = field(default_factory=list)

    @property
    def ativos(self) -> list[Ativo]:
        return self.agentes + self.tasks + self.workflows

    @property
    def commands(self) -> list[Ativo]:
        # Tasks são referenciadas por path pelos agentes e workflows.
        return self.agentes + self.workflows

    def ler(self, caminho: Path) -> str:
        # Também evita que um symlink faça o leitor sair da raiz escolhida.
        caminho_local(self.raiz, caminho.relative_to(self.raiz).as_posix())
        return caminho.read_text(encoding="utf-8")

    def registro(self, relativo: str) -> dict:
        try:
            return ler_yaml(self.ler(self.raiz / relativo))
        except (OSError, UnicodeError, ValueError, yaml.YAMLError) as exc:
            self.erros.append(f"{relativo}: leitura inválida ({exc})")
            return {}


def reservado(nome: str) -> bool:
    return nome.startswith(("_", ".")) or nome == "README.md"


def entrada_valida(info: object) -> bool:
    return (isinstance(info, dict)
            and all(isinstance(info.get(c), str) and info[c].strip() for c in ("nome", "escopo"))
            and isinstance(info.get("fontes"), list)
            and all(isinstance(f, str) and f.strip() for f in info["fontes"]))


def carregar_topicos(inv: Inventario) -> None:
    origem = "artefatos/topicos.yaml"
    dados = inv.registro(origem)
    topicos = dados.get("topicos")
    if not isinstance(topicos, dict):
        inv.erros.append(f"{origem}: topicos deve ser mapa")
        return
    donos = {}
    for ident, info in topicos.items():
        if not isinstance(ident, str) or not re.fullmatch(ID, ident):
            inv.erros.append(f"{origem}: id de tópico inválido '{ident}'")
            continue
        if not entrada_valida(info):
            inv.erros.append(f"{origem}: tópico '{ident}' exige nome, escopo e fontes válidos")
            continue
        subtopicos = info.get("subtopicos", {})
        if not isinstance(subtopicos, dict):
            inv.erros.append(f"{origem}: tópico '{ident}': subtopicos deve ser mapa")
            continue
        validos = {}
        for sub, dados_sub in subtopicos.items():
            if not isinstance(sub, str) or not re.fullmatch(ID, sub) or sub == "define":
                # `define` é a pasta dos DEFINEs de workflow.
                inv.erros.append(f"{origem}: tópico '{ident}': id de subtópico inválido '{sub}'")
            elif not entrada_valida(dados_sub):
                inv.erros.append(f"{origem}: subtópico '{sub}' exige nome, escopo e fontes válidos")
            elif sub in donos:
                # O subtópico dá nome ao domínio de KB, cuja chave é global.
                inv.erros.append(f"{origem}: subtópico '{sub}' repetido em '{donos[sub]}' e '{ident}'")
            else:
                donos[sub] = ident
                validos[sub] = dados_sub
        inv.topicos[ident] = {**info, "subtopicos": validos}


def caminhos_ativos(inv: Inventario, tipo: str, pasta: str, extensao: str) -> list[Path]:
    base = inv.raiz / pasta
    if tipo == "agente":
        return sorted(p for p in base.glob(f"*.{extensao}") if not reservado(p.name))
    caminhos = []
    for atual, pastas, arquivos in os.walk(base):
        # Não percorre moldes, runtime nem outras pastas reservadas.
        pastas[:] = sorted(p for p in pastas if not reservado(p)
                           and not (tipo == "workflow" and Path(atual) == base and p == "template"))
        for nome in sorted(arquivos):
            if reservado(nome) or not nome.endswith(f".{extensao}"):
                continue
            p = Path(atual) / nome
            partes = p.relative_to(base).parts
            origem = p.relative_to(inv.raiz).as_posix()
            layout = f"{pasta}/{{topico}}/[{{subtopico}}/]{{id}}.{extensao}"
            if len(partes) == 1:
                inv.erros.append(f"{origem}: ativo na raiz; use {layout}")
            elif partes[0] not in inv.topicos:
                inv.erros.append(f"{origem}: tópico '{partes[0]}' não registrado")
            elif tipo == "workflow" and "define" in partes[1:-1]:
                inv.erros.append(f"{origem}: .yaml dentro de define/ não é permitido")
            elif len(partes) > 3:
                inv.erros.append(f"{origem}: nível profundo; use {layout}")
            elif len(partes) == 3 and partes[1] not in inv.topicos[partes[0]]["subtopicos"]:
                inv.erros.append(f"{origem}: subtópico '{partes[1]}' não registrado em '{partes[0]}'")
            else:
                caminhos.append(p)
    return sorted(caminhos)


def carregar(raiz: Path = RAIZ) -> Inventario:
    inv = Inventario(Path(raiz).resolve())
    carregar_topicos(inv)
    for tipo, pasta, extensao in (
        ("agente", ".claude/agents", "md"),
        ("task", "tasks", "md"),
        ("workflow", "workflows", "yaml"),
    ):
        destino = {"agente": inv.agentes, "task": inv.tasks, "workflow": inv.workflows}[tipo]
        por_id = {}
        for p in caminhos_ativos(inv, tipo, pasta, extensao):
            if p.stem in por_id:
                inv.erros.append(f"{p.relative_to(inv.raiz)}: id de {tipo} duplicado '{p.stem}' "
                                 f"(também em {por_id[p.stem]})")
            else:
                por_id[p.stem] = p.relative_to(inv.raiz).as_posix()
            try:
                texto = inv.ler(p)
                meta, corpo = (ler_yaml(texto), texto) if tipo == "workflow" else separar_frontmatter(texto)
                destino.append(Ativo(tipo, p.stem, p, inv.raiz, meta, corpo))
            except (OSError, UnicodeError, ValueError, yaml.YAMLError) as exc:
                inv.erros.append(f"{p.relative_to(inv.raiz)}: leitura inválida ({exc})")
    inv.kb = inv.registro("kb/_index.yaml")
    inv.integracoes = inv.registro("artefatos/contracts/INTEGRATION_CONTRACTS.yaml")
    inv.contratos = inv.registro("artefatos/contracts/WORKFLOW_CONTRACTS.yaml")
    return inv


def commands_existentes(raiz: Path) -> list[Path]:
    # Inclui o namespace legado para detectar e podar commands antigos de task.
    return sorted(p for ns in (*NAMESPACE.values(), "task")
                  for p in (raiz / ".claude/commands" / ns).glob("*.md"))


def primeira_frase(texto: str, limite: int = 160) -> str:
    texto = re.sub(r"\s+", " ", texto).strip()
    match = re.match(r"^(.+?[.!?])(\s|$)", texto)
    frase = match[1] if match else texto
    if len(frase) > limite:
        frase = frase[: limite - 1].rsplit(" ", 1)[0] + "…"
    return frase


def resumo_task(ativo: Ativo) -> str:
    match = re.search(r"^# .+?\n\n(.+?)(\n\n|\Z)", ativo.corpo, re.S | re.M)
    return primeira_frase(match[1]) if match else ativo.nome
