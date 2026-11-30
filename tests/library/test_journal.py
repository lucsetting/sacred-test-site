"""Journal: as três linhas da manhã, a linha da noite e os dias passados (ticket 6)."""
from playwright.sync_api import expect

from support import BrowserCase

THANKFUL = "Today I am thankful for…"
SENTENCE = "The sentence that touched me most is…"
STEP = "My small step of faith today will be…"
EVENING = "Where did I see God's hand today?"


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
