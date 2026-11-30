"""Promises: uma por Morning, reveladas no Amen e guardadas no álbum de 40 (ticket 5).

A conferência das 40 com a Bíblia King James precisa do texto integral dela, que
não fica no repositório. Baixe para uma pasta de fora o arquivo `10-0.txt` do
eBook 10 do Project Gutenberg (texto puro, UTF-8), que fica na pasta `1/10/` de
qualquer espelho, por exemplo https://mirrors.xmission.com/gutenberg/1/10/10-0.txt,
e rode:

    KJV_TEXT=/caminho/10-0.txt python3 tests/library/run.py --only promises

O arquivo conferido em 30/11/2026 tem 4.436.268 bytes e este SHA-256:
0f1a83cbcdc1d3fae6bcc3daaa496d4fa723fcce9526e84e20df12ae33fda986.
Sem KJV_TEXT esse teste é pulado e fica valendo o selo CONFERRED, que só fecha com
a lista exatamente como foi conferida.
"""
import hashlib
import os
import re
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import expect

from support import BrowserCase

SCRIPT = "/app/p/time-to-flourish/script/"
ALBUM = "/app/promises/"

# As duas primeiras Promises e a última, escritas aqui como o comprador as lê.
FIRST = ("Matthew 11:28", "“Come unto me, all ye that labour and are heavy laden, and I will give you rest.”")
SECOND = (
    "Lamentations 3:22–23",
    "“It is of the LORD’s mercies that we are not consumed, because his compassions fail not. "
    "They are new every morning: great is thy faithfulness.”",
)
LAST = (
    "2 Corinthians 1:20",
    "“For all the promises of God in him are yea, and in him Amen, unto the glory of God by us.”",
)

# Selo da lista conferida palavra por palavra com a King James do Project Gutenberg
# em 30/11/2026: SHA-256 das 40 linhas "referência<TAB>texto". Se a lista mudar, rode
# a conferência com KJV_TEXT (ver o alto deste arquivo) e só então troque o selo.
CONFERRED = "90bb427ca9d675a620f93e472a69e636a06e32ff7d259b261a006ceddde3beda"

# Como o Script cita: "Psalm 118:24", "Numbers 6:24–26".
REFERENCE = re.compile(r"((?:[123] )?[A-Z][a-z]+) (\d+):(\d+)(?:–(\d+))?")

# Promises que trazem só uma parte do versículo: uma frase inteira dele, do jeito que está lá.
PART_OF_THE_VERSE = {"James 4:8", "2 Corinthians 12:9", "John 10:10", "Hebrews 13:5", "Isaiah 43:1"}

# O título de cada livro usado no álbum, como o Project Gutenberg o escreve.
GUTENBERG_TITLES = {
    "Deuteronomy": "The Fifth Book of Moses: Called Deuteronomy",
    "Joshua": "The Book of Joshua",
    "Psalm": "The Book of Psalms",
    "Proverbs": "The Proverbs",
    "Isaiah": "The Book of the Prophet Isaiah",
    "Jeremiah": "The Book of the Prophet Jeremiah",
    "Lamentations": "The Lamentations of Jeremiah",
    "Zephaniah": "Zephaniah",
    "Matthew": "The Gospel According to Saint Matthew",
    "Luke": "The Gospel According to Saint Luke",
    "John": "The Gospel According to Saint John",
    "Romans": "The Epistle of Paul the Apostle to the Romans",
    "2 Corinthians": "The Second Epistle of Paul the Apostle to the Corinthians",
    "Galatians": "The Epistle of Paul the Apostle to the Galatians",
    "Philippians": "The Epistle of Paul the Apostle to the Philippians",
    "2 Timothy": "The Second Epistle of Paul the Apostle to Timothy",
    "Hebrews": "The Epistle of Paul the Apostle to the Hebrews",
    "James": "The General Epistle of James",
    "1 Peter": "The First Epistle General of Peter",
    "1 John": "The First Epistle General of John",
}


def king_james(path):
    """Os versículos dos livros de GUTENBERG_TITLES: {(livro, capítulo, versículo): texto}.

    O arquivo vem de fora: é só lido, como texto. Nele um livro começa na linha
    com o título, depois de duas linhas em branco, e vai até o título seguinte;
    cada versículo começa por "capítulo:versículo".
    """
    books = {title: book for book, title in GUTENBERG_TITLES.items()}
    lines, book, blank = {}, None, 2
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line:
            blank += 1
            continue
        if line.startswith("*** END"):
            break
        if blank >= 2 and not re.match(r"\d+:\d+ ", line):
            book = books.get(line)
            if book in lines:
                raise AssertionError(f"título repetido no arquivo: {line}")
            if book:
                lines[book] = []
        elif book:
            lines[book].append(line)
        blank = 0
    verses = {}
    for book, text in lines.items():
        parts = re.split(r"(?:^|\s)(\d+):(\d+)\s", " ".join(text))
        for chapter, verse, words in zip(parts[1::3], parts[2::3], parts[3::3]):
            key = (book, int(chapter), int(verse))
            if key in verses:
                raise AssertionError(f"versículo repetido no arquivo: {key}")
            verses[key] = " ".join(words.split())
    return verses


class Promises(BrowserCase):
    def pray(self, page):
        """Reza o Script de hoje e devolve a celebração aberta."""
        page.goto(SCRIPT)
        page.get_by_role("button", name="Amen. I prayed today.").click()
        celebration = page.get_by_role("dialog")
        expect(celebration).to_be_visible()
        return celebration

    def album_of_forty(self):
        """As 40 Promises, na ordem em que são reveladas: [{number, ref, text}]."""
        page = self.named_page("Maria")
        page.goto(ALBUM)
        return page.evaluate(
            "() => Array.from({ length: Library.promises.total }, (_, i) => Library.promises.of(i + 1))"
        )

    def test_first_morning_reveals_the_first_promise_and_keeps_it_in_the_album(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(ALBUM)
        expect(page.get_by_role("heading", level=1)).to_have_text("My Album of Promises")
        expect(page.get_by_text("0 of 40 promises")).to_be_visible()
        expect(page.get_by_text("Your first promise is waiting. Pray your Script and tap Amen.")).to_be_visible()
        expect(page.get_by_text(FIRST[0])).to_be_hidden()

        celebration = self.pray(page)
        closed = celebration.get_by_role("button", name="Tap to open today's promise")
        expect(closed).to_have_attribute("aria-expanded", "false")
        expect(celebration.get_by_text(FIRST[0])).to_be_hidden()

        closed.click()
        promise = celebration.get_by_role("button", expanded=True)
        expect(promise.get_by_text("Today's promise")).to_be_visible()
        expect(promise.get_by_text(FIRST[1])).to_be_visible()
        expect(promise.get_by_text(FIRST[0], exact=True)).to_be_visible()
        expect(promise.get_by_text("Kept in your album of promises.")).to_be_visible()

        page.goto(ALBUM)
        expect(page.get_by_text("1 of 40 promises")).to_be_visible()
        expect(page.get_by_text(FIRST[1])).to_be_visible()
        expect(page.get_by_text(FIRST[0], exact=True)).to_be_visible()
        expect(page.get_by_text("Your first promise is waiting.")).to_be_hidden()

    def test_the_promise_shows_at_once_when_the_buyer_opens_it(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        celebration = self.pray(page)
        closed = celebration.get_by_role("button", name="Tap to open today's promise")
        opacity = "el => Number(getComputedStyle(el).opacity)"
        expect(closed).to_be_visible()
        page.wait_for_function("card => getComputedStyle(card).opacity === '1'", arg=closed.element_handle())

        closed.click()
        promise = celebration.get_by_role("button", expanded=True)
        # o toque não esconde o que já estava à vista
        self.assertEqual(promise.evaluate(opacity), 1)
        page.wait_for_timeout(700)  # o tempo de a Promise abrir
        self.assertEqual(promise.evaluate(opacity), 1)
        self.assertEqual(promise.get_by_text(FIRST[1]).evaluate("el => Number(getComputedStyle(el.parentElement).opacity)"), 1)

    def test_second_morning_reveals_the_second_promise_and_the_rest_stay_locked(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        self.pray(page)

        self.set_clock("2026-11-30 07:30")
        page.goto(ALBUM)
        expect(page.get_by_text("Pray your Script today to reveal the next one.")).to_be_visible()
        expect(page.get_by_text(SECOND[0])).to_be_hidden()

        celebration = self.pray(page)
        celebration.get_by_role("button", name="Tap to open today's promise").click()
        expect(celebration.get_by_text(SECOND[1])).to_be_visible()
        expect(celebration.get_by_text(SECOND[0], exact=True)).to_be_visible()
        expect(celebration.get_by_text(FIRST[0])).to_be_hidden()

        page.goto(ALBUM)
        expect(page.get_by_text("2 of 40 promises")).to_be_visible()
        expect(page.get_by_text("Pray tomorrow morning to reveal the next one.")).to_be_visible()
        for reference, text in (FIRST, SECOND):
            expect(page.get_by_text(text)).to_be_visible()
            expect(page.get_by_text(reference, exact=True)).to_be_visible()

        # as 40 casas do álbum: as duas reveladas sem cadeado, as outras 38 trancadas
        places = page.locator("ol > li")
        expect(places).to_have_count(40)
        expect(places).to_have_text([re.compile(rf"^\s*{number}\s*$") for number in range(1, 41)])
        locked = page.locator("ol > li:has(svg:visible)")
        expect(locked).to_have_count(38)
        expect(locked.first).to_have_text("3")

    def test_closing_and_reopening_keeps_the_album(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        self.pray(page)
        self.set_clock("2026-11-30 07:30")
        self.pray(page)
        page.close()

        page = self.new_page(now="2026-12-03 19:00")
        page.goto(ALBUM)
        expect(page.get_by_text("2 of 40 promises")).to_be_visible()
        for reference, text in (FIRST, SECOND):
            expect(page.get_by_text(text)).to_be_visible()
            expect(page.get_by_text(reference, exact=True)).to_be_visible()
        expect(page.locator("ol > li:has(svg:visible)")).to_have_count(38)

    def test_after_the_fortieth_promise_amen_reveals_nothing_new_and_nothing_breaks(self):
        page = self.named_page("Maria")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        first_day = date(2026, 10, 1)
        for morning in range(1, 41):
            self.set_clock(f"{first_day + timedelta(days=morning - 1)} 07:00")
            celebration = self.pray(page)
            card = celebration.get_by_role("button", name="Tap to open today's promise")
            expect(card).to_be_visible()

        card.click()  # a 40ª Morning revela a última Promise do álbum
        expect(celebration.get_by_text(LAST[1])).to_be_visible()
        expect(celebration.get_by_text(LAST[0], exact=True)).to_be_visible()

        def album_is_complete():
            page.goto(ALBUM)
            expect(page.get_by_text("40 of 40 promises")).to_be_visible()
            expect(page.get_by_text("Your album is complete.")).to_be_visible()
            expect(page.get_by_text(re.compile(r"^Promise \d+$"))).to_have_text(
                [f"Promise {number}" for number in range(40, 0, -1)]
            )
            expect(page.get_by_text(LAST[1])).to_be_visible()
            expect(page.get_by_text(FIRST[1])).to_be_visible()
            expect(page.locator("ol > li")).to_have_count(40)
            expect(page.locator("ol > li:has(svg:visible)")).to_have_count(0)

        album_is_complete()

        self.set_clock(f"{first_day + timedelta(days=40)} 07:00")
        celebration = self.pray(page)  # a 41ª Morning conta, mas não há Promise nova
        expect(celebration.get_by_text("Morning 41", exact=True)).to_be_visible()
        expect(celebration.get_by_text("Tap to open today's promise")).to_be_hidden()
        expect(celebration.get_by_text("Today's promise")).to_be_hidden()
        expect(celebration.get_by_text("Kept in your album of promises.")).to_be_hidden()
        celebration.get_by_role("link", name="Back to my library").click()
        expect(page).to_have_url(re.compile(r"/app/$"))

        album_is_complete()
        self.assertEqual(errors, [])

    def test_album_left_open_catches_up_when_the_buyer_comes_back_to_it(self):
        album = self.named_page("Maria", now="2026-11-29 07:30")
        album.goto(ALBUM)
        script = self.new_page()  # o Script aberto em outra aba do mesmo aparelho
        self.pray(script)

        back_to_the_album = "() => document.dispatchEvent(new Event('visibilitychange'))"
        album.evaluate(back_to_the_album)
        expect(album.get_by_text("1 of 40 promises")).to_be_visible()
        expect(album.get_by_text(FIRST[1])).to_be_visible()
        expect(album.get_by_text("Pray tomorrow morning to reveal the next one.")).to_be_visible()

        # a Library instalada no celular fica aberta de um dia para o outro
        self.set_clock("2026-11-30 07:30")
        album.evaluate(back_to_the_album)
        expect(album.get_by_text("Pray your Script today to reveal the next one.")).to_be_visible()

    def test_promises_interface_the_journey_relies_on(self):
        page = self.named_page("Maria", now="2026-11-29 07:30")
        page.goto(ALBUM)
        count = "() => [Library.promises.revealed(), Library.promises.total]"
        self.assertEqual(page.evaluate(count), [0, 40])

        page.evaluate("() => Library.mornings.pray()")
        self.assertEqual(page.evaluate(count), [1, 40])
        self.set_clock("2026-11-30 07:30")
        page.evaluate("() => Library.mornings.pray()")
        self.assertEqual(page.evaluate(count), [2, 40])

        self.assertEqual(
            page.evaluate("() => Library.promises.of(2)"),
            {"number": 2, "ref": SECOND[0], "text": SECOND[1].strip("“”")},
        )
        self.assertEqual(page.evaluate("() => [Library.promises.of(0), Library.promises.of(41)]"), [None, None])

    def test_album_is_forty_promises_cited_the_way_the_script_cites(self):
        promises = self.album_of_forty()
        self.assertEqual([promise["number"] for promise in promises], list(range(1, 41)))
        self.assertEqual(len({promise["ref"] for promise in promises}), 40, "referência repetida")
        for promise in promises:
            self.assertTrue(REFERENCE.fullmatch(promise["ref"]), promise["ref"])
            # uma frase inteira, que cabe numa carta do álbum
            self.assertRegex(promise["text"], r"^[A-Z].*[.?!]$", promise["ref"])
            self.assertLessEqual(len(promise["text"]), 210, promise["ref"])

        sealed = "\n".join(f"{promise['ref']}\t{promise['text']}" for promise in promises)
        self.assertEqual(
            hashlib.sha256(sealed.encode()).hexdigest(),
            CONFERRED,
            "a lista das Promises mudou: confira de novo com a King James (KJV_TEXT) antes de trocar o selo",
        )

    def test_promises_match_the_king_james_text_word_for_word(self):
        source = os.environ.get("KJV_TEXT")
        if not source:
            self.skipTest("sem KJV_TEXT: a conferência com o texto integral não rodou (vale o selo CONFERRED)")
        verses = king_james(source)

        partial = set()
        for promise in self.album_of_forty():
            book, chapter, first, last = REFERENCE.fullmatch(promise["ref"]).groups()
            self.assertIn(book, GUTENBERG_TITLES, f"{promise['ref']}: ponha o título deste livro em GUTENBERG_TITLES")
            wanted = [(book, int(chapter), verse) for verse in range(int(first), int(last or first) + 1)]
            for verse in wanted:
                self.assertTrue(verse in verses, f"{promise['ref']}: não existe na King James")
            whole = " ".join(verses[verse] for verse in wanted)
            if promise["text"] != whole:
                partial.add(promise["ref"])
                # um trecho seguido do versículo, sem cortar palavra
                self.assertRegex(whole, r"(^|\s)" + re.escape(promise["text"]) + r"(\s|$)", promise["ref"])
        self.assertEqual(partial, PART_OF_THE_VERSE)
