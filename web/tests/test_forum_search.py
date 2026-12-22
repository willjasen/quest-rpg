"""Run with the project's Playwright environment and docfind on PATH."""
import tempfile
import base64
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
            images = forum / 'Themes/default/images'
            images.mkdir(parents=True)
            (images / 'present.gif').write_bytes(base64.b64decode(
                'R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs='))
            (forum / 'index.html').write_text(
                '<head></head><body><form action="/forum/index.php?action=search2" method="post">'
                '<input name="search"></form><a href="/forum/index.php?action=search">Search menu</a>'
                '<a href="/forum/index.php/board,4.0.html"><img src="/forum/Themes/default/images/missing.gif" alt="No New Posts"></a>'
                '<img src="/forum/Themes/default/images/present.gif" alt="Present"></body>')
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
                    page.emulate_media(color_scheme='dark')
                    page.goto(url)
                    expect(page.locator('img')).to_have_count(1)
                    expect(page.get_by_role('img', name='Present')).to_be_visible()
                    nav = page.get_by_role('navigation', name='Archive navigation')
                    theme_button = page.get_by_role('button', name='Theme: Dark')
                    expect(theme_button).to_be_visible()
                    self.assertNotIn('·', nav.inner_text())
                    self.assertNotIn('Â·', nav.inner_text())
                    nav_box = nav.bounding_box()
                    button_box = theme_button.bounding_box()
                    self.assertLess(nav_box['x'] + nav_box['width'] - button_box['x'] - button_box['width'], 20)
                    page.evaluate(
                        "document.body.insertAdjacentHTML('beforeend', "
                        "'<main class=\"forum-layout\"><article class=\"forum-board\">Llirrem Tavern</article>' + "
                        "'<article class=\"forum-board\" id=\"bugs-board\">Bugs</article></main>')")
                    self.assertEqual(page.locator('body').evaluate(
                        '(el) => getComputedStyle(el).fontSize'), '16px')
                    self.assertEqual(page.locator('#bugs-board').evaluate(
                        '(el) => getComputedStyle(el).borderTopWidth'), '2px')
                    self.assertEqual(page.locator('#bugs-board').evaluate(
                        '(el) => getComputedStyle(el).borderTopStyle'), 'solid')
                    page.locator('.forum-layout').evaluate('(el) => el.remove()')
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(21, 27, 37)')
                    theme_button.click()
                    expect(page.get_by_role('button', name='Theme: Light')).to_be_visible()
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(244, 246, 250)')
                    page.get_by_role('button', name='Theme: Light').click()
                    expect(page.get_by_role('button', name='Theme: Dark')).to_be_visible()
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(21, 27, 37)')
                    page.emulate_media(color_scheme='light')
                    page.get_by_role('searchbox').fill('meditation')
                    page.get_by_role('button', name='Search').click()
                    expect(page.locator('#results')).to_contain_text('Try meditation')
                    self.assertEqual(wasm, [200])
                    expect(page.locator('#results a')).to_have_count(1)
                    page.locator('#results a').first.click()
                    self.assertTrue(page.url.endswith('#subject_99'))
                    expect(page.locator('.post')).to_contain_text('meditation')
                    expect(page.get_by_role('button', name='Theme: Dark')).to_be_visible()
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(21, 27, 37)')
                    page.goto(url)
                    expect(page.get_by_role('button', name='Theme: Dark')).to_be_visible()
                    page.reload()
                    expect(page.get_by_role('button', name='Theme: Dark')).to_be_visible()
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(21, 27, 37)')
                    page.get_by_text('Search menu').click()
                    page.get_by_role('searchbox').fill('42')
                    page.get_by_role('searchbox').press('Enter')
                    expect(page.locator('ul')).to_contain_text('Travel advice')
                    page.goto(url + '/topics?q=zzzzzzzzzzz')
                    expect(page.get_by_role('status')).to_contain_text('No matching posts')
                    page.evaluate("localStorage.removeItem('forum-theme')")
                    page.reload()
                    expect(page.get_by_role('button', name='Theme: Light')).to_be_visible()
                    self.assertEqual(page.locator('body').evaluate('(el) => getComputedStyle(el).backgroundColor'),
                                     'rgb(244, 246, 250)')
                    self.assertEqual(page.evaluate("localStorage.getItem('forum-theme')"), None)
                finally:
                    browser.close()
                    server.shutdown()
