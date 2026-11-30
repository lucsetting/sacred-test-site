#!/usr/bin/env python3
"""Limpa uma página capturada da Library antiga para ela viver em /app.

    python3 tools/library-import/clean_page.py <library-capture/pages/arquivo.html> --name <nome>
    python3 tools/library-import/clean_page.py <arquivo.html> --name <nome> -o app/journal/index.html

Sai a página limpa (na saída padrão, ou no arquivo de -o) e, na saída de erro,
a lista do que ficou para ajustar à mão. É um ponto de partida: grave a página
no repositório, abra no navegador e ajuste. O nome da conta capturada vem por
--name e não fica escrito aqui: o repositório é público. O que a ferramenta faz:

- tira todo <script>, os preloads, tudo de /_next/ e os comentários do React;
- escreve o <head> novo da Library (mesmo título, marca de não indexar, a folha
  de estilo e o script compartilhado);
- leva os links internos para /app/... (rota vira pasta, com barra no fim);
- troca o primeiro nome da conta usada na captura (--name, palavra inteira) por
  <span data-name></span>;
- tira o endereço dos links de compra antigos (a âncora fica, com data-checkout);
- troca o link do e-mail de suporte por <a data-support></a> e apaga qualquer
  outro e-mail;
- quebra o HTML em linhas, uma por bloco, para dar para editar e comparar.
"""
import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
SUPPORT_EMAIL = "support@mail.newsmethod1.online"
NAME_MARKER = "<span data-name></span>"
EMAIL_GONE = "[e-mail removido]"
ICONS = {"favicon.png", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png"}
BLUEPRINT_OLD = "/api/file/time-to-flourish/faith-abundance-blueprint.pdf"
BLUEPRINT_NEW = "/app/assets/faith-abundance-blueprint.pdf"
# Rotas que a Library nova não tem (NOTES.md da cópia bruta).
RETIRED = re.compile(r"^/app/(wall|room|login|welcome/password|p/[^/]+/c)/")
EMAIL = re.compile(r"[A-Za-z0-9._+-]+(?:@|%40|&#64;|&#x40;)[A-Za-z0-9.-]+\.[A-Za-z]{2,}", re.I)
BLOCKS = set(
    "html head body main header footer section article nav aside div ul ol li p h1 h2 h3 h4 h5 h6 form"
    " table thead tbody tr td th details summary blockquote hr figure figcaption fieldset".split()
)

HEAD = """<!DOCTYPE html>
<html lang="en" class="{html_class}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0b1026">
<title>{title}</title>
<link rel="icon" href="/app/assets/icons/favicon.png">
<link rel="apple-touch-icon" href="/app/assets/icons/apple-touch-icon.png">
<link rel="manifest" href="/app/manifest.webmanifest">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="My Blessings">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="preload" href="/app/assets/fonts/83afe278b6a6bb3c-s.p.2bn3s6zvc0dyp.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/app/assets/fonts/2a65768255d6b625-s.p.3u4lli0-axodc.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/app/assets/library.css">
<script src="/app/assets/library.js"></script>
</head>
"""


def new_address(old):
    """Endereço novo de um href/src antigo; None quando o atributo deve sair."""
    if "pay.hotmart.com" in old:
        return None
    if not old.startswith("/") or old.startswith("//"):
        return old  # âncora da própria página, mailto ou site de fora
    path, suffix = re.match(r"([^?#]*)(.*)", old).groups()
    if path == BLUEPRINT_OLD:
        return BLUEPRINT_NEW
    if path.startswith(("/_next/", "/api/")):
        return None
    if path.startswith("/art/"):
        return "/app/assets" + path
    if path[1:] in ICONS:
        return "/app/assets/icons" + path
    return "/app" + path.rstrip("/") + "/" + suffix


def exists_in_repo(address):
    target = REPO / re.match(r"[^?#]*", address).group(0).lstrip("/")
    return (target / "index.html").is_file() if address.endswith("/") or target.is_dir() else target.is_file()


def rewrite_tag(tag, notes):
    def swap(match):
        attribute, old = match.groups()
        new = new_address(old)
        if new is None:
            return " data-checkout" if "pay.hotmart.com" in old else ""
        if RETIRED.match(new):
            notes.add(f"link para rota retirada, apague à mão: {new}")
        elif new.startswith("/app/") and not exists_in_repo(new):
            notes.add(f"link para o que ainda não existe no repositório: {new}")
        return f' {attribute}="{new}"'

    return re.sub(r'\s(href|src|action|poster)="([^"]*)"', swap, tag)


def break_into_lines(tokens):
    """Uma linha por bloco, recuada. Espaço em volta de bloco não muda o desenho da página."""
    lines, line, line_depth, depth, stack = [], "", 0, 0, []

    def flush():
        nonlocal line
        if line.strip():
            lines.append("  " * line_depth + line.strip())
        line = ""

    for token in tokens:
        tag = re.match(r"<(/?)([a-zA-Z0-9]+)", token)
        if not tag or tag.group(2).lower() not in BLOCKS:
            if not line:
                line_depth = depth
            line += token
            continue
        if tag.group(1):  # fecha
            if stack.pop() if stack else True:
                depth = max(depth - 1, 0)
                if not line:
                    line_depth = depth
                line += token
                flush()
            else:
                line += token
            continue
        void = token.endswith("/>") or tag.group(2).lower() == "hr"
        own_line = not re.search(r'class="[^"]*\binline', token)  # bloco que corre no texto fica onde está
        if not void:
            stack.append(own_line)
        if not own_line:
            line += token
            continue
        flush()
        line_depth = depth
        line = token
        if void:
            flush()
        else:
            depth += 1
    flush()
    return "\n".join(lines) + "\n"


def clean_page(raw, account_name):
    """Devolve (página limpa, lista do que ficou para ajustar à mão)."""
    notes = set()
    name = re.compile(r"\b" + re.escape(account_name) + r"\b")
    title = re.search(r"<title>(.*?)</title>", raw, re.S)
    html_class = re.search(r'<html[^>]*\sclass="([^"]*)"', raw)
    body = re.search(r"<body.*?</body>", raw, re.S)
    body = body.group(0) if body else raw[raw.find("<body"):]

    body = re.sub(r"<script\b.*?</script>", "", body, flags=re.S)
    body = re.sub(r"<link\b[^>]*>", "", body)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = body.replace('<div hidden=""></div>', "")
    body = re.sub(
        r'<a\b([^>]*?)\shref="mailto:' + re.escape(SUPPORT_EMAIL) + r'"([^>]*)>' + re.escape(SUPPORT_EMAIL) + "</a>",
        r"<a\1 data-support\2></a>",
        body,
    )

    tokens = re.split(r"(<[^>]+>)", body)
    for i, token in enumerate(tokens):
        if token.startswith("<"):
            tokens[i] = rewrite_tag(token, notes)
        else:
            tokens[i] = name.sub(NAME_MARKER, token)
    body = break_into_lines(tokens)

    foreign = [m for m in EMAIL.findall(body) if m.lower() != SUPPORT_EMAIL]
    if foreign:
        body = EMAIL.sub(lambda m: m.group(0) if m.group(0).lower() == SUPPORT_EMAIL else EMAIL_GONE, body)
        notes.add(f'{len(foreign)} e-mail(s) que não são o do suporte viraram "{EMAIL_GONE}": apague o bloco à mão')
    if name.search(body):
        notes.add("o nome da conta sobrou dentro de um atributo: ajuste à mão")
    for leftover in ("/_next/", "/api/", "hotmart"):
        if leftover in body.lower():
            notes.add(f'sobrou "{leftover}" na página: apague à mão')

    head = HEAD.format(
        html_class=html_class.group(1) if html_class else "",
        title=title.group(1).strip() if title else "My Blessings Library",
    )
    return head + body + "</html>\n", sorted(notes)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", type=Path, help="arquivo de library-capture/pages/")
    parser.add_argument("--name", required=True, help="o primeiro nome da conta usada na captura, como a página o imprime")
    parser.add_argument("-o", "--output", type=Path, help="grava aqui em vez de imprimir")
    options = parser.parse_args()
    if not options.name.strip():
        parser.error("--name não pode vir vazio")

    page, notes = clean_page(options.page.read_text(encoding="utf-8"), options.name.strip())
    if options.output:
        options.output.parent.mkdir(parents=True, exist_ok=True)
        options.output.write_text(page, encoding="utf-8")
    else:
        sys.stdout.write(page)
    for note in notes:
        print("ajustar:", note, file=sys.stderr)


if __name__ == "__main__":
    main()
