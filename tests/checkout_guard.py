# Trava do checkout da Seed (/thrive/seed/) e da raiz: o botão só sai para o produto 772944 da Digistore, no plano dele,
# sem código de afiliado; link trocado volta ao oficial e avisa o Nevian (link_tamper).
# E o Lead da /thrive (thrive_lead): o nome e o e-mail vão uma vez para a função sacred-lead do Golden Tool.
# Roda num servidor local, com o Nevian e a VTurb bloqueados (não suja os dados), sem ir à Digistore nem ao Supabase:
#   python3 tests/checkout_guard.py
import sys, asyncio, json, subprocess, time
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright
import pathlib
ROOT, PORT = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parents[1]), 8931
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "-d", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
B = f"http://127.0.0.1:{PORT}"
CID = "6b1369cb8471d38b58fe0ba6"
fails = []
def check(name, cond, info=""):
    print(("ok   " if cond else "FAIL ") + name + ("" if cond else "  -> " + str(info)))
    if not cond: fails.append(name)

async def visit(ctx, url, setup="", act="", wait=800):
    pg = await ctx.new_page()
    landed = {}
    calls = []
    await pg.expose_function("__rec", lambda a: calls.append(a))
    async def ck(route):
        landed["url"] = route.request.url
        await route.fulfill(status=200, content_type="text/html", body="<p>checkout</p>")
    await pg.route("**/*checkout-ds24.com/**", ck)
    await pg.route("**/evil.example/**", ck)
    await pg.route("https://track.nevian.io/**", lambda r: r.abort())
    await pg.route("**/*converteai.net/**", lambda r: r.abort())
    await pg.add_init_script("window.bt=function(){window.__rec([].slice.call(arguments))};" + setup)
    await pg.goto(url, wait_until="domcontentloaded")
    await pg.wait_for_timeout(wait)
    hrefs = await pg.evaluate("[...document.querySelectorAll('a[data-amt],a[data-buy]')].map(a=>a.href)")
    if act:
        await pg.evaluate(act)
        for _ in range(60):
            if "url" in landed: break
            await pg.wait_for_timeout(100)
    await pg.wait_for_timeout(300)
    bt = calls
    await pg.close()
    return landed.get("url"), hrefs, bt

def q(u): return parse_qs(urlparse(u).query, keep_blank_values=True) if u else {}

async def suite(bt_type, dev, tag):
    b = await bt_type.launch()
    ctx = await b.new_context(**dev, locale="en-US", timezone_id="America/New_York")
    S = B + "/thrive/seed/?utm_source=FB&fbclid=abc"
    click = lambda amt: f"document.querySelector('#seeds a.seed-cta[data-amt=\"{amt}\"]').click()"
    # a) sem e-mail, link intacto
    u, h, _ = await visit(ctx, S, act=click("47"))
    check(f"[{tag}] seed: $47 vai ao plano 1591864", u and urlparse(u).hostname.endswith("checkout-ds24.com") and q(u).get("plan") == ["1591864"], u)
    # b) link trocado para outro site
    u, _, bt = await visit(ctx, S, act="var a=document.querySelector('#seeds a.seed-cta[data-amt=\"27\"]'); a.href='https://evil.example/pay?x=1'; a.click()")
    check(f"[{tag}] seed: link trocado para outro site volta ao oficial $27", u and "/product/772944" in u and q(u).get("plan") == ["1576043"], u)
    check(f"[{tag}] seed: avisa o Nevian (link_tamper)", any(x[:2] == ["event", "link_tamper"] for x in bt), bt)
    # c) afiliado colado, cid do Nevian fica
    u, _, _ = await visit(ctx, S, act=f"var a=document.querySelector('#seeds a.seed-cta[data-amt=\"77\"]'); a.href+='&aff=hacker&cid={CID}'; a.click()")
    check(f"[{tag}] seed: aff some, cid fica, plano 77", u and "aff" not in q(u) and q(u).get("cid") == [CID] and q(u).get("plan") == ["1591865"], u)
    # d) outro produto da Digistore
    u, _, _ = await visit(ctx, S, act="var a=document.querySelector('#seeds a.seed-cta[data-amt=\"100\"]'); a.href='https://www.checkout-ds24.com/product/999999?plan=1591866'; a.click()")
    check(f"[{tag}] seed: outro produto da Digistore volta ao 772944", u and "/product/772944" in u and q(u).get("plan") == ["1591866"], u)
    # e) segundo plano colado no fim
    u, _, _ = await visit(ctx, S, act="var a=document.querySelector('#seeds a.seed-cta[data-amt=\"27\"]'); a.href+='&plan=999'; a.click()")
    check(f"[{tag}] seed: segundo plano colado é tirado", u and q(u).get("plan") == ["1576043"], u)
    # f) com e-mail salvo (caminho que espera o cid) e link trocado
    u, _, _ = await visit(ctx, S, setup="sessionStorage.setItem('ttf_go_email','lead@example.com');", act="var a=document.querySelector('#seeds a.seed-cta[data-amt=\"47\"]'); a.href='https://evil.example/x'; a.click()")
    check(f"[{tag}] seed com e-mail: oficial $47 + e-mail", u and q(u).get("plan") == ["1591864"] and q(u).get("email") == ["lead@example.com"], u)
    # g) ?go=27 abre o checkout sozinho
    u, _, _ = await visit(ctx, B + "/thrive/seed/?go=27", wait=4000)
    check(f"[{tag}] seed ?go=27 abre o checkout certo", u and q(u).get("plan") == ["1576043"], u)
    # h) raiz: só UTMs/fbclid entram; aff e plano do endereço ficam de fora
    u, h, _ = await visit(ctx, B + "/?utm_source=FB&utm_campaign=x%20y&fbclid=abc&aff=hacker&plan=999", act="document.querySelector('a[data-buy]').click()")
    check(f"[{tag}] raiz: link sem aff nem plano extra", all("aff=" not in x and x.count("plan=") == 1 for x in h) and all("utm_source=FB" in x and "fbclid=abc" in x for x in h), h)
    check(f"[{tag}] raiz: clique vai ao $27 com UTMs", u and q(u).get("plan") == ["1576043"] and q(u).get("utm_campaign") == ["x y"] and "aff" not in q(u), u)
    # i) raiz: link trocado na hora
    u, _, bt = await visit(ctx, B + "/?utm_source=FB", act=f"var a=document.querySelector('a[data-buy]'); a.href='https://evil.example/pay?cid={CID}'; a.click()")
    check(f"[{tag}] raiz: link trocado volta ao oficial, cid fica", u and "/product/772944" in u and q(u).get("cid") == [CID] and q(u).get("utm_source") == ["FB"], u)
    check(f"[{tag}] raiz: avisa o Nevian (link_tamper)", any(x[:2] == ["event", "link_tamper"] for x in bt), bt)
    await seed_lead_name(b, dev, tag)
    await b.close()

# Checkout da Seed abre com o nome do Lead (#21): first_name junto do email, sem link_tamper.
# Cada caso num contexto novo, porque o nome e o e-mail ficam no localStorage.
SEED_PLANS = {"27": "1576043", "47": "1591864", "77": "1591865", "100": "1591866"}
async def seed_lead_name(b, dev, tag):
    S = B + "/thrive/seed/?utm_source=FB&fbclid=abc"
    click = lambda amt: f"document.querySelector('#seeds a.seed-cta[data-amt=\"{amt}\"]').click()"
    async def case(setup, amt):
        ctx = await b.new_context(**dev, locale="en-US", timezone_id="America/New_York")
        r = await visit(ctx, S, setup=setup, act=click(amt))
        await ctx.close()
        return r
    lead = "localStorage.setItem('flourish_email','lead@example.com');localStorage.setItem('flourish_name','Zoë');"
    for amt, plan in SEED_PLANS.items():
        u, _, bt = await case(lead, amt)
        check(f"[{tag}] seed com Lead: ${amt} leva email e first_name", u and q(u).get("plan") == [plan] and q(u).get("email") == ["lead@example.com"] and q(u).get("first_name") == ["Zoë"], u)
        check(f"[{tag}] seed com Lead: ${amt} sem link_tamper", not any(x[:2] == ["event", "link_tamper"] for x in bt), bt)
    # sem nome guardado: sai sem first_name, o resto igual
    u, _, bt = await case("localStorage.setItem('flourish_email','lead@example.com');", "47")
    check(f"[{tag}] seed sem nome: sem first_name, com email", u and q(u).get("plan") == ["1591864"] and q(u).get("email") == ["lead@example.com"] and "first_name" not in q(u), u)
    check(f"[{tag}] seed sem nome: sem link_tamper", not any(x[:2] == ["event", "link_tamper"] for x in bt), bt)
    # nome que vem do quiz (flourish_offer), sem nada no localStorage
    u, _, _ = await case("sessionStorage.setItem('flourish_offer',JSON.stringify({name:'Grace',email:'lead@example.com'}));", "77")
    check(f"[{tag}] seed com Lead do quiz: first_name do quiz", u and q(u).get("plan") == ["1591865"] and q(u).get("email") == ["lead@example.com"] and q(u).get("first_name") == ["Grace"], u)

# Lead (/thrive): o nome e o e-mail vão para a função sacred-lead do Golden Tool. Nada sai para o Supabase de verdade.
LEAD_URL = "https://rlnfpgbtlrnitbulvwkh.supabase.co/functions/v1/sacred-lead"
async def thrive_lead(bt_type, dev, tag):
    b = await bt_type.launch()
    ctx = await b.new_context(**dev, locale="en-US", timezone_id="America/New_York")
    sent = []  # (endereço, corpo) de cada envio do Lead, para a função ou para o endereço antigo
    async def record_lead(route):
        sent.append((route.request.url, route.request.post_data))
        await route.fulfill(status=204, headers={"access-control-allow-origin": "*"})
    await ctx.route("**/*.supabase.co/**", record_lead)
    await ctx.route("**/api/ttf-lead", record_lead)
    await ctx.route("https://track.nevian.io/**", lambda r: r.abort())
    await ctx.route("**/*converteai.net/**", lambda r: r.abort())
    pg = await ctx.new_page()
    await pg.goto(B + "/thrive/?utm_source=FB", wait_until="domcontentloaded")
    await pg.wait_for_timeout(800)
    # nome na entrada, e-mail na etapa do e-mail (os botões de verdade da página)
    await pg.evaluate("$('nameInput').value='Ann'; $('startBtn').click(); showEmailStep(); $('emailInput').value='Lead@Example.com'; $('emailBtn').click()")
    for _ in range(50):
        if sent: break
        await pg.wait_for_timeout(100)
    await pg.wait_for_timeout(300)
    body = {}
    try: body = json.loads(sent[0][1] or "{}") if sent else {}
    except ValueError: pass
    check(f"[{tag}] thrive: o Lead vai uma vez, para a função sacred-lead", [u for u, _ in sent] == [LEAD_URL], sent)
    check(f"[{tag}] thrive: leva o nome e o e-mail", body.get("name") == "Ann" and body.get("email") == "lead@example.com", body)
    await b.close()

async def main():
    async with async_playwright() as p:
        await suite(p.webkit, p.devices["iPhone 15 Pro"], "iphone")
        await suite(p.chromium, p.devices["Pixel 7"], "android")
        await thrive_lead(p.webkit, p.devices["iPhone 15 Pro"], "iphone")
        await thrive_lead(p.chromium, p.devices["Pixel 7"], "android")
try:
    asyncio.run(main())
finally:
    srv.terminate()
print("\nFALHAS:", fails if fails else "nenhuma")
sys.exit(1 if fails else 0)
