"""A ferramenta de limpeza: página capturada entra, página limpa sai.

A entrada abaixo é inventada, no formato que o servidor antigo entregava; o
primeiro nome da conta (NAME) também.
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from support import ROOT, SUPPORT_EMAIL

TOOL = ROOT / "tools" / "library-import" / "clean_page.py"
NAME = "Rosa"

CAPTURED = (
    '<!DOCTYPE html><html data-dpl-id="dpl_x" lang="en" class="inter_3856e6d4-module__cDQ_IW__variable'
    ' playfair_display_2ddb84bf-module__41xC1G__variable antialiased"><head><meta charSet="utf-8"/>'
    '<link rel="stylesheet" href="/_next/static/chunks/abc.css?dpl=dpl_x" data-precedence="next"/>'
    '<link rel="preload" as="script" fetchPriority="low" href="/_next/static/chunks/a.js?dpl=dpl_x"/>'
    '<script src="/_next/static/chunks/b.js?dpl=dpl_x" async=""></script>'
    '<title>My Journal</title><meta name="description" content="Old."/></head>'
    '<body class="min-h-dvh"><div hidden=""><!--$--><!--/$--></div>'
    '<main class="mx-auto max-w-2xl px-5 py-6"><a href="/">Back</a>'
    '<h1 class="font-serif">Welcome<!-- -->, Rosa<!-- -->.</h1>'
    "<p>Rosary words stay. Rosa&#x27;s Script.</p>"
    '<img src="/icon-192.png" alt=""/><img src="/art/cover-time-to-flourish.webp" alt="Time To Flourish"/>'
    '<a href="/p/time-to-flourish/script">Pray</a><a href="/journal?day=2#top">Journal</a>'
    '<a href="/api/file/time-to-flourish/faith-abundance-blueprint.pdf?dl=1">Save it</a>'
    '<a href="https://pay.hotmart.com/X1?off=a&amp;email=buyer%40example.com&amp;sck=app" class="btn-gold">Buy it</a>'
    '<footer><p>Signed in as <span class="break-all">buyer@example.com</span></p>'
    '<p>Need help? Write to<!-- --> <a class="underline" href="mailto:' + SUPPORT_EMAIL + '">' + SUPPORT_EMAIL + "</a></p>"
    "</footer></main><!--$--><!--/$-->"
    '<script src="/_next/static/chunks/c.js?dpl=dpl_x" id="_R_" async=""></script>'
    '<script>self.__next_f.push([1,"Rosa buyer@example.com /api/journey"])</script></body></html>'
)


class ImportTool(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "journal.html"
            source.write_text(CAPTURED, encoding="utf-8")
            done = subprocess.run(
                [sys.executable, str(TOOL), str(source), "--name", NAME], capture_output=True, text=True, check=True
            )
            cls.without_name = subprocess.run([sys.executable, str(TOOL), str(source)], capture_output=True, text=True)
        cls.page = done.stdout
        cls.head = cls.page.split("</head>")[0]
        cls.notes = done.stderr

    def test_nothing_from_the_old_server_is_left(self):
        for gone in ("/_next/", "<!--", "/api/", "hotmart", "dpl_x", "__next_f"):
            self.assertNotIn(gone, self.page)
        self.assertEqual(re.findall(r"<script[^>]*>", self.page), ['<script src="/app/assets/library.js">'])

    def test_new_head(self):
        self.assertIn("<title>My Journal</title>", self.head)
        self.assertIn('<meta name="viewport" content="width=device-width, initial-scale=1">', self.head)
        self.assertIn('<meta name="theme-color" content="#0b1026">', self.head)
        self.assertIn('<meta name="robots" content="noindex, nofollow">', self.head)
        self.assertIn('<link rel="stylesheet" href="/app/assets/library.css">', self.head)
        self.assertIn('<script src="/app/assets/library.js"></script>', self.head)

    def test_font_classes_survive(self):
        self.assertIn(
            '<html lang="en" class="inter_3856e6d4-module__cDQ_IW__variable'
            ' playfair_display_2ddb84bf-module__41xC1G__variable antialiased">',
            self.page,
        )
        self.assertIn('<body class="min-h-dvh">', self.page)

    def test_internal_links_move_under_app(self):
        self.assertIn('<a href="/app/">Back</a>', self.page)
        self.assertIn('href="/app/p/time-to-flourish/script/"', self.page)
        self.assertIn('href="/app/journal/?day=2#top"', self.page)
        self.assertIn('src="/app/assets/icons/icon-192.png"', self.page)
        self.assertIn('src="/app/assets/art/cover-time-to-flourish.webp"', self.page)
        self.assertIn('href="/app/assets/faith-abundance-blueprint.pdf"', self.page)

    def test_name_becomes_the_marker(self):
        self.assertIn("Welcome, <span data-name></span>.", self.page)
        self.assertIn("<span data-name></span>&#x27;s Script.", self.page)
        self.assertIn("Rosary words stay.", self.page)
        self.assertIsNone(re.search(r"\bRosa\b", self.page))

    def test_the_name_of_the_captured_account_must_be_given(self):
        self.assertNotEqual(self.without_name.returncode, 0)
        self.assertEqual(self.without_name.stdout, "")
        self.assertIn("--name", self.without_name.stderr)

    def test_checkout_link_is_removed_and_its_button_stays(self):
        self.assertIn('<a data-checkout class="btn-gold">Buy it</a>', self.page)

    def test_account_email_never_comes_out(self):
        self.assertNotIn("example.com", self.page)
        self.assertNotIn("example.com", self.notes)
        self.assertIn('<a class="underline" data-support></a>', self.page)


if __name__ == "__main__":
    unittest.main()
