#!/usr/bin/env python3
"""Serve Quest 4.4.1 registration over loopback and save characters locally."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import socketserver
import sqlite3

LOOPBACK = "127.0.0.1"
VERSION = "90:@%441=!*"
TERMINATOR = 0xA9 ^ 0xFF
INVERT = bytes.maketrans(bytes(range(256)), bytes(reversed(range(256))))
MAX_FRAME = 1024
RACES = {
    "Torthan": ("Fire Mastery", "Bow Mastery"),
    "Galin": ("Water Mastery", "Lightning Mastery"),
    "Wiban": ("Shadow Mastery",),
    "Half-Orc": ("Slash Mastery", "Crush Mastery"),
    "Elf": ("Bow Mastery", "Earth Mastery"),
    "Ogre": ("Crush Mastery", "Parry Mastery"),
    "Human": ("Holy Mastery", "Shadow Mastery"),
    "Soham": ("Throw Mastery", "Slash Mastery"),
    "Halfling": ("Stab Mastery", "Dodge Mastery"),
    "Dwarf": ("Mining", "Crush Mastery"),
}


def encode(message: str) -> bytes:
    return message.encode("ascii").translate(INVERT) + bytes([TERMINATOR])


def race_preview(race: str) -> str:
    # Local preview values. The original server's stats are still unknown.
    # The client consumes one unused field before each pair of stats.
    fields = ["0", "3", "3", "23", "0", "3", "23", "0", "3"]
    for skill in RACES[race]:
        fields.extend((skill, "1"))
    return ":".join(["125", *fields])


class CharacterStore:
    def __init__(self, path: Path):
        self.connection = sqlite3.connect(path)
        with self.connection:
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS characters (
                    nickname TEXT PRIMARY KEY COLLATE NOCASE,
                    gender TEXT NOT NULL,
                    race TEXT NOT NULL
                )
            """)

    def create(self, nickname: str, gender: str, race: str) -> bool:
        with self.connection:
            result = self.connection.execute(
                "INSERT INTO characters VALUES (?, ?, ?) ON CONFLICT(nickname) DO NOTHING",
                (nickname, gender, race),
            )
        return result.rowcount == 1

    def close(self) -> None:
        self.connection.close()


class RegistrationServer(socketserver.TCPServer):
    allow_reuse_address = True

    def __init__(self, port: int, database: Path):
        super().__init__((LOOPBACK, port), RegistrationHandler)
        try:
            self.characters = CharacterStore(database)
        except BaseException:
            self.server_close()
            raise


class RegistrationHandler(socketserver.BaseRequestHandler):
    server: RegistrationServer

    def handle(self) -> None:
        pending = bytearray()
        accepted = False
        try:
            while chunk := self.request.recv(4096):
                pending.extend(chunk)
                while (end := pending.find(TERMINATOR)) >= 0:
                    if end > MAX_FRAME:
                        return
                    frame = bytes(pending[:end]).translate(INVERT)
                    del pending[: end + 1]
                    if not accepted:
                        if frame != VERSION.encode("ascii"):
                            self.request.sendall(encode("91:0"))
                            return
                        self.request.sendall(encode("91:1"))
                        accepted = True
                        print("Accepted Quest 4.4.1 version request.", flush=True)
                    else:
                        self.dispatch(frame.decode("cp1252", errors="replace"))
                if len(pending) > MAX_FRAME:
                    return
        except (ConnectionError, TimeoutError):
            return

    def dispatch(self, frame: str) -> None:
        command, _, payload = frame.partition(":")
        if command == "125" and payload in RACES:
            self.request.sendall(encode(race_preview(payload)))
            print("Replied to race preview request (125).", flush=True)
        elif command == "29":
            self.register(payload)
        else:
            print("Received an unsupported client message (payload omitted).", flush=True)

    def register(self, payload: str) -> None:
        fields = payload.split(":")
        if len(fields) != 4:
            print("Rejected malformed registration (29).", flush=True)
            self.request.sendall(encode("93:2"))
            return
        nickname, _email, gender, race = fields
        if (not re.fullmatch(r"[A-Za-z0-9 _-]{3,20}", nickname)
                or nickname != nickname.strip() or nickname.casefold() == "server"
                or gender not in ("Female", "Male") or race not in RACES):
            print("Rejected invalid nickname, gender, or race (29).", flush=True)
            return
        if self.server.characters.create(nickname, gender, race):
            self.request.sendall(encode("newuser_success"))
            print("Saved a local character and sent registration success.", flush=True)
        else:
            self.request.sendall(encode("93:0"))
            print("Rejected duplicate nickname.", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=16161, help="loopback TCP port (default 16161)")
    parser.add_argument("--database", type=Path, required=True, help="local SQLite character database")
    parser.add_argument("--apply", action="store_true", help="open the listener and allow database writes")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("--port must be between 1024 and 65535")
    if not args.database.parent.is_dir() or (args.database.exists() and not args.database.is_file()):
        parser.error("--database must be a file in an existing directory")
    print(f"Quest registration on {LOOPBACK}:{args.port}, SQLite database {args.database}", flush=True)
    if not args.apply:
        print("Dry run. Use --apply to open the listener and enable local registration.")
        return 0

    try:
        with RegistrationServer(args.port, args.database) as server:
            print("Listening for one local Quest client. Use a placeholder .invalid email.", flush=True)
            try:
                server.serve_forever()
            finally:
                server.characters.close()
    except KeyboardInterrupt:
        return 0
    except (OSError, sqlite3.Error) as error:
        parser.exit(1, f"Could not serve local registration: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
