"""Check the public archive using the actual Netlify publish directory."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import unittest

from playwright.sync_api import expect, sync_playwright


class NetlifyForumTest(unittest.TestCase):
    def test_forum_index_width(self):
        web = Path(__file__).resolve().parents[1]
        handler = partial(SimpleHTTPRequestHandler, directory=str(web))
        with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            browser = pw.chromium.launch()
            try:
                page = browser.new_page()
                for width in (320, 390, 768, 1280, 1920):
                    with self.subTest(width=width):
                        page.set_viewport_size({'width': width, 'height': 900})
                        page.goto(f'http://127.0.0.1:{server.server_port}/forum/')
                        nav = page.get_by_role('navigation', name='Archive navigation').bounding_box()
                        search = page.get_by_role('search').bounding_box()
                        layout = page.locator('.forum-layout').bounding_box()
                        self.assertLessEqual(layout['width'], 1100)
                        self.assertAlmostEqual(nav['x'], layout['x'], delta=1)
                        self.assertAlmostEqual(search['x'], layout['x'], delta=1)
                        self.assertAlmostEqual(nav['width'], layout['width'], delta=1)
                        self.assertAlmostEqual(search['width'], layout['width'], delta=1)
                        self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth'), width)
                        expect(page.get_by_role('searchbox')).to_be_visible()
                        expect(page.get_by_role('button', name='Search')).to_be_visible()
                        board = page.locator('.forum-board').first
                        expect(board.get_by_role('link', name='Llirrem Tavern')).to_be_visible()
                        info = board.locator('.forum-board-info').bounding_box()
                        stats = board.locator('.forum-board-stats').bounding_box()
                        last = board.locator('.forum-board-last').bounding_box()
                        if width > 700:
                            self.assertLess(info['x'], stats['x'])
                            self.assertLess(stats['x'], last['x'])
                        else:
                            self.assertGreater(last['y'], stats['y'])
                        if width == 1920:
                            self.assertAlmostEqual(layout['width'], 1100, delta=1)
                        page.goto(f'http://127.0.0.1:{server.server_port}/forum/topics/')
                        topics_nav = page.get_by_role(
                            'navigation', name='Archive navigation').bounding_box()
                        topics_layout = page.locator('.forum-layout').bounding_box()
                        self.assertAlmostEqual(topics_nav['x'], nav['x'], delta=1)
                        self.assertAlmostEqual(topics_nav['width'], nav['width'], delta=1)
                        self.assertAlmostEqual(topics_nav['x'], topics_layout['x'], delta=1)
                        self.assertAlmostEqual(topics_nav['width'], topics_layout['width'], delta=1)
            finally:
                browser.close()
                server.shutdown()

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
                info = forum.locator('.forum-info')
                expect(info.get_by_role(
                    'heading', name='Quest - Free Online RPG - Info Center')).to_be_visible()
                expect(info.get_by_role('heading', name='Forum Stats')).to_be_visible()
                self.assertEqual(info.evaluate(
                    '(el) => getComputedStyle(el).borderLeftWidth'), '6px')
                light_info_background = info.evaluate(
                    '(el) => getComputedStyle(el).backgroundColor')
                self.assertNotEqual(
                    light_info_background,
                    forum.locator('.forum-layout').evaluate(
                        '(el) => getComputedStyle(el).backgroundColor'))
                forum.get_by_role('link', name='Game Mechanics', exact=True).click()
                expect(forum.get_by_text('Explanation and Discussion. Hits, crits, Power', exact=False)).to_be_visible()
                forum.goto(origin + '/forum/')
                forum.get_by_role('link', name='Llirrem Tavern', exact=True).click()
                expect(forum).to_have_title('Llirrem Tavern · Quest Online forum archive')
                forum.get_by_role('link', name='5.0 FAQ', exact=True).click()
                expect(forum).to_have_title('5.0 FAQ · Quest Online forum archive')
                expect(forum.locator('#subject_28783')).to_contain_text('Evil Cat')
                topic_articles = forum.locator('article.topic-post')
                self.assertGreater(topic_articles.count(), 1)
                first_article = topic_articles.first
                second_article = topic_articles.nth(1)
                self.assertEqual(first_article.evaluate(
                    '(el) => getComputedStyle(el).borderTopWidth'), '0px')
                self.assertEqual(second_article.evaluate(
                    '(el) => getComputedStyle(el).borderTopWidth'), '1px')
                self.assertEqual(second_article.evaluate(
                    '(el) => getComputedStyle(el).borderTopStyle'), 'solid')
                forum.get_by_role('searchbox').fill('meditation')
                forum.get_by_role('searchbox').press('Enter')
                expect(forum).to_have_title('Saved forum topics')
                forum.locator('#results a').filter(has_text='In-depth Mage Guide').first.click()
                expect(forum.locator('article:target')).to_contain_text('meditation')
                forum.reload()
                expect(forum.locator('article:target')).to_be_visible()
                forum.get_by_role('button', name='Theme: Light').click()
                expect(forum.locator('html')).to_have_attribute('data-theme', 'dark')
                forum.goto(origin + '/forum/')
                info = forum.locator('.forum-info')
                dark_info_background = info.evaluate(
                    '(el) => getComputedStyle(el).backgroundColor')
                self.assertNotEqual(dark_info_background, light_info_background)
                self.assertNotEqual(
                    dark_info_background,
                    forum.locator('.forum-layout').evaluate(
                        '(el) => getComputedStyle(el).backgroundColor'))
            finally:
                browser.close()
                server.shutdown()
