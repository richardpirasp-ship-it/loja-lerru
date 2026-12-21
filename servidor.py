#!/usr/bin/env python3
"""
Servidor local para a Loja Lerru Paris
Abre automaticamente no navegador com hot-reload
Execute: python3 servidor.py
Depois acesse http://localhost:8000
"""

import http.server
import json
import socketserver
import os
import sys
import webbrowser
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PORT = 8000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
DADOS_DIRETORIO = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Lerru Paris"
ARQUIVO_PEDIDOS = DADOS_DIRETORIO / "pedidos-lerru.json"
PEDIDOS_LOCK = threading.Lock()


def ler_pedidos_servidor():
    if not ARQUIVO_PEDIDOS.exists():
        return []
    dados = json.loads(ARQUIVO_PEDIDOS.read_text(encoding="utf-8-sig"))
    if not isinstance(dados, list):
        raise ValueError("Arquivo de pedidos inválido")
    return dados


def salvar_pedidos_servidor(pedidos):
    DADOS_DIRETORIO.mkdir(parents=True, exist_ok=True)
    temporario = ARQUIVO_PEDIDOS.with_suffix(".tmp")
    temporario.write_text(json.dumps(pedidos, ensure_ascii=False), encoding="utf-8")
    temporario.replace(ARQUIVO_PEDIDOS)

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def log_message(self, format, *args):
        # Log mais bonito
        print(f"[{time.strftime('%H:%M:%S')}] {format % args}")

    def origem_local_permitida(self):
        origem = self.headers.get("Origin")
        return origem in (None, "null", "http://localhost:8000", "http://127.0.0.1:8000")

    def enviar_json(self, status, dados):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        origem = self.headers.get("Origin")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Access-Control-Allow-Origin", origem or "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(corpo)

    def do_OPTIONS(self):
        if urlsplit(self.path).path.startswith("/api/"):
            if not self.origem_local_permitida():
                self.send_error(403)
                return
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin") or "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()
            return
        super().do_OPTIONS()

    def do_GET(self):
        if urlsplit(self.path).path == "/api/pedidos":
            if not self.origem_local_permitida():
                self.enviar_json(403, {"erro": "Origem não permitida"})
                return
            try:
                with PEDIDOS_LOCK:
                    pedidos = ler_pedidos_servidor()
                self.enviar_json(200, {"pedidos": pedidos})
            except Exception as erro:
                self.enviar_json(500, {"erro": str(erro)})
            return
        super().do_GET()

    def do_POST(self):
        caminho = urlsplit(self.path).path
        if caminho not in ("/api/pedidos", "/api/pedidos/status", "/api/pedidos/fornecedor"):
            self.send_error(404)
            return
        if not self.origem_local_permitida():
            self.enviar_json(403, {"erro": "Origem não permitida"})
            return
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if tamanho <= 0 or tamanho > 1024 * 1024:
                raise ValueError("Pedido inválido")
            dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            token = str(dados.get("origemToken") or "")
            if not token:
                raise ValueError("Pedido sem identificação")
            with PEDIDOS_LOCK:
                pedidos = ler_pedidos_servidor()
                indice = next((i for i, pedido in enumerate(pedidos) if str(pedido.get("origemToken") or "") == token), None)
                if caminho == "/api/pedidos/status":
                    if indice is None:
                        self.enviar_json(404, {"erro": "Pedido não encontrado"})
                        return
                    status = str(dados.get("status") or "")
                    if status not in ("aberto", "a receber", "pago", "em separacao", "separado", "entregue", "cancelado"):
                        raise ValueError("Status inválido")
                    pedidos[indice]["status"] = status
                    for campo in ("pagamentoConfirmado", "liberadoGil", "dataPagamento", "controleEntrega"):
                        if campo in dados:
                            pedidos[indice][campo] = dados[campo]
                elif caminho == "/api/pedidos/fornecedor":
                    if indice is None:
                        self.enviar_json(404, {"erro": "Pedido não encontrado"})
                        return
                    pedidos[indice]["pagoFornecedor"] = dados.get("pagoFornecedor") is True
                elif indice is None:
                    pedidos.append(dados)
                else:
                    pedidos[indice] = {**pedidos[indice], **dados}
                salvar_pedidos_servidor(pedidos)
            self.enviar_json(200, {"ok": True})
        except (ValueError, json.JSONDecodeError) as erro:
            self.enviar_json(400, {"erro": str(erro)})
        except Exception as erro:
            self.enviar_json(500, {"erro": str(erro)})

def open_browser():
    """Abre o navegador após 1 segundo"""
    time.sleep(1)
    webbrowser.open(f'http://localhost:{PORT}')
    print(f"\n✓ Navegador aberto automaticamente em http://localhost:{PORT}")

def run_server():
    """Inicia o servidor HTTP"""
    class ServidorLocal(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True

    with ServidorLocal(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"""
╔════════════════════════════════════════╗
║   🌹 Loja Lerru Paris - Servidor Local 🌹   ║
╚════════════════════════════════════════╝

✓ Servidor rodando em:  http://localhost:{PORT}
✓ Pasta:                {DIRECTORY}
✓ Arquivo:              {os.path.join(DIRECTORY, 'index.html')}

📝 Dicas:
  • Salve o index.html e recarregue o navegador (Ctrl+R)
  • Para parar o servidor: Ctrl+C
  • Abra Dev Tools com F12 para ver o console

""")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n✓ Servidor encerrado. Até logo!")

if __name__ == '__main__':
    if "--no-browser" not in sys.argv:
        # Abre o navegador em background
        browser_thread = threading.Thread(target=open_browser, daemon=True)
        browser_thread.start()
    
    # Inicia o servidor
    run_server()
