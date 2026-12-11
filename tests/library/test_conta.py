"""A Conta no servidor: Mornings, Journal e o que foi marcado abrem em qualquer aparelho (ticket 29, ADR 0004)."""
import re

from playwright.sync_api import expect

from support import PASSWORD, BrowserCase, base_url

SCRIPT = "/app/p/time-to-flourish/script/"
JOURNEY = "/app/journey/"
JOURNAL = "/app/journal/"
THANKFUL = "Today I am thankful for…"


class Conta(BrowserCase):
    def written(self, email="maria@example.com"):
        return self.supabase.accounts.get(email) or {}

    def test_journal_and_mornings_open_on_another_phone(self):
        page = self.named_page("Maria", now="2026-11-29 07:00")
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()
        page.goto(JOURNAL)
        page.get_by_label(THANKFUL).fill("my daughter's call")
        page.get_by_role("button", name="Save my journal").click()
        expect(page.get_by_text("Saved.")).to_be_visible()
        self.until(page, lambda: "2026-11-29" in self.written().get("journal", {}), "o Journal subiu para a Conta")

        self.new_device()  # outro celular: nada no aparelho
        page = self.named_page("Maria", now="2026-11-29 20:00")
        page.goto(JOURNAL)
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")
        page.goto(JOURNEY)
        expect(page.get_by_text("1 morning prayed")).to_be_visible()

    def keep_on_this_phone(self, page, email, name, line):
        """O que a Library de antes da senha guardou no aparelho para um e-mail (sem sessão: nada sobe)."""
        page.evaluate(
            """([email, name, line]) => {
                Library.setEmail(email);
                Library.setName(name);
                Library.set('journal', { '2026-11-28': { thankful: line } });
                Library.set('mornings', ['2026-11-28']);
            }""",
            [email, name, line],
        )

    def sign_in(self, page, email="maria@example.com"):
        self.assertIs(page.evaluate("([e, p]) => Library.signIn(e, p)", [email, PASSWORD]), True)

    def test_first_sign_in_on_a_phone_takes_what_was_there_up_to_an_empty_conta(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        self.supabase.buyer("joe@example.com", "Joe", password=PASSWORD)
        page = self.new_page(now="2026-11-29 07:00")
        page.goto("/app/welcome/")
        self.keep_on_this_phone(page, "joe@example.com", "Joe", "joe's line")
        self.keep_on_this_phone(page, "maria@example.com", "Maria", "maria's line")
        self.assertEqual(self.supabase.calls("/rest/v1/library_accounts"), [])  # sem sessão, nada sobe

        self.sign_in(page)
        conta = self.written()
        self.assertEqual(conta["journal"], {"2026-11-28": {"thankful": "maria's line"}})
        self.assertEqual(conta["mornings"], ["2026-11-28"])
        self.assertEqual(conta["name"], "Maria")  # o nome da compra, nunca perguntado
        for device in ("email", "install", "seen", "unsynced"):
            self.assertNotIn(device, conta)
        page.goto(JOURNEY)
        expect(page.get_by_text("1 morning prayed")).to_be_visible()
        expect(page.get_by_role("heading", level=1)).to_have_text("My Journey")

        # o que estava no aparelho para outro e-mail sobe só para a Conta dele
        page.goto("/app/welcome/")
        self.sign_in(page, "joe@example.com")
        self.assertEqual(self.written("joe@example.com")["journal"], {"2026-11-28": {"thankful": "joe's line"}})
        self.assertEqual(self.written()["journal"], {"2026-11-28": {"thankful": "maria's line"}})

    def test_a_conta_that_already_has_something_wins_over_what_was_on_the_phone(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        self.supabase.accounts["maria@example.com"] = {
            "name": "Mary", "journal": {"2026-11-20": {"thankful": "from the other phone"}}, "mornings": ["2026-11-20"],
        }
        page = self.new_page(now="2026-11-29 07:00")
        page.goto("/app/welcome/")
        self.keep_on_this_phone(page, "maria@example.com", "Maria", "maria's line")

        self.sign_in(page)
        self.assertEqual(page.evaluate("() => Library.get('journal')"), {"2026-11-20": {"thankful": "from the other phone"}})
        self.assertEqual(page.evaluate("() => Library.name()"), "Mary")  # o nome que a Conta guarda vale
        page.wait_for_timeout(300)
        self.assertEqual(self.written()["journal"], {"2026-11-20": {"thankful": "from the other phone"}})
        self.assertEqual([r["method"] for r in self.supabase.calls("/rest/v1/library_accounts")], ["GET"])

    def write_offline(self, page, line):
        """Sem internet: o Journal abre com a cópia do aparelho, guarda a linha e ela não chega à Conta."""
        self.supabase.offline = True
        page.goto(JOURNAL)
        page.get_by_label(THANKFUL).fill(line)
        page.get_by_role("button", name="Save my journal").click()
        expect(page.get_by_text("Saved.")).to_be_visible()
        page.reload()
        expect(page.get_by_label(THANKFUL)).to_have_value(line)
        self.assertNotIn("journal", self.written())

    def test_a_line_written_without_internet_goes_up_when_the_internet_comes_back(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        self.write_offline(page, "written on the bus")

        self.supabase.offline = False
        self.context.set_offline(True)
        self.context.set_offline(False)  # o celular avisa a página que a internet voltou
        self.until(page, lambda: "journal" in self.written(), "a linha subiu quando a internet voltou")
        self.assertEqual(self.written()["journal"]["2026-11-29"]["thankful"], "written on the bus")

    def test_a_line_written_without_internet_goes_up_the_next_time_the_library_opens(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        self.write_offline(page, "written on the bus")
        page.close()

        self.supabase.offline = False
        page = self.new_page()
        page.goto("/app/")
        self.until(page, lambda: "journal" in self.written(), "a linha subiu quando a Library abriu")
        self.assertEqual(self.written()["journal"]["2026-11-29"]["thankful"], "written on the bus")
        page.goto(JOURNAL)
        expect(page.get_by_label(THANKFUL)).to_have_value("written on the bus")  # a Conta antiga não a apagou

    def test_a_page_opened_on_a_signed_in_phone_shows_what_another_phone_saved_once_the_conta_arrives(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(JOURNEY)
        expect(page.get_by_text("0 mornings prayed")).to_be_visible()
        self.until(page, lambda: "name" in self.written(), "a Conta foi criada na entrada")
        self.supabase.accounts["maria@example.com"]["mornings"] = ["2026-11-29"]  # rezou no outro celular

        held = []  # a Conta demora a chegar: o primeiro GET fica parado até o teste soltar
        page.route(
            "**/rest/v1/library_accounts*",
            lambda route: held.append(route) if route.request.method == "GET" and not held else route.fallback(),
        )
        page.goto(JOURNEY)
        expect(page.get_by_text("0 mornings prayed")).to_be_visible()  # enquanto isso, a cópia do aparelho
        self.until(page, lambda: held, "a Library pediu a Conta")
        held[0].fallback()
        expect(page.get_by_text("1 morning prayed")).to_be_visible()

    def phone_keeps(self, page, text):
        """Algum dado do site neste aparelho contém o texto?"""
        return page.evaluate(
            "text => Object.keys(localStorage).some(key => localStorage.getItem(key).includes(text)) || window.name.includes(text)",
            text,
        )

    def test_sign_out_in_the_footer_ends_the_session_and_leaves_no_journal_on_the_phone(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(JOURNAL)
        page.get_by_label(THANKFUL).fill("my daughter's call")
        page.get_by_role("button", name="Save my journal").click()
        expect(page.get_by_text("Saved.")).to_be_visible()
        page.goto("/app/")
        self.until(page, lambda: "journal" in self.written(), "o Journal subiu")

        footer = page.locator("footer")
        expect(footer.get_by_text("Use another email")).to_have_count(0)
        expect(footer).to_contain_text("Not Maria?")
        footer.get_by_role("button", name="Sign out").click()

        expect(page).to_have_url(base_url() + "/app/welcome/")
        page.wait_for_load_state()  # o endereço muda antes de o library.js da entrada carregar
        self.assertIsNone(page.evaluate("() => Library.session()"))
        for kept in ("my daughter's call", "Maria", "maria@example.com", "access-", "refresh-"):
            self.assertFalse(self.phone_keeps(page, kept), kept)
        logout = self.supabase.calls("/auth/v1/logout")
        self.assertEqual([r["query"] for r in logout], [{"scope": "local"}])  # só a sessão deste aparelho
        page.goto(JOURNAL)
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))

        page.goto("/app/welcome/")
        self.sign_in(page)  # entrar de novo traz tudo da Conta
        page.goto(JOURNAL)
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")

    def test_sign_out_leaves_no_copy_of_any_account_on_the_phone(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        page = self.new_page(now="2026-11-29 08:00")
        page.goto("/app/welcome/")
        self.keep_on_this_phone(page, "joe@example.com", "Joe", "joe's line")  # outra conta, guardada neste celular
        self.sign_in(page)
        page.goto("/app/")
        page.locator("footer").get_by_role("button", name="Sign out").click()

        expect(page).to_have_url(base_url() + "/app/welcome/")
        for kept in ("joe's line", "joe@example.com", "maria@example.com"):
            self.assertFalse(self.phone_keeps(page, kept), kept)

    def test_sign_out_without_internet_keeps_what_has_not_gone_up_yet(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        self.write_offline(page, "written on the bus")
        page.goto("/app/")
        page.get_by_role("button", name="Sign out").click()

        expect(page.get_by_role("alert")).to_have_text(
            "You are offline, and your latest changes are only on this phone. Connect to the internet and tap Sign out again."
        )
        expect(page).to_have_url(base_url() + "/app/")
        self.assertIsNotNone(page.evaluate("() => Library.session()"))
        self.assertTrue(self.phone_keeps(page, "written on the bus"))

        self.supabase.offline = False
        page.get_by_role("button", name="Sign out").click()
        expect(page).to_have_url(base_url() + "/app/welcome/")
        self.assertEqual(self.written()["journal"]["2026-11-29"]["thankful"], "written on the bus")
        self.assertFalse(self.phone_keeps(page, "written on the bus"))
