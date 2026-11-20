#!/usr/bin/env python3
"""Gates offline do adaptador. HTTP, guarda e injeção usam dublês."""

from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime
from email.utils import format_datetime
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reunioes as r


TITULAR = "titular@orison.example"
CONVIDADO = "compras@cliente.example"
CHAVE = "valor-sintetico-fireflies"
ID = "01TRANSCRICAO42"
OUTRO_ID = "01TRANSCRICAO43"
PERIODO = ["--desde", "2026-11-19", "--ate", "2026-11-20"]


def reuniao(id_reuniao=ID, *, convidados=(TITULAR, CONVIDADO)):
    return {
        "id": id_reuniao,
        "title": f"Reunião com {CONVIDADO}",
        "dateString": "2026-11-19T00:00:00.000Z",
        "organizer_email": TITULAR,
        "user": {"email": TITULAR},
        "participants": list(convidados),
        "transcript_url": "https://app.fireflies.example/privado",
    }


def pagina(*itens):
    return {"data": {"transcripts": list(itens)}}


def detalhe(id_reuniao, **campos):
    return {"data": {"transcript": {"id": id_reuniao, **campos}}}


RESUMO = detalhe(ID, summary={"overview": f"Ação aprovada por {CONVIDADO}."})
TRANSCRICAO = detalhe(ID, sentences=[{
    "speaker_name": f"Participante ({CONVIDADO})",
    "text": f"Confirmado para {CONVIDADO}.", "start_time": "120",
}])
USO = {"data": {"user": {"email": TITULAR.upper(), "minutes_consumed": 365,
                        "num_transcripts": 8}}}


class Resposta(io.BytesIO):
    def __init__(self, status, conteudo, retry=None):
        super().__init__(json.dumps(conteudo).encode())
        self.status = status
        self.retry = retry

    def getheader(self, nome):
        if nome == "Retry-After":
            return self.retry
        raise AssertionError(nome)


class HTTPFalso:
    def __init__(self, *passos):
        self.passos = iter(passos)
        self.chamadas = []
        self.esperas = []

    def conectar(self, host, *, timeout):
        assert host == "api.fireflies.ai" and timeout == 20
        return self

    def request(self, metodo, caminho, *, body, headers):
        assert metodo == "POST" and caminho == "/graphql"
        assert headers["Authorization"] == f"Bearer {CHAVE}"
        assert headers["Content-Type"] == "application/json"
        documento = json.loads(body)
        assert set(documento) == {"query", "variables"}
        query = documento["query"]
        assert query in (r.QUERY_LISTA, r.QUERY_USO, *r.DETALHES.values())
        assert query.startswith("query ") and "mutation" not in query.lower()
        assert all(palavra not in query for palavra in
                   ("deleteTranscript", "addToLiveMeeting", "uploadAudio", "shareMeeting"))
        assert CHAVE.encode() not in body
        self.chamadas.append((query, documento["variables"]))

    def getresponse(self):
        return Resposta(*next(self.passos))

    def close(self):
        pass


class ReunioesTeste(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)
        self.registro = self.base / "orison/reunioes/clientes.toml"
        self.registro.parent.mkdir(parents=True)
        self.registro.with_name("conta.toml").write_text(f'titular = "{TITULAR}"\n')
        self.registro.parents[1].joinpath("segredos.toml").write_text(
            '[bindings]\nFIREFLIES_API_KEY = "comercial-campo"\n'
        )
        self.env = {"XDG_DATA_HOME": pasta.name, "XDG_CONFIG_HOME": pasta.name}

    def cadastrar(self, *entradas):
        self.registro.write_text("".join(
            f'["{chave}"]\nclausula_ia = {str(clausula).lower()}\ncontrato = "documento-teste"\n'
            for chave, clausula in entradas
        ))

    def consumir(self, argv, *passos, injetar=True):
        http = HTTPFalso(*passos)
        env = dict(self.env)
        if injetar:
            env[r.CHAVE] = CHAVE
        stdout, stderr = io.StringIO(), io.StringIO()
        params = r.parametros(argv)
        with (patch.object(r.os, "environ", env),
              patch.object(r.sys, "stdin", io.StringIO(json.dumps(params))),
              redirect_stdout(stdout), redirect_stderr(stderr)):
            codigo = r.consumidor(conectar=http.conectar, esperar=http.esperas.append)
        saida = stdout.getvalue() + stderr.getvalue()
        self.assertNotIn(CONVIDADO, saida)
        self.assertNotIn(TITULAR, saida)
        self.assertNotIn(CHAVE, saida)
        self.assertFalse(stdout.getvalue() and stderr.getvalue())
        return codigo, json.loads(saida), http

    def chamar(self, args, mock):
        stderr = io.StringIO()
        with (patch.object(r.os, "environ", self.env),
              patch.object(r.subprocess, "run", mock),
              redirect_stderr(stderr)):
            codigo = r.main(args)
        return codigo, stderr.getvalue()

    def test_interface_recusa_rota_callback_id_periodo_e_orcamento_invalidos(self):
        casos = [
            (["baixar-gravacao", "42"], "entrada_invalida"),
            (["resumo", "42", "--destination_url=https://example.com"], "entrada_invalida"),
            (["transcricao", "42?destination_url=x"], "recording_id_invalido"),
            (["resumo", "1.0"], "recording_id_invalido"),
            (["resumo", "x" * 129], "recording_id_invalido"),
            (["resumo", 'ID"){mutation{deleteTranscript}}'], "recording_id_invalido"),
            (["listar", "--paginas", "11"], "paginas_invalidas"),
            (["listar", "--desde", "2026-10-01", "--ate", "2026-11-20"], "periodo_invalido"),
        ]
        for argv, erro in casos:
            with self.subTest(argv=argv):
                def inesperado(*args, **kwargs):
                    self.fail("entrada inválida chegou ao guarda ou ao cofre")

                codigo, stderr = self.chamar(argv, inesperado)
                self.assertEqual(codigo, 2)
                self.assertEqual(json.loads(stderr)["erro"], erro)
                self.assertNotIn("destination_url", stderr)

    def test_guarda_precede_injecao_e_recebe_somente_operacao(self):
        comandos = []

        def executar(argv, **kwargs):
            comandos.append(argv)
            if argv[0] == "secret-run":
                self.assertEqual(argv[1:3], [r.CHAVE, "--"])
                self.assertEqual(json.loads(kwargs["input"])["id"], ID)
                self.assertNotIn(CONVIDADO, str(argv))
                self.assertNotIn(CHAVE, str(argv))
            return subprocess.CompletedProcess(argv, 0, stdout=b"leitura\n", stderr="")

        self.assertEqual(self.chamar(["resumo", ID, *PERIODO], executar), (0, ""))
        self.assertEqual(comandos[:2], [
            ["escrita-externa", "nivel", "fireflies-reunioes", "resumo"],
            ["escrita-externa", "guarda", "fireflies-reunioes", "resumo"],
        ])
        self.assertEqual(len(comandos), 3)

        for bloquear in ("nivel", "guarda"):
            with self.subTest(bloquear=bloquear):
                def recusar(argv, **kwargs):
                    self.assertEqual(argv[0], "escrita-externa")
                    return subprocess.CompletedProcess(argv, 3 if argv[1] == bloquear else 0,
                                                       stdout=b"leitura\n")
                codigo, stderr = self.chamar(["resumo", "42"], recusar)
                self.assertEqual(codigo, 2)
                self.assertEqual(json.loads(stderr)["erro"], "guarda_recusou")

    def test_listagem_minima_e_orcamento(self):
        dados = (200, pagina(reuniao(), *(reuniao(f"ID-{i}") for i in range(49))))
        codigo, saida, http = self.consumir(["listar", *PERIODO, "--paginas", "1"], dados)
        self.assertEqual(codigo, 0)
        self.assertTrue(saida["truncado"])
        self.assertEqual(saida["paginas"], 1)
        item = saida["reunioes"][0]
        self.assertEqual(set(item), {"recording_id", "titulo", "classificacao", "created_at",
                                     "scheduled_start_time", "scheduled_end_time",
                                     "recording_start_time", "recording_end_time"})
        self.assertEqual(item["classificacao"], "venda")
        self.assertEqual(item["created_at"], "2026-11-19T00:00:00+00:00")
        self.assertIsNone(item["recording_start_time"])
        query, filtros = http.chamadas[0]
        self.assertEqual(query, r.QUERY_LISTA)
        self.assertNotRegex(query, r"\b(sentences|summary|transcript_url)\b")
        self.assertEqual(filtros, {
            "organizadores": [TITULAR], "desde": "2026-11-18T23:59:59.999Z",
            "ate": "2026-11-21T00:00:00.000Z", "limite": 50, "pular": 0,
        })
        self.assertEqual(len(http.chamadas), 1)

        codigo, saida, http = self.consumir(
            ["resumo", OUTRO_ID, *PERIODO, "--paginas", "1"], dados,
        )
        self.assertEqual((codigo, saida["erro"]), (2, "orcamento_de_paginas_esgotado"))
        self.assertEqual(len(http.chamadas), 1)

        codigo, saida, http = self.consumir(
            ["resumo", OUTRO_ID, *PERIODO], dados, (200, pagina(reuniao(OUTRO_ID))),
            (200, detalhe(OUTRO_ID, summary={"overview": "Decisão registrada"})),
        )
        self.assertEqual((codigo, saida["recording_id"]), (0, OUTRO_ID))
        self.assertEqual(http.chamadas[1][1]["pular"], 50)
        self.assertEqual(http.chamadas[-1], (r.DETALHES["resumo"], {"id": OUTRO_ID}))

        for passos, erro in [
            ((dados, dados), "recording_id_duplicado"),
            (((200, pagina(*[reuniao()] * 51)),), "paginacao_invalida"),
        ]:
            codigo, saida, _ = self.consumir(["listar", *PERIODO], *passos)
            self.assertEqual((codigo, saida["erro"]), (2, erro))

    def test_regra_2a_para_listagem_e_detalhes(self):
        casos = [
            ((("cliente.example", False), (CONVIDADO, True)), "cliente-sem-clausula"),
            (((CONVIDADO.upper(), True), (TITULAR, False)), "cliente-com-clausula"),
            ((("orison.example", False), ("outro.example", False)), "venda"),
        ]
        for entradas, classe in casos:
            with self.subTest(classe=classe):
                self.cadastrar(*entradas)
                dados = (200, pagina(reuniao()))
                codigo, saida, _ = self.consumir(["listar", *PERIODO], dados)
                self.assertEqual((codigo, saida["reunioes"][0]["classificacao"]), (0, classe))
                for operacao, detalhe in (("transcricao", TRANSCRICAO), ("resumo", RESUMO)):
                    argv = [operacao, ID, *PERIODO]
                    if classe == "cliente-sem-clausula":
                        codigo, saida, http = self.consumir(argv, dados)
                        self.assertEqual((codigo, saida["erro"]), (2, "cliente_sem_clausula_ia"))
                        self.assertEqual(len(http.chamadas), 1)
                    else:
                        codigo, saida, http = self.consumir(argv, dados, (200, detalhe))
                        self.assertEqual((codigo, saida["classificacao"]), (0, classe))
                        self.assertIn(operacao, saida)
                        self.assertEqual(http.chamadas[-1], (r.DETALHES[operacao], {"id": ID}))
                        if operacao == "transcricao":
                            self.assertEqual(saida["transcricao"], [{
                                "falante": "Participante ([e-mail omitido])",
                                "texto": "Confirmado para [e-mail omitido].", "timestamp": "120",
                            }])
                        else:
                            self.assertEqual(saida["resumo"], "Ação aprovada por [e-mail omitido].")

    def test_cadastro_ausente_na_validacao_e_no_detalhe(self):
        codigo, saida, http = self.consumir(["validar"], (200, pagina()), (200, USO))
        self.assertEqual((codigo, saida), (0, {"resultado": "LEITURA_VALIDADA",
                                             "registro_clientes": "AUSENTE",
                                             "clientes_registrados": 0,
                                             "reunioes_observadas": 0,
                                             "minutes_consumed": 365, "num_transcripts": 8,
                                             "armazenamento_free_minutos": 400}))
        self.assertEqual(http.chamadas[-1], (r.QUERY_USO, {}))
        codigo, saida, _ = self.consumir(["resumo", ID, *PERIODO],
                                         (200, pagina(reuniao())), (200, RESUMO))
        self.assertEqual((codigo, saida["classificacao"]), (0, "venda"))

    def test_cadastro_invalido_ou_versionado_interrompe_antes_de_http(self):
        self.registro.write_text('["cliente.example"]\nclausula_ia = "false"\n')
        codigo, saida, http = self.consumir(["validar"])
        self.assertEqual((codigo, saida["erro"]), (2, "registro_clientes_invalido"))
        self.assertEqual(http.chamadas, [])
        (self.base / ".git").write_text("gitdir: /repositorio-teste/worktrees/cadastro\n")
        codigo, saida, http = self.consumir(["validar"])
        self.assertEqual((codigo, saida["erro"]), (2, "registro_em_repositorio"))
        self.assertEqual(http.chamadas, [])

    def test_gravador_periodo_convidados_e_id_devem_ser_comprovados(self):
        casos = [
            ({"user": {"email": "outro@example.com"}}, "gravador_fora_do_escopo"),
            ({"organizer_email": "outro@example.com"}, "gravador_fora_do_escopo"),
            ({"dateString": "2026-11-18T23:59:59.999Z"}, "reuniao_fora_do_periodo"),
            ({"dateString": "2026-11-21T00:00:00.000Z"}, "reuniao_fora_do_periodo"),
            ({"participants": [None]}, "convidados_indisponiveis"),
            ({"participants": None}, "convidados_indisponiveis"),
            ({"id": OUTRO_ID}, "recording_id_fora_do_recorte"),
        ]
        for delta, erro in casos:
            with self.subTest(erro=erro):
                codigo, saida, http = self.consumir(
                    ["resumo", ID, *PERIODO], (200, pagina({**reuniao(), **delta})),
                )
                self.assertEqual((codigo, saida["erro"]), (2, erro))
                self.assertEqual(len(http.chamadas), 1)
        codigo, saida, _ = self.consumir(
            ["resumo", ID, *PERIODO], (200, pagina(reuniao())),
            (200, detalhe(OUTRO_ID, summary={"overview": "Outro conteúdo"})),
        )
        self.assertEqual((codigo, saida["erro"]), (2, "resposta_invalida"))

    def test_validar_confere_titular_e_contagens(self):
        for delta, erro in [
            ({"email": CONVIDADO}, "gravador_fora_do_escopo"),
            ({"minutes_consumed": -1}, "resposta_invalida"),
            ({"num_transcripts": True}, "resposta_invalida"),
        ]:
            with self.subTest(delta=delta):
                uso = {"data": {"user": {**USO["data"]["user"], **delta}}}
                codigo, saida, _ = self.consumir(["validar"], (200, pagina()), (200, uso))
                self.assertEqual((codigo, saida["erro"]), (2, erro))

    def test_validar_aceita_conta_nova_sem_transcricoes(self):
        # A conta real devolveu num_transcripts null antes da primeira reunião.
        uso = {"data": {"user": {**USO["data"]["user"], "minutes_consumed": 0,
                                 "num_transcripts": None}}}
        codigo, saida, _ = self.consumir(["validar"], (200, pagina()), (200, uso))
        self.assertEqual((codigo, saida["resultado"]), (0, "LEITURA_VALIDADA"))
        self.assertEqual((saida["minutes_consumed"], saida["num_transcripts"]), (0, 0))

    def test_erros_graphql_com_http_200_descartam_dados_parciais(self):
        envelope = {**pagina(reuniao()), "errors": [{"message": f"{CHAVE} {CONVIDADO}"}]}
        codigo, saida, http = self.consumir(["listar", *PERIODO], (200, envelope))
        self.assertEqual((codigo, saida), (2, {"resultado": "FALHOU", "erro": "graphql_falhou"}))
        self.assertEqual(len(http.chamadas), 1)
        self.assertEqual(http.esperas, [])

    def test_401_403_e_redirecionamento_encerram_sem_copiar_resposta(self):
        for status, erro in [(401, "nao_autenticado"), (403, "acesso_negado"), (302, "http_falhou")]:
            with self.subTest(status=status):
                codigo, saida, http = self.consumir(
                    ["listar", *PERIODO], (status, {"dado_privado": [CHAVE, CONVIDADO]}),
                )
                self.assertEqual((codigo, saida["erro"], saida["http"]), (2, erro, status))
                self.assertEqual(len(http.chamadas), 1)
                self.assertEqual(http.esperas, [])

    def test_429_respeita_retry_after_e_para_apos_um_retry(self):
        codigo, saida, http = self.consumir(
            ["listar", *PERIODO], (429, {}, "7"), (200, pagina()),
        )
        self.assertEqual((codigo, saida["resultado"]), (0, "OK"))
        self.assertEqual(http.esperas, [7])
        self.assertEqual(http.chamadas[0], http.chamadas[1])
        codigo, saida, http = self.consumir(
            ["listar", *PERIODO], (429, {}, "5"), (429, {}, "7"),
        )
        self.assertEqual((codigo, saida["erro"], http.esperas), (2, "limite_fireflies", [5]))
        for retry in (None, "61", "inválido"):
            with self.subTest(retry=retry):
                codigo, saida, http = self.consumir(["listar", *PERIODO], (429, {}, retry))
                self.assertEqual((codigo, saida["erro"], http.esperas), (2, "limite_fireflies", []))
        futuro = datetime.now(UTC).replace(microsecond=0)
        with patch.object(r, "datetime") as relogio:
            relogio.now.return_value = futuro
            self.assertEqual(r.retry_after(format_datetime(futuro, usegmt=True)), 0)

    def test_credencial_refletida_e_ausente_tem_falha_fixa(self):
        dados = (200, pagina({**reuniao(), "title": CHAVE}))
        codigo, saida, _ = self.consumir(["listar", *PERIODO], dados)
        self.assertEqual((codigo, saida["erro"]), (2, "resposta_invalida"))
        codigo, saida, http = self.consumir(["validar"], injetar=False)
        self.assertEqual((codigo, saida["erro"]), (2, "credencial_ausente_ou_invalida"))
        self.assertEqual(http.chamadas, [])

    def test_credencial_preinjetada_interrompe_antes_do_guarda(self):
        self.env[r.CHAVE] = CHAVE

        def inesperado(*args, **kwargs):
            self.fail("credencial preinjetada chegou ao guarda ou ao cofre")

        codigo, stderr = self.chamar(["validar"], inesperado)
        self.assertEqual((codigo, json.loads(stderr)["erro"]), (2, "credencial_preinjetada"))
        self.assertNotIn(CHAVE, stderr)


if __name__ == "__main__":
    unittest.main()
