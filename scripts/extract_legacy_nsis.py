#!/usr/bin/env python3
"""List or selectively extract payloads from the Quest NSIS 2.0b3 packages."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import struct
import tempfile
import zlib

FH_MAGIC = b"\xef\xbe\xad\xdeNullsoftInst"
MAX_HEADER_SIZE = 64 * 1024 * 1024
MAX_FILE_SIZE = 128 * 1024 * 1024
HEADER_SIZE = 148
SECTION_SIZE = 24
PAGE_SIZE = 28
ENTRY_SIZE = 28
EW_EXTRACTFILE = 20


class FormatError(Exception):
    pass


def u32(data: bytes, offset: int) -> int:
    if offset < 0 or offset + 4 > len(data):
        raise FormatError(f"truncated 32-bit value at offset 0x{offset:x}")
    return struct.unpack_from("<I", data, offset)[0]


def locate_overlay(data: bytes) -> int:
    if data[:2] != b"MZ" or len(data) < 0x40:
        raise FormatError("input is not a Windows PE executable")
    pe_offset = u32(data, 0x3C)
    if data[pe_offset : pe_offset + 4] != b"PE\0\0":
        raise FormatError("invalid PE signature")
    coff = pe_offset + 4
    section_count = struct.unpack_from("<H", data, coff + 2)[0]
    optional_size = struct.unpack_from("<H", data, coff + 16)[0]
    section_table = coff + 20 + optional_size
    raw_end = 0
    for index in range(section_count):
        section = section_table + index * 40
        if section + 40 > len(data):
            raise FormatError("truncated PE section table")
        raw_size, raw_offset = struct.unpack_from("<II", data, section + 16)
        raw_end = max(raw_end, raw_offset + raw_size)
    candidates = []
    search = raw_end
    while True:
        marker = data.find(FH_MAGIC, search)
        if marker < 0:
            break
        first_header = marker - 4
        if first_header >= raw_end and first_header + 32 <= len(data):
            candidates.append(first_header)
        search = marker + 1
    if not candidates:
        raise FormatError("no NSIS firstheader found after the PE sections")
    return candidates[0]


def parse_installer(data: bytes) -> tuple[list[dict], dict]:
    base = locate_overlay(data)
    flags = u32(data, base)
    if u32(data, base + 4) != 0xDEADBEEF or data[base + 8 : base + 20] != b"NullsoftInst":
        raise FormatError("NSIS firstheader signature mismatch")
    header_size = u32(data, base + 20)
    archive_size = u32(data, base + 24)
    if header_size > MAX_HEADER_SIZE:
        raise FormatError("declared NSIS header exceeds the size limit")
    if archive_size > len(data) - base or archive_size < 32:
        raise FormatError("declared NSIS archive lies outside the executable")

    packed_header_size = u32(data, base + 28)
    compressed_header_size = packed_header_size & 0x7FFFFFFF
    header_start = base + 32
    header_end = header_start + compressed_header_size
    if header_end > base + archive_size:
        raise FormatError("compressed NSIS header exceeds the declared archive")
    packed_header = data[header_start:header_end]
    try:
        header = zlib.decompress(packed_header, -15) if packed_header_size & 0x80000000 else packed_header
    except zlib.error as exc:
        raise FormatError(f"could not decompress NSIS header: {exc}") from exc
    if len(header) != header_size:
        raise FormatError(f"header decoded to {len(header)} bytes; expected {header_size}")

    # The 2003 NSIS v2.0b3 build uses the stock x86 header and table sizes.
    if len(header) < HEADER_SIZE:
        raise FormatError("legacy NSIS header is shorter than the expected structure")
    entry_count = struct.unpack_from("<i", header, 8)[0]
    string_bytes = struct.unpack_from("<i", header, 12)[0]
    page_count = struct.unpack_from("<i", header, 16)[0]
    section_count = struct.unpack_from("<i", header, 0x84)[0]
    if min(entry_count, string_bytes, page_count, section_count) < 0:
        raise FormatError("legacy NSIS header contains a negative table size")

    entry_start = HEADER_SIZE + section_count * SECTION_SIZE + page_count * PAGE_SIZE
    strings_start = entry_start + entry_count * ENTRY_SIZE
    if strings_start + string_bytes > len(header):
        raise FormatError("legacy NSIS string table lies outside the decoded header")
    data_start = header_end
    data_end = base + archive_size - (4 if flags & 1 else 0)
    records = []
    for index in range(entry_count):
        record = entry_start + index * ENTRY_SIZE
        values = struct.unpack_from("<7i", header, record)
        if values[0] != EW_EXTRACTFILE:
            continue
        name_offset, payload_offset = values[2], values[3]
        if name_offset < 0 or name_offset >= string_bytes:
            records.append({"index": index, "name": None, "offset": payload_offset, "error": "filename offset is outside the string table"})
            continue
        name_start = strings_start + name_offset
        name_end = header.find(b"\0", name_start, strings_start + string_bytes)
        if name_end < 0:
            records.append({"index": index, "name": None, "offset": payload_offset, "error": "unterminated filename"})
            continue
        name = header[name_start:name_end].decode("cp1252", errors="replace")
        record_item = {"index": index, "name": name, "offset": payload_offset}
        try:
            raw = read_payload(data, data_start, data_end, payload_offset)
            record_item.update(size=len(raw), sha256=hashlib.sha256(raw).hexdigest(), _data=raw)
        except FormatError as exc:
            record_item["error"] = str(exc)
        records.append(record_item)

    crc_stored = u32(data, base + archive_size - 4) if flags & 1 else None
    crc_actual = (
        zlib.crc32(data[512 : base + archive_size - 4]) & 0xFFFFFFFF
        if flags & 1
        else None
    )
    info = {
        "source_size": len(data),
        "overlay_offset": base,
        "archive_size": archive_size,
        "header_size": header_size,
        "entry_count": entry_count,
        "page_count": page_count,
        "section_count": section_count,
        "installer_version": find_string(header, b"Nullsoft Install System v"),
        "product": find_string(header, b"Quest Beta "),
        "crc32_stored": f"{crc_stored:08x}" if crc_stored is not None else None,
        "crc32_actual": f"{crc_actual:08x}" if crc_actual is not None else None,
        "crc32_valid": crc_stored == crc_actual if crc_stored is not None else None,
    }
    return records, info


def find_string(header: bytes, prefix: bytes) -> str | None:
    position = header.find(prefix)
    if position < 0:
        return None
    end = header.find(b"\0", position)
    if end < 0:
        return None
    return header[position:end].decode("cp1252", errors="replace")


def read_payload(data: bytes, data_start: int, data_end: int, offset: int) -> bytes:
    if offset < 0 or data_start + offset + 4 > data_end:
        raise FormatError("payload offset lies outside the NSIS data block")
    length_word = u32(data, data_start + offset)
    stored_size = length_word & 0x7FFFFFFF
    payload_start = data_start + offset + 4
    payload_end = payload_start + stored_size
    if payload_end > data_end:
        raise FormatError("payload extends beyond the NSIS data block")
    stored = data[payload_start:payload_end]
    if not length_word & 0x80000000:
        if len(stored) > MAX_FILE_SIZE:
            raise FormatError("uncompressed payload exceeds the size limit")
        return stored
    decoder = zlib.decompressobj(-15)
    try:
        raw = decoder.decompress(stored, MAX_FILE_SIZE + 1)
        if len(raw) > MAX_FILE_SIZE or decoder.unconsumed_tail:
            raise FormatError("decompressed payload exceeds the size limit")
        raw += decoder.flush(MAX_FILE_SIZE + 1 - len(raw))
    except zlib.error as exc:
        raise FormatError(f"could not decompress payload: {exc}") from exc
    if len(raw) > MAX_FILE_SIZE:
        raise FormatError("decompressed payload exceeds the size limit")
    if not decoder.eof:
        raise FormatError("compressed payload ended before the DEFLATE stream completed")
    return raw


def safe_relative_path(name: str) -> PurePosixPath:
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    if not normalized or path.is_absolute() or ":" in normalized:
        raise FormatError("unsafe absolute or empty output path")
    if any(part in ("", ".", "..") for part in path.parts):
        raise FormatError("unsafe path traversal component")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("installer", type=Path, help="archived NSIS installer")
    parser.add_argument("--apply", action="store_true", help="write successfully decoded files")
    parser.add_argument("--output-dir", type=Path, help="destination directory; required with --apply")
    parser.add_argument("--overwrite", action="store_true", help="replace existing output files")
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    args = parser.parse_args()
    if args.apply and args.output_dir is None:
        parser.error("--output-dir is required with --apply")
    if args.overwrite and not args.apply:
        parser.error("--overwrite requires --apply")
    try:
        records, info = parse_installer(args.installer.read_bytes())
    except (OSError, FormatError, struct.error) as exc:
        parser.exit(2, f"error: {exc}\n")

    if args.json:
        report = {"installer": str(args.installer), **info, "files": [
            {key: value for key, value in item.items() if key != "_data"}
            for item in records
        ]}
        print(json.dumps(report, indent=2))
    else:
        print(f"Product: {info['product'] or 'unknown'}")
        print(f"Installer: {info['installer_version'] or 'unknown'}")
        if info["crc32_valid"] is not None:
            print(f"NSIS CRC32: {info['crc32_actual']} ({'valid' if info['crc32_valid'] else 'INVALID'})")
        for item in records:
            status = f"{item.get('size')} bytes sha256={item.get('sha256')}" if "size" in item else f"ERROR: {item['error']}"
            print(f"{item.get('name') or '<invalid name>'}: {status}")

    failures = 0
    if args.apply:
        root = args.output_dir.expanduser().resolve()
        root.mkdir(parents=True, exist_ok=True)
        for item in records:
            if "_data" not in item or not item.get("name"):
                failures += 1
                continue
            try:
                relative = safe_relative_path(item["name"])
                target = (root / Path(*relative.parts)).resolve()
                if not target.is_relative_to(root):
                    raise FormatError("resolved output path escapes the destination")
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() and not args.overwrite:
                    raise FormatError("output file already exists (use --overwrite to replace it)")
                with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".quest-", delete=False) as temporary:
                    temporary.write(item["_data"])
                    temp_name = temporary.name
                try:
                    os.replace(temp_name, target)
                finally:
                    if os.path.exists(temp_name):
                        os.unlink(temp_name)
            except (OSError, FormatError) as exc:
                failures += 1
                if not args.json:
                    print(f"could not write {item.get('name')}: {exc}")
        if not args.json:
            print(f"Extracted {len(records) - failures} of {len(records)} listed payloads into {root}")
    elif any("_data" not in item for item in records):
        failures = sum("_data" not in item for item in records)

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
