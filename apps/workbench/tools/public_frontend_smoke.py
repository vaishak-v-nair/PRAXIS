"""Inspect the built public entry points at desktop and mobile sizes."""

import functools
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS = ROOT / "output/playwright/public-site"
SITE = Path(os.environ.get("PRAXIS_PUBLIC_SITE_DIR", str(ROOT / "web/dist")))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def audit(page, axe_source, route):
    for theme in ("light", "dark"):
        page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
        page.evaluate(axe_source)
        violations = page.evaluate("async () => (await axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21aa','wcag22aa']}})).violations")
        assert not violations, (route, theme, [(item["id"], [node["target"] for node in item["nodes"]]) for item in violations])
        for width in (320, 390, 768, 1024, 1440):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (route, theme, width)
            escaped = page.locator('h1,h2,h3,p,summary,.path-card,.chip,.stat,.cmd').evaluate_all("""nodes => nodes.filter(node => {
                const box = node.getBoundingClientRect();
                return box.width && box.height && (box.left < -2 || box.right > innerWidth + 2 || node.scrollWidth > node.clientWidth + 2);
            }).map(node => ({tag: node.tagName, text: node.textContent.slice(0, 80)}))""")
            assert not escaped, (route, theme, width, escaped)


def main():
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    assert (SITE / 'index.html').is_file(), 'Build the production site before running this check'
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    axe_source = (ROOT / "apps/workbench/node_modules/axe-core/axe.min.js").read_text(encoding="utf-8")
    try:
        with sync_playwright() as runtime:
            browser = runtime.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", permissions=["clipboard-read", "clipboard-write"])
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(base + "/", wait_until="load")
            assert page.locator('h1').count() == 1
            page.get_by_role("heading", name="Built with AI. Check what works.").wait_for()
            audit(page, axe_source, "home")
            page.get_by_role('button', name='Play animations').click()
            assert page.get_by_role('button', name='Pause animations').get_attribute('aria-pressed') == 'false'
            page.get_by_role('button', name='Pause animations').click()
            assert page.locator('#pet').get_attribute('data-motion-frozen') == 'true'
            page.set_viewport_size({"width": 390, "height": 844})
            menu = page.get_by_role('button', name='Menu', exact=True)
            menu.click()
            assert menu.get_attribute('aria-expanded') == 'true'
            page.keyboard.press('Escape')
            assert menu.get_attribute('aria-expanded') == 'false'
            assert menu.evaluate('(node) => node === document.activeElement')
            menu.click()
            page.locator('#site-menu').get_by_role('link', name='More tools').click()
            assert menu.get_attribute('aria-expanded') == 'false'
            page.goto(base + '/#proof', wait_until='load')
            assert page.locator('#toolkit').evaluate('(node) => node.open')
            page.get_by_role('heading', name='A claim is not its proof.').wait_for()
            audit(page, axe_source, "expanded toolkit")
            page.evaluate("document.documentElement.dataset.theme = 'light'")
            page.set_viewport_size({"width": 1440, "height": 900})
            page.screenshot(path=str(ARTIFACTS / "public-home-desktop.png"), full_page=True)
            page.set_viewport_size({"width": 390, "height": 844})
            page.screenshot(path=str(ARTIFACTS / "public-home-mobile.png"), full_page=True)
            page.get_by_role("button", name="Copy the PRAXIS core CLI command").click()
            assert page.evaluate("navigator.clipboard.readText()") == "npx praxis-memory"
            assert page.locator('#copy-status').inner_text() == 'Copied npx praxis-memory'
            page.evaluate("Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: () => Promise.reject(new Error('denied'))}})")
            page.get_by_role('button', name='Copy the PRAXIS core CLI command').click()
            page.get_by_text('Clipboard unavailable. Select and copy the displayed command.', exact=True).wait_for()
            page.goto(base + '/', wait_until='load')
            page.get_by_role('button', name='Use light theme').click()
            page.reload()
            assert page.locator('html').get_attribute('data-theme') == 'light'
            page.get_by_role('link', name='Test your project', exact=False).first.click()
            page.get_by_role('heading', name='Find what needs attention.').wait_for()
            audit(page, axe_source, 'browser intake')
            page.goto(base + '/', wait_until='load')
            page.get_by_role("link", name="Use PRAXIS locally").first.click()
            page.get_by_role("heading", name="Keep PRAXIS beside your project.").wait_for()
            audit(page, axe_source, "local setup")
            page.evaluate("document.documentElement.dataset.theme = 'light'")
            page.set_viewport_size({"width": 390, "height": 844})
            page.screenshot(path=str(ARTIFACTS / "public-local-mobile.png"), full_page=True)
            assert not errors, errors
            no_js = browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844})
            fallback = no_js.new_page()
            fallback.goto(base + '/', wait_until='load')
            assert fallback.get_by_role('heading', name='Built with AI. Check what works.').is_visible()
            fallback.get_by_role('link', name='Test your project', exact=False).first.click()
            assert fallback.url.endswith('/test-your-project/')
            no_js.close()
            browser.close()
            print(json.dumps({"routes": ["home", "expanded toolkit", "browser intake", "local setup"], "widths": [320, 390, 768, 1024, 1440], "themes": ["light", "dark"], "axe_violations": 0, "javascript_errors": errors, "interactions": ["mobile menu", "Escape focus", "deep links", "pause motion", "copy", "clipboard denial", "theme persistence", "trial navigation", "no-JS navigation"]}))
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
