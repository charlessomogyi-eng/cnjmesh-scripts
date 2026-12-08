# graywolf-discord bridge

Posts K2GIA-1's APRS messages (from Graywolf's journal and message database) to Discord. Runs on **cnjmesh1** as `graywolf-discord.service` from `/opt/graywolf-discord/`. It needs Graywolf (`Requires=`), so restarting the bridge alone does not restart Graywolf.

## What it posts
- Messages only (acks and rejects dropped), text of 3 or more characters, no junk bytes.
- Skips stations in `BLOCKLIST` (ANSRVR, 9W2KEY-12, CT7AQH-5, OTA, and bots: MPAD, UTC, WXBOT, QRX, CQSRVR, WLNK-1, EMAIL-2, SMSGTE), sender or recipient.
- Skips any message to or from a station whose call has no digit before the SSID: those are bots and services (MPAD, UTC, WXNOW, WXBOT, WLNK-1, EMAIL-2, NWS_*), since every real callsign has a digit. Tactical calls without digits are skipped too.
- Skips raw NWS statements (to `NWS_STMNT`, `NWS_WARN`...) and telemetry set-up messages (`PARM.`, `UNIT.`/`UNITS.`, `EQNS.`, `BITS.`) (Dec 6: Charlie found them meaningless noise in the Meshtastic and MeshCore Discords).
- Heard over RF goes to the RF channel; arrived from the internet goes to the Internet channel.
- Duplicates within 120 s are dropped; each webhook is capped at 20 posts a minute.

## Settings (environment, from `/opt/graywolf-discord/.env`; never commit the values)
| Name | Where it posts | Required |
|---|---|---|
| `DISCORD_WEBHOOK_RF` | `#aprs-rf-nj` | yes |
| `DISCORD_WEBHOOK_INTERNET` | `#aprs-internet-nj` | yes |
| `DISCORD_WEBHOOK_RF_MESHCORE` | RF copy in the MeshCore Discord | no |
| `DISCORD_WEBHOOK_INTERNET_MESHCORE` | Internet copy in the MeshCore Discord | no |
| `DISCORD_WEBHOOK_RF_NJAPRS` | RF copy in the APRS New Jersey Discord | no |
| `DISCORD_WEBHOOK_INTERNET_NJAPRS` | Internet copy in the APRS New Jersey Discord | no |

An optional name left unset posts nothing extra. A copy to a mirror never blocks or delays the main channels beyond the post itself; if a mirror webhook is dead, the main channels still work (the failure is logged as `[aprs-rf-njaprs] HTTP 404` or similar).

## Tests
`python3 test_bridge_poll.py` (offline, no Pi needed, finishes on its own). Covers the database poll and which webhooks each post goes to.

## Paused stations and retries (Dec 6)
- `/opt/graywolf-discord/paused.txt` on cnjmesh1: one callsign per line (`#` comments ok). Messages from or to a paused call are kept out of Discord. The bridge rereads the file when it changes, so no restart is needed; delete the line to unpause. Missing file = nobody paused. Override the path with `PAUSED_FILE`.
- Messages: the same text from the same station within 30 minutes (`DEDUP_WINDOW_MSG`) posts once. Stops unacked retries arriving via different digis from posting 3-4 times.

## Tactical group chat channel (Dec 7)
- `GROUP_NAMES` (space-separated, e.g. `NJAPRS`) and `DISCORD_WEBHOOK_GROUP` in `/opt/graywolf-discord/.env`. Messages addressed to a group name post to that channel as `👥 **NJAPRS** · **CALL**: text` (deliberately no band/source label: the channel is multi-state and shouldn't be labelled from one station's point of view), instead of the rf/internet feeds. One post per message whether it arrives via the journal or Graywolf's DB (shared `GRP:` dedupe key). Group names are exempt from the no-digit bot filter. Both unset = off.
