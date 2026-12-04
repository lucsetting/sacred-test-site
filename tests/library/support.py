"""Ajudantes compartilhados dos testes da Library.

Um teste de navegador herda de BrowserCase e roda duas vezes, uma por perfil de
PROFILES (quem multiplica é o run.py). Cada teste ganha um aparelho novo, com o
armazenamento limpo; páginas abertas no mesmo teste dividem o mesmo aparelho.
"""
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent.parent
APP = ROOT / "app"
SUPPORT_EMAIL = "support@mail.newsmethod1.online"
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

_env = {"base_url": None, "playwright": None, "browsers": {}}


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

    def named_page(self, name="Maria", now=None):
        """Página de um comprador que já disse o primeiro nome.

        Volta parada em /app/welcome/; o teste segue com page.goto("/app/...").
        """
        page = self.new_page(now)
        page.goto("/app/welcome/")
        page.evaluate("name => Library.setName(name)", name)
        return page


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
