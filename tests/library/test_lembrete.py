"""Lembrete da manhã: um evento diário no calendário do celular (ticket 10)."""
import re
from pathlib import Path

from playwright.sync_api import expect

from support import BrowserCase

HOURS = (
    ["4:00 AM", "5:00 AM", "6:00 AM", "7:00 AM", "8:00 AM", "9:00 AM", "10:00 AM", "11:00 AM", "12:00 PM"]
    + ["1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM", "5:00 PM", "6:00 PM", "7:00 PM", "8:00 PM", "9:00 PM", "10:00 PM"]
)
LIBRARY = "https://thesacredtest.com/app/"
ADD = "Add it to my calendar"  # o botão

# Como cada navegador se apresenta. O iPhone aberto pelo ícone da tela inicial, ou
# por dentro de outro aplicativo, não traz "Safari" no fim.
_IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
IPHONE_SAFARI = _IPHONE + "Version/18.5 Mobile/15E148 Safari/604.1"
IPHONE_HOME_SCREEN = _IPHONE + "Mobile/15E148"
IPHONE_CHROME = _IPHONE + "CriOS/138.0.7204.156 Mobile/15E148 Safari/604.1"
ANDROID_CHROME = (
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36"
)

# Anota em window.__asked qualquer pedido de notificação, de service worker ou de push.
NOTIFICATION_SPY = """(() => {
  window.__asked = [];
  const note = what => () => { window.__asked.push(what); return Promise.resolve('denied'); };
  if (!window.Notification) window.Notification = function () {};
  window.Notification.requestPermission = note('notification');
  if (navigator.serviceWorker) navigator.serviceWorker.register = note('service worker');
  if (window.PushManager) PushManager.prototype.subscribe = note('push');
})();"""

# --- Leitor de iCalendar (RFC 5545), só com o que este teste confere -------------------------

# nome *(";" parâmetro "=" valor *("," valor)) ":" valor  (seção 3.1)
_PARAM_VALUE = r'(?:"[^"]*"|[^";:,]*)'
_LINE = re.compile(
    r"(?P<name>[A-Za-z0-9-]+)"
    rf"(?P<params>(?:;[A-Za-z0-9-]+={_PARAM_VALUE}(?:,{_PARAM_VALUE})*)*)"
    r":(?P<value>.*)"
)


class Component:
    """Um BEGIN ... END do arquivo: propriedades e os componentes de dentro."""

    def __init__(self, name):
        self.name, self.properties, self.children = name, [], []

    def one(self, name):
        """(parâmetros, valor) da propriedade, que tem de aparecer uma vez só."""
        found = [(params, value) for prop, params, value in self.properties if prop == name]
        assert len(found) == 1, f"{self.name}: {name} aparece {len(found)} vez(es)"
        return found[0]

    def value(self, name):
        return self.one(name)[1]

    def text(self, name):
        return unescape(self.value(name))

    def parts(self, name):
        return [child for child in self.children if child.name == name]


def unescape(value):
    """Valor do tipo TEXT (seção 3.3.11): só \\\\ \\; \\, e \\n existem; ; e , soltos são erro."""
    out, i = [], 0
    while i < len(value):
        char = value[i]
        if char == "\\":
            assert i + 1 < len(value), "barra invertida solta no fim do texto"
            escaped = value[i + 1]
            assert escaped in "\\;,nN", f"escape que não existe: \\{escaped}"
            out.append("\n" if escaped in "nN" else escaped)
            i += 2
        else:
            assert char not in ";,", f"'{char}' sem escape num texto"
            out.append(char)
            i += 1
    return "".join(out)


def read_calendar(raw):
    """Lê os octetos de um arquivo iCalendar e devolve o VCALENDAR.

    Reprova o que a RFC não aceita: linha que não termina em CRLF, linha com mais
    de 75 octetos, dobra que corta uma letra ao meio e BEGIN sem o seu END.
    """
    assert raw.endswith(b"\r\n"), "a última linha termina em CRLF"
    lines = []
    for physical in raw[:-2].split(b"\r\n"):
        assert b"\r" not in physical and b"\n" not in physical, "quebra de linha que não é CRLF"
        assert len(physical) <= 75, f"linha de {len(physical)} octetos (o limite é 75)"
        physical.decode("utf-8")  # cada linha sozinha é UTF-8 inteiro: a dobra não cortou uma letra
        if physical[:1] in (b" ", b"\t"):
            assert lines, "continuação sem linha antes"
            lines[-1] += physical[1:]
        else:
            lines.append(physical)

    root, open_parts = None, []
    for line in lines:
        match = _LINE.fullmatch(line.decode("utf-8"))
        assert match, f"linha fora do formato: {line[:40]!r}"
        name, value = match["name"].upper(), match["value"]
        params = dict(param.split("=", 1) for param in match["params"].split(";")[1:])
        if name == "BEGIN":
            part = Component(value.upper())
            if open_parts:
                open_parts[-1].children.append(part)
            else:
                assert root is None, "mais de um componente de fora"
                root = part
            open_parts.append(part)
        elif name == "END":
            assert open_parts and open_parts[-1].name == value.upper(), f"END:{value} sem o seu BEGIN"
            open_parts.pop()
        else:
            assert open_parts, f"{name} fora de um componente"
            open_parts[-1].properties.append((name, params, value))
    assert root is not None and not open_parts, "BEGIN sem END"
    return root


# --- Testes ---------------------------------------------------------------------------------


class Lembrete(BrowserCase):
    def add_to_calendar(self, page):
        """Toca no botão e devolve os octetos do arquivo que o aparelho recebeu."""
        with page.expect_download() as download:
            page.get_by_role("link", name=ADD).click()
        self.assertEqual(download.value.suggested_filename, "morning-prayer.ics")
        return Path(download.value.path()).read_bytes()

    def event_from(self, page):
        calendar = read_calendar(self.add_to_calendar(page))
        self.assertEqual(calendar.name, "VCALENDAR")
        (event,) = calendar.parts("VEVENT")
        return event

    def test_opened_directly_it_offers_the_times_from_4_am_to_10_pm(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")

        expect(page.get_by_role("heading", level=1)).to_have_text("My Morning Reminder")
        time = page.get_by_label("At what time?")
        self.assertEqual(time.locator("option").all_inner_texts(), HOURS)
        expect(time.locator("option:checked")).to_have_text("7:00 AM")
        expect(page.get_by_role("link", name=ADD)).to_be_visible()

    def test_button_hands_over_an_event_every_day_at_the_chosen_time_with_the_library_link(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")
        page.get_by_label("At what time?").select_option(label="6:00 AM")

        event = self.event_from(page)

        params, start = event.one("DTSTART")
        self.assertEqual(start, "20261129T060000")  # 6 da manhã de hoje, sem Z: hora local do aparelho
        self.assertEqual(params, {})  # e sem fuso amarrado
        self.assertEqual(event.value("RRULE"), "FREQ=DAILY")  # todo dia, sem data para acabar
        self.assertEqual(event.value("URL"), LIBRARY)
        self.assertIn(LIBRARY, event.text("DESCRIPTION"))

    def test_the_file_is_a_valid_icalendar_with_an_alarm_at_the_time_of_the_event(self):
        # Nome inventado para forçar o escape (; , \) e uma dobra de linha no meio de letras de 3 octetos.
        name = 'Zé; Al, "B" \\' + "日本語" * 9
        page = self.named_page(name, now="2026-11-29 09:00")
        page.goto("/app/reminder/")

        raw = self.add_to_calendar(page)
        calendar = read_calendar(raw)  # o leitor reprova CRLF errado, linha longa e letra cortada

        self.assertIn(b"\r\n ", raw, "o arquivo do teste tem de ter linha dobrada")
        self.assertEqual(calendar.name, "VCALENDAR")
        self.assertEqual(calendar.value("VERSION"), "2.0")
        self.assertTrue(calendar.value("PRODID"))
        (event,) = calendar.parts("VEVENT")
        self.assertTrue(event.value("UID"))
        self.assertEqual(event.value("DTSTAMP"), "20261129T140000Z")  # 9h em Nova York, em UTC
        self.assertEqual(event.value("DTSTART"), "20261129T070000")
        self.assertRegex(event.value("DTEND"), r"^20261129T07[0-5]\d00$")
        self.assertGreater(event.value("DTEND"), event.value("DTSTART"))
        self.assertIn(name, event.text("SUMMARY"))
        (alarm,) = event.parts("VALARM")
        self.assertEqual(alarm.value("ACTION"), "DISPLAY")
        self.assertTrue(alarm.text("DESCRIPTION"))
        self.assertRegex(alarm.value("TRIGGER"), r"^-?PT0[SM]$")  # toca na hora do evento

    def test_a_name_cut_in_the_middle_of_an_emoji_still_gets_a_valid_file(self):
        # A Library guarda 40 unidades do nome: aqui a 40ª é só metade do emoji.
        page = self.named_page("A" * 39 + "😀", now="2026-11-29 09:00")
        page.goto("/app/reminder/")

        self.assertIn("A" * 39 + ", your candle", self.event_from(page).text("SUMMARY"))

    def test_each_file_is_a_new_event(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")
        first = self.event_from(page).value("UID")

        page.goto("/app/reminder/")
        self.assertNotEqual(self.event_from(page).value("UID"), first)

    def test_chosen_time_is_there_on_the_next_visit(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")
        expect(page.get_by_text("Your reminder: every day")).to_be_hidden()

        page.get_by_label("At what time?").select_option(label="9:00 PM")
        self.add_to_calendar(page)
        expect(page.get_by_text("Your reminder: every day at 9:00 PM.")).to_be_visible()
        page.close()

        page = self.new_page()
        page.goto("/app/reminder/")
        expect(page.get_by_label("At what time?").locator("option:checked")).to_have_text("9:00 PM")
        expect(page.get_by_text("Your reminder: every day at 9:00 PM.")).to_be_visible()
        self.assertEqual(self.event_from(page).value("DTSTART"), "20261129T210000")

    def test_a_new_time_only_counts_after_it_goes_to_the_calendar(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")
        self.add_to_calendar(page)  # 7:00 AM, a hora que já vem marcada
        page.get_by_label("At what time?").select_option(label="8:00 AM")  # olhou outra hora e saiu
        page.close()

        page = self.new_page()
        page.goto("/app/reminder/")
        expect(page.get_by_label("At what time?").locator("option:checked")).to_have_text("7:00 AM")
        expect(page.get_by_text("Your reminder: every day at 7:00 AM.")).to_be_visible()

    def test_another_page_can_read_the_reminder_time(self):
        """O que a Journey usa: carrega /app/assets/reminder.js e lê Library.reminder."""
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/")
        page.add_script_tag(url="/app/assets/reminder.js")
        self.assertIsNone(page.evaluate("() => Library.reminder.hour()"))
        self.assertEqual(page.evaluate("() => Library.reminder.label()"), "")
        self.assertEqual(
            page.evaluate("() => Array.from({ length: 19 }, (_, i) => Library.reminder.label(i + 4))"), HOURS
        )

        page.goto("/app/reminder/")
        page.get_by_label("At what time?").select_option(label="12:00 PM")
        self.add_to_calendar(page)

        page.goto("/app/")
        page.add_script_tag(url="/app/assets/reminder.js")
        self.assertEqual(page.evaluate("() => Library.reminder.hour()"), 12)
        self.assertEqual(page.evaluate("() => Library.reminder.label()"), "12:00 PM")

    def test_page_never_asks_to_send_notifications(self):
        self.context.add_init_script(NOTIFICATION_SPY)
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")
        page.get_by_label("At what time?").select_option(label="5:00 AM")
        self.add_to_calendar(page)

        self.assertEqual(page.evaluate("() => window.__asked"), [])
        for gone in ("Turn on my reminder on this phone", "Send me a test now", "allow notifications"):
            expect(page.get_by_text(gone)).to_have_count(0)

    def test_page_says_what_the_reminder_is_and_how_to_stop_it(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")

        expect(page.get_by_text("This phone will receive")).to_have_count(0)
        expect(page.get_by_text("goes into your phone's calendar and rings every day at that time")).to_be_visible()
        expect(page.get_by_text("To stop it, delete the event from your calendar.")).to_be_visible()

    def test_steps_to_set_it_by_hand_follow_the_chosen_time(self):
        page = self.named_page("Maria", now="2026-11-29 09:00")
        page.goto("/app/reminder/")
        page.get_by_label("At what time?").select_option(label="5:00 AM")
        by_hand = page.locator("details")
        expect(by_hand.get_by_text("Open the Calendar app")).to_be_hidden()

        page.get_by_text("My calendar did not open").click()

        expect(by_hand.get_by_text("Open the Calendar app")).to_be_visible()
        expect(by_hand).to_contain_text("set the time to 5:00 AM")
        expect(by_hand).to_contain_text("Every Day")
        expect(by_hand).to_contain_text("At time of event")
        expect(by_hand).to_contain_text("thesacredtest.com/app")

    def pretend_phone(self, user_agent, home_screen=False):
        """Aparelho novo que se apresenta com este navegador (e, no iPhone, aberto pelo ícone da tela inicial)."""
        self.new_device()
        self.context.add_init_script(
            "Object.defineProperty(Navigator.prototype, 'userAgent', { get: () => %r });"
            "Object.defineProperty(Navigator.prototype, 'standalone', { get: () => %s });"
            % (user_agent, "true" if home_screen else "false")
        )
        page = self.named_page("Maria")
        page.goto("/app/reminder/")
        return page

    def test_what_happens_next_is_told_for_the_phone_in_hand(self):
        iphone, android = "Your calendar opens with the reminder ready.", "Your phone saves a small file"

        page = self.pretend_phone(IPHONE_SAFARI)
        expect(page.get_by_text(iphone)).to_be_visible()
        expect(page.get_by_text(android)).to_be_hidden()

        page = self.pretend_phone(ANDROID_CHROME)
        expect(page.get_by_text(android)).to_be_visible()
        expect(page.get_by_text(iphone)).to_be_hidden()

    def test_by_hand_steps_come_open_where_an_iphone_usually_does_not_open_the_file(self):
        cases = (
            ("Safari do iPhone", IPHONE_SAFARI, False, False),
            ("ícone da tela inicial do iPhone", IPHONE_HOME_SCREEN, True, True),
            ("ícone da tela inicial, apresentando-se como o Safari", IPHONE_SAFARI, True, True),
            ("navegador de dentro de outro aplicativo", IPHONE_HOME_SCREEN, False, True),
            ("Chrome do iPhone", IPHONE_CHROME, False, True),
            ("Chrome do Android", ANDROID_CHROME, False, False),
        )
        for label, user_agent, home_screen, comes_open in cases:
            with self.subTest(label):
                page = self.pretend_phone(user_agent, home_screen)
                steps = page.locator("details").get_by_text("Open the Calendar app")
                if comes_open:
                    expect(steps).to_be_visible()
                else:
                    expect(steps).to_be_hidden()
                expect(page.get_by_role("link", name=ADD)).to_be_visible()
