#!/usr/bin/env python3
"""Package the browser app and installed Quest assets for static solo play."""

from __future__ import annotations

import argparse
from pathlib import Path
import struct

import pefile

from quest_web_gateway import ASSETS, GAME_ASSETS, REQUIRED_GAME_ASSETS, WEB_ROOT, sprite_sheet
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
        for route, (filename, _) in GAME_ASSETS.items():
            path = source / filename
            if not path.is_file() and route not in REQUIRED_GAME_ASSETS:
                print(f"Optional asset absent: {filename}; battle controls still work without a portrait.")
                continue
            files[route.lstrip("/")] = path.read_bytes()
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
