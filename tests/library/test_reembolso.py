"""Reembolso fecha a Library (ticket 28, ADR 0004): na entrada e no aparelho que já tinha a sessão aberta."""
import re

from playwright.sync_api import expect

from support import PASSWORD, REFUND_SUPPORT, BrowserCase, base_url


class Reembolso(BrowserCase):
    def test_a_refund_closes_the_library_on_a_phone_already_signed_in(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")

        self.supabase.buyers["maria@example.com"]["status"] = "refunded"  # a Digistore avisou o reembolso
        page.goto("/app/journal/")

        expect(page).to_have_url(base_url() + "/app/welcome/?refunded")
        expect(page.get_by_role("heading", level=1)).to_have_text("This purchase was refunded")
        expect(page.get_by_role("link", name=REFUND_SUPPORT)).to_have_attribute("href", "mailto:" + REFUND_SUPPORT)
        self.assertIsNone(page.evaluate("() => Library.session()"))
        # a sessão saiu: a Library não abre mais neste aparelho
        page.goto("/app/")
        expect(page).to_have_url(re.compile(r"/app/welcome/\?next="))

    def test_a_refunded_email_at_the_entry_hears_that_the_purchase_was_refunded(self):
        self.supabase.buyer("ron@example.com", "Ron", status="refunded", password=PASSWORD)
        page = self.new_page()
        page.goto("/app/")
        page.get_by_label("What is your email?").fill(" Ron@Example.com ")
        page.get_by_role("button", name="Open my library").click()

        expect(page.get_by_role("heading", level=1)).to_have_text("This purchase was refunded")
        expect(page.get_by_role("link", name=REFUND_SUPPORT)).to_be_visible()
        expect(page.get_by_label("What is your email?")).to_be_hidden()
        calls = self.supabase.calls("/functions/v1/library-account")
        self.assertEqual([r["body"] for r in calls], [{"action": "status", "email": "ron@example.com"}])
        self.assertEqual(self.supabase.calls("/auth/v1/token"), [])
        self.assertIsNone(page.evaluate("() => Library.session()"))
