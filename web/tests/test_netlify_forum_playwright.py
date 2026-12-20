"""Check the public archive using the actual Netlify publish directory."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import unittest

from playwright.sync_api import expect, sync_playwright


class NetlifyForumTest(unittest.TestCase):
    def test_public_forum(self):
        web = Path(__file__).resolve().parents[1]
        handler = partial(SimpleHTTPRequestHandler, directory=str(web))
        with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            browser = pw.chromium.launch()
            try:
                origin = f'http://127.0.0.1:{server.server_port}'
                page = browser.new_page()
                page.goto(origin)
                with page.expect_popup() as popup:
                    page.get_by_role('button', name='Forum Archive').click()
                forum = popup.value
                expect(forum).to_have_title('Quest Online forum archive')
                forum.goto(origin + '/forum')
                expect(forum.get_by_role('heading', name='Quest General')).to_be_visible()
                expect(forum.locator('details')).to_have_count(0)
                forum.get_by_role('link', name='Game Mechanics', exact=True).click()
                expect(forum.get_by_text('Explanation and Discussion. Hits, crits, Power', exact=False)).to_be_visible()
                forum.goto(origin + '/forum/')
                forum.get_by_role('link', name='Llirrem Tavern', exact=True).click()
                expect(forum).to_have_title('Llirrem Tavern · Quest Online forum archive')
                forum.get_by_role('link', name='5.0 FAQ', exact=True).click()
                expect(forum).to_have_title('5.0 FAQ · Quest Online forum archive')
                expect(forum.locator('#subject_28783')).to_contain_text('Evil Cat')
                forum.get_by_role('searchbox').fill('meditation')
                forum.get_by_role('searchbox').press('Enter')
                expect(forum).to_have_title('Saved forum topics')
                forum.locator('#results a').filter(has_text='In-depth Mage Guide').first.click()
                expect(forum.locator('article:target')).to_contain_text('meditation')
                forum.reload()
                expect(forum.locator('article:target')).to_be_visible()
                forum.get_by_role('button', name='Theme: Light').click()
                expect(forum.locator('html')).to_have_attribute('data-theme', 'dark')
            finally:
                browser.close()
                server.shutdown()
