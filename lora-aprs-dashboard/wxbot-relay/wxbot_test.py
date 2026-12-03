#!/usr/bin/env python3
"""One-off WXBOT test: send one APRS message to WXBOT over APRS-IS and print
whatever comes back for a while. Nothing is posted anywhere; this only prints.

Usage:  python3 wxbot_test.py <SSID> <seconds> <query> [<query> ...]
Example: python3 wxbot_test.py K2GIA-12 90 00000 "00000 tomorrow" EWR

No secrets are stored here. The APRS-IS passcode is computed from the callsign
with the standard public hash, the same way every APRS client does.
"""
import socket
import sys
import time

SERVER = ("rotate.aprs2.net", 14580)


def passcode(call: str) -> int:
    call = call.split("-")[0].upper()
    h = 0x73E2
    for i in range(0, len(call), 2):
        h ^= ord(call[i]) << 8
        if i + 1 < len(call):
            h ^= ord(call[i + 1])
    return h & 0x7FFF


def message_packet(src: str, dest: str, text: str, msgid: str = "") -> str:
    addressee = dest.ljust(9)[:9]
    tail = "{" + msgid if msgid else ""
    return f"{src}>APRS,TCPIP*::{addressee}:{text}{tail}\r\n"


def main() -> None:
    me = sys.argv[1] if len(sys.argv) > 1 else "K2GIA-12"
    listen_for = int(sys.argv[2]) if len(sys.argv) > 2 else 90
    queries = sys.argv[3:] or ["today"]

    s = socket.create_connection(SERVER, timeout=15)
    s.settimeout(5)
    login = f"user {me} pass {passcode(me)} vers k2gia-wxbot-test 0.1 filter g/{me}\r\n"
    s.sendall(login.encode())

    sent = False
    start = time.time()
    buf = b""
    seen_ids = set()
    while time.time() - start < listen_for:
        try:
            chunk = s.recv(4096)
        except socket.timeout:
            chunk = b""
        if not chunk and not sent and time.time() - start > 6:
            chunk = b""
        buf += chunk
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            text = line.decode("utf-8", "replace").strip()
            if not text:
                continue
            print(text)
            if text.startswith("#") and "logresp" in text and not sent:
                for n, query in enumerate(queries, start=1):
                    s.sendall(message_packet(me, "WXBOT", query, str(n)).encode())
                    print(f">>> sent to WXBOT: {query!r} (msg {n})")
                    time.sleep(3)
                sent = True
            elif f"::{me.ljust(9)}:" in text and "{" in text:
                # WXBOT reply with a message number: ack it so it stops resending.
                msgid = text.rsplit("{", 1)[1].strip()
                if msgid not in seen_ids:
                    seen_ids.add(msgid)
                    s.sendall(message_packet(me, "WXBOT", f"ack{msgid}").encode())
                    print(f">>> acked {msgid}")
    s.close()
    print("done")


if __name__ == "__main__":
    main()
