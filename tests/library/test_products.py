"""Todos os produtos liberados para todos (dono, 04/12/2026): capas, páginas, itens, Family Blessing e áudios.

A conferência dos versículos com a King James roda só com KJV_TEXT (ver test_promises.py):

    KJV_TEXT=/caminho/10-0.txt python3 tests/library/run.py --only products
"""
import os
import re
import shutil
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

from playwright.sync_api import expect

from support import APP, BrowserCase, held, release

# produto -> título na capa e na página
PRODUCTS = {
    "time-to-flourish": "Time To Flourish",
    "family-blessing": "The Family Blessing",
    "key-to-prosperity": "The Key to Prosperity",
    "manifestation-club": "World's Largest Manifestation Club",
    "miracle-moment": "The Miracle Moment",
    "gnosis-code": "The Gnosis Code",
    "abundance-rituals": "The Abundance Rituals",
}

# itens de cada produto escrito em 04/12/2026, na ordem da página do produto
ITEMS = {
    "key-to-prosperity": ["guide", "practice"],
    "manifestation-club": ["welcome", "alignment", "teaching-1", "alignment-printable"],
    "miracle-moment": ["activation", "program", "peace-invocation", "secret-advantage", "creator-conversation",
                       "money-miracle"],
    "gnosis-code": ["quick-start", "wholeness-healing", "guide", "genesis-journal"],
    "abundance-rituals": ["book"],
}

# a página impressa da Daily Circle Alignment cabe numa folha; o resto é guia de verdade
SHORT = {("manifestation-club", "alignment-printable"): 150, ("miracle-moment", "peace-invocation"): 80}
MIN_WORDS = 400

# áudio -> minutos que o Showcase prometeu
AUDIO = {
    "circle-alignment.mp3": 7,
    "miracle-moment-activation.mp3": 3,
    "peace-invocation.mp3": 1,
    "gnosis-wholeness-healing.mp3": 20,
}

# endereço antigo do Showcase -> página do produto
OLD_ADDRESSES = {f"/app/unlock/{slug}/": f"/app/p/{slug}/" for slug in ITEMS}
OLD_ADDRESSES["/app/family/"] = "/app/p/family-blessing/"

# os 66 livros na ordem do arquivo do Project Gutenberg, com o nome usado nas citações
BOOKS = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
    "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalm", "Proverbs",
    "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel",
    "Amos", "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi",
    "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
    "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus", "Philemon",
    "Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation",
]
REFERENCE = re.compile(r"((?:[123] )?[A-Z][a-z]+(?: of [A-Z][a-z]+)?|Psalms) (\d+):(\d+)(?:[-–](\d+))?")


class Article(HTMLParser):
    """Texto do <article class="script-doc">, citações (referência, texto) e chaves de escrita e de marcação."""

    def __init__(self):
        super().__init__()
        self.depth, self.words, self.quotes, self.notes, self.tracks, self.audio = 0, [], [], [], [], []
        self.in_quote, self.in_ref, self.quote = False, False, ["", ""]

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article":
            self.depth += 1
        if tag == "blockquote" and "verso" in (attrs.get("class") or ""):
            self.in_quote, self.quote = True, ["", ""]
        if self.in_quote and tag == "strong":
            self.in_ref = True
        if tag == "textarea" and "data-note" in attrs:
            self.notes.append(attrs["data-note"])
        if tag == "input" and "data-track" in attrs:
            self.tracks.append((attrs["data-track"], attrs.get("value")))
        if tag == "audio":
            self.audio.append(attrs.get("src"))

    def handle_endtag(self, tag):
        if tag == "article":
            self.depth -= 1
        if tag == "strong":
            self.in_ref = False
        if tag == "blockquote" and self.in_quote:
            self.in_quote = False
            self.quotes.append(tuple(part.strip() for part in self.quote))

    def handle_data(self, data):
        if self.depth:
            self.words += data.split()
        if self.in_quote:
            self.quote[0 if self.in_ref else 1] += data


def item_file(slug, item):
    return APP / "p" / slug / item / "index.html"


def read_article(file):
    article = Article()
    article.feed(file.read_text(encoding="utf-8"))
    return article


def plain(text):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", text.lower().replace("’", "'").replace("'", "")).split())


def king_james(path):
    """{(livro, capítulo, versículo): texto} da Bíblia inteira, a partir do arquivo do Project Gutenberg."""
    titles, chunks, book, blank = [], {}, None, 2
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line:
            blank += 1
            continue
        if line.startswith("*** END"):
            break
        if blank >= 2 and not re.match(r"\d+:\d+ ", line):
            # título: os 66 livros, menos as linhas de abertura e as das duas partes da Bíblia
            book = None
            if not line.startswith("***") and "Testament" not in line:
                book = BOOKS[len(titles)]
                titles.append(line)
                chunks[book] = []
        elif book:
            chunks[book].append(line)
        blank = 0
    assert len(titles) == 66, f"{len(titles)} livros achados no arquivo"
    verses = {}
    for book, text in chunks.items():
        parts = re.split(r"(?:^|\s)(\d+):(\d+)\s", " ".join(text))
        for chapter, verse, words in zip(parts[1::3], parts[2::3], parts[3::3]):
            verses[(book, int(chapter), int(verse))] = " ".join(words.split())
    return verses


class Content(unittest.TestCase):
    """Sem navegador: cada item tem conteúdo de verdade, chaves únicas e citações da King James."""

    def articles(self):
        for slug, items in ITEMS.items():
            for item in items:
                yield slug, item, read_article(item_file(slug, item))

    def test_every_item_is_written(self):
        for slug, item, article in self.articles():
            with self.subTest(f"{slug}/{item}"):
                self.assertNotIn("<!-- CONTENT -->", item_file(slug, item).read_text(encoding="utf-8"))
                self.assertGreaterEqual(len(article.words), SHORT.get((slug, item), MIN_WORDS))

    def test_each_written_line_and_each_tracker_day_has_its_own_key(self):
        notes, tracks = [], []
        for _, _, article in self.articles():
            notes += article.notes
            tracks += article.tracks
        self.assertGreater(len(notes), 20)
        self.assertEqual(sorted(n for n in set(notes) if notes.count(n) > 1), [])
        self.assertEqual(sorted({t for t in tracks if tracks.count(t) > 1}), [])
        self.assertTrue(all(value for _, value in tracks), "dia sem valor num tracker")

    def test_each_promised_audio_is_on_its_page_and_lasts_what_was_promised(self):
        on_pages = {Path(src).name for _, _, article in self.articles() for src in article.audio}
        self.assertEqual(on_pages, set(AUDIO))
        if not shutil.which("ffprobe"):
            self.skipTest("sem ffprobe: a duração dos áudios não foi medida")
        for name, minutes in AUDIO.items():
            with self.subTest(name):
                seconds = float(subprocess.run(
                    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                     str(APP / "assets" / "audio" / name)],
                    capture_output=True, text=True, check=True).stdout)
                self.assertAlmostEqual(seconds / 60, minutes, delta=max(0.35, minutes * 0.15))

    def test_every_quote_matches_the_king_james_text_word_for_word(self):
        source = os.environ.get("KJV_TEXT")
        if not source:
            self.skipTest("sem KJV_TEXT: a conferência com o texto integral não rodou")
        verses = king_james(source)
        files = [item_file(slug, item) for slug, items in ITEMS.items() for item in items]
        files.append(APP / "p" / "family-blessing" / "index.html")
        checked = 0
        for file in files:
            for reference, text in read_article(file).quotes:
                with self.subTest(f"{file.parent.relative_to(APP)}: {reference}"):
                    found = REFERENCE.fullmatch(reference.replace("Psalms", "Psalm"))
                    self.assertIsNotNone(found, "referência fora do formato Livro capítulo:versículo")
                    book, chapter, first, last = found.groups()
                    wanted = [(book, int(chapter), v) for v in range(int(first), int(last or first) + 1)]
                    self.assertTrue(all(v in verses for v in wanted), "não existe na King James")
                    whole = plain(" ".join(verses[v] for v in wanted))
                    self.assertIn(plain(text.strip('"“” ')), whole)
                    checked += 1
        self.assertGreater(checked, 40)


class Products(BrowserCase):
    def test_library_shows_every_product_open_and_nothing_locked(self):
        page = self.named_page("Maria")
        page.goto("/app/")
        expect(page.get_by_text("Not in your library yet")).to_have_count(0)
        expect(page.locator(".lucide-lock")).to_have_count(0)
        shelf = page.locator("section").filter(has=page.get_by_role("heading", name="Your library"))
        expect(shelf.get_by_role("link")).to_have_count(len(PRODUCTS))
        for slug, title in PRODUCTS.items():
            with self.subTest(slug):
                page.goto("/app/")
                image = shelf.get_by_alt_text(title, exact=True)
                # capa com loading="lazy" fora da tela nunca decodifica no WebKit: rolar até ela primeiro
                image.scroll_into_view_if_needed()
                self.assertGreater(image.evaluate("img => img.decode().then(() => img.naturalWidth)"), 0)
                # o nome do link junta a capa e o "Open" do cartão
                shelf.get_by_role("link", name=re.compile("^" + re.escape(title))).click()
                expect(page).to_have_url(re.compile(re.escape(f"/app/p/{slug}/") + "$"))
                expect(page.get_by_role("heading", level=1)).to_have_text(title)

    def test_each_product_page_opens_every_item_and_leads_back(self):
        page = self.named_page("Maria")
        for slug, items in ITEMS.items():
            page.goto(f"/app/p/{slug}/")
            buttons = page.locator("main ul > li.card a.btn-gold")
            expect(buttons).to_have_count(len(items))
            for index, item in enumerate(items):
                with self.subTest(f"{slug}/{item}"):
                    page.goto(f"/app/p/{slug}/")
                    card = page.locator("main ul > li.card").nth(index)
                    title = card.locator("p.font-serif").inner_text()
                    card.locator("a.btn-gold").click()
                    expect(page).to_have_url(re.compile(re.escape(f"/app/p/{slug}/{item}/") + "$"))
                    expect(page.get_by_role("heading", level=1)).to_have_text(title)
                    expect(page.get_by_role("button", name="Print or save as PDF")).to_be_visible()
                    page.get_by_role("link", name=f"Back to {PRODUCTS[slug]}").click()
                    expect(page).to_have_url(re.compile(re.escape(f"/app/p/{slug}/") + "$"))

    def test_old_showcase_addresses_lead_to_the_product(self):
        page = self.named_page("Maria")
        for old, new in OLD_ADDRESSES.items():
            with self.subTest(old):
                page.goto(old)
                expect(page).to_have_url(re.compile(re.escape(new) + "$"))
                expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_family_blessing_writes_one_prayer_per_name_as_text_and_keeps_them(self):
        page = self.named_page("Maria")
        page.goto("/app/p/family-blessing/")
        page.get_by_label("First name of someone you love").fill("  Anna  ")
        page.get_by_label("A second name (optional)").fill("<b>Joe</b>")
        page.get_by_role("button", name="Write my prayers").click()

        prayers = page.locator("[data-prayers] [data-prayer]")
        expect(prayers).to_have_count(2)
        expect(prayers.nth(0).get_by_role("heading", level=2)).to_have_text("written for Anna")
        expect(prayers.nth(1).get_by_role("heading", level=2)).to_have_text("written for <b>Joe</b>")
        expect(prayers.nth(1).locator("b")).to_have_count(0)
        expect(prayers.nth(0)).to_contain_text("I, Maria, come before You today with a name on my lips: Anna.")
        expect(prayers.nth(0)).to_contain_text("The LORD bless thee, and keep thee")
        expect(page.get_by_role("button", name="Print this prayer")).to_have_count(2)

        page.reload()
        expect(prayers).to_have_count(2)
        page.get_by_role("button", name="Change the names").click()
        page.get_by_label("A second name (optional)").fill("")
        page.get_by_label("A third name (optional)").fill("Ruth")
        page.get_by_role("button", name="Write my prayers").click()
        expect(prayers).to_have_count(2)
        expect(prayers.nth(1).get_by_role("heading", level=2)).to_have_text("written for Ruth")

    def test_what_is_typed_or_marked_before_the_page_finishes_loading_is_kept(self):
        # rede lenta: o comprador escreve e marca antes de practice.js chegar, e já tinha uma linha salva
        page = self.named_page("Maria")
        page.evaluate("() => Library.set('notes', {'kp-practice-d1-a': 'old line'})")
        note = page.locator('textarea[data-note="kp-practice-d1-a"]')
        day = page.locator('input[data-track="kp-practice-21"][value="2"]')
        slow = held(page, "**/app/assets/practice.js")
        page.goto("/app/p/key-to-prosperity/practice/", wait_until="commit")
        note.fill("new line")
        day.check()
        release(page, slow)
        page.wait_for_function("() => (Library.get('notes', {})['kp-practice-d1-a'] === 'new line')")
        page.reload()
        expect(note).to_have_value("new line")
        expect(day).to_be_checked()

    def test_written_lines_and_marked_days_follow_the_conta_to_another_phone(self):
        page = self.named_page("Maria")
        page.goto("/app/p/key-to-prosperity/practice/")
        page.locator('textarea[data-note="kp-practice-d1-a"]').fill("My kitchen table, and my sister.")
        page.locator('input[data-track="kp-practice-21"][value="1"]').check()
        page.reload()
        expect(page.locator('textarea[data-note="kp-practice-d1-a"]')).to_have_value("My kitchen table, and my sister.")
        expect(page.locator('input[data-track="kp-practice-21"][value="1"]')).to_be_checked()
        # o que o comprador escreve nunca vai para a reserva da aba (window.name)
        self.assertNotIn("kitchen", page.evaluate("window.name"))
        conta = self.supabase.accounts
        self.until(page, lambda: "kp-practice-21" in conta.get("maria@example.com", {}).get("tracks", {}), "as marcas subiram")

        self.new_device()  # outro celular
        page = self.named_page("Maria")
        page.goto("/app/p/key-to-prosperity/practice/")
        expect(page.locator('textarea[data-note="kp-practice-d1-a"]')).to_have_value("My kitchen table, and my sister.")
        expect(page.locator('input[data-track="kp-practice-21"][value="1"]')).to_be_checked()
