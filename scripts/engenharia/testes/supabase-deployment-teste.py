#!/usr/bin/env python3
"""Gates offline do supabase-deployment; sem rede, cofre ou credencial real."""

import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "supabase_deployment", Path(__file__).resolve().parents[1] / "supabase-deployment.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

ATESTADO = {"binding": mod.SERVICO, "runtime": "claude", "principal": mod.PRINCIPAL,
            "item": mod.ITEM, "alvo": mod.ALVO, "estado": "DENTRO",
            "ref": "abcdefghijklmnopqrst", "organization_slug": "orison-ensaio"}
PROJETO = {"ref": ATESTADO["ref"], "organization_slug": ATESTADO["organization_slug"],
           "name": "Demo Orison", "region": "us-east-1", "status": "ACTIVE_HEALTHY"}
FICTICIA = "supabase-token-ficticio-offline"


class Resposta:
    def __init__(self, status=200, corpo=None, headers=None):
        self.status = status
        self.corpo = json.dumps(PROJETO).encode() if corpo is None else corpo
        self.headers = headers or {}
        self.leituras = []
        self.cabecalhos = []
        self.fechada = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.fechada = True

    def getheader(self, nome):
        self.cabecalhos.append(nome)
        return self.headers.get(nome)

    def read(self, limite):
        self.leituras.append(limite)
        return self.corpo[:limite]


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


class SupabaseTest(unittest.TestCase):
    def setUp(self):
        # Substitui o objeto inteiro: não copia nem inspeciona environment real.
        ambiente = patch.object(mod.os, "environ", {})
        ambiente.start()
        self.addCleanup(ambiente.stop)
        for alvo in ("http.client.HTTPSConnection", "subprocess.run", "socket.socket"):
            bloqueio = patch(alvo, side_effect=AssertionError("I/O real vedado no teste"))
            bloqueio.start()
            self.addCleanup(bloqueio.stop)

    def consultar(self, resposta):
        conexao = Conexao(resposta)
        fabrica = Mock(return_value=conexao)
        self.conexao, self.fabrica = conexao, fabrica
        return mod.consultar_projeto(FICTICIA, dict(ATESTADO), conectar=fabrica)

    def falha_http(self, resposta, erro):
        with self.assertRaises(mod.Falha) as falha:
            self.consultar(resposta)
        self.assertEqual(falha.exception.dados["erro"], erro)
        self.assertEqual(resposta.leituras, [])
        self.assertEqual(len(self.conexao.pedidos), 1)
        self.assertEqual(self.fabrica.call_count, 1)
        self.assertTrue(self.conexao.fechada)
        self.assertTrue(resposta.fechada)
        return falha.exception.dados

    def test_200_projeta_somente_campos_admitidos(self):
        corpo = {**PROJETO, "id": "interno", "organization_id": "legado",
                 "database": {"host": "nao-exibir"}, "api_keys": ["nao-exibir"]}
        resposta = Resposta(corpo=json.dumps(corpo).encode())
        self.assertEqual(self.consultar(resposta), PROJETO)
        self.fabrica.assert_called_once_with("api.supabase.com", port=443, timeout=15)
        self.assertEqual(self.conexao.pedidos, [
            (("GET", "/v1/projects/" + ATESTADO["ref"]),
             {"headers": {"Authorization": "Bearer " + FICTICIA,
                          "Accept": "application/json"}})])
        self.assertEqual(resposta.leituras, [mod.MAX_RESPOSTA + 1])

    def test_projeto_pausado_nao_dispara_restauracao(self):
        projeto = {**PROJETO, "status": "INACTIVE"}
        self.assertEqual(self.consultar(Resposta(corpo=json.dumps(projeto).encode())), projeto)
        self.assertEqual(len(self.conexao.pedidos), 1)

    def test_todo_3xx_recusa_sem_ler_corpo_location_ou_seguir(self):
        for status in range(300, 400):
            for location in ("https://outro.example/", "http://outro.example/",
                             "/mesma-origem", None):
                with self.subTest(status=status, location=location):
                    resposta = Resposta(status, b"corpo-vedado", {"Location": location})
                    dados = self.falha_http(resposta, "redirecionamento_recusado")
                    self.assertEqual(dados["http"], status)
                    self.assertEqual(resposta.cabecalhos, [])

    def test_erros_http_tipados_sem_corpo_bruto(self):
        for status, erro in ((401, "credencial_recusada"),
                             (403, "permissao_insuficiente"),
                             (404, "projeto_nao_encontrado"), (500, "http_falhou")):
            with self.subTest(status=status):
                dados = self.falha_http(Resposta(status, b"sensivel"), erro)
                self.assertEqual(dados["http"], status)
                self.assertEqual(dados["resultado"], "PENDENTE")
                self.assertNotIn("sensivel", json.dumps(dados))

    def test_429_preserva_retry_after_sem_retry(self):
        for retry in ("30", "Wed, 02 Dec 2026 12:00:00 GMT", None):
            with self.subTest(retry=retry):
                dados = self.falha_http(Resposta(429, headers={"Retry-After": retry}),
                                       "limite_api")
                self.assertEqual(dados["retry_after"], retry)
        for retry in ("\nvedado", "x" * 129):
            dados = self.falha_http(Resposta(429, headers={"Retry-After": retry}), "limite_api")
            self.assertIsNone(dados["retry_after"])

    def test_limite_de_resposta_com_e_sem_content_length(self):
        for headers in ({}, {"Content-Length": str(mod.MAX_RESPOSTA + 1)},
                        {"Content-Length": "1"}):
            with self.subTest(headers=headers):
                resposta = Resposta(corpo=b"x" * (mod.MAX_RESPOSTA + 1), headers=headers)
                with self.assertRaises(mod.Falha) as falha:
                    self.consultar(resposta)
                self.assertEqual(falha.exception.dados["erro"], "resposta_acima_do_limite")
                self.assertLessEqual(len(resposta.leituras), 1)
                self.assertTrue(self.conexao.fechada)

    def test_corpos_invalidos_e_campos_ausentes(self):
        corpos = [b"{", b"[]", b"null", b"\xff", b'{"ref":"a","ref":"b"}']
        for campo in PROJETO:
            for valor in (None, 1, "", "\n", "x" * 257):
                corpos.append(json.dumps({**PROJETO, campo: valor}).encode())
        for corpo in corpos:
            with self.subTest(corpo=corpo[:80]):
                with self.assertRaises(mod.Falha) as falha:
                    self.consultar(Resposta(corpo=corpo))
                self.assertEqual(falha.exception.dados["erro"], "resposta_invalida")

    def test_alvo_divergente_sem_fallback_para_id_legado(self):
        for campo in ("ref", "organization_slug"):
            projeto = {**PROJETO, campo: "outro", "id": ATESTADO["ref"],
                       "organization_id": ATESTADO["organization_slug"]}
            with self.subTest(campo=campo), self.assertRaises(mod.Falha) as falha:
                self.consultar(Resposta(corpo=json.dumps(projeto).encode()))
            self.assertEqual(falha.exception.dados["erro"], "alvo_divergente")

    def test_timeout_e_transporte_sem_detalhe_sensivel(self):
        for erro, tipo in ((TimeoutError("sensivel"), "timeout"),
                           (OSError("sensivel"), "transporte_indisponivel"),
                           (mod.http.client.IncompleteRead(b"sensivel"),
                            "transporte_indisponivel")):
            fabrica = Mock(side_effect=erro)
            with self.subTest(tipo=tipo), self.assertRaises(mod.Falha) as falha:
                mod.consultar_projeto(FICTICIA, ATESTADO, conectar=fabrica)
            self.assertEqual(falha.exception.dados["erro"], tipo)
            self.assertNotIn("sensivel", json.dumps(falha.exception.dados))
            self.assertEqual(fabrica.call_count, 1)

    def test_entrada_vedada_antes_de_guarda_atestado_ou_injecao(self):
        casos = [[], ["pausar-projeto"], ["restaurar-projeto"], ["executar-sql"],
                 ["listar-projetos"], ["desconhecida"], [mod.OPERACAO, "outro"],
                 [mod.OPERACAO, "--ref", "outro"], [mod.OPERACAO, "--host", "outro"],
                 [mod.OPERACAO, "--atestado", "outro"],
                 [mod.OPERACAO, "--consumidor-protegido"]]
        with patch.object(mod, "guarda") as guarda, patch.object(mod, "carregar_atestado") as ler:
            for caso in casos:
                with self.subTest(caso=caso), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(mod.main(caso), 3)
            guarda.assert_not_called()
            ler.assert_not_called()
        mod.subprocess.run.assert_not_called()

    def test_atestado_estrito_antes_do_transporte(self):
        for campo in ATESTADO:
            dados = copy.deepcopy(ATESTADO)
            dados.pop(campo)
            with self.subTest(campo=campo), self.assertRaises(mod.Falha):
                mod.consultar_projeto(FICTICIA, dados)
        for delta in ({"ref": "../outro"}, {"ref": 123}, {"organization_slug": "a/b"},
                      {"runtime": "codex"}, {"estado": "PENDENTE"},
                      {"principal": "outro"}, {"item": "outro"}, {"host": "outro"}):
            with self.subTest(delta=delta), self.assertRaises(mod.Falha):
                mod.consultar_projeto(FICTICIA, {**ATESTADO, **delta})
        self.assertEqual(mod.validar_atestado({**ATESTADO, "estado": "VALIDACAO"})["estado"],
                         "VALIDACAO")
        mod.http.client.HTTPSConnection.assert_not_called()

    def test_atestado_ausente_ou_nao_protegido_bloqueia_injecao(self):
        for modo, uid in ((0o040777, 0), (0o040755, 1000), (0o120777, 0)):
            with patch.object(Path, "lstat", return_value=SimpleNamespace(st_mode=modo, st_uid=uid)), \
                    patch.object(mod.os, "open") as abrir, self.assertRaises(mod.Falha):
                mod.carregar_atestado()
            abrir.assert_not_called()
        with patch.object(Path, "lstat", return_value=SimpleNamespace(st_mode=0o040755, st_uid=0)), \
                patch.object(mod.os, "open", side_effect=FileNotFoundError), \
                self.assertRaises(mod.Falha):
            mod.carregar_atestado()

    def test_ausencia_da_variavel_nao_abre_rede(self):
        with self.assertRaises(mod.Falha) as falha:
            mod.consumir(ATESTADO)
        self.assertEqual(falha.exception.dados["erro"], "credencial_ausente")
        mod.http.client.HTTPSConnection.assert_not_called()

    def test_leitura_limitada_do_atestado_com_arquivo_falso(self):
        valido = "\n".join(k + " = " + json.dumps(v) for k, v in ATESTADO.items()).encode()
        casos = [(valido, 0o100644, 0, len(valido), True),
                 (valido, 0o100664, 0, len(valido), False),
                 (valido, 0o100644, 1000, len(valido), False),
                 (valido, 0o010644, 0, len(valido), False),
                 (valido, 0o100644, 0, mod.MAX_ATESTADO + 1, False),
                 (b"x" * (mod.MAX_ATESTADO + 1), 0o100644, 0, 0, False),
                 (b"[", 0o100644, 0, 1, False), (b"\xff", 0o100644, 0, 1, False),
                 (b"", 0o100644, 0, 0, False)]
        for bruto, modo, uid, tamanho, sucesso in casos:
            arquivo = io.BytesIO(bruto)
            arquivo.fileno = lambda: 42
            info = SimpleNamespace(st_mode=modo, st_uid=uid, st_size=tamanho)
            with self.subTest(modo=modo, uid=uid, tamanho=tamanho, sucesso=sucesso), \
                    patch.object(Path, "lstat", return_value=SimpleNamespace(st_mode=0o040755, st_uid=0)), \
                    patch.object(mod.os, "open", return_value=42) as abrir, \
                    patch.object(mod.os, "fdopen", return_value=arquivo), \
                    patch.object(mod.os, "fstat", return_value=info):
                if sucesso:
                    self.assertEqual(mod.carregar_atestado(), ATESTADO)
                else:
                    with self.assertRaises(mod.Falha):
                        mod.carregar_atestado()
                self.assertEqual(abrir.call_args.args[0], mod.ATESTADO)
                self.assertTrue(abrir.call_args.args[1] & mod.os.O_NOFOLLOW)
            self.assertTrue(arquivo.closed)

    def test_consumidor_limpa_ambiente_e_saida_nao_afirma_identidade_do_pat(self):
        mod.os.environ.update({mod.CHAVE: FICTICIA, "SSLKEYLOGFILE": "/nao-gravar",
                               "HTTPS_PROXY": "http://nao-usar", "SUPABASE_PROJECT_ID": "outro"})
        def consultar(chave, atestado):
            self.assertEqual(chave, FICTICIA)
            self.assertEqual(mod.os.environ, {})
            return dict(PROJETO)
        saida = io.StringIO()
        with patch.object(mod, "consultar_projeto", side_effect=consultar), \
                contextlib.redirect_stdout(saida):
            self.assertEqual(mod.consumir(ATESTADO), 0)
        dados = json.loads(saida.getvalue())
        self.assertEqual(dados["projeto"], PROJETO)
        self.assertEqual(dados["resultado"], "OK")
        self.assertNotIn("principal", dados)
        self.assertNotIn(FICTICIA, saida.getvalue())

    def test_guarda_falso_recusa_antes_de_injetar(self):
        for retornos in ([SimpleNamespace(returncode=1, stdout=b"")],
                         [SimpleNamespace(returncode=0, stdout=b"reservado")],
                         [SimpleNamespace(returncode=0, stdout=b"leitura"),
                          SimpleNamespace(returncode=3)]):
            with patch.object(mod.subprocess, "run", side_effect=retornos) as executar, \
                    patch.object(mod, "carregar_atestado") as ler, \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(mod.main([mod.OPERACAO]), 3)
            ler.assert_not_called()
            self.assertTrue(all(c.args[0][0] == "escrita-externa" for c in executar.call_args_list))

    def test_api_nao_pode_ecoar_credencial_na_saida_ou_no_erro(self):
        for chave in (FICTICIA, "ficticia-\"-barra\\-ensaio"):
            for erro in (False, True):
                mod.os.environ[mod.CHAVE] = chave
                saida = io.StringIO()
                falso = Mock(side_effect=mod.Falha("limite_api", retry_after=chave)) if erro else Mock(
                    return_value={**PROJETO, "name": chave})
                with self.subTest(erro=erro), patch.object(mod, "consultar_projeto", falso), \
                        contextlib.redirect_stdout(saida), self.assertRaises(mod.Falha) as falha:
                    mod.consumir(ATESTADO)
                self.assertEqual(falha.exception.dados["erro"], "resposta_invalida")
                self.assertEqual(saida.getvalue(), "")
                self.assertNotIn(chave, json.dumps(falha.exception.dados))

    def test_caminho_de_injecao_so_apos_guarda_e_atestado(self):
        ordem = []
        def executar(comando, **kwargs):
            ordem.append("secret-run")
            self.assertEqual(comando[:3], ["secret-run", mod.CHAVE, "--"])
            self.assertEqual(comando[-1], mod.OPERACAO)
            self.assertNotIn(FICTICIA, " ".join(comando))
            return SimpleNamespace(returncode=0)
        with patch.object(mod, "guarda", side_effect=lambda op: ordem.append("guarda")), \
                patch.object(mod, "carregar_atestado", side_effect=lambda: ordem.append("atestado") or ATESTADO), \
                patch.object(mod.subprocess, "run", side_effect=executar):
            self.assertEqual(mod.main([mod.OPERACAO]), 0)
        self.assertEqual(ordem, ["guarda", "atestado", "secret-run"])


if __name__ == "__main__":
    unittest.main()
