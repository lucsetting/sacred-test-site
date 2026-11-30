"""Promises: uma por Morning, reveladas no Amen e guardadas no álbum de 40 (ticket 5)."""
import re
from datetime import date, timedelta

from playwright.sync_api import expect

from support import BrowserCase

SCRIPT = "/app/p/time-to-flourish/script/"
ALBUM = "/app/promises/"

# As duas primeiras Promises e a última, escritas aqui como o comprador as lê.
FIRST = ("Matthew 11:28", "“Come unto me, all ye that labour and are heavy laden, and I will give you rest.”")
SECOND = (
    "Lamentations 3:22–23",
    "“It is of the LORD’s mercies that we are not consumed, because his compassions fail not. "
    "They are new every morning: great is thy faithfulness.”",
)
LAST = (
    "2 Corinthians 1:20",
    "“For all the promises of God in him are yea, and in him Amen, unto the glory of God by us.”",
)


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

    def test_second_morning_reveals_the_second_promise_and_the_rest_stay_locked(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        self.pray(page)

        self.set_clock("2026-11-30 07:30")
        page.goto(ALBUM)
        expect(page.get_by_text("Pray your Script today to reveal the next one.")).to_be_visible()
        expect(page.get_by_text(SECOND[0])).to_be_hidden()

        celebration = self.pray(page)
        celebration.get_by_role("button", name="Tap to open today's promise").click()
        expect(celebration.get_by_text(SECOND[1])).to_be_visible()
        expect(celebration.get_by_text(SECOND[0], exact=True)).to_be_visible()
        expect(celebration.get_by_text(FIRST[0])).to_be_hidden()

        page.goto(ALBUM)
        expect(page.get_by_text("2 of 40 promises")).to_be_visible()
        expect(page.get_by_text("Pray tomorrow morning to reveal the next one.")).to_be_visible()
        for reference, text in (FIRST, SECOND):
            expect(page.get_by_text(text)).to_be_visible()
            expect(page.get_by_text(reference, exact=True)).to_be_visible()

        # as 40 casas do álbum: as duas reveladas sem cadeado, as outras 38 trancadas
        places = page.locator("ol > li")
        expect(places).to_have_count(40)
        expect(places).to_have_text([re.compile(rf"^\s*{number}\s*$") for number in range(1, 41)])
        locked = page.locator("ol > li:has(svg:visible)")
        expect(locked).to_have_count(38)
        expect(locked.first).to_have_text("3")

    def test_closing_and_reopening_keeps_the_album(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        self.pray(page)
        self.set_clock("2026-11-30 07:30")
        self.pray(page)
        page.close()

        page = self.new_page(now="2026-12-03 19:00")
        page.goto(ALBUM)
        expect(page.get_by_text("2 of 40 promises")).to_be_visible()
        for reference, text in (FIRST, SECOND):
            expect(page.get_by_text(text)).to_be_visible()
            expect(page.get_by_text(reference, exact=True)).to_be_visible()
        expect(page.locator("ol > li:has(svg:visible)")).to_have_count(38)

    def test_after_the_fortieth_promise_amen_reveals_nothing_new_and_nothing_breaks(self):
        page = self.named_page("Maria")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        first_day = date(2026, 10, 1)
        for morning in range(1, 41):
            self.set_clock(f"{first_day + timedelta(days=morning - 1)} 07:00")
            celebration = self.pray(page)
            card = celebration.get_by_role("button", name="Tap to open today's promise")
            expect(card).to_be_visible()

        card.click()  # a 40ª Morning revela a última Promise do álbum
        expect(celebration.get_by_text(LAST[1])).to_be_visible()
        expect(celebration.get_by_text(LAST[0], exact=True)).to_be_visible()

        def album_is_complete():
            page.goto(ALBUM)
            expect(page.get_by_text("40 of 40 promises")).to_be_visible()
            expect(page.get_by_text("Your album is complete.")).to_be_visible()
            expect(page.get_by_text(re.compile(r"^Promise \d+$"))).to_have_text(
                [f"Promise {number}" for number in range(40, 0, -1)]
            )
            expect(page.get_by_text(LAST[1])).to_be_visible()
            expect(page.get_by_text(FIRST[1])).to_be_visible()
            expect(page.locator("ol > li")).to_have_count(40)
            expect(page.locator("ol > li:has(svg:visible)")).to_have_count(0)

        album_is_complete()

        self.set_clock(f"{first_day + timedelta(days=40)} 07:00")
        celebration = self.pray(page)  # a 41ª Morning conta, mas não há Promise nova
        expect(celebration.get_by_text("Morning 41", exact=True)).to_be_visible()
        expect(celebration.get_by_text("Tap to open today's promise")).to_be_hidden()
        expect(celebration.get_by_text("Today's promise")).to_be_hidden()
        expect(celebration.get_by_text("Kept in your album of promises.")).to_be_hidden()
        celebration.get_by_role("link", name="Back to my library").click()
        expect(page).to_have_url(re.compile(r"/app/$"))

        album_is_complete()
        self.assertEqual(errors, [])
