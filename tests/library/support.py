"""Ajudantes compartilhados dos testes da Library.

Um teste de navegador herda de BrowserCase e roda duas vezes, uma por perfil de
PROFILES (quem multiplica é o run.py). Cada teste ganha um aparelho novo, com o
armazenamento limpo; páginas abertas no mesmo teste dividem o mesmo aparelho.
Cada teste ganha também um Supabase de mentira (self.supabase), o mesmo em todos
os aparelhos do teste: nenhum pedido sai para o Supabase de verdade.
"""
import json
import re
import time
import unittest
from urllib.parse import parse_qsl, urlsplit
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent.parent
APP = ROOT / "app"
# O único e-mail que a Library mostra (decisão do dono): rodapé, compra não achada, reembolso, página de obrigado.
SUPPORT_EMAIL = "support@thesacredtest.com"
# O da Library antiga, que só aparece nas páginas capturadas: tools/library-import troca por data-support.
OLD_SUPPORT = "support@mail.newsmethod1.online"
TIMEZONE = "America/New_York"

# perfil -> (motor, aparelho do Playwright)
PROFILES = {
    "iphone-webkit": ("webkit", "iPhone 13"),
    "android-chromium": ("chromium", "Pixel 7"),
}

# O WebKit não tem --mute-audio: o som da Library (WebAudio) passa por um ganho zero.
MUTE = """(() => {
  if (!window.AudioNode || !window.AudioDestinationNode) return;
  const connect = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (target, ...rest) {
    if (!(target instanceof AudioDestinationNode)) return connect.call(this, target, ...rest);
    const silence = this.context.createGain();
    silence.gain.value = 0;
    connect.call(this, silence);
    return connect.call(silence, target, ...rest);
  };
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () { this.muted = true; return play.call(this); };
})();"""

# Navegador que bloqueia os dados do site: tocar no armazenamento local lança erro.
# Use com self.context.add_init_script(BLOCKED_STORAGE), antes de abrir a página.
BLOCKED_STORAGE = (
    "Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('blocked', 'SecurityError'); } });"
)

# Aparelho sem espaço: daqui em diante nenhuma gravação entra. Use com page.evaluate(FULL_STORAGE).
FULL_STORAGE = (
    "() => { Storage.prototype.setItem = () => { throw new DOMException('full', 'QuotaExceededError'); }; }"
)

# A chave pública do projeto do Supabase, que a Library manda em todo pedido ao Auth e às tabelas.
SUPABASE_KEY = "sb_publishable_m1nHvu7TK4Eb3RnOGNVOoA_1PpXKeOy"
PASSWORD = "amen-1234"  # a senha dos compradores que os testes criam

_env = {"base_url": None, "playwright": None, "browsers": {}}


class FakeSupabase:
    """O projeto Supabase compartilhado, de mentira, dentro do navegador.

    Responde o que a Library pede: a função da conta (`link`, `set_password`, que encerra todas as
    sessões da conta, `status`, `forgot`), o Auth (entrar com e-mail e senha, renovar a sessão, sair),
    a tabela do Comprador da Library (só a própria linha, pelo e-mail da sessão, mesmo reembolsado) e a
    da Conta (só a própria linha, com a sessão viva, e só enquanto o comprador for `active` e já tiver
    criado a senha da Library, como a segurança de linha do schema.sql do projeto).
    Guarda cada pedido em self.requests e cada e-mail com Link de senha que a função mandaria em
    self.emails.
    """

    def __init__(self):
        self.buyers = {}  # e-mail -> {"name", "status", "password_set": já criou a senha da Library}
        self.links = {}  # token -> {"email", "used"}
        self.passwords = {}  # e-mail -> senha da conta no Auth
        self.access = {}  # token de acesso -> e-mail
        self.refresh = {}  # token de renovação -> {"email", "used"}: vale uma vez, e mais 10 s depois de usado
        self.accounts = {}  # e-mail -> o estado da Library guardado na Conta
        self.requests = []  # {"method", "path", "query", "headers", "body"}
        self.emails = []  # {"to", "kind": "link" (pedido na entrada) ou "forgot", "token"}
        self.offline = False  # True: todo pedido falha como sem internet
        self._count = 0

    def buyer(self, email, name, status="active", password=None):
        """Um Comprador da Library (password: ele já criou a senha)."""
        self.buyers[email] = {"name": name, "status": status, "password_set": bool(password)}
        if password:
            self.passwords[email] = password

    def link(self, email):
        """Um Link de senha novo para o e-mail; devolve o token."""
        self._count += 1
        token = f"link-token-{self._count}"
        self.links[token] = {"email": email, "used": False}
        return token

    def inbox(self, email):
        """O endereço do botão do último e-mail com Link de senha que chegou para este e-mail."""
        sent = [e for e in self.emails if e["to"] == email]
        assert sent, f"nenhum e-mail para {email}"
        return f"/app/welcome/#link={sent[-1]['token']}"

    def revoke(self, email):
        """A sessão do e-mail deixa de valer no servidor (ex.: a senha mudou noutro aparelho)."""
        self.access = {t: owner for t, owner in self.access.items() if owner != email}
        self.refresh = {t: entry for t, entry in self.refresh.items() if entry["email"] != email}

    def user_id(self, email):
        """O id da conta do e-mail no Auth (o que a Library manda ao gravar a Conta)."""
        return f"user-{email}"

    def calls(self, path):
        """Os pedidos feitos a este caminho (ex.: "/auth/v1/token")."""
        return [r for r in self.requests if r["path"] == path]

    def install(self, context):
        context.route(re.compile(r"^https://[^/]+\.supabase\.co/"), self._handle)

    def _session(self, email):
        self._count += 1
        access, refresh = f"access-{self._count}", f"refresh-{self._count}"
        self.access[access] = email
        self.refresh[refresh] = {"email": email, "used": None}
        return 200, {
            "access_token": access, "token_type": "bearer", "expires_in": 3600, "refresh_token": refresh,
            "user": {"id": self.user_id(email), "email": email},
        }

    def _by_email(self, body):
        """status e forgot, pelo e-mail digitado na entrada (o limite de um e-mail a cada 5 minutos é do servidor)."""
        email = body.get("email")
        email = email.strip().lower() if isinstance(email, str) else ""
        if not email:
            return 400, {"error": "bad_request"}
        buyer = self.buyers.get(email)
        active = bool(buyer) and buyer["status"] == "active"
        if body["action"] == "forgot":
            if active:  # o reembolsado não recebe nada, e ouve a mesma resposta
                self.emails.append({"to": email, "kind": "forgot", "token": self.link(email)})
            return 200, {"ok": True}
        if not buyer:
            return 200, {"state": "not_found"}
        if not active:
            return 200, {"state": "refunded"}
        if email in self.passwords:
            return 200, {"state": "password"}
        self.emails.append({"to": email, "kind": "link", "token": self.link(email)})
        return 200, {"state": "link_sent"}

    def _account(self, body):
        if body.get("action") in ("status", "forgot"):
            return self._by_email(body)
        token = body.get("token")
        link = self.links.get(token) if isinstance(token, str) else None
        if not link:
            return 404, {"error": "invalid"}
        if link["used"]:
            return 410, {"error": "used"}
        email = link["email"]
        if self.buyers.get(email, {}).get("status") != "active":
            return 403, {"error": "refunded"}
        if body.get("action") == "link":
            return 200, {"email": email}
        if body.get("action") != "set_password":
            return 400, {"error": "unknown_action"}
        password = body.get("password")
        if not isinstance(password, str) or len(password) < 6:
            return 400, {"error": "weak"}
        self.passwords[email] = password
        self.buyers[email]["password_set"] = True
        self.revoke(email)  # só a senha nova abre a conta: todas as sessões de antes acabam
        for other in self.links.values():
            if other["email"] == email:
                other["used"] = True
        return 200, {"email": email}

    def _answer(self, method, path, query, headers, body):
        if path == "/functions/v1/library-account" and method == "POST":
            return self._account(body)
        if path == "/auth/v1/token" and method == "POST" and headers.get("apikey") == SUPABASE_KEY:
            grant = query.get("grant_type", "")
            if grant == "password":
                email = str(body.get("email", "")).strip().lower()
                if email in self.passwords and self.passwords[email] == body.get("password"):
                    return self._session(email)
                return 400, {"code": 400, "error_code": "invalid_credentials", "msg": "Invalid login credentials"}
            if grant == "refresh_token":
                # Como o Supabase: o token usado ainda vale por 10 s (a página que saiu no meio da renovação
                # não guardou o token novo, e a próxima usa o velho).
                entry = self.refresh.get(body.get("refresh_token"))
                if entry and (entry["used"] is None or time.monotonic() - entry["used"] < 10):
                    entry["used"] = entry["used"] or time.monotonic()
                    return self._session(entry["email"])
                return 400, {"code": 400, "error_code": "refresh_token_not_found", "msg": "Invalid Refresh Token"}
        if path == "/auth/v1/logout" and method == "POST" and headers.get("apikey") == SUPABASE_KEY:
            # scope=local: só a sessão deste aparelho deixa de valer
            access = headers.get("authorization", "").removeprefix("Bearer ")
            if self.access.pop(access, None) is None:
                return 401, {"code": 401, "msg": "invalid JWT"}
            self.refresh.pop(access.replace("access-", "refresh-"), None)
            return 204, None
        if path.startswith("/rest/v1/") and headers.get("apikey") == SUPABASE_KEY:
            email = self.access.get(headers.get("authorization", "").removeprefix("Bearer "))
            if not email:
                return 401, {"code": "PGRST301", "message": "JWT expired"}
            mine = self.buyers.get(email)  # a política só deixa ler a própria linha, mesmo reembolsado
            if path == "/rest/v1/library_buyers" and method == "GET":
                return 200, [{column: mine[column] for column in query.get("select", "name").split(",")}] if mine else []
            active = bool(mine) and mine["status"] == "active" and mine["password_set"]
            if path == "/rest/v1/library_accounts" and method == "GET":
                return 200, [{"state": self.accounts[email]}] if active and email in self.accounts else []
            upsert = "resolution=merge-duplicates" in headers.get("prefer", "")
            if path == "/rest/v1/library_accounts" and method == "POST" and upsert:
                if not active or body.get("user_id") != self.user_id(email) or not isinstance(body.get("state"), dict):
                    return 403, {"code": "42501", "message": "new row violates row-level security policy"}
                # O jsonb do Postgres não guarda a ordem das chaves.
                self.accounts[email] = json.loads(json.dumps(body["state"], sort_keys=True))
                return 201, None
        return 404, {"message": f"Supabase de mentira não conhece {method} {path}"}

    def respond(self, method, url, headers, post_data):
        """Responde um pedido ao Supabase: devolve (status, cabeçalhos, corpo).

        url: o endereço inteiro ou só o caminho com a query (ex.: "/auth/v1/token?grant_type=password");
        headers: os cabeçalhos do pedido, com os nomes em minúsculas. Usado pelo navegador da bateria
        (install) e pelo tests/library/preview.py.
        """
        cors = {
            "access-control-allow-origin": "*",
            "access-control-allow-headers": "authorization, apikey, content-type, x-client-info",
            "access-control-allow-methods": "GET, POST, PATCH, OPTIONS",
        }
        if method == "OPTIONS":
            return 204, cors, ""
        url = urlsplit(url)
        try:
            body = json.loads(post_data or "null")
        except ValueError:
            body = None
        query = dict(parse_qsl(url.query))
        self.requests.append({"method": method, "path": url.path, "query": query, "headers": headers, "body": body})
        status, answer = self._answer(method, url.path, query, headers, body or {})
        return status, {**cors, "content-type": "application/json"}, "" if answer is None else json.dumps(answer)

    def _handle(self, route):
        request = route.request
        if self.offline and request.method != "OPTIONS":
            return route.abort("internetdisconnected")
        status, headers, body = self.respond(request.method, request.url, request.headers, request.post_data)
        route.fulfill(status=status, headers=headers, body=body)


def configure(base_url):
    _env["base_url"] = base_url.rstrip("/")


def base_url():
    return _env["base_url"]


def shutdown():
    for browser in _env["browsers"].values():
        browser.close()
    _env["browsers"].clear()
    if _env["playwright"]:
        _env["playwright"].stop()
        _env["playwright"] = None


def _browser(profile):
    if profile not in _env["browsers"]:
        if not _env["playwright"]:
            from playwright.sync_api import sync_playwright

            _env["playwright"] = sync_playwright().start()
        engine = PROFILES[profile][0]
        args = ["--mute-audio"] if engine == "chromium" else []
        _env["browsers"][profile] = getattr(_env["playwright"], engine).launch(headless=True, args=args)
    return _env["browsers"][profile]


def library_pages():
    """Endereço de cada página da Library, tirado dos index.html de app/.

    Os endereços antigos que só redirecionam (vitrines de antes de 04/12/2026) ficam de fora.
    """
    pages = []
    for index in sorted(APP.rglob("index.html")):
        if 'http-equiv="refresh"' in index.read_text():
            continue
        folder = index.parent.relative_to(ROOT).as_posix()
        pages.append(f"/{folder}/")
    return pages


class BrowserCase(unittest.TestCase):
    """Base dos testes de navegador. Não rode direto: use o run.py."""

    profile = None  # preenchido pelo run.py

    def setUp(self):
        if self.profile is None:
            self.skipTest("teste de navegador: rode por tests/library/run.py")
        self.supabase = FakeSupabase()
        self.context = None
        self.new_device()
        self.addCleanup(lambda: self.context.close())

    def new_device(self):
        """Troca o aparelho do teste por um novo: armazenamento limpo e relógio de volta ao real."""
        if self.context:
            self.context.close()
        browser = _browser(self.profile)
        device = _env["playwright"].devices[PROFILES[self.profile][1]]
        self.context = browser.new_context(
            **device, base_url=base_url(), timezone_id=TIMEZONE, locale="en-US"
        )
        self.context.set_default_timeout(10_000)
        self.context.add_init_script(MUTE)
        self.supabase.install(self.context)

    def set_clock(self, when):
        """Fixa a data e a hora do aparelho, ex.: "2026-11-29 09:00" (hora de TIMEZONE).

        Vale para todas as páginas do teste, inclusive as já abertas. Chame de
        novo para adiantar o relógio; os temporizadores continuam correndo.
        """
        moment = datetime.fromisoformat(when).replace(tzinfo=ZoneInfo(TIMEZONE))
        self.context.clock.set_fixed_time(moment)

    def new_page(self, now=None):
        """Página nova no aparelho do teste. Na primeira, o armazenamento está limpo."""
        if now:
            self.set_clock(now)
        return self.context.new_page()

    def named_page(self, name="Maria", now=None, email="maria@example.com"):
        """Página de um Comprador da Library (nome do Lead: name) que já criou a senha e entrou neste aparelho.

        Volta parada em /app/welcome/; o teste segue com page.goto("/app/...").
        """
        self.supabase.buyer(email, name, password=PASSWORD)
        page = self.new_page(now)
        page.goto("/app/welcome/")
        self.assertIs(page.evaluate("([email, password]) => Library.signIn(email, password)", [email, PASSWORD]), True)
        return page

    def open_password_link(self, name="Maria", email="maria@example.com", now=None, address="/app/welcome/"):
        """O Comprador da Library toca no botão do E-mail da Library: abre "Create your password".

        address: outra entrada (ex.: "/app/welcome/?next=..."); o token vai depois do #.
        """
        self.supabase.buyer(email, name)
        page = self.new_page(now)
        page.goto(f"{address}#link={self.supabase.link(email)}")
        return page

    def until(self, page, check, what):
        """Espera check() ficar verdadeiro, ex.: a Conta no Supabase de mentira (ela grava em segundo plano)."""
        deadline = time.monotonic() + 5
        while not check():
            self.assertLess(time.monotonic(), deadline, what)
            page.wait_for_timeout(50)

    def create_password(self, page, password=PASSWORD):
        """Na tela "Create your password", escreve a senha e confirma."""
        page.get_by_label("Choose a password").fill(password)
        page.get_by_role("button", name="Create my password").click()


def held(page, pattern):
    """Segura o arquivo pedido até o teste soltar (route.continue_()): a rede lenta do celular.

    Abra a página com page.goto(..., wait_until="commit"); a lista recebe o pedido quando ele chega.
    """
    routes = []
    page.route(pattern, lambda route: routes.append(route))
    return routes


def release(page, routes):
    """Solta o arquivo segurado por held(), esperando o pedido chegar se ainda não chegou."""
    while not routes:
        page.wait_for_timeout(50)
    routes.pop().continue_()
    page.unroute_all()  # daqui em diante a rede volta ao normal (recarregar, voltar)
