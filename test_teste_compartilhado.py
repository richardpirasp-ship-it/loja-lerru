import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import teste_compartilhado as app


class SharedOrdersTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = patch.object(app, "DATABASE", Path(self.temp.name) / "test.sqlite3")
        self.db.start()
        app.SESSIONS.clear()
        app.initialize()
        self.server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.host = f"127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.db.stop()
        self.temp.cleanup()

    def request(self, method, path, body=None, cookie=None, csrf=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port)
        headers = {"Host": self.host, "Origin": f"http://{self.host}"}
        if cookie:
            headers["Cookie"] = cookie
        if csrf:
            headers["X-CSRF-Token"] = csrf
        payload = None if body is None else json.dumps(body)
        if body is not None:
            headers["Content-Type"] = "application/json"
        conn.request(method, path, payload, headers)
        response = conn.getresponse()
        result = json.loads(response.read())
        status, cookie_header = response.status, response.getheader("Set-Cookie")
        conn.close()
        return status, result, cookie_header

    def login(self, role, password):
        status, _, cookie = self.request("POST", "/api/login", {"role": role, "password": password})
        self.assertEqual(status, 200)
        cookie = cookie.split(";", 1)[0]
        _, state, _ = self.request("GET", "/api/session", cookie=cookie)
        return cookie, state["csrf"]

    def test_supplier_can_track_but_not_create_orders(self):
        self.assertEqual(self.request("GET", "/api/orders")[0], 401)
        status, _, _ = self.request("POST", "/api/setup", {"admin": "admin-test-pass", "supplier": "supplier-test-pass"})
        self.assertEqual(status, 200)
        self.assertEqual(self.request("POST", "/api/setup", {"admin": "other-pass", "supplier": "other-pass-2"})[0], 409)
        admin, admin_csrf = self.login("admin", "admin-test-pass")
        supplier, supplier_csrf = self.login("supplier", "supplier-test-pass")
        order = {"cliente": "Teste Cliente", "entrega": "2026-12-20", "itens": "Perfume × 2"}
        self.assertEqual(self.request("POST", "/api/orders", order, supplier, supplier_csrf)[0], 403)
        self.assertEqual(self.request("POST", "/api/orders", order, admin, admin_csrf)[0], 201)
        status, data, _ = self.request("GET", "/api/orders", cookie=supplier)
        self.assertEqual(status, 200)
        self.assertEqual(len(data["orders"]), 4)
        self.assertEqual(set(data["orders"][0]), {"id", "cliente", "entrega", "itens", "andamento", "criado_em"})
        order_id = data["orders"][0]["id"]
        self.assertEqual(self.request("POST", "/api/status", {"id": order_id, "status": "separado"}, admin, admin_csrf)[0], 403)
        _, unchanged, _ = self.request("GET", "/api/orders", cookie=admin)
        self.assertEqual(unchanged["orders"][0]["andamento"], "novo")
        self.assertEqual(self.request("POST", "/api/status", {"id": order_id, "status": "separado"}, supplier)[0], 403)
        self.assertEqual(self.request("POST", "/api/status", {"id": order_id, "status": "separado"}, supplier, supplier_csrf)[0], 200)
        _, refreshed, _ = self.request("GET", "/api/orders", cookie=admin)
        self.assertEqual(refreshed["orders"][0]["andamento"], "separado")
        self.assertEqual(self.request("POST", "/api/status", {"id": 9999, "status": "separado"}, supplier, supplier_csrf)[0], 404)
        self.assertEqual(self.request("POST", "/api/logout", {}, supplier, supplier_csrf)[0], 200)
        self.assertEqual(self.request("GET", "/api/orders", cookie=supplier)[0], 401)
        with app.connection() as db:
            self.assertEqual(db.execute("SELECT andamento FROM orders WHERE id = ?", (order_id,)).fetchone()[0], "separado")
            db.execute("DELETE FROM users")
        self.assertEqual(self.request("POST", "/api/setup", {"admin": "new-admin-pass", "supplier": "new-supplier-pass"})[0], 200)
        with app.connection() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 4)

    def test_supplier_contacts_and_batch_confirmation(self):
        self.request("POST", "/api/setup", {"admin": "admin-test-pass", "supplier": "supplier-test-pass"})
        admin, admin_csrf = self.login("admin", "admin-test-pass")
        supplier, supplier_csrf = self.login("supplier", "supplier-test-pass")
        contact = {"nome": "Fábrica de teste", "telefone": "+55 (11) 99999-9999"}
        self.assertEqual(self.request("GET", "/api/contacts", cookie=admin)[0], 403)
        self.assertEqual(self.request("POST", "/api/contacts", contact, admin, admin_csrf)[0], 403)
        self.assertEqual(self.request("POST", "/api/contacts", {"nome": "Teste", "telefone": "abc"}, supplier, supplier_csrf)[0], 400)
        self.assertEqual(self.request("POST", "/api/contacts", contact, supplier, supplier_csrf)[0], 201)
        self.assertEqual(self.request("POST", "/api/contacts", contact, supplier, supplier_csrf)[0], 409)
        _, contacts, _ = self.request("GET", "/api/contacts", cookie=supplier)
        self.assertEqual(contacts["contacts"][0]["telefone"], "5511999999999")
        self.assertEqual(self.request("POST", "/api/factory-sent", {"ids": [1]}, admin, admin_csrf)[0], 403)
        self.assertEqual(self.request("POST", "/api/status", {"id": 1, "status": "enviado à fábrica"}, supplier, supplier_csrf)[0], 400)
        self.assertEqual(self.request("POST", "/api/factory-sent", {"ids": [1, 1]}, supplier, supplier_csrf)[0], 400)
        self.assertEqual(self.request("POST", "/api/status", {"id": 2, "status": "separado"}, supplier, supplier_csrf)[0], 200)
        self.assertEqual(self.request("POST", "/api/factory-sent", {"ids": [1, 2]}, supplier, supplier_csrf)[0], 409)
        _, orders, _ = self.request("GET", "/api/orders", cookie=supplier)
        self.assertEqual(next(p for p in orders["orders"] if p["id"] == 1)["andamento"], "novo")
        self.assertEqual(self.request("POST", "/api/factory-sent", {"ids": [1, 3]}, supplier, supplier_csrf)[0], 200)
        self.assertEqual(self.request("POST", "/api/factory-sent", {"ids": [1, 3]}, supplier, supplier_csrf)[0], 409)
        _, orders, _ = self.request("GET", "/api/orders", cookie=admin)
        self.assertEqual(next(p for p in orders["orders"] if p["id"] == 1)["andamento"], "enviado à fábrica")

    def test_exact_product_details_are_preserved(self):
        self.request("POST", "/api/setup", {"admin": "admin-test-pass", "supplier": "supplier-test-pass"})
        admin, csrf = self.login("admin", "admin-test-pass")
        supplier, _ = self.login("supplier", "supplier-test-pass")
        items = [
            {"nome": "Fantastic", "descricao": "Perfume 15ml", "quantidade": 2},
            {"nome": "Fantastic", "descricao": "Perfume 50ml", "quantidade": 1},
            {"nome": "Kit Fantastic", "descricao": "Fantastic 50ml, Body Indeternity", "quantidade": 1},
        ]
        order = {"cliente": "Cliente teste", "entrega": "2026-12-20", "itens": items}
        self.assertEqual(self.request("POST", "/api/orders", order, admin, csrf)[0], 201)
        _, response, _ = self.request("GET", "/api/orders", cookie=supplier)
        self.assertEqual(response["orders"][0]["itens"], items)
        self.assertIsInstance(response["orders"][1]["itens"][0], str)

        for invalid in (
            {"nome": "Fantastic", "descricao": "", "quantidade": 1},
            {"nome": "Fantastic", "descricao": "15ml", "quantidade": 0},
            {"nome": "Fantastic", "descricao": "15ml", "quantidade": True},
        ):
            order["itens"] = [invalid]
            self.assertEqual(self.request("POST", "/api/orders", order, admin, csrf)[0], 400)


if __name__ == "__main__":
    unittest.main()
