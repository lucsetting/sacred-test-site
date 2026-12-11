"""Instalar a Library no celular (ticket 9)."""
import json
import re
import struct
from urllib.parse import quote, urljoin, urlsplit

from playwright.sync_api import expect

from support import PASSWORD, SUPPORT_EMAIL, BrowserCase, base_url, library_pages

STEPS = "/app/welcome/install/"
IPHONE_STEPS = [
    re.compile(r"^\s*1\s*Tap the Share button at the bottom of the screen"),
    re.compile(r"^\s*2\s*Slide the list up and tap Add to Home Screen"),
    re.compile(r"^\s*3\s*Tap Add, at the top right"),
    re.compile(r"^\s*4\s*Find the gold book on your home screen and tap it"),
]
ANDROID_STEPS = [
    re.compile(r"^\s*1\s*Tap the three dots at the top right of the screen"),
    re.compile(r"^\s*2\s*Tap Add to Home screen"),
    re.compile(r"^\s*3\s*Tap Install \(or Add\)"),
    re.compile(r"^\s*4\s*Find the gold book on your home screen and tap it"),
]

# O que o Chrome do Android faz quando o site pode ser instalado: avisa a página e espera ela chamar prompt().
OFFER_INSTALL = """() => {
  const offer = new Event('beforeinstallprompt', { cancelable: true });
  window.installDialogs = 0;
  offer.prompt = () => { window.installDialogs += 1; return Promise.resolve(); };
  offer.userChoice = Promise.resolve({ outcome: 'accepted' });
  window.dispatchEvent(offer);
}"""

IN_ANOTHER_APP = "First, open this page in your browser"
NOT_SAFARI = "On iPhone this only works in Safari"
COMPUTER = "You are on a computer"
IN_THE_BROWSER = (
    "What you already marked here in the browser (your mornings and your journal) may not appear in the gold book."
    " If so, continue from the gold book from now on."
)
# quem abre a página (navegador que se apresenta assim) -> (aviso que aparece, aba já escolhida)
OTHER_BROWSERS = {
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
    "[FBAN/FBIOS;FBAV/470.0.0.40.103;FBDV/iPhone14,5;FBSN/iOS;FBSV/17.5]": (IN_ANOTHER_APP, "iPhone"),
    "Mozilla/5.0 (Linux; Android 14; Pixel 7 Build/UQ1A.240205.002; wv) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Version/4.0 Chrome/126.0.6478.134 Mobile Safari/537.36": (IN_ANOTHER_APP, "Android"),
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "CriOS/126.0.6478.153 Mobile/15E148 Safari/604.1": (NOT_SAFARI, "iPhone"),
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/17.5 Safari/605.1.15": (COMPUTER, "iPhone"),
}


def sign_in(page, email):
    """Entra pela entrada: o e-mail, depois a senha."""
    page.get_by_label("What is your email?").fill(email)
    page.get_by_role("button", name="Continue").click()
    page.get_by_label("Your password").fill(PASSWORD)
    page.get_by_role("button", name="Sign in").click()


class Instalar(BrowserCase):
    def test_library_leads_to_the_steps_for_this_phone(self):
        mine, other = ("iPhone", "Android") if self.profile == "iphone-webkit" else ("Android", "iPhone")
        for shortcut in ("Install the app on your phone", "Install the app on my phone"):
            with self.subTest(shortcut):
                page = self.named_page("Maria")
                page.goto("/app/")
                page.get_by_role("link", name=re.compile(shortcut)).click()

                expect(page).to_have_url(re.compile(STEPS + "$"))
                expect(page.get_by_role("heading", level=1)).to_have_text("Put the library on your phone")
                expect(page.get_by_role("tab", name=mine)).to_have_attribute("aria-selected", "true")
                expect(page.get_by_role("tab", name=other)).to_have_attribute("aria-selected", "false")
                page.close()

    def test_buyer_picks_iphone_or_android_and_sees_that_phones_steps(self):
        page = self.named_page("Maria")
        page.goto(STEPS)
        steps = page.get_by_role("listitem").filter(visible=True)

        page.get_by_role("tab", name="Android").click()
        expect(page.get_by_role("tab", name="Android")).to_have_attribute("aria-selected", "true")
        expect(page.get_by_role("tab", name="iPhone")).to_have_attribute("aria-selected", "false")
        expect(steps).to_have_text(ANDROID_STEPS)
        expect(page.get_by_role("img", name="Chrome menu on Android with Add to Home screen highlighted")).to_be_visible()
        expect(page.get_by_role("img", name="iPhone share menu with Add to Home Screen highlighted")).to_be_hidden()

        page.get_by_role("tab", name="iPhone").click()
        expect(page.get_by_role("tab", name="iPhone")).to_have_attribute("aria-selected", "true")
        expect(steps).to_have_text(IPHONE_STEPS)
        expect(page.get_by_role("img", name="iPhone share menu with Add to Home Screen highlighted")).to_be_visible()
        expect(page.get_by_role("img", name="Chrome menu on Android with Add to Home screen highlighted")).to_be_hidden()

    def test_the_gold_book_asks_for_email_and_password_never_the_first_name(self):
        page = self.named_page("Maria")
        page.goto(STEPS)

        # tudo o que a página traz, inclusive a aba fechada e os avisos de outros aparelhos
        everything = page.locator("main").text_content().replace(SUPPORT_EMAIL, "")
        self.assertNotRegex(everything, re.compile(r"first name|@", re.I))
        for phone in ("iPhone", "Android"):
            page.get_by_role("tab", name=phone).click()
            last = page.get_by_role("listitem").filter(visible=True).last
            expect(last).to_contain_text("Find the gold book on your home screen and tap it")
            expect(last).to_contain_text("sign in with your email and password")

    def test_first_visit_passes_once_through_the_install_steps(self):
        for leave in ("Done, open my library", "Skip for now"):
            with self.subTest(leave):
                self.new_device()
                page = self.new_page(now="2026-11-29 09:00")
                page.goto("/app/?from=link")
                expect(page.get_by_text("Step 1 of 2")).to_be_visible()
                entry = page.url
                page.close()
                page = self.open_password_link(address=entry)  # o botão do E-mail da Library
                expect(page.get_by_text("Step 1 of 2")).to_be_visible()
                self.create_password(page)

                expect(page.get_by_text("Step 2 of 2")).to_be_visible()
                expect(page.get_by_role("heading", level=1)).to_have_text("Put the library on your phone")
                page.get_by_role("link", name=leave).click()

                expect(page).to_have_url(re.compile(r"/app/\?from=link$"))
                expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
                page.close()

                page = self.new_page()
                page.goto("/app/")
                expect(page).to_have_url(re.compile(r"/app/$"))
                expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")

                page.goto("/app/welcome/")  # quem volta à entrada e entra de novo não passa pelo instalar outra vez
                sign_in(page, "maria@example.com")
                expect(page).to_have_url(re.compile(r"/app/$"))

    def test_steps_reopened_in_the_phones_own_browser_still_lead_where_the_buyer_was_going(self):
        # "First, open this page in your browser": o navegador do celular ainda não tem a sessão
        page = self.new_page(now="2026-11-29 09:00")
        page.goto(STEPS + "?next=" + quote("/app/?from=link", safe=""))
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))
        entry = page.url
        page.close()
        page = self.open_password_link(address=entry)
        self.create_password(page)

        expect(page.get_by_role("heading", level=1)).to_have_text("Put the library on your phone")
        page.get_by_role("link", name="Done, open my library").click()
        expect(page).to_have_url(re.compile(r"/app/\?from=link$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")

    def test_install_steps_only_send_the_buyer_into_the_library(self):
        page = self.named_page("Maria")
        outside = (
            "https://example.com/",
            "//example.com/app/",
            "/thrive/",
            "/app/../thrive/",
            "/app//example.com",
            "/app/\\example.com",
            "javascript:alert(1)",
            "/app/welcome/",
        )
        for target, lands in [(target, "/app/") for target in outside] + [("/app/?from=link#today", "/app/?from=link#today")]:
            with self.subTest(target):
                page.goto(STEPS + "?next=" + quote(target, safe=""))
                expect(page.get_by_role("link", name="Skip for now")).to_have_attribute("href", lands)
                page.get_by_role("link", name="Done, open my library").click()
                expect(page).to_have_url(base_url() + lands)

    def test_android_installs_in_one_tap_when_the_phone_offers_it(self):
        page = self.named_page("Maria")
        page.goto(STEPS)
        page.get_by_role("tab", name="Android").click()
        one_tap = page.get_by_role("button", name="Add to my home screen")
        expect(one_tap).to_be_hidden()

        page.evaluate(OFFER_INSTALL)
        expect(page.get_by_text("Your phone can do it in one tap:")).to_be_visible()
        expect(page.get_by_role("listitem").filter(visible=True)).to_have_text(ANDROID_STEPS)
        page.get_by_role("tab", name="iPhone").click()
        expect(one_tap).to_be_hidden()

        page.get_by_role("tab", name="Android").click()
        one_tap.click()
        self.assertEqual(page.evaluate("() => window.installDialogs"), 1)
        expect(one_tap).to_be_hidden()

        page.evaluate("() => window.dispatchEvent(new Event('appinstalled'))")
        expect(page.get_by_role("heading", level=1)).to_have_text("You're all set")
        expect(page.get_by_text("The library is already on your phone.")).to_be_visible()
        expect(page.get_by_role("tab")).to_have_count(0)

    def test_page_says_what_to_do_first_outside_the_phones_own_browser(self):
        page = self.named_page("Maria")
        page.goto(STEPS)
        for hint in (IN_ANOTHER_APP, NOT_SAFARI, COMPUTER):
            expect(page.get_by_text(hint)).to_be_hidden()

        for agent, (shown, tab) in OTHER_BROWSERS.items():
            with self.subTest(agent):
                self.new_device()
                self.context.add_init_script(
                    "Object.defineProperty(navigator, 'userAgent', { get: () => %s });" % json.dumps(agent)
                )
                page = self.named_page("Maria")
                page.goto(STEPS)

                for hint in (IN_ANOTHER_APP, NOT_SAFARI, COMPUTER):
                    if hint == shown:
                        expect(page.get_by_text(hint)).to_be_visible()
                    else:
                        expect(page.get_by_text(hint)).to_be_hidden()
                expect(page.get_by_role("tab", name=tab)).to_have_attribute("aria-selected", "true")

    def test_iphone_steps_say_to_install_now_and_always_open_from_the_gold_book(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(STEPS)
        page.get_by_role("tab", name="iPhone").click()
        note = page.get_by_text("Then always open your library from the gold book.")
        expect(page.get_by_text("On iPhone, do this now", exact=True)).to_be_visible()
        expect(note).to_have_text(
            "Then always open your library from the gold book."
            " Safari may clear what a website keeps on your phone after some days without a visit."
        )
        # quem ainda não marcou nada no navegador não tem o que perder
        expect(page.get_by_text(IN_THE_BROWSER)).to_be_hidden()

        page.get_by_role("tab", name="Android").click()
        expect(note).to_be_hidden()
        expect(page.get_by_text("On iPhone, do this now", exact=True)).to_be_hidden()

    def test_iphone_steps_tell_who_already_has_progress_that_the_icon_may_start_without_it(self):
        for progress in ("a Morning", "a Journal line"):
            with self.subTest(progress):
                self.new_device()
                page = self.named_page("Maria", now="2026-11-29 07:30")
                if progress == "a Morning":
                    page.goto("/app/p/time-to-flourish/script/")
                    page.get_by_role("button", name="Amen. I prayed today.").click()
                else:
                    page.goto("/app/journal/")
                    page.get_by_label("Where did I see God's hand today?").fill("a stranger held the door")
                    page.get_by_role("button", name="Save my journal").click()
                    expect(page.get_by_text("Saved.")).to_be_visible()

                page.goto(STEPS)
                page.get_by_role("tab", name="iPhone").click()
                expect(page.get_by_text(IN_THE_BROWSER)).to_be_visible()
                page.get_by_role("tab", name="Android").click()
                expect(page.get_by_text(IN_THE_BROWSER)).to_be_hidden()


# Como cada celular diz à página que ela foi aberta pelo ícone da tela inicial.
FROM_ICON = {
    "iphone-webkit": "Object.defineProperty(navigator, 'standalone', { get: () => true });",
    "android-chromium": """(() => {
      const matchMedia = window.matchMedia.bind(window);
      window.matchMedia = query =>
        /display-mode:\\s*standalone/.test(query) ? { matches: true, media: query } : matchMedia(query);
    })();""",
}


def png_size(body):
    """(largura, altura) de uma imagem PNG; None se não for PNG."""
    if body[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", body[16:24])


class Instalada(BrowserCase):
    """O que o celular lê para pôr a Library na tela inicial, e o que ela abre a partir do ícone.

    O Playwright não instala de verdade: os testes leem o manifesto como o celular lê
    e abrem a página no modo de tela que o ícone usa.
    """

    def manifest(self, page):
        address = page.locator('link[rel="manifest"]').evaluate("link => link.href")
        response = page.request.get(address)
        self.assertEqual(response.status, 200, address)
        return address, response.json()

    def icon_page(self):
        """Página aberta pelo ícone da tela inicial.

        O navegador de teste não troca o modo de tela, então ele passa a responder à
        página o que cada celular responde quando aberto pelo ícone.
        """
        page = self.new_page()
        page.add_init_script(FROM_ICON[self.profile])
        return page

    def test_manifest_starts_and_stays_inside_the_library(self):
        page = self.named_page("Maria")
        address, manifest = self.manifest(page)

        self.assertEqual(urlsplit(address).path, "/app/manifest.webmanifest")
        self.assertEqual(manifest["start_url"], "/app/")
        self.assertEqual(manifest["scope"], "/app/")
        self.assertEqual(manifest["name"], "My Blessings Library")
        self.assertEqual(manifest["short_name"], "My Blessings")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(
            sorted((icon["sizes"], icon["purpose"], icon["type"]) for icon in manifest["icons"]),
            [("192x192", "any", "image/png"), ("512x512", "any", "image/png"), ("512x512", "maskable", "image/png")],
        )
        for icon in manifest["icons"]:
            with self.subTest(icon["src"]):
                response = page.request.get(urljoin(address, icon["src"]))
                self.assertEqual(response.status, 200)
                self.assertEqual("%dx%d" % png_size(response.body()), icon["sizes"])

    def test_every_page_carries_the_manifest_and_the_iphone_home_screen_icon(self):
        page = self.named_page("Maria")
        for address in library_pages():
            with self.subTest(address):
                page.goto(address)
                self.assertEqual(urlsplit(self.manifest(page)[0]).path, "/app/manifest.webmanifest")
                icon = page.locator('link[rel="apple-touch-icon"]').evaluate("link => link.href")
                response = page.request.get(icon)
                self.assertEqual(response.status, 200, icon)
                self.assertEqual(png_size(response.body()), (180, 180))
                self.assertEqual(
                    page.locator('meta[name="apple-mobile-web-app-title"]').get_attribute("content"), "My Blessings"
                )

    def test_installed_library_opens_on_the_library_not_on_the_funnel(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        address, manifest = self.manifest(page)
        start = urljoin(address, manifest["start_url"])
        page.close()

        icon = self.icon_page()  # no Android o ícone divide os dados com o navegador
        icon.goto(start)
        expect(icon).to_have_url(base_url() + "/app/")
        expect(icon).to_have_title("My Blessings Library")
        expect(icon.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        expect(icon.get_by_alt_text("Time To Flourish")).to_be_visible()

    def test_iphone_icon_starts_fresh_asks_to_sign_in_and_goes_straight_in(self):
        self.named_page("Maria", now="2026-11-29 09:00").close()  # usou no navegador antes de instalar
        self.new_device()  # no iPhone o ícone guarda os dados separado do Safari
        self.set_clock("2026-11-29 09:00")

        icon = self.icon_page()
        icon.goto("/app/")
        expect(icon).to_have_url(re.compile(r"/app/welcome/\?next="))  # sem sessão no ícone, a entrada
        expect(icon.get_by_role("heading", level=1)).to_have_text("Welcome")
        expect(icon.get_by_label("What is your first name?")).to_have_count(0)
        sign_in(icon, "maria@example.com")  # o ícone não passa pelo passo a passo de instalar

        expect(icon.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        expect(icon).to_have_url(base_url() + "/app/")

    def test_from_the_icon_nothing_asks_to_install_again(self):
        self.named_page("Maria").close()
        icon = self.icon_page()

        icon.goto(STEPS + "?next=" + quote("/app/?from=reminder", safe=""))
        expect(icon.get_by_role("heading", level=1)).to_have_text("You're all set")
        expect(icon.get_by_text("The library is already on your phone.")).to_be_visible()
        expect(icon.get_by_text("Step 2 of 2")).to_be_hidden()
        expect(icon.get_by_role("tab")).to_have_count(0)
        expect(icon.get_by_role("listitem")).to_have_count(0)
        icon.get_by_role("link", name="Open my library").click()
        expect(icon).to_have_url(base_url() + "/app/?from=reminder")
