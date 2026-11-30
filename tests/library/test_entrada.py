"""Entrar na Library pelo link e dizer o primeiro nome (ticket 2)."""
import re

from playwright.sync_api import expect

from support import BrowserCase


class Entrada(BrowserCase):
    def test_first_visit_asks_the_first_name_then_greets_by_it(self):
        page = self.new_page(now="2026-11-29 09:00")
        page.goto("/app/")

        page.get_by_label("What is your first name?").fill("Maria")
        page.get_by_role("button", name="Open my library").click()

        expect(page).to_have_url(re.compile(r"/app/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
        expect(page.get_by_text("Sunday, November 29")).to_be_visible()
