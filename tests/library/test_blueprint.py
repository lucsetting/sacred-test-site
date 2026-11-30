"""Blueprint: ler, salvar e o caminho de 30 dias (ticket 7)."""
import hashlib
import re
from pathlib import Path

from playwright.sync_api import expect

from support import BrowserCase

TIME_TO_FLOURISH = "/app/p/time-to-flourish/"
PATH = "/app/journey/blueprint/"

# O guia de 290 páginas da Library antiga, byte a byte.
BLUEPRINT_BYTES = 2_029_198
BLUEPRINT_SHA256 = "997a341760037bd2e853573e464ad000b70165f5705fc1a07d9dace81d682057"


class Blueprint(BrowserCase):
    def assert_is_the_blueprint(self, body):
        self.assertEqual(body[:5], b"%PDF-")
        self.assertEqual(len(body), BLUEPRINT_BYTES)
        self.assertEqual(hashlib.sha256(body).hexdigest(), BLUEPRINT_SHA256)

    def test_read_now_opens_the_blueprint_in_another_tab(self):
        page = self.named_page("Maria")
        page.goto(TIME_TO_FLOURISH)
        card = page.get_by_role("listitem").filter(has_text="Faith & Abundance Blueprint")
        expect(card).to_contain_text("The complete 290-page guide")

        read = card.get_by_role("link", name="Read now")
        response = page.request.get(read.get_attribute("href"))
        self.assertEqual(response.status, 200)
        self.assertEqual(response.headers["content-type"].split(";")[0], "application/pdf")
        self.assert_is_the_blueprint(response.body())

        with page.expect_popup():
            read.click()
        # a Library continua aberta na aba de antes
        expect(page.get_by_role("heading", level=1)).to_have_text("Time To Flourish")
        expect(page.get_by_text("comments")).to_have_count(0)

    def test_save_it_downloads_the_blueprint_to_the_phone(self):
        page = self.named_page("Maria")
        page.goto(TIME_TO_FLOURISH)

        save = page.get_by_role("link", name="Save it")
        # é o que faz o celular guardar o arquivo em vez de abri-lo
        expect(save).to_have_attribute("download", "")
        opened = []
        page.on("popup", lambda tab: opened.append(tab))
        with page.expect_download() as saving:
            save.click()
        saved = saving.value
        self.assertEqual(saved.suggested_filename, "faith-abundance-blueprint.pdf")
        self.assert_is_the_blueprint(Path(saved.path()).read_bytes())
        # salvar não abre outra aba nem tira o comprador da página
        self.assertEqual(opened, [])
        expect(page.get_by_role("heading", level=1)).to_have_text("Time To Flourish")


class ThirtyDayPath(BrowserCase):
    def today(self, page):
        return page.locator("section", has=page.get_by_text("Your day today"))

    def test_path_opens_on_day_1_with_the_intention_and_what_to_read(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        expect(page.get_by_role("heading", level=1)).to_have_text("Faith & Abundance Blueprint")
        expect(page.get_by_text("0 of 30 days")).to_be_visible()

        today = self.today(page)
        expect(today.get_by_text("Day 1", exact=True)).to_be_visible()
        expect(today.get_by_text("1 · Faith and Trust")).to_be_visible()
        expect(today.get_by_text("“I choose to trust God”")).to_be_visible()
        expect(today.get_by_text("Opening + #1")).to_be_visible()
        expect(today.get_by_role("button", name="I completed Day 1")).to_be_visible()
        expect(today.get_by_role("link", name="Open the Blueprint")).to_have_attribute(
            "href", "/app/assets/faith-abundance-blueprint.pdf"
        )
        expect(page.get_by_role("listitem")).to_have_count(30)

    def test_completing_a_day_marks_it_and_the_next_one_opens_the_morning_after(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        today = self.today(page)
        today.get_by_role("button", name="I completed Day 1").click()

        expect(today.get_by_text("Day 1 is done.")).to_be_visible()
        expect(today.get_by_text("Day 2 opens tomorrow morning.")).to_be_visible()
        expect(today.get_by_role("button")).to_have_count(0)
        expect(page.get_by_text("1 of 30 days")).to_be_visible()

        self.set_clock("2026-11-30 07:00")
        page.goto(PATH)
        expect(today.get_by_text("Day 2", exact=True)).to_be_visible()
        expect(today.get_by_text("1 · Faith and Trust")).to_be_visible()
        expect(today.get_by_text("“I entrust my decisions to the Lord”")).to_be_visible()
        expect(today.get_by_text("#2", exact=True)).to_be_visible()
        expect(today.get_by_text("is done")).to_be_hidden()
        expect(today.get_by_text("opens tomorrow morning")).to_be_hidden()
        expect(page.get_by_text("1 of 30 days")).to_be_visible()

        today.get_by_role("button", name="I completed Day 2").click()
        expect(today.get_by_text("Day 2 is done.")).to_be_visible()
        expect(today.get_by_text("Day 3 opens tomorrow morning.")).to_be_visible()
        expect(page.get_by_text("2 of 30 days")).to_be_visible()

    def test_list_of_the_30_days_shows_the_completed_ones(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        days = page.get_by_role("listitem")
        completed = page.get_by_role("img", name=re.compile(r"^Day \d+ done$"))
        expect(days.nth(0)).to_contain_text("I choose to trust God")
        expect(days.nth(29)).to_contain_text("I enter the new season with gratitude")
        expect(days.nth(29)).to_contain_text("10 · Peace, Protection, and New Seasons")
        expect(completed).to_have_count(0)

        self.today(page).get_by_role("button", name="I completed Day 1").click()
        expect(days.nth(0).get_by_role("img", name="Day 1 done")).to_be_visible()
        expect(completed).to_have_count(1)

        self.set_clock("2026-11-30 07:00")
        page.goto(PATH)
        expect(completed).to_have_count(1)
        self.today(page).get_by_role("button", name="I completed Day 2").click()
        expect(days.nth(1).get_by_role("img", name="Day 2 done")).to_be_visible()
        expect(completed).to_have_count(2)
        expect(days.nth(2)).to_contain_text("3")

    def test_already_further_along_marks_the_days_before_the_chosen_one(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        page.get_by_text("Already further along?").click()
        expect(page.get_by_text("The days before it will be marked as done.")).to_be_visible()
        page.get_by_label("Already further along?").select_option("Day 5")
        page.get_by_role("button", name="Start here").click()

        today = self.today(page)
        expect(today.get_by_text("Day 5", exact=True)).to_be_visible()
        expect(today.get_by_text("2 · Abundance and Provision")).to_be_visible()
        expect(today.get_by_text("“I open my hands to receive”")).to_be_visible()
        expect(today.get_by_text("#2", exact=True)).to_be_visible()
        expect(today.get_by_role("button", name="I completed Day 5")).to_be_visible()
        expect(page.get_by_text("4 of 30 days")).to_be_visible()
        completed = page.get_by_role("img", name=re.compile(r"^Day \d+ done$"))
        expect(completed).to_have_count(4)
        expect(page.get_by_role("img", name="Day 4 done")).to_be_visible()

    def test_closing_and_reopening_keeps_the_completed_days(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        page.get_by_text("Already further along?").click()
        page.get_by_label("Already further along?").select_option("Day 3")
        page.get_by_role("button", name="Start here").click()
        self.today(page).get_by_role("button", name="I completed Day 3").click()
        expect(page.get_by_text("3 of 30 days")).to_be_visible()
        page.close()

        page = self.new_page()
        page.goto(PATH)
        today = self.today(page)
        expect(page.get_by_text("3 of 30 days")).to_be_visible()
        expect(today.get_by_text("Day 3 is done.")).to_be_visible()
        expect(today.get_by_text("Day 4 opens tomorrow morning.")).to_be_visible()
        expect(page.get_by_role("img", name=re.compile(r"^Day \d+ done$"))).to_have_count(3)
        page.close()

        page = self.new_page(now="2026-12-03 09:00")
        page.goto(PATH)
        today = self.today(page)
        expect(page.get_by_text("3 of 30 days")).to_be_visible()
        expect(today.get_by_text("Day 4", exact=True)).to_be_visible()
        expect(today.get_by_text("“I recognize what God has already given me”")).to_be_visible()
        expect(today.get_by_text("Opening + #1")).to_be_visible()
        expect(today.get_by_role("button", name="I completed Day 4")).to_be_visible()

    def test_after_day_30_the_whole_path_is_shown_as_completed(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        page.get_by_text("Already further along?").click()
        page.get_by_label("Already further along?").select_option("Day 30")
        page.get_by_role("button", name="Start here").click()

        today = self.today(page)
        expect(page.get_by_text("29 of 30 days")).to_be_visible()
        expect(today.get_by_text("Day 30", exact=True)).to_be_visible()
        expect(today.get_by_text("“I enter the new season with gratitude”")).to_be_visible()
        expect(today.get_by_text("#3 + Chapter Seal + your 30-day review")).to_be_visible()
        # não há dia à frente do 30 para escolher
        expect(page.get_by_text("Already further along?")).to_be_hidden()

        today.get_by_role("button", name="I completed Day 30").click()
        finished = page.locator("section", has=page.get_by_text("You completed the whole journey. Well done."))
        completed = page.get_by_role("img", name=re.compile(r"^Day \d+ done$"))
        for moment in ("no mesmo dia", "2026-11-30 07:00", "2027-03-01 07:00"):
            if moment != "no mesmo dia":
                self.set_clock(moment)
                page.goto(PATH)
            expect(finished).to_be_visible()
            expect(finished).to_contain_text("four more passages are waiting for you")
            expect(finished.get_by_role("link", name="Open the Blueprint")).to_have_attribute(
                "href", "/app/assets/faith-abundance-blueprint.pdf"
            )
            expect(page.get_by_text("30 of 30 days")).to_be_visible()
            expect(completed).to_have_count(30)
            expect(page.get_by_text("Your day today")).to_be_hidden()
            expect(page.get_by_text("opens tomorrow morning")).to_be_hidden()
            expect(page.get_by_text("Already further along?")).to_be_hidden()
            expect(page.get_by_role("button")).to_have_count(0)

    def test_further_along_offers_only_the_days_ahead_and_opens_the_chosen_one_today(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        today = self.today(page)
        choice = page.get_by_label("Already further along?")
        page.get_by_text("Already further along?").click()
        expect(choice.locator("option")).to_have_text([f"Day {n}" for n in range(2, 31)])

        today.get_by_role("button", name="I completed Day 1").click()
        expect(today.get_by_text("Day 2 opens tomorrow morning.")).to_be_visible()
        expect(choice.locator("option")).to_have_text([f"Day {n}" for n in range(2, 31)])
        choice.select_option("Day 2")
        page.get_by_role("button", name="Start here").click()
        expect(today.get_by_role("button", name="I completed Day 2")).to_be_visible()
        expect(today.get_by_text("opens tomorrow morning")).to_be_hidden()
        expect(page.get_by_text("1 of 30 days")).to_be_visible()

        page.get_by_text("Already further along?").click()
        expect(choice.locator("option")).to_have_text([f"Day {n}" for n in range(3, 31)])

    def test_days_done_are_counted_for_the_journey(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        counted = "() => [Library.blueprint.done(), Library.blueprint.total]"
        self.assertEqual(page.evaluate(counted), [0, 30])

        self.today(page).get_by_role("button", name="I completed Day 1").click()
        self.assertEqual(page.evaluate(counted), [1, 30])
        page.get_by_text("Already further along?").click()
        page.get_by_label("Already further along?").select_option("Day 12")
        page.get_by_role("button", name="Start here").click()
        self.assertEqual(page.evaluate(counted), [11, 30])
        # escolher um dia que já passou não desmarca nada
        page.evaluate("() => Library.blueprint.startAt(3)")
        self.assertEqual(page.evaluate(counted), [11, 30])
        page.close()

        page = self.new_page(now="2026-12-10 08:00")
        page.goto(PATH)
        self.assertEqual(page.evaluate(counted), [11, 30])

    def test_a_chime_plays_when_a_day_is_completed(self):
        self.context.add_init_script(
            "window.notes = 0;"
            "const start = OscillatorNode.prototype.start;"
            "OscillatorNode.prototype.start = function (...when) { window.notes += 1; return start.apply(this, when); };"
        )
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        page.get_by_text("Already further along?").click()
        page.get_by_label("Already further along?").select_option("Day 4")
        page.get_by_role("button", name="Start here").click()
        expect(page.get_by_text("3 of 30 days")).to_be_visible()
        self.assertEqual(page.evaluate("() => window.notes"), 0)

        self.today(page).get_by_role("button", name="I completed Day 4").click()
        expect(page.get_by_text("Day 4 is done.")).to_be_visible()
        self.assertGreater(page.evaluate("() => window.notes"), 0)

    def test_path_left_open_overnight_opens_the_next_day_in_the_morning(self):
        page = self.named_page("Maria", now="2026-11-29 21:00")
        page.goto(PATH)
        today = self.today(page)
        today.get_by_role("button", name="I completed Day 1").click()
        expect(today.get_by_text("Day 2 opens tomorrow morning.")).to_be_visible()

        self.set_clock("2026-11-30 07:00")
        # o comprador volta ao celular com a página ainda aberta
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
        expect(today.get_by_role("button", name="I completed Day 2")).to_be_visible()
        expect(today.get_by_text("“I entrust my decisions to the Lord”")).to_be_visible()
        expect(today.get_by_text("opens tomorrow morning")).to_be_hidden()

    def test_top_of_the_path_leads_back_into_the_library(self):
        # A Journey (ticket 4) ainda não está no ramo: enquanto isso o topo volta
        # para o Time To Flourish. Quando ela chegar, o topo passa a ser "‹ My journey".
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto(PATH)
        page.get_by_role("link", name="‹ Time To Flourish").click()
        expect(page).to_have_url(re.compile(r"/app/p/time-to-flourish/$"))
        expect(page.get_by_role("link", name="Read now")).to_be_visible()
