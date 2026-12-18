import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main  # noqa: E402


class ServidorFalso(BaseHTTPRequestHandler):
    ultimo_payload = None

    def log_message(self, *a):
        pass

    def _json(self, obj, codigo=200):
        corpo = json.dumps(obj).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/v1/models":
            self._json({"data": [{"id": "modelo-de-teste"}]})
        else:
            self._json({"erro": "não achei"}, 404)

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        ServidorFalso.ultimo_payload = json.loads(self.rfile.read(tamanho) or b"{}")
        ultima = ServidorFalso.ultimo_payload["messages"][-1]["content"]
        if ultima == "explodir":
            self._json({"erro": "falha simulada"}, 500)
        elif ultima == "resposta-estranha":
            self._json({"qualquer": "coisa"})
        else:
            self._json({"choices": [{"message": {"role": "assistant",
                                                  "content": f"eco do servidor: {ultima}"}}]})


class TestClienteLocal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), ServidorFalso)
        cls.url = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def test_verificar_saude_lista_modelos(self):
        self.assertEqual(main.verificar_saude(self.url), ["modelo-de-teste"])

    def test_enviar_mensagem_e_payload(self):
        hist = [{"role": "user", "content": "olá servidor"}]
        resposta = main.enviar_mensagem(self.url, "modelo-de-teste", hist)
        self.assertEqual(resposta, "eco do servidor: olá servidor")
        self.assertEqual(ServidorFalso.ultimo_payload["model"], "modelo-de-teste")
        self.assertEqual(ServidorFalso.ultimo_payload["messages"], hist)

    def test_erro_http_vira_mensagem_clara(self):
        with self.assertRaises(main.ErroChat) as ctx:
            main.enviar_mensagem(self.url, "m", [{"role": "user", "content": "explodir"}])
        self.assertIn("HTTP 500", str(ctx.exception))

    def test_resposta_estranha_vira_erro(self):
        with self.assertRaises(main.ErroChat):
            main.enviar_mensagem(self.url, "m", [{"role": "user", "content": "resposta-estranha"}])

    def test_sem_servidor_erro_claro(self):
        with self.assertRaises(main.ErroChat) as ctx:
            main.verificar_saude("http://127.0.0.1:1", timeout=2)
        self.assertIn("--demo", str(ctx.exception))

    def test_demo_se_identifica_como_demonstracao(self):
        for msg in ("oi", "qual a capital da França?", "qualquer coisa"):
            self.assertTrue(main.resposta_demo(msg).startswith(main.ROTULO_DEMO), msg)

    def test_historico_salva_e_carrega(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = str(Path(tmp) / "h.json")
            hist = [{"role": "user", "content": "oi"}, {"role": "assistant", "content": "olá"}]
            main.salvar_historico(caminho, hist)
            self.assertEqual(main.carregar_historico(caminho), hist)
            self.assertIn("você: oi", main.formatar_historico(hist))

    def test_historico_inexistente_e_invalido(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main.carregar_historico(str(Path(tmp) / "nada.json")), [])
            ruim = Path(tmp) / "ruim.json"
            ruim.write_text("{quebrado", encoding="utf-8")
            with self.assertRaises(main.ErroChat):
                main.carregar_historico(str(ruim))

    def test_url_invalida(self):
        with self.assertRaises(main.ErroChat):
            main.normalizar_url("localhost:8080")

    def test_cli_mensagem_demo_e_comandos(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist = str(Path(tmp) / "h.json")
            self.assertEqual(main.main(["--demo", "--historico", hist, "--mensagem", "oi"]), 0)
            dados = json.loads(Path(hist).read_text(encoding="utf-8"))
            self.assertEqual(len(dados), 2)
            self.assertIn("demonstração", dados[1]["content"])


if __name__ == "__main__":
    unittest.main()
