"""Smoke-test the built site or a deployed URL using a fresh Chromium profile."""
import argparse
import functools
import http.server
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--url", help="Use this deployment instead of serving dist locally")
parser.add_argument("--screenshots", action="store_true", help="Refresh README previews")
args = parser.parse_args()


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if args.url:
    origin = args.url.rstrip("/")
else:
    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(root / "dist"))
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
    for width, height in [(1440, 900), (390, 844), (320, 740)]:
        page = browser.new_page(viewport={"width": width, "height": height},
                                reduced_motion="reduce" if width == 320 else "no-preference")
        page.set_default_timeout(12000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("response", lambda response: errors.append(response.url) if response.status >= 400 else None)

        def check_width():
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, page.url)

        page.goto(origin + "/")
        expect(page.locator("h1")).to_have_text("Garv Gupta")
        expect(page.locator(".role")).to_contain_text("Wipro Limited")
        expect(page.locator(".rail")).to_contain_text("Gurugram, Haryana")
        page.locator(".photo img").evaluate("img => img.decode()")
        page.evaluate("document.fonts.ready")
        check_width()
        if args.screenshots and width != 320:
            page.wait_for_timeout(1600)
            page.screenshot(path=str(root / "docs" / f"home-{width}.jpg"), quality=91)
        if width < 900:
            page.locator(".nav__toggle").click()
            expect(page.locator("#menu")).to_be_visible()
            page.keyboard.press("Escape")
            expect(page.locator("#menu")).to_be_hidden()
        page.locator(".actions a").first.click()
        expect(page.locator("#work")).to_be_in_viewport()
        expect(page.locator(".feat")).to_have_count(3)
        page.locator('.layers__list button[data-i="2"]').click()
        expect(page.locator(".layers__out")).to_contain_text("CI/CD")
        page.goto(origin + "/projects/")
        page.locator('[data-f="devops-and-cloud"]').click()
        count = int(page.locator('[data-f="devops-and-cloud"] span').inner_text())
        expect(page.locator("[data-grid] > li:visible")).to_have_count(count)
        check_width()
        page.locator('h3 a[href="/projects/sscprep-platform/"]').click()
        expect(page.locator("h1")).to_have_text("SSCPrep Platform")
        step = page.locator("[data-flow]").first.locator("button").nth(1)
        step.focus()
        page.keyboard.press("Enter")
        expect(step).to_have_attribute("aria-current", "step")
        check_width()
        page.goto(origin + "/contact/")
        page.locator(".cf [type=submit]").click()
        expect(page.locator(".err:visible")).to_have_count(4)
        page.locator("[data-theme-toggle]").click()
        page.reload()
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        check_width()
        assert not errors, errors
        print(f"{width}px passed on {origin}")
        page.close()
    browser.close()
