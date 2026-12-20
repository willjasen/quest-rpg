"""Unit tests for the bounded Quest bitmap resource wrapper."""

import struct
import unittest
from pathlib import Path
import importlib.util

SCRIPT = Path(__file__).resolve().parents[1] / "extract_quest_bitmap_resources.py"
SPEC = importlib.util.spec_from_file_location("extract_quest_bitmap_resources", SCRIPT)
extractor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(extractor)
wrap_bitmap_resource = extractor.wrap_bitmap_resource


def dib(width, height, bits_per_pixel, *, compression=0, colors_used=0, pixels=None):
    row_bytes = ((width * bits_per_pixel + 31) // 32) * 4
    palette_count = colors_used or ((1 << bits_per_pixel) if bits_per_pixel <= 8 else 0)
    palette = bytes(palette_count * 4)
    pixels = bytes(row_bytes * height) if pixels is None else pixels
    header = struct.pack(
        "<IiiHHIIiiII", 40, width, height, 1, bits_per_pixel, compression,
        len(pixels), 0, 0, colors_used, 0)
    return header + palette + pixels


class BitmapResourceTests(unittest.TestCase):
    def test_wraps_24_bit_resource(self):
        image, width, height, bits = wrap_bitmap_resource(dib(2, 2, 24))
        self.assertEqual((width, height, bits), (2, 2, 24))
        self.assertEqual(image[:2], b"BM")
        self.assertEqual(struct.unpack_from("<I", image, 2)[0], len(image))
        self.assertEqual(struct.unpack_from("<I", image, 10)[0], 54)

    def test_wraps_paletted_resource(self):
        image, width, height, bits = wrap_bitmap_resource(dib(1, 1, 8, colors_used=2))
        self.assertEqual((width, height, bits), (1, 1, 8))
        self.assertEqual(struct.unpack_from("<I", image, 10)[0], 62)

    def test_rejects_short_or_unsupported_resources(self):
        with self.assertRaisesRegex(ValueError, "shorter"):
            wrap_bitmap_resource(b"too short")
        with self.assertRaisesRegex(ValueError, "compression"):
            wrap_bitmap_resource(dib(1, 1, 24, compression=1))

    def test_rejects_inconsistent_pixel_size(self):
        with self.assertRaisesRegex(ValueError, "image size"):
            wrap_bitmap_resource(dib(2, 2, 24, pixels=b"short"))


if __name__ == "__main__":
    unittest.main()
