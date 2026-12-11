"""Entrar na Library (ticket 2; desde o ticket 33, pela sessão: o Link de senha e o nome da compra;
desde o ticket 27, a entrada com e-mail e senha)."""
import re
from urllib.parse import quote

from playwright.sync_api import expect

from support import FULL_STORAGE, PASSWORD, SUPPORT_EMAIL, BrowserCase, base_url, library_pages


def skip_install(page):
    """Na primeira vez, depois de entrar, o caminho passa uma vez pelo passo a passo de instalar (ticket 9)."""
    page.get_by_role("link", name="Skip for now").click()


class Entrada(BrowserCase):
    def test_first_visit_by_the_password_link_greets_by_the_name_from_the_purchase(self):
        page = self.open_password_link("Maria", "maria@example.com", now="2026-11-29 09:00")
        self.create_password(page)
        skip_install(page)

        expect(page).to_have_url(re.compile(r"/app/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        expect(page.get_by_text("Sunday, November 29")).to_be_visible()
        self.assertEqual(page.evaluate("() => Library.email()"), "maria@example.com")

    def test_next_visit_on_the_same_phone_goes_straight_in(self):
        self.named_page("Maria", now="2026-11-29 09:00").close()

        page = self.new_page()
        page.goto("/app/")

        expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")
        expect(page).to_have_url(re.compile(r"/app/$"))
        expect(page.get_by_label("What is your first name?")).to_have_count(0)

    def test_greeting_follows_the_hour_after_the_first_visit(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")

        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Good morning, Maria.")
        expect(page.get_by_text("Begin the day with your Script.")).to_be_visible()

        self.set_clock("2026-11-29 20:30")
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Good evening, Maria.")

    def test_direct_link_to_any_page_without_a_session_goes_to_the_entry_and_comes_back(self):
        for address in library_pages():
            if address == "/app/welcome/":
                continue
            with self.subTest(address):
                self.new_device()
                page = self.new_page()
                page.goto(address + "?from=link")
                expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))
                entry = page.url
                page.close()

                page = self.open_password_link(address=entry)
                self.create_password(page)
                if address != "/app/welcome/install/":  # quem abriu o próprio passo a passo já está nele
                    skip_install(page)

                expect(page).to_have_url(re.compile(re.escape(address + "?from=link") + "$"))
                expect(page.get_by_label("What is your first name?")).to_have_count(0)

    def test_library_shows_the_cover_and_support_and_nothing_about_an_account(self):
        page = self.named_page("Maria")
        page.goto("/app/")

        cover = page.get_by_alt_text("Time To Flourish")
        expect(cover).to_be_visible()
        self.assertGreater(cover.evaluate("img => img.decode().then(() => img.naturalWidth)"), 0)
        support = page.get_by_role("link", name=SUPPORT_EMAIL)
        expect(support).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)
        for gone in ("Signed in as", "password", "Prayer Wall", "Circle Room", "surprise gift"):  # "Sign out": ticket 29
            expect(page.get_by_text(gone)).to_have_count(0)

    def test_every_shortcut_on_every_page_opens_something(self):
        page = self.named_page("Maria")
        for address in library_pages():
            with self.subTest(address):
                page.goto(address)
                targets = page.evaluate(
                    "() => [...document.querySelectorAll('a[href], img[src], link[href], script[src]')]"
                    ".map(el => el.href || el.src).filter(url => url.startsWith(location.origin))"
                )
                for target in sorted(set(targets)):
                    self.assertEqual(page.request.get(target).status, 200, target)

    def test_welcome_only_sends_the_buyer_back_into_the_library(self):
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
        for target in outside:
            with self.subTest(target):
                self.new_device()
                page = self.open_password_link(address="/app/welcome/?next=" + quote(target, safe=""))
                self.create_password(page)
                skip_install(page)

                expect(page).to_have_url(base_url() + "/app/")

    def test_name_is_written_as_plain_text(self):
        typed = '<img src=x onerror="document.title=1"><b>Ana</b>'
        page = self.open_password_link(typed)  # o nome que veio da compra
        self.create_password(page)
        skip_install(page)

        heading = page.get_by_role("heading", level=1)
        expect(heading).to_contain_text(typed[:40])
        self.assertEqual(heading.locator("img, b").count(), 0)
        self.assertEqual(page.title(), "My Blessings Library")

    def test_spaces_in_the_name_from_the_purchase_are_trimmed(self):
        page = self.open_password_link("  Mary   Ann  ")
        self.create_password(page)
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Mary Ann.")

    def test_copied_fonts_really_load(self):
        page = self.named_page("Maria")
        page.goto("/app/")
        page.evaluate("() => document.fonts.ready")

        loaded = page.evaluate(
            "() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/\"/g, ''))"
        )
        self.assertIn("Playfair Display", loaded)
        self.assertIn("Inter", loaded)
        family = "el => getComputedStyle(el).fontFamily"
        self.assertRegex(page.get_by_role("heading", level=1).evaluate(family), r'^"?Playfair Display')
        self.assertRegex(page.locator("body").evaluate(family), r'^"?Inter')

    def test_what_a_page_saves_is_still_there_after_closing_and_reopening(self):
        page = self.named_page("Maria")
        self.assertIs(page.evaluate("() => Library.set('example', { lines: ['one', 'two'] })"), True)
        page.close()

        page = self.new_page()
        page.goto("/app/")
        self.assertEqual(page.evaluate("() => Library.get('example')"), {"lines": ["one", "two"]})
        self.assertEqual(page.evaluate("() => Library.get('never-saved', 'fallback')"), "fallback")
        self.assertEqual(page.evaluate("() => Library.name()"), "Maria")

    def test_today_is_the_date_on_the_phone(self):
        page = self.named_page("Maria", now="2026-11-29 23:30")
        self.assertEqual(page.evaluate("() => Library.today()"), "2026-11-29")

        self.set_clock("2026-11-30 00:05")
        self.assertEqual(page.evaluate("() => Library.today()"), "2026-11-30")
        self.set_clock("2027-01-05 06:00")
        self.assertEqual(page.evaluate("() => Library.today()"), "2027-01-05")

    def test_saving_tells_the_page_when_the_phone_did_not_keep_it(self):
        page = self.named_page("Maria")
        page.evaluate(FULL_STORAGE)
        self.assertIs(page.evaluate("() => Library.set('example', 'kept?')"), False)
        page.close()

        page = self.new_page()
        page.goto("/app/")
        self.assertEqual(page.evaluate("() => Library.get('example', 'never kept')"), "never kept")
        self.assertEqual(page.evaluate("() => Library.name()"), "Maria")

    def test_another_site_cannot_plant_a_name_a_journal_or_a_session_through_the_tab(self):
        self.supabase.buyer("maria@example.com", "Maria")
        page = self.new_page(now="2026-11-30 09:00")
        page.goto("/app/assets/icons/favicon.png")  # (o .ico, com o Supabase de mentira ligado, o Playwright não abre)
        # o que outro site deixaria na aba antes de mandar o comprador para a Library
        page.evaluate(
            """() => {
                const session = { email: 'planted@example.com', access_token: 'a', refresh_token: 'r', expires_at: 4e9 };
                window.name = 'sacredtest:library:v1' + JSON.stringify({
                    name: 'Planted', journal: { '2026-11-29': { thankful: 'a planted line' } }, session,
                });
            }"""
        )
        page.goto("/app/")
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))  # a sessão plantada não abre nada

        page.goto(f"/app/welcome/#link={self.supabase.link('maria@example.com')}")
        self.create_password(page)
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        page.goto("/app/journal/")
        expect(page.get_by_text("Your first lines will appear here.")).to_be_visible()
        expect(page.get_by_text("a planted line")).to_have_count(0)

    def test_a_tampered_state_goes_to_the_entry_and_the_password_link_brings_it_back(self):
        for tampered in ("[]", '"words"', "7", "null", "{broken"):
            with self.subTest(tampered):
                self.new_device()
                page = self.named_page("Maria")
                page.evaluate(
                    "value => Object.keys(localStorage).forEach(key => localStorage.setItem(key, value))", tampered
                )
                page.goto("/app/")
                expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))

                page.goto(f"/app/welcome/#link={self.supabase.link('maria@example.com')}")
                self.create_password(page)
                skip_install(page)
                expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
                page.goto("/app/")
                expect(page.get_by_role("heading", level=1)).to_contain_text(", Maria.")


class EntradaComSenha(BrowserCase):
    """A entrada (ticket 27): só o e-mail; depois, conforme a função da conta, a senha, o aviso do
    Link de senha enviado ou o de compra não encontrada. Nunca pergunta o nome."""

    def type_email(self, page, email):
        page.get_by_label("What is your email?").fill(email)
        page.get_by_role("button", name="Continue").click()

    def test_a_buyer_with_a_password_signs_in_with_email_and_password_and_is_never_asked_the_name(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/")
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))
        expect(page.get_by_label("What is your first name?")).to_have_count(0)
        expect(page.get_by_label("Your password")).to_be_hidden()

        self.type_email(page, "  Maria@Example.com ")
        page.get_by_label("Your password").fill(PASSWORD)
        page.get_by_role("button", name="Sign in").click()
        skip_install(page)

        expect(page).to_have_url(base_url() + "/app/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        asked = [r["body"] for r in self.supabase.calls("/functions/v1/library-account")]
        self.assertEqual(asked, [{"action": "status", "email": "maria@example.com"}])
        self.assertEqual(self.supabase.emails, [])

    def test_a_wrong_password_gets_a_simple_message_and_the_right_one_still_enters(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        page = self.new_page()
        page.goto("/app/welcome/")
        self.type_email(page, "maria@example.com")
        page.get_by_label("Your password").fill("not-my-password")
        page.get_by_role("button", name="Sign in").click()

        expect(page.get_by_role("alert")).to_have_text('That password is not right. Try again, or tap "Forgot password?".')
        expect(page.get_by_role("button", name="Forgot password?")).to_be_visible()
        expect(page).to_have_url(re.compile(r"/app/welcome/$"))
        self.assertIsNone(page.evaluate("() => Library.session()"))

        page.get_by_label("Your password").fill(PASSWORD)
        page.get_by_role("button", name="Sign in").click()
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")


    def test_forgot_password_sends_a_new_link_that_sets_a_new_password(self):
        self.supabase.buyer("maria@example.com", "Maria", password="old-password")
        page = self.new_page()
        page.goto("/app/welcome/")
        self.type_email(page, "maria@example.com")
        page.get_by_role("button", name="Forgot password?").click()

        expect(page.get_by_role("status")).to_contain_text("We sent you a link to choose a new password.")
        asked = [r["body"] for r in self.supabase.calls("/functions/v1/library-account")]
        self.assertEqual(asked[-1], {"action": "forgot", "email": "maria@example.com"})
        self.assertEqual([(e["to"], e["kind"]) for e in self.supabase.emails], [("maria@example.com", "forgot")])
        page.close()

        # o botão do e-mail abre "Create your password" e a senha nova vale
        page = self.new_page()
        page.goto(self.supabase.inbox("maria@example.com"))
        self.create_password(page, "brand-new-pass")
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        self.assertEqual(self.supabase.passwords["maria@example.com"], "brand-new-pass")

    def test_a_buyer_without_a_password_hears_that_the_link_was_sent_and_the_link_opens_the_library(self):
        self.supabase.buyer("joe@example.com", "Joe")
        page = self.new_page()
        page.goto("/app/")
        self.type_email(page, "Joe@Example.com")

        note = page.get_by_role("status")
        expect(note).to_contain_text("Check your email")
        expect(note).to_contain_text("We sent a link to joe@example.com.")
        expect(note).to_contain_text("Open the email from The Sacred Test")
        expect(page.get_by_label("Your password")).to_be_hidden()
        self.assertEqual([(e["to"], e["kind"]) for e in self.supabase.emails], [("joe@example.com", "link")])
        page.close()

        page = self.new_page()
        page.goto(self.supabase.inbox("joe@example.com"))
        self.create_password(page)
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Joe.")

    def test_an_email_without_a_purchase_hears_so_with_the_support_email(self):
        page = self.new_page()
        page.goto("/app/")
        self.type_email(page, "stranger@example.com")

        note = page.get_by_role("status")
        expect(note).to_contain_text("We couldn't find a purchase with this email")
        expect(note.get_by_role("link", name=SUPPORT_EMAIL)).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)
        expect(page.get_by_label("Your password")).to_be_hidden()
        self.assertEqual(self.supabase.emails, [])
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))

    def test_missing_or_wrong_email_does_not_ask_the_server(self):
        page = self.new_page()
        page.goto("/app/")
        for wrong in ("", "mary", "mary@", "@gmail.com", "mary @gmail.com"):
            self.type_email(page, wrong)
            expect(page.get_by_role("alert")).to_have_text("Please write your full email, with the @ sign.")
        self.assertEqual(self.supabase.calls("/functions/v1/library-account"), [])

    def test_changing_the_email_after_the_password_box_asks_again(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        page = self.new_page()
        page.goto("/app/welcome/")
        self.type_email(page, "maria@example.com")
        expect(page.get_by_label("Your password")).to_be_visible()

        self.type_email(page, "stranger@example.com")
        expect(page.get_by_label("Your password")).to_be_hidden()
        expect(page.get_by_role("status")).to_contain_text("We couldn't find a purchase with this email")

    def test_without_internet_the_entry_says_so_and_lets_try_again(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        page = self.new_page()
        page.goto("/app/welcome/")
        self.supabase.offline = True
        self.type_email(page, "maria@example.com")
        expect(page.get_by_role("alert")).to_have_text("We could not reach your Library. Check your internet and try again.")

        self.supabase.offline = False
        page.get_by_role("button", name="Continue").click()
        expect(page.get_by_label("Your password")).to_be_visible()

    def test_after_signing_in_the_phone_stays_signed_in(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/journal/")
        self.type_email(page, "maria@example.com")
        page.get_by_label("Your password").fill(PASSWORD)
        page.get_by_role("button", name="Sign in").click()
        skip_install(page)
        expect(page).to_have_url(base_url() + "/app/journal/")
        page.close()

        self.set_clock("2026-12-20 09:00")  # semanas depois: a sessão é renovada, não pedida de novo
        page = self.new_page()
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")
        expect(page).to_have_url(base_url() + "/app/")
        self.assertEqual([r["query"]["grant_type"] for r in self.supabase.calls("/auth/v1/token")], ["password", "refresh_token"])

    def test_an_old_link_with_name_and_email_lands_on_the_entry_with_the_email_filled_in(self):
        self.supabase.buyer("mary@example.com", "Mary")
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/welcome/#name=Mary&email=mary%40example.com")

        expect(page.get_by_label("What is your email?")).to_have_value("mary@example.com")
        expect(page.get_by_label("What is your first name?")).to_have_count(0)
        self.assertNotIn("mary", page.url)
        self.assertIsNone(page.evaluate("() => Library.session()"))
        # um toque e o Link de senha vai para o e-mail
        page.get_by_role("button", name="Continue").click()
        expect(page.get_by_role("status")).to_contain_text("We sent a link to mary@example.com.")


class PaginaDeObrigado(BrowserCase):
    """thesacredtest.com/thank-you/: depois da compra, manda abrir o E-mail da Library (ticket 27).
    Não abre mais a Library pelo link com o nome e o e-mail."""

    def assert_says_to_open_the_library_email(self, page):
        main = page.locator("main")
        expect(main).to_contain_text("Open the email from The Sacred Test")
        expect(main).to_contain_text("Your Library is ready")
        expect(main).to_contain_text("Create my password")
        expect(main).to_contain_text("sign in with your email and password")
        expect(main).not_to_contain_text("No password")
        expect(page.get_by_role("button")).to_have_count(0)
        expect(page.locator("input")).to_have_count(0)
        expect(page.locator('a[href*="#name="], a[href*="email="]')).to_have_count(0)

    def test_buyer_from_the_quiz_is_greeted_and_told_to_open_the_library_email(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/thank-you/")
        page.evaluate("() => { localStorage.setItem('flourish_name', 'Mary'); localStorage.setItem('flourish_email', 'mary@example.com'); }")
        page.goto("/thank-you/")

        expect(page.get_by_role("heading", level=1)).to_have_text("Thank you, Mary!")
        self.assert_says_to_open_the_library_email(page)

    def test_checkout_full_name_in_the_link_becomes_the_first_name(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/thank-you/?name=Mary%20Smith&email=MARY%40example.com")
        expect(page.get_by_role("heading", level=1)).to_have_text("Thank you, Mary!")
        self.assert_says_to_open_the_library_email(page)

    def test_unknown_buyer_is_not_asked_anything(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/thank-you/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Thank you!")
        self.assert_says_to_open_the_library_email(page)
        expect(page.get_by_role("link", name=SUPPORT_EMAIL)).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)
