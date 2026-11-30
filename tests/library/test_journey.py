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

    def test_seven_mornings_in_a_row_give_the_seal_with_the_name_and_the_season_of_faithfulness(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        self.pray(page, days_from("2026-11-01", 7))
        page.goto(JOURNEY)

        expect(page.get_by_text("7 mornings prayed · 7 in a row")).to_be_visible()
        expect(page.get_by_text("Season of Faithfulness", exact=True)).to_be_visible()
        expect(page.locator("li[aria-current=step]")).to_have_attribute("title", "Season of Faithfulness")
        expect(page.get_by_text("Your first flower", exact=True)).to_be_visible()
        expect(page.get_by_text("14 more mornings to the Season of Flourishing")).to_be_visible()
        mornings = page.get_by_role("link", name=re.compile("^The 7 Mornings"))
        expect(mornings.get_by_role("img", name="7 / 7")).to_be_visible()
        expect(mornings).to_contain_text("7 of 7 candles")
        expect(mornings).to_contain_text("Completed")
        expect(page.get_by_text("You prayed seven mornings without missing one.")).to_be_visible()
        expect(page.get_by_text("Pray seven mornings without missing one.")).to_be_hidden()

        seal = page.get_by_role("link", name="Seal of the 7 Mornings")
        expect(seal).to_contain_text("See my Seal")
        seal.click()

        expect(page).to_have_url(re.compile(r"/app/journey/seal/$"))
        picture = page.get_by_role(
            "img",
            name="Seal of the 7 Mornings. Maria prayed the Divine Manifestation Script on seven mornings. "
            "Seven mornings in a row. Completed on November 7, 2026.",
            exact=True,
        )
        expect(picture).to_be_visible()
        expect(page.get_by_text("Your Seal is waiting")).to_be_hidden()
        # o Seal está desenhado: a moldura dourada e, por dentro, o céu escuro
        expect(page.get_by_role("button", name="Save as a picture")).to_be_enabled()
        color = "([canvas, x, y]) => Array.from(canvas.getContext('2d').getImageData(x, y, 1, 1).data).slice(0, 3)"
        self.assertEqual(page.evaluate(color, [picture.element_handle(), 42, 675]), [232, 200, 120])
        self.assertLess(max(page.evaluate(color, [picture.element_handle(), 52, 1200])), 80)

    def test_a_missed_day_breaks_the_row_but_keeps_the_mornings(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        # três dias, o dia 4 perdido, mais quatro: sete Mornings, nunca sete seguidas
        self.pray(page, days_from("2026-11-01", 3) + days_from("2026-11-05", 4))
        page.goto(JOURNEY)

        expect(page.get_by_text("7 mornings prayed · 4 in a row")).to_be_visible()
        expect(page.get_by_text("Season of Faithfulness", exact=True)).to_be_visible()
        expect(page.get_by_role("img", name="7 / 7")).to_be_visible()
        expect(page.get_by_text("Pray seven mornings without missing one.")).to_be_visible()
        expect(page.get_by_text("You prayed seven mornings without missing one.")).to_be_hidden()

        # o Seal sai pelo total de Mornings, sem a linha das sete seguidas
        page.get_by_role("link", name="Seal of the 7 Mornings").click()
        expect(
            page.get_by_role(
                "img",
                name="Seal of the 7 Mornings. Maria prayed the Divine Manifestation Script on seven mornings. "
                "Completed on November 8, 2026.",
                exact=True,
            )
        ).to_be_visible()

        # na manhã seguinte, ainda sem rezar, a sequência continua viva
        self.set_clock("2026-11-09 07:00")
        page.goto(JOURNEY)
        expect(page.get_by_text("7 mornings prayed · 4 in a row")).to_be_visible()

        # um dia inteiro sem rezar: a sequência acaba, o total fica
        self.set_clock("2026-11-10 07:00")
        page.goto(JOURNEY)
        expect(page.get_by_text("7 mornings prayed", exact=True)).to_be_visible()
        expect(page.get_by_text("Best: 4 in a row")).to_be_visible()
        expect(page.get_by_role("link", name="Seal of the 7 Mornings")).to_contain_text("See my Seal")

        # sete dias seguidos depois da falha dão a marca
        self.pray(page, days_from("2026-11-10", 7))
        page.goto(JOURNEY)
        expect(page.get_by_text("14 mornings prayed · 7 in a row")).to_be_visible()
        expect(page.get_by_text("Best:")).to_be_hidden()
        expect(page.get_by_text("You prayed seven mornings without missing one.")).to_be_visible()

        # e a marca não se perde quando a sequência quebra de novo
        self.set_clock("2026-11-20 07:00")
        page.goto(JOURNEY)
        expect(page.get_by_text("14 mornings prayed", exact=True)).to_be_visible()
        expect(page.get_by_text("Best: 7 in a row")).to_be_visible()
        expect(page.get_by_text("You prayed seven mornings without missing one.")).to_be_visible()

    def test_the_seasons_change_at_21_and_30_mornings(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        self.pray(page, days_from("2026-11-01", 20))
        page.goto(JOURNEY)
        expect(page.get_by_text("Season of Faithfulness", exact=True)).to_be_visible()
        expect(page.get_by_text("1 more morning to the Season of Flourishing")).to_be_visible()

        self.pray(page, ["2026-11-21"])
        page.goto(JOURNEY)
        expect(page.get_by_text("21 mornings prayed")).to_be_visible()
        expect(page.get_by_text("Season of Flourishing", exact=True)).to_be_visible()
        expect(page.locator("li[aria-current=step]")).to_have_attribute("title", "Season of Flourishing")
        expect(page.get_by_text("Your tree", exact=True)).to_be_visible()
        expect(page.get_by_text("9 more mornings to the Season of Harvest")).to_be_visible()

        self.pray(page, days_from("2026-11-22", 8))
        page.goto(JOURNEY)
        expect(page.get_by_text("29 mornings prayed")).to_be_visible()
        expect(page.get_by_text("Season of Flourishing", exact=True)).to_be_visible()
        expect(page.get_by_text("1 more morning to the Season of Harvest")).to_be_visible()

        self.pray(page, ["2026-11-30"])
        page.goto(JOURNEY)
        expect(page.get_by_text("30 mornings prayed")).to_be_visible()
        expect(page.get_by_text("Season of Harvest", exact=True)).to_be_visible()
        expect(page.locator("li[aria-current=step]")).to_have_attribute("title", "Season of Harvest")
        expect(page.get_by_text("Your tree in fruit", exact=True)).to_be_visible()
        expect(
            page.get_by_text("You have reached the harvest. Keep the mornings: the tree keeps giving.")
        ).to_be_visible()
        # as velas param na sétima
        expect(page.get_by_role("img", name="7 / 7")).to_be_visible()
        expect(page.get_by_text("7 of 7 candles")).to_be_visible()
