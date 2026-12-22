"""Exercise solo play with bundled assets and movement with synthetic assets."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import struct
import threading
import time
import unittest
import urllib.request
import zlib

from playwright.sync_api import expect, sync_playwright


WEB_DIR = Path(__file__).resolve().parents[1]


def solid_png(width, height):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data)))

    pixels = (b"\x00" + b"\x60\xa0\x60" * width) * height
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def synthetic_map():
    width = height = 180
    records = bytearray(b"\x00\x04\x00" * (width * height))
    for (x, y), tile in {
        (98, 101): 146,  # Town grass, the provisional browser starting point.
        (97, 101): 4,    # Safe paving.
        (99, 101): 5,    # Encounter-eligible grass.
        (100, 101): 249, # Recovered Mining entrance.
        (97, 100): 23,   # Chest-related native tile action.
        (96, 100): 33,   # Second tile with the same chest-related action.
        (101, 91): 23,   # Pictured Llirrem chest.
        (98, 100): 73,   # Both blocked and encounter-eligible.
        (99, 100): 73,
        (96, 101): 119, # Recovered Armory entrance.
    }.items():
        offset = (y * width + x) * 3
        records[offset:offset + 3] = bytes((0, tile, 0))
    name = "standard2"
    return (bytes((len(name),)) + name.encode("utf-16le") +
            struct.pack("<HH", width, height) + records)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class BundledAssetTests(unittest.TestCase):
    def test_static_site_loads_bundled_game_assets(self):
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
            page.get_by_role("button", name="Assets", exact=True).click()
            expect(page.locator("#monster-gallery-status")).to_have_text(
                "144 monster portraits available.")
            page.locator("#monster-gallery summary").click()
            expect(page.locator("#monster-gallery-grid figure")).to_have_count(144)
            self.assertTrue(page.evaluate("""async () => {
                const images = [...document.querySelectorAll("#monster-gallery-grid img")];
                const results = await Promise.all(images.map(async (image) => {
                    image.loading = "eager";
                    try {
                        await image.decode();
                        return image.naturalWidth > 0 && image.naturalHeight > 0;
                    } catch (error) {
                        return false;
                    }
                }));
                return results.length === 144 && results.every(Boolean);
            }"""))
            page.locator("#client-art-gallery summary").click()
            expect(page.locator("#client-art-gallery-status")).to_have_text(
                "20 additional client images available.")
            expect(page.locator("#client-art-gallery-grid figure")).to_have_count(20)
            self.assertTrue(page.evaluate("""async () => {
                const images = [...document.querySelectorAll("#client-art-gallery-grid img")];
                const results = await Promise.all(images.map(async (image) => {
                    image.loading = "eager";
                    try {
                        await image.decode();
                        return image.naturalWidth > 0 && image.naturalHeight > 0;
                    } catch (error) {
                        return false;
                    }
                }));
                return results.length === 20 && results.every(Boolean);
            }"""))
            page.locator("#client-resources-gallery summary").click()
            expect(page.locator("#client-resources-status")).to_have_text(
                "238 embedded bitmaps, 5 map files and 8 MIDI tracks available.")
            expect(page.locator("#client-resources-grid figure")).to_have_count(238)
            expect(page.locator("#client-map-files a")).to_have_count(5)
            expect(page.locator("#client-music-files a")).to_have_count(8)
            self.assertTrue(page.evaluate("""async () => {
                const images = [...document.querySelectorAll("#client-resources-grid img")];
                const results = await Promise.all(images.map(async (image) => {
                    image.loading = "eager";
                    try {
                        await image.decode();
                        return image.naturalWidth > 0 && image.naturalHeight > 0;
                    } catch (error) {
                        return false;
                    }
                }));
                const assets = [...document.querySelectorAll(
                    "#client-map-files a, #client-music-files a")];
                const responses = await Promise.all(assets.map(async (link) => {
                    try { return (await fetch(link.href)).ok; }
                    catch (error) { return false; }
                }));
                return results.length === 238 && results.every(Boolean) &&
                    responses.length === 13 && responses.every(Boolean);
            }"""))
            page.get_by_role("button", name="Close assets").click()
            page.get_by_role("button", name="Play solo").click()
            expect(page.locator("#world")).to_be_visible()
            page.set_viewport_size({"width": 1920, "height": 1080})
            page.wait_for_function("document.querySelector('#map').clientWidth > 1100")
            self.assertTrue(page.locator("#map").evaluate("""map => {
                const ctx = map.getContext("2d");
                return [[0, 0], [543, 0], [0, 383], [543, 383], [272, 192]]
                    .every(([x, y]) => ctx.getImageData(x, y, 1, 1).data[3] === 255);
            }"""))
            self.assertTrue(page.evaluate("""async () => {
                const image = new Image();
                image.src = "./game-assets/slime.jpg";
                await image.decode();
                return image.naturalWidth > 0 && image.naturalHeight > 0;
            }"""))
            browser.close()

    def test_pictured_chest_opens_on_bundled_map_and_allows_return(self):
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(WEB_DIR)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(reduced_motion="reduce")
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.get_by_role("button", name="Play solo").click()
            expect(page.locator("#world")).to_be_visible()
            page.evaluate("""() => {
                mapX = viewX = 101; mapY = viewY = 90;
                drawMap(); updateEncounterButton();
            }""")
            self.assertEqual(page.evaluate("worldMap.tiles[91 * worldMap.width + 101]"), 23)
            stats = page.locator("#stats").inner_text()
            page.keyboard.down("ArrowDown")
            expect(page.locator("#solo-location")).to_be_visible()
            expect(page.locator("#location-name")).to_have_text("Chest")
            expect(page.locator("#location-description")).to_contain_text("provisional solo adaptation")
            expect(page.locator("#location-description")).to_contain_text("not available")
            self.assertEqual(page.evaluate("[mapX, mapY]"), [101, 91])
            self.assertEqual(page.evaluate("[heldDirections.size, queuedDirection]"), [0, None])
            page.keyboard.press("ArrowRight")
            self.assertEqual(page.evaluate("[mapX, mapY]"), [101, 91])
            expect(page.locator("#encounter")).not_to_be_visible()
            page.keyboard.up("ArrowDown")
            page.get_by_role("button", name="Return to map").click()
            expect(page.locator("#solo-location")).not_to_be_visible()
            page.wait_for_timeout(250)
            self.assertEqual(page.evaluate("[mapX, mapY]"), [101, 91])
            self.assertEqual(page.locator("#stats").inner_text(), stats)
            page.reload()
            expect(page.locator("#world")).to_be_visible()
            expect(page.locator("#solo-location")).not_to_be_visible()
            self.assertEqual(page.evaluate("[mapX, mapY]"), [101, 91])
            page.keyboard.press("ArrowUp")
            page.wait_for_function("mapX === 101 && mapY === 90 && walking === null")
            expect(page.locator("#solo-location")).not_to_be_visible()
            page.keyboard.press("ArrowDown")
            expect(page.locator("#solo-location")).to_be_visible()
            page.keyboard.press("Escape")
            expect(page.locator("#solo-location")).not_to_be_visible()
            page.get_by_role("button", name="Open Chest").click()
            expect(page.locator("#solo-location")).to_be_visible()
            browser.close()


class SoloMovementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(WEB_DIR)))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.thread.join)
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)
        cls.assets = {
            "llirrem.qmp": ("application/octet-stream", synthetic_map()),
            "standard2.bmp": ("image/png", solid_png(384, 1024)),
            "sprites.bmp": ("image/png", solid_png(3168, 256)),
            "slime.jpg": ("image/png", solid_png(32, 32)),
        }

    def setUp(self):
        self.context = self.browser.new_context(reduced_motion="reduce")
        self.addCleanup(self.context.close)
        self.context.add_init_script("""
            window.testRandomValue = 0.99;
            window.testRandomValues = [];
            window.testRandomCalls = 0;
            Math.random = () => {
                window.testRandomCalls++;
                return window.testRandomValues.length ?
                    window.testRandomValues.shift() : window.testRandomValue;
            };
        """)

        def route_request(route):
            url = route.request.url
            if not url.startswith(f"http://127.0.0.1:{self.server.server_port}/"):
                route.abort()
            elif "/game-assets/" in url:
                asset = self.assets.get(url.rsplit("/", 1)[-1])
                if asset is None:
                    route.abort()
                else:
                    route.fulfill(status=200, content_type=asset[0], body=asset[1])
            else:
                route.continue_()

        self.context.route("**/*", route_request)
        self.page = self.context.new_page()
        self.errors = []
        self.sockets = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("websocket", lambda socket: self.sockets.append(socket.url))
        self.page.goto(f"http://127.0.0.1:{self.server.server_port}/")
        self.page.get_by_role("button", name="Play solo").click()
        expect(self.page.locator("#world")).to_be_visible()
        self.assert_position("98, 101", "safe terrain")

    def tearDown(self):
        self.assertEqual(self.errors, [])
        self.assertEqual(self.sockets, [])

    def assert_position(self, position, terrain):
        x, y = (int(value) for value in position.split(", "))
        self.page.wait_for_function(
            "([x, y]) => mapX === x && mapY === y && walking === null",
            arg=[x, y])
        actual_terrain = self.page.evaluate(
            "soloEncounterTerrainReady() ? 'encounter terrain' : 'safe terrain'")
        self.assertEqual(actual_terrain, terrain)

    def test_map_failure_shows_dismissible_popup_and_allows_retry(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        map_url = "**/game-assets/llirrem.qmp"
        self.page.route(map_url, lambda route: route.fulfill(status=404, body=""))
        play = self.page.get_by_role("button", name="Play solo")
        play.click()

        popup = self.page.get_by_role("dialog", name="Unable to start solo play")
        expect(popup).to_be_visible()
        expect(popup.locator("#map-error-message")).to_have_text(
            "Could not load Llirrem: Map unavailable. Include game-assets in the static package, or start the gateway with --assets-dir.")
        expect(self.page.locator("#status")).to_be_empty()
        close = popup.get_by_role("button", name="Close")
        expect(close).to_be_focused()
        close.click()
        expect(popup).to_be_hidden()
        expect(play).to_be_focused()

        play.click()
        expect(popup).to_be_visible()
        self.page.keyboard.press("Escape")
        expect(popup).to_be_hidden()

        self.page.unroute(map_url)
        play.click()
        expect(self.page.locator("#world")).to_be_visible()
        self.assert_position("98, 101", "safe terrain")

    def test_missing_character_artwork_is_reported_without_stopping_play(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        self.page.route(
            "**/game-assets/sprites.bmp",
            lambda route: route.fulfill(status=404, body=""))
        self.page.get_by_role("button", name="Play solo").click()
        expect(self.page.locator("#world")).to_be_visible()
        expect(self.page.locator("#sprite-status")).to_contain_text(
            "Character artwork is unavailable")
        self.assert_position("98, 101", "safe terrain")

    def test_missing_enemy_portrait_keeps_battle_controls_available(self):
        self.page.route(
            "**/game-assets/slime.jpg",
            lambda route: route.fulfill(status=404, body=""))
        self.move_to_encounter_terrain()
        self.page.evaluate("requestEncounter()")
        expect(self.page.locator("#encounter")).to_be_visible()
        expect(self.page.locator("#monster-image")).to_be_hidden()
        expect(self.page.get_by_role("button", name="Attack")).to_be_enabled()
        expect(self.page.get_by_role("button", name="Flee")).to_be_enabled()

    def test_homepage_links_to_forum_archive(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        button = self.page.get_by_role("button", name="Forum Archive", exact=True)
        expect(button).to_be_visible()
        for name in ("About", "Assets", "Attribution", "Forum Archive"):
            expect(self.page.get_by_role("button", name=name, exact=True)).to_be_visible()
        panel = self.page.locator("#play-modes")
        expect(panel).to_be_visible()
        position = self.page.evaluate("""() => {
          const panel = document.querySelector("#play-modes").getBoundingClientRect();
          const button = document.querySelector("#forum-archive").getBoundingClientRect();
          const links = document.querySelector(".forum-link").getBoundingClientRect();
          const assets = document.querySelector("#assets").getBoundingClientRect();
          const about = document.querySelector("#about").getBoundingClientRect();
          const attribution = document.querySelector("#attribution").getBoundingClientRect();
          return {
            belowPanel: button.top >= panel.bottom,
            centered: Math.abs((links.left + links.width / 2) - (window.innerWidth / 2)) < 2,
            aboutOnLeft: about.right <= assets.left &&
                Math.abs(about.top - button.top) < 2,
            assetsBeforeAttribution: assets.right <= attribution.left &&
                Math.abs(assets.top - button.top) < 2,
            attributionBeforeForum: attribution.right <= button.left &&
                Math.abs(attribution.top - button.top) < 2
          };
        }""")
        colors = self.page.evaluate("""() => ({
          forum: getComputedStyle(document.querySelector("#forum-archive")).backgroundColor,
          play: getComputedStyle(document.querySelector("#solo-play button")).backgroundColor,
          about: getComputedStyle(document.querySelector("#about")).backgroundColor,
          assets: getComputedStyle(document.querySelector("#assets")).backgroundColor,
          attribution: getComputedStyle(document.querySelector("#attribution")).backgroundColor
        })""")
        self.assertTrue(position["belowPanel"])
        self.assertTrue(position["centered"])
        self.assertTrue(position["aboutOnLeft"])
        self.assertTrue(position["assetsBeforeAttribution"])
        self.assertTrue(position["attributionBeforeForum"])
        self.assertEqual(len({colors[name] for name in ("forum", "about", "assets", "attribution")}), 4, colors)
        self.page.evaluate("window.open = (...args) => { window.openArguments = args; }")
        button.click()
        self.assertEqual(self.page.evaluate("window.openArguments"),
                         ["/forum/", "_blank", "noopener,noreferrer"])
        self.page.get_by_role("button", name="Play solo").click()
        expect(self.page.locator("#world")).to_be_visible()
        position = self.page.evaluate("""() => {
          const arrows = document.querySelector("#map-controls").getBoundingClientRect();
          const navigation = document.querySelector(".forum-link").getBoundingClientRect();
          return {
            belowArrows: navigation.top >= arrows.bottom,
            belowWorld: navigation.top >= document.querySelector("#world").getBoundingClientRect().bottom
          };
        }""")
        self.assertTrue(position["belowArrows"], position)
        self.assertTrue(position["belowWorld"], position)

    def test_reset_saved_game_control_is_below_and_right_of_map(self):
        position = self.page.evaluate("""() => {
          const map = document.querySelector("#map").getBoundingClientRect();
          const controls = document.querySelector("#save-controls").getBoundingClientRect();
          const reset = document.querySelector("#reset-save").getBoundingClientRect();
          const movement = document.querySelector("#map-controls button").getBoundingClientRect();
          return {
            belowMap: controls.top >= map.bottom,
            alignedRight: Math.abs(reset.right - map.right) <= 2,
            rightAligned: getComputedStyle(document.querySelector("#save-controls")).justifyContent,
            sameRow: Math.abs(reset.top - movement.top) < 2
          };
        }""")
        self.assertTrue(position["belowMap"])
        self.assertTrue(position["alignedRight"], position)
        self.assertEqual(position["rightAligned"], "flex-end")
        self.assertTrue(position["sameRow"], position)

    def test_about_hover_overview_and_dismissal(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        button = self.page.get_by_role("button", name="About", exact=True)
        panel = self.page.get_by_role("region", name="About Quest RPG")
        expect(panel).to_be_hidden()
        expect(button).to_have_attribute("aria-controls", "about-panel")
        button.hover()
        expect(panel).to_be_visible()
        expect(button).to_have_attribute("aria-expanded", "true")
        expect(panel).to_contain_text("unofficial browser-native solo prototype")
        expect(panel).to_contain_text("No Quest server, account or password")
        expect(panel).to_contain_text("not across devices")
        expect(panel).to_contain_text("others remain provisional")
        expect(panel).to_contain_text("Inventory, equipment, trading and spells are not implemented")
        expect(panel).to_contain_text("requires the bundled game assets")
        panel.get_by_role("heading").hover()
        expect(panel).to_be_visible()
        self.page.mouse.move(4, 4)
        expect(panel).to_be_hidden()
        expect(button).to_have_attribute("aria-expanded", "false")

        button.click()
        self.page.mouse.move(4, 4)
        expect(panel).to_be_visible()
        button.click()
        expect(panel).to_be_hidden()
        self.page.mouse.move(4, 4)
        button.hover()
        panel.get_by_role("button", name="Close about").focus()
        self.page.mouse.move(4, 4)
        expect(panel).to_be_visible()
        button.focus()
        self.page.keyboard.press("Tab")
        self.page.keyboard.press("Tab")
        expect(panel).to_be_hidden()

    def test_header_popups_stay_in_viewport_during_solo_play(self):
        for width, height in ((1280, 720), (320, 720)):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": height})
                for name in ("about", "assets", "attribution"):
                    button = self.page.locator(f"#{name}")
                    panel = self.page.locator(f"#{name}-panel")
                    button.hover()
                    expect(panel).to_be_visible()
                    bounds = panel.bounding_box()
                    self.assertGreaterEqual(bounds["x"], 0, (name, bounds))
                    self.assertGreaterEqual(bounds["y"], 0, (name, bounds))
                    self.assertLessEqual(bounds["x"] + bounds["width"], width, (name, bounds))
                    self.assertLessEqual(bounds["y"] + bounds["height"], height, (name, bounds))
                    panel.get_by_role("button").last.hover()
                    expect(panel).to_be_visible()
                    self.page.mouse.move(1, 1)
                    expect(panel).to_be_hidden()

    def test_bottom_navigation_popups_open_above_buttons(self):
        for width, height in ((1280, 720), (320, 720)):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": height})
                self.page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
                for name in ("about", "assets", "attribution"):
                    button = self.page.locator(f"#{name}")
                    panel = self.page.locator(f"#{name}-panel")
                    button.hover()
                    expect(panel).to_be_visible()
                    bounds = panel.bounding_box()
                    button_bounds = button.bounding_box()
                    self.assertGreaterEqual(bounds["x"], 0, (name, bounds))
                    self.assertGreaterEqual(bounds["y"], 0, (name, bounds))
                    self.assertLessEqual(bounds["x"] + bounds["width"], width, (name, bounds))
                    self.assertLessEqual(bounds["y"] + bounds["height"], height, (name, bounds))
                    self.assertLessEqual(bounds["y"] + bounds["height"], button_bounds["y"] + 1)
                    panel.get_by_role("button").last.hover()
                    expect(panel).to_be_visible()
                    self.page.mouse.move(1, 1)
                    expect(panel).to_be_hidden()

    def test_pinned_popup_repositions_on_resize(self):
        self.page.set_viewport_size({"width": 1280, "height": 720})
        button = self.page.locator("#assets")
        panel = self.page.locator("#assets-panel")
        button.click()
        expect(panel).to_be_visible()
        bounds = panel.bounding_box()
        self.assertGreaterEqual(bounds["y"], 0)
        self.assertLessEqual(bounds["y"] + bounds["height"], 720)
        self.page.set_viewport_size({"width": 600, "height": 480})
        self.page.wait_for_function("""() => {
          const rect = document.querySelector("#assets-panel").getBoundingClientRect();
          return rect.left >= 0 && rect.top >= 0 &&
              rect.right <= innerWidth && rect.bottom <= innerHeight;
        }""")
        panel.locator("#monster-gallery summary").click()
        self.assertTrue(panel.evaluate("(element) => element.scrollHeight > element.clientHeight"))
        panel.get_by_role("button", name="Close assets").click()
        expect(panel).to_be_hidden()

    def test_about_keyboard_close_and_popup_switching(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        button = self.page.get_by_role("button", name="About", exact=True)
        panel = self.page.locator("#about-panel")
        button.focus()
        button.press("Enter")
        expect(panel).to_be_visible()
        self.page.keyboard.press("Tab")
        close = self.page.get_by_role("button", name="Close about")
        expect(close).to_be_focused()
        self.page.keyboard.press("Escape")
        expect(panel).to_be_hidden()
        expect(button).to_be_focused()
        expect(button).to_have_attribute("aria-expanded", "false")
        button.press("Space")
        self.page.keyboard.press("Tab")
        close.press("Enter")
        expect(panel).to_be_hidden()
        expect(button).to_be_focused()
        button.press("Enter")
        self.page.mouse.click(4, 4)
        expect(panel).to_be_hidden()

        button.click()
        self.page.get_by_role("button", name="Assets", exact=True).click()
        expect(panel).to_be_hidden()
        expect(self.page.locator("#assets-panel")).to_be_visible()
        button.click()
        expect(panel).to_be_visible()
        expect(self.page.locator("#assets-panel")).to_be_hidden()

    def test_about_touch_and_narrow_layout(self):
        context = self.browser.new_context(
            viewport={"width": 320, "height": 720}, is_mobile=True, has_touch=True)
        self.addCleanup(context.close)
        page = context.new_page()
        page.on("pageerror", lambda error: self.errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{self.server.server_port}/")
        button = page.get_by_role("button", name="About", exact=True)
        panel = page.locator("#about-panel")
        button.tap()
        expect(panel).to_be_visible()
        expect(button).to_have_attribute("aria-expanded", "true")
        bounds = page.evaluate("""() => {
          const panel = document.querySelector("#about-panel").getBoundingClientRect();
          const about = document.querySelector("#about").getBoundingClientRect();
          const forum = document.querySelector("#forum-archive").getBoundingClientRect();
          const assets = document.querySelector("#assets").getBoundingClientRect();
          const attribution = document.querySelector("#attribution").getBoundingClientRect();
          return {
            fits: panel.left >= 0 && panel.right <= innerWidth &&
                panel.top >= 0 && panel.bottom <= innerHeight,
            buttonsFit: [about, assets, forum, attribution].every(
                rect => rect.left >= 0 && rect.right <= innerWidth),
            noOverflow: document.documentElement.scrollWidth <= innerWidth
          };
        }""")
        self.assertTrue(all(bounds.values()), bounds)
        page.get_by_role("button", name="Close about").tap()
        expect(panel).to_be_hidden()
        expect(button).to_be_focused()
        button.tap()
        expect(panel).to_be_visible()
        button.tap()
        expect(panel).to_be_hidden()

    def test_assets_popup_contains_artwork_galleries(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        button = self.page.get_by_role("button", name="Assets", exact=True)
        panel = self.page.locator("#assets-panel")
        expect(panel).to_be_hidden()
        expect(self.page.locator("#monster-gallery")).to_be_hidden()
        expect(self.page.locator("#inventory")).to_be_hidden()
        expect(self.page.locator("#client-art-gallery")).to_be_hidden()

        button.click()
        expect(panel).to_be_visible()
        expect(button).to_have_attribute("aria-expanded", "true")
        expect(panel.locator("#monster-gallery")).to_be_visible()
        expect(panel.locator("#inventory")).to_be_visible()
        expect(panel.locator("#client-art-gallery")).to_be_visible()

        panel.locator("#monster-gallery summary").click()
        expect(panel.locator("#monster-gallery")).to_have_attribute("open", "")
        panel.locator("#inventory summary").click()
        expect(panel.locator("#inventory")).to_have_attribute("open", "")
        panel.locator("#client-art-gallery summary").click()
        expect(panel.locator("#client-art-gallery")).to_have_attribute("open", "")
        panel.get_by_role("button", name="Close assets").click()
        expect(panel).to_be_hidden()
        expect(button).to_be_focused()

    def test_assets_touch_and_narrow_layout(self):
        context = self.browser.new_context(
            viewport={"width": 320, "height": 720}, is_mobile=True, has_touch=True)
        self.addCleanup(context.close)
        page = context.new_page()
        page.on("pageerror", lambda error: self.errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{self.server.server_port}/")
        button = page.get_by_role("button", name="Assets", exact=True)
        panel = page.locator("#assets-panel")
        for name in ("About", "Assets", "Attribution", "Forum Archive"):
            expect(page.get_by_role("button", name=name, exact=True)).to_be_visible()
        button.tap()
        expect(panel).to_be_visible()
        expect(button).to_have_attribute("aria-expanded", "true")
        bounds = page.evaluate("""() => {
          const panel = document.querySelector("#assets-panel").getBoundingClientRect();
          const buttons = [...document.querySelectorAll(
              "#about, #assets, #forum-archive, #attribution")];
          const rectangles = buttons.map(button => button.getBoundingClientRect());
          return {
            fits: panel.left >= 0 && panel.right <= innerWidth &&
                panel.top >= 0 && panel.bottom <= innerHeight,
            ordered: buttons.map(button => button.id).join(",") ===
                "about,assets,attribution,forum-archive",
            visuallyOrdered: rectangles.every((rect, index) => {
              if (!index) return true;
              const previous = rectangles[index - 1];
              return rect.top > previous.top + 2 ||
                  (Math.abs(rect.top - previous.top) <= 2 && rect.left >= previous.right);
            }),
            buttonsFit: rectangles.every(rect => rect.left >= 0 && rect.right <= innerWidth),
            noOverflow: document.documentElement.scrollWidth <= innerWidth
          };
        }""")
        self.assertTrue(bounds["fits"], bounds)
        self.assertTrue(bounds["ordered"], bounds)
        self.assertTrue(bounds["visuallyOrdered"], bounds)
        self.assertTrue(bounds["buttonsFit"], bounds)
        self.assertTrue(bounds["noOverflow"], bounds)
        page.get_by_role("button", name="Close assets").tap()
        expect(panel).to_be_hidden()

    def test_attribution_popup_mouse_keyboard_and_touch(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        button = self.page.get_by_role("button", name="Attribution", exact=True)
        panel = self.page.get_by_role("region", name="Attribution & credits")
        expect(panel).to_be_hidden()
        button.hover()
        expect(panel).to_be_visible()
        expect(button).to_have_attribute("aria-expanded", "true")
        expect(panel).to_contain_text("I do not own the rights to Quest or its original assets.")
        expect(panel).to_contain_text("does not grant a license or permission to redistribute")
        self.page.mouse.move(4, 4)
        expect(panel).to_be_hidden()
        button.focus()
        button.press("Enter")
        expect(panel).to_be_visible()
        panel.get_by_role("button", name="Close credits").focus()
        self.page.keyboard.press("Escape")
        expect(panel).to_be_hidden()
        expect(button).to_be_focused()
        expect(button).to_have_attribute("aria-expanded", "false")
        self.page.get_by_role("button", name="Assets", exact=True).click()
        expect(self.page.locator("#assets-panel")).to_be_visible()
        button.click()
        expect(panel).to_be_visible()
        expect(self.page.locator("#assets-panel")).to_be_hidden()
        self.page.mouse.click(4, 4)
        expect(panel).to_be_hidden()

        context = self.browser.new_context(
            viewport={"width": 320, "height": 720}, is_mobile=True, has_touch=True)
        self.addCleanup(context.close)
        page = context.new_page()
        page.on("pageerror", lambda error: self.errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{self.server.server_port}/")
        page.get_by_role("button", name="Attribution", exact=True).tap()
        mobile_panel = page.locator("#attribution-panel")
        expect(mobile_panel).to_be_visible()
        bounds = mobile_panel.bounding_box()
        self.assertGreaterEqual(bounds["x"], 0)
        self.assertGreaterEqual(bounds["y"], 0)
        self.assertLessEqual(bounds["x"] + bounds["width"], 320)
        self.assertLessEqual(bounds["y"] + bounds["height"], 720)
        page.get_by_role("button", name="Close credits").tap()
        expect(mobile_panel).to_be_hidden()

    def test_homepage_seo_metadata_and_public_files(self):
        expect(self.page).to_have_title("Quest RPG - Browser Solo Prototype")
        expect(self.page.locator('meta[name="description"]')).to_have_attribute(
            "content",
            "Explore a browser-native solo prototype of Quest RPG, with Llirrem movement, local encounters and recovered combat rules.")
        expect(self.page.locator('link[rel="canonical"]')).to_have_attribute(
            "href", "https://quest-rpg.netlify.app/")
        expect(self.page.locator('meta[property="og:type"]')).to_have_attribute(
            "content", "website")
        expect(self.page.locator('meta[property="og:url"]')).to_have_attribute(
            "content", "https://quest-rpg.netlify.app/")
        expect(self.page.locator('meta[name="twitter:card"]')).to_have_attribute(
            "content", "summary")

        base = f"http://127.0.0.1:{self.server.server_port}"
        with urllib.request.urlopen(f"{base}/robots.txt") as response:
            robots = response.read().decode("utf-8")
        self.assertIn("Allow /", robots)
        self.assertIn(
            "Sitemap: https://quest-rpg.netlify.app/sitemap.xml",
            robots)

        with urllib.request.urlopen(f"{base}/sitemap.xml") as response:
            sitemap = response.read().decode("utf-8")
        self.assertIn(
            "<loc>https://quest-rpg.netlify.app/</loc>",
            sitemap)

    def test_homepage_is_solo_only(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        expect(self.page.locator("body")).not_to_contain_text("Local web prototype")
        expect(self.page.locator("body")).not_to_contain_text("Ready to play solo.")
        expect(self.page.locator("body")).not_to_contain_text("Browser-native solo Quest prototype.")
        expect(self.page.locator("body")).not_to_contain_text("Playing solo. Everything runs locally in this browser.")
        expect(self.page.locator("body")).not_to_contain_text("Progress saved in this browser.")
        expect(self.page.locator("body")).not_to_contain_text("This starting view approximates")
        expect(self.page.locator("body")).not_to_contain_text("Solo battles start only")
        expect(self.page.locator("#asset-status")).to_have_count(0)
        expect(self.page.locator("#play-modes")).to_be_visible()
        expect(self.page.locator("#play-modes")).to_contain_text("Solo play")
        expect(self.page.locator('input[name="nickname"]')).to_have_value("Quester")
        expect(self.page.locator("#play-modes")).not_to_contain_text("Connected play")
        expect(self.page.locator("#connect-online")).to_have_count(0)
        expect(self.page.locator("#account")).to_have_count(0)
        self.page.get_by_role("button", name="Play solo").click()
        expect(self.page.locator("#world")).to_be_visible()
        expect(self.page.locator("#status")).not_to_contain_text("Loading the web app's assets...")

    def test_homepage_content_is_vertically_centered(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        bounds = self.page.locator("main").bounding_box()
        viewport = self.page.viewport_size
        self.assertIsNotNone(bounds)
        self.assertIsNotNone(viewport)
        main_center = bounds["y"] + bounds["height"] / 2
        self.assertAlmostEqual(main_center, viewport["height"] / 2, delta=1)

    def test_homepage_solo_section_is_narrower(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        bounds = self.page.locator("#play-modes").bounding_box()
        viewport = self.page.viewport_size
        self.assertIsNotNone(bounds)
        self.assertIsNotNone(viewport)
        self.assertLessEqual(bounds["width"], 720)
        section_center = bounds["x"] + bounds["width"] / 2
        self.assertAlmostEqual(section_center, viewport["width"] / 2, delta=1)

    def test_homepage_header_aligns_with_solo_section(self):
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        for width in (1280, 375):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 900})
                header = self.page.locator("main > header").bounding_box()
                panel = self.page.locator("#play-modes").bounding_box()
                self.assertIsNotNone(header)
                self.assertIsNotNone(panel)
                self.assertAlmostEqual(header["x"], panel["x"], delta=1)
                self.assertAlmostEqual(header["width"], panel["width"], delta=1)

        self.page.set_viewport_size({"width": 1280, "height": 900})
        self.page.get_by_role("button", name="Play solo").click()
        expect(self.page.locator("#world")).to_be_visible()
        header = self.page.locator("main > header").bounding_box()
        world = self.page.locator("#world").bounding_box()
        self.assertIsNotNone(header)
        self.assertIsNotNone(world)
        self.assertAlmostEqual(header["x"], world["x"], delta=1)
        self.assertAlmostEqual(header["width"], world["width"], delta=1)

    def test_game_page_is_not_scrollable(self):
        for width, height in ((1280, 720), (375, 720), (320, 480)):
            with self.subTest(width=width, height=height):
                self.page.set_viewport_size({"width": width, "height": height})
                self.page.evaluate("localStorage.clear()")
                self.page.reload()
                layout = self.page.evaluate("""() => ({
                  horizontal: document.documentElement.scrollWidth > innerWidth,
                  vertical: document.documentElement.scrollHeight > innerHeight,
                  overflow: getComputedStyle(document.documentElement).overflow
                })""")
                self.assertFalse(layout["horizontal"], layout)
                self.assertFalse(layout["vertical"], layout)
                self.assertEqual(layout["overflow"], "hidden")

                self.page.get_by_role("button", name="Play solo").click()
                expect(self.page.locator("#world")).to_be_visible()
                layout = self.page.evaluate("""() => ({
                  horizontal: document.documentElement.scrollWidth > innerWidth,
                  vertical: document.documentElement.scrollHeight > innerHeight,
                  overflow: getComputedStyle(document.documentElement).overflow,
                  map: document.querySelector("#map").getBoundingClientRect().toJSON()
                })""")
                self.assertFalse(layout["horizontal"], layout)
                self.assertFalse(layout["vertical"], layout)
                self.assertEqual(layout["overflow"], "hidden")
                self.assertLessEqual(layout["map"]["right"], width)
                self.assertLessEqual(layout["map"]["bottom"], height + 1)

    def test_solo_viewport_uses_available_space_and_keeps_controls_usable(self):
        for width, height, minimum_map_width in (
                (1920, 1080, 1050), (1280, 720, 600), (1024, 768, 650),
                (375, 720, 340), (320, 480, 140), (667, 375, 250),
                (844, 390, 300)):
            with self.subTest(width=width, height=height):
                self.page.set_viewport_size({"width": width, "height": height})
                self.page.mouse.move(0, 0)
                self.page.wait_for_function("""() => {
                    const board = document.querySelector("#game-board");
                    const map = document.querySelector("#map").getBoundingClientRect();
                    const controls = document.querySelector("#game-controls");
                    const gap = parseFloat(getComputedStyle(controls).marginTop);
                    const available = Math.min(board.clientWidth,
                        (board.clientHeight - controls.getBoundingClientRect().height - gap - 2) * 544 / 384 + 2);
                    return Math.abs(map.width - available) < 2;
                }""")
                layout = self.page.evaluate("""() => {
                    const rect = el => el.getBoundingClientRect();
                    const map = document.querySelector("#map");
                    const controls = [...document.querySelectorAll(
                        "#map-controls button, #reset-save, .forum-link > .info-control > button, #forum-archive")];
                    const fits = el => {
                        const r = rect(el);
                        return r.width > 0 && r.height > 0 && r.left >= 0 && r.top >= 0 &&
                            r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1;
                    };
                    return {
                        map: rect(map).toJSON(),
                        stats: [...document.querySelectorAll("#stats dt, #stats dd")].every(fits),
                        controls: controls.every(el => {
                            const r = rect(el);
                            const hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
                            return fits(el) && (hit === el || el.contains(hit));
                        }),
                        scroll: document.documentElement.scrollWidth > innerWidth ||
                            document.documentElement.scrollHeight > innerHeight
                    };
                }""")
                print(f"viewport {width}x{height}: map "
                      f"{layout['map']['width']:.0f}x{layout['map']['height']:.0f}")
                self.assertGreaterEqual(layout["map"]["width"], minimum_map_width, layout)
                self.assertAlmostEqual((layout["map"]["width"] - 2) /
                                       (layout["map"]["height"] - 2), 544 / 384, delta=.01)
                self.assertTrue(layout["stats"], layout)
                self.assertTrue(layout["controls"], layout)
                self.assertFalse(layout["scroll"], layout)
                self.page.mouse.wheel(0, 400)
                self.page.evaluate("window.scrollTo(100, 100)")
                self.assertEqual(self.page.evaluate("[scrollX, scrollY]"), [0, 0])
                before = self.page.evaluate("[mapX, mapY]")
                self.page.get_by_role("button", name="Move left").click()
                self.assert_position(f"{before[0] - 1}, {before[1]}", "safe terrain")
                self.page.locator("#map").click()
                self.page.keyboard.press("ArrowRight")
                self.assert_position(f"{before[0]}, {before[1]}", "safe terrain")
                self.page.get_by_role("button", name="reset game", exact=True).click()
                dialog = self.page.get_by_role("dialog", name="Reset saved game?")
                expect(dialog).to_be_visible()
                dialog.get_by_role("button", name="Cancel").click()
                self.page.get_by_role("button", name="About", exact=True).click()
                expect(self.page.locator("#about-panel")).to_be_visible()
                self.page.keyboard.press("Escape")
                self.page.reload()
                expect(self.page.locator("#world")).to_be_visible()
                self.assert_position(f"{before[0]}, {before[1]}", "safe terrain")
                self.assertGreaterEqual(self.page.locator("#map").bounding_box()["width"],
                                        minimum_map_width)

    def test_character_stats_groups_use_available_width_compactly(self):
        values = (
            "#stat-level", "#stat-hp-value", "#stat-mp-value", "#stat-xp",
            "#stat-gold", "#stat-strength", "#stat-defense", "#stat-dexterity",
            "#stat-intelligence", "#skill-unarmed-value", "#skill-unarmed-progress",
            "#skill-dodge-value", "#skill-dodge-progress", "#skill-parry-value",
            "#skill-parry-progress",
        )
        for width, height in (
                (1280, 900), (1024, 900), (960, 900), (959, 900),
                (768, 900), (375, 900), (320, 900), (320, 480)):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": height})
                for selector in values:
                    value = self.page.locator(selector)
                    expect(value).to_be_visible()
                    self.assertTrue(value.inner_text().strip(), selector)
                bars = self.page.locator("#stats progress")
                self.assertEqual(bars.count(), 5)
                for bar in bars.all():
                    expect(bar).to_be_visible()

                layout = self.page.locator("#stats").evaluate("""stats => {
                    const rect = element => element.getBoundingClientRect();
                    const groups = [...stats.querySelectorAll(".stat-group")];
                    return {
                        height: rect(stats).height,
                        overflow: document.documentElement.scrollWidth > innerWidth,
                        groups: groups.map(group => ({
                            top: rect(group).top,
                            cards: [...group.querySelectorAll(".stat-card")].map(card => {
                                const bounds = rect(card);
                                const children = [...card.querySelectorAll("dt, dd, span, progress")];
                                return {
                                    top: bounds.top,
                                    labelLines: (() => {
                                        const range = document.createRange();
                                        range.selectNodeContents(card.querySelector("dt"));
                                        return range.getClientRects().length;
                                    })(),
                                    fits: bounds.left >= 0 && bounds.right <= innerWidth &&
                                        card.scrollWidth <= card.clientWidth + 1 &&
                                        card.scrollHeight <= card.clientHeight + 1 &&
                                        children.every(child => {
                                            const item = rect(child);
                                            return item.width > 0 && item.height > 0 &&
                                                item.left >= bounds.left - 1 &&
                                                item.right <= bounds.right + 1 &&
                                                item.top >= bounds.top - 1 &&
                                                item.bottom <= bounds.bottom + 1;
                                        })
                                };
                            })
                        }))
                    };
                }""")
                self.assertFalse(layout["overflow"], layout)
                self.assertEqual([len(group["cards"]) for group in layout["groups"]], [5, 4, 3])
                self.assertTrue(all(card["fits"] for group in layout["groups"]
                                    for card in group["cards"]), layout)
                if width >= 1024:
                    self.assertEqual(len({group["top"] for group in layout["groups"]}), 3, layout)
                    for group in layout["groups"]:
                        self.assertEqual(len({card["top"] for card in group["cards"]}), 1, layout)
                        self.assertTrue(all(card["labelLines"] == 1 for card in group["cards"]), layout)
                if width == 1280:
                    self.assertLessEqual(self.page.locator("#stats").bounding_box()["width"],
                                         240)

    def test_inventory_view_reports_unavailable_item_data(self):
        expect(self.page.locator("#world #inventory")).to_have_count(0)
        self.page.get_by_role("button", name="Assets", exact=True).click()
        inventory = self.page.locator("#inventory")
        expect(inventory.locator("ol")).not_to_be_visible()
        inventory.locator("summary").click()
        expect(inventory).to_contain_text("does not establish a universal capacity")
        expect(inventory.locator("ol li")).to_have_count(5)
        expect(inventory.locator("ol li")).to_have_text(
            ["Item data unavailable"] * 5)
        expect(inventory).to_contain_text(
            "Equipment data, item actions and effects are not implemented.")
        expect(inventory.locator("button")).to_have_count(0)
        self.assert_position("98, 101", "safe terrain")

    def assert_no_battle(self):
        expect(self.page.locator("#encounter")).not_to_be_visible()

    def restart_with_app_transform(self, *replacements):
        def transform(route):
            response = route.fetch()
            body = response.text()
            for source, replacement in replacements:
                self.assertIn(source, body)
                body = body.replace(source, replacement, 1)
            route.fulfill(response=response, body=body)

        self.page.route("**/app.js", transform)
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        self.page.get_by_role("button", name="Play solo").click()
        expect(self.page.locator("#world")).to_be_visible()
        self.assert_position("98, 101", "safe terrain")

    def move_to_encounter_terrain(self):
        self.page.evaluate("window.testRandomValue = 0.99")
        self.page.get_by_role("button", name="Move right").click()
        self.assert_position("99, 101", "encounter terrain")

    def test_reload_restores_battle_rewards_and_partial_allocation(self):
        self.move_to_encounter_terrain()
        self.page.wait_for_function("mapX === 99 && mapY === 101 && walking === null")
        self.page.evaluate("soloCharacter.experience = 28; saveSolo()")
        self.page.evaluate("requestEncounter()")
        self.page.get_by_role("button", name="Attack").click()
        expect(self.page.locator("#battle-message")).to_contain_text("Your turn")
        before = self.page.locator("#monster-hp").inner_text()
        self.page.reload()
        expect(self.page.locator("#encounter")).to_be_visible()
        self.assert_position("99, 101", "encounter terrain")
        expect(self.page.locator("#monster-hp")).to_have_text(before)
        self.page.get_by_role("button", name="Attack").click()
        expect(self.page.locator("#stat-allocation")).to_be_visible()
        self.page.get_by_role("button", name="Add STR point").click()
        stats = self.page.locator("#stats").inner_text()
        self.page.reload()
        expect(self.page.locator("#stat-allocation")).to_be_visible()
        expect(self.page.locator("#allocation-points")).to_contain_text("4 points remaining")
        self.assertEqual(self.page.locator("#stats").inner_text(), stats)
        for _ in range(2):
            self.page.get_by_role("button", name="Add STR point").click()
            self.page.get_by_role("button", name="Add DEF point").click()
        self.page.get_by_role("button", name="Apply five points").click()
        stats = self.page.locator("#stats").inner_text()
        self.page.reload()
        expect(self.page.locator("#world")).to_be_visible()
        self.assertEqual(self.page.locator("#stats").inner_text(), stats)
        expect(self.page.locator("#stat-allocation")).to_be_hidden()
        self.page.get_by_role("button", name="Leave Area").click()
        self.page.reload()
        expect(self.page.locator("#world")).to_be_visible()
        self.assertEqual(self.page.locator("#stats").inner_text(), stats)

    def test_corrupt_save_is_preserved_and_cannot_start_new_game(self):
        self.page.evaluate("localStorage.setItem('quest-solo-save-v1', '{broken')")
        self.page.reload()
        expect(self.page.locator("#save-status")).to_contain_text("not been replaced")
        expect(self.page.get_by_role("button", name="Play solo")).to_be_disabled()
        self.assertEqual(self.page.evaluate("localStorage.getItem('quest-solo-save-v1')"), "{broken")

    def test_reload_never_shows_homepage_while_restoring(self):
        self.context.add_init_script("""(() => {
            window.startupFrames = [];
            function sample() {
                const home = document.querySelector("#play-modes");
                const world = document.querySelector("#world");
                const controls = document.querySelector(".forum-link");
                const header = document.querySelector("main > header");
                const startup = document.querySelector("#startup-status");
                if (home && controls && world && header && startup && world.hidden) {
                    window.startupFrames.push({
                        home: home.getClientRects().length > 0,
                        controls: controls.getClientRects().length > 0,
                        header: header.getClientRects().length > 0,
                        startup: startup.getClientRects().length > 0
                    });
                }
                if (!world || world.hidden) requestAnimationFrame(sample);
            }
            requestAnimationFrame(sample);
        })()""")

        def delayed_app(route):
            time.sleep(0.5)
            route.fulfill(content_type="text/javascript", body=(WEB_DIR / "app.js").read_text())

        def delayed_map(route):
            time.sleep(0.5)
            asset = self.assets["llirrem.qmp"]
            route.fulfill(content_type=asset[0], body=asset[1])

        self.page.route("**/app.js", delayed_app)
        self.page.route("**/game-assets/llirrem.qmp", delayed_map)
        self.page.reload()
        expect(self.page.locator("#world")).to_be_visible()
        frames = self.page.evaluate("window.startupFrames")
        self.assertGreater(len(frames), 2)
        self.assertTrue(all(not any(frame.values()) for frame in frames), frames)
        expect(self.page.locator("#startup-status")).to_be_hidden()
        expect(self.page.locator("main > header")).to_be_visible()
        expect(self.page.locator(".forum-link")).to_be_visible()

    def test_failed_saved_game_restore_returns_to_homepage(self):
        self.page.route("**/game-assets/llirrem.qmp",
                        lambda route: route.fulfill(status=404, body=""))
        self.page.reload()
        expect(self.page.get_by_role("dialog", name="Unable to start solo play")).to_be_visible()
        expect(self.page.locator("#play-modes")).to_be_visible()
        expect(self.page.locator("#startup-status")).to_be_hidden()
        expect(self.page.locator("main > header")).to_be_visible()
        expect(self.page.locator(".forum-link")).to_be_visible()
        expect(self.page.get_by_role("button", name="Play solo")).to_be_disabled()

    def test_first_visit_keeps_startup_visible_before_app_loads(self):
        self.page.evaluate("localStorage.clear()")
        self.context.add_init_script("""(() => {
            window.startupFrames = [];
            function sample() {
                const header = document.querySelector("main > header");
                const startup = document.querySelector("#startup-status");
                if (header && startup && !startup.hidden) {
                    window.startupFrames.push(
                        header.getClientRects().length > 0 && startup.getClientRects().length > 0);
                }
                if (!startup || !startup.hidden) requestAnimationFrame(sample);
            }
            requestAnimationFrame(sample);
        })()""")
        def delayed_app(route):
            time.sleep(0.5)
            route.fulfill(content_type="text/javascript", body=(WEB_DIR / "app.js").read_text())

        self.page.route("**/app.js", delayed_app)
        self.page.reload()
        expect(self.page.get_by_role("button", name="Play solo")).to_be_visible()
        frames = self.page.evaluate("window.startupFrames")
        self.assertGreater(len(frames), 2)
        self.assertTrue(all(frames), frames)
        expect(self.page.locator("main > header")).to_be_visible()

    def test_unavailable_storage_shows_recovery(self):
        self.context.add_init_script("""(() => {
            Storage.prototype.getItem = () => { throw new DOMException("Denied", "SecurityError"); };
        })()""")
        self.page.reload()
        expect(self.page.locator("#save-status")).to_contain_text("storage may be unavailable")
        expect(self.page.locator("main > header")).to_be_visible()
        expect(self.page.locator("#play-modes")).to_be_visible()
        expect(self.page.get_by_role("button", name="reset game")).to_be_visible()

    def test_out_of_bounds_saved_position_shows_recovery(self):
        self.page.evaluate("""() => {
            const key = "quest-solo-save-v1";
            const save = JSON.parse(localStorage.getItem(key));
            save.position.x = 9999;
            localStorage.setItem(key, JSON.stringify(save));
        }""")
        self.page.reload()
        expect(self.page.locator("#save-status")).to_contain_text("not valid for this map")
        expect(self.page.locator("main > header")).to_be_visible()
        expect(self.page.locator("#play-modes")).to_be_visible()
        expect(self.page.locator("#world")).to_be_hidden()

    def test_failed_app_script_does_not_leave_startup_hidden(self):
        self.page.route("**/app.js", lambda route: route.abort())
        self.page.reload()
        expect(self.page.locator("main > header")).to_be_visible()
        expect(self.page.locator("#startup-status")).to_have_text(
            "Could not load the game. Reload to try again.")

    def test_map_controls_are_centered_below_map_and_blue(self):
        bounds = self.page.evaluate("""() => {
          const map = document.querySelector("#map").getBoundingClientRect();
          const controls = document.querySelector("#map-controls").getBoundingClientRect();
          const buttons = [...document.querySelectorAll("#map-controls button")];
          return {
            belowMap: controls.top >= map.bottom,
            centered: Math.abs((controls.left + controls.width / 2) -
                (map.left + map.width / 2)) < 2,
            colors: buttons.map((button) =>
              getComputedStyle(button).backgroundColor)
          };
        }""")
        self.assertTrue(bounds["belowMap"], bounds)
        self.assertTrue(bounds["centered"], bounds)
        self.assertEqual(bounds["colors"], ["rgb(74, 144, 226)"] * 4, bounds)

    def test_map_click_and_keyboard_focus_do_not_show_outline(self):
        map_canvas = self.page.locator("#map")
        map_canvas.click()
        expect(map_canvas).to_be_focused()
        self.assertEqual(
            map_canvas.evaluate("element => getComputedStyle(element).outlineStyle"),
            "none")
        self.page.keyboard.press("Tab")
        map_canvas.focus()
        self.assertEqual(
            map_canvas.evaluate("element => getComputedStyle(element).outlineStyle"),
            "none")

    def test_automatic_save_restores_the_saved_position_after_reload(self):
        expect(self.page.get_by_role("button", name="Save now")).to_have_count(0)
        expect(self.page.get_by_role("button", name="Load saved game")).to_have_count(0)
        self.page.get_by_role("button", name="Move left").click()
        self.page.wait_for_timeout(400)
        self.assert_position("97, 101", "safe terrain")
        saved = self.page.evaluate("""() =>
            JSON.parse(localStorage.getItem('quest-solo-save-v1')).position""")
        self.assertEqual(saved, {"x": 97, "y": 101})
        self.page.reload()
        expect(self.page.locator("#world")).to_be_visible()
        self.assert_position("97, 101", "safe terrain")

    def test_reset_save_requires_confirmation_and_returns_to_landing(self):
        reset_button = self.page.get_by_role("button", name="reset game")
        expect(reset_button).to_have_css("background-color", "rgb(200, 74, 74)")
        reset_button.click()
        dialog = self.page.get_by_role("dialog", name="Reset saved game?")
        expect(dialog).to_be_visible()
        dialog.get_by_role("button", name="Cancel").click()
        expect(dialog).to_be_hidden()
        self.page.get_by_role("button", name="reset game").click()
        dialog.get_by_role("button", name="reset game").click()
        expect(self.page.locator("#play-modes")).to_be_visible()
        self.assertIsNone(self.page.evaluate("localStorage.getItem('quest-solo-save-v1')"))

    def test_other_tab_change_stops_stale_saves(self):
        other = self.context.new_page()
        other.goto(f"http://127.0.0.1:{self.server.server_port}/")
        expect(other.locator("#world")).to_be_visible()
        self.move_to_encounter_terrain()
        expect(other.locator("#save-status")).to_contain_text("changed in another tab")
        other.get_by_role("button", name="Move left").click()
        self.page.reload()
        self.assert_position("99, 101", "encounter terrain")
        other.close()

    def test_storage_write_failure_is_visible(self):
        self.page.evaluate("""() => {
            Storage.prototype.setItem = () => { throw new Error("quota"); };
        }""")
        self.page.get_by_role("button", name="Move left").click()
        self.assert_position("97, 101", "safe terrain")
        expect(self.page.locator("#save-status")).to_contain_text("Could not save")

    def test_reload_during_enemy_turn_resumes_it_once(self):
        self.move_to_encounter_terrain()
        self.page.evaluate("requestEncounter()")
        self.page.evaluate("document.querySelector('#attack').click(); location.reload()")
        expect(self.page.locator("#encounter")).to_be_visible()
        expect(self.page.locator("#battle-message")).to_contain_text("Your turn")
        expect(self.page.locator("#battle-log")).to_contain_text("The Slime hits you")
        self.page.wait_for_timeout(650)
        self.assertEqual(self.page.locator("#battle-log").inner_text().count("The Slime hits you"), 1)

    def test_failed_map_load_does_not_replace_existing_save(self):
        saved = self.page.evaluate("localStorage.getItem('quest-solo-save-v1')")
        self.page.route("**/game-assets/llirrem.qmp", lambda route: route.abort())
        self.page.reload()
        popup = self.page.get_by_role("dialog", name="Unable to start solo play")
        expect(popup).to_be_visible()
        expect(popup.locator("#map-error-message")).to_contain_text("Could not load Llirrem")
        expect(self.page.locator("#status")).to_be_empty()
        expect(self.page.get_by_role("button", name="Play solo")).to_be_disabled()
        self.assertEqual(self.page.evaluate("localStorage.getItem('quest-solo-save-v1')"), saved)
        popup.get_by_role("button", name="Close").click()
        expect(self.page.get_by_role("textbox", name="Character name")).to_be_focused()
        self.assertEqual(self.page.evaluate("localStorage.getItem('quest-solo-save-v1')"), saved)

    def test_blocked_keyboard_and_button_do_not_move_or_draw(self):
        self.page.evaluate("window.testRandomValue = 0")
        self.page.keyboard.press("ArrowUp")
        self.page.get_by_role("button", name="Move up").click()
        self.page.wait_for_timeout(400)
        self.assert_position("98, 101", "safe terrain")
        self.assert_no_battle()
        self.assertEqual(self.page.evaluate("window.testRandomCalls"), 0)

    def test_map_edges_reject_keyboard_and_button_without_encounters(self):
        for x, y, key, button in (
            (0, 101, "ArrowLeft", "Move left"),
            (179, 101, "ArrowRight", "Move right"),
            (98, 0, "ArrowUp", "Move up"),
            (98, 179, "ArrowDown", "Move down"),
        ):
            self.page.evaluate("""([x, y]) => {
                mapX = x; mapY = y; viewX = x; viewY = y;
                drawMap(); updateEncounterButton();
            }""", [x, y])
            self.page.evaluate("window.testRandomCalls = 0; window.testRandomValue = 0")
            self.page.keyboard.press(key)
            self.page.get_by_role("button", name=button).click()
            self.page.wait_for_timeout(400)
            self.assert_position(f"{x}, {y}", "safe terrain")
            self.assert_no_battle()
            self.assertEqual(self.page.evaluate("window.testRandomCalls"), 0)

    def test_safe_and_eligible_terrain_and_manual_encounter(self):
        self.page.get_by_role("button", name="Move left").click()
        self.assert_position("97, 101", "safe terrain")
        self.assertEqual(self.page.evaluate("window.testRandomCalls"), 0)

        self.page.keyboard.press("ArrowRight")
        self.assert_position("98, 101", "safe terrain")
        self.assertEqual(self.page.evaluate("window.testRandomCalls"), 0)
        self.page.evaluate("window.testRandomValue = 1 / 90")
        self.page.keyboard.press("ArrowRight")
        self.assert_position("99, 101", "encounter terrain")
        self.assertEqual(self.page.evaluate("window.testRandomCalls"), 1)
        self.assert_no_battle()

        self.page.get_by_role("button", name="Move up").click()
        self.page.wait_for_timeout(400)
        self.assert_position("99, 101", "encounter terrain")
        self.assertEqual(self.page.evaluate("window.testRandomCalls"), 1)
        self.assert_no_battle()
        self.page.evaluate("requestEncounter()")
        expect(self.page.locator("#encounter")).to_be_visible()
        expect(self.page.locator("#battle-message")).to_contain_text("Your turn")

    def test_recovered_counter_lifecycle_preserves_tick_priority(self):
        result = self.page.evaluate("""() => {
            const counters = createBattleEffectCounters();
            applyBattleEffectCounter(counters, 'attackRecordDelay', 2);
            applyBattleEffectCounter(counters, 'secondaryDelay', 2);
            const first = tickBattleEffectCounters(counters, 3);
            applyBattleEffectCounter(counters, 'attackRecordDelay', 1);
            const second = tickBattleEffectCounters(counters, 4);
            const third = tickBattleEffectCounters(counters, 5);
            const fourth = tickBattleEffectCounters(counters, 6);
            const fifth = tickBattleEffectCounters(counters, 9);
            let rejectsZero = false;
            try { tickBattleEffectCounters(counters, 0); }
            catch (error) { rejectsZero = error instanceof RangeError; }
            return { first, second, third, fourth, fifth, rejectsZero, counters };
        }""")
        self.assertEqual(result, {
            "first": True, "second": True, "third": False,
            "fourth": True, "fifth": True, "rejectsZero": True,
            "counters": {"attackRecordDelay": 0, "secondaryDelay": 0},
        })
        self.page.get_by_role("button", name="Move right").click()
        self.assert_position("99, 101", "encounter terrain")
        self.page.evaluate("requestEncounter()")
        expect(self.page.locator("#encounter")).to_be_visible()
        self.assertEqual(self.page.evaluate("soloBattle.effectCounters"),
                         {"attackRecordDelay": 0, "secondaryDelay": 0})

    def test_active_counter_restores_without_duplication(self):
        self.page.get_by_role("button", name="Move right").click()
        self.assert_position("99, 101", "encounter terrain")
        self.page.evaluate("""() => {
            requestEncounter();
            applyBattleEffectCounter(soloBattle.effectCounters, 'attackRecordDelay', 3);
            applyBattleEffectCounter(soloBattle.effectCounters, 'attackRecordDelay', 2);
            saveSolo();
        }""")
        self.page.reload()
        expect(self.page.locator("#encounter")).to_be_visible()
        self.assertEqual(self.page.evaluate("soloBattle.effectCounters"),
                         {"attackRecordDelay": 2, "secondaryDelay": 0})
        self.page.evaluate("""() => {
            applyBattleEffectCounter(soloBattle.effectCounters, 'attackRecordDelay', 3);
            finishBattle('defeat');
        }""")
        self.assertEqual(self.page.evaluate("soloBattle.effectCounters"),
                         {"attackRecordDelay": 0, "secondaryDelay": 0})

    def test_successful_eligible_step_can_start_automatic_encounter(self):
        self.page.evaluate("window.testRandomValue = 1 / 90 - 0.000001")
        self.page.get_by_role("button", name="Move right").click()
        self.assert_position("99, 101", "encounter terrain")
        expect(self.page.locator("#encounter")).to_be_visible()
        expect(self.page.locator("#battle-message")).to_contain_text("Your turn")

    def test_solo_starter_and_slime_use_documented_fixture_values(self):
        expect(self.page.get_by_role("heading", name="Resources")).to_be_visible()
        expect(self.page.get_by_role("heading", name="Attributes")).to_be_visible()
        expect(self.page.get_by_role("heading", name="Skills")).to_be_visible()
        expect(self.page.locator("#stat-level")).to_have_text("1")
        expect(self.page.locator("#stat-hp-value")).to_have_text("23 / 23")
        expect(self.page.locator("#stat-mp-value")).to_have_text("0 / 23")
        self.assertEqual(
            self.page.locator("#stat-hp-bar").evaluate("(bar) => [bar.value, bar.max]"),
            [23, 23])
        self.assertEqual(
            self.page.locator("#stat-mp-bar").evaluate("(bar) => [bar.value, bar.max]"),
            [0, 23])
        expect(self.page.locator("#stat-xp")).to_have_text("0 / 32")
        expect(self.page.locator("#stat-gold")).to_have_text("0")
        for attribute in ("strength", "defense", "dexterity", "intelligence"):
            expect(self.page.locator(f"#stat-{attribute}")).to_have_text("1")
        expect(self.page.locator("#skill-unarmed-value")).to_have_text("1.0")
        expect(self.page.locator("#skill-dodge-progress")).to_have_text("0 / 18.0")
        expect(self.page.locator("#skill-parry-progress")).to_have_text("0 / 18.0")

        self.page.set_viewport_size({"width": 320, "height": 720})
        layout = self.page.evaluate("""() => ({
          noHorizontalOverflow: document.documentElement.scrollWidth <= innerWidth,
          allCardsFit: [...document.querySelectorAll(".stat-card")].every((card) =>
            card.getBoundingClientRect().left >= 0 &&
            card.getBoundingClientRect().right <= innerWidth)
        })""")
        self.assertTrue(layout["noHorizontalOverflow"], layout)
        self.assertTrue(layout["allCardsFit"], layout)
        self.move_to_encounter_terrain()
        self.page.evaluate("requestEncounter()")
        expect(self.page.locator("#encounter")).to_be_visible()
        expect(self.page.locator("#monster-name")).to_have_text("Slime")
        expect(self.page.locator("#monster-hp")).to_have_text("HP: 5 / 5")
        expect(self.page.locator("#battle-rules")).to_contain_text(
            "Starter HP 23/23, MP 0/23")
        expect(self.page.locator("#battle-rules")).to_contain_text(
            "Slime HP 5/power 1")

    def test_solo_combat_rejects_extra_actions_and_cancels_pending_turn(self):
        self.page.evaluate("window.testRandomValue = 0.99")
        self.move_to_encounter_terrain()
        self.page.evaluate("requestEncounter()")

        attack = self.page.get_by_role("button", name="Attack")
        attack.click()
        expect(attack).to_be_disabled()
        attack.evaluate("(button) => button.click()")
        expect(self.page.locator("#battle-log")).to_contain_text(
            "You hit the Slime for")

        self.page.keyboard.press("Escape")
        expect(self.page.locator("#encounter")).not_to_be_visible()
        self.page.wait_for_timeout(650)
        expect(self.page.locator("#battle-log")).not_to_contain_text(
            "The Slime hits you")

    def test_solo_rewards_use_the_selected_enemy_record_values(self):
        self.restart_with_app_transform(
            ("hp: 5,", "hp: 8,"),
            ("power: 1,", "power: 7,"))
        self.move_to_encounter_terrain()
        self.page.evaluate("requestEncounter()")
        expect(self.page.locator("#monster-hp")).to_have_text("HP: 8 / 8")
        expect(self.page.locator("#battle-rules")).to_contain_text("Slime HP 8/power 7")

        for turn in range(3):
            self.page.get_by_role("button", name="Attack").click()
            if turn == 0:
                expect(self.page.locator("#battle-log")).to_contain_text(
                    "The Slime hits you for 3 HP.")
            if turn < 2:
                expect(self.page.locator("#battle-message")).to_contain_text("Your turn")

        expect(self.page.locator("#battle-message")).to_contain_text("Slime defeated")
        expect(self.page.locator("#stat-xp")).to_have_text("3 / 32")
        expect(self.page.locator("#stat-gold")).to_have_text("3")
        hp = self.page.evaluate("playerHealth.current")
        expect(self.page.locator("#stat-hp-value")).to_have_text(f"{hp} / 23")
        self.assertEqual(
            self.page.locator("#stat-hp-bar").evaluate("(bar) => [bar.value, bar.max]"),
            [hp, 23])

    def test_unsupported_solo_enemy_is_reported_without_slime_fallback(self):
        self.restart_with_app_transform(
            ("const enemy = SUPPORTED_SOLO_ENEMIES.slime;",
             "const enemy = null;"))
        self.move_to_encounter_terrain()
        self.page.evaluate("requestEncounter()")
        expect(self.page.locator("#encounter")).to_be_visible()
        expect(self.page.locator("#battle-message")).to_have_text(
            "No supported enemy is available for this encounter.")
        expect(self.page.locator("#monster-name")).to_have_text("Unknown enemy")
        expect(self.page.locator("#monster-hp")).to_be_empty()
        expect(self.page.locator("#attack")).to_be_disabled()

    def test_verified_entrance_pauses_play_and_returns_to_entrance(self):
        self.page.evaluate("window.testRandomValue = 0.99")
        self.page.get_by_role("button", name="Move right").click()
        self.assert_position("99, 101", "encounter terrain")
        random_calls_before_entry = self.page.evaluate("window.testRandomCalls")

        self.page.get_by_role("button", name="Move right").click()
        location = self.page.locator("#solo-location")
        expect(location).to_be_visible()
        expect(self.page.locator("#location-name")).to_have_text("Mining")
        expect(self.page.locator("#location-position")).to_have_text(
            "Destination: The Mines. Native exit: The Mines (-426, -1447). "
            "Browser return mapping unresolved; placeholder: 100, 101.")
        expect(self.page.locator("#location-transition")).to_have_text(
            "Transition open: movement and encounters are paused.")
        self.assertEqual(
            self.page.evaluate("window.testRandomCalls"), random_calls_before_entry)

        self.page.keyboard.press("ArrowLeft")
        self.page.locator("#enter-location").evaluate("(button) => button.click()")
        expect(location).to_be_visible()
        expect(self.page.locator("#location-name")).to_have_text("Mining")
        self.assertEqual(
            self.page.evaluate("window.testRandomCalls"), random_calls_before_entry)

        self.page.get_by_role("button", name="Return to map").click()
        expect(location).not_to_be_visible()
        self.assert_position("100, 101", "safe terrain")

        self.page.get_by_role("button", name="Move left").click()
        self.assert_position("99, 101", "encounter terrain")
        self.assertEqual(
            self.page.evaluate("window.testRandomCalls"), random_calls_before_entry + 1)

    def test_armory_categories_keep_unrecovered_trading_unavailable(self):
        stats_before = self.page.locator("#stats").inner_text()
        self.page.get_by_role("button", name="Move left").click()
        self.assert_position("97, 101", "safe terrain")
        self.page.get_by_role("button", name="Move left").click()
        expect(self.page.locator("#solo-location")).to_be_visible()
        expect(self.page.locator("#location-name")).to_have_text("Armory")
        expect(self.page.locator("#location-position")).to_have_text(
            "Destination: Armory service view. Native exit target unresolved. "
            "Browser return position: 96, 101.")
        expect(self.page.locator("#armory")).to_be_visible()
        category = self.page.get_by_label("Stock category")
        self.assertEqual(category.locator("option").evaluate_all(
            "(options) => options.map(option => option.value)"), [
                "armor", "bows", "staves", "swordsaxes", "bluntweapons",
                "claws", "daggers", "spears", "thrownweapons", "potions"])
        for value, label in [("armor", "Armor"), ("potions", "Potions"),
                             ("swordsaxes", "Swords and axes")]:
            category.select_option(value)
            expect(self.page.locator("#armory-stock-status")).to_have_text(
                f"{label} stock is unavailable: no recovered solo catalog or prices.")
            expect(self.page.get_by_role("button", name="Buy", exact=True)).to_be_disabled()
            expect(self.page.get_by_role("button", name="Sell", exact=True)).to_be_disabled()
        expect(self.page.get_by_label("Quantity", exact=True)).to_be_disabled()
        self.page.keyboard.press("ArrowRight")
        self.assertEqual(self.page.locator("#stats").inner_text(), stats_before)

        self.page.get_by_role("button", name="Return to map").click()
        self.assert_position("96, 101", "safe terrain")
        self.page.get_by_role("button", name="Open Armory").click()
        expect(category).to_have_value("armor")
        self.page.keyboard.press("Escape")
        self.assert_position("96, 101", "safe terrain")
        for position, terrain in [("97, 101", "safe terrain"),
                                  ("98, 101", "safe terrain"),
                                  ("99, 101", "encounter terrain")]:
            self.page.get_by_role("button", name="Move right").click()
            self.assert_position(position, terrain)
        self.page.get_by_role("button", name="Move right").click()
        expect(self.page.locator("#location-name")).to_have_text("Mining")
        expect(self.page.locator("#armory")).to_be_hidden()
        self.assertEqual(self.page.locator("#stats").inner_text(), stats_before)

    def test_chest_tiles_do_not_expose_actions_in_region_four(self):
        self.page.get_by_role("button", name="Move left").click()
        self.assert_position("97, 101", "safe terrain")
        self.page.get_by_role("button", name="Move up").click()
        self.assert_position("97, 100", "safe terrain")
        for x in (97, 96):
            with self.subTest(x=x):
                self.assert_position(f"{x}, 100", "safe terrain")
                expect(self.page.locator("#location-entry")).to_be_hidden()
                expect(self.page.locator("#enter-location")).to_be_hidden()
                if x == 97:
                    self.page.get_by_role("button", name="Move left").click()
                    self.assert_position("96, 100", "safe terrain")
        self.page.get_by_role("button", name="Move right").click()
        self.page.get_by_role("button", name="Move down").click()
        self.assert_position("97, 101", "safe terrain")

    def test_pictured_chest_requires_both_position_and_tile(self):
        self.page.evaluate("""() => {
            mapX = viewX = 101; mapY = viewY = 90;
            worldMap.tiles[91 * worldMap.width + 101] = 4;
            drawMap(); updateEncounterButton();
        }""")
        self.page.keyboard.press("ArrowDown")
        self.assert_position("101, 91", "safe terrain")
        expect(self.page.locator("#solo-location")).not_to_be_visible()
        expect(self.page.locator("#location-entry")).to_be_hidden()

    def test_defensive_skill_progress_increases_in_action_order_and_persists(self):
        self.move_to_encounter_terrain()
        zero_roll = self.page.evaluate("""() => {
          const roundEven = (value) => {
            const lower = Math.floor(value);
            const fraction = value - lower;
            if (fraction === 0.5) return lower % 2 === 0 ? lower : lower + 1;
            return fraction < 0.5 ? lower : lower + 1;
          };
          const value = ((1 + 1) / (1 * 0.85)) ** 0.6;
          const ratio = Math.fround(roundEven(value * 1000) / 1000);
          const minimum = roundEven(-ratio * 10);
          const maximum = roundEven(Math.abs(2.5 - ratio) * 1000);
          return (0.25 - minimum) / (maximum - minimum + 1);
        }""")
        event = [0.99, 0, zero_roll, 0]
        self.page.evaluate(
            "(values) => window.testRandomValues.push(...values)",
            [0.99, 0.99, *event, *event, 0.99, 0.99, *event, *event])

        for encounter in range(2):
            self.page.evaluate("requestEncounter()")
            expect(self.page.locator("#battle-message")).to_contain_text("Your turn")
            for attempt in range(2):
                self.page.get_by_role("button", name="Flee").click()
                expect(self.page.locator("#battle-message")).to_contain_text(
                    "Your turn", timeout=5000)
            if encounter == 0:
                self.page.get_by_role("button", name="Flee").click()
                expect(self.page.locator("#encounter")).not_to_be_visible()

        expect(self.page.locator("#skill-dodge-value")).to_have_text("0.4")
        expect(self.page.locator("#skill-dodge-progress")).to_have_text("26 / 27.7")
        expect(self.page.locator("#skill-parry-value")).to_have_text("0.2")
        expect(self.page.locator("#skill-parry-progress")).to_have_text("20 / 22.5")
        log = self.page.locator("#battle-log").inner_text()
        self.assertLess(log.index("Dodge skill increased to 0.2"),
                        log.index("You dodge the Slime's attack."))
        self.assertIn("Dodge skill increased to 0.4", log)

        self.page.reload()
        expect(self.page.locator("#world")).to_be_visible()
        expect(self.page.locator("#skill-dodge-value")).to_have_text("0.4")
        expect(self.page.locator("#skill-dodge-progress")).to_have_text("26 / 27.7")
        expect(self.page.locator("#skill-parry-value")).to_have_text("0.2")
        expect(self.page.locator("#skill-parry-progress")).to_have_text("20 / 22.5")

    def test_legacy_solo_save_defaults_missing_skill_counters(self):
        saved = self.page.evaluate("""() => {
          const key = "quest-solo-save-v1";
          const value = JSON.parse(localStorage.getItem(key));
          delete value.character.skillProgress;
          localStorage.setItem(key, JSON.stringify(value));
        }""")
        self.assertIsNone(saved)
        self.page.reload()
        expect(self.page.locator("#world")).to_be_visible()
        expect(self.page.locator("#skill-unarmed-value")).to_have_text("1.0")
        expect(self.page.locator("#skill-unarmed-progress")).to_have_text("0 / 48.0")
        expect(self.page.locator("#skill-dodge-value")).to_have_text("0.0")
        expect(self.page.locator("#skill-dodge-progress")).to_have_text("0 / 18.0")
        expect(self.page.locator("#skill-parry-value")).to_have_text("0.0")
        expect(self.page.locator("#skill-parry-progress")).to_have_text("0 / 18.0")


if __name__ == "__main__":
    unittest.main()
