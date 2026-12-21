"""Protótipo isolado para testar o acompanhamento local de pedidos fictícios."""

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from datetime import date, timedelta
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LerruTeste" / "pedidos.sqlite3"
STATUSES = ("novo", "em separação", "enviado à fábrica", "separado", "entregue")
SESSIONS = {}
SESSION_TTL = 8 * 60 * 60


@contextmanager
def connection():
    db = sqlite3.connect(DATABASE, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with connection() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                role TEXT PRIMARY KEY, salt TEXT NOT NULL, password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT, cliente TEXT NOT NULL,
                entrega TEXT NOT NULL, itens TEXT NOT NULL, andamento TEXT NOT NULL,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS factory_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL,
                telefone TEXT NOT NULL UNIQUE
            );
            """
        )


def password_hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 300000).hex()


def valid_password(password):
    return isinstance(password, str) and 8 <= len(password) <= 256


def validar_itens(itens):
    if isinstance(itens, str) and itens.strip() and len(itens) <= 500:
        return [itens.strip()]
    if not isinstance(itens, list) or not 1 <= len(itens) <= 50:
        raise ValueError("Informe os produtos e suas quantidades.")
    resultado = []
    for item in itens:
        if not isinstance(item, dict):
            raise ValueError("Produto inválido.")
        nome, descricao, quantidade = item.get("nome"), item.get("descricao"), item.get("quantidade")
        if not isinstance(nome, str) or not nome.strip() or len(nome) > 200:
            raise ValueError("Informe o nome exato de cada produto.")
        if not isinstance(descricao, str) or not descricao.strip() or len(descricao) > 500:
            raise ValueError("Informe a variação ou descrição de cada produto.")
        if type(quantidade) is not int or not 1 <= quantidade <= 10000:
            raise ValueError("Informe uma quantidade inteira entre 1 e 10000.")
        resultado.append({"nome": nome.strip(), "descricao": descricao.strip(), "quantidade": quantidade})
    return resultado


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {format % args}")

    def send_json(self, status, payload, headers=None):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def body_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 65536:
            raise ValueError("Tamanho de dados inválido.")
        data = json.loads(self.rfile.read(length))
        if not isinstance(data, dict):
            raise ValueError("Dados inválidos.")
        return data

    def local_request(self):
        host = self.headers.get("Host", "")
        return host in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")

    def session(self):
        cookie = SimpleCookie()
        cookie.load(self.headers.get("Cookie", ""))
        token = cookie["lerru_teste"].value if "lerru_teste" in cookie else ""
        session = SESSIONS.get(token)
        if session and session["expires"] > time.monotonic():
            return token, session
        SESSIONS.pop(token, None)
        return None, None

    def do_GET(self):
        if not self.local_request():
            return self.send_json(403, {"error": "Acesso permitido somente pelo computador local."})
        path = urlsplit(self.path).path
        if path == "/":
            content = (ROOT / "teste_compartilhado.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(content)
            return
        if path == "/api/session":
            with connection() as db:
                configured = db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 2
            _, session = self.session()
            return self.send_json(200, {"configured": configured, "role": session["role"] if session else None, "csrf": session["csrf"] if session else None})
        if path == "/api/orders":
            _, session = self.session()
            if not session:
                return self.send_json(401, {"error": "Entre para continuar."})
            with connection() as db:
                rows = db.execute("SELECT id, cliente, entrega, itens, andamento, criado_em FROM orders ORDER BY id DESC").fetchall()
            orders = [dict(row) for row in rows]
            for order in orders:
                order["itens"] = json.loads(order["itens"])
            return self.send_json(200, {"orders": orders})
        if path == "/api/contacts":
            _, session = self.session()
            if not session:
                return self.send_json(401, {"error": "Entre para continuar."})
            if session["role"] != "supplier":
                return self.send_json(403, {"error": "Somente o fornecedor acessa os contatos."})
            with connection() as db:
                rows = db.execute("SELECT id, nome, telefone FROM factory_contacts ORDER BY nome, id").fetchall()
            return self.send_json(200, {"contacts": [dict(row) for row in rows]})
        self.send_json(404, {"error": "Página não encontrada."})

    def do_POST(self):
        if not self.local_request():
            return self.send_json(403, {"error": "Acesso permitido somente pelo computador local."})
        origin = self.headers.get("Origin")
        if origin != f"http://{self.headers.get('Host')}":
            return self.send_json(403, {"error": "Origem inválida."})
        try:
            data = self.body_json()
        except (ValueError, json.JSONDecodeError):
            return self.send_json(400, {"error": "Dados inválidos."})
        path = urlsplit(self.path).path
        if path == "/api/setup":
            admin, supplier = data.get("admin"), data.get("supplier")
            if not valid_password(admin) or not valid_password(supplier) or admin == supplier:
                return self.send_json(400, {"error": "Use senhas diferentes com pelo menos 8 caracteres."})
            with connection() as db:
                db.execute("BEGIN IMMEDIATE")
                if db.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
                    return self.send_json(409, {"error": "O acesso já foi configurado."})
                for role, password in (("admin", admin), ("supplier", supplier)):
                    salt = secrets.token_hex(16)
                    db.execute("INSERT INTO users VALUES (?, ?, ?)", (role, salt, password_hash(password, salt)))
                if db.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
                    for cliente, itens, dias in (
                        ("Cliente Exemplo Ana", "Perfume 15 ml × 2", 1),
                        ("Cliente Exemplo Bruno", "Creme × 1, Body Splash × 2", 2),
                        ("Cliente Exemplo Carla", "Aromatizador × 1, Kit × 1", 3),
                    ):
                        db.execute("INSERT INTO orders(cliente, entrega, itens, andamento) VALUES (?, ?, ?, ?)", (cliente, (date.today() + timedelta(days=dias)).isoformat(), json.dumps([itens], ensure_ascii=False), "novo"))
            return self.send_json(200, {"ok": True})
        if path == "/api/login":
            role, password = data.get("role"), data.get("password")
            if role not in ("admin", "supplier") or not valid_password(password):
                return self.send_json(401, {"error": "Acesso inválido."})
            with connection() as db:
                user = db.execute("SELECT salt, password_hash FROM users WHERE role = ?", (role,)).fetchone()
            if not user or not hmac.compare_digest(password_hash(password, user["salt"]), user["password_hash"]):
                return self.send_json(401, {"error": "Acesso inválido."})
            token = secrets.token_urlsafe(32)
            csrf = secrets.token_urlsafe(32)
            SESSIONS[token] = {"role": role, "csrf": csrf, "expires": time.monotonic() + SESSION_TTL}
            return self.send_json(200, {"ok": True}, {"Set-Cookie": f"lerru_teste={token}; HttpOnly; SameSite=Strict; Path=/"})
        token, session = self.session()
        if not session:
            return self.send_json(401, {"error": "Entre para continuar."})
        if not hmac.compare_digest(self.headers.get("X-CSRF-Token", ""), session["csrf"]):
            return self.send_json(403, {"error": "Sessão inválida. Entre novamente."})
        if path == "/api/logout":
            SESSIONS.pop(token, None)
            return self.send_json(200, {"ok": True}, {"Set-Cookie": "lerru_teste=; Max-Age=0; HttpOnly; SameSite=Strict; Path=/"})
        if path == "/api/orders":
            if session["role"] != "admin":
                return self.send_json(403, {"error": "Somente o administrador cria pedidos."})
            cliente, entrega, itens = data.get("cliente"), data.get("entrega"), data.get("itens")
            if not all(isinstance(x, str) and x.strip() and len(x) <= 500 for x in (cliente, entrega)):
                return self.send_json(400, {"error": "Informe cliente e data."})
            try:
                itens = validar_itens(itens)
            except ValueError as error:
                return self.send_json(400, {"error": str(error)})
            try:
                if date.fromisoformat(entrega).isoformat() != entrega:
                    raise ValueError("Data inválida.")
            except ValueError:
                return self.send_json(400, {"error": "Data de entrega inválida."})
            with connection() as db:
                db.execute("INSERT INTO orders(cliente, entrega, itens, andamento) VALUES (?, ?, ?, ?)", (cliente.strip(), entrega, json.dumps(itens, ensure_ascii=False), "novo"))
            return self.send_json(201, {"ok": True})
        if path == "/api/status":
            if session["role"] != "supplier":
                return self.send_json(403, {"error": "Somente o fornecedor altera o andamento."})
            order_id, status = data.get("id"), data.get("status")
            if type(order_id) is not int or status not in STATUSES:
                return self.send_json(400, {"error": "Pedido ou andamento inválido."})
            if status == "enviado à fábrica":
                return self.send_json(400, {"error": "Confirme o envio pela lista para a fábrica."})
            with connection() as db:
                cursor = db.execute("UPDATE orders SET andamento = ? WHERE id = ?", (status, order_id))
                if cursor.rowcount != 1:
                    return self.send_json(404, {"error": "Pedido não encontrado."})
            return self.send_json(200, {"ok": True})
        if path == "/api/contacts":
            if session["role"] != "supplier":
                return self.send_json(403, {"error": "Somente o fornecedor cadastra contatos."})
            nome, telefone = data.get("nome"), data.get("telefone")
            if not isinstance(nome, str) or not nome.strip() or len(nome.strip()) > 80:
                return self.send_json(400, {"error": "Informe o nome do contato."})
            if not isinstance(telefone, str) or not re.fullmatch(r"[0-9+() .-]{10,25}", telefone):
                return self.send_json(400, {"error": "Informe o telefone com código do país e DDD."})
            numero = re.sub(r"\D", "", telefone)
            if not 10 <= len(numero) <= 15 or numero.startswith("0"):
                return self.send_json(400, {"error": "Informe o telefone com código do país e DDD."})
            try:
                with connection() as db:
                    db.execute("INSERT INTO factory_contacts(nome, telefone) VALUES (?, ?)", (nome.strip(), numero))
            except sqlite3.IntegrityError:
                return self.send_json(409, {"error": "Este telefone já está cadastrado."})
            return self.send_json(201, {"ok": True})
        if path == "/api/factory-sent":
            if session["role"] != "supplier":
                return self.send_json(403, {"error": "Somente o fornecedor confirma o envio."})
            ids = data.get("ids")
            if not isinstance(ids, list) or not 1 <= len(ids) <= 200 or any(type(i) is not int or i <= 0 for i in ids) or len(set(ids)) != len(ids):
                return self.send_json(400, {"error": "Selecione pedidos válidos."})
            with connection() as db:
                db.execute("BEGIN IMMEDIATE")
                marks = ",".join("?" for _ in ids)
                rows = db.execute(f"SELECT id, andamento FROM orders WHERE id IN ({marks})", ids).fetchall()
                if len(rows) != len(ids) or any(row["andamento"] not in ("novo", "em separação") for row in rows):
                    return self.send_json(409, {"error": "Algum pedido já mudou de andamento. Atualize e confira a seleção."})
                db.execute(f"UPDATE orders SET andamento = ? WHERE id IN ({marks})", ["enviado à fábrica", *ids])
            return self.send_json(200, {"ok": True})
        self.send_json(404, {"error": "Operação não encontrada."})


def main():
    initialize()
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("TESTE LOCAL APENAS: http://127.0.0.1:8765", flush=True)
    print("Não publique este protótipo na internet. Ctrl+C para encerrar.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
