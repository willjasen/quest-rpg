#!/usr/bin/env python3
"""Capture Quest client traffic on loopback while protocol support is developed."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import ipaddress
import selectors
import socket
import sys
import time


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1", help="loopback address to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=16161, help="unprivileged local port (default: 16161)")
    parser.add_argument("--listen", action="store_true", help="open local TCP and UDP listeners; default is a dry run")
    parser.add_argument("--reply-hex", help="experimental TCP reply bytes in hex; no reply is sent by default")
    parser.add_argument("--timeout", type=float, default=120.0, help="stop listening after this many seconds (default: 120)")
    parser.add_argument("--max-packets", type=int, default=0, help="stop after this many captured TCP/UDP payloads (0 means no limit)")
    args = parser.parse_args()
    try:
        address = ipaddress.ip_address(args.host)
    except ValueError as exc:
        parser.error(f"--host must be a numeric loopback address: {exc}")
    if not address.is_loopback:
        parser.error("refusing to bind outside loopback")
    if not 1024 <= args.port <= 65535:
        parser.error("--port must be an unprivileged port from 1024 through 65535")
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    if args.max_packets < 0:
        parser.error("--max-packets cannot be negative")
    if args.reply_hex is not None:
        try:
            args.reply = bytes.fromhex(args.reply_hex)
        except ValueError as exc:
            parser.error(f"--reply-hex must contain an even number of hexadecimal digits: {exc}")
        if not args.reply:
            parser.error("--reply-hex cannot be empty")
        if not args.listen:
            parser.error("--reply-hex requires --listen")
    else:
        args.reply = None
    return args


def main() -> int:
    args = parse_args()
    print(f"Quest protocol probe target: {args.host}:{args.port} (TCP and UDP, loopback only)")
    if not args.listen:
        print("Dry run: no sockets opened. Re-run with --listen to capture packets.")
        return 0

    family = socket.AF_INET6 if ":" in args.host else socket.AF_INET
    sockets: list[socket.socket] = []
    selector = selectors.DefaultSelector()
    captured = 0
    deadline = time.monotonic() + args.timeout

    try:
        for kind, socktype in (("TCP", socket.SOCK_STREAM), ("UDP", socket.SOCK_DGRAM)):
            listener = socket.socket(family, socktype)
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind((args.host, args.port))
            if socktype == socket.SOCK_STREAM:
                listener.listen(8)
            listener.setblocking(False)
            selector.register(listener, selectors.EVENT_READ, (kind, "listener"))
            sockets.append(listener)
        behavior = "experimental TCP reply enabled" if args.reply is not None else "this probe sends no replies"
        print(f"Listening on {args.host}:{args.port} for {args.timeout:g}s; {behavior}.", flush=True)

        while time.monotonic() < deadline:
            remaining = max(0.0, deadline - time.monotonic())
            for key, _ in selector.select(min(remaining, 0.5)):
                listener = key.fileobj
                kind, role, *metadata = key.data
                if role == "listener" and kind == "TCP":
                    connection, peer = listener.accept()
                    connection.setblocking(False)
                    selector.register(connection, selectors.EVENT_READ, (kind, "connection", peer))
                    print(f"TCP connected: {peer}", flush=True)
                    continue
                if kind == "UDP":
                    payload, peer = listener.recvfrom(65535)
                else:
                    connection = listener
                    payload = connection.recv(65535)
                    peer = metadata[0]
                    if not payload:
                        selector.unregister(connection)
                        connection.close()
                        print(f"TCP closed: {peer}", flush=True)
                        continue
                captured += 1
                timestamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
                print(f"[{timestamp}] {kind} {peer} {len(payload)} bytes", flush=True)
                print(payload.hex(" "), flush=True)
                printable = "".join(chr(byte) if 32 <= byte < 127 else "." for byte in payload)
                print(printable, flush=True)
                if kind == "TCP" and args.reply is not None:
                    connection.sendall(args.reply)
                    print(f"Sent experimental reply: {args.reply.hex(' ')}", flush=True)
                if args.max_packets and captured >= args.max_packets:
                    print(f"Capture limit reached ({captured} payloads).", flush=True)
                    break
            if args.max_packets and captured >= args.max_packets:
                break
        if captured == 0:
            print("No client packets captured before timeout.", flush=True)
        return 0
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print(f"\nStopped; captured {captured} payload(s).", flush=True)
        return 0
    finally:
        for key in list(selector.get_map().values()):
            try:
                selector.unregister(key.fileobj)
            except Exception:
                pass
            try:
                key.fileobj.close()
            except OSError:
                pass
        selector.close()


if __name__ == "__main__":
    raise SystemExit(main())
