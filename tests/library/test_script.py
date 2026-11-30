"""Script com o nome, Amen e a Morning de hoje (ticket 3)."""
import base64
import re

from playwright.sync_api import expect

from support import BrowserCase

SCRIPT = "/app/p/time-to-flourish/script/"

# O som da Library é WebAudio: conta as notas que o aparelho começou a tocar.
COUNT_NOTES = """(() => {
  if (!window.OscillatorNode) return;
  const start = OscillatorNode.prototype.start;
  OscillatorNode.prototype.start = function (...args) {
    window.notesPlayed = (window.notesPlayed || 0) + 1;
    return start.apply(this, args);
  };
})();"""

# Lê a cor de um ponto de uma foto (x e y de 0 a 1), usando o próprio navegador para abrir a imagem.
COLOR_AT = """async ([shot, x, y]) => {
  const image = new Image();
  image.src = 'data:image/png;base64,' + shot;
  await image.decode();
  const canvas = document.createElement('canvas');
  canvas.width = image.width;
  canvas.height = image.height;
  const context = canvas.getContext('2d');
  context.drawImage(image, 0, 0);
  const point = context.getImageData(Math.floor(image.width * x), Math.floor(image.height * y), 1, 1).data;
  return [point[0], point[1], point[2]];
}"""


class Script(BrowserCase):
    def assert_candle_is_lit(self, candle):
        """O corpo de uma vela acesa é de cera clara; apagada (ou mal desenhada), deixa ver o fundo escuro."""
        shot = base64.b64encode(candle.screenshot()).decode()
        wax = candle.page.evaluate(COLOR_AT, [shot, 0.5, 0.67])
        self.assertGreater(min(wax), 150, f"cor no meio da vela: {wax}")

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

    def test_script_has_every_part_with_the_buyers_name(self):
        page = self.named_page("Zuleide")
        page.goto(SCRIPT)

        expect(page.get_by_role("heading", level=2)).to_have_text(
            [
                "Opening Invocation",
                "Who I Am in God",
                "Breaking the Blocks",
                "Opening the Doors — Abundance",
                "Blessing of the Home and Family",
                "The Seed and the Harvest",
                "Final Seal",
                "Your 7-Minute Ritual",
            ]
        )
        expect(page.get_by_role("heading", level=3)).to_have_text(
            ["When", "How", "For 7 Days in a Row", "Your Journal"]
        )
        for line in (
            "Zuleide, these words were written for you.",
            "I, Zuleide, thank You for the breath of this morning",
            "Here I am, Lord. I am Zuleide, and today I choose to listen to You",
            "I, Zuleide, entrust myself to You",
            "Amen. Amen. Amen.",
            "Zuleide, this Script is meant to be lived, not read just once.",
            "Zuleide, if you miss a day, don't be discouraged",
            "Zuleide, may the Lord walk with you, today and every day.",
        ):
            expect(page.get_by_text(line)).to_be_visible()
        # a Library antiga imprimia o nome em 16 pontos desta página
        self.assertEqual(page.locator("main").inner_text().count("Zuleide"), 16)

    def test_changing_the_name_changes_the_script_and_the_library_greeting(self):
        page = self.named_page("Maira")
        page.goto(SCRIPT)
        field = page.get_by_label("Write your first name the way you like it")
        expect(field).to_be_hidden()

        page.get_by_role("button", name="Change it").click()
        expect(field).to_have_value("Maira")
        field.fill("  Mayra ")
        page.get_by_role("button", name="Put my name on it").click()

        expect(field).to_be_hidden()
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Mayra")
        expect(page.get_by_text("I, Mayra, thank You for the breath of this morning")).to_be_visible()
        self.assertEqual(page.locator("main").inner_text().count("Maira"), 0)

        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_contain_text(", Mayra.")

    def test_cancel_or_an_empty_name_keeps_the_name_as_it_was(self):
        page = self.named_page("Maria")
        page.goto(SCRIPT)
        field = page.get_by_label("Write your first name the way you like it")

        page.get_by_role("button", name="Change it").click()
        field.fill("   ")
        expect(page.get_by_role("button", name="Put my name on it")).to_be_disabled()
        field.press("Enter")
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Maria")

        field.fill("Someone else")
        page.get_by_role("button", name="Cancel").click()
        expect(field).to_be_hidden()
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Maria")
        page.get_by_role("button", name="Change it").click()
        expect(field).to_have_value("Maria")

    def test_print_opens_the_browser_print_with_a_readable_script(self):
        self.context.add_init_script("window.print = () => { window.printCalls = (window.printCalls || 0) + 1; };")
        page = self.named_page("Maria")
        page.goto(SCRIPT)

        page.get_by_role("button", name="Print or save as PDF").click()
        self.assertEqual(page.evaluate("() => window.printCalls"), 1)

        # no papel: o Script inteiro com o nome, preto no branco, sem botões
        page.emulate_media(media="print")
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Maria")
        expect(page.get_by_text("I, Maria, thank You for the breath of this morning")).to_be_visible()
        expect(page.get_by_role("heading", name="Your 7-Minute Ritual")).to_be_visible()
        for button in ("Print or save as PDF", "Change it", "Amen. I prayed today.", "Back to Time To Flourish"):
            expect(page.get_by_text(button)).to_be_hidden()
        line = page.get_by_text("Father in heaven, on this new day I come before You.")
        self.assertEqual(line.evaluate("el => getComputedStyle(el).color"), "rgb(0, 0, 0)")
        self.assertEqual(
            page.locator("body").evaluate("el => getComputedStyle(el).backgroundColor"), "rgb(255, 255, 255)"
        )

    def test_amen_registers_todays_morning_with_celebration_and_sound(self):
        self.context.add_init_script(COUNT_NOTES)
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(SCRIPT)
        expect(page.get_by_role("dialog")).to_be_hidden()
        self.assertIsNone(page.evaluate("() => window.notesPlayed"))

        page.get_by_role("button", name="Amen. I prayed today.").click()

        celebration = page.get_by_role("dialog", name="Amen, Maria.")
        expect(celebration).to_be_focused()
        expect(celebration.get_by_role("heading", name="Amen, Maria.")).to_be_visible()
        expect(celebration.get_by_text("Candle 1 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_role("img", name="1 / 7")).to_be_visible()
        expect(celebration.get_by_text("“You came. That is all I asked of you today.”")).to_be_visible()
        picture = celebration.locator("figure img")
        self.assertGreater(picture.evaluate("img => img.decode().then(() => img.naturalWidth)"), 0)
        self.assertGreater(page.evaluate("() => window.notesPlayed"), 0)

        celebration.get_by_role("link", name="Back to my library").click()
        expect(page).to_have_url(re.compile(r"/app/$"))

        page.goto(SCRIPT)
        expect(page.get_by_text("You prayed today. Morning 1.")).to_be_visible()
        expect(page.get_by_text("Your candle is lit. Come back tomorrow morning.")).to_be_visible()
        expect(page.get_by_role("button", name="Amen. I prayed today.")).to_be_hidden()
        expect(page.get_by_role("dialog")).to_be_hidden()

    def test_amen_again_on_the_same_day_does_not_count_another_morning(self):
        first = self.named_page("Maria", now="2026-11-29 07:30")
        first.goto(SCRIPT)
        second = self.new_page()  # o Script aberto duas vezes no mesmo aparelho
        second.goto(SCRIPT)

        first.get_by_role("button", name="Amen. I prayed today.").click()
        expect(first.get_by_text("Candle 1 of 7 is lit")).to_be_visible()

        self.set_clock("2026-11-29 21:00")
        second.get_by_role("button", name="Amen. I prayed today.").click()
        expect(second.get_by_text("You prayed today. Morning 1.")).to_be_visible()
        expect(second.get_by_role("dialog")).to_be_hidden()
        expect(second.get_by_role("button", name="Amen. I prayed today.")).to_be_hidden()

    def test_next_day_amen_counts_a_new_morning(self):
        page = self.named_page("Maria", now="2026-11-29 23:50")
        amen = page.get_by_role("button", name="Amen. I prayed today.")
        page.goto(SCRIPT)
        amen.click()
        expect(page.get_by_text("Candle 1 of 7 is lit")).to_be_visible()

        self.set_clock("2026-11-30 00:10")  # outro dia do calendário, vinte minutos depois
        page.goto(SCRIPT)
        expect(page.get_by_text("You prayed today.")).to_be_hidden()
        amen.click()

        celebration = page.get_by_role("dialog", name="Amen, Maria.")
        expect(celebration.get_by_text("Candle 2 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_role("img", name="2 / 7")).to_be_visible()
        expect(celebration.get_by_text("“You came back. I was waiting for you.”")).to_be_visible()
        page.goto(SCRIPT)
        expect(page.get_by_text("You prayed today. Morning 2.")).to_be_visible()

    def test_mornings_keep_counting_after_a_missed_day_and_past_the_seventh(self):
        page = self.named_page("Maria")
        days = ["11-20", "11-21", "11-23", "11-24", "11-25", "11-26", "11-27", "11-28"]  # o dia 22 faltou
        for day in days:
            self.set_clock(f"2026-{day} 07:00")
            page.goto(SCRIPT)
            page.get_by_role("button", name="Amen. I prayed today.").click()
            expect(page.get_by_role("dialog")).to_be_visible()

        celebration = page.get_by_role("dialog")
        expect(celebration.get_by_text("Morning 8", exact=True)).to_be_visible()
        expect(celebration.get_by_role("img", name="7 / 7")).to_be_visible()
        expect(celebration.get_by_text("“I am with you this morning, and every morning.”")).to_be_visible()

        celebration.get_by_role("link", name="Back to my library").click()
        expect(page.get_by_role("heading", name="Morning 8", exact=True)).to_be_visible()
        expect(page.get_by_role("img", name="7 / 7")).to_be_visible()
        self.set_clock("2026-11-29 07:00")
        page.goto("/app/")
        expect(page.get_by_role("heading", name="Morning 9", exact=True)).to_be_visible()

    def test_script_left_open_overnight_offers_amen_again(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        amen = page.get_by_role("button", name="Amen. I prayed today.")
        page.goto(SCRIPT)
        amen.click()
        page.goto(SCRIPT)
        expect(page.get_by_text("You prayed today. Morning 1.")).to_be_visible()

        # o comprador volta à Library instalada na manhã seguinte, sem recarregar a página
        self.set_clock("2026-11-30 07:30")
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")

        expect(page.get_by_text("You prayed today.")).to_be_hidden()
        amen.click()
        expect(page.get_by_text("Candle 2 of 7 is lit")).to_be_visible()

    def test_today_card_shows_the_morning_and_marks_the_script_step_done(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto("/app/")
        today = page.locator("section").filter(has_text="Today ·")
        expect(today.get_by_role("heading", name="Morning 1 of 7")).to_be_visible()
        expect(today.get_by_role("img", name="0 / 7")).to_be_visible()
        expect(today.get_by_text("You prayed your Script")).to_be_hidden()

        today.get_by_role("link", name="Pray my Script").click()
        expect(page).to_have_url(re.compile(re.escape(SCRIPT) + "$"))
        page.get_by_role("button", name="Amen. I prayed today.").click()
        page.get_by_role("link", name="Back to my library").click()

        expect(today.get_by_role("heading", name="Morning 1 of 7")).to_be_visible()
        expect(today.get_by_role("img", name="1 / 7")).to_be_visible()
        expect(today.get_by_role("link", name="You prayed your Script")).to_be_visible()
        expect(today.get_by_text("Pray my Script")).to_be_hidden()

        # no dia seguinte o passo volta a ficar por fazer, na Morning seguinte
        self.set_clock("2026-11-30 07:30")
        page.goto("/app/")
        expect(today.get_by_role("heading", name="Morning 2 of 7")).to_be_visible()
        expect(today.get_by_role("img", name="1 / 7")).to_be_visible()
        expect(today.get_by_role("link", name="Pray my Script")).to_be_visible()
        expect(today.get_by_text("You prayed your Script")).to_be_hidden()

    def test_closing_and_reopening_keeps_the_morning(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()
        expect(page.get_by_text("Candle 1 of 7 is lit")).to_be_visible()
        page.close()

        page = self.new_page()
        page.goto("/app/")
        expect(page.get_by_role("heading", name="Morning 1 of 7")).to_be_visible()
        expect(page.get_by_role("img", name="1 / 7")).to_be_visible()
        expect(page.get_by_role("link", name="You prayed your Script")).to_be_visible()
        page.goto(SCRIPT)
        expect(page.get_by_text("You prayed today. Morning 1.")).to_be_visible()

    def test_mornings_interface_the_other_pages_rely_on(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(SCRIPT)
        page.evaluate(
            "() => { window.heard = []; document.addEventListener('library:morning', e => window.heard.push(e.detail)); }"
        )
        state = "() => [Library.mornings.list(), Library.mornings.total(), Library.mornings.prayedToday()]"
        self.assertEqual(page.evaluate(state), [[], 0, False])

        first = {"isNew": True, "total": 1, "date": "2026-11-29"}
        self.assertEqual(page.evaluate("() => Library.mornings.pray()"), first)
        self.assertEqual(page.evaluate("() => Library.mornings.pray()"), {**first, "isNew": False})
        self.assertEqual(page.evaluate(state), [["2026-11-29"], 1, True])

        self.set_clock("2026-12-01 06:00")
        self.assertEqual(page.evaluate(state), [["2026-11-29"], 1, False])
        second = {"isNew": True, "total": 2, "date": "2026-12-01"}
        self.assertEqual(page.evaluate("() => Library.mornings.pray()"), second)
        self.assertEqual(page.evaluate(state), [["2026-11-29", "2026-12-01"], 2, True])
        # o aviso só sai quando a Morning é nova
        self.assertEqual(page.evaluate("() => window.heard"), [first, second])

    def test_celebration_keeps_a_place_for_the_promise(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(SCRIPT)
        # o que o ticket das Promises vai fazer: ouvir a Morning nova e preencher o lugar marcado
        page.evaluate(
            """() => document.addEventListener('library:morning', event => {
                document.querySelector('[data-celebration-promise]').textContent = 'Promise of Morning ' + event.detail.total;
            })"""
        )
        page.get_by_role("button", name="Amen. I prayed today.").click()

        celebration = page.get_by_role("dialog")
        promise = celebration.get_by_text("Promise of Morning 1")
        expect(promise).to_be_visible()
        top = "el => el.getBoundingClientRect().top"
        said = celebration.locator("figure").evaluate(top)
        back = celebration.get_by_role("link", name="Back to my library").evaluate(top)
        self.assertLess(said, promise.evaluate(top))
        self.assertLess(promise.evaluate(top), back)

    def test_lit_candles_are_drawn_whole_everywhere(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.emulate_media(reduced_motion="reduce")
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()

        celebration = page.get_by_role("dialog")
        self.assert_candle_is_lit(celebration.locator("svg").first)
        self.assert_candle_is_lit(celebration.get_by_role("img", name="1 / 7").locator("svg").first)

        page.goto(SCRIPT)
        self.assert_candle_is_lit(page.locator(".card", has_text="You prayed today.").locator("svg"))
        page.goto("/app/")
        self.assert_candle_is_lit(page.get_by_role("img", name="1 / 7").locator("svg").first)

    def test_celebration_left_open_overnight_gives_way_to_a_new_amen(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        amen = page.get_by_role("button", name="Amen. I prayed today.")
        celebration = page.get_by_role("dialog")
        page.goto(SCRIPT)
        amen.click()
        expect(celebration.get_by_text("Candle 1 of 7 is lit")).to_be_visible()

        # o comprador larga o celular com a celebração aberta e volta na manhã seguinte
        self.set_clock("2026-11-30 07:30")
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")

        expect(celebration).to_be_hidden()
        expect(amen).to_be_visible()
        self.assertEqual(page.locator("body").evaluate("el => getComputedStyle(el).overflowY"), "visible")
        amen.click()
        expect(celebration.get_by_text("Candle 2 of 7 is lit")).to_be_visible()
        expect(celebration.get_by_text("“You came back. I was waiting for you.”")).to_be_visible()
        # só a celebração de hoje: nada sobrou da de ontem
        expect(celebration.get_by_role("img")).to_have_count(1)
        expect(celebration.get_by_role("img", name="2 / 7")).to_be_visible()
        expect(celebration.locator("[data-celebration-lamp] svg")).to_have_count(1)
        expect(celebration.get_by_role("button", name="Tap to open today's promise")).to_have_count(1)

    def test_celebration_still_open_on_the_same_day_stays_open(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()
        celebration = page.get_by_role("dialog")
        expect(celebration.get_by_text("Candle 1 of 7 is lit")).to_be_visible()

        self.set_clock("2026-11-29 21:00")
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
        expect(celebration.get_by_text("Candle 1 of 7 is lit")).to_be_visible()

    def test_escape_closes_the_celebration_and_the_page_behind_is_out_of_reach_while_it_is_open(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(SCRIPT)
        behind = page.locator("main")
        self.assertFalse(behind.evaluate("el => el.inert"))
        page.get_by_role("button", name="Amen. I prayed today.").click()
        celebration = page.get_by_role("dialog")
        expect(celebration).to_be_focused()
        # com a celebração aberta, nem o teclado nem o leitor de tela alcançam o Script atrás dela
        self.assertTrue(behind.evaluate("el => el.inert"))

        page.keyboard.press("Escape")
        expect(celebration).to_be_hidden()
        self.assertFalse(behind.evaluate("el => el.inert"))
        self.assertEqual(page.locator("body").evaluate("el => getComputedStyle(el).overflowY"), "visible")
        prayed = page.get_by_text("You prayed today. Morning 1.")
        expect(prayed).to_be_visible()
        expect(prayed).to_be_in_viewport()
        expect(page.get_by_role("button", name="Print or save as PDF")).to_be_enabled()
