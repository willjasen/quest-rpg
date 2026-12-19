"""Exercise Quest registration with synthetic messages and a temporary database."""

from contextlib import closing
from pathlib import Path
import sqlite3
import socket
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from quest_registration_server import (
    CharacterStore,
    RegistrationHandler,
    RegistrationServer,
    SUPPORTED_ENEMY_RECORDS,
    encode,
    select_supported_encounter,
)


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
        server = SimpleNamespace(
            characters=self.store,
            add_chat_client=lambda client: None,
            remove_chat_client=lambda client: None,
        )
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

    def test_new_character_receives_explicit_starter_fixture(self):
        self.store.create("LocalHero", "Male", "Elf")

        progress = self.store.battle_progress("LocalHero")

        self.assertEqual((progress.hp, progress.max_hp, progress.mp, progress.max_mp),
                         (23, 23, 0, 23))
        self.assertEqual((progress.level, progress.strength, progress.defense,
                          progress.dexterity, progress.intelligence),
                         (1, 1, 1, 1, 1))

    def test_encounter_selection_returns_only_supported_valid_records(self):
        self.assertIs(
            select_supported_encounter("1", "138"),
            SUPPORTED_ENEMY_RECORDS["slime"],
        )
        for level, distance in (("bad", "138"), ("0", "138"), ("1", "-1"),
                                ("100000", "138"), ("1", "100000")):
            with self.subTest(level=level, distance=distance):
                self.assertIsNone(select_supported_encounter(level, distance))

    def test_registration_before_version_is_refused(self):
        self.assertEqual(
            self.exchange(wire("29:LocalHero:a@b.invalid:Male:Elf")),
            [wire("91:0")],
        )
        self.assertFalse(self.store.connection.execute("SELECT * FROM characters").fetchall())

    def test_lc_request_is_recognized_without_a_guessed_reply(self):
        server = SimpleNamespace(
            characters=self.store,
            add_chat_client=lambda client: None,
            remove_chat_client=lambda client: None,
        )
        sock = FakeSocket([])
        handler = RegistrationHandler(sock, ("127.0.0.1", 12345), server)
        handler.character = ("LocalHero", "Male", "Elf")

        handler.dispatch("lc")

        self.assertEqual(sock.replies, [])

    def test_corpselist_request_is_recognized_without_a_guessed_reply(self):
        server = SimpleNamespace(
            characters=self.store,
            add_chat_client=lambda client: None,
            remove_chat_client=lambda client: None,
        )
        sock = FakeSocket([])
        handler = RegistrationHandler(sock, ("127.0.0.1", 12345), server)
        handler.character = ("LocalHero", "Male", "Elf")

        handler.dispatch("corpselist")

        self.assertEqual(sock.replies, [])

    def test_progress_survives_database_reopen_and_reconnect(self):
        self.store.create("LocalHero", "Male", "Elf")
        self.store.set_password("LocalHero", "local123")
        sign_in = wire("90:@%441=!*") + wire("88:LocalHero:local123")
        self.exchange(
            sign_in,
            wire("battle_won:99:23:99::0"),  # No encounter yet.
            wire("95:1:138"),
            wire("battle_won:bad:12:2::0"),
            wire("24:13") + wire("35:17"),
            wire("79:4") + wire("63:0.2") + wire("64:7"),
            wire("battle_won:2:12:3::0"),
            wire("battle_won:2:12:3::0"),  # Duplicate result.
            wire("95:1:138"),
            wire("lup:1:10:2:0:1:1:1:0:1:1"),
        )
        with closing(CharacterStore(self.path)) as reopened:
            progress = reopened.battle_progress("LocalHero")
            self.assertEqual((progress.gold, progress.experience, progress.wins, progress.battles),
                             (3, 5, 2, 2))
            self.assertEqual((progress.hp, progress.max_hp, progress.mp, progress.max_mp),
                             (10, 24, 17, 24))
            self.assertEqual((progress.level, progress.defense, progress.dexterity,
                              progress.strength, progress.intelligence), (2, 2, 1, 2, 2))

            server = SimpleNamespace(characters=reopened, add_chat_client=lambda _: None,
                                     remove_chat_client=lambda _: None)
            sock = FakeSocket([sign_in + wire("otbag")])
            RegistrationHandler(sock, ("127.0.0.1", 12345), server)
        packet = sock.replies[-1].split(b"\x56")[-2]
        fields = bytes(value ^ 0xFF for value in packet).decode("cp1252").split(":")
        self.assertEqual(fields[:7], ["travelbag", "LocalHero", "0", "0", "24", "10", "3"])
        self.assertEqual(fields[29:33], ["2", "2", "2", "5"])
        self.assertEqual(fields[44:51], ["2", "1", "2", "2", "0", "17", "24"])
        self.assertEqual(fields[61:63], ["0.0", "4"])
        self.assertEqual(fields[75:77], ["0.2", "7"])

    def test_escape_and_loss_use_distinct_outcomes(self):
        self.store.create("LocalHero", "Male", "Elf")
        self.store.set_password("LocalHero", "local123")
        self.exchange(
            wire("90:@%441=!*") + wire("88:LocalHero:local123"),
            wire("95:1:20") + wire("battle_won:4:15:20::0"),
            wire("95:1:20") + wire("set_stats_run_battle:7:0:0"),
        )
        self.assertEqual(self.store.battle_progress("LocalHero").hp, 7)
        self.exchange(
            wire("90:@%441=!*") + wire("88:LocalHero:local123"),
            wire("95:1:20") + wire("battle_lost:0:0:-2890:-2922:1"),
        )
        progress = self.store.battle_progress("LocalHero")
        self.assertEqual((progress.deaths, progress.gold, progress.experience, progress.hp),
                         (1, 0, 19, 23))

    def test_chat_is_only_relayed_for_signed_in_clients(self):
        messages = []
        server = SimpleNamespace(
            characters=self.store,
            add_chat_client=lambda client: None,
            remove_chat_client=lambda client: None,
            broadcast_chat=lambda sender, nickname, message: messages.append(
                (sender, nickname, message)
            ),
        )
        sock = FakeSocket([])
        handler = RegistrationHandler(sock, ("127.0.0.1", 12345), server)
        handler.character = ("LocalHero", "Male", "Elf")

        handler.dispatch("1:hello")
        self.assertEqual(messages, [(sock, "LocalHero", "hello")])

        handler.character = None
        handler.dispatch("1:ignored")
        self.assertEqual(len(messages), 1)

    def test_chat_broadcast_excludes_sender_and_uses_quest_framing(self):
        server = RegistrationServer("127.0.0.1", 0, self.path)
        self.addCleanup(server.server_close)
        self.addCleanup(server.characters.close)
        sender = FakeSocket([])
        recipient = FakeSocket([])
        server.add_chat_client(sender)
        server.add_chat_client(recipient)

        server.broadcast_chat(sender, "LocalHero", "hello")

        self.assertEqual(sender.replies, [])
        self.assertEqual(recipient.replies, [wire("1:LocalHero:hello")])

    def test_chat_frame_supports_windows_1252_text(self):
        self.assertEqual(encode("1:LocalHero:café"), wire("1:LocalHero:café"))

    def test_two_signed_in_clients_exchange_chat_over_loopback(self):
        self.store.create("Alice", "Female", "Elf")
        self.store.create("Bob", "Male", "Human")
        self.store.set_password("Alice", "alice123")
        self.store.set_password("Bob", "bob12345")

        server = RegistrationServer("127.0.0.1", 0, self.path)
        server_port = server.server_address[1]
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        self.addCleanup(lambda: (server.shutdown(), server_thread.join(timeout=2)))
        self.addCleanup(server.server_close)
        self.addCleanup(server.characters.close)

        alice = socket.create_connection(("127.0.0.1", server_port), timeout=2)
        bob = socket.create_connection(("127.0.0.1", server_port), timeout=2)
        self.addCleanup(alice.close)
        self.addCleanup(bob.close)
        alice.settimeout(2)
        bob.settimeout(2)

        def receive_frame(client):
            data = bytearray()
            while not data.endswith(b"\x56"):
                data.extend(client.recv(1))
            return bytes(value ^ 0xFF for value in data).decode("cp1252")[:-1]

        for client, nickname, password in ((alice, "Alice", "alice123"),
                                           (bob, "Bob", "bob12345")):
            client.sendall(wire("90:@%441=!*"))
            self.assertEqual(receive_frame(client), "91:1")
            client.sendall(wire(f"88:{nickname}:{password}"))
            self.assertEqual(receive_frame(client), "correct_login")

        alice.sendall(wire("1:hello"))
        self.assertEqual(receive_frame(bob), "1:Alice:hello")
        alice.settimeout(0.1)
        with self.assertRaises(socket.timeout):
            alice.recv(1)


if __name__ == "__main__":
    unittest.main()
