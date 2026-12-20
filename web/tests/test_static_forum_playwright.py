"""Exercise a packaged forum through the same static host as the solo app."""

import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[2]


class StaticForumTest(unittest.TestCase):
    def test_packaged_forum_and_docfind(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            assets = root / 'game'
            (assets / 'maps').mkdir(parents=True)
            (assets / 'graphics').mkdir()
            (assets / 'maps/llirrem.qmp').write_bytes(b'synthetic map')
            (assets / 'graphics/standard2.bmp').write_bytes(b'synthetic tiles')
            forum = root / 'archive/latest/www.questrpg.org/forum'
            forum.mkdir(parents=True)
            (forum / 'index.html').write_text(
                '<html><head></head><body><h1>Saved Quest forum</h1>'
                '<a href="/forum/index.php?topic=42.0">Travel advice</a></body></html>')
            (forum / 'index.php?topic=42.0').write_text(
                '<title>Travel advice</title><body>Pages: [<b>1</b>]'
                '<div id="subject_99"><a href="/forum/index.php/topic,42.msg99.html">Advice</a></div>'
                '<div class="post"><div>' +
                '<p>Try meditation between encounters.</p>' * 80 +
                '</div></div></body>')
            package = root / 'site'
            subprocess.run([sys.executable, str(ROOT / 'scripts/package_quest_web.py'),
                            '--assets-dir', str(assets), '--forum-dir', str(root / 'archive'),
                            '--output-dir', str(package), '--apply'], check=True, capture_output=True)
            with socket.socket() as sock:
                sock.bind(('127.0.0.1', 0))
                port = sock.getsockname()[1]
            server = subprocess.Popen(
                [sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1',
                 '--directory', str(package)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            try:
                for _ in range(50):
                    try:
                        with urlopen(f'http://127.0.0.1:{port}/'):
                            break
                    except OSError:
                        time.sleep(0.1)
                else:
                    self.fail('static server did not start')
                with sync_playwright() as pw:
                    browser = pw.chromium.launch()
                    try:
                        page = browser.new_page()
                        page.goto(f'http://127.0.0.1:{port}/')
                        with page.expect_popup() as popup:
                            page.get_by_role('button', name='Forum Archive').click()
                        archive = popup.value
                        expect(archive.get_by_role('heading', name='Saved Quest forum')).to_be_visible()
                        self.assertEqual(archive.url, f'http://127.0.0.1:{port}/forum/')
                        archive.get_by_role('link', name='Travel advice').click()
                        expect(archive.locator('.post')).to_contain_text('meditation')
                        archive.set_viewport_size({'width': 375, 'height': 480})
                        self.assertTrue(archive.evaluate(
                            'document.documentElement.scrollHeight > innerHeight'))
                        archive.mouse.move(180, 200)
                        archive.mouse.wheel(0, 400)
                        archive.wait_for_function('scrollY > 0')
                        wasm = []
                        archive.on('response', lambda response: wasm.append(response.status)
                                   if response.url.endswith('/forum/docfind_bg.wasm') else None)
                        archive.route('**/forum/posts.json', lambda route: route.fulfill(
                            status=200, content_type='application/json', body='[]'))
                        archive.goto(f'http://127.0.0.1:{port}/forum/topics/?q=meditation')
                        expect(archive.locator('#results')).to_contain_text('meditation')
                        self.assertEqual(wasm, [200])
                        archive.locator('#results a').first.click()
                        expect(archive.locator('.post')).to_contain_text('meditation')
                    finally:
                        browser.close()
            finally:
                server.terminate()
                server.wait(timeout=5)
                server.stderr.close()
