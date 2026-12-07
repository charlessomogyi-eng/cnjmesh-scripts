#!/usr/bin/env python3
"""List LoRa APRS stations in an area by listening to APRS-IS for a while.

Read-only (passcode -1, nothing is sent). LoRa stations are recognised by
their software ID (tocall): CA2RXU iGate/tracker APLRG/APLRT, APLG0/APLT0
(older LoRa firmware), APLVG, APZPGR. iGate beacons that only go over the
internet are included, unlike #whos-on-the-air-nj.

  python3 find_lora_stations.py LAT LON KM [MINUTES]

Example, Long Island cluster for 20 minutes (iGates beacon every 10-30 min):
  python3 find_lora_stations.py 40.80 -73.10 60 20
Prints each new station as it is heard, then a summary.
"""
import socket
import sys
import time

TOCALLS = ("APLRG", "APLRT", "APLVG", "APLG0", "APLT0", "APZPGR", "APLC", "APLHM", "APLETK")


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    lat, lon, km = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    minutes = float(sys.argv[4]) if len(sys.argv) > 4 else 20
    s = socket.create_connection(("rotate.aprs2.net", 14580), timeout=30)
    s.sendall(f"user K2GIA-14 pass -1 vers cnjmesh-lora-finder 1 filter r/{lat:.2f}/{lon:.2f}/{km}\r\n".encode())
    seen, end = {}, time.time() + minutes * 60
    print(f"listening {minutes:g} min for LoRa stations within {km} km of {lat},{lon} ...", flush=True)
    s.settimeout(5)
    buf = b""
    while time.time() < end:
        try:
            chunk = s.recv(4096)
        except (socket.timeout, TimeoutError):
            continue            # quiet moment: keep listening
        if not chunk:
            break               # server closed the connection
        buf += chunk
        *lines, buf = buf.split(b"\n")
        for raw in lines:
            check(raw.decode("latin-1"), seen)
    s.close()
    print(f"\n{len(seen)} LoRa stations: " + " ".join(sorted(seen)))
    return 0


def check(line, seen):
    line = line.strip()
    if not line or line.startswith("#") or ">" not in line or ":" not in line:
        return
    head, info = line.split(":", 1)
    src, rest = head.split(">", 1)
    dest = rest.split(",", 1)[0].upper()
    if not dest.startswith(TOCALLS) or info.startswith(":"):
        return
    kind = "igate" if dest.startswith(("APLRG", "APLG0", "APLVG")) else "tracker/other"
    how = "internet" if "TCPIP" in rest.upper() or ",qAC," in rest else "RF"
    comment = "".join(c for c in info[20:70] if c.isprintable()).strip() if info[:1] in "!=/@" else ""
    if src not in seen:
        seen[src] = (kind, how, comment)
        print(f"{src:<11} {kind:<14} via {how:<8} {comment}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
