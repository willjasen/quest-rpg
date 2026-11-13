#!/usr/bin/env python3
"""Preview or install the archived Quest Monster Pack into an existing client."""

import argparse
import hashlib
from pathlib import Path
import re
import tempfile
import zipfile


PACK_SHA256 = "2208b43ad9342895508c5a367a674a40c5ab3f4f09b9a98ed19c4bfaecf51d84"
PACK_SIZE = 774_650
PORTRAIT = re.compile(r"graphics/monsters/(level[1-8])/([^/\\:\x00-\x1f]+\.jpg)", re.I)


def install(archive: Path, quest_dir: Path, apply: bool) -> None:
    graphics = quest_dir / "graphics"
    target = graphics / "monsters"
    if not (quest_dir / "client.exe").is_file() or not graphics.is_dir() or graphics.is_symlink():
        raise ValueError("Quest directory must contain client.exe and a graphics directory.")

    with archive.open("rb") as source:
        if hashlib.sha256(source.read(PACK_SIZE + 1)).hexdigest() != PACK_SHA256:
            raise ValueError("ZIP does not match the archived Monster Pack.")
        source.seek(0)
        with zipfile.ZipFile(source) as pack:
            portraits = {}
            for entry in pack.infolist():
                if entry.is_dir():
                    continue
                match = PORTRAIT.fullmatch(entry.filename)
                if not match:
                    raise ValueError(f"Unexpected archive member: {entry.filename!r}")
                data = pack.read(entry)
                if not data.startswith(b"\xff\xd8\xff") or not data.endswith(b"\xff\xd9"):
                    raise ValueError(f"Invalid JPEG: {entry.filename!r}")
                portraits[match.groups()] = data

    if target.is_symlink():
        raise ValueError("The monster directory is a symlink.")
    if target.exists():
        if target.is_dir() and all(
            not (target / level).is_symlink()
            and not (path := target / level / name).is_symlink()
            and path.is_file()
            and path.read_bytes() == data
            for (level, name), data in portraits.items()
        ):
            print(f"All {len(portraits)} archived portraits are already installed in {target}.")
            return
        raise ValueError("A different monster directory already exists; it was left untouched.")
    if not apply:
        print(f"Would install {len(portraits)} portraits in {target}. Add --apply to install.")
        return

    with tempfile.TemporaryDirectory(prefix=".quest-monsters-", dir=graphics) as temp:
        staging = Path(temp) / "monsters"
        for (level, name), data in portraits.items():
            path = staging / level / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        if target.exists() or target.is_symlink():
            raise ValueError("Monster directory appeared during installation; it was left untouched.")
        staging.rename(target)
    print(f"Installed {len(portraits)} portraits in {target}.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="archived monsterpack.zip")
    parser.add_argument("quest_dir", type=Path, help="folder containing Quest's client.exe")
    parser.add_argument("--apply", action="store_true", help="install the verified portraits")
    args = parser.parse_args()
    try:
        install(args.archive, args.quest_dir, args.apply)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Could not install Monster Pack: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
