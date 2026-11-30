"""O topo da página inicial: imagem do momento, vídeo curto e saudação (parte do ticket 2)."""
import re

from playwright.sync_api import expect

from support import BrowserCase

MOMENTS = ("welcome", "morning", "afternoon", "evening")
# A saudação e a linha em dourado de cada momento, como na Library antiga.
WORDS = {
    "welcome": ("Welcome", "Everything you received is here, in one place."),
    "morning": ("Good morning", "Begin the day with your Script."),
    "afternoon": ("Good afternoon", "A quiet moment is waiting for you."),
    "evening": ("Good evening", "Rest your heart here before the day ends."),
}


def top_of(page):
    """O bloco do topo: o que traz a saudação."""
    return page.locator("section", has=page.get_by_role("heading", level=1))


class Banner(BrowserCase):
    def assert_top_is(self, page, moment, name="Maria"):
        top = top_of(page)
        picture = top.locator("img")
        expect(picture).to_have_attribute("src", re.compile(rf"^/app/assets/art/jesus-{moment}\.webp$"))
        expect(picture).to_be_visible()
        self.assertEqual(picture.evaluate("img => img.decode().then(() => img.naturalWidth)"), 768)
        hello, line = WORDS[moment]
        expect(top.get_by_role("heading", level=1)).to_have_text(f"{hello}, {name}.")
        expect(top.get_by_text(line, exact=True)).to_be_visible()

    def test_every_picture_and_video_of_the_top_responds(self):
        # A varredura parada não vê endereços montados em script: confere aqui.
        page = self.named_page("Maria")
        for moment in MOMENTS:
            for address, kind in (
                (f"/app/assets/art/jesus-{moment}.webp", "image/webp"),
                (f"/app/assets/video/jesus-{moment}.mp4", "video/mp4"),
            ):
                with self.subTest(address):
                    response = page.request.get(address)
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.headers["content-type"], kind)

    def test_first_visit_shows_the_welcome_picture_whatever_the_hour(self):
        page = self.named_page("Maria", now="2026-11-29 20:30")
        page.goto("/app/")

        self.assert_top_is(page, "welcome")

    def test_after_the_first_visit_the_top_follows_the_hour_on_the_phone(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/")  # a primeira visita, que mostra "Welcome"

        for hour, moment in (
            ("04:59", "evening"),
            ("05:00", "morning"),
            ("11:59", "morning"),
            ("12:00", "afternoon"),
            ("17:59", "afternoon"),
            ("18:00", "evening"),
            ("23:30", "evening"),
        ):
            with self.subTest(hour):
                self.set_clock(f"2026-11-30 {hour}")
                page.goto("/app/")
                self.assert_top_is(page, moment)
