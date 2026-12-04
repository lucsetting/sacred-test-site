"""Entrar na Library pelo link e dizer o primeiro nome (ticket 2)."""
import re
from urllib.parse import quote

from playwright.sync_api import expect

from support import BLOCKED_STORAGE, FULL_STORAGE, SUPPORT_EMAIL, BrowserCase, base_url, library_pages


def skip_install(page):
    """Na primeira vez, depois do nome, o caminho passa uma vez pelo passo a passo de instalar (ticket 9)."""
    page.get_by_role("link", name="Skip for now").click()


class Entrada(BrowserCase):
    def test_first_visit_asks_the_first_name_then_greets_by_it(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/")

        page.get_by_label("What is your email?").fill("maria@example.com")

        page.get_by_label("What is your first name?").fill("Maria")
        page.get_by_role("button", name="Open my library").click()
        skip_install(page)

        expect(page).to_have_url(re.compile(r"/app/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        expect(page.get_by_text("Sunday, November 29")).to_be_visible()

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

    def test_direct_link_to_any_page_asks_the_name_and_comes_back(self):
        for address in library_pages():
            if address == "/app/welcome/":
                continue
            with self.subTest(address):
                self.new_device()
                page = self.new_page()
                page.goto(address + "?from=link")

                page.get_by_label("What is your email?").fill("maria@example.com")

                page.get_by_label("What is your first name?").fill("Maria")
                page.get_by_role("button", name="Open my library").click()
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
        for gone in ("Signed in as", "password", "Sign out", "Prayer Wall", "Circle Room", "surprise gift"):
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
                page = self.new_page()
                page.goto("/app/welcome/?next=" + quote(target, safe=""))

                page.get_by_label("What is your email?").fill("maria@example.com")

                page.get_by_label("What is your first name?").fill("Maria")
                page.get_by_role("button", name="Open my library").click()
                skip_install(page)

                expect(page).to_have_url(base_url() + "/app/")

    def test_name_is_written_as_plain_text(self):
        page = self.new_page()
        page.goto("/app/")
        typed = '<img src=x onerror="document.title=1"><b>Ana</b>'

        page.get_by_label("What is your email?").fill("maria@example.com")

        page.get_by_label("What is your first name?").fill(typed)
        page.get_by_role("button", name="Open my library").click()
        skip_install(page)

        heading = page.get_by_role("heading", level=1)
        expect(heading).to_contain_text(typed[:40])
        self.assertEqual(heading.locator("img, b").count(), 0)
        self.assertEqual(page.title(), "My Blessings Library")

    def test_empty_name_does_not_pass_and_spaces_are_trimmed(self):
        page = self.new_page()
        page.goto("/app/")
        page.get_by_label("What is your email?").fill("maria@example.com")
        field = page.get_by_label("What is your first name?")
        enter = page.get_by_role("button", name="Open my library")

        for blank in ("", "   "):
            field.fill(blank)
            enter.click()
            expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))

        field.fill("  Mary   Ann  ")
        enter.click()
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

    def test_library_works_when_the_browser_blocks_storage(self):
        self.context.add_init_script(BLOCKED_STORAGE)
        page = self.new_page()
        page.goto("/app/")

        page.get_by_label("What is your email?").fill("maria@example.com")

        page.get_by_label("What is your first name?").fill("Maria")
        page.get_by_role("button", name="Open my library").click()
        skip_install(page)

        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")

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

    def test_another_site_cannot_plant_a_name_or_a_journal_through_the_tab(self):
        page = self.new_page(now="2026-11-30 09:00")
        page.goto("/favicon.ico")
        # o que outro site deixaria na aba antes de mandar o comprador para a Library
        page.evaluate(
            """() => {
                window.name = 'sacredtest:library:v1' + JSON.stringify({
                    name: 'Planted', journal: { '2026-11-29': { thankful: 'a planted line' } },
                });
            }"""
        )
        page.goto("/app/")

        page.get_by_label("What is your email?").fill("maria@example.com")

        page.get_by_label("What is your first name?").fill("Maria")
        page.get_by_role("button", name="Open my library").click()
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        page.goto("/app/journal/")
        expect(page.get_by_text("Your first lines will appear here.")).to_be_visible()
        expect(page.get_by_text("a planted line")).to_have_count(0)

    def test_a_tampered_state_asks_the_name_again_and_keeps_it(self):
        for tampered in ("[]", '"words"', "7", "null", "{broken"):
            with self.subTest(tampered):
                self.new_device()
                page = self.named_page("Maria")
                page.evaluate(
                    "value => Object.keys(localStorage).forEach(key => localStorage.setItem(key, value))", tampered
                )
                page.goto("/app/")

                page.get_by_label("What is your email?").fill("maria@example.com")

                page.get_by_label("What is your first name?").fill("Maria")
                page.get_by_role("button", name="Open my library").click()
                skip_install(page)
                expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
                page.goto("/app/")
                expect(page.get_by_role("heading", level=1)).to_contain_text(", Maria.")


class EmailENome(BrowserCase):
    """Entrada com e-mail e primeiro nome; o Script nunca sai com o e-mail no lugar do nome."""

    def test_welcome_asks_email_and_first_name_and_keeps_both(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/")
        page.get_by_label("What is your email?").fill("  Mary@Example.com ")
        page.get_by_label("What is your first name?").fill("Mary")
        page.get_by_role("button", name="Open my library").click()
        skip_install(page)

        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Mary.")
        self.assertEqual(page.evaluate("() => Library.email()"), "mary@example.com")

    def test_any_email_enters_even_one_with_a_typo(self):
        # dono, 04/12/2026: a compra ainda não é conferida, qualquer e-mail abre a Library
        page = self.new_page()
        page.goto("/app/")
        page.get_by_label("What is your email?").fill("mary@gmail")
        page.get_by_label("What is your first name?").fill("Mary")
        page.get_by_role("button", name="Open my library").click()
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text(re.compile("Mary"))
        self.assertEqual(page.evaluate("() => Library.email()"), "mary@gmail")

    def test_each_email_is_its_own_account_on_the_same_phone(self):
        page = self.new_page()

        def enter(address, email, name):
            page.goto(address)
            page.get_by_label("What is your email?").fill(email)
            page.get_by_label("What is your first name?").fill(name)
            page.get_by_role("button", name="Open my library").click()

        enter("/app/", "maria@example.com", "Maria")
        skip_install(page)
        page.evaluate("() => Library.set('notes', {'kp-practice-d1-a': 'my line'})")

        page.goto("/app/")
        page.get_by_role("link", name="Use another email").click()
        expect(page.get_by_label("What is your email?")).to_have_value("")
        expect(page.get_by_label("What is your first name?")).to_have_value("")
        enter(page.url, "joe@example.com", "Joe")
        expect(page.get_by_role("heading", level=1)).to_have_text(re.compile("Joe"))  # instalar não volta
        self.assertIsNone(page.evaluate("() => Library.get('notes')"))
        expect(page.get_by_text("Not Joe?")).to_be_visible()

        enter("/app/welcome/?switch=1", "Maria@Example.com", "Maria")
        expect(page.get_by_role("heading", level=1)).to_have_text(re.compile("Maria"))
        self.assertEqual(page.evaluate("() => Library.get('notes')"), {"kp-practice-d1-a": "my line"})
        page.goto("/app/p/key-to-prosperity/practice/")
        expect(page.locator('[data-note="kp-practice-d1-a"]')).to_have_value("my line")

    def test_an_email_in_the_name_box_is_refused(self):
        page = self.new_page()
        page.goto("/app/")
        page.get_by_label("What is your email?").fill("mary@example.com")
        page.get_by_label("What is your first name?").fill("mary@example.com")
        page.get_by_role("button", name="Open my library").click()

        expect(page.get_by_role("alert")).to_contain_text("only your first name")
        expect(page).to_have_url(re.compile(r"/app/welcome/"))
        self.assertEqual(page.evaluate("() => Library.name()"), "")

    def test_missing_or_wrong_email_does_not_pass(self):
        page = self.new_page()
        page.goto("/app/")
        page.get_by_label("What is your first name?").fill("Mary")
        for wrong in ("", "mary", "mary@", "@gmail.com", "mary @gmail.com"):
            page.get_by_label("What is your email?").fill(wrong)
            page.get_by_role("button", name="Open my library").click()
            expect(page.get_by_role("alert")).to_contain_text("write your full email")
            expect(page).to_have_url(re.compile(r"/app/welcome/"))

    def test_a_buyer_who_had_typed_the_email_as_name_is_asked_again(self):
        page = self.new_page()
        page.goto("/app/welcome/")
        page.evaluate("() => Library.set('name', 'mary@example.com')")
        page.goto("/app/")
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))
        expect(page.get_by_label("What is your first name?")).to_have_value("")

    def test_thank_you_link_enters_without_the_boxes(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/welcome/#name=Mary&email=mary%40example.com")
        skip_install(page)

        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Mary.")
        self.assertEqual(page.evaluate("() => Library.email()"), "mary@example.com")
        self.assertNotIn("mary", page.url)

    def test_thank_you_link_with_an_email_as_name_stops_at_the_boxes(self):
        page = self.new_page()
        page.goto("/app/welcome/#name=mary%40example.com&email=mary%40example.com")
        expect(page.get_by_role("alert")).to_contain_text("only your first name")
        expect(page.get_by_label("What is your email?")).to_have_value("mary@example.com")


class PaginaDeObrigado(BrowserCase):
    """thesacredtest.com/thank-you/: depois da compra, um botão que abre a Library já com o nome."""

    def test_buyer_from_the_quiz_opens_the_library_with_one_tap(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/thank-you/")
        page.evaluate("() => { localStorage.setItem('flourish_name', 'Mary'); localStorage.setItem('flourish_email', 'mary@example.com'); }")
        page.goto("/thank-you/")

        expect(page.get_by_role("heading", level=1)).to_have_text("Thank you, Mary!")
        expect(page.get_by_label("Your email")).to_be_hidden()
        expect(page.get_by_label("Your first name")).to_be_hidden()
        page.get_by_role("button", name="Open My Library").click()
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Mary.")

    def test_checkout_full_name_in_the_link_becomes_the_first_name(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/thank-you/?name=Mary%20Smith&email=MARY%40example.com")
        expect(page.get_by_role("heading", level=1)).to_have_text("Thank you, Mary!")
        page.get_by_role("button", name="Open My Library").click()
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Mary.")
        self.assertEqual(page.evaluate("() => Library.email()"), "mary@example.com")

    def test_unknown_buyer_fills_the_two_boxes_and_the_name_box_refuses_an_email(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/thank-you/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Thank you!")
        page.get_by_label("Your email").fill("mary@example.com")
        page.get_by_label("Your first name").fill("mary@example.com")
        page.get_by_role("button", name="Open My Library").click()
        expect(page.get_by_role("alert")).to_contain_text("only your first name")

        page.get_by_label("Your first name").fill("Mary")
        page.get_by_role("button", name="Open My Library").click()
        skip_install(page)
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Mary.")
