"""Ajuda e pedido da Seed de volta (ticket 11)."""
import re
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect

from support import BLOCKED_STORAGE, FULL_STORAGE, SUPPORT_EMAIL, BrowserCase, library_pages

SKIP = "Skip the questions and send my request"
REFUND = "I still want my seed returned"
BOUGHT_WITH = "The email you used when you bought"
ANYTHING = "Anything you want us to know (optional)"
DECISION = "Maria, what would you like to do now?"
EMAIL_LINK_LIMIT = 2000  # acima disto há aplicativo de e-mail que corta o link
NOT_KEPT = (
    "This phone could not save your answers. You can still send your request:"
    " finish it in this visit, without closing this page."
)
SECTIONS = [
    "First, what happened",
    "Your Divine Manifestation Script",
    "Your Faith & Abundance Blueprint",
    "Getting in and finding things",
    "What got in the way",
    "The Key to Prosperity",
    "The Circle",
    "The Miracle Moment",
    "The Gnosis Code",
    "The Abundance Rituals",
    "What would make this right",
]
# Respostas que abrem um passo que só aparece depois delas.
OPENS_A_STEP = {
    "What is the main reason you are asking for your seed back?": "I did not mean to buy all of this",
    "When you prayed your Script, how did you say it?": "Silently, with my eyes only",
}
# Os únicos lugares aonde um atalho do questionário pode levar.
SHORTCUTS = {"/app/p/time-to-flourish/script/", "/app/p/time-to-flourish/", "/app/welcome/install/"}

# No lugar do aplicativo de e-mail e da área de transferência do aparelho: guarda
# o link mailto: que a página abriu e o texto que ela copiou.
PHONE = """(() => {
  window.mailOpened = [];
  document.addEventListener('click', event => {
    const link = event.target.closest && event.target.closest('a[href^="mailto:"]');
    if (!link) return;
    event.preventDefault();
    window.mailOpened.push(link.href);
  }, true);
  Object.defineProperty(navigator, 'clipboard', {
    configurable: true,
    value: { writeText: text => { window.textCopied = text; return Promise.resolve(); } },
  });
})();"""


def email_of(link):
    """(destinatário, assunto, corpo) de um link mailto:."""
    parts = urlsplit(link)
    fields = parse_qs(parts.query, strict_parsing=True)
    return parts.path, fields["subject"][0], fields["body"][0].replace("\r\n", "\n")


class Ajuda(BrowserCase):
    def request_page(self, name="Maria"):
        page = self.named_page(name)
        page.emulate_media(reduced_motion="reduce")  # sem a rolagem suave a cada tela, que só atrasa o teste
        page.add_init_script(PHONE)
        page.goto("/app/refund/")
        return page

    def watch_network(self, page):
        """Lista que recebe o endereço de tudo o que a página pedir à rede daqui em diante."""
        asked = []
        page.on("request", lambda request: asked.append(request.url))
        return asked

    def email_opened(self, page):
        """O link que a página abriu no aplicativo de e-mail (um só)."""
        opened = page.evaluate("window.mailOpened")
        self.assertEqual(len(opened), 1, opened)
        self.assertLess(len(opened[0]), EMAIL_LINK_LIMIT)
        return opened[0]

    def test_help_brings_the_three_shortcuts_and_the_support_email(self):
        page = self.named_page("Maria")
        page.goto("/app/")
        page.get_by_role("link", name="Help and requests").click()

        expect(page).to_have_url(re.compile(r"/app/help/$"))
        expect(page.get_by_role("heading", level=1)).to_have_text("Help and requests")
        shortcuts = {
            "Put the library on my phone": "/app/welcome/install/",
            "Open my Script": "/app/p/time-to-flourish/script/",
            "Ask for my seed back": "/app/refund/",
        }
        for name, address in shortcuts.items():
            expect(page.get_by_role("link", name=re.compile(name))).to_have_attribute("href", address)
        support = page.get_by_role("link", name=SUPPORT_EMAIL)
        expect(support).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)

        page.get_by_role("link", name=re.compile("Ask for my seed back")).click()
        expect(page).to_have_url(re.compile(r"/app/refund/$"))
        page.get_by_role("link", name="‹ Help and requests").click()
        expect(page).to_have_url(re.compile(r"/app/help/$"))
        page.get_by_role("link", name="‹ My library").click()
        expect(page).to_have_url(re.compile(r"/app/$"))

    def test_every_page_shows_the_support_email(self):
        page = self.named_page("Maria")
        for address in library_pages():
            with self.subTest(address):
                page.goto(address)
                support = page.get_by_role("link", name=SUPPORT_EMAIL).first
                expect(support).to_be_visible()
                expect(support).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)

    def test_request_page_explains_the_guarantee_without_counting_days(self):
        page = self.named_page("Maria")
        page.goto("/app/refund/")

        expect(page.get_by_role("heading", level=1)).to_have_text("Your seed, your decision")
        expect(page.get_by_text("Maria, your 90-Day Harvest Guarantee is real.")).to_be_visible()
        expect(page.get_by_text("Your guarantee lasts 90 days from the day of your purchase.")).to_be_visible()
        expect(page.get_by_text(re.compile(r"\d+ days? left"))).to_have_count(0)
        expect(page.get_by_role("button", name="Begin the questions")).to_be_visible()
        expect(page.get_by_role("button", name=SKIP)).to_be_visible()

    def test_skipping_goes_straight_to_the_request_which_ends_in_an_email(self):
        page = self.request_page("Maria")
        page.get_by_role("button", name=SKIP).click()

        expect(page.get_by_role("heading", level=1)).to_have_text("Maria, what would you like to do now?")
        expect(page.get_by_role("button", name=REFUND)).to_have_attribute("aria-pressed", "true")
        page.get_by_role("button", name="Send it").click()
        expect(page.get_by_role("alert")).to_have_text(
            "Please type the email you used when you bought, so we can find your order."
        )
        self.assertEqual(page.evaluate("window.mailOpened"), [])

        page.get_by_label(BOUGHT_WITH).fill("  Maria.Buyer@Example.com ")
        page.get_by_label(ANYTHING).fill("Please stop the Circle too.")
        asked = self.watch_network(page)
        page.get_by_role("button", name="Send it").click()

        expect(page.get_by_role("heading", level=1)).to_have_text("Your request is ready to send")
        to, subject, body = email_of(self.email_opened(page))
        self.assertEqual(to, SUPPORT_EMAIL)
        self.assertEqual(subject, "Refund request: Maria, maria.buyer@example.com")
        request = "\n".join(
            (
                "Refund request - Time To Flourish",
                "Decision: I still want my seed returned",
                "First name: Maria",
                "Email used when buying: maria.buyer@example.com",
                "Questions answered: 0 of 36 (skipped the rest)",
                "",
                "In my own words:",
                "Please stop the Circle too.",
            )
        )
        self.assertEqual(body, request.replace("words:\n", "words: "))

        # Para quem não tem aplicativo de e-mail: o endereço e o texto inteiro, para copiar.
        again = page.get_by_role("link", name="Open my email app")
        self.assertEqual(again.get_attribute("href"), page.evaluate("window.mailOpened[0]"))
        did_not_open = page.locator(".card", has_text="Your email did not open?")
        expect(did_not_open.get_by_role("link", name=SUPPORT_EMAIL)).to_have_attribute("href", "mailto:" + SUPPORT_EMAIL)
        shown = page.get_by_text(re.compile("^Refund request - Time To Flourish"))
        self.assertEqual(shown.inner_text(), request)
        page.get_by_role("button", name="Copy the text").click()
        expect(page.get_by_role("status")).to_have_text("Copied.")
        self.assertEqual(page.evaluate("window.textCopied"), request)

        page.wait_for_timeout(300)
        self.assertEqual(asked, [], "enviar o pedido não pode chamar servidor nenhum")

    def test_each_answer_shows_the_reply_that_came_with_it(self):
        page = self.request_page()
        page.get_by_role("button", name="Begin the questions").click()
        title = page.get_by_role("heading", level=1)
        script_stays = page.get_by_text(
            "This is your Divine Manifestation Script and the Faith & Abundance Blueprint."
            " Whatever you decide, your Script stays yours."
        )
        no_names = page.get_by_text("That is all right. You do not need to remember any names.")

        # Escolha múltipla: uma réplica por resposta marcada.
        expect(title).to_have_text("Which part of your order is this request about?")
        page.get_by_role("button", name="Time To Flourish (Script and Blueprint)").click()
        expect(script_stays).to_be_visible()
        page.get_by_role("button", name="I am not sure").click()
        expect(script_stays).to_be_visible()
        expect(no_names).to_be_visible()
        page.get_by_role("button", name="Time To Flourish (Script and Blueprint)").click()
        expect(script_stays).to_have_count(0)
        expect(no_names).to_be_visible()
        page.get_by_role("button", name="Continue").click()

        # Escolha única: a réplica troca com a resposta.
        expect(title).to_have_text("What is the main reason you are asking for your seed back?")
        page.get_by_role("button", name="I need the money back right now").click()
        expect(page.get_by_text("We understand, and there is no shame in it.")).to_be_visible()
        changed = page.get_by_role("button", name="I changed my mind")
        changed.click()
        expect(changed).to_have_attribute("aria-pressed", "true")
        expect(page.get_by_role("button", name="I need the money back right now")).to_have_attribute("aria-pressed", "false")
        expect(page.get_by_text("That is your right, and you owe us no explanation.")).to_be_visible()
        expect(page.get_by_text("We understand, and there is no shame in it.")).to_have_count(0)

    def test_a_question_that_depends_on_an_answer_only_shows_after_it(self):
        page = self.request_page()
        page.get_by_role("button", name="Begin the questions").click()
        title = page.get_by_role("heading", level=1)
        page.get_by_role("button", name="Skip this question").click()

        page.get_by_role("button", name="I did not mean to buy all of this").click()
        page.get_by_role("button", name="Continue").click()
        expect(title).to_have_text("Which part did you not mean to buy?")
        expect(page.get_by_text("3 of 37")).to_be_visible()

        page.get_by_role("button", name="‹ Back").click()
        page.get_by_role("button", name="I changed my mind").click()
        page.get_by_role("button", name="Continue").click()
        expect(title).to_have_text("When you planted your seed, what were you hoping for most?")
        expect(page.get_by_text("3 of 36")).to_be_visible()

    def test_questions_about_a_locked_product_are_for_who_marks_it(self):
        page = self.request_page()
        page.get_by_role("button", name="Begin the questions").click()
        expect(page.get_by_text("1 of 36")).to_be_visible()

        page.get_by_role("button", name="The Circle (World's Largest Manifestation Club)").click()
        expect(page.get_by_text("1 of 38")).to_be_visible()
        title = page.get_by_role("heading", level=1)
        while title.inner_text() != "Did you know the Circle is a membership, billed $27 every month?":
            page.get_by_role("button", name=re.compile("^(Continue|Skip this question)$")).click()

        expect(page.get_by_text("The Circle", exact=True)).to_be_visible()
        page.get_by_role("button", name="No, I did not know that").click()
        expect(page.get_by_text("It is $27 a month and it can be cancelled at any time.")).to_be_visible()
        # o mural saiu da Library: o passo seguinte já é de outro produto ou da última seção
        page.get_by_role("button", name="Continue").click()
        expect(page.get_by_text("What would make this right", exact=True)).to_be_visible()

    def test_a_shortcut_in_a_reply_opens_the_page_and_the_request_keeps_the_place(self):
        page = self.request_page()
        page.get_by_role("button", name="Begin the questions").click()
        title = page.get_by_role("heading", level=1)
        found = "Have you opened your Divine Manifestation Script here in the app?"
        while title.inner_text() != found:
            page.get_by_role("button", name="Skip this question").click()

        page.get_by_role("button", name="No, I never found it").click()
        expect(page.get_by_text("The button below opens it now, and this form keeps your place.")).to_be_visible()
        page.get_by_role("link", name="Open my Script").click()
        expect(page).to_have_url(re.compile(r"/app/p/time-to-flourish/script/$"))
        expect(page.get_by_role("button", name="Amen")).to_be_visible()

        page.goto("/app/refund/")
        expect(title).to_have_text(found)
        expect(page.get_by_role("button", name="No, I never found it")).to_have_attribute("aria-pressed", "true")

    def test_stopping_and_coming_back_resumes_where_the_buyer_stopped(self):
        page = self.request_page()
        page.get_by_role("button", name="Begin the questions").click()
        page.get_by_role("button", name="Time To Flourish (Script and Blueprint)").click()
        page.get_by_role("button", name="Continue").click()
        page.get_by_role("button", name="I tried it and nothing changed").click()
        page.get_by_role("button", name="Continue").click()
        page.get_by_role("button", name="Peace, and less worry").click()
        page.close()

        page = self.new_page()
        page.goto("/app/refund/")
        title = page.get_by_role("heading", level=1)
        expect(title).to_have_text("When you planted your seed, what were you hoping for most?")
        expect(page.get_by_text("3 of 36")).to_be_visible()
        expect(page.get_by_role("button", name="Peace, and less worry")).to_have_attribute("aria-pressed", "true")
        expect(page.get_by_text("That is a good thing to want.")).to_be_visible()

        page.get_by_role("button", name="‹ Back").click()
        expect(title).to_have_text("What is the main reason you are asking for your seed back?")
        expect(page.get_by_role("button", name="I tried it and nothing changed")).to_have_attribute("aria-pressed", "true")
        page.get_by_role("button", name="‹ Back").click()
        expect(page.get_by_role("button", name="Time To Flourish (Script and Blueprint)")).to_have_attribute(
            "aria-pressed", "true"
        )

        # Quem para na primeira tela encontra o convite para continuar.
        page.get_by_role("button", name="‹ Back").click()
        expect(title).to_have_text("Your seed, your decision")
        page.close()
        page = self.new_page()
        page.goto("/app/refund/")
        expect(page.get_by_role("button", name="Begin the questions")).to_have_count(0)
        page.get_by_role("button", name="Continue where I stopped").click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Which part of your order is this request about?")

    def test_the_questionnaire_has_the_eleven_sections_and_the_fifty_two_steps(self):
        page = self.request_page()
        page.get_by_role("button", name="Begin the questions").click()
        title = page.get_by_role("heading", level=1)
        options = page.locator("button[aria-pressed]")
        replies = page.locator(".card")  # a caixa da réplica, debaixo das respostas
        sections, questions, shortcuts, count, said = [], [], set(), "", []

        # Marca todas as respostas de todas as telas: com os cinco Locked products
        # marcados na primeira e as duas respostas de OPENS_A_STEP, nenhum passo fica de fora.
        while title.inner_text() != DECISION:
            question = title.inner_text()
            questions.append(question)
            section = title.locator("xpath=preceding-sibling::p[1]").text_content()
            if section not in sections:
                sections.append(section)
            count = page.get_by_text(re.compile(r"^\d+ of \d+$")).inner_text()
            expect(page.get_by_role("button", name=SKIP)).to_be_visible()

            for i in range(options.count()):
                options.nth(i).click()
                expect(options.nth(i)).to_have_attribute("aria-pressed", "true")
                expect(replies).to_have_count(page.locator("button[aria-pressed=true]").count())
                links = page.get_by_role("main").get_by_role("link").evaluate_all(
                    "links => links.map(link => link.getAttribute('href'))"
                )
                shortcuts.update(links)
                said.append(page.get_by_role("main").inner_text())  # com a réplica desta resposta
            if question in OPENS_A_STEP:
                page.get_by_role("button", name=OPENS_A_STEP[question]).click()
            page.get_by_role("button", name="Continue").click()

        self.assertEqual(sections, SECTIONS)
        self.assertEqual(len(questions), 52)
        self.assertEqual(len(set(questions)), 52)
        self.assertEqual(count, "52 of 52")

        # Nenhuma tela fala do mural, nem diz que a Library tira ou abre alguma coisa conforme a compra.
        everything = "\n".join(said)
        for gone in ("Prayer Wall", "removed from", "leave in your library", "everything you have is here"):
            self.assertNotIn(gone, everything)
        self.assertIn("It is true, and it will not change.", everything)
        self.assertIn("It is true: your Script stays in your library.", everything)

        # Nenhum atalho leva ao mural, à sala do Circle nem ao conteúdo de um Locked product.
        self.assertEqual(shortcuts - {"/app/help/", "mailto:" + SUPPORT_EMAIL}, SHORTCUTS)
        for address in SHORTCUTS:
            self.assertEqual(page.request.get(address).status, 200, address)

        # Mesmo com tudo respondido, o e-mail cabe no link e leva o essencial;
        # a tela mostra todas as perguntas respondidas.
        page.get_by_role("button", name=REFUND).click()
        page.get_by_label(BOUGHT_WITH).fill("maria@example.com")
        page.get_by_role("button", name="Send it").click()
        expect(title).to_have_text("Your request is ready to send")
        body = email_of(self.email_opened(page))[2]
        self.assertIn("Decision: I still want my seed returned", body)
        self.assertIn("Email used when buying: maria@example.com", body)
        self.assertIn("Questions answered: 51 of 52", body)
        # as respostas vão por extenso, como o comprador as leu, e não em código
        self.assertIn(
            "which_products: Time To Flourish (Script and Blueprint); The Key to Prosperity;"
            " The Circle (World's Largest Manifestation Club); The Miracle Moment; The Gnosis Code;"
            " The Abundance Rituals; I am not sure",
            body,
        )
        self.assertIn("main_reason: I did not mean to buy all of this", body)
        self.assertNotRegex(body, r"\b[a-z]+_[a-z_]+\b(?!:)")  # nenhum código de resposta, como not_meant
        self.assertTrue(body.endswith("[Shortened to fit. The full text is on the request page, ready to copy.]"), body)
        shown = page.get_by_text(re.compile("^Refund request - Time To Flourish")).inner_text()
        for question in questions[:-1]:  # a última é o campo de texto, que ficou vazio
            self.assertIn(question, shown)
        self.assertIn("\nWhat is the main reason you are asking for your seed back?\n- I did not mean to buy all of this\n", shown)
        self.assertIn("\n- Walk me through installing the app\n", shown)
        self.assertNotIn("Prayer Wall", shown)

    def test_the_end_opens_an_email_to_support_with_the_decision_and_the_answers(self):
        page = self.request_page("Maria")
        page.get_by_role("button", name="Begin the questions").click()
        title = page.get_by_role("heading", level=1)
        answers = {
            "Which part of your order is this request about?": ["Time To Flourish (Script and Blueprint)"],
            "What is the main reason you are asking for your seed back?": ["I could not find or open my materials"],
            "Is there something we can do for you first? Tap any that would help.": [
                "Walk me through installing the app",
                "Send me the link to my library again",
            ],
        }
        while title.inner_text() != "Is there anything else you would like us to know?":
            for answer in answers.get(title.inner_text(), []):
                page.get_by_role("button", name=answer).click()
            page.get_by_role("button", name=re.compile("^(Continue|Skip this question)$")).click()
        page.get_by_role("textbox", name="Is there anything else you would like us to know?").fill(
            "I never got the email.\nPlease write to my daughter too."
        )
        page.get_by_role("button", name="Continue").click()

        expect(title).to_have_text(DECISION)
        page.get_by_role("button", name="Please help me first, then I will decide").click()
        page.get_by_label(BOUGHT_WITH).fill("maria@example.com")
        expect(page.get_by_label(ANYTHING)).to_have_count(0)  # só para quem pulou as perguntas
        asked = self.watch_network(page)
        page.get_by_role("button", name="Send it").click()

        expect(title).to_have_text("Your message is ready to send, Maria")
        to, subject, body = email_of(self.email_opened(page))
        self.assertEqual(to, SUPPORT_EMAIL)
        self.assertEqual(subject, "Help request: Maria, maria@example.com")
        head = (
            "Help request - Time To Flourish\n"
            "Decision: Please help me first, then I will decide\n"
            "First name: Maria\n"
            "Email used when buying: maria@example.com\n"
            "Questions answered: 4 of 36\n"
            "\n"
        )
        self.assertEqual(
            body,
            head + "In my own words: I never got the email. Please write to my daughter too.\n"
            "\n"
            "Answers, in short:\n"
            "which_products: Time To Flourish (Script and Blueprint)\n"
            "main_reason: I could not find or open my materials\n"
            "help_first: Send me the link to my library again; Walk me through installing the app",
        )
        shown = page.get_by_text(re.compile("^Help request - Time To Flourish"))
        self.assertEqual(
            shown.inner_text(),
            head + "In my own words:\n"
            "I never got the email.\n"
            "Please write to my daughter too.\n"
            "\n"
            "FIRST, WHAT HAPPENED\n"
            "\n"
            "Which part of your order is this request about?\n"
            "- Time To Flourish (Script and Blueprint)\n"
            "\n"
            "What is the main reason you are asking for your seed back?\n"
            "- I could not find or open my materials\n"
            "\n"
            "WHAT WOULD MAKE THIS RIGHT\n"
            "\n"
            "Is there something we can do for you first? Tap any that would help.\n"
            "- Send me the link to my library again\n"
            "- Walk me through installing the app",
        )
        did_not_open = page.locator(".card", has_text="Your email did not open?")
        expect(did_not_open.get_by_role("link", name=SUPPORT_EMAIL)).to_be_visible()
        page.wait_for_timeout(300)
        self.assertEqual(asked, [], "enviar o pedido não pode chamar servidor nenhum")

        # Quem pediu ajuda volta depois para decidir: as respostas continuam lá.
        page.close()
        page = self.new_page()
        page.goto("/app/refund/")
        expect(page.get_by_role("heading", level=1)).to_have_text(DECISION)
        page.get_by_role("button", name="‹ Back").click()
        expect(page.get_by_role("textbox")).to_have_value("I never got the email.\nPlease write to my daughter too.")

    def test_a_long_message_fits_the_email_link_and_stays_whole_on_the_page(self):
        page = self.request_page()
        page.get_by_role("button", name=SKIP).click()
        message = ("Please stop the Circle too, não recebi nada 🙏. " * 31).strip()
        page.get_by_label(BOUGHT_WITH).fill("maria@example.com")
        page.get_by_label(ANYTHING).fill(message)
        page.get_by_role("button", name="Send it").click()

        expect(page.get_by_role("heading", level=1)).to_have_text("Your request is ready to send")
        body = email_of(self.email_opened(page))[2]  # email_opened confere que o link cabe
        self.assertIn("Decision: I still want my seed returned\n", body)
        self.assertIn("Email used when buying: maria@example.com\n", body)
        self.assertIn("In my own words: Please stop the Circle too, não recebi nada 🙏. Please", body)
        self.assertTrue(body.endswith("[Shortened to fit. The full text is on the request page, ready to copy.]"), body)
        self.assertIn(message, page.get_by_text(re.compile("^Refund request - Time To Flourish")).inner_text())

    def test_what_the_buyer_typed_is_shown_as_plain_text(self):
        name = "<b>Ana</b>"
        typed = '<img src=x onerror="document.title=1"><i>hi</i>'
        page = self.request_page(name)
        expect(page.get_by_text(name + ", your 90-Day Harvest Guarantee is real.")).to_be_visible()

        page.get_by_role("button", name=SKIP).click()
        expect(page.get_by_role("heading", level=1)).to_have_text(name + ", what would you like to do now?")
        page.get_by_label(BOUGHT_WITH).fill("ana@example.com")
        page.get_by_label(ANYTHING).fill(typed)
        page.get_by_role("button", name="Send it").click()

        shown = page.get_by_text(re.compile("^Refund request - Time To Flourish"))
        expect(shown).to_contain_text("First name: " + name)
        expect(shown).to_contain_text(typed)
        self.assertEqual(page.get_by_role("main").locator("b, i, img").count(), 0)
        self.assertEqual(page.title(), "Refund request")
        subject, body = email_of(self.email_opened(page))[1:]
        self.assertEqual(subject, "Refund request: " + name + ", ana@example.com")
        self.assertIn("In my own words: " + typed, body)

    def test_keeping_going_or_waiting_sends_nothing(self):
        endings = {
            "I will keep going": ("We are glad you are staying, Maria", "Begin the questions"),
            "I will use my 90 days and decide later": ("Take your time, Maria", "Continue where I stopped"),
        }
        for decision, (farewell, on_return) in endings.items():
            with self.subTest(decision):
                self.new_device()
                page = self.request_page("Maria")
                page.get_by_role("button", name="Begin the questions").click()
                page.get_by_role("button", name="I am not sure").click()
                page.get_by_role("button", name=SKIP).click()

                page.get_by_role("button", name=decision).click()
                expect(page.get_by_label(BOUGHT_WITH)).to_have_count(0)
                asked = self.watch_network(page)
                page.get_by_role("button", name="Confirm").click()

                expect(page.get_by_role("heading", level=1)).to_have_text(farewell)
                expect(page.get_by_role("link", name="Open my email app")).to_have_count(0)
                expect(page.get_by_role("link", name="Back to my library")).to_have_attribute("href", "/app/")
                page.wait_for_timeout(300)
                self.assertEqual(page.evaluate("window.mailOpened"), [])
                self.assertEqual(asked, [])

                # Quem fica começa do zero na próxima vez; quem espera encontra as respostas.
                page.goto("/app/refund/")
                if page.get_by_role("heading", level=1).inner_text() == DECISION:
                    page.get_by_role("button", name="‹ Back").click()
                    page.get_by_role("button", name="‹ Back").click()
                expect(page.get_by_role("button", name=on_return)).to_be_visible()

    def test_the_end_of_a_refund_promises_only_what_the_library_does(self):
        page = self.request_page("Maria")
        page.get_by_role("button", name=SKIP).click()
        page.get_by_label(BOUGHT_WITH).fill("maria@example.com")
        page.get_by_role("button", name="Send it").click()

        expect(page.get_by_role("heading", level=1)).to_have_text("Your request is ready to send")
        expect(
            page.get_by_text(
                "Your Divine Manifestation Script stays yours. Thank you for the time you gave us,"
                " and may the Lord walk with you."
            )
        ).to_be_visible()
        expect(page.get_by_text("removed from your library")).to_have_count(0)

    def test_when_the_phone_cannot_keep_the_answers_the_request_says_so_and_still_ends_in_an_email(self):
        page = self.request_page("Maria")
        warning = page.get_by_role("alert")
        expect(warning).to_have_count(0)
        page.evaluate(FULL_STORAGE)

        page.get_by_role("button", name="Begin the questions").click()
        expect(warning).to_have_text(NOT_KEPT)
        page.get_by_role("button", name="I am not sure").click()
        expect(warning).to_have_text(NOT_KEPT)
        page.get_by_role("button", name=SKIP).click()
        page.get_by_label(BOUGHT_WITH).fill("maria@example.com")
        page.get_by_role("button", name="Send it").click()

        expect(page.get_by_role("heading", level=1)).to_have_text("Your request is ready to send")
        body = email_of(self.email_opened(page))[2]
        self.assertIn("Questions answered: 1 of 36 (skipped the rest)", body)
        self.assertIn("which_products: I am not sure", body)
        expect(warning).to_have_count(0)  # o pedido já está escrito: não há mais o que perder

    def test_with_storage_blocked_the_answers_stay_out_of_the_tab_and_the_request_still_ends_in_an_email(self):
        self.context.add_init_script(BLOCKED_STORAGE)
        page = self.new_page()
        page.emulate_media(reduced_motion="reduce")
        page.add_init_script(PHONE)
        page.goto("/app/refund/")
        page.get_by_label("What is your email?").fill("maria@example.com")
        page.get_by_label("What is your first name?").fill("Maria")
        page.get_by_role("button", name="Open my library").click()
        page.get_by_role("link", name="Skip for now").click()
        tab = "() => window.name"  # o que o próximo site aberto nesta aba conseguiria ler
        before = page.evaluate(tab)

        page.get_by_role("button", name="Begin the questions").click()
        page.get_by_role("button", name="I am not sure").click()
        expect(page.get_by_role("alert")).to_have_text(NOT_KEPT)
        page.get_by_role("button", name=SKIP).click()
        page.get_by_label(BOUGHT_WITH).fill("maria.buyer@example.com")
        page.get_by_label(ANYTHING).fill("Please stop the Circle too.")
        page.get_by_role("button", name="Send it").click()

        expect(page.get_by_role("heading", level=1)).to_have_text("Your request is ready to send")
        self.assertIn("which_products: I am not sure", email_of(self.email_opened(page))[2])
        self.assertEqual(page.evaluate(tab), before)
