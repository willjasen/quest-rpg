#!/usr/bin/env python3
"""Serve the local browser client and bridge WebSockets to the local Quest server."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
import re
import struct
import subprocess

from aiohttp import WSMsgType, web
import pefile

from quest_registration_server import INVERT, MAX_FRAME, TERMINATOR, encode
from serve_forum import Archive, THEME_HASH, build_search, forum_response

HOST = "127.0.0.1"
WEB_ROOT = Path(__file__).resolve().parent.parent / "web"
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "application/javascript"),
    "/style.css": ("style.css", "text/css"),
    "/robots.txt": ("robots.txt", "text/plain"),
    "/sitemap.xml": ("sitemap.xml", "application/xml"),
    "/game-assets/client-resources/bitmaps.json":
        ("game-assets/client-resources/bitmaps.json", "application/json"),
    "/game-assets/maps/manifest.json": ("game-assets/maps/manifest.json", "application/json"),
    "/game-assets/music/manifest.json": ("game-assets/music/manifest.json", "application/json"),
}
GAME_ASSETS = {
    "/game-assets/llirrem.qmp": ("maps/llirrem.qmp", "application/octet-stream"),
    "/game-assets/maps/PKmap.qmp": ("PKmap.qmp", "application/octet-stream"),
    "/game-assets/maps/Rothar.qmp": ("Rothar.qmp", "application/octet-stream"),
    "/game-assets/maps/dungeon.qmp": ("dungeon.qmp", "application/octet-stream"),
    "/game-assets/maps/noslin.qmp": ("noslin.qmp", "application/octet-stream"),
    "/game-assets/maps/velgrad.qmp": ("velgrad.qmp", "application/octet-stream"),
    "/game-assets/standard2.bmp": ("graphics/standard2.bmp", "image/bmp"),
    "/game-assets/slime.jpg": ("graphics/monsters/level1/Slime.jpg", "image/jpeg"),
    "/game-assets/music/NormalBattle.mid": ("NormalBattle.mid", "audio/midi"),
    "/game-assets/music/Field.mid": ("Field.mid", "audio/midi"),
    "/game-assets/music/Llirrem.mid": ("Llirrem.mid", "audio/midi"),
    "/game-assets/music/CottagesBarracks.mid": ("CottagesBarracks.mid", "audio/midi"),
    "/game-assets/music/Mines.mid": ("Mines.mid", "audio/midi"),
    "/game-assets/music/PiggysPub.mid": ("PiggysPub.mid", "audio/midi"),
    "/game-assets/music/PvPBattle.mid": ("PvPBattle.mid", "audio/midi"),
    "/game-assets/music/Witch.mid": ("Witch.mid", "audio/midi"),
}
REQUIRED_GAME_ASSETS = ("/game-assets/llirrem.qmp", "/game-assets/standard2.bmp")
CLIENT_ART_ASSETS = (
    "back.jpg", "boat.jpg", "corpse.bmp", "corpsemask.bmp", "dock.jpg", "dock_main.jpg",
    "dungeon.bmp", "fish1.jpg", "fish2.jpg", "fish3.jpg", "fish4.jpg", "fish5.jpg",
    "login.jpg", "maplay.jpg", "next.jpg", "plot.jpg", "shop.jpg", "splash.jpg",
    "submit.jpg", "witch.jpg",
)


def sprite_sheet(path: Path) -> bytes:
    if path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("client.exe is too large")
    pe = pefile.PE(str(path), fast_load=True)
    try:
        pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_RESOURCE"]])
        resources = pe.DIRECTORY_ENTRY_RESOURCE.entries
        bitmap = next(item for item in resources if item.id == 2)
        sheet = next(item for item in bitmap.directory.entries if item.id == 264)
        entry = sheet.directory.entries[0].data.struct
        expected = 3168 * 256 * 3
        if entry.Size != 40 + expected:
            raise ValueError("unsupported sprite bitmap size")
        data = pe.get_data(entry.OffsetToData, entry.Size)
        if len(data) < 40:
            raise ValueError("sprite bitmap header is incomplete")
        header_size, width, height, planes, bits, compression, size = struct.unpack_from("<IiiHHII", data)
        if (header_size != 40 or width != 3168 or height != 256 or planes != 1
                or bits != 24 or compression != 0 or size != expected or len(data) != 40 + expected):
            raise ValueError("unsupported sprite bitmap format")
        return struct.pack("<2sIHHI", b"BM", len(data) + 14, 0, 0, 54) + data
    finally:
        pe.close()


async def asset(request: web.Request) -> web.Response:
    filename, content_type = ASSETS[request.path]
    return web.Response(
        body=(WEB_ROOT / filename).read_bytes(),
        content_type=content_type,
        headers={
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; "
            f"connect-src 'self' ws://{HOST}:{request.app['web_port']}; "
            "base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
            "X-Content-Type-Options": "nosniff",
        },
    )


async def game_asset(request: web.Request) -> web.FileResponse:
    directory = request.app["assets_dir"]
    if directory is None:
        raise web.HTTPNotFound(text="Start the gateway with --assets-dir pointing to the installed Quest folder.")
    filename, content_type = GAME_ASSETS[request.path]
    return web.FileResponse(directory / filename, headers={
        "Content-Type": content_type,
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    })


async def sprite_asset(request: web.Request) -> web.Response:
    sprite = request.app["sprite_sheet"]
    if sprite is None:
        raise web.HTTPNotFound(text="The installed Quest client.exe is needed for character sprites.")
    return web.Response(body=sprite, content_type="image/bmp", headers={
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    })


async def monster_asset(request: web.Request) -> web.FileResponse:
    relative = Path(request.match_info["tail"])
    if (relative.is_absolute() or ".." in relative.parts or
            not (relative.name == "manifest.json" or
                 (len(relative.parts) == 2 and relative.parts[0] in {f"level{i}" for i in range(1, 9)}
                  and relative.suffix.lower() == ".jpg"))):
        raise web.HTTPNotFound()
    path = WEB_ROOT / "game-assets" / "monsters" / relative
    if path.is_symlink() or not path.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(path, headers={
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    })


async def client_art_asset(request: web.Request) -> web.FileResponse:
    relative = Path(request.match_info["tail"])
    if not (relative.name == "manifest.json" or
            (len(relative.parts) == 1 and relative.name in CLIENT_ART_ASSETS)):
        raise web.HTTPNotFound()
    path = WEB_ROOT / "game-assets" / "client-art" / relative
    if path.is_symlink() or not path.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(path, headers={
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    })


async def client_bitmap_asset(request: web.Request) -> web.FileResponse:
    relative = Path(request.match_info["tail"])
    if (len(relative.parts) != 1 or
            not re.fullmatch(r"resource-[0-9]+\.bmp", relative.name)):
        raise web.HTTPNotFound()
    path = WEB_ROOT / "game-assets" / "client-resources" / "bitmaps" / relative
    if path.is_symlink() or not path.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(path, headers={
        "Cache-Control": "no-store",
        "Content-Type": "image/bmp",
        "X-Content-Type-Options": "nosniff",
    })


async def forum_asset(request: web.Request) -> web.Response:
    archive = request.app["forum_archive"]
    if archive is None:
        raise web.HTTPNotFound(text="Start the gateway with --forum-dir pointing to wayback-downloads.")
    body, content_type, status, location = forum_response(
        archive, request.app["forum_assets"], request.path_qs)
    if location:
        raise web.HTTPFound(location)
    scripts = ("'self' 'wasm-unsafe-eval' " if request.path == "/forum/topics" else "") + f"'sha256-{THEME_HASH}'"
    return web.Response(body=body, status=status, headers={
        "Content-Type": content_type,
        "Cache-Control": "no-store",
        "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                                   f"script-src {scripts}; form-action 'self'; base-uri 'none'",
        "X-Content-Type-Options": "nosniff",
    })


async def websocket(request: web.Request) -> web.WebSocketResponse:
    authority = f"{HOST}:{request.app['web_port']}"
    if request.host != authority or request.headers.get("Origin") != f"http://{authority}":
        raise web.HTTPForbidden(text="Open the client from its loopback URL.")

    ws = web.WebSocketResponse(max_msg_size=4096, heartbeat=30)
    await ws.prepare(request)
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(HOST, request.app["quest_port"]), timeout=5
        )
    except (OSError, asyncio.TimeoutError):
        await ws.send_json({"error": "Cannot connect to the local Quest server."})
        await ws.close()
        return ws

    async def receive_quest() -> None:
        pending = bytearray()
        while chunk := await reader.read(4096):
            pending.extend(chunk)
            while (end := pending.find(TERMINATOR)) >= 0:
                if end > MAX_FRAME:
                    raise ValueError("Quest server sent an oversized frame")
                frame = bytes(pending[:end]).translate(INVERT).decode("cp1252", errors="replace")
                del pending[:end + 1]
                await ws.send_json({"frame": frame})
            if len(pending) > MAX_FRAME:
                raise ValueError("Quest server sent an oversized frame")

    async def receive_browser() -> None:
        async for message in ws:
            if message.type != WSMsgType.TEXT:
                if message.type == WSMsgType.ERROR:
                    break
                await ws.close(code=1003, message=b"Text frames required")
                break
            text = message.data
            try:
                raw = text.encode("cp1252")
            except UnicodeEncodeError:
                await ws.send_json({"error": "Quest supports only Windows-1252 characters."})
                continue
            if (not raw or len(raw) > MAX_FRAME or b"\xa9" in raw
                    or any(byte < 32 or byte == 127 for byte in raw)):
                await ws.send_json({"error": "Message contains invalid characters or is too long."})
                continue
            writer.write(encode(text))
            await writer.drain()

    tasks = [asyncio.create_task(receive_quest()), asyncio.create_task(receive_browser())]
    try:
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        for task in done:
            task.result()
    except (OSError, ValueError) as error:
        print(f"Web gateway connection ended: {error}", flush=True)
        if not ws.closed:
            await ws.send_json({"error": "The connection to the Quest server was interrupted."})
    finally:
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        writer.close()
        try:
            await writer.wait_closed()
        except OSError:
            pass
        await ws.close()
    return ws


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8080, help="loopback web port (default 8080)")
    parser.add_argument("--quest-port", type=int, default=16161, help="loopback Quest port (default 16161)")
    parser.add_argument("--assets-dir", type=Path, help="installed Quest directory containing maps and graphics")
    parser.add_argument("--forum-dir", type=Path, help="local wayback-downloads directory to serve under /forum")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or not 1024 <= args.quest_port <= 65535:
        parser.error("ports must be between 1024 and 65535")
    if args.assets_dir is not None:
        args.assets_dir = args.assets_dir.resolve()
        for key in REQUIRED_GAME_ASSETS:
            filename, _ = GAME_ASSETS[key]
            if not (args.assets_dir / filename).is_file():
                parser.error(f"--assets-dir is missing {filename}")
    sprites = None
    if args.assets_dir is not None and (client := args.assets_dir / "client.exe").is_file():
        try:
            sprites = sprite_sheet(client)
        except (OSError, ValueError, pefile.PEFormatError, AttributeError, IndexError, StopIteration, struct.error) as error:
            parser.error(f"cannot load character sprites from client.exe: {error}")
    app = web.Application(client_max_size=4096)
    app["web_port"] = args.port
    app["quest_port"] = args.quest_port
    app["assets_dir"] = args.assets_dir
    app["sprite_sheet"] = sprites
    archive = None
    forum_assets = {}
    if args.forum_dir is not None:
        forum_dir = args.forum_dir.resolve()
        if not (forum_dir / "latest/www.questrpg.org/forum/index.html").is_file():
            parser.error("--forum-dir must contain latest/www.questrpg.org/forum/index.html")
        archive = Archive(forum_dir)
        try:
            forum_assets = build_search(archive)
        except (OSError, subprocess.CalledProcessError) as error:
            parser.error(f"cannot build forum search; check docfind on PATH: {error}")
    app["forum_archive"] = archive
    app["forum_assets"] = forum_assets
    for path in ASSETS:
        app.router.add_get(path, asset)
    for path in GAME_ASSETS:
        app.router.add_get(path, game_asset)
    app.router.add_get("/game-assets/sprites.bmp", sprite_asset)
    app.router.add_get("/game-assets/monsters/{tail:.*}", monster_asset)
    app.router.add_get("/game-assets/client-art/{tail:.*}", client_art_asset)
    app.router.add_get("/game-assets/client-resources/bitmaps/{tail:.*}", client_bitmap_asset)
    app.router.add_get("/ws", websocket)
    app.router.add_get("/forum", forum_asset)
    app.router.add_get("/forum/{tail:.*}", forum_asset)
    web.run_app(app, host=HOST, port=args.port, access_log=None)


if __name__ == "__main__":
    main()
