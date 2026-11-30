"""Promises: uma por Morning, reveladas no Amen e guardadas no álbum de 40 (ticket 5)."""
from playwright.sync_api import expect

from support import BrowserCase

SCRIPT = "/app/p/time-to-flourish/script/"
ALBUM = "/app/promises/"

# As duas primeiras Promises, escritas aqui como o comprador as lê.
FIRST = ("Matthew 11:28", "“Come unto me, all ye that labour and are heavy laden, and I will give you rest.”")


class Promises(BrowserCase):
    def pray(self, page):
        """Reza o Script de hoje e devolve a celebração aberta."""
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()
        celebration = page.get_by_role("dialog")
        expect(celebration).to_be_visible()
        return celebration

    def test_first_morning_reveals_the_first_promise_and_keeps_it_in_the_album(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(ALBUM)
        expect(page.get_by_role("heading", level=1)).to_have_text("My Album of Promises")
        expect(page.get_by_text("0 of 40 promises")).to_be_visible()
        expect(page.get_by_text("Your first promise is waiting. Pray your Script and tap Amen.")).to_be_visible()
        expect(page.get_by_text(FIRST[0])).to_be_hidden()

        celebration = self.pray(page)
        closed = celebration.get_by_role("button", name="Tap to open today's promise")
        expect(closed).to_have_attribute("aria-expanded", "false")
        expect(celebration.get_by_text(FIRST[0])).to_be_hidden()

        closed.click()
        promise = celebration.get_by_role("button", expanded=True)
        expect(promise.get_by_text("Today's promise")).to_be_visible()
        expect(promise.get_by_text(FIRST[1])).to_be_visible()
        expect(promise.get_by_text(FIRST[0], exact=True)).to_be_visible()
        expect(promise.get_by_text("Kept in your album of promises.")).to_be_visible()

        page.goto(ALBUM)
        expect(page.get_by_text("1 of 40 promises")).to_be_visible()
        expect(page.get_by_text(FIRST[1])).to_be_visible()
        expect(page.get_by_text(FIRST[0], exact=True)).to_be_visible()
        expect(page.get_by_text("Your first promise is waiting.")).to_be_hidden()
