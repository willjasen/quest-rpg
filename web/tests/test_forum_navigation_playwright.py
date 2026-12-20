"""Verify the generated public forum title is centered in its navigation."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from scripts.build_public_forum import build_files


class ForumNavigationTest(unittest.TestCase):
    def test_title_is_centered_and_responsive(self):
        boards = [{
            "id": 1,
            "name": "Quest General",
            "posts": 1,
            "topics": 1,
            "last_topic": "42",
            "last_title": "Travel advice",
            "last_author": "Adventurer",
            "last_date": "May 10, 2015",
            "description": "Talk about anything within reason!",
        }]
        posts = [{
            "title": "Travel advice",
            "category": "Quest General",
            "href": "/forum/?topic=42",
            "body": "A saved discussion.",
            "author": "Adventurer",
            "date": "May 10, 2015",
        }]
        search_assets = {
            "/forum/docfind.js": (b"", "text/javascript"),
            "/forum/docfind_bg.wasm": (b"", "application/wasm"),
            "/forum/search.js": (b"", "text/javascript"),
        }

        with tempfile.TemporaryDirectory() as temp, patch(
                "scripts.build_public_forum.search_assets", return_value=search_assets):
            output = Path(temp) / "forum"
            for name, data in build_files(boards, posts, {
                    "posts": 1, "topics": 1, "members": 1}).items():
                target = output / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)

            handler = partial(SimpleHTTPRequestHandler, directory=temp)
            with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
                threading.Thread(target=server.serve_forever, daemon=True).start()
                browser = pw.chromium.launch()
                try:
                    page = browser.new_page()
                    for width, large_links in (
                            (320, False), (390, False), (768, False),
                            (800, False), (801, False), (801, True),
                            (1280, False)):
                        with self.subTest(width=width, large_links=large_links):
                            page.set_viewport_size({"width": width, "height": 900})
                            page.goto(f"http://127.0.0.1:{server.server_port}/forum/")
                            if large_links:
                                page.add_style_tag(content=".archive-nav-links { font-size: 20px; }")
                            nav = page.get_by_role("navigation", name="Archive navigation")
                            brand = nav.locator(".archive-brand")
                            home_link = nav.get_by_role("link", name="Forum home")
                            theme_button = nav.get_by_role("button", name="Theme: Light")

                            expect(brand).to_have_text("Quest - Free Online RPG")
                            expect(brand).to_be_visible()
                            expect(nav.get_by_role(
                                "link", name="Quest - Free Online RPG")).to_have_count(0)
                            expect(page.locator(".forum-layout .breadcrumbs")).to_have_count(0)
                            expect(home_link).to_be_visible()
                            expect(theme_button).to_be_visible()
                            self.assertLessEqual(
                                page.evaluate("document.documentElement.scrollWidth"), width)

                            nav_box = nav.bounding_box()
                            brand_box = brand.bounding_box()
                            theme_box = theme_button.bounding_box()
                            self.assertAlmostEqual(
                                brand_box["x"] + brand_box["width"] / 2,
                                nav_box["x"] + nav_box["width"] / 2,
                                delta=1,
                            )
                            if width > 800:
                                links_box = nav.locator(".archive-nav-links").bounding_box()
                                self.assertLessEqual(
                                    links_box["x"] + links_box["width"], brand_box["x"])
                                for link in nav.locator(".archive-nav-links a").all():
                                    link_box = link.bounding_box()
                                    self.assertLessEqual(
                                        link_box["x"] + link_box["width"], brand_box["x"])
                                self.assertLessEqual(
                                    brand_box["x"] + brand_box["width"], theme_box["x"])
                                self.assertAlmostEqual(
                                    brand_box["y"] + brand_box["height"] / 2,
                                    theme_box["y"] + theme_box["height"] / 2,
                                    delta=1,
                                )
                                self.assertAlmostEqual(
                                    brand_box["y"] + brand_box["height"] / 2,
                                    links_box["y"] + links_box["height"] / 2,
                                    delta=1,
                                )
                            else:
                                self.assertGreaterEqual(
                                    brand_box["y"], theme_box["y"] + theme_box["height"])
                finally:
                    browser.close()
                    server.shutdown()
