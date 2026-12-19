#!/usr/bin/env python3
"""Serve Quest 4.4.1 registration, login, world data, and chat over loopback."""

from __future__ import annotations

import argparse
from contextlib import closing
from dataclasses import dataclass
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
SKILL_COMMANDS = (
    ("44", "45"), ("46", "47"), ("48", "49"), ("52", "53"), ("50", "51"),
    ("54", "79"), ("55", "56"), ("69", "70"), ("71", "72"), ("57", "58"),
    ("59", "60"), ("61", "62"), ("63", "64"), ("65", "66"), ("67", "68"),
    ("83", "84"),  # Unarmed
)
SKILL_UPDATES = {
    command: (index, is_rank)
    for index, commands in enumerate(SKILL_COMMANDS)
    for is_rank, command in zip((True, False), commands)
}


@dataclass(frozen=True)
class CharacterRecord:
    id: str
    max_hp: int
    hp: int
    max_mp: int
    mp: int
    level: int
    defense: int
    dexterity: int
    strength: int
    intelligence: int
    skills: dict[int, tuple[float, int]]
    fixture_source: str


@dataclass(frozen=True)
class EnemyRecord:
    id: str
    name: str
    hp: int
    power: int
    label: str
    item_variant: int
    fixture_source: str


STARTER_CHARACTER = CharacterRecord(
    id="character.solo-starter",
    max_hp=23,
    hp=23,
    max_mp=23,
    mp=0,
    level=1,
    defense=1,
    dexterity=1,
    strength=1,
    intelligence=1,
    skills={},
    fixture_source="solo-recovered-rules",
)

SUPPORTED_ENEMY_RECORDS = {
    "slime": EnemyRecord(
        id="enemy.slime",
        name="Slime",
        hp=5,
        power=1,
        label="Local encounter",
        item_variant=0,
        fixture_source="solo-recovered-rules",
    ),
}

STARTER_ENCOUNTER = (
    f"23:{SUPPORTED_ENEMY_RECORDS['slime'].name}:"
    f"{SUPPORTED_ENEMY_RECORDS['slime'].hp}:{SUPPORTED_ENEMY_RECORDS['slime'].hp}:"
    f"{SUPPORTED_ENEMY_RECORDS['slime'].label}:{SUPPORTED_ENEMY_RECORDS['slime'].item_variant}:"
)


def select_supported_encounter(level_text: str, distance_text: str) -> EnemyRecord | None:
    """Select only a fully supported encounter, or return None for a limitation."""
    if not re.fullmatch(r"-?[0-9]{1,5}", level_text):
        return None
    if not re.fullmatch(r"-?[0-9]{1,5}", distance_text):
        return None
    level = int(level_text)
    distance = int(distance_text)
    if level < 1 or distance < 0:
        return None
    return SUPPORTED_ENEMY_RECORDS["slime"]


def log(message: str) -> None:
    """Write one UTC-timestamped server log line."""
    timestamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    print(f"{timestamp} {message}", flush=True)


RACE_RECORDS = {
    "race.torthan": ("Torthan", ("Fire Mastery", "Bow Mastery")),
    "race.galin": ("Galin", ("Water Mastery", "Lightning Mastery")),
    "race.wiban": ("Wiban", ("Shadow Mastery",)),
    "race.half-orc": ("Half-Orc", ("Slash Mastery", "Crush Mastery")),
    "race.elf": ("Elf", ("Bow Mastery", "Earth Mastery")),
    "race.ogre": ("Ogre", ("Crush Mastery", "Parry Mastery")),
    "race.human": ("Human", ("Holy Mastery", "Shadow Mastery")),
    "race.soham": ("Soham", ("Throw Mastery", "Slash Mastery")),
    "race.halfling": ("Halfling", ("Stab Mastery", "Dodge Mastery")),
    "race.dwarf": ("Dwarf", ("Mining", "Crush Mastery")),
}
RACES = {display_name: skills for _stable_id, (display_name, skills) in RACE_RECORDS.items()}


def encode(message: str) -> bytes:
    return message.encode("cp1252", errors="replace").translate(INVERT) + bytes([TERMINATOR])


def race_preview(race: str) -> str:
    # Local preview values. The original server's stats are still unknown.
    # The client consumes one unused field before each pair of stats.
    fields = ["0", "3", "3", "23", "0", "3", "23", "0", "3"]
    for skill in RACES[race]:
        fields.extend((skill, "1"))
    return ":".join(["125", *fields])


def battle_integer(text: str, maximum: int) -> int:
    text = text.strip()
    if not re.fullmatch(r"[0-9]{1,10}", text) or int(text) > maximum:
        raise ValueError("invalid battle number")
    return int(text)


def password_digest(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


@dataclass(frozen=True)
class BattleProgress:
    deaths: int = 0
    experience: int = 0
    hp: int = 23
    gold: int = 0
    battles: int = 0
    wins: int = 0
    flask_name: str = ""
    flask_value: int = 0
    max_hp: int = 23
    mp: int = 0
    max_mp: int = 23
    level: int = 1
    defense: int = 1
    dexterity: int = 1
    strength: int = 1
    intelligence: int = 1


def starter_travelbag(nickname: str, progress: BattleProgress = BattleProgress(),
                      skills: dict[int, tuple[float, int]] | None = None) -> str:
    """Build the full character record read by Quest 4.4.1 at 0x483BB0."""
    # Equipment records contain a name, a number, two strings and seven numbers.
    empty_equipment = ["", "0", "", "", *["0"] * 7]
    skills = skills or {}
    skill_fields = [str(value) for index in range(15) for value in skills.get(index, (0, 0))]
    fields = [
        nickname,
        str(progress.deaths),
        "0",    # Banked gold
        str(progress.max_hp),
        str(progress.hp),
        str(progress.gold),
        *empty_equipment,  # Weapon
        *empty_equipment,  # Armor
        str(progress.level),
        str(progress.battles),
        str(progress.wins),
        str(progress.experience),
        progress.flask_name, str(progress.flask_value), *empty_equipment[2:],  # Flask
        str(progress.defense), str(progress.dexterity), str(progress.strength), str(progress.intelligence),
        "0",    # Player kills
        str(progress.mp), str(progress.max_mp),
        *skill_fields,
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

            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS battle_progress (
                    nickname TEXT PRIMARY KEY COLLATE NOCASE
                        REFERENCES characters(nickname) ON DELETE CASCADE,
                    deaths INTEGER NOT NULL DEFAULT 0,
                    experience INTEGER NOT NULL DEFAULT 0,
                    hp INTEGER NOT NULL DEFAULT 23,
                    gold INTEGER NOT NULL DEFAULT 0,
                    battles INTEGER NOT NULL DEFAULT 0,
                    wins INTEGER NOT NULL DEFAULT 0,
                    flask_name TEXT NOT NULL DEFAULT '',
                    flask_value INTEGER NOT NULL DEFAULT 0,
                    max_hp INTEGER NOT NULL DEFAULT 23,
                    mp INTEGER NOT NULL DEFAULT 0,
                    max_mp INTEGER NOT NULL DEFAULT 23,
                    level INTEGER NOT NULL DEFAULT 1,
                    defense INTEGER NOT NULL DEFAULT 1,
                    dexterity INTEGER NOT NULL DEFAULT 1,
                    strength INTEGER NOT NULL DEFAULT 1,
                    intelligence INTEGER NOT NULL DEFAULT 1
                )
            """)

            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS character_skills (
                    nickname TEXT NOT NULL COLLATE NOCASE
                        REFERENCES characters(nickname) ON DELETE CASCADE,
                    skill INTEGER NOT NULL,
                    rank REAL NOT NULL DEFAULT 0,
                    progress INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (nickname, skill)
                )
            """)

    def save_skill(self, nickname: str, index: int, rank: float, progress: int) -> None:
        with self.lock, self.connection:
            self.connection.execute("""
                INSERT INTO character_skills (nickname, skill, rank, progress) VALUES (?, ?, ?, ?)
                ON CONFLICT(nickname, skill) DO UPDATE
                SET rank = round(rank + excluded.rank, 6), progress = progress + excluded.progress
            """, (nickname, index, rank, progress))

    def skills(self, nickname: str) -> dict[int, tuple[float, int]]:
        with self.lock:
            return {index: (rank, progress) for index, rank, progress in self.connection.execute(
                "SELECT skill, rank, progress FROM character_skills WHERE nickname = ?", (nickname,)
            )}

    def save_vital(self, nickname: str, *, hp: int | None = None,
                   mp: int | None = None) -> None:
        with self.lock, self.connection:
            self.connection.execute("""
                INSERT INTO battle_progress (nickname) VALUES (?)
                ON CONFLICT(nickname) DO NOTHING
            """, (nickname,))
            self.connection.execute("""
                UPDATE battle_progress SET hp = min(COALESCE(?, hp), max_hp),
                    mp = min(COALESCE(?, mp), max_mp) WHERE nickname = ?
            """, (hp, mp, nickname))

    def battle_progress(self, nickname: str) -> BattleProgress:
        with self.lock:
            row = self.connection.execute("""
                SELECT deaths, experience, hp, gold, battles, wins, flask_name, flask_value,
                    max_hp, mp, max_mp, level, defense, dexterity, strength, intelligence
                FROM battle_progress WHERE nickname = ?
            """, (nickname,)).fetchone()
        return BattleProgress(*row) if row is not None else BattleProgress()

    def save_battle(self, nickname: str, outcome: str, hp: int | None,
                    gold: int, experience: int, flask_name: str | None, flask_value: int,
                    allocation: tuple[int, ...] | None = None) -> None:
        won = int(outcome == "battle_won")
        lost = int(outcome == "battle_lost")
        with self.lock, self.connection:
            self.connection.execute("""
                INSERT INTO battle_progress (nickname) VALUES (?)
                ON CONFLICT(nickname) DO NOTHING
            """, (nickname,))
            self.connection.execute("""
                UPDATE battle_progress
                SET deaths = deaths + ?,
                    experience = CASE WHEN ? THEN CAST(round(experience * 0.95) AS INTEGER)
                                      ELSE experience + ? END,
                    hp = CASE WHEN ? THEN max_hp ELSE min(COALESCE(?, hp), max_hp + ?) END,
                    mp = CASE WHEN ? THEN max_mp ELSE mp END,
                    gold = CASE WHEN ? THEN 0 ELSE gold + ? END,
                    battles = battles + ?, wins = wins + ?,
                    flask_name = COALESCE(?, flask_name),
                    flask_value = ?,
                    level = level + ?, max_hp = max_hp + ?, max_mp = max_mp + ?,
                    defense = defense + ?, dexterity = dexterity + ?,
                    strength = strength + ?, intelligence = intelligence + ?
                WHERE nickname = ?
            """, (lost, lost, experience, lost, hp, (allocation or (0,))[0], lost,
                  lost, gold, won + lost, won, flask_name, flask_value,
                  int(allocation is not None), *(allocation or (0,) * 6), nickname))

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
            if result.rowcount == 1:
                self.connection.execute(
                    """
                    INSERT INTO battle_progress (
                        nickname, hp, max_hp, mp, max_mp, level,
                        defense, dexterity, strength, intelligence
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        nickname,
                        STARTER_CHARACTER.hp,
                        STARTER_CHARACTER.max_hp,
                        STARTER_CHARACTER.mp,
                        STARTER_CHARACTER.max_mp,
                        STARTER_CHARACTER.level,
                        STARTER_CHARACTER.defense,
                        STARTER_CHARACTER.dexterity,
                        STARTER_CHARACTER.strength,
                        STARTER_CHARACTER.intelligence,
                    ),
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

    encounter_pending = False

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
            saved_level = self.server.characters.battle_progress(self.character[0]).level
            if level_value == str(saved_level) and separator and distance_value != "<invalid>":
                enemy = select_supported_encounter(level_value, distance_value)
                if enemy is not None:
                    response = (
                        f"23:{enemy.name}:{enemy.hp}:{enemy.hp}:"
                        f"{enemy.label}:{enemy.item_variant}:"
                    )
                    self.request.sendall(encode(response))
                    self.encounter_pending = True
                    log(f"Sent supported {enemy.name} encounter response (23).")
                else:
                    log("Encounter request (95) selected no supported enemy; no encounter reply sent.")
            else:
                log("Encounter request (95) does not match the saved character level or has invalid distance; no encounter reply sent.")
        elif command in ("battle_won", "battle_lost", "set_stats_run_battle", "set_stats_run", "lup"):
            self.save_battle_report(command, payload)
        elif self.character is not None and command in ("24", "35"):
            try:
                value = battle_integer(payload, 32767)
            except ValueError:
                log(f"Ignored malformed vital update ({command}).")
            else:
                if command == "24":
                    self.server.characters.save_vital(self.character[0], hp=value)
                else:
                    self.server.characters.save_vital(self.character[0], mp=value)
        elif self.character is not None and command in SKILL_UPDATES:
            index, is_rank = SKILL_UPDATES[command]
            try:
                if is_rank:
                    if payload.strip() not in ("0.2", ".2"):
                        raise ValueError("unexpected skill rank increment")
                    rank, progress = 0.2, 0
                else:
                    rank, progress = 0, battle_integer(payload, 2_147_483_647)
            except ValueError:
                log(f"Ignored malformed skill update ({command}).")
            else:
                self.server.characters.save_skill(self.character[0], index, rank, progress)
        elif command == "39":
            log("Received player position update (39; payload omitted).")
        elif command in OBSERVED_UNIMPLEMENTED_REQUESTS:
            log(f"Received {OBSERVED_UNIMPLEMENTED_REQUESTS[command]} ({command}; payload omitted; no reply implemented).")
        else:
            log(f"Received unsupported client message command {command!r} (payload omitted).")

    def save_battle_report(self, command: str, payload: str) -> None:
        if self.character is None or (command != "set_stats_run" and not self.encounter_pending):
            log(f"Ignored {command} without the required sign-in or encounter.")
            return

        fields = payload.split(":")
        hp = None
        gold = experience = 0
        allocation = None
        try:
            if command == "battle_won":
                gold_text, hp_text, xp_text, flask_name, flask_text = fields
                gold = battle_integer(gold_text, 2_147_483_647)
                experience = battle_integer(xp_text, 2_147_483_647)
                hp = battle_integer(hp_text, 32767)
            elif command == "lup":
                gold_text, hp_text, xp_text, flask_text, *attributes = fields
                if len(attributes) != 6:
                    raise ValueError("invalid attribute allocation")
                hp_up, defense, strength, dexterity, intelligence, mp_up = (
                    battle_integer(value, 5) for value in attributes
                )
                allocation = (hp_up, mp_up, defense, dexterity, strength, intelligence)
                if sum(allocation) != 5:
                    raise ValueError("invalid attribute budget")
                gold = battle_integer(gold_text, 2_147_483_647)
                experience = battle_integer(xp_text, 2_147_483_647)
                hp = battle_integer(hp_text, 32767)
                flask_name = None
            elif command == "battle_lost":
                flask_name, flask_text, x, y, map_id = fields
                if any(not re.fullmatch(r"[+-]?[0-9]{1,9}(?:[.][0-9]{1,9})?",
                                        coordinate.strip()) for coordinate in (x, y)):
                    raise ValueError("invalid death location")
                battle_integer(map_id, 32767)
            else:
                hp_text, flask_name, flask_text = fields
                hp = battle_integer(hp_text, 32767)
            flask_value = battle_integer(flask_text, 32767)
            if flask_name and (len(flask_name) > 80 or not flask_name.isprintable()):
                raise ValueError("invalid flask field")
        except ValueError:
            log(f"Ignored malformed {command} report.")
            return

        self.server.characters.save_battle(
            self.character[0], "battle_won" if allocation else command, hp, gold,
            experience, flask_name, flask_value, allocation,
        )
        if command != "set_stats_run":
            self.encounter_pending = False
        log(f"Saved {command} progress to SQLite.")

    def world_reply(self, command: str) -> None:
        assert self.character is not None
        nickname, gender, race = self.character
        log(f"Received world startup request ({command}).")
        if command == "otbag":
            # Set the sprite index before the first map draw triggered by the MOTD.
            progress = self.server.characters.battle_progress(nickname)
            replies = (f"86:{race}:{gender}:0:", STARTER_SPRITE, starter_travelbag(nickname, progress, self.server.characters.skills(nickname)))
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
        self.encounter_pending = False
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
