# TD-H9 APRS settings in CHIRP (screenshot from the TIDRADIO H9 - USERS Facebook group)

Added 2026-12-15. A group member posted "aprs settings in chirp": a CHIRP window with the
TD-H9 radio image `TIDRADIO_TD-H9_20261215.img` open on **Settings > TD-H9 Specific > APRS**.
So current CHIRP builds can read and edit the TD-H9's native APRS menu, not just channels.
I have not yet tried it on our radios. The values below are what that member's radio showed
(not K2GIA-7), recorded so the screenshot does not need re-sending.

Settings tree in the window: Basic Settings, Scan, TD-H9 Specific (DTMF, VFO A/B Channel,
FM Broadcast, Bluetooth, SMS, Morse, GNSS, APRS), P2 Firmware. Tabs: Memories (VHF/UHF),
Memories (FM Broadcast), Settings, Info.

| Group | Field | Value shown |
|---|---|---|
| (top) | APRS Switch | on |
| (top) | Site Type | GPS Coord |
| Beacon Set | Call Sign | `@@` (looks like an unset placeholder) |
| Beacon Set | SSID | 0 |
| Beacon Set | SSID Symbol | / (Primary Table) |
| Beacon Set | Custom Info | empty |
| Beacon Set | Icon Settings | `. X` |
| Beacon Set | MIC-E Start | off |
| Beacon Set | MIC Type | 0: Off Duty |
| Beacon Set | Route 1 / Route 1 Count | WIDE1 / 0 |
| Beacon Set | Route 2 / Route 2 Count | NOGATE / 2 |
| Beacon Set | Report Voltage, Report Sats, Report Milage | all off |
| Beacon Type | PTT Linkage | off |
| Beacon Type | Timed Beacon | off |
| Beacon Type | Beacon Timing | 32 |
| Relay Set | DIGI Forward CH | CH-A |
| Relay Set | DIGI1 Enable / DIGI1 Name | on / IDE1 |
| Relay Set | DIGI2 Enable / DIGI2 Name | on / IDE2 |
| Relay Set | Wait before FWD | 0S |
| Relay Set | Remote Password | 0004 |
| Advanced Set | APRS RX CH | CH-B |
| Advanced Set | APRS TX CH | CHB-Auto |

## Things to check on K2GIA-7 once we read it

- Our known-good path is WIDE1-1,WIDE2-1 (see `docs/td-h9-app-field-reference.md`). The
  Route fields are a name plus a count, so we would expect Route 1 WIDE1 count 1 and
  Route 2 WIDE2 count 1. Confirm against what the radio actually holds.
- Call Sign and SSID should read K2GIA and 7.
- DIGI1/DIGI2 Enable: the radio can digipeat other stations' packets. For a tracker we likely
  want these off. Check before the radio goes out in the car.
- PTT Linkage and Timed Beacon on at the same time silently kills timed beaconing (known bug,
  see `docs/td-h9-radio-manual-condensed.md`). Only one of them should be on.
- Site Type should be GPS Coord for the mobile tracker. APRS RX CH and TX CH must point at the
  channel that carries 144.390.

## Plan

1. Read K2GIA-7 with a current CHIRP-next daily build and save the untouched `.img` to
   `images/` before anything else.
2. Compare its APRS page against the table above and our known-good values.
3. Only change settings after the backup, and test with a beacon seen on aprs.fi or the
   Discord relay.
