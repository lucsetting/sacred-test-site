#!/usr/bin/env python3
"""Tira da página capturada as perguntas do pedido da Seed de volta.

    python3 tools/library-import/refund_flow.py <library-capture/pages/refund.html>

Escreve app/refund/flow.js (ou o arquivo de -o): as 11 seções e os 53 passos da
Library antiga, com a introdução, as decisões e os textos do fim. Só o objeto
das perguntas sai da captura; os dados da conta usada nela ficam para trás.

O que muda em relação à Library antiga está todo aqui embaixo:

- ATALHOS: para onde vai cada atalho que fica. Atalho para qualquer outro lugar
  (mural, conteúdo de um Locked product) sai.
- FRASES: cada frase reescrita, antes e depois. São as que mandavam o comprador
  a algo que a Library nova não tem (mural, login, o conteúdo de um Locked
  product, a contagem de dias) e as do fim, que agora é um e-mail.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent

ATALHOS = {
    "/p/time-to-flourish/script": "/app/p/time-to-flourish/script/",
    "/p/time-to-flourish": "/app/p/time-to-flourish/",
    "/welcome/install": "/app/welcome/install/",
}

# (antes, depois). Cada "antes" tem de aparecer uma única vez nas perguntas.
FRASES = [
    # Não há login na Library nova.
    (
        "such as a login that failed or a part nobody explained",
        "such as a page that would not open or a part nobody explained",
    ),
    (
        "We are sorry. Many people tell us the password is the hard part, and you can go around it: after you type"
        ' your email, tap "Email me a link", then tap the gold button in that email. We can also send you a fresh'
        " login link ourselves, if you ask a few screens from now.",
        "We are sorry. There is no password to remember: your library opens from the link you received. We can also"
        " send you that link again ourselves, if you ask a few screens from now.",
    ),
    ("Send me a fresh login link", "Send me the link to my library again"),
    # A página não conta mais os dias que faltam.
    (
        "You have the full 90 days from your purchase, and the days you have left are shown on this page.",
        "You have the full 90 days from your purchase.",
    ),
    (
        "The 90 days count from the day of your purchase, and the days you have left are shown on this page.",
        "The 90 days count from the day of your purchase.",
    ),
    # O mural saiu.
    (
        ' Chapter 6 has a prayer called "On Lonely Days". And on the Prayer Wall in this app, you can read the'
        " requests of others and pray for them at any hour.",
        ' Chapter 6 has a prayer called "On Lonely Days".',
    ),
    (
        "Thank you for praying for them. As a Circle member you can also place your own request there.",
        "Thank you for praying for them.",
    ),
    (
        "It is new. As a Circle member you can place your own prayer request, and other members tap"
        ' "I prayed for this". Our team watches over it, and it is quiet: no chat, no feed.',
        "That is all right. The Prayer Wall is not part of this library.",
    ),
    # O conteúdo dos Locked products não está na Library.
    (
        "You do. It is in your library under its own cover, with a guide and a 21-day practice inside.",
        "You do. It comes with a guide and a 21-day practice inside.",
    ),
    (
        "It is in your library under the Circle cover, with a play button on the page. Seven minutes, right after"
        " your Script.",
        "It comes with your Circle membership. Seven minutes, right after your Script.",
    ),
    ("Then there is more here than you have seen.", "Then there is more in it than you have seen."),
    # O fim agora é um e-mail que o comprador envia, e a plataforma de pagamento antiga saiu.
    ("Your request has been received", "Your request is ready to send"),
    (
        "{NAME}, we have received your request to have your seed returned. You do not need to do anything else.",
        "{NAME}, your request to have your seed returned is written below. Send it to us by email, and you do not"
        " need to do anything else.",
    ),
    (
        "Your seed is returned to the original payment method through Hotmart, the payment platform.",
        "Your seed is returned to the original payment method.",
    ),
    ("Help is on its way, {NAME}", "Your message is ready to send, {NAME}"),
    (
        "We have your answers. A person on our team will write to you by email within 2 business days.",
        "Your answers are written below. Send them to us by email, and a person on our team will write to you"
        " within 2 business days.",
    ),
]


def read_flow(raw):
    """O objeto das perguntas, como a página antiga o entregava ao código do navegador."""
    pushes = re.findall(r'<script>self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)</script>', raw, re.S)
    data = "".join(json.loads(push) for push in pushes)
    start = data.index('"flow":') + len('"flow":')
    return json.JSONDecoder().raw_decode(data, start)[0]


def lean(value):
    """Sem os campos vazios (null e "") que a página antiga carregava em todo passo."""
    if isinstance(value, dict):
        return {k: lean(v) for k, v in value.items() if v not in (None, "")}
    if isinstance(value, list):
        return [lean(v) for v in value]
    return value


def options(flow):
    for section in flow["sections"]:
        for step in section["steps"]:
            yield from step.get("options", [])


def adapt(flow):
    """Devolve (perguntas da Library nova, lista do que mudou)."""
    changes = []
    for option in options(flow):
        action = option.get("action")
        if not action:
            continue
        if action["href"] in ATALHOS:
            action["href"] = ATALHOS[action["href"]]
        else:
            changes.append(f"atalho retirado: {action['label']} -> {action['href']}")
            option["action"] = None
    text = json.dumps(lean(flow), ensure_ascii=False, indent=1)
    for before, after in FRASES:
        before, after = (json.dumps(s, ensure_ascii=False)[1:-1] for s in (before, after))
        if text.count(before) != 1:
            sys.exit(f"esperava achar uma vez, achei {text.count(before)}: {before}")
        text = text.replace(before, after)
        changes.append(f"frase reescrita: {before}\n              -> {after}")
    return text, changes


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", type=Path, help="a página refund.html da cópia bruta")
    parser.add_argument("-o", "--output", type=Path, default=REPO / "app" / "refund" / "flow.js")
    args = parser.parse_args()

    text, changes = adapt(read_flow(args.page.read_text(encoding="utf-8")))
    flow = json.loads(text)
    steps = sum(len(section["steps"]) for section in flow["sections"])
    header = (
        "/* Perguntas do pedido da Seed de volta, copiadas da Library antiga por\n"
        "   tools/library-import/refund_flow.py (lá está o que mudou em relação a ela). */\n"
    )
    args.output.write_text(f"{header}Library.refundFlow = {text};\n", encoding="utf-8")
    print("\n".join(changes), file=sys.stderr)
    print(f"{args.output}: {len(flow['sections'])} seções, {steps} passos", file=sys.stderr)


if __name__ == "__main__":
    main()
