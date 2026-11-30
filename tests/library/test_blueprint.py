"""Blueprint: ler, salvar e o caminho de 30 dias (ticket 7)."""
import hashlib
from pathlib import Path

from playwright.sync_api import expect

from support import BrowserCase

TIME_TO_FLOURISH = "/app/p/time-to-flourish/"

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
