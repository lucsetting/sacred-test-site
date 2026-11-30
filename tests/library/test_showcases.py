"""Showcases dos Locked products e do Family Blessing (ticket 8)."""
import json
import re

from playwright.sync_api import expect

from support import SUPPORT_EMAIL, BrowserCase

# endereço -> (nome na capa, título do Showcase)
SHOWCASES = {
    "/app/family/": ("The Family Blessing", "A prayer with the name of the person you love in it"),
    "/app/unlock/key-to-prosperity/": ("The Key to Prosperity", "Why money comes, and why it so often does not stay"),
    "/app/unlock/manifestation-club/": (
        "World's Largest Manifestation Club",
        "You were never meant to walk this journey alone",
    ),
    "/app/unlock/miracle-moment/": ("The Miracle Moment", "Prepare your heart before you say a single word"),
    "/app/unlock/gnosis-code/": (
        "The Gnosis Code",
        "Your Script opens your morning. The Gnosis Code closes your day.",
    ),
    "/app/unlock/abundance-rituals/": ("The Abundance Rituals", "Twelve simple rituals. You only need to pick one."),
}

# O que a Library antiga dizia em cada Showcase: a frase que leva o nome do comprador
# e uma frase de cada parte (o que tem dentro, como usar, para quem serve).
OLD_TEXT = {
    "/app/family/": (
        "Maria, your Script carries your name. This one carries theirs.",
        "You may enter up to 3 names, and you receive one prayer for each. You can change the names later.",
        "What each prayer holds",
        "A final blessing with the words of Numbers 6:24-26.",
        "How it works",
        "Type the names, open each prayer, and print it if you like.",
    ),
    "/app/unlock/key-to-prosperity/": (
        "Maria, you pray your Script each morning. And still, you may feel that money comes but does not stay,"
        " and that the bills always arrive first.",
        "What you will find inside",
        "The 21-Day Prosperity Key Practice",
        "How to use it",
        "Read the guide slowly, two parts a week, with a pen in your hand.",
        "This is for you if",
        "You work hard, yet money never seems to stay.",
    ),
    "/app/unlock/manifestation-club/": (
        "Maria, each morning you say your Script in a quiet corner of your home, and it can feel like praying alone.",
        "What you will find inside",
        "Circle Teaching #1: The Faithful Manifestation Method",
        "How to use it",
        "Each morning, after your Script, press play on the 7-minute Daily Circle Alignment.",
        "This is for you if",
        "You pray alone most mornings and would like company in prayer.",
    ),
    "/app/unlock/miracle-moment/": (
        "Maria, most of us come to prayer in a hurry, with a tight chest and a mind full of bills."
        " God hears that prayer too.",
        "What you will find inside",
        "The Miracle Moment Activation Audio",
        "How to use it",
        "When the three minutes end, stay in that calm and speak your Script out loud.",
        "This is for you if",
        "You would rather be gently guided than remember steps.",
    ),
    "/app/unlock/gnosis-code/": (
        "Maria, the morning is when you speak your blessing out loud. The evening is often when the old worries"
        " return: the bills, the doubts, the what-ifs.",
        "What you will find inside",
        "Guided Wholeness Healing",
        "How to use it",
        "Read the Quick Start Guide first; it takes under five minutes.",
        "This is for you if",
        "Your worries tend to come back at night.",
    ),
    "/app/unlock/abundance-rituals/": (
        "Maria, after your mornings with the Script, you may want one small practice to carry gratitude into the"
        " rest of your day.",
        "What you will find inside",
        "A PDF with twelve rituals, each with what it is, how to do it and words to say, plus a 7-day starter"
        " and a 30-day tracker.",
        "How to use it",
        "Use the one-page chooser to pick the ritual that speaks to your heart.",
        "This is for you if",
        "You want one small, concrete act of gratitude each day.",
    ),
}

# endereço -> (nome na lista de links de checkout, botão de compra, frase do preço)
LOCKED = {
    "/app/unlock/key-to-prosperity/": (
        "key-to-prosperity",
        "Open The Key to Prosperity",
        "The Key to Prosperity is $67, in one single payment.",
    ),
    "/app/unlock/manifestation-club/": (
        "manifestation-club",
        "Join the Circle",
        "Membership in the World's Largest Manifestation Club is $27 a month, billed every month,"
        " and you can cancel at any time.",
    ),
    "/app/unlock/miracle-moment/": (
        "miracle-moment",
        "Add The Miracle Moment",
        "The Miracle Moment is $97.11, in one single payment.",
    ),
    "/app/unlock/gnosis-code/": ("gnosis-code", "Add The Gnosis Code", "The Gnosis Code is $39, in one single payment."),
    "/app/unlock/abundance-rituals/": (
        "abundance-rituals",
        "Get The Abundance Rituals",
        "The Abundance Rituals is $7, in one single payment.",
    ),
}

# A lista de links de checkout (app/assets/checkout.js): um nome por botão de compra.
LIST_NAMES = [name for name, _, _ in LOCKED.values()] + ["family-27", "family-47", "family-77", "family-100"]

# O que só o bloco de compra diz: preço, botão, pagamento, garantia e o atalho até ele.
SELLING = re.compile(
    r"\$\s?\d|payment|guarantee|checkout|how to get it|choose your seed|plant a|join the circle"
    r"|open the key|add the |get the abundance",
    re.I,
)


def seen(page):
    """O texto que está à vista na página, em uma linha."""
    return re.sub(r"\s+", " ", page.locator("main").inner_text())


class Showcases(BrowserCase):
    def give_links(self, page, links):
        """Entrega à página uma lista de links de checkout de exemplo no lugar da que está no repositório."""
        address = "**/app/assets/checkout.js"
        body = "Library.checkout = " + json.dumps(links) + ";"
        page.unroute(address)
        page.route(address, lambda route: route.fulfill(content_type="text/javascript", body=body))

    def assert_nothing_sells(self, page):
        self.assertIsNone(SELLING.search(seen(page)), "bloco de compra à vista")
        # get_by_role só enxerga o que a leitura de tela enxerga.
        read_aloud = page.get_by_role("link").evaluate_all("links => links.map(a => a.textContent.trim())")
        self.assertEqual(read_aloud, ["‹ My library", SUPPORT_EMAIL])
        expect(page.get_by_role("button")).to_have_count(0)

    def test_library_shows_the_six_covers_and_each_opens_its_showcase(self):
        page = self.named_page("Maria")
        for address, (cover, title) in SHOWCASES.items():
            with self.subTest(address):
                page.goto("/app/")
                shelf = page.locator("section").filter(
                    has=page.get_by_role("heading", name="Not in your library yet")
                )
                expect(shelf.get_by_role("link")).to_have_count(6)
                image = shelf.get_by_alt_text(cover)
                self.assertGreater(image.evaluate("img => img.decode().then(() => img.naturalWidth)"), 0)

                shelf.get_by_role("link", name=cover).click()

                expect(page).to_have_url(re.compile(re.escape(address) + "$"))
                expect(page.get_by_role("heading", level=1)).to_have_text(title)
                expect(page.get_by_alt_text(cover)).to_be_visible()

    def test_each_showcase_brings_the_old_text_with_the_buyer_name(self):
        page = self.named_page("Maria")
        for address, sentences in OLD_TEXT.items():
            with self.subTest(address):
                page.goto(address)
                expect(page.get_by_role("heading", level=1)).to_be_visible()
                text = seen(page)
                for sentence in sentences:
                    self.assertIn(sentence, text)
                page.get_by_role("link", name="My library").click()
                expect(page).to_have_url(re.compile(r"/app/$"))

    def test_no_showcase_sells_while_the_owner_has_given_no_checkout_link(self):
        """Com a lista que está no repositório, vazia. Muda no dia em que o dono informar um link."""
        page = self.named_page("Maria")
        for address in SHOWCASES:
            with self.subTest(address):
                page.goto(address)
                expect(page.get_by_role("heading", level=1)).to_be_visible()
                self.assert_nothing_sells(page)

    def test_with_a_link_the_buy_button_shows_and_leads_exactly_to_it(self):
        self.context.route(
            "https://example.com/**",
            lambda route: route.fulfill(content_type="text/html", body="<title>example checkout</title>"),
        )
        page = self.named_page("Maria")
        for address, (name, button, price) in LOCKED.items():
            with self.subTest(address):
                link = f"https://example.com/pay/{name}?ref=library&plan=1#top"
                self.give_links(page, {name: link})
                page.goto(address)

                buy = page.get_by_role("link", name=button, exact=True)
                expect(buy).to_be_visible()
                expect(buy).to_have_attribute("href", link)
                expect(page.get_by_text(price)).to_be_visible()
                expect(page.get_by_text("You will finish on our secure payment page.", exact=True)).to_be_visible()
                # a Library não abre nada sozinha depois da compra: ela não sabe quem comprou o quê
                self.assertNotRegex(page.content(), r"(?i)payment is approved|opens here")
                expect(page.get_by_text("Money-back guarantee", exact=True)).to_be_visible()

                page.get_by_role("link", name="How to get it").click()
                expect(buy).to_be_in_viewport()
                buy.click()
                expect(page).to_have_url(link)

    def test_a_link_for_one_product_leaves_the_other_showcases_closed(self):
        page = self.named_page("Maria")
        self.give_links(page, {"gnosis-code": "https://example.com/pay/gnosis-code"})
        for address in SHOWCASES:
            if address == "/app/unlock/gnosis-code/":
                continue
            with self.subTest(address):
                page.goto(address)
                expect(page.get_by_role("heading", level=1)).to_be_visible()
                self.assert_nothing_sells(page)

    def test_circle_showcase_speaks_of_guide_daily_audio_and_teaching_not_of_a_room_or_a_wall(self):
        page = self.named_page("Maria")
        for links in ({}, {"manifestation-club": "https://example.com/pay/circle"}):
            with self.subTest(links=links):
                self.give_links(page, links)
                page.goto("/app/unlock/manifestation-club/")
                text = seen(page)
                for kept in (
                    "The Circle is a fellowship of prayer. Each member begins the day with the same seven minutes,"
                    " praying for the others.",
                    "Welcome to the Circle",
                    "The guide to how the Circle works, with its rhythms, the Circle Prayer and a plan for your"
                    " first seven days.",
                    "The Daily Circle Alignment",
                    "A 7-minute guided audio for each morning",
                    "Circle Teaching #1: The Faithful Manifestation Method",
                    "You prefer a calm circle to noisy groups and busy feeds.",
                ):
                    self.assertIn(kept, text)
                promised = re.search(r"\b(room|wall|question|moderated|private messages)\b", page.content(), re.I)
                self.assertIsNone(promised)

    def test_family_blessing_shows_only_the_seeds_that_have_a_link(self):
        page = self.named_page("Maria")
        self.give_links(
            page,
            {
                "family-27": "https://example.com/seed/27",
                "family-47": "",
                "family-77": "https://example.com/seed/77?again=1",
            },
        )
        page.goto("/app/family/")

        seeds = page.locator("a:visible").filter(has_text="seed")  # à vista, com ou sem endereço
        expect(seeds).to_have_text(["Plant a $27 seed", "Plant a $77 seed"])
        expect(seeds.nth(0)).to_have_attribute("href", "https://example.com/seed/27")
        expect(seeds.nth(1)).to_have_attribute("href", "https://example.com/seed/77?again=1")
        for sentence in (
            "Choose your seed below. They are the same seeds you saw the first time, and you choose the amount.",
            "Type the names, open each prayer, and print it if you like.",
            "One single payment. You choose the seed.",
            "This is a separate seed, and it is completely optional.",
            "Your purchase is protected by a money-back guarantee; the guarantee period is shown at checkout.",
        ):
            expect(page.get_by_text(sentence)).to_be_visible()
        expect(page.get_by_text("Nothing changes in what you already have.")).to_be_visible()
        # a Library não abre nada sozinha depois da compra; sem esse passo, "How it works" tem dois
        self.assertNotRegex(page.content(), r"(?i)payment is approved|opens (here|The Family Blessing)")
        expect(page.locator("ol.steps > li:visible")).to_have_count(2)

        self.give_links(page, {f"family-{seed}": f"https://example.com/seed/{seed}" for seed in (27, 47, 77, 100)})
        page.goto("/app/family/")
        expect(seeds).to_have_text(["Plant a $27 seed", "Plant a $47 seed", "Plant a $77 seed", "Plant a $100 seed"])

    def test_only_a_whole_https_link_opens_the_purchase_block(self):
        page = self.named_page("Maria")
        refused = (
            "http://example.com/pay",
            "//example.com/pay",
            "example.com/pay",
            "/app/",
            "javascript:alert(1)",
            "data:text/html,pay",
            "https://",
            "   ",
            None,
            7,
        )
        for link in refused:
            with self.subTest(link=link):
                self.give_links(page, {"abundance-rituals": link, "family-47": link})
                for address in ("/app/unlock/abundance-rituals/", "/app/family/"):
                    page.goto(address)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()
                    self.assert_nothing_sells(page)

    def test_purchase_block_is_hidden_before_any_script_of_the_page_runs(self):
        page = self.named_page("Maria")
        page.route(
            re.compile(r"\.js(\?.*)?$"),
            lambda route: route.continue_() if "/app/assets/library.js" in route.request.url else route.abort(),
        )
        for address in SHOWCASES:
            with self.subTest(address):
                page.goto(address)
                expect(page.get_by_role("heading", level=1)).to_be_visible()
                self.assert_nothing_sells(page)

    def test_list_of_checkout_links_starts_with_one_empty_entry_per_buy_button(self):
        """A lista que o dono edita. Muda no dia em que ele informar um link."""
        page = self.named_page("Maria")
        page.goto("/app/family/")
        self.assertEqual(page.evaluate("() => Library.checkout"), dict.fromkeys(LIST_NAMES, ""))

    def test_no_showcase_mentions_the_old_checkout_even_with_every_link_given(self):
        page = self.named_page("Maria")
        self.give_links(page, {name: f"https://example.com/pay/{name}" for name in LIST_NAMES})
        for address in SHOWCASES:
            with self.subTest(address):
                page.goto(address)
                expect(page.get_by_text("You will finish on our secure payment page")).to_be_visible()
                source = page.content().lower()
                for gone in ("hotmart", "your email", "already filled in"):
                    self.assertNotIn(gone, source)
