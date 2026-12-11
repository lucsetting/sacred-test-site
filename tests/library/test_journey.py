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

        expect(page.get_by_text("6 mornings prayed · 6 in a row")).to_be_visible()
        expect(page.get_by_text("Your sprout", exact=True)).to_be_visible()
        # seis seguidas ainda não são sete
        expect(page.get_by_text("Pray seven mornings without missing one.")).to_be_visible()
        expect(page.get_by_text("You prayed seven mornings without missing one.")).to_be_hidden()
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

    def test_the_seal_can_be_saved_as_a_picture_and_printed(self):
        self.context.add_init_script("window.print = () => { window.printCalls = (window.printCalls || 0) + 1; };")
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        self.pray(page, days_from("2026-11-01", 7))
        page.goto(SEAL)
        save = page.get_by_role("button", name="Save as a picture")
        expect(save).to_be_enabled()

        # no celular, guardar abre a folha de compartilhar com a imagem do Seal
        page.evaluate(
            """() => {
                navigator.canShare = data => !!(data && data.files);
                navigator.share = data => {
                    window.shared = data.files.map(file => [file.name, file.type, file.size]);
                    return Promise.resolve();
                };
            }"""
        )
        save.click()
        page.wait_for_function("() => window.shared")
        name, kind, size = page.evaluate("() => window.shared[0]")
        self.assertEqual((name, kind), ("seal-7-mornings.png", "image/png"))
        self.assertGreater(size, 20_000)

        # sem a folha de compartilhar, o aparelho baixa o arquivo
        page.evaluate("() => { navigator.canShare = undefined; }")
        with page.expect_download() as download:
            save.click()
        self.assertEqual(download.value.suggested_filename, "seal-7-mornings.png")

        page.get_by_role("button", name="Print").click()
        self.assertEqual(page.evaluate("() => window.printCalls"), 1)
        # no papel: só o Seal, sem botões nem o caminho de volta
        page.emulate_media(media="print")
        expect(page.get_by_role("img", name=re.compile("^Seal of the 7 Mornings. Maria prayed"))).to_be_visible()
        for control in (save, page.get_by_role("button", name="Print"), page.get_by_role("link", name="‹ My journey")):
            expect(control).to_be_hidden()

    def test_journey_shortcuts_lead_only_to_pages_that_exist(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        journal = page.get_by_role("link", name="My journal")
        expect(journal).to_contain_text("0 days written")
        # o presente surpresa dos 30 dias não volta
        expect(page.get_by_text("surprise gift")).to_have_count(0)

        # todo atalho da página, fora o e-mail de suporte do rodapé
        links = page.locator("main a:not([data-support])").evaluate_all(
            "links => links.map(link => link.getAttribute('href'))"
        )
        self.assertIn(SCRIPT, links)
        self.assertIn("/app/journal/", links)
        for href in links:
            self.assertTrue(href.startswith("/app/") and href.endswith("/"), href)
            self.assertEqual(page.request.get(href).status, 200, href)

        for name, address in (
            ("^The 7 Mornings", SCRIPT),
            ("^Faith & Abundance Blueprint", "/app/journey/blueprint/"),
            ("^My morning reminder", "/app/reminder/"),
            ("^My album of promises", "/app/promises/"),
            ("^The Key to Prosperity", "/app/p/key-to-prosperity/practice/"),
            ("^The Circle", "/app/p/manifestation-club/alignment/"),
            ("^‹ My library", "/app/"),
        ):
            page.goto(JOURNEY)
            page.get_by_role("link", name=re.compile(name)).click()
            expect(page).to_have_url(re.compile(re.escape(address) + "$"))

    def test_journey_shows_the_blueprint_days_and_the_path_leads_back(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        blueprint = page.get_by_role("link", name=re.compile("^Faith & Abundance Blueprint"))
        expect(blueprint).to_contain_text("30 days, one area of your life at a time")
        expect(blueprint).to_contain_text("0 of 30 days")
        expect(blueprint).to_contain_text("Begin")

        blueprint.click()
        expect(page).to_have_url(re.compile(r"/app/journey/blueprint/$"))
        page.get_by_role("button", name="I completed Day 1").click()
        expect(page.get_by_text("Day 2 opens tomorrow morning.")).to_be_visible()
        page.get_by_role("link", name="‹ My journey").click()

        expect(page).to_have_url(re.compile(r"/app/journey/$"))
        expect(blueprint).to_contain_text("1 of 30 days")
        expect(blueprint).to_contain_text("Continue")

        # quem já estava no último dia e o completa vê o caminho inteiro feito
        page.goto("/app/journey/blueprint/")
        page.get_by_text("Already further along?").click()
        page.get_by_label("Already further along?").select_option("Day 30")
        page.get_by_role("button", name="Start here").click()
        page.get_by_role("button", name="I completed Day 30").click()
        page.goto(JOURNEY)
        expect(blueprint).to_contain_text("30 of 30 days")
        expect(blueprint).to_contain_text("Completed")

    def test_journey_shows_the_reminder_time_and_the_reminder_leads_back(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        reminder = page.get_by_role("link", name=re.compile("^My morning reminder"))
        expect(reminder).to_contain_text("Not set yet")

        reminder.click()
        expect(page).to_have_url(re.compile(r"/app/reminder/$"))
        page.get_by_label("At what time?").select_option(label="6:00 AM")
        with page.expect_download():
            page.get_by_role("link", name="Add it to my calendar").click()
        page.get_by_role("link", name="‹ My journey").click()

        expect(page).to_have_url(re.compile(r"/app/journey/$"))
        expect(reminder).to_contain_text("Every day at 6:00 AM")
        expect(page.get_by_text("Not set yet")).to_be_hidden()

    def test_journey_counts_the_promises_revealed_and_the_album_leads_back(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        album = page.get_by_role("link", name=re.compile("^My album of promises"))
        expect(album).to_contain_text("0 of 40 promises")

        self.pray(page, days_from("2026-11-01", 3))
        page.goto(JOURNEY)
        expect(album).to_contain_text("3 of 40 promises")
        album.click()
        expect(page).to_have_url(re.compile(r"/app/promises/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("My Album of Promises")
        page.get_by_role("link", name="‹ My journey").click()
        expect(page).to_have_url(re.compile(r"/app/journey/$"))
        expect(album).to_contain_text("3 of 40 promises")  # a página carregou

        # o álbum tem 40: depois disso as Mornings continuam e o número para
        self.pray(page, days_from("2026-11-04", 38))
        page.goto(JOURNEY)
        expect(page.get_by_text("41 mornings prayed")).to_be_visible()
        expect(album).to_contain_text("40 of 40 promises")

    def test_journey_counts_the_days_written_in_the_journal(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        for day, written in (("2026-11-01", "1 day written"), ("2026-11-03", "2 days written")):
            self.set_clock(f"{day} 20:00")
            page.goto("/app/journal/")
            page.get_by_label("Where did I see God's hand today?").fill("In a phone call.")
            page.get_by_role("button", name="Save my journal").click()
            expect(page.get_by_text("Saved.")).to_be_visible()

            page.goto(JOURNEY)
            journal = page.get_by_role("link", name="My journal")
            expect(journal).to_contain_text(written)
        journal.click()
        expect(page).to_have_url(re.compile(r"/app/journal/$"))

    def test_closing_and_reopening_keeps_the_journey_and_the_seal(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        self.pray(page, days_from("2026-11-01", 7))
        page.close()

        page = self.new_page()
        page.goto(JOURNEY)
        expect(page.get_by_text("7 mornings prayed · 7 in a row")).to_be_visible()
        expect(page.get_by_text("Season of Faithfulness", exact=True)).to_be_visible()
        expect(page.get_by_text("You prayed seven mornings without missing one.")).to_be_visible()
        page.goto(SEAL)
        expect(page.get_by_role("img", name=re.compile("^Seal of the 7 Mornings. Maria prayed"))).to_be_visible()

    def test_journey_left_open_follows_the_days(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        self.pray(page, days_from("2026-11-01", 3))
        page.goto(JOURNEY)
        expect(page.get_by_text("3 mornings prayed · 3 in a row")).to_be_visible()

        # a Library instalada fica aberta; dois dias depois o comprador volta a ela sem recarregar
        self.set_clock("2026-11-05 07:00")
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
        expect(page.get_by_text("3 mornings prayed", exact=True)).to_be_visible()
        expect(page.get_by_text("Best: 3 in a row")).to_be_visible()

    def test_journey_interface_the_other_pages_rely_on(self):
        page = self.named_page("Maria", now="2026-11-01 07:00")
        page.goto(JOURNEY)
        state = """() => [Library.journey.season(), Library.journey.plant(), Library.journey.streak(),
            Library.journey.best(), Library.journey.sevenInARow(), Library.journey.sealDate()]"""
        sowing = {"index": 0, "name": "Sowing", "from": 0, "next": {"name": "Faithfulness", "from": 7}, "left": 7}
        self.assertEqual(page.evaluate(state), [sowing, 0, 0, 0, False, None])

        self.pray(page, days_from("2026-11-01", 7))
        faithfulness = {
            "index": 1,
            "name": "Faithfulness",
            "from": 7,
            "next": {"name": "Flourishing", "from": 21},
            "left": 14,
        }
        self.assertEqual(page.evaluate(state), [faithfulness, 3, 7, 7, True, "2026-11-07"])

        # dois dias depois: a sequência acabou; a maior, a marca e a data do Seal ficam
        self.set_clock("2026-11-09 07:00")
        self.assertEqual(page.evaluate(state), [faithfulness, 3, 0, 7, True, "2026-11-07"])

        # estação e planta de um total qualquer de Mornings
        self.assertEqual(
            page.evaluate("() => [0, 6, 7, 20, 21, 29, 30, 365].map(total => Library.journey.season(total).name)"),
            ["Sowing", "Sowing", "Faithfulness", "Faithfulness", "Flourishing", "Flourishing", "Harvest", "Harvest"],
        )
        self.assertEqual(
            page.evaluate("() => Library.journey.season(30)"),
            {"index": 3, "name": "Harvest", "from": 30, "next": None, "left": 0},
        )
        self.assertEqual(
            page.evaluate("() => [0, 1, 2, 3, 6, 7, 20, 21, 29, 30, 365].map(total => Library.journey.plant(total))"),
            [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5],
        )
        self.assertEqual(
            page.evaluate("() => Library.journey.plantSvg(2, { size: 72 }).getAttribute('width')"), "72"
        )


# O som da Library é WebAudio: conta as notas que o aparelho começou a tocar.
COUNT_NOTES = """(() => {
  if (!window.OscillatorNode) return;
  const start = OscillatorNode.prototype.start;
  OscillatorNode.prototype.start = function (...args) {
    window.notesPlayed = (window.notesPlayed || 0) + 1;
    return start.apply(this, args);
  };
})();"""


class AmenCelebration(BrowserCase):
    """A parte da Journey na celebração do Amen, na página do Script."""

    def amen(self, page, day):
        """Reza o Script no dia (AAAA-MM-DD), às 7h, e devolve a celebração aberta."""
        self.set_clock(f"{day} 07:00")
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()
        return page.get_by_role("dialog", name="Amen, Maria.")

    def write_three_lines(self, page):
        page.goto("/app/journal/")
        page.get_by_label("Today I am thankful for…").fill("This morning.")
        page.get_by_label("The sentence that touched me most is…").fill("I belong to God.")
        page.get_by_label("My small step of faith today will be…").fill("Call my sister.")
        page.get_by_role("button", name="Save my journal").click()
        expect(page.get_by_text("Your three lines are written. Step 2 is done.")).to_be_visible()

    def test_celebration_tells_the_row_and_shows_the_plant_when_it_grows(self):
        page = self.named_page("Maria")

        celebration = self.amen(page, "2026-11-01")
        expect(celebration.get_by_text("Candle 1 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_text("Your seed is in the ground.")).to_be_visible()
        expect(celebration.get_by_text("in a row")).to_be_hidden()
        expect(celebration.get_by_text("You completed your 7 Mornings.")).to_be_hidden()
        expect(celebration.get_by_role("link", name="See my Seal")).to_be_hidden()

        # segunda manhã seguida: a sequência aparece; a planta não mudou
        celebration = self.amen(page, "2026-11-02")
        expect(celebration.get_by_text("2 mornings in a row")).to_be_visible()
        expect(celebration.get_by_text("Your seed")).to_be_hidden()

        celebration = self.amen(page, "2026-11-03")
        expect(celebration.get_by_text("3 mornings in a row")).to_be_visible()
        expect(celebration.get_by_text("Your seed has sprouted.")).to_be_visible()

        # um dia perdido: a Morning conta, a sequência recomeça
        celebration = self.amen(page, "2026-11-05")
        expect(celebration.get_by_text("Candle 4 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_text("in a row")).to_be_hidden()

    def test_celebration_leads_to_the_journal_until_the_three_lines_are_written(self):
        page = self.named_page("Maria")

        celebration = self.amen(page, "2026-11-01")
        celebration.get_by_role("link", name="Write my three lines").click()
        expect(page).to_have_url(re.compile(r"/app/journal/$"))

        # quem já rezou hoje e ainda não escreveu continua com o atalho na página do Script
        page.goto(SCRIPT)
        expect(page.get_by_text("You prayed today. Morning 1.")).to_be_visible()
        again = page.get_by_role("link", name="Write my three lines ›")
        expect(again).to_be_visible()
        self.write_three_lines(page)
        page.goto(SCRIPT)
        expect(page.get_by_text("You prayed today. Morning 1.")).to_be_visible()
        expect(again).to_be_hidden()

        # no dia seguinte, com as três linhas escritas antes de rezar, a celebração não oferece o Journal
        self.set_clock("2026-11-02 07:00")
        self.write_three_lines(page)
        celebration = self.amen(page, "2026-11-02")
        expect(celebration.get_by_text("Candle 2 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_role("link", name="Write my three lines")).to_be_hidden()
        expect(celebration.get_by_role("link", name="Back to my library")).to_be_visible()

    def test_the_seventh_morning_celebrates_the_seal_and_leads_to_it(self):
        self.context.add_init_script(COUNT_NOTES)
        page = self.named_page("Maria")
        for day in days_from("2026-11-01", 6):
            celebration = self.amen(page, day)
            expect(celebration).to_be_visible()
        expect(celebration.get_by_text("Candle 6 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_text("You completed your 7 Mornings.")).to_be_hidden()
        usual_chime = page.evaluate("() => window.notesPlayed")

        celebration = self.amen(page, "2026-11-07")

        expect(celebration.get_by_text("Candle 7 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_text("7 mornings in a row")).to_be_visible()
        expect(celebration.get_by_text("You completed your 7 Mornings.")).to_be_visible()
        expect(celebration.get_by_text("Your first flower has opened.")).to_be_visible()
        expect(celebration.get_by_role("link", name="Write my three lines")).to_be_hidden()
        # o Seal tem o seu próprio sino, mais cheio que o de todo dia
        self.assertGreater(page.evaluate("() => window.notesPlayed"), usual_chime)

        celebration.get_by_role("link", name="See my Seal").click()
        expect(page).to_have_url(re.compile(r"/app/journey/seal/$"))
        expect(page.get_by_role("img", name=re.compile("^Seal of the 7 Mornings. Maria prayed"))).to_be_visible()

        # na oitava Morning a celebração volta a ser a de todo dia
        celebration = self.amen(page, "2026-11-08")
        expect(celebration.get_by_text("Morning 8", exact=True)).to_be_visible()
        expect(celebration.get_by_text("8 mornings in a row")).to_be_visible()
        expect(celebration.get_by_text("You completed your 7 Mornings.")).to_be_hidden()
        expect(celebration.get_by_role("link", name="See my Seal")).to_be_hidden()
        expect(celebration.get_by_role("link", name="Write my three lines")).to_be_visible()
