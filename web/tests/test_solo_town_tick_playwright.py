"""PROVISIONAL solo town HP/MP tick (#284): 1 HP and 1 MP every 3 seconds in town."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import unittest

from playwright.sync_api import expect, sync_playwright


WEB_DIR = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class SoloTownTickTests(unittest.TestCase):
    def test_town_tick_restores_one_hp_and_one_mp_per_interval(self):
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(WEB_DIR)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.get_by_role("button", name="Play solo").click()
            expect(page.locator("#world")).to_be_visible()
            page.wait_for_function("typeof soloCharacter === 'object' && soloCharacter !== null")
            # Lower HP and MP, then wait past one tick and check the change is exactly 1 each.
            page.evaluate("""() => {
                playerHealth.current = playerHealth.max - 5;
                soloCharacter.mana.current = soloCharacter.mana.max - 5;
                updateHealth();
            }""")
            before = page.evaluate("() => [playerHealth.current, soloCharacter.mana.current]")
            page.wait_for_timeout(3500)
            after = page.evaluate("() => [playerHealth.current, soloCharacter.mana.current]")
            self.assertEqual(after, [before[0] + 1, before[1] + 1])
            browser.close()


if __name__ == "__main__":
    unittest.main()
