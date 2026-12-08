# APRS 2m (Graywolf) Reference — cnjmesh1

**Last updated:** 2026-11-26 (antenna line only)

## Hardware & Software
- Radio: UV-5R M, dedicated to APRS, USB-C powered
- Interface: Digirig (black cable), USB to cnjmesh1
- Audio: C-Media USB Audio Device (ALSA card 3, name "Device"), CM108AH USB Audio
- Antenna: **NA-771 whip** on the UV-5R M, not the roof [S, Nov 26 2026; also Nov 4]. It was on the roof dual-band antenna from Aug 17 2026 for a while; later sections describing roof results refer to that period
- Software: Graywolf 0.13.13, web UI on cnjmesh1 port 8082
- Config storage: SQLite `/var/lib/graywolf/graywolf.db`, set via web UI only — no flat config file
- DB owned by `graywolf` user — needs `sudo` to query; WAL mode, run `PRAGMA wal_checkpoint(FULL)` before querying for latest data

## Station Identity
- **Callsign:** `K2GIA-1` (changed 2026-08-17 from bare `K2GIA` — digi+iGate combo SSID convention)
- Full K2GIA SSID map:
  - `K2GIA` — Charles personally (portable/voice/OTA)
  - `K2GIA-1` — Graywolf/UV-5R M fixed digi+iGate (this station)
  - `K2GIA-5` — APRSdroid (phone-based)
  - `K2GIA-7` — planned TidRadio TD-H9 handheld (mobile APRS)
  - `K2GIA-9` — planned LoRa APRS tracker (on order)
  - `K2GIA-10` — existing LoRa APRS fixed station (see separate LoRa APRS reference doc)
- Coordinates: 40.4187/-74.5607 (fixed position)

## iGate
- Server: `rotate.aprs2.net:14580`
- Passcode: 16025 (generated from base callsign `K2GIA`, SSID-independent — does not need regenerating if SSID changes)
- Server filter: `r/40.4187/-74.5607/150` (150km radius) — this filter governs general/passive traffic pulled from APRS-IS only. Messages **addressed directly to K2GIA-1** always deliver regardless of this filter or distance (confirmed empirically Aug 17 2026 receiving directed messages from Germany, Manitoba, Nevada via APRS OTA).
- Login: meshdev

## Digipeater
- WIDE1-1
- Uses station callsign (K2GIA-1)
- Dedupe window: 30s (APRS convention)

## Beacon
- Interval: 30 min
- Input gain: -11.5dB

## Messages DB schema (for troubleshooting)
`messages` table columns: id, direction, our_call, peer_call, from_call, to_call, text, msg_id, ack_state, is_ack, is_rej, attempts, failure_reason, path, via, created_at, sent_at, received_at, acked_at

## KNOWN UNRESOLVED ISSUE — cpal/ALSA POLLERR (audio capture)
**Update 2026-12-06: considered fixed by the radio swap.** Since the spare UV-5RM replaced the first unit on K2GIA-1 (Nov 11, 2026), POLLERR has stayed at zero: 0 lines on Nov 12 (about 19 h after the swap) and 0 lines in a 10-minute check on Dec 6 at 13:52 (Charlie's terminal), with the radio now on the roof antenna. Charlie's conclusion: the old UV-5RM was the cause. The history below is kept for reference.

**Status as of 2026-08-17: unresolved, confirmed NOT blocking core APRS function**

**Symptom:** Graywolf's Rust/cpal audio backend repeatedly throws `cpal input stream error: A backend-specific error has occurred: alsa::poll() returned POLLERR`, sometimes thousands of times per minute, followed by "cpal input stream failed, rebuilding." While actively erroring, the audio device is locked (`arecord` fails with "Device or resource busy") even with PipeWire/wireplumber/pipewire-pulse confirmed masked and dead — this is NOT the old PipeWire contention issue.

**Root cause research (2026-08-17):**
- Matches known open cpal GitHub bug [RustAudio/cpal#730](https://github.com/RustAudio/cpal/issues/730) — ALSA capture overrun (XRUN) triggers POLLERR that cpal doesn't cleanly handle, causing a tight error loop instead of clean recovery/reset.
- Related: [RustAudio/cpal#913](https://github.com/RustAudio/cpal/issues/913) suggests cpal's default ALSA buffer math may be too thin (period_size = buffer_size/4).
- Confirmed via `/proc/asound/card3/pcm0c/sub0/hw_params`: `period_size: 241`, `buffer_size: 482` frames at 48kHz — roughly **10ms total buffer**, very tight margin for a Pi 4 running 15 Docker containers.
- `audio_devices` table in graywolf.db has NO buffer/period/latency column — only `sample_rate`, `channels`, `format`, `gain_db`. No config-level fix available; buffer size is hardcoded in the compiled cpal binary.

**Fixes attempted, ruled out:**
- Switched `source_path` from `plughw:CARD=Device,DEV=0` to `hw:CARD=Device,DEV=0` (bypassing ALSA plug layer) — **no effect**, error rate unchanged, buffer size unchanged (confirms buffer is cpal-controlled regardless of hw/plughw).
- PipeWire/wireplumber/pipewire-pulse all confirmed masked and dead — not the cause.
- Checked for resource contention via `fuser`/`lsof`/`docker stats` — nothing else holding the device; Docker container CPU load normal/idle during error bursts.

**Timing correlation:** Error rate appears to have gotten dramatically worse coinciding with the Aug 17 antenna swap (whip → roof antenna). Theory: roof antenna increases RX signal activity significantly, meaning Graywolf's demodulator is doing continuous decode work far more often than with the quieter whip — more sustained load against the thin buffer = more XRUN opportunities. NOT confirmed as sole cause — per Charles, "this POLLERR has been addressed several times since starting APRS 2m" — session-log.md (Jul 11-12 2026) previously concluded "POLLERR errors are cosmetic — APRS works through them," suggesting this is a long-standing intermittent bug that the antenna change turned from occasional/self-healing into continuous/device-locking.

**Also relevant:** A `graywolf-watchdog.timer`/`.service` was disabled months ago (was restarting every 5 min, breaking PTT) — that watchdog's frequent restarts may have been incidentally clearing POLLERR lockups before they accumulated. That auto-restart version must stay off (existing hard rule). The current `graywolf-watchdog` is alert-only and active since the Sep 2 rewrite, and a leftover `/usr/local/bin/graywolf-alsa-watchdog.sh` that restarts on POLLERR was made non-executable Nov 3 2026 (see cnjmesh1-operations.md).

**Confirmed NOT blocking:**
- TX/beacon function fully unaffected — multiple successful RF beacons and full APRS OTA host/chase sessions completed successfully on 2026-08-17 despite continuous POLLERR errors.
- iGate message delivery via APRS-IS unaffected — ack/PONG/QSL messages received cleanly over the direct APRS-IS TCP connection regardless of RX/audio-capture state.
- Only affects: your own station's ability to *self-hear* its own RF traffic / decode incoming RF packets reliably. Dashboard shows elevated "Bad FCS" count on RX consistent with corrupted demodulation during error bursts.

**Next diagnostic step when resuming (not yet tried):**
Real-time process scheduling — standard fix for Linux ALSA XRUN issues in pro-audio contexts. Add a systemd override for `graywolf.service`:
```
[Service]
CPUSchedulingPolicy=rr
CPUSchedulingPriority=50
LimitRTPRIO=60
```
Prerequisite check before applying: confirm `graywolf` user's current `ulimit -r` (likely 0, needs LimitRTPRIO grant). Fully reversible — delete the override file to revert. Not yet attempted as of session end 2026-08-17; OTA testing succeeded despite the bug being present, lowering urgency.

**Decision:** Charles has a stated preference not to reach out to the Graywolf developer prematurely (pattern of finding issues resolve themselves before outreach was needed). This bug is documented, low-priority (proven non-blocking), and safe to revisit later — no rush to escalate.

## APRS OTA — session results (2026-08-17)
First live test of APRS OTA (aprsota.org) via K2GIA-1:
- PONG confirmed "heard on RF" — proved rooftop antenna + new SSID working end-to-end
- Hosted first op (K2GIA-1 op 1, FN20rk, "testing rooftop antenna"): **8 QSOs, 13 pts, 2 unanswered**
- Chased K0TFU-6 (Jared, the APRS OTA developer, live from DBARA monthly meeting) and K9CMP-9 — both confirmed
- Full handbook reference saved in Claude's persistent memory (all pages read and cited)
- Correction learned: QSL confirmations must be sent `@chasercallsign QSL ...` addressed to **OTA**, never directly to the chaser — direct messages to chasers do not register as confirmed contacts


## Update 2026-10-13: Reading Graywolf packets from the Pi (from Jul 24 range-test handoff)
- [V] Auth is a **session cookie** named `graywolf_session`, set by `POST /api/auth/login` with a JSON body of username and password. The cookie authenticates later calls. Do not put the password in this repo (see `session-log.md` ~line 855, scrubbed).
- [V] Bearer tokens are **Android-only** (`pkg/webauth/bearer.go`); an earlier chat guessed a bearer method and was wrong.
- [I] The packet ring buffer holds roughly 1000 packets / ~30 min (exact size from source read, not independently re-tested), so the API can't answer "did my message go out?" later. Use aprs.fi or `journalctl -u graywolf`.
- [I] Graywolf is now behind Cloudflare Access (`graywolf.cnjmesh.me`, email+PIN, session-log ~line 867), which was set up after the cookie work — API calls from outside the Pi may need to go to `localhost:8082` instead.
- [S] Versions seen Jul 24: 0.13.13 installed, 0.14.12 available. Not re-checked since.
- Do not conflate: **K2GIA / K2GIA-1 = the 2 m Graywolf station; K2GIA-10 = the LoRa APRS node.** This was the most frequent mistake in that chat.


## Update 2026-10-13: Sep 24 RX loss, RT override, ANSRVR quirk (from aprs-github handoff)
- **POLLERR vs RX:** the "Confirmed NOT blocking" list above is too strong. On Sep 24 a POLLERR flood coincided with dead RX (RX 14 vs TX 1738, DCD dark, ~120 Bad FCS) while TX/beacon worked; a Digirig replug restored RX at once (**[S]** — earlier chat's pasted summary). iGate RF-to-IS needs RX, so it was affected. Cause of the coincidence is unproven.
- **RT scheduling tried (Sep 24):** `/etc/systemd/system/graywolf.service.d/override.conf` with `CPUSchedulingPolicy=rr`, `CPUSchedulingPriority=50`, `LimitRTPRIO=60` was added [S]; it did **not** stop POLLERR. The override is still installed; keep/remove is undecided. Removal (on cnjmesh1): delete that file, `sudo systemctl daemon-reload`, `sudo systemctl restart graywolf`.
- **Unplugged what?** `by-id` creation times show the powered-hub devices re-enumerated ~15:51 and the Digirig ~15:55 [I]. Whether the hub was power-cycled or only the Digirig replugged is unknown.
- **ANSRVR "rejected / retry budget exhausted":** messages to ANSRVR show `ack_state=rejected`, `attempts=4` even when they worked (ANSRVR answers with a text message, not a protocol ACK). Cosmetic [I]. `CQ HOTG` on Sep 24 16:32 EDT and `U HOTG` 16:37 EDT worked [V].
- **Discord bridge:** Graywolf's DB-poller still relays *outbound* messages (including ones to `CQ`) to Discord — Discord shows what Graywolf sent, not that anyone received it. See the BLOCKLIST note in `cnjmesh1-operations.md`.
- Sep 24 19:07 EDT `K2GIA listening from Kendall Park NJ` sent to CQ; Charles reported it in Discord (not checked in the bridge journal).

## K2GIA-1 radio settings (UV-5R M with Digirig) — written Nov 11 2026
The repo had no settings list until now. Where each value comes from:
- **144.390 MHz, VFO mode** [V, Charlie's photo of the radio Oct 31 2026]. No CTCSS/DCS tone (APRS on 144.390 uses none) [standard practice, not from the repo].
- **TX power LOW** [S, Charlie set it Nov 8 2026; the Oct 31 photo showed high].
- **TOT (time-out timer) 30 s** [V, session-log Oct 31 2026: it was 120 s, which cut the stuck transmission after exactly two minutes; the 30 s value is recorded in the same log].
- **Squelch 0, volume about 50%, APO (auto power off) off, VOX off, dual watch (TDR) off** [S, from earlier chats, not re-verified against the repo or the radio].
- **APO:** Charlie could not find an auto-power-off item on the spare UV-5RM (Nov 11 2026 8:34 PM). I could not confirm from the manuals I could read whether this model has one, so nothing is set; if the radio ever switches itself off, Graywolf goes deaf and mute and the health watchdog should flag it.
- **Optional, not required:** beeps, voice prompts, roger beep and battery saver off [my suggestions, never confirmed to matter].
- **Menu numbers are not recorded.** The UV-5RM manual page I could read lists none (only "VOX is usually menu item 4"), so find each item by name on the radio.
- The Graywolf input gain (-11.5 dB) was tuned against the old radio's volume; after a swap, re-check Graywolf's receive level rather than assuming it carries over.
- A different model's guide mentions a "TX tail / STE delay" menu item that Digirig forum users looked for with Baofengs; whether the UV-5R M has it is unconfirmed.

## QRX, the APRS missed-message mailbox (added Dec 8 2026)
- [V, qrx.forkum.net read Dec 8; run by Jesse Forkum N0JLF] QRX holds APRS messages sent to a registered station when no ACK arrives within the wait window (300 s default, 60 to 3600 s). It tells the sender the message is held and nudges the owner on their next position beacon. Free, no account, unencrypted. Limits: 20 messages per callsign, 7 days, 67 characters, 30 commands per 5 minutes.
- Register: send `REG` as an APRS message to `QRX`. Covers every SSID of the base callsign. `UNREG` deletes everything.
- Commands (not case-sensitive): `I` inbox summary, `R` read, `N` next, `D` delete the message just read, `CLR` clear all, `RLY` / `RLY ALL` re-send to the radio as the original sender, `W` waiting by sender, `S` status, `NOTIFY ON|OFF`, `QUIET n`, `IGNORE call`, `HELP`.
- [V, Charlie, Graywolf Messages page] Dec 8 4:51 PM: sent `I` and `R` to QRX from K2GIA-1; replies came back within a minute. The one held message was `AA:ack` from KB2KDC-1 (Dec 6 7:48 PM), the automatic malformed ack to the RF invite (see `lora-aprs-dashboard/RECRUITING.md`), not a human reply. K2GIA-1 had not ACKed it, so QRX held it and sent reminders about every 8 hours.
- Open: whether QRX cleared the message after `R`; `D` should delete it. Send `S` to see K2GIA's registration status.
