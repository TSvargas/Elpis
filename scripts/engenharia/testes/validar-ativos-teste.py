#!/usr/bin/env python3
"""Regressões da camada de criação, com fixtures inteiramente temporárias."""

from __future__ import annotations

import contextlib
import argparse
import importlib.util
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import yaml

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1]
CONVERSOR = SCRIPTS.parents[1] / ".codex/tools/convert-claude-agents.cjs"
sys.path.insert(0, str(SCRIPTS))
from ativos import MARCA, MARCA_ANTIGA, RAIZ, carregar, separar_frontmatter  # noqa: E402

DONO = {"system_owner": "Fornecedor fictício", "binding_steward": "arquiteto-ativos",
        "ownership_evidence": "contrato fictício de teste"}


def importar(nome: str):
    spec = importlib.util.spec_from_file_location(nome, SCRIPTS / f"{nome}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


validador = importar("validar-ativos")
gerador = importar("sincronizar-commands")
cobertura = importar("verificar-cobertura")
classificacao = importar("conferir-classificacao")

ENVELOPE = (
    "\n## Envelope de authority\n\n- **Legitimidade:** Nobel.\n- **Execution principal:** Nobel, pela sessão.\n"
    "- **Rights:** READ · PROPOSE.\n- **Scope:** não escreve.\n- **Credencial:** a da sessão.\n"
    "- **Ceiling:** DENTRO: só leitura.\n"
)
ACTION = (
    "\n## Entradas\n\nPedido.\n\n## Pré-condições\n\nAutorizado.\n\n## Action Contract\n\n"
    "- **Natureza:** escrita de engenharia (Git, diff, validador)\n- **Alvo e mudança:** um arquivo,\n"
    "  de ausente para v1\n- **Execution principal:** Nobel\n- **Right exigido:** EXECUTE\n"
    "- **Risk tier:** LOW: reversível × estreito\n- **Writeback externo:** não\n"
    "- **Execução pelo tier:** delegada + audit\n- **Side effects:** nenhum\n- **Postcondition:** arquivo existe\n"
    "- **Audit:** commit\n- **Reconciliação:** validador\n"
)


class AtivosTeste(unittest.TestCase):
    # O conjunto válido mora no subtópico `teste`, registrado com a KB.
    T = "tasks/engenharia/teste/ler-ativo.md"
    W = "workflows/engenharia/teste/revisar.yaml"
    WD = "workflows/engenharia/teste/define/revisar.md"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="elpis-ativos-teste-")
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        self.yaml("artefatos/topicos.yaml", {"topicos": {
            "engenharia": {"nome": "Engenharia", "escopo": "Fixtures.", "fontes": []},
            "campo": {"nome": "Campo", "escopo": "Fixtures.", "fontes": []},
        }})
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
        self.fm(f".claude/agents/{nome}.md", meta, f"# {nome}\n" + ENVELOPE, comentario=True)

    def task(self, nome="ler-ativo", corpo=None, topico="engenharia", sub=None, **delta):
        meta = {"id": nome, "version": "v1", "agents": ["autor"], "requires_tasks": [], "kb_domains": [], "effect": "read", "integrations": [], "executor": "worker", "perfil": "rapido"}
        meta.update(delta)
        corpo = corpo if corpo is not None else "# Ler ativo\n\nLê um ativo.\n\n## Execução\n\nLeia.\n\n## Critérios de aceite\n\nLeu.\n\n## Saída\n\nRelatório.\n"
        pasta = f"{topico}/{sub}" if sub else topico
        self.fm(f"tasks/{pasta}/{nome}.md", meta, corpo)

    def workflow(self, nome="revisar", topico="engenharia", sub=None, passo="tasks/engenharia/ler-ativo.md", **delta):
        pasta = f"{topico}/{sub}" if sub else topico
        dados = {"id": nome, "conductor": "autor", "define_ref": f"workflows/{pasta}/define/{nome}.md", "steps": [{"id": "ler", "agent": "autor", "task": passo, "executor": "worker", "perfil": "rapido", "gate": "Leitura concluída", "on_fail": "halt"}], "handoffs": [], "resume": {"state_file": f"workflows/.estado/{nome}.json"}}
        dados.update(delta)
        self.yaml(f"workflows/{pasta}/{nome}.yaml", dados)
        self.escrever(f"workflows/{pasta}/define/{nome}.md", "# DEFINE\n\n| Clarity Score | **12/15** |\n")

    def subtopico(self, topico, sub, nome=None):
        dados = self.ler_yaml("artefatos/topicos.yaml")
        dados["topicos"][topico].setdefault("subtopicos", {})[sub] = {
            "nome": nome or sub.capitalize(), "escopo": "Fixture.", "fontes": []}
        self.yaml("artefatos/topicos.yaml", dados)

    def kb(self):
        self.subtopico("engenharia", "teste")
        indice = self.ler_yaml("kb/_index.yaml")
        indice["domains"] = {"teste": {"path": "engenharia/teste/", "entry_points": {"index": "index.md", "quick_reference": "quick-reference.md"}, "concepts": [{"path": "concepts/um.md"}], "patterns": [{"path": "patterns/um.md"}], "references": [{"path": "references/um.md"}]}}
        self.yaml("kb/_index.yaml", indice)
        for rel in ("index.md", "quick-reference.md", "concepts/um.md", "patterns/um.md", "references/um.md"):
            self.escrever(f"kb/engenharia/teste/{rel}", "# Teste\n\n**Fonte**: fixture fictícia\n\n## Conteúdo\n\nTeste.\n")

    def gerar(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return gerador.sincronizar(self.raiz, **kwargs)

    def validar(self):
        return validador.validar(self.raiz)

    def ficha(self, unidades):
        ficha = self.escrever("ficha.md", "```elpis-entrega-v1\n"
                              + json.dumps(unidades, ensure_ascii=False) + "\n```\n")
        return ficha, hashlib.sha256(ficha.read_bytes()).hexdigest()

    def cli_validador(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPTS / "validar-ativos.py"),
                               "--raiz", str(self.raiz), *map(str, args)],
                              text=True, capture_output=True)

    def valido(self):
        self.agente(dependencies={"tasks": [self.T], "workflows": [self.W]}, kb_domains=["teste"])
        self.task(kb_domains=["teste"], sub="teste")
        self.workflow(sub="teste", passo=self.T)
        self.kb()
        self.assertEqual(self.gerar(), 0)

    def erro(self, trecho):
        erros, _ = self.validar()
        self.assertTrue(any(trecho in e for e in erros), (trecho, erros))

    def mudar_task(self, campo, valor=None, remover=False):
        p = self.raiz / self.T
        meta, corpo = separar_frontmatter(p.read_text(encoding="utf-8"))
        if remover:
            meta.pop(campo, None)
        else:
            meta[campo] = valor
        self.fm(self.T, meta, corpo)

    def mudar_step(self, campo, valor=None, remover=False):
        dados = self.ler_yaml(self.W)
        if remover:
            dados["steps"][0].pop(campo, None)
        else:
            dados["steps"][0][campo] = valor
        self.yaml(self.W, dados)

    def test_conjunto_valido(self):
        self.valido()
        self.assertEqual(self.validar(), ([], []))
        self.assertEqual(self.gerar(verificar=True), 0)

    def test_pendentes_task_com_dono_novo(self):
        self.task()
        ficha, digest = self.ficha([{"acao": "criar", "path": ".claude/agents/autor.md",
                                    "contem": ["tasks/engenharia/ler-ativo.md"]}])
        estrito = self.cli_validador()
        self.assertEqual(estrito.returncode, 1, estrito.stdout + estrito.stderr)
        self.assertIn("agents 'autor' não existe", estrito.stdout)
        parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(parcial.returncode, 0, parcial.stdout + parcial.stderr)
        self.assertIn("aviso: pendente na ficha: tasks/engenharia/ler-ativo.md: agents", parcial.stdout)
        self.assertIn("0 erro(s), 1 aviso(s)", parcial.stdout)
        # Declarar o mesmo agente como atualização não tolera sua ausência.
        ficha, digest = self.ficha([{"acao": "atualizar", "path": ".claude/agents/autor.md",
                                    "antes": "0" * 64, "contem": ["futuro"]}])
        recusado = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(recusado.returncode, 1)
        self.assertIn("erro: tasks/engenharia/ler-ativo.md: agents", recusado.stdout)

    def test_pendentes_workflow_com_condutor_novo(self):
        self.task()
        self.workflow()
        self.gerar()
        ficha, digest = self.ficha([{"acao": "criar", "path": ".claude/agents/autor.md",
                                    "contem": ["workflows/engenharia/revisar.yaml"]}])
        self.assertEqual(self.cli_validador().returncode, 1)
        parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(parcial.returncode, 0, parcial.stdout + parcial.stderr)
        self.assertIn("aviso: pendente na ficha: workflows/engenharia/revisar.yaml: conductor", parcial.stdout)

    def test_pendentes_command_gerado_no_fechamento(self):
        self.valido()
        (self.raiz / ".claude/commands/wf/revisar.md").unlink()
        estrito = self.cli_validador()
        self.assertEqual(estrito.returncode, 1, estrito.stdout + estrito.stderr)
        self.assertIn("command '.claude/commands/wf/revisar.md' inválido", estrito.stdout)
        ficha, digest = self.ficha([{"acao": "criar", "path": ".claude/commands/wf/revisar.md",
                                    "contem": ["revisar"]}])
        parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(parcial.returncode, 0, parcial.stdout + parcial.stderr)
        self.assertIn(f"aviso: pendente na ficha: {self.W}: command "
                      "'.claude/commands/wf/revisar.md' ainda não gerado", parcial.stdout)
        # Outro command ausente, fora da ficha, continua erro.
        (self.raiz / ".claude/commands/agente/autor.md").unlink()
        misto = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(misto.returncode, 1)
        self.assertIn("erro: .claude/agents/autor.md: command '.claude/commands/agente/autor.md'",
                      misto.stdout)

    def test_pendentes_dono_existente_exige_caminho_no_contem(self):
        self.agente()
        self.task()
        self.gerar()
        path = ".claude/agents/autor.md"
        antes = hashlib.sha256((self.raiz / path).read_bytes()).hexdigest()
        task = "tasks/engenharia/ler-ativo.md"
        for contem, codigo in (([task], 0), (["outro literal futuro"], 1),
                               (["prefixo " + task], 1)):
            with self.subTest(contem=contem):
                ficha, digest = self.ficha([{"acao": "atualizar", "path": path,
                                            "antes": antes, "contem": contem}])
                parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
                self.assertEqual(parcial.returncode, codigo, parcial.stdout + parcial.stderr)
                self.assertIn("dono 'autor' não lista o ativo em dependencies.tasks", parcial.stdout)
                if codigo == 0:
                    self.assertIn("aviso: pendente na ficha:", parcial.stdout)
                    self.assertIn("0 erro(s), 1 aviso(s)", parcial.stdout)
        # Se o literal já consta no corpo, a unidade está entregue; o erro continua estrito.
        agente = self.raiz / path
        agente.write_text(agente.read_text() + "\n" + task + "\n")
        ficha, digest = self.ficha([{"acao": "atualizar", "path": path,
                                    "antes": antes, "contem": [task]}])
        entregue = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(entregue.returncode, 1)
        self.assertNotIn("pendente na ficha:", entregue.stdout)

    def test_pendentes_dono_lista_workflow(self):
        self.valido()
        self.agente(dependencies={"tasks": [self.T]}, kb_domains=["teste"])
        path = ".claude/agents/autor.md"
        ficha, digest = self.ficha([{"acao": "atualizar", "path": path,
                                    "antes": hashlib.sha256((self.raiz / path).read_bytes()).hexdigest(),
                                    "contem": [self.W]}])
        parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(parcial.returncode, 0, parcial.stdout + parcial.stderr)
        self.assertIn("aviso: pendente na ficha:", parcial.stdout)
        self.assertIn("dependencies.workflows", parcial.stdout)

    def test_pendentes_referencia_ausente_so_na_ficha(self):
        self.valido()
        futuro = "tasks/engenharia/teste/futura.md"
        self.mudar_task("requires_tasks", [futuro])
        ficha, digest = self.ficha([{"acao": "criar", "path": futuro, "contem": ["feito"]}])
        parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(parcial.returncode, 0, parcial.stdout + parcial.stderr)
        self.assertIn("aviso: pendente na ficha:", parcial.stdout)
        self.mudar_task("requires_tasks", [futuro, "tasks/engenharia/teste/fora.md"])
        fora = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(fora.returncode, 1)
        self.assertIn("erro: " + self.T + ": requires_tasks 'tasks/engenharia/teste/fora.md'", fora.stdout)
        # Um diretório no destino mantém o erro de tipo, mesmo declarado como criação.
        self.mudar_task("requires_tasks", [futuro])
        (self.raiz / futuro).mkdir()
        diretorio = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        self.assertEqual(diretorio.returncode, 1)
        self.assertNotIn("pendente na ficha:", diretorio.stdout)

    def test_pendentes_referencia_preserva_topico_e_subtopico(self):
        self.valido()
        for futuro, erro in (("tasks/inexistente/futura.md", "tópico 'inexistente' não registrado"),
                             ("tasks/engenharia/inexistente/futura.md", "subtópico 'inexistente' não registrado")):
            with self.subTest(futuro=futuro):
                self.mudar_task("requires_tasks", [futuro])
                ficha, digest = self.ficha([{"acao": "criar", "path": futuro, "contem": ["feito"]}])
                parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
                self.assertEqual(parcial.returncode, 1)
                self.assertIn(erro, parcial.stdout)
                self.assertNotIn("pendente na ficha:", parcial.stdout)

    def test_pendentes_criterios_de_entrega(self):
        dados = self.escrever("artefatos/pronto.txt", "um\ndois\n").read_bytes()
        digest = hashlib.sha256(dados).hexdigest()
        unidades = [{"acao": "criar", "path": "artefatos/ausente.txt", "contem": ["um"]},
                    {"acao": "criar", "path": "artefatos/diretorio", "contem": ["um"]},
                    {"acao": "criar", "path": "artefatos/pronto.txt", "sha256": digest},
                    {"acao": "criar", "path": "artefatos/hash-pendente.txt", "sha256": "0" * 64},
                    {"acao": "atualizar", "path": "artefatos/trechos.txt", "antes": "0" * 64,
                     "contem": ["um", "dois"]},
                    {"acao": "atualizar", "path": "artefatos/trecho-pendente.txt", "antes": "0" * 64,
                     "contem": ["um", "três"]},
                    {"acao": "descartar", "path": "artefatos/ignorado.txt", "antes": None, "motivo": "Coberto"}]
        (self.raiz / "artefatos/diretorio").mkdir()
        for path in ("hash-pendente.txt", "trechos.txt", "trecho-pendente.txt"):
            self.escrever("artefatos/" + path, dados.decode("utf-8"))
        ficha, sha_ficha = self.ficha(unidades)
        pendentes = validador.pendentes_da_ficha(self.raiz, ficha, sha_ficha)
        self.assertEqual(set(pendentes), {unidades[i]["path"] for i in (0, 1, 3, 5)})

    def test_passo_kb_exige_criterio_da_unidade(self):
        self.valido()
        path = "kb/engenharia/teste/concepts/um.md"
        ficha, digest = self.ficha([{"acao": "atualizar", "path": path, "antes": "0" * 64,
                                    "contem": ["Teste.", "critério da ficha"]}])
        args = ("--pendentes-da-ficha", ficha, "--sha256-ficha", digest)
        parcial = self.cli_validador(*args)
        self.assertEqual(parcial.returncode, 0, parcial.stdout + parcial.stderr)
        recusado = self.cli_validador(*args, "--passo", "kb")
        self.assertEqual(recusado.returncode, 1, recusado.stdout + recusado.stderr)
        self.assertIn(f"erro: passo kb: {path}: critério de conteúdo 2 ausente", recusado.stdout)

    def test_passo_kb_tolera_task_pendente(self):
        self.valido()
        ficha, digest = self.ficha([
            {"acao": "criar", "path": "kb/engenharia/teste/concepts/um.md", "contem": ["Teste."]},
            {"acao": "atualizar", "path": self.T, "antes": "0" * 64, "contem": ["critério da ficha"]},
            {"acao": "descartar", "path": "kb/engenharia/teste/ignorado.md",
             "antes": None, "motivo": "Coberto"},
        ])
        args = ("--pendentes-da-ficha", ficha, "--sha256-ficha", digest, "--passo")
        kb = self.cli_validador(*args, "kb")
        self.assertEqual(kb.returncode, 0, kb.stdout + kb.stderr)
        tasks = self.cli_validador(*args, "tasks")
        self.assertEqual(tasks.returncode, 1, tasks.stdout + tasks.stderr)
        self.assertIn(f"erro: passo tasks: {self.T}: critério de conteúdo 1 ausente", tasks.stdout)

    def test_passo_identifica_hash_divergente_e_arquivo_ausente(self):
        self.valido()
        path = "kb/engenharia/teste/concepts/um.md"
        ausente = "kb/engenharia/teste/references/ausente.md"
        diretorio = "kb/engenharia/teste/references/diretorio.md"
        (self.raiz / diretorio).mkdir()
        ficha, digest = self.ficha([
            {"acao": "criar", "path": path, "sha256": "0" * 64},
            {"acao": "criar", "path": ausente, "contem": ["feito"]},
            {"acao": "criar", "path": diretorio, "sha256": "0" * 64},
        ])
        recusado = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest,
                                      "--passo", "kb")
        self.assertEqual(recusado.returncode, 1, recusado.stdout + recusado.stderr)
        self.assertEqual(recusado.stdout.splitlines(), [
            f"erro: passo kb: {path}: SHA-256 final divergente",
            f"erro: passo kb: {ausente}: arquivo regular ausente",
            f"erro: passo kb: {diretorio}: arquivo regular ausente",
        ])

    def test_passo_script_roda_suites_no_ambiente_da_saude(self):
        # Passa no ambiente do Worker e falha só com HOME e PATH (piece p-261210-03).
        teste = "scripts/engenharia/testes/util-teste.py"
        self.escrever("scripts/engenharia/util.py", "VALOR = 1\n")
        self.escrever(teste, 'import os, sys\nprint("depende do ambiente do Worker")\n'
                             'sys.exit(0 if os.environ.get("VAR_DO_WORKER") else 3)\n')
        ficha, digest = self.ficha([{"acao": "atualizar", "path": "scripts/engenharia/util.py",
                                    "antes": "0" * 64, "contem": ["VALOR"]}])
        with mock.patch.dict("os.environ", {"VAR_DO_WORKER": "1"}):
            with self.assertRaisesRegex(ValueError, f"passo script: {teste}: suíte falhou no "
                                                    "ambiente da saúde .*: depende do ambiente do Worker"):
                validador.pendentes_da_ficha(self.raiz, ficha, digest, passo="script")
            self.assertEqual(validador.pendentes_da_ficha(self.raiz, ficha, digest, passo="kb"), {})
        self.escrever(teste, "import sys\nsys.exit(0)\n")
        self.assertEqual(validador.pendentes_da_ficha(self.raiz, ficha, digest, passo="script"), {})

    def test_passo_exige_pendentes_e_recusa_fechar(self):
        ficha, digest = self.ficha([{"acao": "criar", "path": "artefatos/futuro.txt", "contem": ["feito"]}])
        for extras in ((), ("--conferir-entrega", ficha)):
            with self.subTest(extras=extras):
                resultado = self.cli_validador(*extras, "--passo", "kb")
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("--passo exige --pendentes-da-ficha", resultado.stderr)
        resultado = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest,
                                      "--passo", "fechar")
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("invalid choice: 'fechar'", resultado.stderr)

    def test_pendentes_sha_divergente_nao_valida(self):
        ficha, _ = self.ficha([{"acao": "criar", "path": ".claude/agents/autor.md",
                                "contem": ["feito"]}])
        argv = ["validar-ativos.py", "--raiz", str(self.raiz), "--pendentes-da-ficha",
                str(ficha), "--sha256-ficha", "0" * 64]
        saida = io.StringIO()
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(saida), \
                mock.patch.object(validador, "carregar") as carregar_mock:
            self.assertEqual(validador.main(), 1)
        carregar_mock.assert_not_called()
        self.assertEqual(saida.getvalue(), "erro: o conteúdo lido diverge do SHA-256 aprovado da ficha\n")

    def test_pendentes_wf_confere_decisao_e_etapa(self):
        self.task()
        ficha, digest = self.ficha([{"acao": "criar", "path": ".claude/agents/autor.md",
                                    "contem": ["feito"]}])
        estado_base = {"raiz": str(self.raiz.resolve()), "estado": "rodando", "atual": "tasks",
                       "steps": {"classificar": {"estado": "cumprido", "resposta": "1A",
                                 "historico": [{"arquivos": {"ficha": {
                                     "arquivo": str(ficha.resolve()), "sha256": digest}}}]}}}
        estado_dir = self.raiz / "estado-wf"
        self.escrever(f"estado-wf/{self.raiz.name}/criar-capacidade.json", json.dumps(estado_base))
        with mock.patch.dict(validador.os.environ, {"WF_ESTADO": str(estado_dir)}):
            args = ("--pendentes-da-ficha", ficha, "--sha256-ficha", "@wf")
            corrente = self.cli_validador(*args, "--passo", "tasks")
            self.assertEqual(corrente.returncode, 0, corrente.stdout + corrente.stderr)
            argv = ["validar-ativos.py", "--raiz", str(self.raiz), *map(str, args), "--passo", "kb"]
            saida = io.StringIO()
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(saida), \
                    mock.patch.object(validador, "carregar") as carregar_mock:
                self.assertEqual(validador.main(), 1)
            carregar_mock.assert_not_called()
            self.assertEqual(saida.getvalue(), "erro: passo kb diverge do passo corrente tasks\n")
        for etapa in ("kb", "script", "tasks", "workflow", "agente", "fechar", "classificar", "conferir-base", "conferir-entrega"):
            with self.subTest(etapa=etapa):
                estado = json.loads(json.dumps(estado_base))
                estado["atual"] = etapa
                self.escrever(f"estado-wf/{self.raiz.name}/criar-capacidade.json", json.dumps(estado))
                with mock.patch.dict(validador.os.environ, {"WF_ESTADO": str(estado_dir)}):
                    parcial = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", "@wf")
                esperado = 0 if etapa in ("kb", "script", "tasks", "workflow", "agente") else 1
                self.assertEqual(parcial.returncode, esperado, parcial.stdout + parcial.stderr)
                if esperado:
                    self.assertIn("erro: ficha fora da decisão ou do passo corrente", parcial.stdout)
                    self.assertNotIn("erro(s)", parcial.stdout)
        for campo, valor in (("raiz", "/outra"), ("estado", "falhou"),
                             ("produtor", "pendente"), ("resposta", "1B"),
                             ("arquivo", str(self.raiz / "outra.md")), ("sha256", "0" * 64)):
            with self.subTest(campo=campo):
                estado = json.loads(json.dumps(estado_base))
                produtor = estado["steps"]["classificar"]
                if campo in ("raiz", "estado"):
                    estado[campo] = valor
                elif campo in ("produtor", "resposta"):
                    produtor["estado" if campo == "produtor" else campo] = valor
                else:
                    produtor["historico"][-1]["arquivos"]["ficha"][campo] = valor
                self.escrever(f"estado-wf/{self.raiz.name}/criar-capacidade.json", json.dumps(estado))
                with mock.patch.dict(validador.os.environ, {"WF_ESTADO": str(estado_dir)}):
                    recusado = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", "@wf")
                self.assertEqual(recusado.returncode, 1, recusado.stdout + recusado.stderr)
                self.assertTrue(recusado.stdout.startswith("erro: "), recusado.stdout)
                self.assertNotIn("erro(s)", recusado.stdout)

    def test_entrega_wf_aceita_fechar_e_exige_recibo(self):
        self.valido()
        self.escrever("artefatos/saida.txt", "feito")
        ficha, digest = self.ficha([{"acao": "criar", "path": "artefatos/saida.txt", "contem": ["feito"]}])
        recibo = validador.conferir_ficha(self.raiz, ficha, "recibo", digest)
        registro = self.escrever(validador.REGISTRO, recibo + "\n")
        estado = {"raiz": str(self.raiz.resolve()), "estado": "rodando", "atual": "fechar",
                  "steps": {"classificar": {"estado": "cumprido", "resposta": "1A",
                            "historico": [{"arquivos": {"ficha": {
                                "arquivo": str(ficha.resolve()), "sha256": digest}}}]}}}
        estado_dir = self.raiz / "estado-wf"
        for etapa in ("fechar", "conferir-entrega", "agente"):
            with self.subTest(etapa=etapa):
                estado["atual"] = etapa
                self.escrever(f"estado-wf/{self.raiz.name}/criar-capacidade.json", json.dumps(estado))
                with mock.patch.dict(validador.os.environ, {"WF_ESTADO": str(estado_dir)}):
                    resultado = self.cli_validador("--conferir-entrega", ficha, "--sha256-ficha", "@wf")
                self.assertEqual(resultado.returncode, int(etapa == "agente"),
                                 resultado.stdout + resultado.stderr)
                if etapa == "agente":
                    self.assertIn("ficha fora da decisão ou do passo corrente", resultado.stdout)
        estado["atual"] = "fechar"
        self.escrever(f"estado-wf/{self.raiz.name}/criar-capacidade.json", json.dumps(estado))
        registro.write_text("# Registro\n", encoding="utf-8")
        with mock.patch.dict(validador.os.environ, {"WF_ESTADO": str(estado_dir)}):
            resultado = self.cli_validador("--conferir-entrega", ficha, "--sha256-ficha", "@wf")
        self.assertEqual(resultado.returncode, 1, resultado.stdout + resultado.stderr)
        self.assertIn("recibo ausente, repetido ou divergente", resultado.stdout)

    def test_pendentes_exige_sha_e_exclui_outras_fases(self):
        ficha, digest = self.ficha([{"acao": "criar", "path": "artefatos/futuro.txt", "contem": ["feito"]}])
        sem_sha = self.cli_validador("--pendentes-da-ficha", ficha)
        self.assertEqual(sem_sha.returncode, 2)
        self.assertIn("--pendentes-da-ficha exige --sha256-ficha", sem_sha.stderr)
        for fase in ("--conferir-base", "--emitir-recibo", "--conferir-entrega", "--rebasear-base", "--conferir-ativacao"):
            with self.subTest(fase=fase):
                extras = ["rodada", str(ficha), str(ficha)] if fase == "--conferir-ativacao" else [str(ficha)]
                resultado = self.cli_validador("--pendentes-da-ficha", ficha, "--sha256-ficha", digest, fase, *extras)
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("not allowed with argument", resultado.stderr)

    def ficha_com_bloco(self, unidades, bloco="chave: valor\nlista: [1, 2]\n"):
        ficha = self.escrever("ficha.md", "# Ficha\n\n## Política\n\n```yaml\n" + bloco
                              + "```\n\n```elpis-entrega-v1\n"
                              + json.dumps(unidades, ensure_ascii=False) + "\n```\n")
        return ficha, hashlib.sha256(ficha.read_bytes()).hexdigest()

    def test_materializar_grava_so_criacao_com_bloco_aprovado(self):
        bloco = "chave: valor\nlista: [1, 2]\n"
        digest = hashlib.sha256(bloco.encode("utf-8")).hexdigest()
        self.escrever("artefatos/existente.yaml", "antigo\n")
        unidades = [{"acao": "criar", "path": "artefatos/contracts/POLITICA.yaml", "sha256": digest},
                    {"acao": "criar", "path": "artefatos/sem-bloco.yaml", "sha256": "0" * 64},
                    {"acao": "criar", "path": "artefatos/por-trecho.yaml", "contem": ["chave"]},
                    {"acao": "atualizar", "path": "artefatos/existente.yaml",
                     "antes": hashlib.sha256(b"antigo\n").hexdigest(), "sha256": digest}]
        ficha, sha_ficha = self.ficha_com_bloco(unidades, bloco)
        saida = validador.materializar(self.raiz, ficha, sha_ficha)
        self.assertEqual(saida, f"materializado artefatos/contracts/POLITICA.yaml {digest[:12]}")
        self.assertEqual((self.raiz / "artefatos/contracts/POLITICA.yaml").read_bytes(),
                         bloco.encode("utf-8"))
        self.assertFalse((self.raiz / "artefatos/sem-bloco.yaml").exists())
        self.assertFalse((self.raiz / "artefatos/por-trecho.yaml").exists())
        self.assertEqual((self.raiz / "artefatos/existente.yaml").read_text(), "antigo\n")
        self.assertEqual(validador.materializar(self.raiz, ficha, sha_ficha),
                         "já materializado artefatos/contracts/POLITICA.yaml")
        self.escrever("artefatos/contracts/POLITICA.yaml", "alterado\n")
        with self.assertRaisesRegex(ValueError, "destino existe com outro conteúdo"):
            validador.materializar(self.raiz, ficha, sha_ficha)

    def test_materializar_recusa_link_simbolico_e_sha_divergente(self):
        bloco = "chave: valor\nlista: [1, 2]\n"
        digest = hashlib.sha256(bloco.encode("utf-8")).hexdigest()
        (self.raiz / "outro").mkdir()
        (self.raiz / "artefatos/politicas").symlink_to(self.raiz / "outro", target_is_directory=True)
        ficha, sha_ficha = self.ficha_com_bloco(
            [{"acao": "criar", "path": "artefatos/politicas/POLITICA.yaml", "sha256": digest}], bloco)
        with self.assertRaisesRegex(ValueError, "link simbólico"):
            validador.materializar(self.raiz, ficha, sha_ficha)
        self.assertEqual(list((self.raiz / "outro").iterdir()), [])
        with self.assertRaisesRegex(ValueError, "diverge do SHA-256 aprovado"):
            validador.materializar(self.raiz, ficha, "0" * 64)

    def test_materializar_exige_sha_e_passo_do_wf(self):
        bloco = "chave: valor\nlista: [1, 2]\n"
        digest = hashlib.sha256(bloco.encode("utf-8")).hexdigest()
        ficha, sha_ficha = self.ficha_com_bloco(
            [{"acao": "criar", "path": "artefatos/contracts/POLITICA.yaml", "sha256": digest}], bloco)
        sem_sha = self.cli_validador("--materializar", ficha)
        self.assertEqual(sem_sha.returncode, 2)
        self.assertIn("--materializar exige --sha256-ficha", sem_sha.stderr)
        estado_dir = self.raiz / "estado-wf"
        for etapa, esperado in (("conferir-base", 1), ("script", 1), ("materializar", 0)):
            with self.subTest(etapa=etapa):
                estado = {"raiz": str(self.raiz.resolve()), "estado": "rodando", "atual": etapa,
                          "steps": {"classificar": {"estado": "cumprido", "resposta": "1A",
                                    "historico": [{"arquivos": {"ficha": {
                                        "arquivo": str(ficha.resolve()), "sha256": sha_ficha}}}]}}}
                self.escrever(f"estado-wf/{self.raiz.name}/criar-capacidade.json", json.dumps(estado))
                with mock.patch.dict(validador.os.environ, {"WF_ESTADO": str(estado_dir)}):
                    resultado = self.cli_validador("--materializar", ficha, "--sha256-ficha", "@wf")
                self.assertEqual(resultado.returncode, esperado, resultado.stdout + resultado.stderr)
                if esperado:
                    self.assertIn("erro: ficha fora da decisão ou do passo corrente", resultado.stdout)
                    self.assertFalse((self.raiz / "artefatos/contracts/POLITICA.yaml").exists())
                else:
                    self.assertIn("materializado artefatos/contracts/POLITICA.yaml", resultado.stdout)

    def test_escopos_por_etapa_na_base_conferida(self):
        caminhos = {"kb": ["kb/_index.yaml"],
                    "script": ["scripts/engenharia/util.py", "scripts/engenharia/testes/util-teste.py"],
                    "tasks": ["tasks/engenharia/t.md"], "workflow": ["workflows/engenharia/w.yaml"],
                    "agente": [".claude/agents/papel.md"],
                    "fechar": ["README.md", ".codex/agents/papel.toml", validador.REGISTRO]}
        unidades = [{"acao": "criar", "path": path, "contem": ["feito"]}
                    for grupo in caminhos.values() for path in grupo if path != validador.REGISTRO]
        readme = self.escrever("README.md", "índice anterior")
        for unidade in unidades:
            if unidade["path"] == "README.md":
                unidade.update(acao="atualizar", antes=hashlib.sha256(readme.read_bytes()).hexdigest())
        unidades.append({"acao": "descartar", "path": "scripts/ignorado.py", "antes": None, "motivo": "Coberto"})
        ficha = self.escrever("ficha.md", "```elpis-entrega-v1\n" + json.dumps(unidades) + "\n```")
        # O índice real da fixture já existe. O Worker só ganha escrita se o estado anterior confere.
        with self.assertRaisesRegex(ValueError, "criação já existe"):
            validador.conferir_ficha(self.raiz, ficha, "base", emitir_escopos=True)
        unidades[0].update(acao="atualizar", antes=hashlib.sha256((self.raiz/"kb/_index.yaml").read_bytes()).hexdigest())
        ficha.write_text("```elpis-entrega-v1\n" + json.dumps(unidades) + "\n```")
        self.assertEqual(json.loads(validador.conferir_ficha(self.raiz, ficha, "base", emitir_escopos=True)), caminhos)
        with self.assertRaisesRegex(ValueError, "README.md"):
            validador.escopos_de_criacao([u for u in unidades if u["path"] != "README.md"])
        for fora in ("scripts/*.py", ".codex/config.toml", "founder/decisao.md", "workflows/.estado/p.md"):
            with self.subTest(fora=fora), self.assertRaises(ValueError):
                validador.escopos_de_criacao([{"acao": "criar", "path": fora}])

    def test_base_exige_teste_de_script_novo(self):
        unidades = [{"acao": "criar", "path": "scripts/engenharia/novo.py", "contem": ["x"]}]
        ficha = self.escrever("ficha.md", "```elpis-entrega-v1\n" + json.dumps(unidades) + "\n```")
        with self.assertRaisesRegex(ValueError, "sem teste declarado"):
            validador.conferir_ficha(self.raiz, ficha, "base")
        unidades.append({"acao": "criar", "path": "scripts/engenharia/testes/novo-teste.py", "contem": ["x"]})
        ficha.write_text("```elpis-entrega-v1\n" + json.dumps(unidades) + "\n```")
        validador.conferir_ficha(self.raiz, ficha, "base")

    def test_rebasear_base_so_sem_entrega_parcial(self):
        hub = self.escrever("artefatos/hub.md", "versão da ficha")
        unidades = [{"acao": "atualizar", "path": "artefatos/hub.md",
                     "antes": hashlib.sha256(hub.read_bytes()).hexdigest(), "contem": ["entrega nova"]}]
        ficha = self.escrever("ficha.md", "texto\n```elpis-entrega-v1\n" + json.dumps(unidades) + "\n```\nfim\n")
        self.assertEqual(validador.rebasear_base(self.raiz, ficha), "base em dia")
        hub.write_text("versão alheia posterior")
        self.assertIn("rebase artefatos/hub.md", validador.rebasear_base(self.raiz, ficha))
        validador.conferir_ficha(self.raiz, ficha, "base")
        self.assertTrue(ficha.read_text().endswith("```\nfim\n"))
        hub.write_text("versão alheia com entrega nova")
        with self.assertRaisesRegex(ValueError, "parte da entrega"):
            validador.rebasear_base(self.raiz, ficha)

    def test_entrega_por_unidade_na_ficha_aprovada(self):
        antes = self.escrever("scripts/engenharia/ajustar.py", "antigo")
        novo = "artefatos/saida.md"
        atualizado = antes.relative_to(self.raiz).as_posix()
        unidades = [
            {"acao": "criar", "path": novo, "sha256": hashlib.sha256(b"pronto").hexdigest()},
            {"acao": "atualizar", "path": atualizado, "antes": hashlib.sha256(b"antigo").hexdigest(),
             "contem": ["resultado exigido"]},
            {"acao": "descartar", "path": "artefatos/dispensado.md", "antes": None, "motivo": "Já coberto."},
        ]
        ficha = self.escrever("ficha.md", "```elpis-entrega-v1\n" + json.dumps(unidades) + "\n```\n")

        def conferir(fase):
            return validador.conferir_ficha(self.raiz, ficha, fase)

        conferir("base")
        with self.assertRaisesRegex(ValueError, "SHA-256 aprovado"):
            validador.conferir_ficha(self.raiz, ficha, "base", "0" * 64)
        with self.assertRaisesRegex(ValueError, novo):
            conferir("entrega")
        self.escrever(novo, "pronto")
        with self.assertRaisesRegex(ValueError, "atualização sem mudança"):
            conferir("recibo")
        antes.write_text("mudança sem o critério")
        with self.assertRaisesRegex(ValueError, "critério de conteúdo 1 ausente"):
            conferir("recibo")
        antes.write_text("resultado exigido")
        recibo = conferir("recibo")
        self.assertIn(unidades[0]["sha256"], recibo)
        registro = self.escrever(validador.REGISTRO, recibo + "\n")
        self.assertEqual(conferir("entrega"), recibo)
        registro.write_text(recibo + "\n" + recibo)
        with self.assertRaisesRegex(ValueError, "recibo"):
            conferir("entrega")
        registro.write_text(recibo)
        antes.write_text("resultado exigido mas alterado depois do recibo")
        with self.assertRaisesRegex(ValueError, "divergente"):
            conferir("entrega")
        self.escrever("artefatos/dispensado.md", "fora do recorte")
        with self.assertRaisesRegex(ValueError, "descartado"):
            conferir("entrega")

    def test_ficha_recusa_linhas_ambiguas_ou_fora_da_raiz(self):
        un = {"acao": "criar", "path": "artefatos/nova.md", "contem": ["novo"]}
        def documento(unidades):
            return ("```elpis-entrega-v1\n" + json.dumps(unidades) + "\n```").encode()

        for bruto in [b"ficha anterior em prosa", documento([]), documento([un, un]),
                      documento([dict(un, path="../fora")]), documento([dict(un, contem=[])]),
                      documento([dict(un, acao="atualizar", antes="incerto")]),
                      documento([dict(un, path=validador.REGISTRO)]), documento([un])*2,
                      documento([un]).replace(b'"acao":', b'"acao":"descartar","acao":')]:
            with self.subTest(bruto=bruto), self.assertRaises(ValueError):
                validador.unidades_da_ficha(bruto)

    def test_conferencia_da_ativacao_por_rodada(self):
        esperada = dict(binding="servico-conta", principal="operador", alvo="conta",
                        runtime="codex", operacao="listar")
        observada = dict(esperada, resultado="VALIDADA", data="2026-01-10")
        ficha = self.escrever("ficha.json", json.dumps({"rodada": "a", "leituras": [esperada]}))
        recibo = self.raiz / "recibo.json"
        check = {"date": observada["data"], "result": "VALIDADA", "method": "leitura da conta"}
        binding = dict(id=esperada["binding"], ceiling="DENTRO", runtime=["codex"],
                       validated=observada["data"])
        binding["connection-check"] = check

        def registrar(linhas):
            recibo.write_text(json.dumps({"rodada": "a", "leituras": linhas}))
            check["receipt-sha256"] = hashlib.sha256(recibo.read_bytes()).hexdigest()

        def conferir(rodada="a"):
            validador.conferir_ativacao([binding], rodada, ficha, recibo)

        registrar([observada])
        conferir()
        with self.assertRaisesRegex(ValueError, "rodada"):
            conferir("b")
        recibo.write_bytes(recibo.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "hash"):
            conferir()
        for campo, valor in (("binding", "outro"), ("principal", "outro"), ("alvo", "outro"),
                             ("runtime", "outro"), ("operacao", "outra"), ("resultado", "RECUSADA"),
                             ("data", "2099-01-01")):
            with self.subTest(campo=campo):
                registrar([dict(observada, **{campo: valor})])
                with self.assertRaises(ValueError):
                    conferir()
        for linhas in ([], [observada, observada], [observada, dict(observada, alvo="extra")]):
            registrar(linhas)
            with self.assertRaises(ValueError):
                conferir()
        registrar([observada])
        binding["ceiling"] = "PENDENTE"
        with self.assertRaisesRegex(ValueError, "teto"):
            conferir()

    def test_capacidade_so_kb(self):
        self.kb()
        self.assertEqual(self.validar(), ([], []))

    def test_papel_novo_com_referencias_mutuas(self):
        self.agente(dependencies={"tasks": ["tasks/engenharia/ler-ativo.md", "tasks/engenharia/criar-ativo.md"]})
        self.task(requires_tasks=["tasks/engenharia/criar-ativo.md"])
        self.task("criar-ativo", requires_tasks=["tasks/engenharia/ler-ativo.md"])
        self.gerar()
        self.assertEqual(self.validar(), ([], []))

    def test_dono_lista_task_e_workflow(self):
        self.valido()
        self.agente(dependencies={"tasks": [], "workflows": [self.W]}, kb_domains=["teste"])
        self.erro("dono 'autor' não lista o ativo em dependencies.tasks")
        self.agente(dependencies={"tasks": [self.T]}, kb_domains=["teste"])
        self.erro("dono 'autor' não lista o ativo em dependencies.workflows")

    def test_coautor_nao_precisa_listar(self):
        self.valido()
        self.agente("revisor", dependencies={})
        self.gerar()
        self.mudar_task("agents", ["autor", "revisor"])
        self.assertEqual(self.validar(), ([], []))

    def test_referencia_quebrada(self):
        self.valido()
        self.mudar_task("requires_tasks", ["tasks/engenharia/inexistente.md"])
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
        self.agente(kb_domains=["futuro"], dependencies={"tasks": ["tasks/engenharia/ler-ativo.md"]})
        self.task(kb_domains=["futuro"])
        self.gerar()
        self.assertEqual(self.validar(), ([], []))

    def test_clarity_11(self):
        self.valido()
        self.escrever(self.WD, "| Clarity Score | **11**/15 |\n")
        self.erro("11/15 abaixo")

    def test_clarity_formatos(self):
        self.valido()
        for score in ("12/15", "**12**/15", "**12/15**", "15/15"):
            with self.subTest(score=score):
                self.escrever(self.WD, f"| **Clarity Score** | {score} |\n")
                self.assertEqual(self.validar(), ([], []))

    def test_kb_limites_do_registro(self):
        self.kb()
        indice = self.ler_yaml("kb/_index.yaml")
        indice["limits"]["quick_reference"] = 7
        self.yaml("kb/_index.yaml", indice)
        self.escrever("kb/engenharia/teste/quick-reference.md", "**Fonte**: fixture\n" + "linha\n" * 7)
        self.erro("8 linhas, limite 7")

    def test_kb_cada_limite_e_arquivos_sem_limite(self):
        self.kb()
        for tipo, rel, limite in (("quick_reference", "quick-reference.md", 100), ("concept", "concepts/um.md", 150), ("pattern", "patterns/um.md", 200)):
            with self.subTest(tipo=tipo):
                self.escrever(f"kb/engenharia/teste/{rel}", "**Fonte**: fixture\n" + "linha\n" * limite)
                self.erro(f"{limite + 1} linhas, limite {limite}")
                self.escrever(f"kb/engenharia/teste/{rel}", "**Fonte**: fixture\n")
        for rel in ("index.md", "references/um.md"):
            self.escrever(f"kb/engenharia/teste/{rel}", "linha\n" * 300)
        self.assertEqual(self.validar(), ([], []))

    def test_kb_fonte_e_referencia_quebradas(self):
        self.kb()
        self.escrever("kb/engenharia/teste/concepts/um.md", "# Sem fonte\n")
        self.erro("cabeçalho sem **Fonte**:")
        indice = self.ler_yaml("kb/_index.yaml")
        indice["domains"]["teste"]["references"] = [{"path": "references/ausente.md"}]
        self.yaml("kb/_index.yaml", indice)
        self.erro("ausente.md")

    def test_kb_fonte_em_blockquote_dos_moldes(self):
        self.kb()
        self.escrever("kb/engenharia/teste/quick-reference.md", "# Referência\n\n> **Fonte**: fixture\n\n## Conteúdo\n")
        self.assertEqual(self.validar(), ([], []))

    def test_integracao_nao_registrada(self):
        self.valido()
        self.mudar_task("integrations", ["inexistente"])
        self.erro("integração 'inexistente' não registrada")

    def test_integracao_exige_ceiling(self):
        self.valido()
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml", {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO}]})
        self.erro("integração 'servico' exige ceiling DENTRO, VIOLADO ou PENDENTE")

    def test_integracao_ceiling_sem_evidencia(self):
        self.valido()
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml",
                  {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "DENTRO"}]})
        self.erro("ceiling DENTRO exige ceiling_evidence")
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml",
                  {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "PENDENTE"}]})
        self.assertEqual(self.validar()[0], [])

    def test_integracao_exige_dono_e_steward(self):
        self.valido()
        for campo in DONO:
            item = {"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "PENDENTE"}
            del item[campo]
            self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml", {"integrations": [item]})
            self.erro(f"integração 'servico' exige {campo}")
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml",
                  {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "PENDENTE"}]})
        self.assertEqual(self.validar()[0], [])

    def test_integracao_usada_sem_declarar(self):
        self.valido()
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml",
                  {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "VIOLADO",
                                     "ceiling_evidence": "chave administrativa"},
                                    {"id": "cli", "tool_prefix": "servcli", **DONO, "ceiling": "VIOLADO",
                                     "ceiling_evidence": "chave administrativa"}]})
        p = self.raiz / self.T
        base = p.read_text(encoding="utf-8")
        for uso in ["\nChame mcp__servico__ler na prosa.\n",
                    "\n```bash\nservcli listar\n```\n",
                    "\nRode `servcli listar`.\n"]:
            p.write_text(base + uso, encoding="utf-8")
            erros, _ = self.validar()
            self.assertTrue(any("sem declará-la" in e for e in erros), (uso, erros))
            self.assertTrue(any("ceiling VIOLADO" in e for e in erros), (uso, erros))
        p.write_text(base + "\nA servcli não aparece como comando aqui.\n", encoding="utf-8")
        self.assertEqual(self.validar(), ([], []))

    def test_integracao_ceiling_violado_e_pendente(self):
        self.valido()
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml",
                  {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "VIOLADO",
                                     "ceiling_evidence": "chave administrativa"}]})
        self.assertEqual(self.validar(), ([], []))
        self.mudar_task("integrations", ["servico"])
        self.erro("integração 'servico' com ceiling VIOLADO")
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml",
                  {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "PENDENTE"}]})
        erros, avisos = self.validar()
        self.assertEqual(erros, [])
        self.assertTrue(any("ceiling PENDENTE" in a for a in avisos))

    def test_tools_avisos_e_inventario(self):
        self.valido()
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml", {"integrations": [{"id": "servico", "tool_prefix": "mcp__servico__", **DONO, "ceiling": "DENTRO", "ceiling_evidence": "scope de leitura"}]})
        p = self.raiz / self.T
        p.write_text(p.read_text(encoding="utf-8") + "\nUse `mcp__servico__ler` e `mcp__outro__ler`.\n", encoding="utf-8")
        erros, avisos = self.validar()
        self.assertTrue(any("sem declará-la" in e for e in erros), erros)
        self.assertEqual(len(avisos), 1)
        self.mudar_task("integrations", ["servico"])
        self.assertEqual(self.validar()[0], [])
        self.assertEqual(len(self.validar()[1]), 1)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            validador.listar(carregar(self.raiz))
        self.assertIn("[integração:servico]", saida.getvalue())

    def test_command_orfao_e_manual_preservado(self):
        self.valido()
        self.escrever(".claude/commands/task/orfao.md", MARCA)
        self.escrever(".claude/commands/wf/manual.md", "# Manual\n")
        self.erro("command gerado órfão")
        self.assertEqual(self.gerar(verificar=True, podar=True), 1)
        self.assertTrue((self.raiz / ".claude/commands/task/orfao.md").exists())
        self.gerar(podar=True)
        self.assertFalse((self.raiz / ".claude/commands/task/orfao.md").exists())
        self.assertEqual((self.raiz / ".claude/commands/wf/manual.md").read_text(), "# Manual\n")
        self.assertEqual(self.validar(), ([], []))

    def test_agente_sem_command(self):
        self.agente()
        self.erro("command '.claude/commands/agente/autor.md'")

    def test_moldes_e_fora_do_inventario_ignorados(self):
        for rel in (".claude/commands/avulso.md", ".claude/skills/ignorada/SKILL.md", "tasks/README.md", "tasks/engenharia/_ignorada.md", "tasks/_template/molde.md", "workflows/template/molde.yaml", ".codex/agents/invalido.toml"):
            self.escrever(rel, "Não é YAML nem ativo válido.")
        self.assertEqual(self.validar(), ([], []))
        self.assertEqual(carregar(self.raiz).ativos, [])

    def test_task_sem_command_e_geracao_idempotente(self):
        self.agente(dependencies={"tasks": ["tasks/engenharia/ler-ativo.md"]})
        self.task()
        self.assertEqual(self.gerar(), 0)
        self.assertFalse((self.raiz / ".claude/commands/task").exists())
        self.assertEqual(self.validar(), ([], []))
        antes = self.foto()
        self.assertEqual(self.gerar(), 0)
        self.assertEqual(self.foto(), antes)
        self.assertFalse((self.raiz / ".claude/commands/task").exists())

    def test_migracao_commands_task_preserva_fora_do_namespace(self):
        self.valido()
        legado = self.escrever(".claude/commands/task/ler-ativo.md", MARCA)
        avulso = self.escrever(".claude/commands/manual.md", "# Manual\n")
        self.erro("command gerado órfão")
        antes = self.foto()
        self.assertEqual(self.gerar(verificar=True, podar=True), 1)
        self.assertEqual(self.foto(), antes)
        self.assertEqual(self.gerar(podar=True), 0)
        self.assertFalse(legado.parent.exists())
        self.assertEqual(avulso.read_text(), "# Manual\n")
        self.assertEqual(self.validar(), ([], []))

    def test_executor_e_perfil_em_task_e_step(self):
        self.valido()
        for mudar in (self.mudar_task, self.mudar_step):
            for executor in ("worker", "chief"):
                mudar("executor", executor)
                for perfil in ("rapido", "padrao", "profundo", "macro"):
                    mudar("perfil", perfil)
                    self.assertEqual(self.validar(), ([], []))
            for valor in ("invalido", "", None, [], {}, True):
                mudar("executor", valor)
                self.erro("executor deve ser")
            mudar("executor", remover=True)
            self.erro("executor deve ser")
            for executor in ("worker", "chief"):
                mudar("executor", executor)
                for valor in ("invalido", "", None, [], {}, True):
                    mudar("perfil", valor)
                    self.erro("perfil deve ser")
                mudar("perfil", remover=True)
                self.erro("perfil deve ser")
                mudar("perfil", "rapido")
            mudar("executor", "human")
            self.erro("perfil só se aplica")
            mudar("perfil", remover=True)
            self.assertEqual(self.validar(), ([], []))
            mudar("executor", "worker")
            mudar("perfil", "rapido")

    def test_mecanismo_em_task_e_step(self):
        self.valido()
        self.escrever("scripts/engenharia/checar.py", "# fixture\n")
        (self.raiz / "scripts/engenharia/link.py").symlink_to("/tmp")
        for mudar in (self.mudar_task, self.mudar_step):
            for executor in ("worker", "chief", "human", "mecanismo"):
                mudar("executor", executor)
                if executor in ("human", "mecanismo"):
                    mudar("perfil", remover=True)
                else:
                    mudar("perfil", "padrao")
                mudar("mecanismo", "scripts/engenharia/checar.py")
                self.assertEqual(self.validar(), ([], []))
                for valor in ("scripts/ausente.py", "scripts/engenharia", "/tmp/fora.py",
                              "../fora.py", "scripts/engenharia/link.py", "", None, [], {}):
                    mudar("mecanismo", valor)
                    self.erro("mecanismo '")
                mudar("mecanismo", remover=True)
                if executor == "mecanismo":
                    self.erro("executor mecanismo exige mecanismo")
                else:
                    self.assertEqual(self.validar(), ([], []))
            mudar("executor", "worker")
            mudar("perfil", "rapido")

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

    def test_write_exige_secoes_e_action_contract(self):
        self.valido()
        self.mudar_task("effect", "write")
        for secao in ("## Entradas", "## Pré-condições", "## Action Contract"):
            self.erro(secao)
        p = self.raiz / self.T
        base = p.read_text()
        p.write_text(base + ACTION)
        self.assertEqual(self.validar(), ([], []))
        for antes, depois, trecho in (
            ("- **Audit:** commit\n", "", "sem o campo 'Audit'"),
            ("  de ausente para v1\n", "", None),
            ("- **Risk tier:** LOW", "- **Risk tier:** baixo", "'Risk tier' deve começar por LOW"),
            ("escrita de engenharia", "Ontology Action", "'Natureza' deve começar por"),
        ):
            with self.subTest(trecho=trecho or antes):
                p.write_text(base + ACTION.replace(antes, depois))
                if trecho:
                    self.erro(trecho)
                else:
                    self.assertEqual(self.validar(), ([], []))

    def test_contrato_so_no_markdown_efetivo(self):
        self.valido()
        self.mudar_task("effect", "write")
        p = self.raiz / self.T
        base = p.read_text()
        cercado = ACTION.replace("## Action Contract\n\n", "## Action Contract\n\n```text\n## Exemplo\n```\n\n")
        p.write_text(base + cercado)
        self.assertEqual(self.validar(), ([], []))
        for nome, corpo in (
            ("cerca", ACTION.replace("## Action Contract\n\n", "```markdown\n## Action Contract\n\n") + "```\n"),
            ("til", ACTION.replace("## Action Contract\n\n", "~~~\n## Action Contract\n\n") + "~~~\n"),
            ("comentário", ACTION.replace("## Action Contract\n\n", "<!--\n## Action Contract\n\n") + "-->\n"),
        ):
            with self.subTest(nome=nome):
                p.write_text(base + corpo)
                self.erro("falta a seção '## Action Contract'")
        p.write_text(base + ACTION.replace("- **Audit:** commit\n", "- **Audit:**\n```\ncommit\n```\n"))
        self.erro("sem o campo 'Audit'")
        p.write_text(base + ACTION.replace("- **Audit:** commit\n", "- **Audit:**\n\n  commit\n"))
        self.erro("sem o campo 'Audit'")
        p.write_text(base + ACTION.replace("- **Risk tier:** LOW", "- **Risk tier:** LOWER"))
        self.erro("'Risk tier' deve começar por LOW")

    def test_read_nao_tem_action_contract(self):
        self.valido()
        p = self.raiz / self.T
        p.write_text(p.read_text() + ACTION)
        self.erro("task read não tem Action Contract")

    def test_agente_exige_envelope_de_authority(self):
        self.valido()
        p = self.raiz / ".claude/agents/autor.md"
        com = p.read_text()
        p.write_text(com.replace(ENVELOPE, ""))
        self.erro("falta a seção '## Envelope de authority'")
        p.write_text(com.replace("- **Credencial:** a da sessão.\n", ""))
        self.erro("Envelope de authority sem o campo 'Credencial'")
        p.write_text(com.replace("DENTRO: só leitura", "talvez"))
        self.erro("'Ceiling' deve começar por DENTRO | VIOLADO | PENDENTE")

    def test_inline_e_return_to(self):
        self.valido()
        dados = self.ler_yaml(self.W)
        dados["steps"] = [{"id": "um", "agent": "autor", "inline": True, "does": "Ler.", "executor": "worker", "perfil": "rapido", "gate": "Leu.", "on_fail": "return_to:um"}]
        self.yaml(self.W, dados)
        self.assertEqual(self.validar(), ([], []))
        self.mudar_step("on_fail", "return_to:ausente")
        self.erro("step de retorno inexistente")

    def test_handoff_contratos(self):
        self.valido()
        self.agente(dependencies={"tasks": [self.T], "workflows": [self.W, "workflows/engenharia/teste/outro.yaml"]}, kb_domains=["teste"])
        self.workflow("outro", sub="teste", passo=self.T)
        dados = self.ler_yaml(self.W)
        dados["handoffs"] = [{"to": "outro", "contract": "HC-001"}]
        self.yaml(self.W, dados)
        contrato = {"id": "HC-001", "from_workflow": "revisar", "to_workflow": "outro"}
        self.yaml("artefatos/contracts/WORKFLOW_CONTRACTS.yaml", {"handoffs": {"contracts": [contrato]}})
        self.gerar()
        self.assertEqual(self.validar(), ([], []))
        self.yaml("artefatos/contracts/WORKFLOW_CONTRACTS.yaml", {"handoffs": {"contracts": [{**contrato, "to_workflow": "revisar"}]}})
        self.erro("contrato 'HC-001' não liga revisar → outro")
        self.yaml("artefatos/contracts/WORKFLOW_CONTRACTS.yaml", {"handoffs": {"contracts": [{**contrato, "to_workflow": "revisar"}, contrato]}})
        self.erro("id de contrato duplicado 'HC-001'")
        dados["handoffs"] = [{"to": "ausente", "contract": "HC-002"}]
        self.yaml(self.W, dados)
        self.erro("handoff para workflow inexistente")
        self.erro("contrato 'HC-002'")

    def test_indice_lista_handoffs(self):
        self.valido()
        self.subtopico("campo", "entrega", "Entrega")
        self.agente(dependencies={"tasks": [self.T], "workflows": [self.W, "workflows/campo/entrega/receber.yaml"]}, kb_domains=["teste"])
        self.workflow("receber", topico="campo", sub="entrega", passo=self.T)
        readme = self.escrever("README.md", gerador.INICIO + "\n" + gerador.FIM + "\n")
        self.assertEqual(self.gerar(), 0)
        self.assertIn("## Handoffs\n\nNenhum handoff entre Execution Workflows declarado.\n", readme.read_text())
        dados = self.ler_yaml(self.W)
        dados["handoffs"] = [{"to": "receber", "contract": "HC-001"}, {"to": ["lista"], "contract": "HC-X"}]
        self.yaml(self.W, dados)
        self.assertEqual(self.gerar(), 0)
        self.assertIn("## Handoffs\n\n- `/wf:revisar` · Engenharia › Teste → `/wf:receber` · Campo › Entrega — `HC-001`\n"
                      "- `/wf:revisar` · Engenharia › Teste → handoff inválido (veja o validador)\n\n## Conhecimento",
                      readme.read_text())

    def test_resume_fora_do_diretorio(self):
        self.valido()
        for caminho in ("outro/estado.json", "workflows/.estado/../fora.json", "/tmp/fora.json", "workflows/.estado"):
            with self.subTest(caminho=caminho):
                dados = self.ler_yaml(self.W)
                dados["resume"] = {"state_file": caminho}
                self.yaml(self.W, dados)
                self.erro("resume.state_file inválido")

    def test_yaml_completo_e_multiline(self):
        self.agente()
        p = self.raiz / ".claude/agents/autor.md"
        p.write_text("<!-- molde -->\n---\nname: autor\ndescription: >-\n  Primeira linha\n  e segunda.\nversion: v1\nkb_domains: []\ndependencies:\n  tasks: []\n---\n# Autor\n" + ENVELOPE, encoding="utf-8")
        self.gerar()
        self.assertEqual(carregar(self.raiz).agentes[0].meta["description"], "Primeira linha e segunda.")
        self.assertEqual(self.validar(), ([], []))

    def test_yaml_invalido_sem_traceback_nem_poda(self):
        self.escrever("tasks/engenharia/quebrada.md", "---\nid: [\n---\n")
        orfao = self.escrever(".claude/commands/task/orfao.md", MARCA)
        self.erro("leitura inválida")
        self.assertEqual(self.gerar(podar=True), 1)
        self.assertTrue(orfao.exists())

    def test_tipos_incorretos_reportam_erros(self):
        self.valido()
        for campo in ("agents", "kb_domains", "requires_tasks", "integrations"):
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

    def test_indice_e_greeting_compartilham_capacidades(self):
        self.agente(dependencies={"tasks": ["tasks/campo/segunda.md", "tasks/engenharia/primeira.md"],
                                  "workflows": ["workflows/engenharia/revisar.yaml"]})
        self.agente("zeta")
        self.task("primeira", integrations=["canal", "sem-rotulo"])
        self.task("segunda", topico="campo", corpo="# Segunda task\n")
        self.task("solta", corpo="# Task solta\n")
        self.workflow(name="Revisão completa", integrations=["canal"])
        self.yaml("artefatos/contracts/INTEGRATION_CONTRACTS.yaml", {
            "integrations": [{"id": "canal", "name": "Canal de teste"},
                             {"id": "sem-rotulo"}],
        })
        self.kb()
        kb = self.ler_yaml("kb/_index.yaml")
        kb["domains"]["teste"]["name"] = "Base de teste"
        kb["domains"]["outro"] = {"path": "campo/outro", "name": "Base de campo"}
        self.yaml("kb/_index.yaml", kb)
        self.subtopico("campo", "outro")
        self.escrever("scripts/engenharia/executar.py",
                      '\"\"\"Executa o teste.\nSegunda linha.\"\"\"\nif __name__ == "__main__":\n    pass\n')
        self.escrever("scripts/campo/operar.py",
                      '\"\"\"Opera no campo.\"\"\"\nif __name__ == "__main__":\n    pass\n')
        self.escrever("scripts/engenharia/modulo.py", '\"\"\"Módulo importado.\"\"\"\n')
        self.escrever("scripts/engenharia/falso.py", '# if __name__ == "__main__":\n')
        self.escrever("scripts/engenharia/testes/teste.py", 'if __name__ == "__main__":\n    pass\n')
        readme = self.escrever("README.md", "# Início\n\n" + gerador.INICIO + "\nvelho\n" + gerador.FIM + "\n\nFim preservado.\n")
        linhas = [
            "- `/wf:revisar` — Revisão completa · Engenharia · Canal de teste",
            "- `tasks/campo/segunda.md` — Segunda task · Campo",
            "- `tasks/engenharia/primeira.md` — Ler ativo · Engenharia · Canal de teste · sem-rotulo",
        ]
        self.assertEqual(self.gerar(), 0)
        texto = readme.read_text()
        self.assertTrue(texto.startswith("# Início\n\n"))
        self.assertTrue(texto.endswith("\n\nFim preservado.\n"))
        self.assertIn("### autor — `/agente:autor`\n\n" + "\n".join(linhas), texto)
        self.assertLess(texto.index("/agente:autor"), texto.index("/agente:zeta"))
        self.assertIn("### Sem agente dono\n\n- `tasks/engenharia/solta.md` — Task solta · Engenharia", texto)
        self.assertIn("## Handoffs\n\nNenhum handoff entre Execution Workflows declarado.\n\n## Conhecimento", texto)
        self.assertIn("## Conhecimento\n\n### Engenharia\n\n- `kb/engenharia/teste/` — Base de teste", texto)
        self.assertIn("### Campo\n\n- `kb/campo/outro/` — Base de campo", texto)
        self.assertIn("## Scripts\n\n### Engenharia\n\n- `scripts/engenharia/executar.py` — Executa o teste.", texto)
        self.assertIn("- `scripts/campo/operar.py` — Opera no campo.", texto)
        for fora in ("modulo.py", "falso.py", "testes/teste.py", "Segunda linha."):
            self.assertNotIn(fora, texto)
        command = (self.raiz / ".claude/commands/agente/autor.md").read_text()
        self.assertIn("apresente-se em uma frase (o papel e o que entrega)", command)
        self.assertIn("\n".join(linhas), command)
        self.assertIn("(nenhuma task ou workflow ainda)",
                      (self.raiz / ".claude/commands/agente/zeta.md").read_text())
        self.assertEqual(self.gerar(verificar=True), 0)

    def test_readme_verificar_planeja_sem_escrever(self):
        self.agente()
        self.assertEqual(self.gerar(), 0)
        readme = self.escrever("README.md", gerador.INICIO + "\n" + gerador.FIM + "\n")
        antes = self.foto()
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.assertEqual(gerador.sincronizar(self.raiz, verificar=True), 1)
        self.assertIn("atualizar README.md (índice de ativos)", saida.getvalue())
        self.assertEqual(self.foto(), antes)
        self.assertEqual(self.gerar(), 0)
        self.assertIn("## Ativos por agente", readme.read_text())
        self.assertEqual(self.gerar(verificar=True), 0)

    def test_readme_marcadores_ausentes_ou_invertidos(self):
        self.agente()
        self.assertEqual(self.gerar(), 0)
        self.assertFalse((self.raiz / "README.md").exists())
        for texto in ("# Manual\n", gerador.INICIO, gerador.FIM,
                      gerador.FIM + "\n" + gerador.INICIO):
            with self.subTest(texto=texto):
                readme = self.escrever("README.md", texto)
                self.assertEqual(self.gerar(verificar=True), 0)
                self.assertEqual(self.gerar(), 0)
                self.assertEqual(readme.read_text(), texto)

    def test_falha_no_indice_nao_escreve_commands(self):
        self.agente()
        self.escrever("README.md", gerador.INICIO + "\n" + gerador.FIM)
        self.escrever("scripts/engenharia/invalido.py", "if :\n")
        antes = self.foto()
        self.assertEqual(self.gerar(), 1)
        self.assertEqual(self.foto(), antes)

    def foto(self):
        return {p.relative_to(self.raiz).as_posix(): p.read_bytes() if p.is_file() else None
                for p in self.raiz.rglob("*")}

    def recusar_inventario(self, trecho):
        # Uma falha deve impedir criação, atualização e poda, inclusive no modo real.
        self.escrever(".claude/commands/task/orfao.md", MARCA_ANTIGA)
        self.escrever(".claude/commands/agente/autor.md", MARCA_ANTIGA + "\nantigo\n")
        self.escrever("README.md", gerador.INICIO + "\n" + gerador.FIM + "\n")
        antes = self.foto()
        inv = carregar(self.raiz)
        self.assertTrue(any(trecho in e for e in inv.erros), inv.erros)
        self.erro(trecho)
        for opcoes in ({}, {"podar": True}, {"verificar": True, "podar": True}):
            with self.subTest(opcoes=opcoes):
                self.assertEqual(self.gerar(**opcoes), 1)
                self.assertEqual(self.foto(), antes)

    def test_raiz_e_conversor_apos_mudanca(self):
        self.assertEqual(RAIZ, Path(__file__).resolve().parents[3])
        self.assertEqual(SCRIPTS, RAIZ / "scripts/engenharia")
        self.assertTrue(CONVERSOR.is_file())

    def test_topicos_ausente(self):
        p = self.raiz / "artefatos/topicos.yaml"
        p.rename(p.with_suffix(".ausente"))
        self.recusar_inventario("artefatos/topicos.yaml: leitura inválida")

    def test_topicos_yaml_e_schema_invalidos(self):
        invalidos = ("topicos: [", "- lista", "{}", "topicos: []",
                     "topicos: {Engenharia: {}}", "topicos: {engenharia: []}",
                     "topicos: {engenharia: {nome: E, escopo: '', fontes: []}}",
                     "topicos: {engenharia: {nome: E, escopo: E, fontes: texto}}",
                     "topicos: {engenharia: {nome: E, escopo: E, fontes: [null]}}")
        for conteudo in invalidos:
            with self.subTest(conteudo=conteudo):
                self.escrever("artefatos/topicos.yaml", conteudo)
                self.recusar_inventario("artefatos/topicos.yaml")

    def test_ativos_na_raiz_recusados(self):
        self.valido()
        for origem, destino in ((self.T, "tasks/ler-ativo.md"),
                                (self.W, "workflows/revisar.yaml")):
            with self.subTest(destino=destino):
                self.escrever(destino, (self.raiz / origem).read_text())
                self.recusar_inventario(f"{destino}: ativo na raiz")

    def test_ativos_em_topico_nao_registrado(self):
        self.valido()
        self.task("outra", topico="desconhecido")
        self.workflow("outro", topico="desconhecido")
        for path in ("tasks/desconhecido/outra.md", "workflows/desconhecido/outro.yaml"):
            self.recusar_inventario(f"{path}: tópico 'desconhecido' não registrado")

    def test_ativos_em_nivel_profundo(self):
        self.valido()
        for origem, destino in ((self.T, "tasks/engenharia/teste/sub/ler-ativo.md"),
                                (self.W, "workflows/engenharia/teste/sub/revisar.yaml")):
            with self.subTest(destino=destino):
                self.escrever(destino, (self.raiz / origem).read_text())
                self.recusar_inventario(f"{destino}: nível profundo")

    def test_pasta_de_subtopico_nao_registrado(self):
        self.valido()
        self.subtopico("campo", "fora")
        for origem, destino in ((self.T, "tasks/engenharia/fora/ler-ativo.md"),
                                (self.W, "workflows/engenharia/sub/revisar.yaml")):
            with self.subTest(destino=destino):
                self.escrever(destino, (self.raiz / origem).read_text())
                pasta = destino.split("/")[2]
                self.recusar_inventario(f"{destino}: subtópico '{pasta}' não registrado em 'engenharia'")
                (self.raiz / destino).unlink()

    def test_yaml_dentro_de_define_recusado(self):
        self.valido()
        for path in ("workflows/engenharia/define/erro.yaml", "workflows/engenharia/define/sub/erro.yaml"):
            with self.subTest(path=path):
                self.escrever(path, "id: erro\n")
                self.recusar_inventario(f"{path}: .yaml dentro de define/")

    def test_ids_duplicados_recusados_sem_mutacao(self):
        self.valido()
        for tipo, caminhos in (("task", ("tasks/campo/ler-ativo.md", self.T)),
                               ("workflow", ("workflows/campo/revisar.yaml", self.W))):
            with self.subTest(tipo=tipo):
                if tipo == "task":
                    self.task(topico="campo")
                else:
                    self.workflow(topico="campo")
                erros = carregar(self.raiz).erros
                self.assertTrue(any(f"id de {tipo} duplicado" in e and all(p in e for p in caminhos)
                                    for e in erros), erros)
                self.recusar_inventario(f"id de {tipo} duplicado")
                # Mantém cada colisão isolada para provar o bloqueio dos dois tipos.
                p = self.raiz / caminhos[0]
                p.rename(p.with_suffix(".inativo"))

    def test_ids_iguais_de_tipos_distintos(self):
        self.valido()
        self.task("revisar", sub="teste")
        self.agente(dependencies={"tasks": [self.T, "tasks/engenharia/teste/revisar.md"],
                                  "workflows": [self.W]})
        self.assertEqual(self.gerar(), 0)
        self.assertEqual(self.validar(), ([], []))

    def test_topicos_distintos_e_commands_flat(self):
        self.valido()
        self.task("outra", topico="campo", requires_tasks=[self.T])
        self.workflow("outro", topico="campo", passo=self.T)
        self.agente(dependencies={"tasks": [self.T, "tasks/campo/outra.md"],
                                  "workflows": [self.W, "workflows/campo/outro.yaml"]})
        self.assertEqual(self.gerar(), 0)
        self.assertEqual(self.validar(), ([], []))
        for command, ref in (("agente/autor", "tasks/campo/outra.md"),
                             ("wf/outro", "workflows/campo/outro.yaml")):
            self.assertIn(f"`{ref}`", (self.raiz / f".claude/commands/{command}.md").read_text())
        self.assertFalse((self.raiz / ".claude/commands/task").exists())

    def test_dependencias_exigem_layout_e_topico(self):
        self.valido()
        for campo, pasta, ext in (("tasks", "tasks", "md"), ("workflows", "workflows", "yaml")):
            casos = ((f"{pasta}/ativo.{ext}", " deve usar"),
                     (f"{pasta}/engenharia/teste/sub/ativo.{ext}", " deve usar"),
                     (f"{pasta}/engenharia/../ativo.{ext}", " deve usar"),
                     (f"{pasta}/desconhecido/ativo.{ext}", ": tópico 'desconhecido' não registrado"),
                     (f"{pasta}/engenharia/sub/ativo.{ext}", ": subtópico 'sub' não registrado em 'engenharia'"))
            for ref, mensagem in casos:
                with self.subTest(campo=campo, ref=ref):
                    self.agente(dependencies={campo: [ref]})
                    self.erro(f"dependencies.{campo}{mensagem}")

    def test_requires_tasks_e_step_exigem_layout_e_topico(self):
        self.valido()
        casos = (("tasks/ler-ativo.md", " deve usar"),
                 ("tasks/engenharia/teste/sub/ler-ativo.md", " deve usar"),
                 ("tasks/engenharia/ler-ativo.yaml", " deve usar"),
                 ("tasks/engenharia/../ler-ativo.md", " deve usar"),
                 ("tasks/desconhecido/ler-ativo.md", ": tópico 'desconhecido' não registrado"),
                 ("tasks/engenharia/sub/ler-ativo.md", ": subtópico 'sub' não registrado em 'engenharia'"))
        for ref, mensagem in casos:
            with self.subTest(ref=ref):
                self.mudar_task("requires_tasks", [ref])
                self.mudar_step("task", ref)
                self.erro(f"requires_tasks{mensagem}")
                self.erro(f"steps[0].task{mensagem}")

    def test_define_mesmo_topico_e_id(self):
        self.valido()
        for ref in ("workflows/campo/define/revisar.md", "workflows/engenharia/define/revisar.md",
                    "workflows/engenharia/teste/define/outro.md", "workflows/define/revisar.md",
                    "workflows/engenharia/teste/define/sub/revisar.md"):
            with self.subTest(ref=ref):
                self.escrever(ref, "| Clarity Score | 15/15 |\n")
                dados = self.ler_yaml(self.W)
                dados["define_ref"] = ref
                self.yaml(self.W, dados)
                self.erro(f"define_ref deve ser '{self.WD}' (mesma pasta e id do workflow)")

    def test_kb_path_exige_topico_e_um_dominio(self):
        self.kb()
        for path in ("teste/", "engenharia/", "engenharia/teste/sub/", "/engenharia/teste/",
                     "engenharia/../teste/", "desconhecido/teste/"):
            with self.subTest(path=path):
                indice = self.ler_yaml("kb/_index.yaml")
                indice["domains"]["teste"]["path"] = path
                self.yaml("kb/_index.yaml", indice)
                mensagem = ": tópico 'desconhecido' não registrado" if "desconhecido" in path else " deve usar"
                self.erro(f"teste.path{mensagem}")

    def test_kb_path_barra_final_opcional(self):
        self.kb()
        for path in ("engenharia/teste", "engenharia/teste/"):
            with self.subTest(path=path):
                indice = self.ler_yaml("kb/_index.yaml")
                indice["domains"]["teste"]["path"] = path
                self.yaml("kb/_index.yaml", indice)
                self.assertEqual(self.validar(), ([], []))

    def test_subtopicos_schema_invalido(self):
        base = "topicos: {engenharia: {nome: E, escopo: E, fontes: [], subtopicos: %s}}"
        for valor in ("[]", "{Teste: {nome: T, escopo: T, fontes: []}}",
                      "{teste: []}", "{teste: {nome: T, escopo: '', fontes: []}}",
                      "{teste: {nome: T, escopo: T, fontes: texto}}"):
            with self.subTest(valor=valor):
                self.escrever("artefatos/topicos.yaml", base % valor)
                self.recusar_inventario("artefatos/topicos.yaml")

    def test_subtopico_repetido_entre_topicos(self):
        self.subtopico("engenharia", "comum")
        self.subtopico("campo", "comum")
        self.recusar_inventario("subtópico 'comum' repetido em 'engenharia' e 'campo'")

    def test_campo_subtopico_recusado(self):
        # A pasta é a fonte do subtópico; o campo criaria uma segunda fonte.
        self.valido()
        self.mudar_task("subtopico", "teste")
        self.erro(f"{self.T}: campo subtopico não é usado: o subtópico vem da pasta")
        dados = self.ler_yaml(self.W)
        dados["subtopico"] = "teste"
        self.yaml(self.W, dados)
        self.erro(f"{self.W}: campo subtopico não é usado")

    def test_sem_subtopico_avisa_so_onde_ha_registro(self):
        self.valido()
        self.task("solta")
        self.task("outra", topico="campo")
        self.agente(dependencies={"tasks": [self.T, "tasks/engenharia/solta.md", "tasks/campo/outra.md"],
                                  "workflows": [self.W]})
        self.gerar()
        erros, avisos = self.validar()
        self.assertEqual(erros, [])
        self.assertEqual(avisos, ["tasks/engenharia/solta.md: sem subtópico em 'engenharia'"])
        self.workflow("solto", passo=self.T)
        self.agente(dependencies={"tasks": [self.T], "workflows": [self.W, "workflows/engenharia/solto.yaml"]})
        (self.raiz / "tasks/engenharia/solta.md").unlink()
        (self.raiz / "tasks/campo/outra.md").unlink()
        self.gerar(podar=True)
        self.assertEqual(self.validar()[1], ["workflows/engenharia/solto.yaml: sem subtópico em 'engenharia'"])

    def test_kb_dominio_e_o_subtopico(self):
        self.kb()
        indice = self.ler_yaml("kb/_index.yaml")
        indice["domains"]["teste"]["path"] = "campo/teste"
        self.yaml("kb/_index.yaml", indice)
        self.erro("teste.path: 'teste' não é subtópico registrado de 'campo'")
        indice["domains"] = {"outro": {**indice["domains"]["teste"], "path": "engenharia/teste"}}
        self.yaml("kb/_index.yaml", indice)
        self.erro("outro: o id do domínio deve ser o subtópico 'teste'")

    def test_indice_mostra_subtopico(self):
        self.valido()
        self.subtopico("engenharia", "teste", "Base de teste")
        self.escrever("README.md", gerador.INICIO + "\n" + gerador.FIM + "\n")
        self.assertEqual(self.gerar(), 0)
        for esperado in ("- `tasks/engenharia/teste/ler-ativo.md` — Ler ativo · Engenharia › Base de teste",
                         "- `/wf:revisar` — revisar · Engenharia › Base de teste"):
            self.assertIn(esperado, (self.raiz / "README.md").read_text())
            self.assertIn(esperado, (self.raiz / ".claude/commands/agente/autor.md").read_text())
        resultado = subprocess.run([sys.executable, "-B", str(SCRIPTS / "validar-ativos.py"),
                                    "--raiz", str(self.raiz), "--listar"], text=True, capture_output=True)
        self.assertIn("task por referência [subtópico:teste]", resultado.stdout)

    def test_kb_pasta_nao_registrada(self):
        for nome in ("solta", "_outra", ".oculta"):
            with self.subTest(nome=nome):
                (self.raiz / "kb" / nome).mkdir()
                self.erro(f"kb/{nome}: pasta não é tópico registrado")

    def test_scripts_na_raiz(self):
        for nome in ("solto.py", "solto.sh", "_solto.py", ".solto.sh"):
            with self.subTest(nome=nome):
                self.escrever(f"scripts/{nome}", "# fixture\n")
                self.erro(f"scripts/{nome}: script na raiz")

    def test_scripts_pasta_nao_registrada(self):
        (self.raiz / "scripts/solta").mkdir(parents=True)
        self.erro("scripts/solta: pasta de scripts não é tópico registrado")

    def test_moldes_reservados_e_define_ignorados(self):
        paths = ("tasks/_template/molde.md", "tasks/.estado/erro.md", "tasks/_ignorada.md",
                 "tasks/engenharia/_molde.md", "tasks/engenharia/.rascunho.md", "tasks/engenharia/README.md",
                 "tasks/engenharia/_reserva/sub/erro.md", "tasks/engenharia/.reserva/sub/erro.md",
                 "workflows/template/sub/erro.yaml", "workflows/_molde.yaml", "workflows/.estado/erro.yaml",
                 "workflows/engenharia/_molde.yaml", "workflows/engenharia/.rascunho.yaml",
                 "workflows/engenharia/_reserva/erro.yaml", "workflows/engenharia/define/solto.md",
                 "kb/_template/erro.md", "scripts/_template/erro.py", "scripts/.cache/erro.sh",
                 "scripts/__pycache__/erro.py", "scripts/engenharia/testes/erro.py",
                 ".claude/agents/_molde.md", ".claude/agents/.rascunho.md",
                 ".claude/agents/README.md", ".claude/agents/sub/erro.md")
        for path in paths:
            self.escrever(path, "Não é YAML nem ativo válido.")
        self.assertEqual(carregar(self.raiz).ativos, [])
        self.assertEqual(self.validar(), ([], []))
        self.assertEqual(self.gerar(), 0)

    def test_estado_runtime_sem_topico(self):
        self.valido()
        self.assertFalse((self.raiz / "workflows/.estado/revisar.json").exists())
        self.assertEqual(self.validar(), ([], []))
        dados = self.ler_yaml(self.W)
        dados["resume"]["state_file"] = "workflows/engenharia/.estado/revisar.json"
        self.yaml(self.W, dados)
        self.erro("resume.state_file inválido")

    def test_marcas_antigas_migram_e_orfaos_continuam_detectados(self):
        self.valido()
        p = self.raiz / ".claude/commands/agente/autor.md"
        antigo = p.read_text().replace(MARCA, MARCA_ANTIGA)
        p.write_text(antigo)
        self.assertEqual(self.gerar(verificar=True), 1)
        self.assertEqual(p.read_text(), antigo)
        self.assertEqual(self.gerar(), 0)
        self.assertIn(MARCA, p.read_text())
        self.assertNotIn(MARCA_ANTIGA, p.read_text())
        orfao = self.escrever(".claude/commands/task/antigo.md", MARCA_ANTIGA)
        self.erro("command gerado órfão")
        self.assertEqual(self.gerar(podar=True), 0)
        self.assertFalse(orfao.exists())


class LeituraCoberturaTeste(unittest.TestCase):
    def test_cada_erro_de_cobertura_isoladamente(self):
        fonte = "# F-GA-99-01 · Finding\n"
        item = "- F-GA-99-01 · finding → kb/um.md · pendente\n"
        casos = [
            (fonte, "", "F-GA-99-01", "sem item no mapa"),
            (fonte, item * 2, "F-GA-99-01", "mais de um item"),
            (fonte, item + "- CT-GA-999 · contradição → kb/um.md · pendente\n",
             "CT-GA-999", "não definido na fonte"),
            (fonte, item.replace("kb/um.md", "kb/ausente.md"), "F-GA-99-01", "inexistente"),
            (fonte, item.replace("kb/um.md", "kb/vazio.md"), "F-GA-99-01", "não contém"),
            (fonte + "## Handoffs\n- **DR-98/99:** Outro\n", item,
             "DR-98/99", "handoff da fonte sem item"),
            (fonte, "- F-GA-99-01 · finding → pendente · canon\n", "F-GA-99-01", "sem destino"),
        ]
        with tempfile.TemporaryDirectory(prefix="elpis-erros-cobertura-") as tmp:
            raiz = Path(tmp)
            (raiz / "kb").mkdir()
            (raiz / "kb/um.md").write_text("F-GA-99-01 CT-GA-999", encoding="utf-8")
            (raiz / "kb/vazio.md").write_text("Sem referências.", encoding="utf-8")
            for src, mapa, ident, mensagem in casos:
                with self.subTest(mensagem=mensagem):
                    erros, _ = cobertura.conferir(src, mapa, raiz)
                    self.assertEqual(len(erros), 1, erros)
                    self.assertIn(ident, erros[0])
                    self.assertIn(mensagem, erros[0])

    def test_destino_fora_da_raiz_e_symlink(self):
        with tempfile.TemporaryDirectory(prefix="elpis-limites-cobertura-") as tmp:
            base = Path(tmp)
            raiz = base / "elpis"
            (raiz / "kb").mkdir(parents=True)
            externo = base / "externo.md"
            externo.write_text("F-GA-99-01", encoding="utf-8")
            (raiz / "kb/link.md").symlink_to(externo)
            for path in ("kb/../../externo.md", "kb/link.md"):
                with self.subTest(path=path):
                    erros, _ = cobertura.conferir("# F-GA-99-01 · Finding",
                        f"- F-GA-99-01 · finding → {path} · canon", raiz)
                    self.assertEqual(len(erros), 1, erros)
                    self.assertIn("fora da raiz", erros[0])

    def test_cli_cobertura_sucesso_e_falha_de_leitura(self):
        with tempfile.TemporaryDirectory(prefix="elpis-cli-cobertura-") as tmp:
            raiz = Path(tmp)
            (raiz / "kb").mkdir()
            for nome in ("um.md", "dois.md"):
                (raiz / "kb" / nome).write_text("F-GA-99-01", encoding="utf-8")
            fonte = raiz / "fonte.md"
            fonte.write_text("# F-GA-99-01 · Finding\n## Handoffs\n- **DR-98/99:** Próximo\n", encoding="utf-8")
            mapa = raiz / "mapa.md"
            mapa.write_text("- F-GA-99-01 · finding → `kb/um.md` (via nota),\n"
                            "  kb/dois.md · canon\n- handoff DR-98/99 · recebido\n", encoding="utf-8")
            comando = [sys.executable, "-B", str(SCRIPTS / "verificar-cobertura.py"),
                       "--fonte", str(fonte), "--mapa", str(mapa), "--raiz", str(raiz)]
            antes = {p: p.read_bytes() for p in raiz.rglob("*") if p.is_file()}
            resultado = subprocess.run(comando, text=True, capture_output=True)
            self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
            self.assertIn("1 IDs (F: 1); 1 handoffs; 2 destinos conferidos; 0 erro(s)", resultado.stdout)
            self.assertEqual({p: p.read_bytes() for p in raiz.rglob("*") if p.is_file()}, antes)
            comando[comando.index("--fonte") + 1] = str(raiz / "ausente.md")
            resultado = subprocess.run(comando, text=True, capture_output=True)
            self.assertEqual(resultado.returncode, 1)
            self.assertNotIn("Traceback", resultado.stderr)
            self.assertIn("1 erro(s)", resultado.stdout)

    def test_series_e_decoracao_sem_referencias(self):
        ids, handoffs = cobertura.ler_fonte('''# DR-99 · Documento fictício
- <span color="green">**F-GA-99-01 · Finding**</span>
**CT-GA-999 · Contradição**
2. GP-GA-999 · Lacuna
## MC-99-001 · Mecanismo
## MAP-GA-CC-Z · Mapa
## WI-GA-99 · Watch item
# CT-GC-99 · Título da série, sem item
- **CT-GC-99-01 · Contradição comercial**
Prosa cita F-GA-99-02 · mas não o define.
- Texto que referencia DC-GA-999 · também não define.
<!--
## PG-GA-99-01 · Comentário
-->
```markdown
## HP-GA-999 · Código
```
    **HP-GA-998 · Código indentado**
''')
        self.assertEqual(ids, {"F-GA-99-01", "CT-GA-999", "GP-GA-999", "MC-99-001",
                               "MAP-GA-CC-Z", "WI-GA-99", "CT-GC-99-01"})
        self.assertEqual(handoffs, set())

    def test_handoffs_sob_subtitulos_e_limite_da_secao(self):
        _, handoffs = cobertura.ler_fonte('''- **DR-90:** fora da seção
## Handoffs pós-Gate
- **DR-91/92:** combinado
### Detalhe
- **DR-93:** outro
- **Implementação pós-Gate:** não tem rótulo DR
## Outra seção
- **DR-94:** fora da seção
''')
        self.assertEqual(handoffs, {"DR-91/92", "DR-93"})

    def test_definicao_e_handoff_com_dois_pontos(self):
        # Forma da DR-09: ID seguido de dois-pontos e handoff sem negrito.
        ids, handoffs = cobertura.ler_fonte('''- F-GC-99-01: finding com dois-pontos
- **HP-GC-99-001:** hipótese em negrito
Prosa cita F-GC-99-02: mas não o define.
- Texto que referencia DC-GC-99-003: também não define.
## Handoffs, ressalvas e revisão
- DR-95: sem negrito
- **DR-96:** com negrito
- Gate B / Brand v2: não tem rótulo DR
''')
        self.assertEqual(ids, {"F-GC-99-01", "HP-GC-99-001"})
        self.assertEqual(handoffs, {"DR-95", "DR-96"})

    def test_destinos_notas_e_canon_nao_entram(self):
        item = ("F-GA-99-01 · finding → `kb/engenharia/teste/um.md` "
                "(via tasks/engenharia/ignorar.md (nota)),\n"
                "tasks/engenharia/dois.md e .claude/agents/tres.md "
                "· canon artefatos/ignorar.md")
        self.assertEqual(cobertura.destinos(item), ["kb/engenharia/teste/um.md",
                         "tasks/engenharia/dois.md", ".claude/agents/tres.md"])


CARTAO = """# Classificação de artifacts · teste

## Artifacts

### 1 · Função fictícia

- Paths: `fixture/funcao.py`
- Eixo A · B · C: Logic · Customer Instantiation · Orison Customer-Specific
  Technical Stewardship
- Semantic authority: cliente fictício
- Operational authority: cliente fictício
- Mantém tecnicamente: Orison
- Absorve incompatibilidade e external change: Orison
- Decide deprecation: cliente fictício
- Specificity: D · institution-specific legitimate — preservar
- Binding (PG-GA-06-04): NÃO SE APLICA
- Stewardship customer-specific (PG-GA-06-03): STEWARDSHIP ORISON, ITENS 1–6
  RESPONDIDOS
- Evidência: fixture

## Proveniência do cartão
"""
STEW = "STEWARDSHIP ORISON, ITENS 1–6\n  RESPONDIDOS"
BIND = "Binding (PG-GA-06-04): NÃO SE APLICA"


class ClassificacaoTeste(unittest.TestCase):
    def test_cartao_completo(self):
        self.assertEqual(classificacao.conferir(CARTAO), ([], 1))

    def test_cada_falta_isoladamente(self):
        casos = {
            "falta 'Evidência'": CARTAO.replace("- Evidência: fixture\n", ""),
            "eixo B fora": CARTAO.replace("Customer Instantiation", "Cliente"),
            "sem resultado do PG-GA-06-03": CARTAO.replace("NÃO SE APLICA\n- Stewardship customer-specific (PG-GA-06-03): " + STEW, "NÃO SE APLICA"),
            "customer-specific sem resultado": CARTAO.replace(STEW, "NÃO SE APLICA"),
            "specificity sem classe": CARTAO.replace("D · institution-specific legitimate — preservar", "NÃO SE APLICA"),
            "specificity sem classe A–E": CARTAO.replace("D · institution-specific legitimate — preservar", "D"),
            "binding sem resultado do PG-GA-06-04": CARTAO.replace(BIND, "Binding (PG-GA-06-04): talvez"),
            "binding sem resultado": CARTAO.replace(BIND, "Binding (PG-GA-06-04): NÃO SE APLICAÇÃO"),
            "sem dono do sistema externo nomeado": CARTAO.replace(BIND, "Binding (PG-GA-06-04): É BINDING"),
            "sem binding steward nomeado": CARTAO.replace(
                BIND, "Binding (PG-GA-06-04): É BINDING; dono do sistema externo: Fornecedor; binding steward: ;"),
            "marcador do molde": CARTAO.replace("cliente fictício\n- Mantém", "{pessoa}\n- Mantém"),
            "marcador do molde não preenchido": CARTAO.replace("`fixture/funcao.py`", "`{paths ou local}`"),
            "sem entradas": "# vazio\n",
            "cartão sem entradas": "```text\n" + CARTAO + "```\n",
        }
        for trecho, texto in casos.items():
            problemas, _ = classificacao.conferir(texto)
            self.assertTrue(any(trecho in p for p in problemas), (trecho, problemas))

    def test_sem_resposta_glob_e_binding_completo(self):
        texto = CARTAO.replace("Logic · Customer Instantiation · Orison Customer-Specific\n  Technical Stewardship",
                               "SEM RESPOSTA · SEM RESPOSTA · SEM RESPOSTA").replace(
            "`fixture/funcao.py`", "`fixture/{a,b}.py`").replace(
            BIND, "Binding (PG-GA-06-04): É BINDING. Dono do sistema externo: Fornecedor. Binding steward: Orison.")
        self.assertEqual(classificacao.conferir(texto), ([], 1))

    def test_cli(self):
        with tempfile.TemporaryDirectory(prefix="elpis-classificacao-") as tmp:
            arq = Path(tmp) / "cartao.md"
            arq.write_text(CARTAO, encoding="utf-8")
            comando = [sys.executable, "-B", str(SCRIPTS / "conferir-classificacao.py"), str(arq)]
            ok = subprocess.run(comando, text=True, capture_output=True)
            self.assertEqual(ok.returncode, 0, ok.stdout)
            arq.write_text(CARTAO.replace("- Evidência: fixture\n", ""), encoding="utf-8")
            falha = subprocess.run(comando, text=True, capture_output=True)
            self.assertEqual(falha.returncode, 1)
            self.assertIn("1 problema(s)", falha.stdout)


class ConversorTeste(unittest.TestCase):
    def test_commands_codex_nao_recriam_tasks(self):
        with tempfile.TemporaryDirectory(prefix="elpis-commands-codex-") as tmp:
            raiz = Path(tmp)
            scripts = raiz / ".codex/tools"
            scripts.mkdir(parents=True)
            for nome in ("convert-claude-commands.cjs", "audit-codex-parity.cjs"):
                shutil.copy2(CONVERSOR.with_name(nome), scripts / nome)
            (raiz / ".claude/agents").mkdir(parents=True)
            for namespace in ("agente", "wf", "task"):
                p = raiz / f".claude/commands/{namespace}/teste.md"
                p.parent.mkdir(parents=True)
                p.write_text(f"# {namespace}\n", encoding="utf-8")
            comando = ["node", str(scripts / "convert-claude-commands.cjs")]
            for _ in range(2):
                resultado = subprocess.run(comando, text=True, capture_output=True)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                for namespace in ("agente", "wf"):
                    self.assertEqual((raiz / f".codex/commands/{namespace}/teste.md").read_text(),
                                     f"# {namespace}\n")
                self.assertFalse((raiz / ".codex/commands/task").exists())
            audit = ["node", str(scripts / "audit-codex-parity.cjs")]
            resultado = subprocess.run(audit, text=True, capture_output=True)
            self.assertEqual(resultado.returncode, 1)
            self.assertIn("Task command namespace is retired", resultado.stderr)
            (raiz / ".claude/commands/task/teste.md").unlink()
            (raiz / ".claude/commands/task").rmdir()
            self.assertEqual(subprocess.run(audit, capture_output=True).returncode, 0)
            (raiz / ".codex/commands/task").mkdir()
            self.assertEqual(subprocess.run(audit, capture_output=True).returncode, 1)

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
