#!/usr/bin/env python3
"""Package the browser app and installed Quest assets for static solo play."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import struct

import pefile

from quest_web_gateway import (
    ASSETS, CLIENT_ART_ASSETS, GAME_ASSETS, REQUIRED_GAME_ASSETS, WEB_ROOT, sprite_sheet,
)
from package_forum_static import forum_files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets-dir", type=Path, required=True, help="installed Quest directory")
    parser.add_argument("--forum-dir", type=Path, required=True, help="local wayback-downloads directory")
    parser.add_argument("--output-dir", type=Path, required=True, help="new static package directory")
    parser.add_argument("--apply", action="store_true", help="write the package (default: preview)")
    args = parser.parse_args()
    source = args.assets_dir.resolve()
    output = args.output_dir.resolve()
    if output.exists():
        parser.error("--output-dir must not already exist; existing files are never overwritten")

    files: dict[str, bytes] = {}
    try:
        for filename, _ in ASSETS.values():
            files[filename] = (WEB_ROOT / filename).read_bytes()
        monster_root = WEB_ROOT / "game-assets" / "monsters"
        for path in sorted(monster_root.rglob("*")):
            if path.is_dir():
                continue
            relative = path.relative_to(monster_root)
            if path.is_symlink() or not (relative.name == "manifest.json" or
                                         (relative.parent.name in {f"level{i}" for i in range(1, 9)}
                                          and relative.suffix.lower() == ".jpg")):
                raise ValueError(f"unsupported monster asset path: {relative}")
            files[path.relative_to(WEB_ROOT).as_posix()] = path.read_bytes()
        catalog = json.loads(files["game-assets/monsters/manifest.json"])
        portrait_sources = {entry["src"] for entry in catalog["portraits"]}
        packaged_portraits = {
            "./" + name for name in files
            if name.startswith("game-assets/monsters/level") and name.lower().endswith(".jpg")
        }
        if len(portrait_sources) != 144 or portrait_sources != packaged_portraits:
            raise ValueError("monster portrait catalog does not match the packaged files")
        client_art_root = WEB_ROOT / "game-assets" / "client-art"
        for path in sorted(client_art_root.iterdir()):
            if path.is_dir() or path.is_symlink() or not (
                path.name == "manifest.json" or path.name in CLIENT_ART_ASSETS
            ):
                raise ValueError(f"unsupported client artwork path: {path.name}")
            files[path.relative_to(WEB_ROOT).as_posix()] = path.read_bytes()
        artwork_catalog = json.loads(files["game-assets/client-art/manifest.json"])
        artwork_sources = {entry["src"] for entry in artwork_catalog["artwork"]}
        packaged_artwork = {"./game-assets/client-art/" + name for name in CLIENT_ART_ASSETS}
        if len(artwork_sources) != len(CLIENT_ART_ASSETS) or artwork_sources != packaged_artwork:
            raise ValueError("client artwork catalog does not match the packaged files")
        resource_root = WEB_ROOT / "game-assets" / "client-resources"
        for path in sorted(resource_root.rglob("*")):
            if path.is_dir():
                continue
            relative = path.relative_to(resource_root)
            allowed = (relative.as_posix() == "bitmaps.json" or
                       (relative.parent.as_posix() == "bitmaps" and
                        re.fullmatch(r"resource-[0-9]+\.bmp", relative.name)))
            if path.is_symlink() or not allowed:
                raise ValueError(f"unsupported client resource path: {relative}")
            files[path.relative_to(WEB_ROOT).as_posix()] = path.read_bytes()
        bitmap_catalog = json.loads(files["game-assets/client-resources/bitmaps.json"])
        bitmap_sources = {entry["src"] for entry in bitmap_catalog["bitmaps"]}
        packaged_bitmaps = {
            "./" + name for name in files
            if name.startswith("game-assets/client-resources/bitmaps/resource-")
            and name.endswith(".bmp")
        }
        if len(bitmap_sources) != 238 or bitmap_sources != packaged_bitmaps:
            raise ValueError("embedded bitmap catalog does not match the packaged files")
        for route, (filename, _) in GAME_ASSETS.items():
            path = source / filename
            if not path.is_file() and route not in REQUIRED_GAME_ASSETS:
                print(f"Optional asset absent: {filename}")
                continue
            files[route.lstrip("/")] = path.read_bytes()
        for catalog_path, key, expected_count, route_prefix in (
            ("game-assets/maps/manifest.json", "maps", 5, "/game-assets/maps/"),
            ("game-assets/music/manifest.json", "tracks", 8, "/game-assets/music/"),
        ):
            catalog = json.loads(files[catalog_path])
            sources = {entry["src"] for entry in catalog[key]}
            expected_sources = {
                "./" + route.lstrip("/") for route in GAME_ASSETS
                if route.startswith(route_prefix)
            }
            if len(sources) != expected_count or sources != expected_sources:
                raise ValueError(f"{key} catalog does not match the packaged files")
        client = source / "client.exe"
        if client.is_file():
            files["game-assets/sprites.bmp"] = sprite_sheet(client)
        else:
            print("Optional client.exe absent; the browser will report missing artwork and use a marker.")
        files.update(forum_files(args.forum_dir))
    except (OSError, ValueError, pefile.PEFormatError, AttributeError, IndexError, StopIteration, struct.error) as error:
        parser.error(f"cannot read installed assets: {error}")

    print(f"{'Writing' if args.apply else 'Previewing'} static package: {output}")
    for filename, data in files.items():
        if not filename.startswith("forum/"):
            print(f"  {filename}: {len(data)} bytes")
    forum_count = sum(name.startswith("forum/") for name in files)
    print(f"  forum/: {forum_count} files")
    if not args.apply:
        print("Add --apply to write. No Quest server or gateway is needed to play solo.")
        return
    try:
        output.mkdir(parents=True)
        for filename, data in files.items():
            destination = output / filename
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(data)
    except OSError as error:
        parser.error(f"cannot write package (partial output may remain): {error}")
    print("Package ready for static HTTP hosting. Keep original assets out of Git and private unless redistribution is authorized.")


if __name__ == "__main__":
    main()
