# LoRa APRS chat handoff (updated Fri Dec 4, 2026, evening)

Paste or attach this to start a new LoRa APRS chat. The repo is the source of truth: `charlessomogyi-eng/cnjmesh-scripts`, folder `lora-aprs-dashboard/`. Read `NOTES.md` there first for the full running log.

## 0. Where things stand (Fri Dec 4, evening). Read this first.

**Live on cnjmesh3** (`/opt/aprs-discord-relay/`, config in `relay.env`, never in the repo):
- Daily forecast timer (07:00 EST) posting to #nj-lora-aprs-weather-via-wxbot in the APRS New Jersey Discord. The Dec 3 manual run worked, and Charlie confirmed the first scheduled 7 AM post on Dec 4 appeared.
- `aprs-discord-rf.service`: posts K2GIA-10's text messages to #lora-aprs-rf-relay (heard on RF) and #lora-aprs-internet-relay (transmitted by K2GIA-10, i.e. internet gated to LoRa). Webhooks are in `relay.env` as `DISCORD_WEBHOOK_RF` and `DISCORD_WEBHOOK_IS`. It also watches its own two webhooks: 3 failed posts in a row, or Discord answering 404/401 on an hourly GET, raise one alert to the private channel (recovery message when fixed).
- `aprs-discord-watchdog.timer` (every 10 min) alerting #cnj-infrastructure-alerts (private, CNJ Mesh server): units active, forecast ran, dashboard answers, K2GIA-10 not silent for 3 h.
- Installed version: the Dec 4 18:13 install (commit bc168c6, with webhook-health alerts); Charlie pasted the refresh and the service came back active. To verify: `grep -rl "class Health" /opt/aprs-discord-relay/` on cnjmesh3.
- Tests: 80 collected; 76 pass and 4 skip when mosquitto or the firmware harness is missing (the skips are not failures).

**Proven tonight (6:58 PM):** Charlie sent a message from K2GIA-9 (APRSdroid over Bluetooth, out over LoRa) to KD2ETU. K2GIA-10 heard it and the relay posted it to #lora-aprs-rf-relay within a minute. **Not yet seen:** any post in #lora-aprs-internet-relay (Charlie confirmed empty at 21:14 Dec 4). **Dec 5, before QRX, on cnjmesh3:** `grep -rl "class Health" /opt/aprs-discord-relay/` and `sudo journalctl -u aprs-discord-rf --since today --no-pager | tail -40`. **Unchecked:** whether the dashboard has logged any `tx` message rows (digipeated copies or replies) and whether any of them leaked into that channel; Charlie has not confirmed the channel is empty. Check with `sudo journalctl -u aprs-discord-rf --since today --no-pager | tail -40` on cnjmesh3.

**Built and installed on cnjmesh3 Dec 5 11:31 (service active):** (1) the relay never posted anything K2GIA-10 transmitted, because TX message rows are stored as `SENDER ---> DEST:text` and the relay only read the RX shape; now parsed (real V4 line in the tests). That is why #lora-aprs-internet-relay was always empty; Rick's Dec 4 reply WAS transmitted by K2GIA-10. (2) Messages with an id are deduped on it for 30 minutes (APRSdroid retries); 120 s for messages without one.

**Changed tonight:**
- K2GIA-10's APRS-IS filter `m/150` to `m/175` (kilometers, about 109 miles; `m` = "My Range", centered on the iGate's own last beacon position; 175 km covers all of NJ from South Brunswick, farthest corner Cape May Point at about 169 km). Charlie saved it on the iGate page; the board rebooted and is transmitting. Repo docs updated. Expect little effect on Discord: an internet message is only sent over LoRa if its addressee was heard on RF.
- Beacon via APRS-IS is ON (15 min, about 110 m position ambiguity, also via RF). Confirmed on the V4 page. The older NOTES line saying "RF only" is marked out of date.

**What K2GIA-10 hears:** within 200 km the dashboard has only W2MMD-10 (Gloucester County Amateur Radio Club, Pitman, about 94 km, heard about 12 h earlier) and Charlie's own K2GIA-9. RF in his area is thin, which is the point of the project. The dashboard only lists what K2GIA-10's antenna heard over LoRa (`kind = 'rx'`).

**The map is the better source for finding NJ stations:** https://lora.ham-radio-op.net/?center=40.2607,-74.8334&zoom=8 (EA2RCF, Track Direct, fed from APRS-IS, so it shows any LoRa station any iGate uploaded). It is JavaScript-only, so ask Charlie for screenshots; its "Latest heard" page is worldwide (mostly Europe), no coordinates. Seen on it: clusters around NYC and Long Island, a few in eastern PA, KD2ETU-10 (LoRa iGate and digipeater, tocall APLG01 = OE5BPA software, active) and AC2F-10 (iGate, tocall APLRG1 = CA2RXU firmware, active). Both -10 stations are unattended iGates; an APRS message to them is not read by a person.

**Invite outreach (Charlie's plan: a few each night):** Discord invite changed Dec 6 14:42 to https://discord.gg/NQh9t2FYxr (old zeyHrRfFW5 link was used in Dec 4-6 messages and the BLN1 bulletin). APRS message text, 65 characters, link first so a short display can't cut it off: `https://discord.gg/NQh9t2FYxr NJ 2m & LoRa APRS Discord, pls join` (or without https://, 63: `discord.gg/NQh9t2FYxr - NJ 2m & LoRa APRS Discord, please join!`). APRS messages max 67 characters. Old details: Discord invite https://discord.gg/zeyHrRfFW5 (never expires). APRS message text, 58 characters: `Hi from K2GIA! NJ LoRa APRS Discord: discord.gg/zeyHrRfFW5`. For KD2ETU tonight: APRS message from K2GIA-9 over RF (no ack, as expected; retries ran), an email to the address on his QRZ page (bounced: address dead), and a Messenger note Charlie sent. AC2F is next and still open: no contact details found yet, only the map popup (AC2F-10, CA2RXU iGate); needs QRZ lookup by Charlie. Keep personal details from QRZ and Facebook out of the repo.

**APRSdroid facts that matter (all in `docs/k2gia-5-aprsdroid-reference.md` and `docs/lora-aprs-reference.md`):**
- One config at a time. Internet mode sends as K2GIA-5 over APRS-IS. Bluetooth mode (TNC KISS, Bluetooth SPP, Client Mode, pick `LoRaAPRSTracker` inside APRSdroid, skip Android pairing) sends as K2GIA-9 over LoRa RF. Switching overwrites the other; switching back is a manual reconfiguration.
- Messages are queued until **Start Tracking** is on (found in Internet mode). **Unconfirmed for Bluetooth mode:** tonight's K2GIA-9 message went out, but nobody checked whether tracking was on. Ask Charlie before the QRX test.
- The Bluetooth link does not reconnect by itself. If the phone leaves range, retries stop and acks are missed, but K2GIA-10 still posts replies it hears to #lora-aprs-rf-relay.
- Charlie wants to send by radio, not by phone app, when he can.

**Other things from tonight:**
- Bots research (WXBOT, WHO-IS/FIND, 9M2PJU-4, ANSRVR, ioreth, QRX, SMSGTE/EMAIL-2, services.aprslive.com registry), Discord lens: best idea is an ioreth net bot whose check-in list posts daily; WHO-IS lookups could feed a "new station heard" post. Old LoRa APRS bot queries (WHO-IS, CQ, ISS, WXBOT) from July are still on the retry list; WXBOT is confirmed working.
- A new member of the global Discord (a Heltec V3.2 on 432 MHz) asked how to connect APRSdroid. Charlie shared the APRSdroid-side steps only and did not want to guess at the other person's radio settings.
- Charlie said this chat had become long and messy. Fresh chat is expected.

**Next, in order**
0. **On-air channel LIVE Dec 6 14:15 (#whos-on-the-air-nj, aprs-discord-onair.service on cnjmesh3):** relay mode `onair` (see relay/README.md). Steps: Charlie makes a public channel + webhook; add ONAIR_ lines to relay.env (town-centre lat/lon); dry-run count for a day on cnjmesh3; then enable aprs-discord-onair. Also reinstall the relay script (new rf noise filters). NWS alerts feed is a separate open question (NJ-wide? which channel?).
   - Dec 6 15:10 installed: 💬 message senders heard over RF now post too; 🆕 tag for never-before-seen stations starts Dec 13 (7-day warm-up, list in the on-air state file). Malformed-ack filter ("AA:ack") was built then reverted — on hold.
   - Ideas Charlie liked, not built: Sunday weekly NJ APRS report; digi watch (alert when KB2EAR-1/-13 etc. go silent). Recruit targets: KE2CNN/KE2CNN-7 (messaging near Matawan), stations in #whos-on-the-air-nj. Invite text: `https://discord.gg/NQh9t2FYxr NJ 2m & LoRa APRS Discord, pls join`.
1. Done: the Dec 4 7 AM forecast post appeared (Charlie confirmed).
2. Done Dec 5: message-id dedupe built and installed.
9. **To-do (Charlie, Dec 6): "public channel" via APRS message group codes.** Many APRS radios can watch group names (WB4APR: add `*` to the radio's MESSAGE GROUP list to see all messages on air). If NJ hams set a group like NJLORA on their radios, messages addressed to it show for everyone over RF, no server, no 12-hour expiry. Check which devices support group codes: CA2RXU tracker/iGate, APRSdroid, TD-H9 (stock and H9 Toolbox), Kelvin's apps, Platy, lora-aprs-pager. Discord lens: the rf relay already posts messages addressed to any name. Also confirmed Dec 6: ANSRVR membership lasts 12 h (CQSRVR docs, APRS queries PDF, #APRSThursday page), so ANSRVR groups suit net nights, not standing lists. Bulletin BLN1 with the Discord invite to be sent from K2GIA-1.
3. Watch #lora-aprs-rf-relay and #lora-aprs-internet-relay. If a copy of a K2GIA-10 digipeated packet shows in the Internet channel, the relay mislabels digipeated copies (kind tx) and needs a filter.
4. Keep inviting: AC2F, then more callsigns Charlie reads off the map (screenshots). Skip -10 iGates; look for trackers or an operator's other SSID, or an email on QRZ.
5. Gap: nothing watches cnjmesh3 itself from outside (the watchdog runs there). Idea: a check from cnjmesh1. First read what the existing peer-check service covers.
6. **Done Dec 5 11:34 (REG worked, reply posted to the Internet channel; see NOTES):** set up QRX (missed-message mailbox, https://qrx.forkum.net, operator N0JLF). From K2GIA-9 in APRSdroid send `REG` to QRX (covers K2GIA and every SSID), then `HELP`. Watch #lora-aprs-rf-relay and #lora-aprs-internet-relay: if K2GIA-10 transmits QRX's reply or a "New msg" notice, the Internet channel finally gets a real post. Unverified: whether QRX works for an RF-only LoRa station (site never mentions LoRa). QRX holds 7 days / 20 messages, waits 300 s for an ack, notifies on the next position beacon, ignores digi/iGate beacons.
7. NJLORA ANSRVR group; ioreth net idea; retry the old bot queries.
7. T-Deck Plus arrival steps (section 7 below), PropView watchdog timer, K2GIA-10 beacon/path checks.
8. For the repo chat (not this folder): cnjmesh3's disk-temp-watchdog and peer-check alerts post to the public #cnjmesh channel in the MeshCore Discord; `watchdogs/disk-temp-watchdog/watchdog.py` still holds the token half of an old, deleted webhook URL; cnjmesh3's clone has unpushed August commits (do not merge there; install files with `git fetch` then `git show origin/main:<path> | sudo tee <dest>`).

## 1. Who and the goal

Charlie (K2GIA), Kendall Park NJ, General class. Goal: make New Jersey busy with LoRa APRS the way Arizona is (inspired by N7UV's network). He wants to build a local community: a dashboard, Discord relays, and more NJ stations on air.

## 2. Working rules (Charlie's standing preferences)

- Call him Charlie, rarely. Partnership tone, direct, not tentative.
- Plain text chat. No multiple-choice prompts.
- "Check it, don't guess": search the web and check the repo before suggesting anything. Dig deep into tips from other hams, but verify them independently (one Discord source, Jon N7UV, has been wrong before on CAD claims).
- He runs every command himself. Don't say changes "need his OK"; just give the commands. Each command in its own fenced block, one per block, and say whether it finishes by itself or needs Ctrl+C.
- Always give full step-by-step instructions before starting any process.
- Mobile app: short answers (one to two screens), lead with the answer. When he says he's tired, shrink to the fewest steps.
- Repo is public: no webhooks, no real passwords (openly published community broker passwords are fine), no private keys, no exact home coordinates, nothing about neighbors' equipment. Keep firearms material out of radio chats and the repo.
- Push repo changes yourself (`git pull` before every push). Another chat handles the rest of the repo; this chat changes only `lora-aprs-dashboard/`.
- Real .docx files for anything he downloads to his phone.
- **Discord lens:** for any new LoRa APRS idea, also say how it could be relayed to Discord. Relays are one-way only: APRS to Discord, never Discord to APRS.
- **Daily tidbits:** baby steps. He decides what and when to post in his NJ APRS Discord. Don't end replies with ready-made posts; offer one only when he asks or something is really worth sharing. Queue lives in `discord/daily-tidbits.md`.

## 3. His LoRa APRS setup

- Frequency 433.775 MHz, SF12, BW125, CR 4/5.
- **K2GIA-10**: iGate, LilyGO T3 V1.6.1 (SX1278), CA2RXU iGate firmware V4.0.4, CAD on, Rx+Tx, at 10.0.0.74. Syslog (UDP 1514) goes to cnjmesh1 (10.0.0.181); MQTT broker is on cnjmesh1. KISS server on port 8001 only transmits what is sent to it (never echoes received frames).
- Hosts: cnjmesh1 (Pi 4B, 10.0.0.181), cnjmesh3 (Pi 3B+, 10.0.0.186, runs the dashboard).
- SSIDs: K2GIA-1 = 2 m Graywolf on cnjmesh1 (digipeater + iGate, holds an APRS-IS login; don't reuse), -5 APRSdroid, -7 TD-H9, -9 T3 tracker, -10 LoRa iGate, -11 PropView, -8 reserved for the T-Deck Plus, **-12 = the new Discord relay's APRS-IS login**, -13 = on-air relay's APRS-IS login (cnjmesh3), -14 = find_lora_stations tool, **-6 = APRS Connect on Charlie's phone (Dec 8)**.
- Hardware ordered: T-Deck Plus (433 MHz, GPS, external antenna) arriving soon, to run CA2RXU tracker firmware as K2GIA-8. He has two T3s bought direct from LilyGO. He is not buying the RPC Electronics ESP32-LoRa SAK ($65 board only).
- Keep in mind: SignalStuff Signal Stick 440 SMA-M (about $22) as a possible antenna; check connector types on the T3 V1.6.1 and T-Deck Plus before buying anything.

## 4. What exists in `lora-aprs-dashboard/`

| Path | What |
|---|---|
| `app/` | The dashboard: collector plus web page, runs on cnjmesh3 port 8090. Reads K2GIA-10's syslog (and optional MQTT). `/api/summary`, `/api/packets?limit=N` (max 500; fields include kind rx/tx/crc, sender, transmitter, rssi, snr, type, info, header, ts). Modeled on N7UV's RXT dashboard. Parser labels weather packets but doesn't decode them. |
| `deploy/` | env example, systemd unit, PropView files. |
| `relay/` | **New today.** One-way APRS to Discord relay (see section 5). |
| `wxbot-relay/wxbot_test.py` | One-off test that messages WXBOT and prints replies. Charlie has not run it yet. |
| `discord/daily-tidbits.md` | Queue of 8 tidbits, ideas, and a pace note. Posted log: Dec 3 he shared the SQ2CPA flasher page himself. |
| `NOTES.md` | Running log of every decision and research result. |
| `LORA-APRS-START-GUIDE.md`, `K2GIA-10-CONSOLE-REFERENCE.md`, `INSTALL.md`, `README.md` | Guides and reference. |
| `tests/` | 72 tests: 68 pass, 4 skip without mosquitto or the firmware harness (includes `test_relay.py`). |

## 5. The Discord relay (live since Dec 3; see section 0 for current state)

`relay/aprs_discord_relay.py`, standard library only, logs into APRS-IS as K2GIA-12, never transmits on RF, nothing goes Discord to APRS.

- `forecast` mode: sends WXBOT (KI6WJP) a zip code per region, joins the reply lines, posts one Discord message, exits. Regions: North NJ (07860, Sussex County; Newark is too close to count as north), Central NJ (Charlie's own zip, kept only in the Pi's `relay.env`, never in the repo), South NJ (08401). Daily systemd timer at 07:00.
- `rf` mode (added after the first handoff version): reads the dashboard and posts K2GIA-10's text messages to Discord like the 2 m relay does: RF messages (heard) to `DISCORD_WEBHOOK_RF`, Internet messages (transmitted, i.e. APRS-IS gated to LoRa) to `DISCORD_WEBHOOK_IS`, same filters/blocklist; steps in `relay/README.md`. The two channels and webhooks now exist and the service is live (section 0).
- `watchdog` mode (every 10 min, alerts a private channel; set-up in `relay/README.md`).
- `listen` mode: posts messages addressed to K2GIA-12 (for the NJLORA group via ANSRVR) and decoded weather packets from `WX_WATCH` stations. Not needed yet. The format of ANSRVR group deliveries has never been seen, so first run is `--dry-run`.
- `--dry-run` prints instead of posting. Webhook only in `relay.env` (mode 600, git-ignored), never logged. Mentions disabled. Rate limited.
- Full set-up steps (6 steps, about 10 minutes) are in `relay/README.md`.

**Status at 21:47 Dec 3:** installed and running on cnjmesh3 (/opt/aprs-discord-relay/): daily forecast timer (first scheduled run Fri Dec 4 07:00 EST) and the 10-minute watchdog (alerts #cnj-infrastructure-alerts). The real forecast post worked (three posts, WXBOT answers). WXBOT replies are one line per region (current period only). Still to do: rf mode (needs its own channel and webhook in APRS New Jersey), NJLORA, listen mode. See the webhook map in NOTES.md. Charlie dislikes extra webhook fuss: webhook URLs in chat are fine, just keep them out of the public repo, and never test-post through a webhook until its channel is known. cnjmesh3's repo clone has unpushed August commits, so `git pull` fails there: copy files with `git fetch -q` then `git show origin/main:<path>`.

## 6. The two LoRa APRS websites (checked today)

- **lora-aprs.live**: iGate syslog-fed. Only /search.html and /map.html (map is JavaScript-loaded). No API, docs, or syslog address published. Nothing to relay from it. K2GIA-10's syslog does not go there. Community aggregator option: m7xsj.co.uk:1516, which mirrors to lora-aprs.live (built for CA2RXU's syslog format, beta; guide at m7xsj.pages.dev).
- **lora.ham-radio-op.net**: EA2RCF map built on APRS Track Direct, fed from APRS-IS. Pages: /views/search.php, /views/latest.php, /views/about.php, /views/faq.php. No feed or API mentioned. Pointed out by Innismir/N1WBV, a local NJ operator.
- Neither gives a feed for Discord. For "new NJ station heard" posts, use our own dashboard API or APRS-IS.
- Also keep: https://flasher.lora-aprs.pl/en/article/lora-aprs-ca2rxu (SQ2CPA's flasher page; lists RPC Electronics support, and the phone-as-Bluetooth-KISS-TNC idea Charlie likes: APRSdroid on Android, aprs.fi on iOS).

## 7. To-do list: LoRa APRS first

**Next, in order**
1. Webhook and relay set-up (section 5). Then watch the first few daily forecasts.
2. Run `wxbot-relay/wxbot_test.py` (usage in its docstring) if the relay dry run fails; also try FWN/TTN/ACY airport codes for METAR (unconfirmed that WXBOT supports them).
3. **NJLORA group** (his idea, on his todo list): check name availability by sending `?` to ANSRVR from a non-LoRa station, create with `CQ NJLORA <text>`, test whether K2GIA-10 (Rx+Tx) delivers group messages to LoRa stations that it recently heard. Then point the relay's `listen` mode at it (`NJLORA_GROUP`, `NJLORA_JOIN=1`). Membership expiry (12 h) is disputed between sources; verify.
4. Run the "who does K2GIA-10 hear" check: `curl` the dashboard's `/api/packets?limit=500` on cnjmesh3 and list distinct senders, and look up K2GIA-10 on aprs.fi. Goal: find local NJ stations (there is a local cluster, not just KD2ZHO-2 about 30 miles away).
5. **T-Deck Plus arrival:** read the CA2RXU tracker wiki, flasher entry "T-Deck Plus", settle SSID K2GIA-8, set up the phone-app/pairing route, then Platy. (Per Jon, the T-Deck keyboard lacks an "=" key; unverified.)
6. Optional modules for the relay: "new NJ station heard" and a daily digest from the dashboard; WX packet decoding is already built in for when a weather station exists.
7. Weather station: only if Charlie decides. Researched, nothing bought. Best fit: Ecowitt GW2000 + WS90 (about $200-230) plus ecowitt2aprs on a small Pi posting to APRS-IS (not RF). Davis Vantage Vue $425 (sensor) / $652-725 with console. A single sensor on a node was ruled out as unreasonable. Shed mounting idea.

**Open housekeeping**
- PropView watchdog timer; confirm K2GIA-10 beacon stability and digipeat behavior; MIC-E test on V4; update console reference for V4; tell the website chat that K2GIA-10 is V4.0.4 with CAD.
- Optionally add K2GIA-10's syslog to lora-aprs.live (needs a host/port; not found yet).
- Reword or retire the earlier Discord draft's "Per Jon" paragraph.
- Check whether the old Discord bridge (`lora-aprs-discord-bridge/` at repo root, outside this folder, relays only TX/RX MESSAGE events; its webhooks were destroyed after the Aug 30 leak) is still running. Nothing relays K2GIA-10 to Discord today.
- Long-standing: CJG2/KPN6 reservations, Winlink/bots tests, recruitment post, first digipeater sites, guide Part 9 placeholders, delete editor notes, K2GIA-9's exact position is public on aprs.fi, Nov 4 K2GIA-7 not on aprs.fi.

## 8. Technical facts worth keeping

- APRS-IS: `rotate.aprs2.net:14580`; passcode is a public hash of the callsign (K2GIA = 16025). Filter `g/<SSID>` passes messages addressed to that SSID. Message format: `SRC>APRS,TCPIP*::ADDRESSEE(9 chars):text{msgid`; ack is `ackN`.
- WXBOT: message a zip (optionally "today"/"tomorrow") and it replies with the NWS forecast split into short lines. ANSRVR: `CQ <group> <text>` creates/joins, `J <group>` joins silently, `U <group>` leaves, `?` lists, `D` describes. Bulletins (BLN0-9) are one-way.
- APRS weather packets are compact coded text (e.g. `_220/004g010t034r000p000h62b10160`), not human readable; the relay's `decode_wx` turns them into a sentence.
- A TD-H9/2 m station can't reach the Internet; the relay uses its own APRS-IS login, independent of Graywolf.
- Tool quirks: aprs.fi blocks automated fetches; lora-aprs.live's map is JavaScript-only. Give Charlie manual steps for those.

## 9. Mistakes already made, don't repeat

Relying on one Discord source's unverified claims; assuming two-way Discord/APRS relays (he wants one-way only); saying changes need his OK; proposing a daily tidbit cadence (he wants baby steps); leaving placeholders in instructions; confusing replies about K2GIA-1 vs a second program needing its own SSID.. Dec 4 additions: stating something as current fact from one repo line without checking the other mentions (the beacon-via-APRS-IS conflict); telling him retries would be deduped when they were not; leaving "Start Tracking" out of APRSdroid steps the repo already documents; assuming APRSdroid is always K2GIA-5 (it is -9 in Bluetooth mode); suggesting a message to an unattended iGate and then admitting nobody reads it; going down roads he did not ask for (GPS and other radios' settings when he only asked for the APRSdroid side). Keep answers short, verify before asserting, and say so plainly when something is unconfirmed.

## Lessons learned (Dec 6)
- Charlie wants proactive, concrete ideas that improve the setup (the on-air channel is the model). Offer one or two with a pick, then build.
- RF is broadcast: every station in range hears every packet. Radios/APRSdroid just hide messages not addressed to you; Graywolf logs all of it.
- Be plain about data sources: on-air comes from the APRS-IS stream collected by cnjmesh3, not aprs.fi.
- Bulletins (BLN) reach almost no one in practice; don't sell them as outreach.
- Check facts before stating them (e.g. a restart does NOT reset on-air's daily list — it reloads state.json).
- Quote his own invite text exactly (link first).
- Dec 7: don't hand Charlie a question to ask another ham unless the premise is verified. I sent him to ask Moricef about an Android app based on a misread shallow clone (a single commit shows every folder as changed); there was no APK. If something can't be confirmed, say "unconfirmed" and don't build an outreach question on it.
