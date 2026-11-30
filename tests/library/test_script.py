"""Script com o nome, Amen e a Morning de hoje (ticket 3)."""
import re

from playwright.sync_api import expect

from support import BrowserCase

SCRIPT = "/app/p/time-to-flourish/script/"


class Script(BrowserCase):
    def test_cover_opens_time_to_flourish_which_leads_to_the_script(self):
        page = self.named_page("Maria")
        page.goto("/app/")
        expect(page.get_by_text("Tap a cover to open it.")).to_be_visible()

        page.get_by_role("link", name="Time To Flourish Open").click()
        expect(page).to_have_url(re.compile(r"/app/p/time-to-flourish/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Time To Flourish")

        page.get_by_role("link", name="Open my Script").click()
        expect(page).to_have_url(re.compile(re.escape(SCRIPT) + "$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Maria")
