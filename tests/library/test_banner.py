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

    def test_tap_to_hear_plays_the_video_once_with_sound_and_the_picture_comes_back(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/")  # a primeira visita, que mostra "Welcome"
        asked = []
        page.on("request", lambda request: asked.append((request.method, request.url)))
        page.goto("/app/")
        top = top_of(page)
        video = top.locator("video")
        hear = top.get_by_role("button", name="Tap to hear")

        # Antes do toque a página abre leve: nada do vídeo.
        expect(hear).to_be_visible()
        expect(video).to_have_count(0)
        self.assertEqual([url for _, url in asked if url.endswith(".mp4")], [])

        # O navegador de teste é mudo (o ajudante cala o vídeo no play). Esta escuta
        # entra depois dele e anota como a página pediu o vídeo: com som ou sem.
        page.evaluate(
            """() => {
              const play = HTMLMediaElement.prototype.play;
              HTMLMediaElement.prototype.play = function () {
                window.askedWithSound = !this.muted && this.volume > 0;
                return play.call(this);
              };
            }"""
        )
        hear.click()

        expect(video).to_have_attribute("src", "/app/assets/video/jesus-morning.mp4")
        expect(video).to_have_js_property("paused", False)
        expect(hear).to_be_hidden()
        self.assertIs(page.evaluate("() => window.askedWithSound"), True)
        page.wait_for_function("() => { const v = document.querySelector('video'); return v && v.currentTime > 1; }")

        # Acabou (uns 5 segundos): o vídeo sai, a imagem e o botão voltam.
        expect(video).to_have_count(0, timeout=20_000)
        self.assert_top_is(page, "morning")
        expect(hear).to_be_visible()
        self.assertEqual([method for method, _ in asked if method != "GET"], [], "nenhum aviso ao servidor")

    def test_when_the_video_fails_the_button_goes_away_and_the_picture_stays(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.route("**/*.mp4", lambda route: route.abort())
        page.goto("/app/")
        top = top_of(page)
        hear = top.get_by_role("button", name="Tap to hear")

        hear.click()

        expect(top.locator("video")).to_have_count(0)
        expect(hear).to_be_hidden()
        self.assert_top_is(page, "welcome")

    def test_library_left_open_overnight_shows_the_new_day_when_the_buyer_comes_back(self):
        back_to_the_library = "() => document.dispatchEvent(new Event('visibilitychange'))"
        page = self.named_page("Maria", now="2026-11-29 20:30")
        page.goto("/app/")
        today = page.locator("section").filter(has_text="Today ·")
        # a primeira visita mostra "Welcome" enquanto o dia for o mesmo
        page.evaluate(back_to_the_library)
        self.assert_top_is(page, "welcome")

        page.goto("/app/journal/")
        page.get_by_label("Today I am thankful for…").fill("my daughter's call")
        page.get_by_label("The sentence that touched me most is…").fill("I open my hands to receive")
        page.get_by_label("My small step of faith today will be…").fill("calling my sister")
        page.get_by_role("button", name="Save my journal").click()
        page.get_by_role("link", name="My library").click()
        self.assert_top_is(page, "evening")
        expect(today.get_by_text("Sunday, November 29")).to_be_visible()
        expect(today.get_by_role("link", name="You wrote your three lines")).to_be_visible()

        # a Library instalada no celular fica aberta, e o comprador volta na manhã seguinte
        self.set_clock("2026-11-30 07:30")
        page.evaluate(back_to_the_library)

        self.assert_top_is(page, "morning")
        expect(today.get_by_text("Monday, November 30")).to_be_visible()
        expect(today.get_by_text("Sunday, November 29")).to_have_count(0)
        expect(today.get_by_role("link", name="Write my three lines")).to_be_visible()
        expect(today.get_by_text("You wrote your three lines")).to_have_count(0)
        expect(today.get_by_role("link", name="Write my three lines").locator(".step-dot")).to_have_text("2")

    def test_first_visit_left_open_overnight_greets_by_the_hour_the_next_day(self):
        page = self.named_page("Maria", now="2026-11-29 20:30")
        page.goto("/app/")
        self.assert_top_is(page, "welcome")

        self.set_clock("2026-11-30 13:00")
        page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
        self.assert_top_is(page, "afternoon")
