#!/usr/bin/env python3
"""Serve the local browser client and bridge WebSockets to the local Quest server."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from aiohttp import WSMsgType, web

from quest_registration_server import INVERT, MAX_FRAME, TERMINATOR, encode

HOST = "127.0.0.1"
WEB_ROOT = Path(__file__).resolve().parent.parent / "web"
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "application/javascript"),
    "/style.css": ("style.css", "text/css"),
}
GAME_ASSETS = {
    "/game-assets/llirrem.qmp": ("maps/llirrem.qmp", "application/octet-stream"),
    "/game-assets/standard2.bmp": ("graphics/standard2.bmp", "image/bmp"),
}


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
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or not 1024 <= args.quest_port <= 65535:
        parser.error("ports must be between 1024 and 65535")
    if args.assets_dir is not None:
        args.assets_dir = args.assets_dir.resolve()
        for filename, _ in GAME_ASSETS.values():
            if not (args.assets_dir / filename).is_file():
                parser.error(f"--assets-dir is missing {filename}")
    app = web.Application(client_max_size=4096)
    app["web_port"] = args.port
    app["quest_port"] = args.quest_port
    app["assets_dir"] = args.assets_dir
    for path in ASSETS:
        app.router.add_get(path, asset)
    for path in GAME_ASSETS:
        app.router.add_get(path, game_asset)
    app.router.add_get("/ws", websocket)
    web.run_app(app, host=HOST, port=args.port, access_log=None)


if __name__ == "__main__":
    main()
