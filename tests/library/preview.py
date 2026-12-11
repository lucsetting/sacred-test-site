#!/usr/bin/env python3
"""Prévia da Library para abrir à mão no navegador, com o mesmo Supabase de mentira da bateria.

    python3 tests/library/preview.py

Sobe o site numa porta livre de 127.0.0.1 e responde os pedidos ao Supabase com o FakeSupabase de
support.py (o library.js servido aponta para /supabase/ deste servidor). Compradores de demonstração,
todos @example.com: um Lead sem senha (o endereço do Link de senha sai na tela), um com senha, um
reembolsado e um e-mail que não comprou. Cada e-mail com Link de senha que a função mandaria
("Forgot password?", link pedido na entrada) também sai na tela. Roda até Ctrl-C; nada fica guardado.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run  # noqa: E402
import support  # noqa: E402

LIBRARY_JS = "/app/assets/library.js"
REAL = "var SUPABASE = 'https://rlnfpgbtlrnitbulvwkh.supabase.co';"
LOCAL = "var SUPABASE = location.origin + '/supabase';"

fake = support.FakeSupabase()


class Handler(run.Handler):
    def do_GET(self):
        if self.path.startswith("/supabase/"):
            return self.supabase()
        if self.path.split("?")[0] != LIBRARY_JS:
            return super().do_GET()
        code = (support.APP / "assets" / "library.js").read_text()
        if REAL not in code:
            sys.exit("library.js não tem mais o endereço do Supabase que a prévia troca: atualize REAL em preview.py")
        self.send(200, {"content-type": "text/javascript; charset=utf-8", "cache-control": "no-store"}, code.replace(REAL, LOCAL))

    def do_POST(self):
        self.supabase()

    def supabase(self):
        size = int(self.headers.get("content-length") or 0)
        before = len(fake.emails)
        headers = {k.lower(): v for k, v in self.headers.items()}
        status, answer_headers, body = fake.respond(self.command, self.path.removeprefix("/supabase"), headers, self.rfile.read(size).decode() or None)
        self.send(status, answer_headers, body)
        for email in fake.emails[before:]:
            print(f"\nE-mail com Link de senha para {email['to']} ({email['kind']}): {origin}/app/welcome/#link={email['token']}", flush=True)

    def send(self, status, headers, body):
        data = body.encode()
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        if status != 204:
            self.wfile.write(data)


if __name__ == "__main__":
    server = run.Server(("127.0.0.1", 0), lambda *args, **kw: Handler(*args, directory=str(support.ROOT), **kw))
    origin = f"http://127.0.0.1:{server.server_address[1]}"
    fake.buyer("grace@example.com", "Grace")
    fake.buyer("ruth@example.com", "Ruth", password=support.PASSWORD)
    fake.buyer("ron@example.com", "Ron", status="refunded", password=support.PASSWORD)
    print(f"""Prévia da Library em {origin} (Ctrl-C para parar)

  Lead sem senha, pelo Link de senha:  {origin}/app/welcome/#link={fake.link("grace@example.com")}
  Comprador com senha:                 {origin}/app/welcome/   ruth@example.com / {support.PASSWORD}
  Reembolsado:                         {origin}/app/welcome/   ron@example.com
  Não comprou:                         {origin}/app/welcome/   stranger@example.com
""", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
