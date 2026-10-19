#!/usr/bin/env python3
"""Regressões da camada de criação, com fixtures inteiramente temporárias."""

from __future__ import annotations

import contextlib
import argparse
import importlib.util
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1]
CONVERSOR = SCRIPTS.parent / ".codex/tools/convert-claude-agents.cjs"
sys.path.insert(0, str(SCRIPTS))
from ativos import MARCA, carregar, separar_frontmatter  # noqa: E402


def importar(nome: str):
    spec = importlib.util.spec_from_file_location(nome, SCRIPTS / f"{nome}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


validador = importar("validar-ativos")
gerador = importar("sincronizar-commands")


class AtivosTeste(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="elpis-ativos-teste-")
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        self.yaml("kb/_index.yaml", {
            "limits": {"quick_reference": 100, "concept": 150, "pattern": 200},
            "domains": {}, "pending_domains": [],
        })
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml", {"integrations": []})
        self.yaml("artefatos/contracts/WORKFLOW_CONTRACTS.yaml", {"handoffs": {"contracts": []}})

    def escrever(self, relativo, conteudo):
        p = self.raiz / relativo
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(conteudo, encoding="utf-8")
        return p

    def yaml(self, relativo, dados):
        return self.escrever(relativo, yaml.safe_dump(dados, allow_unicode=True, sort_keys=False))

    def ler_yaml(self, relativo):
        return yaml.safe_load((self.raiz / relativo).read_text(encoding="utf-8"))

    def fm(self, relativo, meta, corpo, comentario=False):
        prefixo = "<!-- molde de teste -->\n\n" if comentario else ""
        return self.escrever(relativo, prefixo + "---\n" + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False) + "---\n\n" + corpo)

    def agente(self, nome="autor", **delta):
        meta = {"name": nome, "description": "Atua no teste.", "version": "v1", "kb_domains": []}
        meta.update(delta)
        self.fm(f".claude/agents/{nome}.md", meta, f"# {nome}\n", comentario=True)

    def task(self, nome="ler-ativo", corpo=None, **delta):
        meta = {"id": nome, "version": "v1", "agents": ["autor"], "requires_tasks": [], "kb_domains": [], "effect": "read", "integrations": [], "command": True}
        meta.update(delta)
        corpo = corpo if corpo is not None else "# Ler ativo\n\nLê um ativo.\n\n## Execução\n\nLeia.\n\n## Critérios de aceite\n\nLeu.\n\n## Saída\n\nRelatório.\n"
        self.fm(f"tasks/{nome}.md", meta, corpo)

    def workflow(self, nome="revisar", **delta):
        dados = {"id": nome, "conductor": "autor", "define_ref": f"workflows/define/{nome}.md", "steps": [{"id": "ler", "agent": "autor", "task": "tasks/ler-ativo.md", "gate": "Leitura concluída", "on_fail": "halt"}], "handoffs": [], "resume": {"state_file": f"workflows/.estado/{nome}.json"}}
        dados.update(delta)
        self.yaml(f"workflows/{nome}.yaml", dados)
        self.escrever(f"workflows/define/{nome}.md", "# DEFINE\n\n| Clarity Score | **12/15** |\n")

    def kb(self):
        indice = self.ler_yaml("kb/_index.yaml")
        indice["domains"] = {"teste": {"path": "teste/", "entry_points": {"index": "index.md", "quick_reference": "quick-reference.md"}, "concepts": [{"path": "concepts/um.md"}], "patterns": [{"path": "patterns/um.md"}], "references": [{"path": "references/um.md"}]}}
        self.yaml("kb/_index.yaml", indice)
        for rel in ("index.md", "quick-reference.md", "concepts/um.md", "patterns/um.md", "references/um.md"):
            self.escrever(f"kb/teste/{rel}", "# Teste\n\n**Fonte**: fixture fictícia\n\n## Conteúdo\n\nTeste.\n")

    def gerar(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return gerador.sincronizar(self.raiz, **kwargs)

    def validar(self):
        return validador.validar(self.raiz)

    def valido(self):
        self.agente(dependencies={"tasks": ["tasks/ler-ativo.md"], "workflows": ["workflows/revisar.yaml"]}, kb_domains=["teste"])
        self.task(kb_domains=["teste"])
        self.workflow()
        self.kb()
        self.assertEqual(self.gerar(), 0)

    def erro(self, trecho):
        erros, _ = self.validar()
        self.assertTrue(any(trecho in e for e in erros), (trecho, erros))

    def mudar_task(self, campo, valor=None, remover=False):
        p = self.raiz / "tasks/ler-ativo.md"
        meta, corpo = separar_frontmatter(p.read_text(encoding="utf-8"))
        if remover:
            meta.pop(campo)
        else:
            meta[campo] = valor
        self.fm("tasks/ler-ativo.md", meta, corpo)

    def mudar_step(self, campo, valor=None, remover=False):
        dados = self.ler_yaml("workflows/revisar.yaml")
        if remover:
            dados["steps"][0].pop(campo)
        else:
            dados["steps"][0][campo] = valor
        self.yaml("workflows/revisar.yaml", dados)

    def test_conjunto_valido(self):
        self.valido()
        self.assertEqual(self.validar(), ([], []))
        self.assertEqual(self.gerar(verificar=True), 0)

    def test_capacidade_so_kb(self):
        self.kb()
        self.assertEqual(self.validar(), ([], []))

    def test_papel_novo_com_referencias_mutuas(self):
        self.agente(dependencies={"tasks": ["tasks/ler-ativo.md", "tasks/criar-ativo.md"]})
        self.task(requires_tasks=["tasks/criar-ativo.md"])
        self.task("criar-ativo", requires_tasks=["tasks/ler-ativo.md"])
        self.gerar()
        self.assertEqual(self.validar(), ([], []))

    def test_dono_lista_task_e_workflow(self):
        self.valido()
        self.agente(dependencies={"tasks": [], "workflows": ["workflows/revisar.yaml"]}, kb_domains=["teste"])
        self.erro("dono 'autor' não lista o ativo em dependencies.tasks")
        self.agente(dependencies={"tasks": ["tasks/ler-ativo.md"]}, kb_domains=["teste"])
        self.erro("dono 'autor' não lista o ativo em dependencies.workflows")

    def test_coautor_nao_precisa_listar(self):
        self.valido()
        self.agente("revisor", dependencies={})
        self.gerar()
        self.mudar_task("agents", ["autor", "revisor"])
        self.assertEqual(self.validar(), ([], []))

    def test_referencia_quebrada(self):
        self.valido()
        self.mudar_task("requires_tasks", ["tasks/inexistente.md"])
        self.erro("requires_tasks")

    def test_step_sem_gate(self):
        self.valido()
        self.mudar_step("gate", remover=True)
        self.erro("gate ausente")

    def test_step_sem_on_fail(self):
        self.valido()
        self.mudar_step("on_fail", remover=True)
        self.erro("on_fail ausente")

    def test_task_sem_agents(self):
        self.valido()
        self.mudar_task("agents", remover=True)
        self.erro("agents exige")

    def test_effect_invalido(self):
        self.valido()
        self.mudar_task("effect", "delete")
        self.erro("effect deve ser")

    def test_domains_vazio_com_pendente(self):
        indice = self.ler_yaml("kb/_index.yaml")
        indice["pending_domains"] = ["futuro"]
        self.yaml("kb/_index.yaml", indice)
        self.agente(kb_domains=["futuro"], dependencies={"tasks": ["tasks/ler-ativo.md"]})
        self.task(kb_domains=["futuro"])
        self.gerar()
        self.assertEqual(self.validar(), ([], []))

    def test_clarity_11(self):
        self.valido()
        self.escrever("workflows/define/revisar.md", "| Clarity Score | **11**/15 |\n")
        self.erro("11/15 abaixo")

    def test_clarity_formatos(self):
        self.valido()
        for score in ("12/15", "**12**/15", "**12/15**", "15/15"):
            with self.subTest(score=score):
                self.escrever("workflows/define/revisar.md", f"| **Clarity Score** | {score} |\n")
                self.assertEqual(self.validar(), ([], []))

    def test_kb_limites_do_registro(self):
        self.kb()
        indice = self.ler_yaml("kb/_index.yaml")
        indice["limits"]["quick_reference"] = 7
        self.yaml("kb/_index.yaml", indice)
        self.escrever("kb/teste/quick-reference.md", "**Fonte**: fixture\n" + "linha\n" * 7)
        self.erro("8 linhas, limite 7")

    def test_kb_cada_limite_e_arquivos_sem_limite(self):
        self.kb()
        for tipo, rel, limite in (("quick_reference", "quick-reference.md", 100), ("concept", "concepts/um.md", 150), ("pattern", "patterns/um.md", 200)):
            with self.subTest(tipo=tipo):
                self.escrever(f"kb/teste/{rel}", "**Fonte**: fixture\n" + "linha\n" * limite)
                self.erro(f"{limite + 1} linhas, limite {limite}")
                self.escrever(f"kb/teste/{rel}", "**Fonte**: fixture\n")
        for rel in ("index.md", "references/um.md"):
            self.escrever(f"kb/teste/{rel}", "linha\n" * 300)
        self.assertEqual(self.validar(), ([], []))

    def test_kb_fonte_e_referencia_quebradas(self):
        self.kb()
        self.escrever("kb/teste/concepts/um.md", "# Sem fonte\n")
        self.erro("cabeçalho sem **Fonte**:")
        indice = self.ler_yaml("kb/_index.yaml")
        indice["domains"]["teste"]["references"] = [{"path": "references/ausente.md"}]
        self.yaml("kb/_index.yaml", indice)
        self.erro("ausente.md")

    def test_kb_fonte_em_blockquote_dos_moldes(self):
        self.kb()
        self.escrever("kb/teste/quick-reference.md", "# Referência\n\n> **Fonte**: fixture\n\n## Conteúdo\n")
        self.assertEqual(self.validar(), ([], []))

    def test_integracao_nao_registrada(self):
        self.valido()
        self.mudar_task("integrations", ["inexistente"])
        self.erro("integração 'inexistente' não registrada")

    def test_tools_avisos_e_inventario(self):
        self.valido()
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml", {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__"}]})
        p = self.raiz / "tasks/ler-ativo.md"
        p.write_text(p.read_text(encoding="utf-8") + "\nUse `mcp__servico__ler` e `mcp__outro__ler`.\n", encoding="utf-8")
        erros, avisos = self.validar()
        self.assertEqual(erros, [])
        self.assertEqual(len(avisos), 2)
        self.mudar_task("integrations", ["servico"])
        self.assertEqual(len(self.validar()[1]), 1)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            validador.listar(carregar(self.raiz))
        self.assertIn("[integração:servico]", saida.getvalue())

    def test_command_orfao_e_manual_preservado(self):
        self.valido()
        self.escrever(".claude/commands/task/orfao.md", MARCA)
        self.escrever(".claude/commands/task/manual.md", "# Manual\n")
        self.erro("command gerado órfão")
        self.assertEqual(self.gerar(verificar=True, podar=True), 1)
        self.assertTrue((self.raiz / ".claude/commands/task/orfao.md").exists())
        self.gerar(podar=True)
        self.assertFalse((self.raiz / ".claude/commands/task/orfao.md").exists())
        self.assertEqual((self.raiz / ".claude/commands/task/manual.md").read_text(), "# Manual\n")
        self.assertEqual(self.validar(), ([], []))

    def test_agente_sem_command(self):
        self.agente()
        self.erro("command '.claude/commands/agente/autor.md'")

    def test_aiox_e_moldes_ignorados(self):
        for rel in (".claude/agents/aiox-dev.md", ".claude/commands/AIOX/dev.md", ".claude/commands/greet.md", ".claude/skills/ignorada/SKILL.md", "tasks/README.md", "tasks/_ignorada.md", "tasks/_template/molde.md", "workflows/template/molde.yaml", ".aiox-core/invalido.yaml", ".codex/agents/invalido.toml"):
            self.escrever(rel, "Não é YAML nem ativo válido.")
        self.assertEqual(self.validar(), ([], []))
        self.assertEqual(carregar(self.raiz).ativos, [])

    def test_task_command_false_e_padrao(self):
        self.agente(dependencies={"tasks": ["tasks/ler-ativo.md"]})
        self.task(command=False)
        self.gerar()
        self.assertFalse((self.raiz / ".claude/commands/task/ler-ativo.md").exists())
        self.assertEqual(self.validar(), ([], []))
        self.mudar_task("command", remover=True)
        self.assertEqual(self.validar(), ([], []))
        self.escrever(".claude/commands/task/ler-ativo.md", MARCA)
        self.erro("command: false")

    def test_manual_no_destino_nao_e_sobrescrito(self):
        self.agente()
        self.escrever(".claude/commands/agente/autor.md", "# Manual\n")
        self.assertEqual(self.gerar(verificar=True), 0)
        self.gerar()
        self.assertEqual((self.raiz / ".claude/commands/agente/autor.md").read_text(), "# Manual\n")
        self.assertEqual(self.validar(), ([], []))

    def test_verificar_sem_mutacoes_e_atualizacao(self):
        self.agente()
        self.assertEqual(self.gerar(verificar=True), 1)
        self.assertFalse((self.raiz / ".claude/commands").exists())
        self.gerar()
        p = self.raiz / ".claude/commands/agente/autor.md"
        antes = p.read_bytes()
        self.agente(description="Descrição nova.")
        self.assertEqual(self.gerar(verificar=True), 1)
        self.assertEqual(p.read_bytes(), antes)
        self.gerar()
        self.assertIn("Descrição nova.", p.read_text())
        self.assertEqual(self.gerar(verificar=True), 0)

    def test_write_exige_pre_condicoes(self):
        self.valido()
        self.mudar_task("effect", "write")
        self.erro("## Pré-condições")
        p = self.raiz / "tasks/ler-ativo.md"
        p.write_text(p.read_text() + "\n## Pré-condições\n\nAutorizado.\n")
        self.assertEqual(self.validar(), ([], []))

    def test_inline_e_return_to(self):
        self.valido()
        dados = self.ler_yaml("workflows/revisar.yaml")
        dados["steps"] = [{"id": "um", "agent": "autor", "inline": True, "does": "Ler.", "gate": "Leu.", "on_fail": "return_to:um"}]
        self.yaml("workflows/revisar.yaml", dados)
        self.assertEqual(self.validar(), ([], []))
        self.mudar_step("on_fail", "return_to:ausente")
        self.erro("step de retorno inexistente")

    def test_handoff_contratos(self):
        self.valido()
        self.agente(dependencies={"tasks": ["tasks/ler-ativo.md"], "workflows": ["workflows/revisar.yaml", "workflows/outro.yaml"]}, kb_domains=["teste"])
        self.workflow("outro")
        dados = self.ler_yaml("workflows/revisar.yaml")
        dados["handoffs"] = [{"to": "outro", "contract": "HC-001"}]
        self.yaml("workflows/revisar.yaml", dados)
        self.yaml("artefatos/contracts/WORKFLOW_CONTRACTS.yaml", {"handoffs": {"contracts": [{"id": "HC-001"}]}})
        self.gerar()
        self.assertEqual(self.validar(), ([], []))
        dados["handoffs"] = [{"to": "ausente", "contract": "HC-002"}]
        self.yaml("workflows/revisar.yaml", dados)
        self.erro("handoff para workflow inexistente")
        self.erro("contrato 'HC-002'")

    def test_resume_fora_do_diretorio(self):
        self.valido()
        for caminho in (".aiox/estado.json", "workflows/.estado/../fora.json", "/tmp/fora.json", "workflows/.estado"):
            with self.subTest(caminho=caminho):
                dados = self.ler_yaml("workflows/revisar.yaml")
                dados["resume"] = {"state_file": caminho}
                self.yaml("workflows/revisar.yaml", dados)
                self.erro("resume.state_file inválido")

    def test_yaml_completo_e_multiline(self):
        self.agente()
        p = self.raiz / ".claude/agents/autor.md"
        p.write_text("<!-- molde -->\n---\nname: autor\ndescription: >-\n  Primeira linha\n  e segunda.\nversion: v1\nkb_domains: []\ndependencies:\n  tasks: []\n---\n# Autor\n", encoding="utf-8")
        self.gerar()
        self.assertEqual(carregar(self.raiz).agentes[0].meta["description"], "Primeira linha e segunda.")
        self.assertEqual(self.validar(), ([], []))

    def test_yaml_invalido_sem_traceback_nem_poda(self):
        self.escrever("tasks/quebrada.md", "---\nid: [\n---\n")
        orfao = self.escrever(".claude/commands/task/orfao.md", MARCA)
        self.erro("leitura inválida")
        self.assertEqual(self.gerar(podar=True), 1)
        self.assertTrue(orfao.exists())

    def test_tipos_incorretos_reportam_erros(self):
        self.valido()
        for campo in ("agents", "kb_domains", "requires_tasks", "integrations", "command"):
            with self.subTest(campo=campo):
                self.task(**{campo: "valor"})
                self.erro(campo)
        self.task()
        for campo in ("conductor", "steps", "handoffs", "resume", "define_ref"):
            with self.subTest(campo=campo):
                self.workflow(**{campo: ["inválido"]})
                self.assertTrue(self.validar()[0])

    def test_cli_raiz_listar_e_exit_code(self):
        self.valido()
        resultado = subprocess.run([sys.executable, "-B", str(SCRIPTS / "validar-ativos.py"), "--raiz", str(self.raiz), "--listar"], text=True, capture_output=True)
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
        self.assertIn("Agentes (1)", resultado.stdout)
        self.assertIn("0 erro(s), 0 aviso(s)", resultado.stdout)
        self.mudar_task("effect", "invalido")
        resultado = subprocess.run([sys.executable, "-B", str(SCRIPTS / "validar-ativos.py"), "--raiz", str(self.raiz)], capture_output=True)
        self.assertEqual(resultado.returncode, 1)
        self.assertNotIn(b"Traceback", resultado.stderr)

    def test_cli_gerador_nao_altera_readme(self):
        self.agente()
        readme = self.escrever("README.md", "# Permanece\n")
        comando = [sys.executable, "-B", str(SCRIPTS / "sincronizar-commands.py"), "--raiz", str(self.raiz)]
        self.assertEqual(subprocess.run(comando + ["--verificar"], capture_output=True).returncode, 1)
        self.assertEqual(subprocess.run(comando, capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run(comando + ["--verificar"], capture_output=True).returncode, 0)
        self.assertEqual(readme.read_text(), "# Permanece\n")


class ConversorTeste(unittest.TestCase):
    def test_blocos_frontmatter_sem_gravar_no_repositorio(self):
        # Executa uma cópia do conversor completo numa árvore temporária.
        with tempfile.TemporaryDirectory(prefix="elpis-conversor-teste-") as tmp:
            raiz = Path(tmp)
            converter = raiz / ".codex/tools/convert-claude-agents.cjs"
            converter.parent.mkdir(parents=True)
            shutil.copy2(CONVERSOR, converter)
            agentes = raiz / ".claude/agents"
            agentes.mkdir(parents=True)
            for i, indicador in enumerate((">", ">-", "|", "|-")):
                (agentes / f"teste-{i}.md").write_text(f"---\nname: teste-{i}\ndescription: {indicador}\n  Primeira linha\n  segunda linha.\nversion: v1\n---\n# Corpo\n", encoding="utf-8")
            resultado = subprocess.run(["node", str(converter)], text=True, capture_output=True)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            for i in range(4):
                saida = (raiz / f".codex/agents/teste-{i}.toml").read_text(encoding="utf-8")
                esperado = "Primeira linha segunda linha." if i < 2 else "Primeira linha\nsegunda linha."
                self.assertIn("description = '''\n" + esperado + "\n'''", saida)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--conversor", type=Path, default=CONVERSOR)
    args, restantes = parser.parse_known_args()
    CONVERSOR = args.conversor.resolve()
    unittest.main(argv=[sys.argv[0], *restantes], verbosity=2)
