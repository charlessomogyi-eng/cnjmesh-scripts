# LoRa APRS chat handoff (rewritten Fri Dec 11, 2026, evening)

The repo is the source of truth: `charlessomogyi-eng/cnjmesh-scripts`, folder `lora-aprs-dashboard/`. This file is the short version. Read in this order: this file, then `K2GIA-9-CONFIG.md`, then the last 60 lines of `NOTES.md` (newest entries at the bottom; older history is there too, don't read all 570 lines). The old Dec 4 to Dec 7 handoff text was dropped because NOTES.md already holds it.

## 0. Where things stand (Fri Dec 11, evening)

**Hosts and what runs where**
- cnjmesh1 (Pi 4B, 10.0.0.181): Graywolf (K2GIA-1, 2 m), graywolf-discord bridge, LoRa Discord bridge v2, MQTT broker, `k2gia9-serial-log` (writes /var/log/k2gia9-serial.log, daily rotation, 7 days). Powered USB hub holds K2GIA-9 and K2GIA-10.
- cnjmesh3 (Pi 3B+, 10.0.0.186): dashboard (port 8090), relay services `aprs-discord-rf`, `aprs-discord-onair`, daily forecast timer, watchdog timer. `aprs-discord-listen` is NOT installed there. Its repo clone has diverged: install files with `git fetch -q` then `git show origin/main:<path> | sudo tee <dest> > /dev/null`.
- Public site `aprs.cnjmesh.me` ("NJ APRS, who's on the air") is a Leaflet map. It has an "iGates & digis" layer that is unticked by default, so iGates such as K2GIA-10 are hidden until it is ticked.

**Installed and live:** relay posts as Discord silent messages (all seven relay channels, Dec 10 18:06); broader "AA:" auto-answer filter and the HOTG (#APRSThursday) filter on both relays; NJAPRS group chat (APRS-IS `g/NJAPRS` into #njaprs-group-chat, works end to end since Dec 9 13:41); the compact message format; shared dedupe key (sender + text, 30 min).
**INSTALLED Dec 12 16:25 on cnjmesh1 (graywolf-discord, backup graywolf-discord-bridge.py.bak-dec12):** (a) the "73" dedupe exception for the 2 m bridge (text starting 73 and 20 characters or fewer also keys on the addressee); (b) the Dec 12 "gated from internet" tag in the grey Via line for internet messages an iGate put on 2 m (commit 32b82d7). Not yet seen on a live post: what the Graywolf database stores in raw_tnc2 for a gated message is unverified, so if a gated post lacks the tag, look at that row first.
**Decision (Dec 10):** the 2 m bridge's dedupe key stays sender + text; do not add the addressee generally.

**Antenna:** Charlie connected K2GIA-1 (2 m) and K2GIA-10 (LoRa) to the roof Comet GP-3 through the CF-416A diplexer (Dec 10 evening). Port plan given to him: 2 m on the 1.3 to 170 MHz port, LoRa on the 350 to 540 MHz port; his photos of the labels were not found, so which pigtail went where is unconfirmed. Checks still open: LoRa receive through the diplexer compared with the earlier reading (-37 dBm, SNR 9.5, from a K2GIA-9 Ramble message), a 2 m transmit check, and that the first silent post arrived silent.

**K2GIA-9 (old LilyGO T3 V1.6.1, CA2RXU Tracker V4.0.2, BLE + KISS, name LoRaTracker9):** every field is in `K2GIA-9-CONFIG.md`, read from Charlie's Dec 9 photos. Paired to Ramble over BLE (can send messages). It has NO position source: V4.0.2 has no fixed lat/lon field (checked in the source and in main), the main loop never reads USB serial, and stock APRSdroid can't pair with the BLE build. So it never appears on the map. Any setting change means a factory reflash (no user button on the T3; the firmware reads IO15 to GND, three presses, untested and the pads are unconfirmed). **Decision (Dec 11): no GPS module and no phone app for -9; the T-Deck Plus (real GPS) will carry the position job.** Charlie asked Ricardo (CA2RXU) whether a newer build can send a fixed position and which pads are the user button; no reply yet. Ideas not chosen: a script on cnjmesh1 sending a KISS beacon to -9 over BLE (needs `bluetoothctl list` on cnjmesh1 first; the BLE service is documented in `K2GIA-9-CONFIG.md`), and the dl9sau TTGO firmware (README lists fixed beacons, KISS over Bluetooth and Lora32 support; unverified on the T3 and whether its Bluetooth is BLE).

**QRX (N0JLF, https://qrx.forkum.net):** REG done Dec 5. Commands: REG, UNREG, I (inbox), R, N, D, CLR, RLY (re-sends the last-read message to the radio as the original sender), RLY ALL, W, A, S/STATS, NOTIFY ON|OFF, QUIET n, SET TIMEOUT s, GET SETTINGS, IGNORE/UNIGNORE, SET IDENT ssid type, WHICH, SPLIT/UNSPLIT, HELP, BUG. Limits: 20 messages, 7 days, 67 characters, 30 commands per 5 minutes, held per base callsign across SSIDs. Charlie will send `CLR` himself; optional `RLY ALL` first and `SET IDENT` for unmanned SSIDs. In Graywolf a QRX replay shows a header line then the body as a separate unlabeled line.

**Invite run (2 m, from K2GIA-1, a few callsigns a night):** the message (63 characters, under the 67 limit): `NJ APRS Discord: https://discord.gg/NQh9t2FYxr join grp: NJAPRS`. Counts only in this public repo: Night 2 (Dec 11) invited six more; 39 remain in Tier 2. The callsign lists live in Charlie's private notes, not here. Never invite KA2UGZ (Jay, STARC, Long Island). The next six are given when Charlie asks; log each batch when he confirms it was sent.

**NJ incidents feed idea (K3YLE-15, Kyle Y):** the account publishes about a regional list of road incidents, construction and road work as APRS objects (names like `TRAF...`, `WORK...`, `FIRE...`; a trailing `_` means killed, `*` live). Its coverage is Philadelphia area plus South Jersey in a 30-line sample; Central and North NJ coverage is unconfirmed. Charlie's 30-line sample was 30 different objects, not repeats; the "keeps rolling" is the whole list being sent, probably re-sent on a timer. **Pending measurement, run on cnjmesh3** (finishes on its own after 10 minutes): `(printf 'user K2GIA-15 pass -1 vers sample 0.1 filter b/K3YLE-15\r\n'; sleep 600) | timeout 600 nc rotate.aprs2.net 14580 | grep -v '^#' > /tmp/k3yle.txt`, then `wc -l /tmp/k3yle.txt; cut -d';' -f2 /tmp/k3yle.txt | cut -c1-9 | sort | uniq -c | sort -rn | head -15`. Planned relay rules: NJ positions only, post new or changed objects once, drop or summarize killed ones, batch the recurring "9AM thru 3PM" construction objects. Needs from Charlie: a channel (#nj-incidents), a webhook, a region choice. Kyle Y (Dec 11) also publishes an RF bridge script (aprs_radio.py v1.5) and a ranked, location-filtered web service (/api/packets); details in the Dec 11 21:30 NOTES.md entry. Charlie asked to keep this thread open to come back to it. **Dec 12: PARKED.** 10-minute capture was all SE PA and /api/packets for Central NJ (40.49,-74.45, 25 mi, min=low) returned 0; re-run that query later to see if NJ gets added.

## 0b. Update, Sat Dec 12, 20:08 (end of the APRS Connect chat)

Read APRS-CONNECT.md first (sections 9, 13, 14); it holds every screen and our settings. Key state:
- APRS Connect (Pro trial ends about Dec 15, converts to paid unless cancelled in Google Play) is on Station identity K2GIA-7 with the TD-H9 channel connected; the LoRa channel for -9 is switched OFF; NJAPRS group works (posts show in #njaprs-group-chat). Only one BLE radio at a time.
- Proven: -9 to -10 over the air through the roof antenna and diplexer (-55 dBm, SNR about 10; earlier reading -37 dBm in a different setup, so loss not measured). Internet delivery from the app to K2GIA-1 works.
- NOT proven: 2 m RF delivery from -7 to K2GIA-1 (RF-only test, look in #2m-aprs-rf-relay). Whether "Where messages go" is back on All channels. Whether IGate and Digipeater screens (swipe up on the tab bar) are off.
- K2GIA-7 is not on the NJ map. Cause UNKNOWN. A "no GPS fix" idea was only a guess: nothing in the repo records the radio's GPS fix state. To find out: check on the radio itself (GPS status), Timed Beacon on, PTT Linkage off, APRS RX CH set, then watch for the beacon in Graywolf. Do not blame the GPS hardware without that check.
- QRX: registered for K2GIA; two of Charlie's own test messages are held (QRX names the base callsign, no SSID; that is QRX behaviour). Tap CHECK THE MAILBOX, then CLEAR ALL.
- Next steps list: APRS-CONNECT.md section 13 (add K2GIA-6 as Other callsign with Acknowledge on, RF-only test, per-channel-callsign feature request to AxelStack not drafted, Pro decision).
- Lessons from this chat: do not state inferences as facts (the QRX "sent to the bare callsign" claim and "same desk" claim were both wrong); read his question against the message just before it.

## 1. Open to-do list (APRS)

**Pending for Dec 14 (agreed Dec 13 21:11):**
- APRS Connect Pro: **decided Dec 14, Charlie keeps Pro. Do not ask again.** Per-channel-callsign request to AxelStack: still open.
- Green K2GIA-7: Menu 7.38 GNSS satellite count, 7.39 Site Type, Timed Beacon on, PTT Linkage off, Timing, APRS RX/TX CH, squelch 1, APRS Switch; then watch Graywolf for a -7 position beacon.
- APRS Connect: battery 'Exempt'; IGate/Digipeater screens off; add K2GIA-6 as Other callsign with Acknowledge ON; RF-only direct message -7 to K2GIA-1 (tap Change, composer defaults to -6); QRX CLR via All commands.
- APRS Connect: download the **New Jersey offline map** (Settings, Offline maps, on Wi-Fi; shows "Stored" when done). Consider "Group a station's SSIDs" Off (APRS-CONNECT.md section 16).
- Orange TD-H9: backlight back to a timeout; move to 146.520 if not done; optional Voice Alert channel (144.390, CTCSS 100 TX/RX, mobile use only).
- Invite run: nights 1-2 recorded, 39 Tier 2 left; night 3 not recorded (ask Charlie).
- Waiting/undecided: Jon N7UV reply; idea to mark stations K2GIA-1 hears directly on the NJ map (offered, no answer).

**APRS Connect to-do from the review video (Dec 14 18:10; details in APRS-CONNECT.md sections 16 and 17):**

*A. Account, desktop, plan*
- Pro: **decided, Charlie is keeping it (Dec 14 18:09). Do not ask again.** Pro covers sync and the desktop's radio channels.
- Create the account (Settings, Account, optional) and sign in on the phone.
- Install the Windows app (aprsconnect.com/download/windows). Keep beaconing OFF at first, give it its own SSID, and check what each device sends/receives before turning sync on so the desktop does not overwrite the phone.
- Run Settings, Data, Backup once the phone is set up the way he wants.

*B. Messages settings (check Charlie's phone, record the values in NOTES.md)*
- Delivery option: set **RF only** for the -7 to K2GIA-1 test, then put it back.
- Send via: leave on Everywhere.
- Retry when heard: Ask each time; reviewer uses six attempts. Check Charlie's attempts value.
- "Group a station's SSIDs": his call (On = one thread for all K2GIA-*).
- Group messages: check ALL, CQ, QST are on; consider a shared NJ group name (up to 9 letters/digits, e.g. NJAPRS), idea only, untested.

*C. Maps and display*
- Download the New Jersey offline map (Wi-Fi; shows "Stored").
- Display settings: look at Keep screen on (Off / Map / Always), Units, Clock, Screen rotation; record his values.

*D. Services to try (guided screens, no commands to remember)*
- WHO-IS (look up a callsign), REPEAT (nearest NJ repeaters), WXNOW (weather near his last beacon), ANSRVR Groups & Nets (ties to the NJLORA group idea in item 7), QRX (clear the two held messages), APRS OTA.
- Show APRS commands toggle: leave Off unless he wants to see the raw command.

*E. Checks and support*
- Packet log export during the RF-only test, to see what the app heard raw.
- Privacy settings (Station queries, usage data, crash reports): record his values.
- Per-channel-callsign request to AxelStack through APRSConnect Support (still not drafted).

1. ~~Install the bridge update on cnjmesh1~~ done Dec 12 16:25; watch the first gated post and the first "73" to two stations.
2. QRX cleanup (CLR, optional RLY ALL, SET IDENT).
3. Diplexer checks (section 0).
4. Graywolf: make sure the APRS-IS filter includes `g/NJAPRS`; add a KISS entry below GPS; try a CA2RXU-15 `?HFR W 1000`; Graywolf IS to RF rule "Message Dest NJAPRS" in simulation first (loop and duplicate behavior unverified); Graywolf 0.14.14 upgrade (Mic-E fix; re-check the bridge after).
5. APRS Connect: -9 is hooked up and tested (Dec 12). **The green TD-H9 (K2GIA-7) is added as a second channel (connected, Dec 12 18:21); the LoRa channel is switched off because only one BLE link is live. Station identity in the app was changed to K2GIA-7 at 18:29. Next steps are in `APRS-CONNECT.md` section 13 (RF-only test with a Discord check, add K2GIA-6 as an Other callsign, set Where messages go back to All channels).** Original note: Next: add the TD-H9 (K2GIA-7, BLE name TD-H9-7867) as a second radio channel; steps and caveats are in `APRS-CONNECT.md` section 9 (only ONE Bluetooth link is live at a time, so -9 and the TD-H9 can't both be connected). Pro trial ends about Dec 15. Charlie does not want APRS Connect or his phone sending K2GIA-9's position. Read `APRS-CONNECT.md` for every menu and setting instead of asking for screenshots.
6. Waiting on others: the GCARC talk date; the NA7Q APRSdroid BLE pairing; a diagnosis of the 14:09 split-message case.
6a. Marine forecast feed (Dec 12): Rick KD2ETU (Discord bluetmr, repo github.com/rheiss/aprs_nynj_marinewx) hosts it all himself; DONE Dec 12 16:45-16:58: channel `#nj-ny-marine-weather` made and webhook DMed to Rick (silent flag suggested as optional; "post only on change" not asked) (was planned as `#nj-marine-weather`) (topic: "NWS coastal marine forecast, NY Harbor to Cape May. Unofficial, check weather.gov/marine. Fed by bluetmr (KD2ETU)."), gives him Manage Webhooks on that channel, and asks for silent posts, at most one or two a day, and post only on change. Details in the Dec 12 NOTES.md entries.
6b. Items that lived only in the old chat (nothing here is the text of any draft or callsign list):
   - Jay (the ham whose solar iGate notes are in a private doc): Charlie has unsent reply drafts in the old chat. Get Jay's OK before passing any of his tips on to others. The doc and the drafts stay out of this public repo.
   - Ricardo (CA2RXU): answered "use the TNC mode (this won't ask for GPS)" on Dec 11 8:03 PM, which covers messaging, not a fixed position. Charlie chose to let it go (Dec 11 8:12 PM). Do not chase it; K2GIA-9 waits for the T-Deck Plus.
   - Invite run: re-rank the remaining Tier 2 so operators who also run digis or iGates go first (offered to Charlie, not answered). Callsign lists stay private; counts only here.
   - ~~Map check: tick the "iGates & digis" layer and search K2GIA-10~~ DONE Dec 12 22:01: shows as "LoRa digi", last heard 11 min ago.
6c. **T-Deck Plus (K2GIA-8, 433 MHz LoRa) on the map** (to-do added Dec 12 22:04 at Charlie's request): when it arrives, read the CA2RXU tracker wiki entry for the T-Deck Plus, then try both firmware candidates (CA2RXU tracker, supported since 2024.10.11; Platy APRS, NOTES.md line ~252). No digipeater or iGate on the handheld. First test outside or by a window for a GPS fix, then check it shows as an orange LoRa dot on aprs.cnjmesh.me (K2GIA-10 should hear and gate it at home). Status of the order/arrival not recorded.
6d. **T-Beam 1W (433 MHz) ordered Dec 16 18:55** (Charlie's words: "the 1 watt tbeam 433 MHz"). CA2RXU tracker firmware supports it (env `ttgo-t-beam-1W` per NOTES.md Dec 6 source check; the CA2RXU web flasher lists "T-Beam 1W"). LilyGO wiki: ESP32-S3, SX1262, L76K GPS, OLED, AXP2101, 433 MHz version max 32 dBm, fan. Jon N7UV uses a T-Beam 1W as his mobile. SSID not chosen (-8 reserved for the T-Deck Plus, -9 is the T3). When it arrives: give full flashing steps first (ESP32-S3 needs download mode), then record every setting in NOTES.md. Shipping status unknown.
6e. **Why is the NJ who's-on-the-air map sparse today? (to-do added Dec 17 16:51)** At 4:48 PM the map (aprs.cnjmesh.me) showed 19 stations today (16 on 2 m, 3 LoRa), "iGates & digis (0)", page updated 12 s ago. Charlie says it is normally much busier (many blue dots), so a problem is possible but unconfirmed. Not yet checked: run on cnjmesh3 (each finishes by itself) `systemctl status aprs-discord-onair --no-pager | head -15`, then `journalctl -u aprs-discord-onair --since "3 days ago" --no-pager | grep "on-air counts" | tail -40` (compare today's hourly counts with earlier days), then `journalctl -u aprs-discord-onair --since today --no-pager | grep -i -E "error|disconnect|reconnect|timeout|traceback" | tail -20`. Also check whether the iGates & digis count of 0 is normal (K2GIA-10 was in that layer on Dec 12). Charlie has not run these yet; do not assume output.
7. Bigger ideas: Flash Night Jan 21, 2027 and a Discord poll; NJLORA ANSRVR group and a daily NJ weather relay; a solar LoRa iGate (a ham's recipe is in a private doc outside the repo; measure the real draw before choosing a battery); the second RX-only ESP32 (status unknown); T-Deck Plus flash on arrival (read the tracker wiki entry for the T-Deck Plus first; SSID K2GIA-8); T-Beam 1W 433 MHz; SignalStuff antenna; H9 Toolbox KISS TNC beta; a LoRa APRS menu on cnjmesh.me; an NJ fire/EMS dispatch source hunt; hiding the coax.
8. Not this folder: cnjmesh3's disk-temp and peer-check alerts post to the public #cnjmesh MeshCore channel; `watchdogs/disk-temp-watchdog/watchdog.py` still holds half of an old deleted webhook URL.

## 2. Who and how to work with him

Charlie (K2GIA), Kendall Park NJ, General class. Goal: make New Jersey as busy with LoRa APRS as Arizona (inspired by N7UV). He also runs the "APRS - NEW JERSEY" Discord (invite https://discord.gg/NQh9t2FYxr).

- Call him Charlie, rarely. Direct partnership tone. Plain chat, no multiple-choice prompts. When he's tired, short answers.
- Check, don't guess: search and read the repo first; say "unconfirmed" instead of guessing; don't send him to ask other hams.
- He runs every command himself. Each command in its own fenced block, say whether it finishes by itself or tails (needs Ctrl+C), and name the node (cnjmesh1 or cnjmesh3). Assume a step was not run unless he pasted its output. Give full step-by-step instructions before any process. Never say a change "needs his OK".
- **Screenshots: before asking him to resend one, look in the chat's upload folder (`/mnt/user-data/uploads`, files keep their upload time, e.g. his Dec 9 photos). Photos of any device or app config must be written into the repo notes field by field so he never resends them (he reminded us of this twice). Check the repo notes first.**
- Repo is public: no webhooks, real passwords (except openly published community broker ones), private keys, exact home coordinates, neighbors' equipment, personal emails, or invite callsign lists (counts only). Keep firearms material out.
- Push repo changes yourself (`git pull` before every push, commit footer with the Co-Authored-By and session lines). This chat changes only `lora-aprs-dashboard/`.
- Discord lens for new ideas: one-way only, APRS to Discord, never Discord to APRS. Don't test-post through a webhook until the channel is known. He doesn't want a ready-made Discord post at the end of replies unless he asks. Messages he sends over APRS stay within 67 characters.
- Offer one or two concrete improvements with a pick; don't wait to be asked.

## 3. Setup facts

- 433.775 MHz, SF12, BW125, CR 4/5. K2GIA-10: iGate and digipeater, T3 V1.6.1, CA2RXU iGate V4.0.4, CAD on, 10.0.0.74, syslog to cnjmesh1, KISS TCP 8001 is TX-injection only. APRS-IS filter m/175.
- SSIDs: -1 Graywolf (2 m digi and iGate; don't reuse its login), -5 APRSdroid (internet), -6 APRS Connect on his phone (give this one out for messaging) (Dec 12 18:29: the app's Station identity is now -7 so the TD-H9 goes out as -7; which of -6/-7 he keeps for the phone is undecided), -7 TD-H9, -8 reserved for the T-Deck Plus, -9 T3 tracker, -10 LoRa iGate, -11 PropView, -12 Discord relay APRS-IS login, -13 on-air relay login, -14 find_lora_stations, -15 used for APRS-IS read-only samples.
- Messages to -1 and -10 land on unattended boxes; people should message -6.
- APRS-IS: `rotate.aprs2.net:14580`; read-only login `pass -1` works for samples.

## 4. What is in `lora-aprs-dashboard/`

`app/` dashboard; `relay/` one-way APRS to Discord relay (modes forecast, rf, onair, watchdog, listen; see `relay/README.md`); `deploy/`; `discord/daily-tidbits.md`; `tests/`; `NOTES.md` running log; `K2GIA-9-CONFIG.md` every field of -9's setup page; `APRS-CONNECT.md` every APRS Connect screen, option and our settings; `K2GIA-10-CONSOLE-REFERENCE.md` (written for 3.2.4, K2GIA-10 now runs V4.0.4); `LORA-APRS-START-GUIDE.md`, `INSTALL.md`, `README.md`. Relay config (webhooks, ONAIR town centre) lives only in `relay.env` on the Pis.

## 5. Lessons already learned

- Don't state a repo line as current fact without checking the other mentions; don't say "we forgot" something when the firmware never had it (K2GIA-9 has no lat/lon field: nothing was skipped on Dec 9).
- A summary loses detail. Re-read the repo and the upload folder instead of working from memory of earlier turns; say so plainly when something is not recorded.
- RF is broadcast; apps just hide messages not addressed to you. Bulletins reach almost no one. Quote his invite text exactly (link first).
- Don't offer to message an unattended iGate or hand him a question for another ham unless the premise is verified.
- This long chat ran on Opus and burned his token allowance; Sonnet is enough for this work, and the repo handoff is the way to keep new chats small.
