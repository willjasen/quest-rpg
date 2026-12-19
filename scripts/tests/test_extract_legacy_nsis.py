"""Exercise the legacy NSIS payload decoder without running installer code."""

from pathlib import Path
import importlib.util
import unittest
import zlib


SCRIPT = Path(__file__).resolve().parents[1] / "extract_legacy_nsis.py"
SPEC = importlib.util.spec_from_file_location("extract_legacy_nsis", SCRIPT)
extractor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(extractor)


class LegacyNsisDecoderTests(unittest.TestCase):
    def test_malformed_nsis_stored_block(self):
        raw = b"abcdefgh"
        packed = b"\x01" + len(raw).to_bytes(2, "little") + raw
        self.assertEqual(extractor.decode_nsis_deflate(packed), raw)

    def test_standard_fixed_and_dynamic_deflate(self):
        for raw in (
            b"a",
            b"a" * 100,
            bytes(range(256)) * 20,
            b"hello hello hello" * 100,
        ):
            with self.subTest(size=len(raw)):
                compressor = zlib.compressobj(9, zlib.DEFLATED, -15)
                packed = compressor.compress(raw) + compressor.flush()
                self.assertEqual(extractor.decode_nsis_deflate(packed), raw)

    def test_archived_beta_441_client_hash(self):
        installer = Path(__file__).resolve().parents[2] / "archive/quest/quest-beta-4.4.1-full-installer.exe"
        records, info = extractor.parse_installer(installer.read_bytes())
        client = next(item for item in records if item["name"] == "client.exe")
        self.assertTrue(info["crc32_valid"])
        self.assertEqual(client["size"], 4521984)
        self.assertEqual(
            client["sha256"],
            "2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c",
        )


if __name__ == "__main__":
    unittest.main()
