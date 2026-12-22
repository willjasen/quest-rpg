#!/usr/bin/env python3
"""Extract standalone bitmap resources from the verified Quest Beta 4.4.1 client."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import tempfile

import pefile


CLIENT_SIZE = 4_521_984
CLIENT_SHA256 = "2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c"
PLAYER_SHEET_RESOURCE_ID = 264
EXPECTED_BITMAP_RESOURCE_COUNT = 239
MAX_BITMAP_BYTES = 16 * 1024 * 1024


def wrap_bitmap_resource(dib: bytes) -> tuple[bytes, int, int, int]:
    """Wrap a validated, uncompressed Windows DIB resource in a BMP file header."""
    if len(dib) < 40:
        raise ValueError("bitmap resource is shorter than a BITMAPINFOHEADER")
    (header_size, width, signed_height, planes, bits_per_pixel,
     compression, image_size) = struct.unpack_from("<IiiHHII", dib)
    if header_size != 40 or width <= 0 or signed_height == 0 or planes != 1:
        raise ValueError("unsupported bitmap header")
    height = abs(signed_height)
    if width * height > 20_000_000 or bits_per_pixel not in (4, 8, 24) or compression != 0:
        raise ValueError("unsupported bitmap dimensions, depth, or compression")
    colors_used = struct.unpack_from("<I", dib, 32)[0]
    palette_count = colors_used or ((1 << bits_per_pixel) if bits_per_pixel <= 8 else 0)
    if palette_count > ((1 << bits_per_pixel) if bits_per_pixel <= 8 else 0):
        raise ValueError("bitmap palette exceeds its color depth")
    palette_bytes = palette_count * 4
    row_bytes = ((width * bits_per_pixel + 31) // 32) * 4
    pixel_bytes = row_bytes * height
    if image_size not in (0, pixel_bytes):
        raise ValueError("bitmap image size does not match its dimensions")
    if len(dib) != header_size + palette_bytes + pixel_bytes:
        raise ValueError("bitmap resource length does not match its dimensions")
    if len(dib) > MAX_BITMAP_BYTES:
        raise ValueError("bitmap resource exceeds the size limit")
    pixel_offset = 14 + header_size + palette_bytes
    file_header = struct.pack("<2sIHHI", b"BM", 14 + len(dib), 0, 0, pixel_offset)
    return file_header + dib, width, height, bits_per_pixel


def extract_resources(client: Path) -> tuple[list[dict[str, object]], dict[str, bytes]]:
    if client.stat().st_size != CLIENT_SIZE:
        raise ValueError("client.exe size does not match the verified Beta 4.4.1 client")
    digest = hashlib.sha256(client.read_bytes()).hexdigest()
    if digest != CLIENT_SHA256:
        raise ValueError("client.exe SHA-256 does not match the verified Beta 4.4.1 client")

    pe = pefile.PE(str(client), fast_load=True)
    try:
        pe.parse_data_directories(
            directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_RESOURCE"]])
        bitmap_type = next(
            (entry for entry in pe.DIRECTORY_ENTRY_RESOURCE.entries if entry.id == 2), None)
        if bitmap_type is None:
            raise ValueError("client.exe has no bitmap resources")
        entries: list[dict[str, object]] = []
        files: dict[str, bytes] = {}
        for resource in bitmap_type.directory.entries:
            if resource.id is None:
                raise ValueError("named bitmap resources are unsupported")
            variants = resource.directory.entries
            if len(variants) != 1 or not hasattr(variants[0], "data"):
                raise ValueError(f"bitmap resource {resource.id} has an unsupported language layout")
            data = variants[0].data.struct
            dib = pe.get_data(data.OffsetToData, data.Size)
            if len(dib) != data.Size:
                raise ValueError(f"bitmap resource {resource.id} is truncated")
            bmp, width, height, bits = wrap_bitmap_resource(dib)
            if resource.id == PLAYER_SHEET_RESOURCE_ID:
                continue
            name = f"bitmaps/resource-{resource.id}.bmp"
            files[name] = bmp
            entries.append({
                "id": resource.id,
                "width": width,
                "height": height,
                "bitsPerPixel": bits,
                "src": f"./game-assets/client-resources/{name}",
            })
        if len(entries) != EXPECTED_BITMAP_RESOURCE_COUNT - 1:
            raise ValueError(
                f"expected {EXPECTED_BITMAP_RESOURCE_COUNT} bitmap resources including the "
                f"bundled player sheet; found {len(entries) + 1}")
        entries.sort(key=lambda item: int(item["id"]))
        catalog = {
            "source": "Quest Beta 4.4.1 client.exe",
            "sourceSha256": CLIENT_SHA256,
            "excludedResourceIds": [PLAYER_SHEET_RESOURCE_ID],
            "bitmaps": entries,
        }
        files["bitmaps.json"] = (json.dumps(catalog, indent=2) + "\n").encode()
        return entries, files
    finally:
        pe.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client_exe", type=Path, help="verified Quest Beta 4.4.1 client.exe")
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="new output directory (default: preview only)")
    parser.add_argument("--apply", action="store_true", help="write files; default is dry-run")
    args = parser.parse_args()
    output = args.output_dir.expanduser().absolute()
    if output.exists() or output.is_symlink():
        parser.error("--output-dir must not already exist; existing files are never overwritten")
    if not output.parent.is_dir():
        parser.error("--output-dir parent must already exist")
    try:
        entries, files = extract_resources(args.client_exe.expanduser().resolve())
    except (OSError, ValueError, pefile.PEFormatError, AttributeError, StopIteration, struct.error) as error:
        parser.error(f"cannot extract bitmap resources: {error}")
    total = sum(map(len, files.values()))
    print(f"{'Writing' if args.apply else 'Previewing'} {len(entries)} bitmap files and one catalog ({total} bytes).")
    if not args.apply:
        print("Add --apply to write the output directory.")
        return 0
    try:
        with tempfile.TemporaryDirectory(prefix=".quest-bitmaps-", dir=output.parent) as temp:
            staging = Path(temp) / output.name
            (staging / "bitmaps").mkdir(parents=True)
            for name, data in files.items():
                destination = staging / name
                if name != "bitmaps.json":
                    destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("xb") as stream:
                    stream.write(data)
            staging.rename(output)
    except OSError as error:
        parser.exit(1, f"Could not write bitmap resources: {error}\n")
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
