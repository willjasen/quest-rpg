"""Run with the project's Playwright environment and docfind on PATH."""
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer

from playwright.sync_api import sync_playwright, expect

from scripts.serve_forum import Archive, Handler, build_search


class ForumSearch(unittest.TestCase):
    def test_saved_posts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            forum = root / 'latest/www.questrpg.org/forum'
            forum.mkdir(parents=True)
            (forum / 'index.html').write_text(
                '<head></head><body><form action="/forum/index.php?action=search2" method="post">'
                '<input name="search"></form><a href="/forum/index.php?action=search">Search menu</a></body>')
            (forum / 'index.php?topic=42.0').write_text(
                '<head><title>Travel advice</title></head><body>Pages: [<b>1</b>]'
                '<div id="subject_99"><a href="/forum/index.php/topic,42.msg99.html">Advice</a></div>'
                '<div class="post"><div>Try meditation between encounters.</div></div></body>')
            with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server, sync_playwright() as pw:
                server.archive = Archive(root)
                server.assets = build_search(server.archive)
                threading.Thread(target=server.serve_forever, daemon=True).start()
                browser = pw.chromium.launch()
                try:
                    page = browser.new_page()
                    url = f'http://127.0.0.1:{server.server_port}'
                    wasm = []
                    page.on('response', lambda response: wasm.append(response.status)
                            if response.url.endswith('.wasm') else None)
                    page.goto(url)
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(244, 246, 250)')
                    page.get_by_role('searchbox').fill('meditation')
                    page.get_by_role('button', name='Search').click()
                    expect(page.locator('#results')).to_contain_text('Try meditation')
                    self.assertEqual(wasm, [200])
                    expect(page.locator('#results a')).to_have_count(1)
                    page.locator('#results a').first.click()
                    self.assertTrue(page.url.endswith('#subject_99'))
                    expect(page.locator('.post')).to_contain_text('meditation')
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(244, 246, 250)')
                    page.goto(url)
                    page.get_by_text('Search menu').click()
                    page.get_by_role('searchbox').fill('42')
                    page.get_by_role('searchbox').press('Enter')
                    expect(page.locator('ul')).to_contain_text('Travel advice')
                    page.goto(url + '/topics?q=zzzzzzzzzzz')
                    expect(page.get_by_role('status')).to_contain_text('No matching posts')
                finally:
                    browser.close()
                    server.shutdown()
