"""Criar a senha pelo Link de senha e entrar com a sessão do Supabase (ticket 33, ADR 0004)."""
import re
from urllib.parse import quote

from playwright.sync_api import expect

from support import BLOCKED_STORAGE, PASSWORD, SUPPORT_EMAIL, BrowserCase, base_url

SCRIPT = "/app/p/time-to-flourish/script/"


def skip_install(page):
    """Na primeira vez no aparelho, depois de entrar, o caminho passa uma vez pelo passo a passo de instalar."""
    page.get_by_role("link", name="Skip for now").click()


class LinkDeSenha(BrowserCase):
    def test_password_link_creates_the_password_and_greets_by_the_lead_name(self):
        page = self.open_password_link("Mary Ann", "mary@example.com", now="2026-11-29 09:00")

        expect(page.get_by_role("heading", level=1)).to_have_text("Create your password")
        expect(page.get_by_label("Your email", exact=True)).to_have_value("mary@example.com")
        expect(page.get_by_label("Your email", exact=True)).not_to_be_editable()
        expect(page.get_by_label("What is your first name?")).to_be_hidden()
        self.create_password(page)
        skip_install(page)

        expect(page).to_have_url(re.compile(r"/app/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Mary Ann.")
        # a senha foi criada pelo token do link e a Library entrou com e-mail e senha no Auth
        created = [r["body"] for r in self.supabase.calls("/functions/v1/library-account") if r["body"]["action"] == "set_password"]
        self.assertEqual(created, [{"action": "set_password", "token": "link-token-1", "password": PASSWORD}])
        signed = self.supabase.calls("/auth/v1/token")
        self.assertEqual([(r["query"]["grant_type"], r["body"]) for r in signed], [("password", {"email": "mary@example.com", "password": PASSWORD})])

    def test_used_invalid_and_refunded_links_say_so_and_create_nothing(self):
        self.supabase.buyer("ron@example.com", "Ron", status="refunded")
        used = self.supabase.link("mary@example.com")
        self.supabase.buyer("mary@example.com", "Mary")
        self.supabase.links[used]["used"] = True
        cases = {
            used: "This link was already used to create your password.",
            "not-a-real-link": "This link is not valid. Please tap the button in your Library email again.",
            self.supabase.link("ron@example.com"): "This purchase was refunded, so the Library is closed.",
        }
        for token, message in cases.items():
            with self.subTest(message):
                page = self.new_page()
                page.goto(f"/app/welcome/#link={token}")
                expect(page.get_by_role("heading", level=1)).to_have_text("Create your password")
                expect(page.get_by_role("alert")).to_have_text(message)
                expect(page.get_by_label("Choose a password")).to_be_hidden()
                expect(page.get_by_role("link", name=SUPPORT_EMAIL)).to_be_visible()
                page.close()
        self.assertEqual(self.supabase.passwords, {})

    def test_a_short_password_is_refused_before_anything_is_sent(self):
        page = self.open_password_link()
        self.create_password(page, "12345")

        expect(page.get_by_role("alert")).to_have_text("Please choose a password with at least 6 letters or numbers.")
        expect(page).to_have_url(re.compile(r"/app/welcome/#link="))
        self.assertEqual([r["body"]["action"] for r in self.supabase.calls("/functions/v1/library-account")], ["link"])

        self.create_password(page, "123456")
        page.get_by_role("link", name="Skip for now").click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        self.assertEqual(self.supabase.passwords, {"maria@example.com": "123456"})

    def test_the_name_from_the_purchase_is_in_every_script_without_being_asked(self):
        page = self.open_password_link("Zuleide", "zuleide@example.com")
        expect(page.get_by_label("Choose a password")).to_be_visible()
        expect(page.get_by_label("What is your first name?")).to_be_hidden()
        self.create_password(page)
        skip_install(page)

        page.goto(SCRIPT)
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Zuleide")
        page.goto("/app/p/key-to-prosperity/practice/")
        expect(page.locator("[data-name]").first).to_have_text("Zuleide")

    def test_a_page_opened_without_a_session_goes_to_the_entry_and_back_after_the_password(self):
        page = self.new_page()
        page.goto("/app/journal/?from=reminder")
        expect(page).to_have_url(base_url() + "/app/welcome/?next=" + quote("/app/journal/?from=reminder", safe=""))
        entry = page.url
        page.close()

        page = self.open_password_link(address=entry)
        self.create_password(page)
        skip_install(page)
        expect(page).to_have_url(base_url() + "/app/journal/?from=reminder")

    def test_an_expired_session_is_renewed_when_a_page_opens(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        first = page.evaluate("() => Library.session().access_token")

        self.set_clock("2026-11-29 11:00")  # a sessão vale uma hora
        page.goto("/app/")
        page.wait_for_function("first => Library.session().access_token !== first", arg=first)
        expect(page).to_have_url(base_url() + "/app/")
        self.assertEqual([r["query"]["grant_type"] for r in self.supabase.calls("/auth/v1/token")], ["password", "refresh_token"])

        page.goto("/app/")  # renovada, não pede de novo
        expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")
        self.assertEqual(len(self.supabase.calls("/auth/v1/token")), 2)

    def test_a_session_the_server_refuses_goes_to_the_entry(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        self.supabase.revoke("maria@example.com")

        self.set_clock("2026-11-29 11:00")
        page.goto("/app/journal/")
        expect(page).to_have_url(base_url() + "/app/welcome/?next=" + quote("/app/journal/", safe=""))
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome")
        self.assertIsNone(page.evaluate("() => Library.session()"))

    def test_without_internet_an_expired_session_keeps_the_library_open(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        self.supabase.offline = True

        self.set_clock("2026-11-29 11:00")
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")
        page.wait_for_timeout(300)  # a tentativa de renovar falhou sem internet
        expect(page).to_have_url(base_url() + "/app/")
        self.assertIsNotNone(page.evaluate("() => Library.session()"))

    def test_another_buyers_link_on_the_same_phone_opens_that_buyers_library(self):
        page = self.open_password_link("Maria", "maria@example.com")
        self.create_password(page)
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        page.evaluate("() => Library.set('notes', {'kp-practice-d1-a': 'my line'})")
        page.close()

        page = self.open_password_link("Joe", "joe@example.com")
        self.create_password(page)
        expect(page.get_by_role("heading", level=1)).to_have_text(re.compile("Joe"))  # instalar não volta
        self.assertIsNone(page.evaluate("() => Library.get('notes')"))
        self.assertEqual(page.evaluate("() => Library.session().email"), "joe@example.com")
        page.close()

        page = self.open_password_link("Maria", "maria@example.com")  # "Forgot password?" manda outro link
        self.create_password(page, "another-pass")
        expect(page.get_by_role("heading", level=1)).to_have_text(re.compile("Maria"))
        page.goto("/app/p/key-to-prosperity/practice/")
        expect(page.locator('[data-note="kp-practice-d1-a"]')).to_have_value("my line")

    def test_a_new_password_ends_every_session_and_this_phone_signs_in_with_it(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        old = page.evaluate("() => Library.session().refresh_token")
        page.goto("/app/")
        page.goto(f"/app/welcome/#link={self.supabase.link('maria@example.com')}")  # "Forgot password?" neste celular
        self.create_password(page, "another-pass")
        skip_install(page)

        expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")
        self.assertNotIn(old, self.supabase.refresh)  # o servidor encerrou as sessões de antes da senha nova
        self.assertIn(page.evaluate("() => Library.session().refresh_token"), self.supabase.refresh)
        page.goto("/app/journal/")
        expect(page).to_have_url(base_url() + "/app/journal/")

    def test_with_storage_blocked_the_password_is_created_and_no_session_goes_into_the_tab(self):
        self.context.add_init_script(BLOCKED_STORAGE)
        page = self.open_password_link()
        self.create_password(page)

        expect(page.get_by_role("alert")).to_contain_text("this browser does not let the Library keep you signed in")
        self.assertEqual(self.supabase.passwords, {"maria@example.com": PASSWORD})
        tab = page.evaluate("() => window.name")  # o que o próximo site aberto nesta aba conseguiria ler
        for secret in ("access-", "refresh-", PASSWORD):
            self.assertNotIn(secret, tab)
        page.goto("/app/")
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))
