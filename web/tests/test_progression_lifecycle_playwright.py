"""Solo progression lifecycle: one-time rewards, defeat penalty and Leave Area restoration."""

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


class ProgressionLifecycleTests(unittest.TestCase):
    def start_solo(self):
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(WEB_DIR)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        playwright = sync_playwright().start()
        self.addCleanup(playwright.stop)
        browser = playwright.chromium.launch()
        self.addCleanup(browser.close)
        page = browser.new_page(reduced_motion="reduce")
        page.goto(f"http://127.0.0.1:{server.server_port}/")
        page.get_by_role("button", name="Play solo").click()
        expect(page.locator("#world")).to_be_visible()
        return page

    def begin_battle(self, page, power=12, monster_max=10):
        page.evaluate("""([power, monsterMax]) => {
            playMode = "solo";
            battlePhase = "active";
            monsterHealth = { current: monsterMax, max: monsterMax };
            soloBattle = {
              enemy: { name: "Test Slime", hp: monsterMax, power },
              power, fleeAttempts: 0, completed: false, playerGauge: 0, enemyGauge: 0,
            };
            battleDialog.showModal();
        }""", [power, monster_max])

    def test_victory_rewards_apply_once_per_battle(self):
        page = self.start_solo()
        self.begin_battle(page)
        before = page.evaluate("({ xp: soloCharacter.experience, gold: soloCharacter.gold })")
        page.evaluate('finishBattle("victory")')
        after_first = page.evaluate("({ xp: soloCharacter.experience, gold: soloCharacter.gold })")
        self.assertGreater(after_first["xp"], before["xp"])
        self.assertGreater(after_first["gold"], before["gold"])
        page.evaluate('finishBattle("victory")')  # Stale or repeated callback.
        self.assertEqual(page.evaluate("({ xp: soloCharacter.experience, gold: soloCharacter.gold })"),
                         after_first)

    def test_defeat_clears_gold_once_and_leave_area_restores_vitals(self):
        page = self.start_solo()
        self.begin_battle(page)
        page.evaluate("""() => {
            soloCharacter.gold = 40;
            playerHealth.current = 0;
            soloCharacter.mana.current = 0;
        }""")
        page.evaluate('finishBattle("defeat")')
        self.assertEqual(page.evaluate("soloCharacter.gold"), 0)
        self.assertEqual(page.evaluate("battlePhase"), "defeat")
        page.evaluate('finishBattle("defeat")')  # Repeated callback must not re-apply the penalty.
        self.assertEqual(page.evaluate("soloCharacter.gold"), 0)
        expect(page.locator("#battle-message")).to_contain_text("Leave the area")
        page.get_by_role("button", name="Leave Area").click()
        self.assertEqual(page.evaluate("battlePhase"), "idle")
        self.assertEqual(page.evaluate("playerHealth.current"), page.evaluate("playerHealth.max"))
        self.assertEqual(page.evaluate("soloCharacter.mana.current"), page.evaluate("soloCharacter.mana.max"))
        self.assertEqual(page.evaluate("[mapX, mapY]"), [98, 101])


if __name__ == "__main__":
    unittest.main()
