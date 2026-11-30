"""Instalar a Library no celular (ticket 9)."""
import re
from urllib.parse import quote

from playwright.sync_api import expect

from support import SUPPORT_EMAIL, BrowserCase, base_url

STEPS = "/app/welcome/install/"
IPHONE_STEPS = [
    re.compile(r"^\s*1\s*Tap the Share button at the bottom of the screen"),
    re.compile(r"^\s*2\s*Slide the list up and tap Add to Home Screen"),
    re.compile(r"^\s*3\s*Tap Add, at the top right"),
    re.compile(r"^\s*4\s*Find the gold book on your home screen and tap it"),
]
ANDROID_STEPS = [
    re.compile(r"^\s*1\s*Tap the three dots at the top right of the screen"),
    re.compile(r"^\s*2\s*Tap Add to Home screen"),
    re.compile(r"^\s*3\s*Tap Install \(or Add\)"),
    re.compile(r"^\s*4\s*Find the gold book on your home screen and tap it"),
]


class Instalar(BrowserCase):
    def test_library_leads_to_the_steps_for_this_phone(self):
        mine, other = ("iPhone", "Android") if self.profile == "iphone-webkit" else ("Android", "iPhone")
        for shortcut in ("Install the app on your phone", "Install the app on my phone"):
            with self.subTest(shortcut):
                page = self.named_page("Maria")
                page.goto("/app/")
                page.get_by_role("link", name=re.compile(shortcut)).click()

                expect(page).to_have_url(re.compile(STEPS + "$"))
                expect(page.get_by_role("heading", level=1)).to_have_text("Put the library on your phone")
                expect(page.get_by_role("tab", name=mine)).to_have_attribute("aria-selected", "true")
                expect(page.get_by_role("tab", name=other)).to_have_attribute("aria-selected", "false")
                page.close()

    def test_buyer_picks_iphone_or_android_and_sees_that_phones_steps(self):
        page = self.named_page("Maria")
        page.goto(STEPS)
        steps = page.get_by_role("listitem").filter(visible=True)

        page.get_by_role("tab", name="Android").click()
        expect(page.get_by_role("tab", name="Android")).to_have_attribute("aria-selected", "true")
        expect(page.get_by_role("tab", name="iPhone")).to_have_attribute("aria-selected", "false")
        expect(steps).to_have_text(ANDROID_STEPS)
        expect(page.get_by_role("img", name="Chrome menu on Android with Add to Home screen highlighted")).to_be_visible()
        expect(page.get_by_role("img", name="iPhone share menu with Add to Home Screen highlighted")).to_be_hidden()

        page.get_by_role("tab", name="iPhone").click()
        expect(page.get_by_role("tab", name="iPhone")).to_have_attribute("aria-selected", "true")
        expect(steps).to_have_text(IPHONE_STEPS)
        expect(page.get_by_role("img", name="iPhone share menu with Add to Home Screen highlighted")).to_be_visible()
        expect(page.get_by_role("img", name="Chrome menu on Android with Add to Home screen highlighted")).to_be_hidden()

    def test_no_email_or_password_step_and_no_account_email(self):
        page = self.named_page("Maria")
        page.goto(STEPS)

        # tudo o que a página traz, inclusive a aba fechada e os avisos de outros aparelhos
        everything = page.locator("main").text_content().replace(SUPPORT_EMAIL, "")
        self.assertNotRegex(everything, re.compile(r"password|sign in|your email|@", re.I))
        for phone in ("iPhone", "Android"):
            page.get_by_role("tab", name=phone).click()
            last = page.get_by_role("listitem").filter(visible=True).last
            expect(last).to_contain_text("Find the gold book on your home screen and tap it")
            expect(last).to_contain_text("type your first name")

    def test_first_visit_passes_once_through_the_install_steps(self):
        for leave in ("Done, open my library", "Skip for now"):
            with self.subTest(leave):
                self.new_device()
                page = self.new_page(now="2026-11-29 09:00")
                page.goto("/app/?from=link")
                expect(page.get_by_text("Step 1 of 2")).to_be_visible()
                page.get_by_label("What is your first name?").fill("Maria")
                page.get_by_role("button", name="Open my library").click()

                expect(page.get_by_text("Step 2 of 2")).to_be_visible()
                expect(page.get_by_role("heading", level=1)).to_have_text("Put the library on your phone")
                page.get_by_role("link", name=leave).click()

                expect(page).to_have_url(re.compile(r"/app/\?from=link$"))
                expect(page.get_by_role("heading", level=1)).to_have_text("Welcome, Maria.")
                page.close()

                page = self.new_page()
                page.goto("/app/")
                expect(page).to_have_url(re.compile(r"/app/$"))
                expect(page.get_by_role("heading", level=1)).to_contain_text("Maria")

                page.goto("/app/welcome/")  # quem volta às boas-vindas e confirma o nome não instala de novo
                page.get_by_role("button", name="Open my library").click()
                expect(page).to_have_url(re.compile(r"/app/$"))

    def test_install_steps_only_send_the_buyer_into_the_library(self):
        page = self.named_page("Maria")
        outside = (
            "https://example.com/",
            "//example.com/app/",
            "/thrive/",
            "/app/../thrive/",
            "/app//example.com",
            "/app/\\example.com",
            "javascript:alert(1)",
            "/app/welcome/",
        )
        for target, lands in [(target, "/app/") for target in outside] + [("/app/?from=link#today", "/app/?from=link#today")]:
            with self.subTest(target):
                page.goto(STEPS + "?next=" + quote(target, safe=""))
                expect(page.get_by_role("link", name="Skip for now")).to_have_attribute("href", lands)
                page.get_by_role("link", name="Done, open my library").click()
                expect(page).to_have_url(base_url() + lands)
