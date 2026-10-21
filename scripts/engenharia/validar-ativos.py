#!/usr/bin/env python3
"""Valida contratos e referências dos ativos Orison; --listar mostra inventário."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from ativos import ID, NAMESPACE, RAIZ, Inventario, carregar, caminho_local, command_gerado, commands_existentes


def texto(valor: object) -> bool:
    return isinstance(valor, str) and bool(valor.strip())


class Validador:
    def __init__(self, inv: Inventario):
        self.inv = inv
        self.erros = list(inv.erros)
        self.avisos: list[str] = []

    def erro(self, origem: str, mensagem: str) -> None:
        self.erros.append(f"{origem}: {mensagem}")

    def mapa(self, valor: object, origem: str, campo: str) -> dict:
        if not isinstance(valor, dict):
            self.erro(origem, f"{campo} deve ser mapa")
            return {}
        return valor

    def lista(self, valor: object, origem: str, campo: str) -> list:
        if not isinstance(valor, list):
            self.erro(origem, f"{campo} deve ser lista")
            return []
        return valor

    def strings(self, valor: object, origem: str, campo: str) -> list[str]:
        itens = self.lista(valor, origem, campo)
        if any(not texto(i) for i in itens):
            self.erro(origem, f"{campo} deve conter somente strings não vazias")
        return [i for i in itens if texto(i)]

    def caminho(self, valor: object, origem: str, campo: str, base: Path | None = None, pasta: bool = False) -> Path | None:
        try:
            p = caminho_local(base or self.inv.raiz, valor)
            if not (p.is_dir() if pasta else p.is_file()):
                raise ValueError("destino inexistente ou de tipo incorreto")
            return p
        except (OSError, ValueError) as exc:
            self.erro(origem, f"{campo} '{valor}' inválido ({exc})")
            return None

    def referencia(self, valor: object, origem: str, campo: str, tipo: str) -> None:
        pasta, ext = {"task": ("tasks", "md"), "workflow": ("workflows", "yaml")}[tipo]
        match = re.fullmatch(rf"{pasta}/({ID})/{ID}\.{ext}", valor) if texto(valor) else None
        if not match:
            self.erro(origem, f"{campo} deve usar {pasta}/{{topico}}/{{id}}.{ext}")
            return
        if match[1] not in self.inv.topicos:
            self.erro(origem, f"{campo}: tópico '{match[1]}' não registrado")
            return
        self.caminho(valor, origem, campo)

    def versao(self, meta: dict, origem: str) -> None:
        valor = meta.get("version")
        if isinstance(valor, bool) or not isinstance(valor, (str, int, float)) or not str(valor).strip():
            self.erro(origem, "version ausente ou inválida")

    def ler(self, caminho: Path) -> str:
        try:
            return self.inv.ler(caminho)
        except (OSError, UnicodeError, ValueError) as exc:
            self.erro(str(caminho.relative_to(self.inv.raiz)), f"leitura inválida ({exc})")
            return ""

    def kb(self) -> set[str]:
        origem = "kb/_index.yaml"
        dados = self.inv.kb
        for p in sorted((self.inv.raiz / "kb").glob("*")):
            if p.is_dir() and p.name != "_template" and p.name not in self.inv.topicos:
                self.erro(p.relative_to(self.inv.raiz).as_posix(), "pasta não é tópico registrado nem _template")
        domains = self.mapa(dados.get("domains"), origem, "domains")
        pendentes = self.strings(dados.get("pending_domains"), origem, "pending_domains")
        limites = self.mapa(dados.get("limits"), origem, "limits")
        for chave in ("quick_reference", "concept", "pattern"):
            limite = limites.get(chave)
            if type(limite) is not int or limite < 1:
                self.erro(origem, f"limits.{chave} deve ser inteiro positivo")
        for dominio, bruto in domains.items():
            if not texto(dominio):
                self.erro(origem, "id de domínio inválido")
                continue
            info = self.mapa(bruto, origem, dominio)
            path = info.get("path")
            match = re.fullmatch(rf"({ID})/({ID})/?", path) if texto(path) else None
            base = None
            if not match:
                self.erro(origem, f"{dominio}.path deve usar {{topico}}/{{dominio}}/ relativo a kb/")
            elif match[1] not in self.inv.topicos:
                self.erro(origem, f"{dominio}.path: tópico '{match[1]}' não registrado")
            elif match[2] not in self.inv.topicos[match[1]]["subtopicos"]:
                # O domínio de KB é o subtópico: kb/{topico}/{subtopico}/.
                self.erro(origem, f"{dominio}.path: '{match[2]}' não é subtópico registrado de '{match[1]}'")
            elif match[2] != dominio:
                self.erro(origem, f"{dominio}: o id do domínio deve ser o subtópico '{match[2]}'")
            else:
                base = self.caminho(path, origem, f"{dominio}.path", self.inv.raiz / "kb", pasta=True)
            entrada = self.mapa(info.get("entry_points"), origem, f"{dominio}.entry_points")
            arquivos = [("index", entrada.get("index")), ("quick_reference", entrada.get("quick_reference"))]
            for secao, tipo in (("concepts", "concept"), ("patterns", "pattern"), ("references", "reference")):
                for i, bruto_item in enumerate(self.lista(info.get(secao, []), origem, f"{dominio}.{secao}")):
                    item = self.mapa(bruto_item, origem, f"{dominio}.{secao}[{i}]")
                    arquivos.append((tipo, item.get("path")))
            if base is None:
                continue
            for tipo, relativo in arquivos:
                p = self.caminho(relativo, origem, f"{dominio}.{tipo}", base)
                if p is None:
                    continue
                corpo = self.ler(p)
                limite = limites.get(tipo) if tipo in ("quick_reference", "concept", "pattern") else None
                linhas = len(corpo.splitlines())
                if type(limite) is int and linhas > limite:
                    self.erro(str(p.relative_to(self.inv.raiz)), f"{linhas} linhas, limite {limite}")
                if tipo in ("quick_reference", "concept", "pattern"):
                    cabecalho = re.split(r"^##\s", corpo, maxsplit=1, flags=re.M)[0]
                    if not re.search(r"^\s*(?:>\s*)?\*\*Fonte\*\*:\s*\S", cabecalho, re.M):
                        self.erro(str(p.relative_to(self.inv.raiz)), "cabeçalho sem **Fonte**:")
        return {d for d in domains if texto(d)} | set(pendentes)

    def scripts(self) -> None:
        base = self.inv.raiz / "scripts"
        for p in sorted(base.glob("*")):
            origem = p.relative_to(self.inv.raiz).as_posix()
            if p.is_file() and p.suffix in (".py", ".sh"):
                self.erro(origem, "script na raiz; use scripts/{topico}/")
            elif p.is_dir() and not p.name.startswith(("_", ".")) and p.name not in self.inv.topicos:
                self.erro(origem, "pasta de scripts não é tópico registrado nem reservada")

    def integracoes(self) -> dict[str, str]:
        origem = "artefatos/contracts/INTEGRATION_CONTRACTS.yaml"
        registro = {}
        for i, bruto in enumerate(self.lista(self.inv.integracoes.get("integrations"), origem, "integrations")):
            item = self.mapa(bruto, origem, f"integrations[{i}]")
            ident, prefixo = item.get("id"), item.get("tool_prefix")
            if not texto(ident) or not texto(prefixo):
                self.erro(origem, f"integrations[{i}] exige id e tool_prefix não vazios")
                continue
            if ident in registro:
                self.erro(origem, f"id de integração duplicado '{ident}'")
            registro[ident] = prefixo
        return registro

    def contratos(self) -> set[str]:
        origem = "artefatos/contracts/WORKFLOW_CONTRACTS.yaml"
        handoffs = self.mapa(self.inv.contratos.get("handoffs"), origem, "handoffs")
        ids = set()
        for i, bruto in enumerate(self.lista(handoffs.get("contracts"), origem, "handoffs.contracts")):
            item = self.mapa(bruto, origem, f"handoffs.contracts[{i}]")
            if not texto(item.get("id")):
                self.erro(origem, f"handoffs.contracts[{i}] sem id")
            else:
                ids.add(item["id"])
        return ids

    def subtopico(self, ativo) -> None:
        # Opcional enquanto a fronteira não está estável; ausente vira aviso
        # só no tópico que já registrou subtópicos.
        subtopicos = self.inv.topicos[ativo.topico]["subtopicos"]
        if "subtopico" not in ativo.meta:
            if subtopicos:
                self.avisos.append(f"{ativo.relativo}: sem subtópico em '{ativo.topico}'")
            return
        valor = ativo.meta["subtopico"]
        if not texto(valor):
            self.erro(ativo.relativo, "subtopico deve ser string não vazia")
        elif valor not in subtopicos:
            outro = next((t for t, info in self.inv.topicos.items() if valor in info["subtopicos"]), None)
            detalhe = f"pertence a '{outro}'" if outro else "não registrado"
            self.erro(ativo.relativo, f"subtópico '{valor}' {detalhe}, não a '{ativo.topico}'")

    def executar(self) -> tuple[list[str], list[str]]:
        self.scripts()
        dominios = self.kb()
        integracoes = self.integracoes()
        contratos = self.contratos()
        agentes = {a.nome for a in self.inv.agentes}
        workflows = {w.nome for w in self.inv.workflows}

        def agente(valor: object, origem: str, campo: str) -> None:
            if not texto(valor) or valor not in agentes:
                self.erro(origem, f"{campo} '{valor}' não existe em .claude/agents/")

        def dono_lista(nome: object, ativo, campo: str) -> None:
            # O dono (primeiro de `agents`, ou o condutor) declara o ativo nas próprias dependências.
            dono = next((a for a in self.inv.agentes if a.nome == nome), None)
            deps = dono.meta.get("dependencies") if dono else None
            refs = deps.get(campo) if isinstance(deps, dict) else None
            if dono and ativo.relativo not in (refs if isinstance(refs, list) else []):
                self.erro(ativo.relativo, f"dono '{nome}' não lista o ativo em dependencies.{campo}")

        for a in self.inv.agentes + self.inv.tasks:
            m, origem = a.meta, a.relativo
            ident = "name" if a.tipo == "agente" else "id"
            if m.get(ident) != a.nome:
                self.erro(origem, f"{ident} '{m.get(ident)}' difere do arquivo")
            self.versao(m, origem)
            for dominio in self.strings(m.get("kb_domains"), origem, "kb_domains"):
                if dominio not in dominios:
                    self.erro(origem, f"kb_domains '{dominio}' não registrado nem pendente")
            if a.tipo == "agente":
                if not texto(m.get("description")):
                    self.erro(origem, "description ausente ou vazia")
                deps = self.mapa(m.get("dependencies", {}), origem, "dependencies")
                for campo, tipo in (("tasks", "task"), ("workflows", "workflow")):
                    for ref in self.strings(deps.get(campo, []), origem, f"dependencies.{campo}"):
                        self.referencia(ref, origem, f"dependencies.{campo}", tipo)
                continue
            self.subtopico(a)
            nomes = self.strings(m.get("agents"), origem, "agents")
            if not nomes:
                self.erro(origem, "agents exige pelo menos um agente existente")
            for nome in nomes:
                agente(nome, origem, "agents")
            if nomes:
                dono_lista(nomes[0], a, "tasks")
            for ref in self.strings(m.get("requires_tasks"), origem, "requires_tasks"):
                self.referencia(ref, origem, "requires_tasks", "task")
            if m.get("effect") not in ("read", "write"):
                self.erro(origem, "effect deve ser read ou write")
            declaradas = self.strings(m.get("integrations"), origem, "integrations")
            for ident in declaradas:
                if ident not in integracoes:
                    self.erro(origem, f"integração '{ident}' não registrada")
            tools = set(re.findall(r"(?<!`)`([^`\n]+)`(?!`)", a.corpo))
            for tool in sorted(tools):
                encontradas = [ident for ident, prefixo in integracoes.items() if tool.startswith(prefixo)]
                for ident in encontradas:
                    if ident not in declaradas:
                        self.avisos.append(f"{origem}: tool `{tool}` sem declarar integração '{ident}'")
                if re.match(r"mcp__[^\s`]+?__", tool) and not encontradas:
                    self.avisos.append(f"{origem}: tool `{tool}` sem integração registrada com esse prefixo")
            secoes = ["Execução", "Critérios de aceite", "Saída"]
            if m.get("effect") == "write":
                secoes.append("Pré-condições")
            for secao in secoes:
                if not re.search(rf"^## {re.escape(secao)}\s*$", a.corpo, re.M):
                    self.erro(origem, f"falta a seção '## {secao}'")

        for w in self.inv.workflows:
            m, origem = w.meta, w.relativo
            if m.get("id") != w.nome:
                self.erro(origem, f"id '{m.get('id')}' difere do arquivo")
            self.subtopico(w)
            agente(m.get("conductor"), origem, "conductor")
            dono_lista(m.get("conductor"), w, "workflows")
            esperado = f"workflows/{w.caminho.parent.name}/define/{w.nome}.md"
            define = None
            if m.get("define_ref") != esperado:
                self.erro(origem, f"define_ref deve ser '{esperado}' (mesmo tópico e id do workflow)")
            else:
                define = self.caminho(m.get("define_ref"), origem, "define_ref")
            if define:
                # Suporta **12**/15, **12/15** e tabela com rótulo em negrito.
                score = re.search(r"Clarity Score(?:\*\*)?\s*\|\s*(?:\*\*)?(\d+)(?:\*\*)?\s*/\s*15\b", self.ler(define))
                if not score:
                    self.erro(origem, "Clarity Score não encontrado no DEFINE")
                elif int(score[1]) < 12:
                    self.erro(origem, f"Clarity Score {score[1]}/15 abaixo de 12")
            steps = self.lista(m.get("steps"), origem, "steps")
            ids = set()
            for i, bruto in enumerate(steps):
                step = self.mapa(bruto, origem, f"steps[{i}]")
                ident = step.get("id")
                if not texto(ident):
                    self.erro(origem, f"steps[{i}] sem id")
                elif ident in ids:
                    self.erro(origem, f"step id duplicado '{ident}'")
                else:
                    ids.add(ident)
            for i, step in enumerate(steps):
                if not isinstance(step, dict):
                    continue
                campo = f"steps[{i}]"
                agente(step.get("agent"), origem, f"{campo}.agent")
                if "task" in step:
                    self.referencia(step["task"], origem, f"{campo}.task", "task")
                elif step.get("inline") is not True or not texto(step.get("does")):
                    self.erro(origem, f"{campo} exige task ou inline: true com does")
                if not step.get("gate") or (isinstance(step["gate"], str) and not step["gate"].strip()):
                    self.erro(origem, f"{campo}.gate ausente ou vazio")
                on_fail = step.get("on_fail")
                if not texto(on_fail):
                    self.erro(origem, f"{campo}.on_fail ausente ou inválido")
                elif on_fail not in ("retry", "escalate", "halt") and not (on_fail.startswith("return_to:") and on_fail.removeprefix("return_to:") in ids):
                    self.erro(origem, f"{campo}.on_fail '{on_fail}' inválido ou step de retorno inexistente")
            for i, bruto in enumerate(self.lista(m.get("handoffs", []), origem, "handoffs")):
                item = self.mapa(bruto, origem, f"handoffs[{i}]")
                destino, contrato = item.get("to"), item.get("contract")
                if not texto(destino) or destino not in workflows:
                    self.erro(origem, f"handoff para workflow inexistente '{destino}'")
                if not texto(contrato) or contrato not in contratos:
                    self.erro(origem, f"contrato '{contrato}' ausente em handoffs.contracts")
            resume = self.mapa(m.get("resume"), origem, "resume")
            estado = resume.get("state_file")
            try:
                p = caminho_local(self.inv.raiz, estado)
                base = (self.inv.raiz / "workflows/.estado").resolve()
                if not p.is_relative_to(base) or p == base:
                    raise ValueError("fora de workflows/.estado/")
            except (OSError, ValueError) as exc:
                self.erro(origem, f"resume.state_file inválido ({exc})")

        esperados = {a.command for a in self.inv.commands}
        for a in self.inv.commands:
            self.caminho(a.command.relative_to(self.inv.raiz).as_posix(), a.relativo, "command")
        for cmd in commands_existentes(self.inv.raiz):
            if command_gerado(self.ler(cmd)) and cmd not in esperados:
                self.erro(str(cmd.relative_to(self.inv.raiz)), "command gerado órfão")
        return self.erros, self.avisos


def validar(raiz: Path = RAIZ) -> tuple[list[str], list[str]]:
    return Validador(carregar(raiz)).executar()


def listar(inv: Inventario) -> None:
    for titulo, ativos in (("Agentes", inv.agentes), ("Workflows", inv.workflows), ("Tasks", inv.tasks)):
        print(f"\n{titulo} ({len(ativos)})")
        for a in ativos:
            command = f"/{NAMESPACE[a.tipo]}:{a.nome}"
            integracoes = a.meta.get("integrations", [])
            marcas = "".join(f" [integração:{i}]" for i in integracoes if texto(i)) if isinstance(integracoes, list) else ""
            sub = a.meta.get("subtopico")
            marcas = (f" [subtópico:{sub}]" if texto(sub) else "") + marcas
            print(f"  {a.relativo} → {command}{marcas}")
    dominios = inv.kb.get("domains", {})
    print(f"\nKBs ({len(dominios) if isinstance(dominios, dict) else 0})")
    if isinstance(dominios, dict):
        for dominio in dominios:
            print(f"  {dominio}")
    print(f"Domínios pendentes: {inv.kb.get('pending_domains', [])}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    parser.add_argument("--listar", action="store_true")
    args = parser.parse_args()
    inv = carregar(args.raiz)
    if args.listar:
        listar(inv)
    erros, avisos = Validador(inv).executar()
    for aviso in avisos:
        print(f"aviso: {aviso}")
    for erro in erros:
        print(f"erro: {erro}")
    print(f"\n{len(erros)} erro(s), {len(avisos)} aviso(s)")
    return int(bool(erros))


if __name__ == "__main__":
    raise SystemExit(main())
