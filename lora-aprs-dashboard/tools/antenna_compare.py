#!/usr/bin/env python3
"""Compare K2GIA-10's LoRa receive on the whip with the roof GP-3 through the CF-416A diplexer.

Reads the dashboard database on cnjmesh3 (read only) and prints, for each period:
packets heard direct, distinct stations, median RSSI and SNR, and the farthest station.
Then, for stations heard direct in both periods, the median SNR before and after.

Periods (EST): whip = Dec 6 14:29 to Dec 10 17:00; roof = Dec 11 00:00 to now.
Run on cnjmesh3:  sudo python3 antenna_compare.py   (finishes on its own)
"""
import sqlite3
import statistics
import sys
import time
from datetime import datetime, timedelta, timezone

DB = sys.argv[1] if len(sys.argv) > 1 else "/var/lib/lora-aprs-dashboard/lora-aprs.db"
EST = timezone(timedelta(hours=-5))
WHIP = (datetime(2026, 12, 6, 14, 29, tzinfo=EST), datetime(2026, 12, 10, 17, 0, tzinfo=EST))
ROOF = (datetime(2026, 12, 11, 0, 0, tzinfo=EST), datetime.now(EST))
SKIP = {"K2GIA-9", "K2GIA-10"}  # on the same hub as the iGate: not an antenna test

db = sqlite3.connect(DB)


def rows(period):
    a, b = (p.timestamp() for p in period)
    return db.execute(
        "SELECT sender, rssi, snr, dist_km FROM packets WHERE kind='rx' AND via='direct' "
        "AND ts >= ? AND ts < ? AND rssi IS NOT NULL", (a, b)).fetchall()


def med(xs):
    return round(statistics.median(xs), 1) if xs else None


def summary(name, period):
    r = [x for x in rows(period) if x[0] not in SKIP]
    days = (period[1] - period[0]).total_seconds() / 86400
    far = max((x for x in r if x[3] is not None), key=lambda x: x[3], default=None)
    print(f"{name}: {period[0]:%b %d %H:%M} to {period[1]:%b %d %H:%M} ({days:.1f} days)")
    print(f"  direct packets {len(r)} ({len(r) / days:.0f}/day), stations {len({x[0] for x in r})}")
    print(f"  median RSSI {med([x[1] for x in r])} dBm, median SNR {med([x[2] for x in r if x[2] is not None])} dB")
    if far:
        print(f"  farthest: {far[0]} {far[3]:.0f} km")
    by = {}
    for s, _, snr, _ in r:
        if snr is not None:
            by.setdefault(s, []).append(snr)
    return by


w = summary("WHIP", WHIP)
r = summary("ROOF via diplexer", ROOF)
both = sorted(set(w) & set(r))
print("\nStations heard direct in both (median SNR dB, whip -> roof, packets):")
for s in both:
    print(f"  {s:<11} {med(w[s]):>6} -> {med(r[s]):>6}   ({len(w[s])} / {len(r[s])})")
if not both:
    print("  none")
print("\nOnly on roof:", ", ".join(sorted(set(r) - set(w))) or "none")
print("Only on whip:", ", ".join(sorted(set(w) - set(r))) or "none")
