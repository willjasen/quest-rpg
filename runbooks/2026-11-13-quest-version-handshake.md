# Quest version handshake

## Objective

Identify the 12 bytes sent by Quest Beta 4.4.1 at startup and relate them to the “checking if your version is acceptable” window title. The [previous local probe](2026-11-13-local-quest-server-prototype.md) captured the same bytes on two TCP connections and observed that echoing them did not advance the client.

## Recover and identify the client

- List the archived March 2007 full installer and updater with `python3 scripts/extract_legacy_nsis.py PATH`. Both NSIS CRCs pass. The existing extractor uses standard raw DEFLATE, which fails on their compressed `client.exe` entries.
- For static recovery, use the NSIS 2.0b3 era [upstream inflater](https://github.com/NSIS-Dev/nsis/blob/9767651f121a43d38e843872a8a3ea10ba855968/Source/zlib/INFBLOCK.C). Its stored blocks omit the complemented length field expected by standard DEFLATE. For this analysis, it was compiled in a temporary directory with `clang -std=gnu89 -DEXEHEAD`, the matching `ZLIB.H`, `ZUTIL.H`, and `ZCONF.H`, and minimal platform shims for `NSIS_COMPRESS_USE_ZLIB` and `mini_memcpy`. A small offline driver called `inflateReset` and streamed the compressed entry from the existing extractor's offset table through `inflate`, with a bounded output size. It required stream completion and full input consumption.
- The full installer and updater yielded the same 4,521,984-byte `client.exe`, which matched the installed CrossOver file byte for byte. SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. Windows file/product version reads `4.04.0001`. The same recovery method decoded the five previously unreadable entries in the 4.3.0 full installer. The project's extractor still uses standard DEFLATE.

## Trace the message

- Use a PE parser such as `pefile` to map the client image and Capstone in x86 32-bit mode to disassemble the relevant virtual addresses. Find the UTF-16 window title and its address reference in native VB6 code. The historical [VB structure reference](https://sandsprite.com/vb-reversing/files/Alex_Ionescu_vb_structures.pdf) describes how the `VB5!` header and project info locate the code range.
- In the 4.4.1 image, `0x4E1FFE–0x4E2030` builds `90:@%441=!*` and calls the send routine at `0x478FA0`. At `0x4E2067` the same handler loads the screenshot's window title. The send routine appends `0xA9` (`©`) and flips all bits in each byte before handing the result to the socket control. The older 4.3.0 client has an equivalent handler at `0x4E5C5E–0x4E5CCF`, using `90:430#)@` and send routine `0x479290`.
- On receive, `0x4E3D24` calls a wrapper for the byte inversion at `0x46C190`, then `0x4E3D40` passes the decoded text to `0x46C3C0`. That parser buffers data to the `©` delimiter, separates command and argument on the first colon, and handles command `91` at `0x46FA75`. Argument `1` displays the version acceptance title, `0` opens the update path, `2` reports capacity, and `3` reports a duplicate client.

## Verification and limits

- `python3 -c 'print(bytes(b ^ 0xff for b in bytes.fromhex("c6 cf c5 bf da cb cb ce c2 de d5 56")))'` gives `b'90:@%441=!*\xa9'`. Applying the transform to the string and terminator reconstructed all 12 captured bytes.
- The receive code predicts that `c6 ce c5 ce 56` (decoded `91:1©`) will pass the version check. This reply has not been sent. The older client's startup bytes have been derived from code and have not been captured.
- The client code reveals the request token and the reply branches. The historical server's decision rules and the meaning of the punctuation around the version digits remain unknown. A separate loopback experiment can check the acceptance reply before any server implementation.
