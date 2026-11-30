"""Journey: Mornings rezadas, estações, velas, Seal e sete manhãs seguidas (ticket 4)."""
import re
from datetime import date, timedelta

from playwright.sync_api import expect

from support import BrowserCase

JOURNEY = "/app/journey/"
SEAL = "/app/journey/seal/"
SCRIPT = "/app/p/time-to-flourish/script/"


def days_from(first, count):
    """`count` dias seguidos a partir de `first` (AAAA-MM-DD)."""
    start = date.fromisoformat(first)
    return [(start + timedelta(days=i)).isoformat() for i in range(count)]


class Journey(BrowserCase):
    def test_library_leads_to_the_journey_which_starts_in_the_season_of_sowing(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto("/app/")

        page.get_by_role("link", name="My journey").click()

        expect(page).to_have_url(re.compile(r"/app/journey/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("My Journey")
        expect(page.get_by_text("Your ground is ready")).to_be_visible()
        expect(page.get_by_text("Season of Sowing", exact=True)).to_be_visible()
        expect(page.get_by_text("0 mornings prayed")).to_be_visible()
        expect(page.get_by_text("7 more mornings to the Season of Faithfulness")).to_be_visible()
        expect(page.get_by_role("img", name="0 / 7")).to_be_visible()
        expect(page.get_by_text("0 of 7 candles")).to_be_visible()

    def pray(self, page, days):
        """Registra a Morning de cada um dos dias (AAAA-MM-DD), às 7h, e deixa o relógio no último."""
        for day in days:
            self.set_clock(f"{day} 07:00")
            page.evaluate("() => Library.mornings.pray()")

    def test_each_morning_lights_a_candle_and_brings_the_next_season_closer(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()
        page.goto(JOURNEY)

        expect(page.get_by_text("1 morning prayed")).to_be_visible()
        expect(page.get_by_text("Your seed", exact=True)).to_be_visible()
        expect(page.get_by_text("Season of Sowing", exact=True)).to_be_visible()
        expect(page.get_by_text("6 more mornings to the Season of Faithfulness")).to_be_visible()
        mornings = page.get_by_role("link", name=re.compile("^The 7 Mornings"))
        expect(mornings.get_by_role("img", name="1 / 7")).to_be_visible()
        expect(mornings).to_contain_text("1 of 7 candles")
        expect(mornings).to_contain_text("Continue")

        self.pray(page, ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06"])
        page.goto(JOURNEY)

        expect(page.get_by_text("6 mornings prayed")).to_be_visible()
        expect(page.get_by_text("Your sprout", exact=True)).to_be_visible()
        expect(page.get_by_text("1 more morning to the Season of Faithfulness")).to_be_visible()
        expect(mornings.get_by_role("img", name="6 / 7")).to_be_visible()
        expect(mornings).to_contain_text("6 of 7 candles")

    def test_before_seven_mornings_the_seal_page_says_how_many_were_prayed(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        seal = page.get_by_role("link", name="Seal of the 7 Mornings")
        expect(seal).to_contain_text("0 of 7 mornings prayed")

        self.pray(page, days_from("2026-11-01", 3))
        page.goto(JOURNEY)
        expect(seal).to_contain_text("3 of 7 mornings prayed")
        seal.click()

        expect(page).to_have_url(re.compile(r"/app/journey/seal/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Your Seal is waiting")
        expect(
            page.get_by_text("3 of 7 mornings prayed. Keep going: your name will be written on it.")
        ).to_be_visible()
        expect(page.get_by_role("img", name="3 / 7")).to_be_visible()
        expect(page.get_by_role("button", name="Save as a picture")).to_be_hidden()
        expect(page.get_by_role("button", name="Print")).to_be_hidden()

        page.get_by_role("link", name="‹ My journey").click()
        expect(page).to_have_url(re.compile(r"/app/journey/$"))
