"""Verify the web gateway opens its local forum in a new tab."""

import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import urlopen
import socket

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[2]


class GatewayForumTest(unittest.TestCase):
    def test_link_opens_local_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            forum = Path(temp) / "latest/www.questrpg.org/forum"
            forum.mkdir(parents=True)
            (forum / "index.html").write_text("<html><body><h1>Saved Quest forum</h1></body></html>")
            (forum / "index.php?topic=42.0").write_text(
                '<title>Travel advice</title><body>Pages: [<b>1</b>]'
                '<div id="subject_99"><a href="/forum/index.php/topic,42.msg99.html">Advice</a></div>'
                '<div class="post"><div>Try meditation between encounters.</div></div></body>')
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            process = subprocess.Popen(
                [sys.executable, str(ROOT / "scripts/quest_web_gateway.py"),
                 "--port", str(port), "--forum-dir", temp],
                cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            try:
                for _ in range(50):
                    if process.poll() is not None:
                        self.fail(process.stderr.read().decode())
                    try:
                        with urlopen(f"http://127.0.0.1:{port}/"):
                            break
                    except OSError:
                        time.sleep(0.1)
                else:
                    self.fail("gateway did not start")
                with sync_playwright() as pw:
                    browser = pw.chromium.launch()
                    try:
                        page = browser.new_page()
                        page.goto(f"http://127.0.0.1:{port}/")
                        link = page.get_by_role("link", name="Forum Archive", exact=True)
                        expect(link).to_have_attribute("href", "/forum/")
                        expect(link).to_have_attribute("target", "_blank")
                        with page.expect_popup() as popup:
                            link.click()
                        archive = popup.value
                        expect(archive.get_by_role("heading", name="Saved Quest forum")).to_be_visible()
                        self.assertEqual(archive.url, f"http://127.0.0.1:{port}/forum/")
                        wasm_statuses = []
                        archive.on("response", lambda response: wasm_statuses.append(response.status)
                                   if response.url.endswith("/forum/docfind_bg.wasm") else None)
                        archive.route("**/forum/posts.json", lambda route: route.fulfill(
                            status=200, content_type="application/json", body="[]"))
                        archive.goto(f"http://127.0.0.1:{port}/forum/topics?q=meditation")
                        expect(archive.locator("#results")).to_contain_text("meditation")
                        self.assertEqual(wasm_statuses, [200])
                        expect(archive.get_by_role("status")).to_contain_text("Showing 1 post results")
                        archive.locator("#results a").first.click()
                        expect(archive.locator(".post")).to_contain_text("meditation")
                    finally:
                        browser.close()
            finally:
                process.terminate()
                process.wait(timeout=5)
                process.stderr.close()
