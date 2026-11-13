"""Exercise Quest registration with synthetic messages and a temporary database."""

from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from quest_registration_server import CharacterStore, RegistrationHandler


def wire(text):
    return bytes(value ^ 0xFF for value in text.encode("cp1252") + b"\xa9")


class FakeSocket:
    def __init__(self, chunks):
        self.chunks = iter(chunks)
        self.replies = []

    def recv(self, _size):
        return next(self.chunks, b"")

    def sendall(self, data):
        self.replies.append(data)


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "characters.sqlite3"
        self.store = CharacterStore(self.path)
        self.addCleanup(self.store.close)

    def exchange(self, *chunks):
        sock = FakeSocket(chunks)
        server = SimpleNamespace(characters=self.store)
        RegistrationHandler(sock, ("127.0.0.1", 12345), server)
        return sock.replies

    def test_register_after_fragmented_version_and_reject_duplicate(self):
        hello = bytes.fromhex("c6 cf c5 bf da cb cb ce c2 de d5 56")
        request = wire("29:LocalHero:a@b.invalid:Male:Elf")
        duplicate = wire("29:localhero:x@y.invalid:Female:Human")
        self.assertEqual(
            self.exchange(hello[:4], hello[4:] + request + duplicate),
            [bytes.fromhex("c6 ce c5 ce 56"), wire("newuser_success"), wire("93:0")],
        )
        with closing(sqlite3.connect(self.path)) as saved:
            self.assertEqual(
                saved.execute("SELECT * FROM characters").fetchall(),
                [("LocalHero", "Male", "Elf")],
            )

    def test_race_preview_has_six_numbers_before_skills(self):
        self.assertEqual(
            self.exchange(wire("90:@%441=!*") + wire("125:Elf")),
            [wire("91:1"), wire("125:0:3:3:23:0:3:23:0:3:Bow Mastery:1:Earth Mastery:1")],
        )

    def test_registration_before_version_is_refused(self):
        self.assertEqual(
            self.exchange(wire("29:LocalHero:a@b.invalid:Male:Elf")),
            [wire("91:0")],
        )
        self.assertFalse(self.store.connection.execute("SELECT * FROM characters").fetchall())


if __name__ == "__main__":
    unittest.main()
