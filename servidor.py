#!/usr/bin/env python3
"""
Servidor local para a Loja Lerru Paris
Abre automaticamente no navegador com hot-reload
Execute: python3 servidor.py
Depois acesse http://localhost:8000
"""

import http.server
import socketserver
import os
import webbrowser
import threading
import time
from pathlib import Path

PORT = 8000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def log_message(self, format, *args):
        # Log mais bonito
        print(f"[{time.strftime('%H:%M:%S')}] {format % args}")

def open_browser():
    """Abre o navegador após 1 segundo"""
    time.sleep(1)
    webbrowser.open(f'http://localhost:{PORT}')
    print(f"\n✓ Navegador aberto automaticamente em http://localhost:{PORT}")

def run_server():
    """Inicia o servidor HTTP"""
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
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
    # Abre o navegador em background
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Inicia o servidor
    run_server()
