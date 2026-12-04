"""Journal: as três linhas da manhã, a linha da noite e os dias passados (ticket 6)."""
import re

from playwright.sync_api import expect

from support import BLOCKED_STORAGE, FULL_STORAGE, BrowserCase, held, release

THANKFUL = "Today I am thankful for…"
SENTENCE = "The sentence that touched me most is…"
STEP = "My small step of faith today will be…"
EVENING = "Where did I see God's hand today?"
NOT_SAVED = "This phone could not save your lines. Please write them on paper before you leave this page."


class Journal(BrowserCase):
    def save(self, page):
        page.get_by_role("button", name="Save my journal").click()

    def test_lines_saved_today_are_there_when_the_journal_is_reopened(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        expect(page.get_by_text("Sunday, November 29")).to_be_visible()

        page.get_by_label(THANKFUL).fill("my daughter's call")
        page.get_by_label(SENTENCE).fill("I open my hands to receive")
        page.get_by_label(STEP).fill("calling my sister")
        page.get_by_label(EVENING).fill("a stranger held the door")
        self.save(page)
        expect(page.get_by_text("Your three lines are written. Step 2 is done.")).to_be_visible()
        page.close()

        page = self.new_page()
        page.goto("/app/journal/")
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")
        expect(page.get_by_label(SENTENCE)).to_have_value("I open my hands to receive")
        expect(page.get_by_label(STEP)).to_have_value("calling my sister")
        expect(page.get_by_label(EVENING)).to_have_value("a stranger held the door")

        page.get_by_label(STEP).fill("visiting my sister")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        page.reload()
        expect(page.get_by_label(STEP)).to_have_value("visiting my sister")
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")

    def test_next_day_starts_empty_and_past_days_list_newest_first(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        past = page.locator("section", has=page.get_by_role("heading", name="My past days"))
        expect(past.get_by_text("Your first lines will appear here.")).to_be_visible()

        page.get_by_label(THANKFUL).fill("my daughter's call")
        page.get_by_label(EVENING).fill("a stranger held the door")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        expect(past.get_by_text("Your first lines will appear here.")).to_be_visible()

        self.set_clock("2026-11-30 08:00")
        page.goto("/app/journal/")
        expect(page.get_by_text("Monday, November 30")).to_be_visible()
        for label in (THANKFUL, SENTENCE, STEP, EVENING):
            expect(page.get_by_label(label)).to_have_value("")
        expect(past.get_by_text("Your first lines will appear here.")).to_be_hidden()
        days = past.get_by_role("listitem")
        expect(days).to_have_count(1)
        expect(days.first).to_contain_text("Sunday, November 29")
        expect(days.first).to_contain_text("my daughter's call")
        expect(days.first).to_contain_text("a stranger held the door")
        expect(days.first).not_to_contain_text(SENTENCE)

        page.get_by_label(STEP).fill("forgiving my brother")
        self.save(page)
        self.set_clock("2026-12-02 21:00")
        page.goto("/app/journal/")
        expect(days).to_have_count(2)
        expect(days.nth(0)).to_contain_text("Monday, November 30")
        expect(days.nth(0)).to_contain_text("forgiving my brother")
        expect(days.nth(1)).to_contain_text("Sunday, November 29")

    def test_saving_with_everything_empty_writes_no_entry(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        past = page.locator("section", has=page.get_by_role("heading", name="My past days"))

        self.save(page)
        warning = page.get_by_text("Write at least one line before saving.")
        expect(warning).to_be_visible()
        page.get_by_label(THANKFUL).fill("   ")
        expect(warning).to_be_hidden()
        page.get_by_label(EVENING).fill("\n\n")
        self.save(page)
        expect(warning).to_be_visible()
        expect(page.get_by_text("Saved.")).to_be_hidden()

        self.set_clock("2026-11-30 08:00")
        page.goto("/app/journal/")
        expect(past.get_by_text("Your first lines will appear here.")).to_be_visible()
        expect(past.get_by_role("listitem")).to_have_count(0)

    def test_lines_typed_before_the_page_finishes_loading_are_kept_and_saved(self):
        # rede lenta: o comprador digita antes de o script do Journal chegar
        page = self.named_page("Maria", now="2026-11-29 08:00")
        slow = held(page, "**/app/journal/journal.js")
        page.goto("/app/journal/", wait_until="commit")
        page.get_by_label(THANKFUL).fill("my daughter's call")
        release(page, slow)
        expect(page.locator("[data-today]")).not_to_be_empty()
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()

    def test_today_card_marks_the_three_lines_done_on_the_day_they_are_written(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/")
        page.get_by_role("link", name="Write my three lines").click()
        expect(page).to_have_url(re.compile(r"/app/journal/$"))

        page.get_by_label(THANKFUL).fill("my daughter's call")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        page.get_by_role("link", name="My library").click()
        expect(page.get_by_role("link", name="Write my three lines")).to_be_visible()

        page.get_by_role("link", name="Write my three lines").click()
        page.get_by_label(SENTENCE).fill("I open my hands to receive")
        page.get_by_label(STEP).fill("calling my sister")
        self.save(page)
        expect(page.get_by_text("Your three lines are written. Step 2 is done.")).to_be_visible()
        page.get_by_role("link", name="My library").click()
        expect(page.get_by_role("link", name="You wrote your three lines")).to_be_visible()
        expect(page.get_by_text("Write my three lines")).to_have_count(0)

        self.set_clock("2026-11-30 08:00")
        page.goto("/app/")
        expect(page.get_by_role("link", name="Write my three lines")).to_be_visible()
        expect(page.get_by_text("You wrote your three lines")).to_have_count(0)

    def test_days_written_are_counted_for_the_journey(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        days = "() => Library.journal.days()"
        self.assertEqual(page.evaluate(days), 0)

        self.save(page)
        self.assertEqual(page.evaluate(days), 0)
        page.get_by_label(THANKFUL).fill("my daughter's call")
        self.save(page)
        self.assertEqual(page.evaluate(days), 1)
        page.get_by_label(EVENING).fill("a stranger held the door")
        self.save(page)
        self.assertEqual(page.evaluate(days), 1)

        self.set_clock("2026-12-01 21:00")
        page.goto("/app/journal/")
        page.get_by_label(EVENING).fill("rain after a dry week")
        self.save(page)
        page.close()

        page = self.new_page()
        page.goto("/app/")
        self.assertEqual(page.evaluate(days), 2)

    def test_journal_stays_on_the_phone_and_has_no_prayer_wall_option(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        expect(page.get_by_text("Only you can read what you write here.")).to_be_visible()
        sent = []
        page.on("request", lambda request: sent.append(request.url))

        page.get_by_label(THANKFUL).fill("my daughter's call")
        page.get_by_label(SENTENCE).fill("I open my hands to receive")
        page.get_by_label(STEP).fill("calling my sister")
        page.get_by_label(EVENING).fill("a stranger held the door")
        self.save(page)
        expect(page.get_by_text("Your three lines are written. Step 2 is done.")).to_be_visible()

        self.assertEqual(sent, [])
        expect(page.get_by_role("checkbox")).to_have_count(0)
        for gone in ("Prayer Wall", "Pray for someone", "Step 3"):
            expect(page.get_by_text(gone)).to_have_count(0)

    def test_past_lines_are_shown_as_plain_text(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        typed = '<img src=x onerror="document.title=1"><b>grace</b>\nand a second line'
        page.get_by_label(THANKFUL).fill(typed)
        self.save(page)

        self.set_clock("2026-11-30 08:00")
        page.goto("/app/journal/")
        day = page.get_by_role("listitem")
        expect(day).to_contain_text('<img src=x onerror="document.title=1"><b>grace</b>')
        expect(day).to_contain_text("and a second line")
        self.assertEqual(day.locator("img, b").count(), 0)
        self.assertEqual(page.title(), "My Journal")

    def test_a_soft_chime_plays_once_when_the_three_lines_are_completed(self):
        self.context.add_init_script(
            "window.notes = 0;"
            "const start = OscillatorNode.prototype.start;"
            "OscillatorNode.prototype.start = function (...when) { window.notes += 1; return start.apply(this, when); };"
        )
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")

        page.get_by_label(THANKFUL).fill("my daughter's call")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        self.assertEqual(page.evaluate("() => window.notes"), 0)

        page.get_by_label(SENTENCE).fill("I open my hands to receive")
        page.get_by_label(STEP).fill("calling my sister")
        self.save(page)
        expect(page.get_by_text("Your three lines are written. Step 2 is done.")).to_be_visible()
        played = page.evaluate("() => window.notes")
        self.assertGreater(played, 0)

        page.get_by_label(EVENING).fill("a stranger held the door")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        self.assertEqual(page.evaluate("() => window.notes"), played)

    def test_journal_left_open_overnight_turns_to_the_new_day(self):
        page = self.named_page("Maria", now="2026-11-29 21:00")
        page.goto("/app/journal/")
        page.get_by_label(EVENING).fill("a stranger held the door")
        self.save(page)

        self.set_clock("2026-11-30 07:00")
        # o comprador volta ao celular com o Journal ainda aberto
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")

        expect(page.get_by_text("Monday, November 30")).to_be_visible()
        expect(page.get_by_label(EVENING)).to_have_value("")
        expect(page.get_by_role("listitem")).to_contain_text("a stranger held the door")

    def test_saving_in_a_second_tab_keeps_the_lines_written_in_the_first(self):
        first = self.named_page("Maria", now="2026-11-29 08:00")
        first.goto("/app/journal/")
        second = self.new_page()  # o Journal aberto duas vezes no mesmo aparelho, ainda vazio
        second.goto("/app/journal/")

        first.get_by_label(THANKFUL).fill("my daughter's call")
        first.get_by_label(SENTENCE).fill("I open my hands to receive")
        first.get_by_label(STEP).fill("calling my sister")
        self.save(first)
        expect(first.get_by_text("Your three lines are written. Step 2 is done.")).to_be_visible()

        second.get_by_label(EVENING).fill("a stranger held the door")
        self.save(second)
        expect(second.get_by_text("Saved.")).to_be_visible()
        # as linhas gravadas pela outra aba aparecem nesta, em vez de serem apagadas
        expect(second.get_by_label(THANKFUL)).to_have_value("my daughter's call")

        page = self.new_page()
        page.goto("/app/journal/")
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")
        expect(page.get_by_label(SENTENCE)).to_have_value("I open my hands to receive")
        expect(page.get_by_label(STEP)).to_have_value("calling my sister")
        expect(page.get_by_label(EVENING)).to_have_value("a stranger held the door")
        page.goto("/app/")
        expect(page.get_by_role("link", name="You wrote your three lines")).to_be_visible()

    def test_a_line_the_buyer_erases_is_erased_and_erasing_them_all_removes_the_day(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        page.get_by_label(THANKFUL).fill("my daughter's call")
        page.get_by_label(EVENING).fill("a stranger held the door")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()

        page.get_by_label(EVENING).fill("")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        page.reload()
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")
        expect(page.get_by_label(EVENING)).to_have_value("")

        page.get_by_label(THANKFUL).fill("")
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        expect(page.get_by_text("Write at least one line before saving.")).to_be_hidden()
        page.reload()
        for label in (THANKFUL, SENTENCE, STEP, EVENING):
            expect(page.get_by_label(label)).to_have_value("")

        self.set_clock("2026-11-30 08:00")
        page.goto("/app/journal/")
        expect(page.get_by_text("Your first lines will appear here.")).to_be_visible()
        expect(page.get_by_role("listitem")).to_have_count(0)

    def test_lines_typed_before_midnight_and_not_saved_stay_on_the_day_they_were_written(self):
        page = self.named_page("Maria", now="2026-11-29 23:55")
        page.goto("/app/journal/")
        page.get_by_label(EVENING).fill("a stranger held the door")

        self.set_clock("2026-11-30 00:05")
        # o comprador volta ao celular com o Journal ainda aberto, sem ter salvado
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")

        expect(page.get_by_text("Monday, November 30")).to_be_visible()
        expect(page.get_by_label(EVENING)).to_have_value("")
        day = page.get_by_role("listitem")
        expect(day).to_contain_text("Sunday, November 29")
        expect(day).to_contain_text("a stranger held the door")

    def test_saving_just_after_midnight_writes_on_the_day_the_page_shows(self):
        page = self.named_page("Maria", now="2026-11-29 23:55")
        page.goto("/app/journal/")
        page.get_by_label(THANKFUL).fill("my daughter's call")
        page.get_by_label(SENTENCE).fill("I open my hands to receive")
        page.get_by_label(STEP).fill("calling my sister")

        self.set_clock("2026-11-30 00:02")  # a página ficou na frente o tempo todo
        self.save(page)
        expect(page.get_by_text("Saved.")).to_be_visible()
        expect(page.get_by_text("Sunday, November 29")).to_be_visible()

        page.goto("/app/journal/")
        expect(page.get_by_text("Monday, November 30")).to_be_visible()
        for label in (THANKFUL, SENTENCE, STEP, EVENING):
            expect(page.get_by_label(label)).to_have_value("")
        day = page.get_by_role("listitem")
        expect(day).to_contain_text("Sunday, November 29")
        expect(day).to_contain_text("calling my sister")
        page.goto("/app/")
        expect(page.get_by_role("link", name="Write my three lines")).to_be_visible()

    def test_when_the_phone_cannot_keep_the_lines_the_journal_says_so(self):
        page = self.named_page("Maria", now="2026-11-29 08:00")
        page.goto("/app/journal/")
        page.evaluate(FULL_STORAGE)

        page.get_by_label(THANKFUL).fill("my daughter's call")
        self.save(page)
        expect(page.get_by_role("alert")).to_have_text(NOT_SAVED)
        expect(page.get_by_text("Saved.")).to_be_hidden()
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")

        # virar o dia não leva embora o que o aparelho não guardou
        self.set_clock("2026-11-30 08:00")
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
        expect(page.get_by_role("alert")).to_have_text(NOT_SAVED)
        expect(page.get_by_label(THANKFUL)).to_have_value("my daughter's call")

    def test_with_storage_blocked_the_journal_warns_and_leaves_no_line_in_the_tab(self):
        self.context.add_init_script(BLOCKED_STORAGE)
        page = self.new_page(now="2026-11-29 08:00")
        page.goto("/app/journal/")
        page.get_by_label("What is your email?").fill("maria@example.com")
        page.get_by_label("What is your first name?").fill("Maria")
        page.get_by_role("button", name="Open my library").click()
        page.get_by_role("link", name="Skip for now").click()

        page.get_by_label(THANKFUL).fill("my daughter's call")
        self.save(page)
        expect(page.get_by_role("alert")).to_have_text(NOT_SAVED)
        # o que o próximo site aberto nesta aba conseguiria ler
        self.assertNotIn("daughter", page.evaluate("() => window.name"))
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")
