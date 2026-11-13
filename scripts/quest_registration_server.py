#!/usr/bin/env python3
"""Serve Quest 4.4.1 registration, login, world data, and chat over loopback."""

from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime, timezone
from getpass import GetPassWarning, getpass
import hashlib
import hmac
from pathlib import Path
import re
import secrets
import socket
import socketserver
import sqlite3
import threading
import warnings

LOOPBACK = "127.0.0.1"
VERSION = "90:@%441=!*"
TERMINATOR = 0xA9 ^ 0xFF
INVERT = bytes.maketrans(bytes(range(256)), bytes(reversed(range(256))))
MAX_FRAME = 1024
MAX_CHAT_MESSAGE = 512
PASSWORD_ITERATIONS = 600_000
WORLD_REQUESTS = {"lbp", "otbag", "load_motd", "getweather", "spritenum"}
OBSERVED_UNIMPLEMENTED_REQUESTS = {
    "lc": "probable clan-list request",
    "corpselist": "corpse-list request (response schema unresolved)",
    "quit": "observed exit message (effect unresolved)",
}
STARTER_SPRITE = "spritenum:1"
# Local encounter values, not recovered from the original server.
# 23 reads name, current HP, max HP, a second label, and the item variant.
# Variant 0 leaves both optional monster item records empty.
STARTER_ENCOUNTER = "23:Slime:5:5:Local encounter:0:"


def log(message: str) -> None:
    """Write one UTC-timestamped server log line."""
    timestamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    print(f"{timestamp} {message}", flush=True)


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
    return message.encode("cp1252", errors="replace").translate(INVERT) + bytes([TERMINATOR])


def race_preview(race: str) -> str:
    # Local preview values. The original server's stats are still unknown.
    # The client consumes one unused field before each pair of stats.
    fields = ["0", "3", "3", "23", "0", "3", "23", "0", "3"]
    for skill in RACES[race]:
        fields.extend((skill, "1"))
    return ":".join(["125", *fields])


def password_digest(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


def starter_travelbag(nickname: str) -> str:
    """Build the full character record read by Quest 4.4.1 at 0x483BB0."""
    # Equipment records contain a name, a number, two strings and seven numbers.
    empty_equipment = ["", "0", "", "", *["0"] * 7]
    fields = [
        nickname,
        "0",    # Deaths
        "0",    # Experience
        "23",   # Maximum HP
        "23",   # Current HP
        "0",    # Gold
        *empty_equipment,  # Weapon
        *empty_equipment,  # Armor
        "1",    # Level
        "0",    # Battles
        "0",    # Wins
        "0",    # Additional numeric character field
        *empty_equipment,  # Flask
        "3", "3", "3", "3",  # Defense, dexterity, strength, intelligence
        "0",    # Player kills
        "23", "23",  # Current and maximum MP
        *["0", "0"] * 15,  # Skill values and counters
        "0",    # Tournament status
    ]
    return ":".join(["travelbag", *fields, ""])


class CharacterStore:
    def __init__(self, path: Path):
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.RLock()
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
        with self.lock, self.connection:
            self.connection.execute("""
                INSERT INTO character_passwords VALUES (?, ?, ?, ?)
                ON CONFLICT(nickname) DO UPDATE
                SET salt = excluded.salt, iterations = excluded.iterations, digest = excluded.digest
            """, (nickname, salt, PASSWORD_ITERATIONS, digest))

    def authenticate(self, nickname: str, password: str) -> bool:
        with self.lock:
            row = self.connection.execute("""
                SELECT p.salt, p.iterations, p.digest
                FROM character_passwords p JOIN characters c USING (nickname)
                WHERE p.nickname = ?
            """, (nickname,)).fetchone()
        if row is None:
            return False
        salt, iterations, digest = row
        return hmac.compare_digest(password_digest(password, salt, iterations), digest)

    def character(self, nickname: str) -> tuple[str, str, str] | None:
        with self.lock:
            return self.connection.execute(
                "SELECT nickname, gender, race FROM characters WHERE nickname = ?", (nickname,)
            ).fetchone()

    def create(self, nickname: str, gender: str, race: str) -> bool:
        with self.lock, self.connection:
            result = self.connection.execute(
                "INSERT INTO characters VALUES (?, ?, ?) ON CONFLICT(nickname) DO NOTHING",
                (nickname, gender, race),
            )
        return result.rowcount == 1

    def close(self) -> None:
        self.connection.close()


class RegistrationServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, host: str, port: int, database: Path):
        super().__init__((host, port), RegistrationHandler)
        self.chat_clients: dict[socket.socket, threading.Lock] = {}
        self.chat_clients_lock = threading.Lock()
        try:
            self.characters = CharacterStore(database)
        except BaseException:
            self.server_close()
            raise

    def add_chat_client(self, client: socket.socket) -> None:
        with self.chat_clients_lock:
            self.chat_clients.setdefault(client, threading.Lock())

    def remove_chat_client(self, client: socket.socket) -> None:
        with self.chat_clients_lock:
            self.chat_clients.pop(client, None)

    def broadcast_chat(self, sender: socket.socket, nickname: str, message: str) -> None:
        frame = encode(f"1:{nickname}:{message}")
        with self.chat_clients_lock:
            recipients = [(client, lock) for client, lock in self.chat_clients.items()
                          if client is not sender]
        for client, lock in recipients:
            try:
                with lock:
                    client.sendall(frame)
            except OSError:
                self.remove_chat_client(client)


class RegistrationHandler(socketserver.BaseRequestHandler):
    server: RegistrationServer
    character: tuple[str, str, str] | None = None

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
                        log("Accepted Quest 4.4.1 version request.")
                    else:
                        self.dispatch(frame.decode("cp1252", errors="replace"))
                if len(pending) > MAX_FRAME:
                    return
        except (ConnectionError, TimeoutError):
            return
        finally:
            self.server.remove_chat_client(self.request)

    def dispatch(self, frame: str) -> None:
        command, _, payload = frame.partition(":")
        if command == "125" and payload in RACES:
            self.request.sendall(encode(race_preview(payload)))
            log("Replied to race preview request (125).")
        elif command == "29":
            self.register(payload)
        elif command == "88":
            self.login(payload)
        elif command == "1" and self.character is not None:
            self.chat(payload)
        elif command in WORLD_REQUESTS and self.character is not None:
            self.world_reply(command)
        elif command == "95" and self.character is not None:
            level, separator, distance = payload.partition(":")
            level_value = level.strip()
            distance_value = distance.strip()
            if not re.fullmatch(r"-?[0-9]{1,5}", level_value):
                level_value = "<invalid>"
            if not re.fullmatch(r"-?[0-9]{1,5}", distance_value):
                distance_value = "<invalid>"
            log(f"Received encounter request (95): level={level_value}, distance={distance_value}.")
            if level.strip() == "1" and separator and re.fullmatch(r"-?[0-9]{1,5}", distance.strip()):
                self.request.sendall(encode(STARTER_ENCOUNTER))
                log("Sent local level 1 encounter response (23).")
            else:
                log("Encounter request (95) outside local level 1 scope; no encounter reply sent.")
        elif command == "39":
            log("Received player position update (39; payload omitted).")
        elif command in OBSERVED_UNIMPLEMENTED_REQUESTS:
            log(f"Received {OBSERVED_UNIMPLEMENTED_REQUESTS[command]} ({command}; payload omitted; no reply implemented).")
        else:
            log(f"Received unsupported client message command {command!r} (payload omitted).")

    def world_reply(self, command: str) -> None:
        assert self.character is not None
        nickname, gender, race = self.character
        log(f"Received world startup request ({command}).")
        if command == "otbag":
            # Set the sprite index before the first map draw triggered by the MOTD.
            replies = (f"86:{race}:{gender}:0:", STARTER_SPRITE, starter_travelbag(nickname))
        elif command == "lbp":
            slot = ["", "0", "", "", *["0"] * 7]
            replies = (":".join(["load_backpack", *slot * 5, ""]),)
        elif command == "load_motd":
            replies = ("load_motd:Welcome to local Quest.",)
        elif command == "getweather":
            replies = ("rain:0", "snow:0", "night:0")
        else:
            replies = (STARTER_SPRITE,)
        self.request.sendall(b"".join(encode(reply) for reply in replies))

    def login(self, payload: str) -> None:
        nickname, separator, rest = payload.partition(":")
        password, _, _computer_name = rest.partition(":")
        accepted = bool(separator and 1 <= len(password) <= 12
                        and self.server.characters.authenticate(nickname, password))
        self.character = self.server.characters.character(nickname) if accepted else None
        if self.character is not None:
            self.server.add_chat_client(self.request)
        else:
            self.server.remove_chat_client(self.request)
        self.request.sendall(encode("correct_login" if self.character else "incorrect_login"))
        log("Local sign-in accepted." if accepted else "Local sign-in rejected.")

    def chat(self, payload: str) -> None:
        assert self.character is not None
        message = "".join(character for character in payload
                          if character.isprintable() or character == "\t").strip()
        if not message:
            return
        message = message[:MAX_CHAT_MESSAGE]
        nickname = self.character[0]
        self.server.broadcast_chat(self.request, nickname, message)
        log("Relayed a local chat message.")

    def register(self, payload: str) -> None:
        fields = payload.split(":")
        if len(fields) != 4:
            log("Rejected malformed registration (29).")
            self.request.sendall(encode("93:2"))
            return
        nickname, _email, gender, race = fields
        if (not re.fullmatch(r"[A-Za-z0-9 _-]{3,20}", nickname)
                or nickname != nickname.strip() or nickname.casefold() == "server"
                or gender not in ("Female", "Male") or race not in RACES):
            log("Rejected invalid nickname, gender, or race (29).")
            return
        if self.server.characters.create(nickname, gender, race):
            self.request.sendall(encode("newuser_success"))
            log("Saved a local character and sent registration success.")
        else:
            self.request.sendall(encode("93:0"))
            log("Rejected duplicate nickname.")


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
    log("Local password saved.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=LOOPBACK, help="TCP bind address (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=16161, help="TCP port (default 16161)")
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
            log("Dry run. Add --apply to set the character's local password.")
            return 0
        try:
            set_local_password(args.database, args.set_password)
        except (ValueError, OSError, sqlite3.Error, EOFError, GetPassWarning) as error:
            parser.exit(1, f"Could not set local password: {error}\n")
        except KeyboardInterrupt:
            return 130
        return 0

    log(f"Quest registration and login on {args.host}:{args.port}, SQLite database {args.database}")
    if not args.apply:
        log("Dry run. Use --apply to open the listener and enable local registration.")
        return 0

    try:
        with RegistrationServer(args.host, args.port, args.database) as server:
            log("Listening for one local Quest client. Use a placeholder .invalid email.")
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
