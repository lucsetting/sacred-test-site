"""Corrigir o nome em "Your name", no rodapé da Library: vale em todos os Scripts e em qualquer aparelho (ticket 30)."""
from playwright.sync_api import expect

from support import BrowserCase

SCRIPT = "/app/p/time-to-flourish/script/"
FAMILY = "/app/p/family-blessing/"


class Nome(BrowserCase):
    def conta_name(self, email="maria@example.com"):
        return (self.supabase.accounts.get(email) or {}).get("name")

    def save_name(self, page, value):
        footer = page.locator("footer")
        footer.get_by_label("Your name").fill(value)
        footer.get_by_role("button", name="Save").click()

    def test_your_name_in_the_footer_corrects_the_name_in_the_welcome_and_every_script(self):
        page = self.named_page("Maira")  # erro de digitação no funil
        page.goto("/app/")
        footer = page.locator("footer")
        expect(footer.get_by_label("Your name")).to_have_value("Maira")

        self.save_name(page, "Mayra")
        expect(footer.get_by_role("status")).to_have_text("Saved.")
        expect(page.get_by_role("heading", level=1)).to_contain_text(", Mayra.")
        expect(footer).to_contain_text("Not Mayra?")
        self.until(page, lambda: self.conta_name() == "Mayra", "o nome novo subiu para a Conta")

        page.goto(SCRIPT)
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Mayra")
        expect(page.get_by_text("I, Mayra, thank You for the breath of this morning")).to_be_visible()
        self.assertEqual(page.locator("main").inner_text().count("Maira"), 0)
        page.goto(FAMILY)
        expect(page.get_by_text("Mayra, your Script carries your name.")).to_be_visible()

    def test_the_corrected_name_opens_on_another_phone(self):
        page = self.named_page("Maira")
        page.goto("/app/")
        self.save_name(page, "Mayra")
        self.until(page, lambda: self.conta_name() == "Mayra", "o nome novo subiu para a Conta")

        self.new_device()  # outro celular: entra com o mesmo e-mail; a compra ainda diz "Maira"
        page = self.named_page("Maira")
        page.goto("/app/")
        expect(page.get_by_role("heading", level=1)).to_contain_text(", Mayra.")
        expect(page.locator("footer").get_by_label("Your name")).to_have_value("Mayra")
        page.goto(SCRIPT)
        expect(page.get_by_role("heading", level=1)).to_have_text("written for Mayra")

    def test_a_phone_already_signed_in_shows_the_corrected_name_once_the_conta_arrives(self):
        page = self.named_page("Maira")
        page.goto("/app/")
        self.until(page, lambda: self.conta_name() == "Maira", "a Conta foi criada na entrada")
        self.supabase.accounts["maria@example.com"]["name"] = "Mayra"  # corrigiu no outro celular

        held = []  # a Conta demora a chegar: o primeiro GET fica parado até o teste soltar
        page.route(
            "**/rest/v1/library_accounts*",
            lambda route: held.append(route) if route.request.method == "GET" and not held else route.fallback(),
        )
        page.goto("/app/")
        heading = page.get_by_role("heading", level=1)
        expect(heading).to_contain_text(", Maira.")  # enquanto isso, a cópia do aparelho
        self.until(page, lambda: held, "a Library pediu a Conta")
        held[0].fallback()
        expect(heading).to_contain_text(", Mayra.")
        expect(page.locator("footer")).to_contain_text("Not Mayra?")
        expect(page.locator("footer").get_by_label("Your name")).to_have_value("Mayra")

    def test_your_name_follows_the_same_cleaning_and_length_rules(self):
        page = self.named_page("Maria")
        page.goto("/app/")
        footer = page.locator("footer")
        field = footer.get_by_label("Your name")
        heading = page.get_by_role("heading", level=1)

        self.save_name(page, "  Mary   Ann  ")  # espaços sobrando saem
        expect(field).to_have_value("Mary Ann")
        expect(heading).to_contain_text(", Mary Ann.")
        self.until(page, lambda: self.conta_name() == "Mary Ann", "o nome limpo subiu para a Conta")

        for wrong in ("   ", "maria@example.com"):  # vazio e e-mail nunca valem como nome
            self.save_name(page, wrong)
            expect(footer.get_by_role("status")).to_have_text("Write your first name.")
            expect(heading).to_contain_text(", Mary Ann.")
        field.fill("Mary")
        expect(footer.get_by_role("status")).to_be_hidden()  # escrevendo de novo, o aviso sai

        self.save_name(page, "Maximiliana Konstantinopoulou-Vanderbilt-Hughes")  # 47 letras: ficam 40
        expect(heading).to_contain_text(", Maximiliana Konstantinopoulou-Vanderbilt.")
        self.until(
            page, lambda: self.conta_name() == "Maximiliana Konstantinopoulou-Vanderbilt", "o nome de 40 letras subiu"
        )
        page.reload()
        expect(field).to_have_value("Maximiliana Konstantinopoulou-Vanderbilt")
