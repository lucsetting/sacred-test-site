"""Varredura parada: o que está em app/ pode ir para o ar, e o funil não aponta para lá.

Não usa navegador. As mensagens de falha dizem o arquivo, nunca o e-mail achado.
"""
import hashlib
import json
import re
import unittest
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

from support import APP, OLD_SUPPORT, ROOT, SUPPORT_EMAIL

OLD_LIBRARY = ("hotmart", "myblessingslibrary", "/_next/", "/api/")
EMAIL = re.compile(r"[A-Za-z0-9._+-]+(?:@|%40|&#64;|&#x40;)[A-Za-z0-9.-]+\.[A-Za-z]{2,}", re.I)
# SHA-256, em minúsculas, do primeiro nome da conta usada na captura da Library
# antiga. A palavra não fica escrita no repositório, que é público.
CAPTURED_NAME = "a2a78ada26ac2cbf1e86e768f348ef4c4d23697d6d44d652b81dba6c03cfed5a"
SITE = "https://thesacredtest.com"
# thank-you: a página de obrigado leva o comprador para a Library de propósito (dono, 30/11/2026); só se chega nela
# depois de comprar e ela fica fora do Google (test_thank_you_page_stays_out_of_google).
OUTSIDE_THE_FUNNEL = {"app", "tests", "tools", "docs", ".git", "thank-you"}
LINK_IN_CODE = re.compile(r"""["'`](?:https?://(?:www\.)?thesacredtest\.com)?/app(?:[/?#][^"'`\s]*)?["'`]""")


def text_files(folder):
    """(arquivo, texto) de cada arquivo de texto da pasta; fonte, imagem e PDF ficam de fora."""
    for file in sorted(folder.rglob("*")):
        if not file.is_file() or "__pycache__" in file.parts:
            continue
        try:
            yield file, file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue


def name_of(file):
    return file.relative_to(ROOT).as_posix()


class Addresses(HTMLParser):
    """Junta os endereços (href, src, action, poster) e as marcas <meta name="robots"> de uma página."""

    def __init__(self):
        super().__init__()
        self.addresses, self.robots = [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.addresses += [attrs[a] for a in ("href", "src", "action", "poster") if attrs.get(a)]
        if tag == "meta" and (attrs.get("name") or "").lower() == "robots":
            self.robots.append((attrs.get("content") or "").lower())
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "refresh":
            self.addresses.append((attrs.get("content") or "").partition("=")[2].strip())


def read_page(text):
    page = Addresses()
    page.feed(text)
    return page


def is_external(address):
    return bool(re.match(r"(?:[a-z][a-z0-9+.-]*:|//|#)", address, re.I))


def resolves(address, base_file):
    """O endereço interno aponta para um arquivo que existe? Pasta vale pelo seu index.html."""
    path = urlsplit(address).path
    target = ROOT / path.lstrip("/") if path.startswith("/") else base_file.parent / path
    return (target / "index.html").is_file() if path.endswith("/") else target.is_file()


class Scan(unittest.TestCase):
    def test_nothing_of_the_old_library_or_its_server(self):
        found = [
            f"{name_of(file)}: {word}"
            for file, text in text_files(APP)
            for word in OLD_LIBRARY
            if word in text.lower()
        ]
        self.assertEqual(found, [])

    def test_no_email_but_support(self):
        found = []
        # Testes e ferramenta podem inventar endereços de exemplo, e a ferramenta de importação conhece o
        # suporte da Library antiga, que ela tira das páginas capturadas. A Library só mostra o SUPPORT_EMAIL.
        made_up = (SUPPORT_EMAIL, OLD_SUPPORT, "example.com")
        for folder, allowed in ((APP, (SUPPORT_EMAIL,)), (ROOT / "tools", made_up), (ROOT / "tests", made_up)):
            for file, text in text_files(folder):
                foreign = [e for e in EMAIL.findall(text) if not e.lower().endswith(allowed)]
                if foreign:
                    found.append(f"{name_of(file)}: {len(foreign)} e-mail(s) que não são o do suporte")
        self.assertEqual(found, [])

    def test_no_name_left_from_the_captured_account(self):
        found = []
        for file, text in text_files(APP):
            words = {word.lower() for word in re.findall(r"[^\W\d_]+", text)}
            if any(hashlib.sha256(word.encode()).hexdigest() == CAPTURED_NAME for word in words):
                found.append(name_of(file))
        self.assertEqual(found, [])

    def test_every_internal_address_resolves(self):
        broken = []
        for file, text in text_files(APP):
            if file.suffix == ".html":
                addresses = read_page(text).addresses
                must_be_absolute = True
            elif file.suffix == ".css":
                addresses = [a.strip("\"' ") for a in re.findall(r"url\(([^)]*)\)", text)]
                addresses = [a for a in addresses if not a.startswith("data:")]
                must_be_absolute = False
            elif file.suffix in (".webmanifest", ".json"):
                addresses = re.findall(r'"(/[^"]*)"', json.dumps(json.loads(text)))
                must_be_absolute = True
            else:
                continue
            for address in addresses:
                if is_external(address):
                    continue
                if must_be_absolute and not address.startswith("/app/"):
                    broken.append(f"{name_of(file)}: {address} (link interno começa por /app/)")
                elif not resolves(address, file):
                    broken.append(f"{name_of(file)}: {address} (não existe)")
        self.assertEqual(broken, [])

    def test_every_page_asks_not_to_be_indexed(self):
        pages = sorted(APP.rglob("*.html"))
        self.assertTrue(pages, "nenhuma página em app/")
        unmarked = []
        for file in pages:
            robots = read_page(file.read_text(encoding="utf-8")).robots
            if not any("noindex" in content and "nofollow" in content for content in robots):
                unmarked.append(name_of(file))
        self.assertEqual(unmarked, [])

    def test_no_page_outside_the_library_points_to_it(self):
        pointing = []
        for file in sorted(ROOT.rglob("*")):
            parts = file.relative_to(ROOT).parts
            if parts[0] in OUTSIDE_THE_FUNNEL or file.suffix not in (".html", ".htm", ".js") or not file.is_file():
                continue
            text = file.read_text(encoding="utf-8", errors="replace")
            hits = LINK_IN_CODE.findall(text)
            if file.suffix != ".js":
                here = f"{SITE}/{name_of(file)}"
                for address in read_page(text).addresses:
                    target = urlsplit(urljoin(here, address))
                    if target.netloc.removeprefix("www.") == "thesacredtest.com" and (target.path + "/").startswith("/app/"):
                        hits.append(address)
            if hits:
                pointing.append(f"{name_of(file)}: {sorted(set(hits))}")
        self.assertEqual(pointing, [])


    def test_thank_you_page_stays_out_of_google(self):
        text = (ROOT / "thank-you" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex, nofollow">', text)
        linking = [f.relative_to(ROOT).as_posix() for f in ROOT.rglob("*.html")
                   if f.parts[len(ROOT.parts)] not in OUTSIDE_THE_FUNNEL and "/thank-you" in f.read_text(encoding="utf-8", errors="replace")]
        self.assertEqual(linking, [], "nenhuma página do funil aponta para a página de obrigado")


if __name__ == "__main__":
    unittest.main()
