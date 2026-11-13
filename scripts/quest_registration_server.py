#!/usr/bin/env python3
"""Serve Quest 4.4.1 registration and login over loopback."""

from __future__ import annotations

import argparse
from contextlib import closing
from getpass import GetPassWarning, getpass
import hashlib
import hmac
from pathlib import Path
import re
import secrets
import socketserver
import sqlite3
import warnings

LOOPBACK = "127.0.0.1"
VERSION = "90:@%441=!*"
TERMINATOR = 0xA9 ^ 0xFF
INVERT = bytes.maketrans(bytes(range(256)), bytes(reversed(range(256))))
MAX_FRAME = 1024
PASSWORD_ITERATIONS = 600_000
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


def password_digest(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


class CharacterStore:
    def __init__(self, path: Path):
        self.connection = sqlite3.connect(path)
        self.connection.execute("PRAGMA foreign_keys = ON")
        with self.connection:
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS characters (
                    nickname TEXT PRIMARY KEY COLLATE NOCASE,
                    gender TEXT NOT NULL,
                    race TEXT NOT NULL
                )
            """)

            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS character_passwords (
                    nickname TEXT PRIMARY KEY COLLATE NOCASE
                        REFERENCES characters(nickname) ON DELETE CASCADE,
                    salt BLOB NOT NULL,
                    iterations INTEGER NOT NULL,
                    digest BLOB NOT NULL
                )
            """)

    def set_password(self, nickname: str, password: str) -> None:
        salt = secrets.token_bytes(16)
        digest = password_digest(password, salt, PASSWORD_ITERATIONS)
        with self.connection:
            self.connection.execute("""
                INSERT INTO character_passwords VALUES (?, ?, ?, ?)
                ON CONFLICT(nickname) DO UPDATE
                SET salt = excluded.salt, iterations = excluded.iterations, digest = excluded.digest
            """, (nickname, salt, PASSWORD_ITERATIONS, digest))

    def authenticate(self, nickname: str, password: str) -> bool:
        row = self.connection.execute("""
            SELECT p.salt, p.iterations, p.digest
            FROM character_passwords p JOIN characters c USING (nickname)
            WHERE p.nickname = ?
        """, (nickname,)).fetchone()
        if row is None:
            return False
        salt, iterations, digest = row
        return hmac.compare_digest(password_digest(password, salt, iterations), digest)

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
        elif command == "88":
            self.login(payload)
        else:
            print("Received an unsupported client message (payload omitted).", flush=True)

    def login(self, payload: str) -> None:
        nickname, separator, rest = payload.partition(":")
        password, _, _computer_name = rest.partition(":")
        accepted = bool(separator and 1 <= len(password) <= 12
                        and self.server.characters.authenticate(nickname, password))
        self.request.sendall(encode("correct_login" if accepted else "incorrect_login"))
        print("Local sign-in accepted." if accepted else "Local sign-in rejected.", flush=True)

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


def set_local_password(database: Path, nickname: str) -> None:
    uri = database.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        row = connection.execute(
            "SELECT 1 FROM characters WHERE nickname = ?", (nickname,)
        ).fetchone()
        if row is None:
            raise ValueError("No registered character with that nickname.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        password = getpass("New Quest password (8 to 12 letters or digits): ")
        if not re.fullmatch(r"[A-Za-z0-9]{8,12}", password):
            raise ValueError("Use 8 to 12 letters or digits.")
        if getpass("Confirm Quest password: ") != password:
            raise ValueError("Passwords did not match.")
    store = CharacterStore(database)
    try:
        store.set_password(nickname, password)
    finally:
        store.close()
    print("Local password saved.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=16161, help="loopback TCP port (default 16161)")
    parser.add_argument("--database", type=Path, required=True, help="local SQLite character database")
    parser.add_argument("--set-password", metavar="NICKNAME", help="set a local password for an existing character")
    parser.add_argument("--apply", action="store_true", help="enable the listener or apply the password change")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("--port must be between 1024 and 65535")
    if not args.database.parent.is_dir() or (args.database.exists() and not args.database.is_file()):
        parser.error("--database must be a file in an existing directory")
    if args.set_password is not None:
        if not args.database.is_file():
            parser.error("--set-password requires an existing character database")
        if not args.apply:
            print("Dry run. Add --apply to set the character's local password.")
            return 0
        try:
            set_local_password(args.database, args.set_password)
        except (ValueError, OSError, sqlite3.Error, EOFError, GetPassWarning) as error:
            parser.exit(1, f"Could not set local password: {error}\n")
        except KeyboardInterrupt:
            return 130
        return 0

    print(f"Quest registration and login on {LOOPBACK}:{args.port}, SQLite database {args.database}", flush=True)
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
