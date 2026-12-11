"""Reembolso fecha a Library (ticket 28, ADR 0004): na entrada e no aparelho que já tinha a sessão aberta.
A sessão de uma conta sem Comprador da Library fecha do mesmo jeito, com a mensagem de compra não achada."""
import re

from playwright.sync_api import expect

from support import PASSWORD, SUPPORT_EMAIL, BrowserCase, base_url


class Reembolso(BrowserCase):
    def test_a_refund_closes_the_library_on_a_phone_already_signed_in(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")

        self.supabase.buyers["maria@example.com"]["status"] = "refunded"  # a Digistore avisou o reembolso
        page.goto("/app/journal/")

        expect(page).to_have_url(base_url() + "/app/welcome/?refunded")
        expect(page.get_by_role("heading", level=1)).to_have_text("This purchase was refunded")
        support = page.get_by_role("link", name=SUPPORT_EMAIL)
        expect(support).to_have_count(1)  # o suporte aparece uma vez só, no rodapé
        expect(support).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)
        self.assertIsNone(page.evaluate("() => Library.session()"))
        # a sessão saiu: a Library não abre mais neste aparelho
        page.goto("/app/")
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))

    def test_a_refunded_email_at_the_entry_hears_that_the_purchase_was_refunded(self):
        self.supabase.buyer("ron@example.com", "Ron", status="refunded", password=PASSWORD)
        page = self.new_page()
        page.goto("/app/")
        page.get_by_label("What is your email?").fill(" Ron@Example.com ")
        page.get_by_role("button", name="Continue").click()

        expect(page.get_by_role("heading", level=1)).to_have_text("This purchase was refunded")
        expect(page.get_by_role("link", name=SUPPORT_EMAIL)).to_have_count(1)
        expect(page.get_by_role("link", name=SUPPORT_EMAIL)).to_be_visible()
        expect(page.get_by_label("What is your email?")).to_be_hidden()
        calls = self.supabase.calls("/functions/v1/library-account")
        self.assertEqual([r["body"] for r in calls], [{"action": "status", "email": "ron@example.com"}])
        self.assertEqual(self.supabase.calls("/auth/v1/token"), [])
        self.assertIsNone(page.evaluate("() => Library.session()"))

    def test_a_refund_leaves_nothing_of_any_account_on_the_phone_not_even_what_had_not_gone_up(self):
        self.supabase.buyer("maria@example.com", "Maria", password=PASSWORD)
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/welcome/")
        page.evaluate("() => { Library.setEmail('joe@example.com'); Library.set('journal', { '2026-11-28': { thankful: \"joe's line\" } }); }")
        self.assertIs(page.evaluate("([e, p]) => Library.signIn(e, p)", ["maria@example.com", PASSWORD]), True)
        self.supabase.offline = True
        page.evaluate("() => Library.set('journal', { '2026-11-29': { thankful: 'written on the bus' } })")  # não sobe

        self.supabase.offline = False
        self.supabase.buyers["maria@example.com"]["status"] = "refunded"
        page.goto("/app/journal/")
        expect(page).to_have_url(base_url() + "/app/welcome/?refunded")
        kept = page.evaluate("() => Object.keys(localStorage).map(key => key + localStorage.getItem(key)).join() + window.name")
        for gone in ("joe's line", "written on the bus", "joe@example.com", "maria@example.com", "access-", "refresh-"):
            self.assertNotIn(gone, kept)

    def test_a_session_without_a_purchase_closes_the_library_with_the_purchase_not_found_message(self):
        # Uma conta do mesmo cadastro no Auth que nunca comprou a Library (ex.: a de outro produto do projeto).
        self.supabase.passwords["app-only@example.com"] = PASSWORD
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/welcome/")
        self.assertIs(page.evaluate("([e, p]) => Library.signIn(e, p)", ["app-only@example.com", PASSWORD]), True)
        page.goto("/app/journal/")

        expect(page).to_have_url(base_url() + "/app/welcome/?not-found")
        note = page.get_by_role("status")
        expect(note).to_contain_text("We couldn't find a purchase with this email")
        expect(note.get_by_role("link", name=SUPPORT_EMAIL)).to_be_visible()
        self.assertIsNone(page.evaluate("() => Library.session()"))
        self.assertNotIn("app-only@example.com", page.evaluate("() => Object.values(localStorage).join() + window.name"))
        page.goto("/app/")
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))
