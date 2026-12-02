#!/usr/bin/env python3
"""Gates offline de testes-aplicacoes; sem rede, sessão ou segredos reais."""

import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import ssl
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import sys

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "testes_aplicacoes", Path(__file__).resolve().parents[1] / "testes-aplicacoes.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

ATESTADO = {"binding": mod.SERVICO, "runtime": "claude", "host": mod.HOST,
            "item": mod.ITEM, "estado": "VALIDACAO", "principal": "workspace-key:key_ensaio",
            "key_id": "key_ensaio", "user_id": "usr_ensaio", "org_id": "org_ensaio",
            "project_id": "prj_sintetico"}
IDENTIDADE = {"userId": "usr_ensaio", "keyId": "key_ensaio",
              "org": {"id": "org_ensaio"}, "scopes": sorted(mod.ESCOPOS)}
PROJETO = {"id": "prj_sintetico", "orgId": "org_ensaio"}
TESTE = {"id": "tst_ensaio", "projectId": "prj_sintetico"}
FICTICIA = "marcador-ficticio-offline"


class Resposta:
    def __init__(self, status=200, dados=None, headers=None, bruto=None):
        self.status = status
        self.corpo = json.dumps(dados).encode() if bruto is None else bruto
        self.headers = headers or {}
        self.leituras = []
        self.cabecalhos = []
        self.fechada = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.fechada = True

    def read(self, limite):
        self.leituras.append(limite)
        return self.corpo[:limite]

    def getheader(self, nome):
        self.cabecalhos.append(nome)
        return self.headers.get(nome)


class Conexao:
    def __init__(self, resposta):
        self.resposta = resposta
        self.pedidos = []
        self.fechada = False

    def request(self, *args, **kwargs):
        self.pedidos.append((args, kwargs))

    def getresponse(self):
        return self.resposta

    def close(self):
        self.fechada = True


class TestesAplicacoes(unittest.TestCase):
    def setUp(self):
        # Substitui o objeto; nunca copia ou inspeciona o environment real.
        self.enterContext(patch.object(mod.os, "environ", {}))
        for alvo in ("http.client.HTTPSConnection", "subprocess.run", "socket.socket"):
            self.enterContext(patch(alvo, side_effect=AssertionError("I/O real vedado")))

    def consultar(self, operacao, *respostas):
        self.conexoes = [Conexao(r) for r in respostas]
        self.fabrica = Mock(side_effect=self.conexoes)
        return mod.consultar(FICTICIA, operacao, dict(ATESTADO), conectar=self.fabrica)

    def falha(self, erro, operacao, *respostas):
        with self.assertRaises(mod.Falha) as capturada:
            self.consultar(operacao, *respostas)
        self.assertEqual(capturada.exception.dados["erro"], erro)
        self.assertTrue(all(c.fechada and c.resposta.fechada for c in self.conexoes))
        return capturada.exception.dados

    def test_tres_leituras_validas_com_projecao_minima(self):
        casos = [
            ("identificar-workspace", {**IDENTIDADE, "email": "descartar", "credits": 99},
             {"userId": "usr_ensaio", "keyId": "key_ensaio", "orgId": "org_ensaio",
              "scopes": sorted(mod.ESCOPOS)}, "/api/cli/v1/me"),
            ("listar-projetos", {"items": [{"id": "outro", "name": "privado"},
                                          {**PROJETO, "instruction": "privado"}]},
             {"items": [PROJETO], "completo": True}, "/api/cli/v1/projects?pageSize=100"),
            ("listar-testes", {"items": [{**TESTE, "steps": ["privado"], "title": "privado"}]},
             {"items": [TESTE], "completo": True},
             "/api/cli/v1/tests?pageSize=100&projectId=prj_sintetico"),
        ]
        for op, corpo, esperado, caminho in casos:
            with self.subTest(op=op):
                self.assertEqual(self.consultar(op, Resposta(dados=corpo)), esperado)
                self.fabrica.assert_called_once_with(mod.HOST, port=443, timeout=15)
                self.assertEqual(self.conexoes[0].pedidos, [(("GET", caminho),
                    {"headers": {"x-api-key": FICTICIA, "Accept": "application/json"}})])

    def test_todo_3xx_recusa_sem_corpo_location_segundo_destino_ou_retry(self):
        for op in mod.OPERACOES:
            for status in range(300, 400):
                for location in ("/relativo", "https://sub.api.testsprite.com/",
                                 "https://api.testsprite.com:8443/",
                                 "http://api.testsprite.com/", None):
                    with self.subTest(op=op, status=status, location=location):
                        resposta = Resposta(status, headers={"Location": location}, bruto=b"vedado")
                        dados = self.falha("redirecionamento_recusado", op, resposta)
                        self.assertEqual(dados["http"], status)
                        self.assertEqual(resposta.leituras, [])
                        self.assertEqual(resposta.cabecalhos, [])
                        self.assertEqual(len(self.conexoes[0].pedidos), 1)
                        self.assertEqual(self.fabrica.call_count, 1)

    def test_erros_http_tipados_sem_corpo(self):
        for status, erro in ((401, "credencial_recusada"), (403, "permissao_insuficiente"),
                             (404, "recurso_nao_encontrado"), (500, "http_falhou")):
            r = Resposta(status, bruto=b"sensivel")
            dados = self.falha(erro, "listar-testes", r)
            self.assertEqual(dados["http"], status)
            self.assertEqual(r.leituras, [])
            self.assertNotIn("sensivel", json.dumps(dados))

    def test_429_preserva_retry_after_sem_redespacho(self):
        for retry in ("30", "Wed, 02 Dec 2026 12:00:00 GMT", None, "x" * 129, "\nvedado"):
            r = Resposta(429, headers={"Retry-After": retry})
            dados = self.falha("limite_api", "identificar-workspace", r)
            esperado = retry if retry is None or (len(retry) <= 128 and retry.isprintable()) else None
            self.assertEqual(dados["retry_after"], esperado)
            self.assertEqual(r.leituras, [])
            self.assertEqual(self.fabrica.call_count, 1)

    def test_resposta_acima_do_limite_com_e_sem_header(self):
        for headers in ({}, {"Content-Length": "1"},
                        {"Content-Length": str(mod.MAX_RESPOSTA + 1)}):
            r = Resposta(headers=headers, bruto=b"x" * (mod.MAX_RESPOSTA + 1))
            self.falha("resposta_acima_do_limite", "listar-testes", r)
        self.falha("resposta_invalida", "listar-testes",
                   Resposta(headers={"Content-Length": "-1"}))

    def test_json_invalido_duplicado_ou_nao_finito(self):
        for bruto in (b"{", b"[]", b"null", b"\xff", b'{"a":1,"a":2}', b'{"a":NaN}'):
            self.falha("resposta_invalida", "listar-testes", Resposta(bruto=bruto))

    def test_identidade_sem_vinculo_e_escopos_mais_amplos_falham(self):
        for campo in ("org", "userId", "keyId", "scopes"):
            dados = copy.deepcopy(IDENTIDADE)
            dados.pop(campo)
            self.falha("identidade_inconclusiva", "identificar-workspace", Resposta(dados=dados))
        for delta in ({"org": {"id": "outro"}}, {"keyId": "outra"}, {"userId": "outro"}):
            self.falha("identidade_divergente", "identificar-workspace",
                       Resposta(dados={**IDENTIDADE, **delta}))
        for escopos in ([], sorted(mod.ESCOPOS) + ["write:tests"], ["*"]):
            self.falha("escopos_divergentes", "identificar-workspace",
                       Resposta(dados={**IDENTIDADE, "scopes": escopos}))

    def test_alvo_divergente_ausente_e_lista_vazia_sao_inconclusivos(self):
        for op, campo, item in (("listar-testes", "projectId", TESTE),
                                ("listar-projetos", "orgId", PROJETO)):
            self.falha("alvo_divergente", op,
                       Resposta(dados={"items": [{**item, campo: "outro"}]}))
            sem = {k: v for k, v in item.items() if k != campo}
            self.falha("alvo_inconclusivo", op, Resposta(dados={"items": [sem]}))
            self.falha("alvo_inconclusivo", op, Resposta(dados={"items": []}))
        self.falha("alvo_inconclusivo", "listar-projetos",
                   Resposta(dados={"items": [{"id": "outro"}]}))

    def test_paginacao_codifica_cursor_sem_usar_como_url(self):
        cursor = "https://outro.invalid/?projectId=outro&x=y"
        resultado = self.consultar("listar-projetos",
            Resposta(dados={"items": [{"id": "outro"}], "nextToken": cursor}),
            Resposta(dados={"items": [PROJETO], "nextToken": None}))
        self.assertEqual(resultado["items"], [PROJETO])
        self.assertEqual(self.fabrica.call_count, 2)
        self.assertTrue(all(c.args[0] == mod.HOST for c in self.fabrica.call_args_list))
        self.assertIn("cursor=https%3A%2F%2Foutro.invalid%2F", self.conexoes[1].pedidos[0][0][1])

    def test_paginas_malformadas_duplicadas_repetidas_e_limite(self):
        for dados in ({}, {"items": None}, {"items": [None]}, {"items": [{"id": "../x"}]},
                      {"items": [], "nextToken": 1}, {"items": [], "nextToken": ""},
                      {"items": [TESTE] * 101}):
            self.falha("resposta_invalida", "listar-testes", Resposta(dados=dados))
        self.falha("paginacao_inconclusiva", "listar-testes",
                   Resposta(dados={"items": [TESTE, TESTE]}))
        self.falha("paginacao_inconclusiva", "listar-testes",
                   Resposta(dados={"items": [], "nextToken": "repetido"}),
                   Resposta(dados={"items": [], "nextToken": "repetido"}))
        respostas = [Resposta(dados={"items": [], "nextToken": str(i)})
                     for i in range(mod.MAX_PAGINAS)]
        self.falha("limite_de_paginas", "listar-testes", *respostas)
        self.assertEqual(self.fabrica.call_count, mod.MAX_PAGINAS)

    def test_entrada_vedada_antes_de_guarda_atestado_e_injecao(self):
        casos = [[], ["consultar-uso"], ["upload"], ["executar-testes"], ["desconhecida"],
                 ["listar-testes", "--project", "outro"], ["listar-projetos", "--host", "outro"],
                 ["listar-testes", "--proxy", "outro"], ["listar-testes", "extra"],
                 ["listar-testes", "--consumidor-protegido"]]
        with patch.object(mod, "guarda") as guarda, patch.object(mod, "carregar_atestado") as ler:
            for caso in casos:
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(mod.main(caso), 3)
            guarda.assert_not_called()
            ler.assert_not_called()
        mod.subprocess.run.assert_not_called()

    def test_atestado_estrito_antes_da_rede(self):
        for campo in ATESTADO:
            dados = dict(ATESTADO)
            dados.pop(campo)
            with self.subTest(campo=campo), self.assertRaises(mod.Falha):
                mod.consultar(FICTICIA, "listar-testes", dados)
        for delta in ({"host": "outro"}, {"project_id": "../outro"}, {"key_id": 1},
                      {"estado": "PENDENTE"}, {"runtime": "codex"}, {"extra": True}):
            with self.assertRaises(mod.Falha):
                mod.validar_atestado({**ATESTADO, **delta})
        mod.http.client.HTTPSConnection.assert_not_called()

    def test_atestado_protegido_nao_aceita_pais_substituiveis(self):
        for modo, uid in ((0o040777, 0), (0o040755, 1000), (0o120777, 0)):
            with patch.object(Path, "lstat", return_value=SimpleNamespace(st_mode=modo, st_uid=uid)), \
                    patch.object(mod.os, "open") as abrir, self.assertRaises(mod.Falha):
                mod.carregar_atestado()
            abrir.assert_not_called()

    def test_atestado_lido_com_arquivo_falso_e_limite(self):
        valido = "\n".join(k + " = " + json.dumps(v) for k, v in ATESTADO.items()).encode()
        for bruto, modo, uid, tamanho, sucesso in (
                (valido, 0o100644, 0, len(valido), True),
                (valido, 0o100664, 0, len(valido), False),
                (valido, 0o100644, 1000, len(valido), False),
                (valido, 0o010644, 0, len(valido), False),
                (valido, 0o100644, 0, mod.MAX_ATESTADO + 1, False),
                (b"x" * (mod.MAX_ATESTADO + 1), 0o100644, 0, 0, False),
                (b"[", 0o100644, 0, 1, False)):
            arquivo = io.BytesIO(bruto)
            arquivo.fileno = lambda: 42
            with patch.object(Path, "lstat", return_value=SimpleNamespace(st_mode=0o040755, st_uid=0)), \
                    patch.object(mod.os, "open", return_value=42) as abrir, \
                    patch.object(mod.os, "fdopen", return_value=arquivo), \
                    patch.object(mod.os, "fstat", return_value=SimpleNamespace(
                        st_mode=modo, st_uid=uid, st_size=tamanho)):
                if sucesso:
                    self.assertEqual(mod.carregar_atestado(), ATESTADO)
                else:
                    with self.assertRaises(mod.Falha):
                        mod.carregar_atestado()
                self.assertTrue(abrir.call_args.args[1] & mod.os.O_NOFOLLOW)
            self.assertTrue(arquivo.closed)

    def test_ausencia_da_variavel_sem_rede(self):
        with self.assertRaises(mod.Falha) as falha:
            mod.consumir("listar-testes", ATESTADO)
        self.assertEqual(falha.exception.dados["erro"], "credencial_ausente")
        mod.http.client.HTTPSConnection.assert_not_called()

    def test_identidade_sem_concessao_recusa_antes_da_injecao(self):
        for op, nivel in (("identificar-workspace", b"reservado"),
                          ("listar-testes", b"leitura")):
            with patch.object(mod.subprocess, "run", side_effect=[
                    SimpleNamespace(returncode=0, stdout=nivel), SimpleNamespace(returncode=3)]) as run, \
                    patch.object(mod, "carregar_atestado") as ler, \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(mod.main([op]), 3)
            ler.assert_not_called()
            self.assertTrue(all(c.args[0][0] == "escrita-externa" for c in run.call_args_list))

    def test_injecao_so_apos_guarda_e_atestado(self):
        ordem = []
        def executar(comando, **kwargs):
            ordem.append("secret-run")
            self.assertEqual(comando[:3], ["secret-run", mod.CHAVE, "--"])
            self.assertEqual(comando[-1], "listar-testes")
            self.assertIn("-I", comando)
            self.assertNotIn(FICTICIA, " ".join(comando))
            return SimpleNamespace(returncode=0)
        with patch.object(mod, "guarda", side_effect=lambda op: ordem.append("guarda")), \
                patch.object(mod, "carregar_atestado", side_effect=lambda: ordem.append("atestado") or ATESTADO), \
                patch.object(mod.subprocess, "run", side_effect=executar):
            self.assertEqual(mod.main(["listar-testes"]), 0)
        self.assertEqual(ordem, ["guarda", "atestado", "secret-run"])

    def test_consumidor_limpa_overrides_e_nao_ecoa_valores(self):
        for eco in (False, True):
            mod.os.environ.update({mod.CHAVE: FICTICIA, "HTTPS_PROXY": "http://vedado",
                                   "SSLKEYLOGFILE": "/vedado", "TESTSPRITE_PROJECT_ID": "outro"})
            def consultar(*args):
                self.assertEqual(mod.os.environ, {})
                if eco:
                    raise mod.Falha("limite_api", retry_after=FICTICIA)
                return {"items": [TESTE], "completo": True}
            with patch.object(mod, "consultar", side_effect=consultar), \
                    contextlib.redirect_stdout(io.StringIO()) as saida:
                if eco:
                    with self.assertRaises(mod.Falha) as erro:
                        mod.consumir("listar-testes", ATESTADO)
                    self.assertEqual(erro.exception.dados["erro"], "resposta_invalida")
                else:
                    self.assertEqual(mod.consumir("listar-testes", ATESTADO), 0)
                    self.assertEqual(json.loads(saida.getvalue())["resultado"], "OK")
                self.assertNotIn(FICTICIA, saida.getvalue())

    def test_timeout_e_transporte_tipados_sem_detalhe(self):
        for excecao, erro in ((TimeoutError("sensivel"), "timeout"),
                              (OSError("sensivel"), "transporte_indisponivel")):
            with self.assertRaises(mod.Falha) as capturada:
                mod.consultar(FICTICIA, "listar-testes", ATESTADO,
                              conectar=Mock(side_effect=excecao))
            self.assertEqual(capturada.exception.dados["erro"], erro)
            self.assertNotIn("sensivel", json.dumps(capturada.exception.dados))

    def test_parser_e_emissor_https_com_socket_em_memoria(self):
        # Exercita http.client real, sem handshake TLS nem socket de rede.
        # O objeto original foi guardado antes do bloqueio global de I/O.
        corpo = json.dumps({"items": [TESTE]}).encode()
        socket = Mock()
        socket.makefile.return_value = io.BytesIO(
            b"HTTP/1.1 200 OK\r\nContent-Length: " + str(len(corpo)).encode() + b"\r\n\r\n" + corpo)
        with patch.object(mod.http.client, "HTTPSConnection", HTTPS_ORIGINAL):
            conexao = HTTPS_ORIGINAL(mod.HOST, port=443, timeout=15)
        self.assertTrue(conexao._context.check_hostname)
        self.assertEqual(conexao._context.verify_mode, ssl.CERT_REQUIRED)
        conexao.connect = lambda: setattr(conexao, "sock", socket)
        resultado = mod.consultar(FICTICIA, "listar-testes", ATESTADO,
                                  conectar=Mock(return_value=conexao))
        self.assertEqual(resultado["items"], [TESTE])
        pedido = b"".join(c.args[0] for c in socket.sendall.call_args_list)
        self.assertIn(b"GET /api/cli/v1/tests?pageSize=100&projectId=prj_sintetico HTTP/1.1", pedido)


HTTPS_ORIGINAL = mod.http.client.HTTPSConnection

if __name__ == "__main__":
    unittest.main()
