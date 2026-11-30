"""Ajuda e pedido da Seed de volta (ticket 11)."""
import re

from playwright.sync_api import expect

from support import SUPPORT_EMAIL, BrowserCase

SKIP = "Skip the questions and send my request"


class Ajuda(BrowserCase):
    def test_help_brings_the_three_shortcuts_and_the_support_email(self):
        page = self.named_page("Maria")
        page.goto("/app/")
        page.get_by_role("link", name="Help and requests").click()

        expect(page).to_have_url(re.compile(r"/app/help/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Help and requests")
        shortcuts = {
            "Put the library on my phone": "/app/welcome/install/",
            "Open my Script": "/app/p/time-to-flourish/script/",
            "Ask for my seed back": "/app/refund/",
        }
        for name, address in shortcuts.items():
            expect(page.get_by_role("link", name=re.compile(name))).to_have_attribute("href", address)
        support = page.get_by_role("link", name=SUPPORT_EMAIL)
        expect(support).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)

        page.get_by_role("link", name=re.compile("Ask for my seed back")).click()
        expect(page).to_have_url(re.compile(r"/app/refund/$"))
        page.get_by_role("link", name="‹ Help and requests").click()
        expect(page).to_have_url(re.compile(r"/app/help/$"))
        page.get_by_role("link", name="‹ My library").click()
        expect(page).to_have_url(re.compile(r"/app/$"))

    def test_request_page_explains_the_guarantee_without_counting_days(self):
        page = self.named_page("Maria")
        page.goto("/app/refund/")

        expect(page.get_by_role("heading", level=1)).to_have_text("Your seed, your decision")
        expect(page.get_by_text("Maria, your 90-Day Harvest Guarantee is real.")).to_be_visible()
        expect(page.get_by_text("Your guarantee lasts 90 days from the day of your purchase.")).to_be_visible()
        expect(page.get_by_text(re.compile(r"\d+ days? left"))).to_have_count(0)
        expect(page.get_by_role("button", name="Begin the questions")).to_be_visible()
        expect(page.get_by_role("button", name=SKIP)).to_be_visible()
