# Notes: verified facts and open items (Nov 25 2026)

## Sources

| What | Version |
|---|---|
| `richonguzman/LoRa_APRS_iGate` | tag V3.2.4, commit `305c5b7` |
| `jgromes/RadioLib` | 7.6.0 |
| `knolleary/PubSubClient` | 2.8 |
| `richonguzman/APRSPacketLib` | 1.0.4 |
| `mikalhart/TinyGPSPlus` | v1.0.3 |
| `espressif/arduino-esp32` (WString) | 2.0.17 |
| Model page | `jonadams.com/rxt/` |

## Verified from the source, and with the compiled firmware code where marked (*)

"Compiled" means the unchanged upstream `syslog_utils`, `mqtt_utils`,
`gps_utils` and `digi_utils` files built for the PC (`tests/harness/`). The
radio, WiFi and network layers are stand-ins. It is not a test on the board.

- (*) Syslog header: `<165>1 - K2GIA-10 CA2RXU_LoRa_iGate_3.2.4 - - - `.
  Received lines end ` / <rssi>dBm / <snr>dB / <freq error>Hz`
  (`syslog_utils.cpp`; called from `lora_utils.cpp`).
- (*) Position lines add ` / <lat>N / <lon>E / <km>km`, then the comment if
  there is one, or ` _ / _ / _ `. South and west stay negative with N and E.
- (*) Message, status, Mic-E, object and telemetry lines have **no path**.
  Position lines containing `WIDE1-1` show only the destination call and
  `WIDE1-1`. Other position lines show the whole path. Other packet types are
  logged raw, including the 3 byte LoRa header.
- (*) `TX / MESSAGE` lines drop the first 3 characters of the sender
  (`K2GIA-10` appears as `IA-10`).
- (*) The MQTT payload is the packet without the LoRa header, on
  `<topic>/<sender>`. A packet is not published if
  5 + 2 + topic length + payload length is over 256 bytes (PubSubClient 2.8).
- Order in one pass of the main loop (`LoRa_APRS_iGate.cpp`): receive and send
  the syslog line, then APRS-IS, then digipeat (only queued, see
  `digi_utils.cpp`), then KISS, then the MQTT publish. Transmitting happens
  later, in `processOutputPacketBuffer`. So both feeds leave the iGate
  milliseconds apart, well inside the 4 second join window. Blacklisted
  stations get neither.
- The iGate's MQTT client ID is its callsign, so nothing else may use that ID.
- (*) A digipeater marks the path with `*`, for example
  `...,N0DIGI-10,K2GIA-10*`, or `K2GIA-10*,WIDE2-1`.
- Packet text ends at the first zero byte, so an RXT binary block never
  reaches syslog or MQTT.
- With "log beacon over TCP/IP" on, the iGate's own internet beacon is logged
  as `RX` with 0 / 0 / 0 (`utils.cpp`). The collector ignores those.
- RadioLib 7.6.0, SX1278 below 868 MHz: packet RSSI is -164 + register, plus
  SNR when SNR is negative.

## Choices made here

- Map positions are the latitude and longitude the iGate itself decoded and put
  in the syslog line, so Mic-E, objects and stations without position packets
  are not placed. Position 0, 0 is ignored. A position belongs to the sender,
  even if the packet came through a digipeater.

- Feeds are joined when the packet text agrees and the arrival times are within
  4 seconds. A MQTT message under the iGate's own callsign only completes a
  syslog record and never creates one.
- Length (for airtime) is exact when MQTT or a raw line gives the whole packet,
  otherwise a lower bound, marked `≈`.
- Noise estimate: total = RSSI - min(SNR, 0), then
  noise = total - 10 log10(1 + 10^(SNR/10)), only for SNR under +8 dB. It is
  derived from the formula above, not calibrated against any measurement.
- Channel load "incl. CRC est.": a CRC error line gives no usable length, so
  each one is counted as the median airtime of good received packets from the
  last 24 hours. With no good packet to go by, no estimate is shown. How the
  model page works this figure out is not known.
- SNR colours: decode limit = -7.5 - 2.5 x (SF - 7) dB; red under limit + 1.5,
  amber under limit + 10.5. At SF7 this gives the model page's -6 and +3.

## Test status

41 tests pass on Python 3.13: parsing, storage, 20,000 random packets compared
with the compiled firmware code, and a full run through a local mosquitto
broker (paho-mqtt 1.6.1 and 2.2.0). All sample packets use placeholder calls
and positions. **No real captured line has been tested.**

## Not yet checked (needs the Pi)

0. Host: cnjmesh3 is planned (K2GIA-10 is moving there); see README.

1. What holds UDP 1514 on cnjmesh1, and whether the Discord bridge runs.
2. Real syslog lines from K2GIA-10, compared with the formats above.
3. That the running firmware still reports 3.2.4 (the page warns if not).
4. K2GIA-10's radio settings: SF12 / BW125 / CR4/5 assumed.
5. Port 8090 free (no use found in the repo docs).
6. How often packets are "Path unknown" in practice.

## lora-aprs.org (read Nov 26 2026, through a page summarizer)

- Global and US default: 433.775 MHz, SF12, BW125, CR 4/5, preamble 8,
  about 20 to 22 dBm. This matches K2GIA-10 and the dashboard defaults.
- Arizona, Southern California and Sacramento run SF7 / BW125 / CR 4/6 on
  the same frequency. SF7 and SF12 radios cannot hear each other. The site
  says nothing about the Northeast.
- Its channel-capacity page gives about 1.3 s on air for an 80 byte packet
  at SF12 / BW125 / CR 4/5. By the Semtech airtime formula, worked by hand,
  that packet takes about 3.28 s, which is what `aprs.airtime()` returns.
  The site's occupancy examples look low by about 2.5 times. Not confirmed
  against the page itself.
- `lora-aprs.org/network-capacity` would not load (twice).

## Firmware V4 (read from source Nov 26 2026, not built or tested)

Upstream tags go up to V4.0.4. K2GIA-10 runs 3.2.4, so nothing here affects
tomorrow's install, but it matters before any firmware upgrade. Compared
`src/syslog_utils.cpp` at V3.2.4 and V4.0.4 (`src/mqtt_utils.cpp` differs only
in the copyright year):

- RX line shape is the same: `RX / <TYPE> / ... / <rssi>dBm / <snr>dB / <ferr>Hz`.
- MIC-E lines now carry only the indicator character (`` ` `` or `'`) after
  the sender, no packet text. Matching a MIC-E syslog line to its MQTT packet
  by content will fail on V4.
- CRC errors keep the same `CRC / CRC-ERROR / <packet>` line.
- Unrecognized packets log the full uncut packet.
- Position lines are built from parsed fields and the path text may differ
  slightly.

Before upgrading: run `tests/harness/build.sh` against V4.0.4 and rerun
`tests/test_firmware.py`.

From a third-party write-up (hamradio.my): V4.0.0 (Aug 16 2026) adds channel
activity detection before transmit (CAD; the project's releases page also lists
it for V4.0.0, with a 10 s CAD timeout added in V4.0.2) and a new web page with a
live map. The write-up also says the transmit defaults changed to SF9 and CR 4/7.
**That part is wrong:** the iGate source defaults are SF12 / CR 4/5 in both
V3.2.4 and V4.0.4 (checked Nov 29 2026). Its other claims (digipeater mode
numbers renumbered, config kept on OTA update) are not checked in source.

## Seen in `lora-aprs-discord-bridge/` (not changed, outside this folder)

Tested the bridge's patterns against lines from the compiled firmware code:

- `RX_MESSAGE_RE` and `TX_MESSAGE_RE` need a single space before the colon, so
  they match only an 8 character addressee. `CQ`, `ANSRVR` and 9 character
  calls such as `N0DIGI-10` do not match.
- The script's "confirmed" `TX / MESSAGE` example shows a full sender call, but
  the 3.2.4 source cuts 3 characters off it. One captured line would settle
  which is right.

## Jon N7UV's dashboard (Discord, Nov 28 2026)

Charlie asked Jon on Nov 26 whether his RXT dashboard is shared in a repo. Jon replied Nov 28 that he had not thought of it and would have to clean it up so it is customizable. No repo and no date yet. Nothing to act on; if it appears, compare it with this dashboard before borrowing anything, and keep the credit line for Jon in any shared version.

## NJ LoRa APRS build-out plan (drafted Nov 28 2026, not started)

Goal (Charlie): make NJ as busy with LoRa APRS as Arizona, using Jon N7UV's network as the example (mountaintop digipeaters linked to each other, RXT telemetry). NJ has no mountains, so the equivalent is height: tall buildings, water towers, ridgelines.

- **SF7 for messaging (looked at Nov 28):** SF7 would carry messages and acks far better (about 20 times the capacity), but costs about 14 dB of sensitivity (SF7 about -123 dBm, SF12 about -137 dBm at 125 kHz; roughly 3 to 5 times less reach per hop by a rough estimate) and splits NJ from SF12 stations. Arizona offsets the range loss with mountain sites; NJ is flat. Decision: stay on SF12 until the baseline shows who is out there. If NJ later wants messaging, consider a separate SF7 channel on its own radio, since one radio cannot listen on both.
- **Open decision, SF12 vs SF7:** NJ and the US default is SF12 (about 3.3 s for an 80 byte packet); Arizona runs SF7 (about 0.17 s, roughly 20 times the capacity) and the two cannot hear each other. Start on SF12; revisit once more stations exist.
- **Unknown:** whether any NJ stations are on RF near K2GIA-10. The NJ contacts in the repo (KC2BPP-1, N2YDC-1 and -5) came through APRS-IS, not over the air. No public NJ digipeater list was found. Not yet checked: whether 433.775 MHz in NJ needs any coordination.
- **Order:** (1) dashboard baseline for a few days; (2) start guide, which also becomes the LoRa APRS section for cnjmesh.me (buy this, flash this, these settings; no infrastructure details); (3) one post with a dashboard screenshot; (4) first digipeater sites chosen from the gaps the baseline shows.
- **Where to post:** CNJ Mesh, MeshCore NJ and Central/South NJ Meshtastic Discords (CORRECTED Nov 29: the `lora-aprs-70cm` relay channels no longer exist. Charlie deleted both after the Aug 30 webhook leak, per session-log.md, which destroyed their webhooks. The Discord bridge script is still in the repo, but it has nowhere to post and whether it runs is unchecked. Nothing relays K2GIA-10 to Discord today.); the "Meshtastic - New Jersey" Facebook group; local ham clubs and county groups, since a digipeater needs a licensed control operator. Not the ham-radio-lora-aprs Google group (global, low yield for NJ hosts; Charlie decided earlier not to post there).
- **The ask:** a licensed ham with a high spot hosts a 433 MHz digipeater, buying their own board (about $30-60); Charlie supplies the guide and flashing help.
- **Website:** the start guide is drafted in this folder first; moving it into `website/` needs Charlie's OK because another chat owns that area.
- **Gate:** the dashboard install on cnjmesh3 is on hold until the mesh ops chat settles the cnjmesh3 address.

## Lessons learned (running list; add one whenever we find something)

Each lesson says where it gets applied. "Applied" means already done; "To apply" means waiting on something.

1. **Check before suggesting outreach.** Repo docs and the web come first (RXT was already documented in `docs/lora-aprs-reference.md`; asking Jon was unnecessary). *Applied:* standing working rule for this project.
2. **Infrastructure goes high, users stay where people live.** Arizona's digipeaters sit on mountains and ridges; the ordinary stations cluster in Phoenix. *Applied:* NJ build-out plan above picks host sites by height. *To apply:* the baseline should show which direction K2GIA-10 hears least.
3. **Channel capacity is the limit at SF12.** An 80 byte packet is about 3.3 s on the air at SF12, about 0.17 s at SF7. Jon's dashboard shows ToA %, the share of channel busy time a station used. *To apply:* add a per-station and whole-channel airtime share to this dashboard (`aprs.airtime()` already exists).
4. **Public maps may need APRS-IS or a syslog feed.** The firmware sets the L symbols and, as far as we can tell, maps like Arizona's are built from APRS-IS data; K2GIA-10 has APRS-IS off, so it would not appear. This is an inference, not confirmed. *To apply:* decide per digipeater, later, whether to feed lora-aprs.live (syslog) while staying RF-only on APRS-IS.
5. **Map pins can be placeholders.** Jon says Mingus is drawn on the map but is not installed there. *To apply:* the dashboard should label station positions as reported, not verified.
6. **Do not edit shared docs for an address that is not confirmed.** The cnjmesh3 address change (.186 to .187 and back) cost two commits. *Applied:* host address stays as written until the mesh ops chat confirms it. *To apply:* when the install happens, put the address in one place in INSTALL.md.
7. **Arizona has no network website to copy.** Its only public view found is Jon's personal RXT dashboard plus aprs.fi. *Applied:* the cnjmesh.me start guide is a real gap for NJ to fill.

## NYMe Discord #ramble-app, APRS thread (read Nov 28 2026 from screenshots, posts about a month old)

What members of the NYMe community said about Ramble and APRS. Chat remarks, not verified; names left out on purpose.

- **Ramble has experimental APRS.** It is switched on in settings with a call sign. It sends and receives APRS text messages, status, position and bulletins. It has its own "custom frame" for longer messages and reactions, which the author says may change in breaking ways. A Kenwood TH-D75 showed a "Test response" sent from Ramble. For 2 m, Ramble relies on a TNC with KISS support and the TNC does the AFSK.
- **Ramble on LoRa APRS 433.775 MHz was tried.** Raw packets in the screenshot used the tocall `APZRMB` (probably Ramble's) with path `WIDE1-1,WIDE2-1`. The tester said it mostly just works, but the default 125 kHz SF12 is dreadfully slow, and there is hardly any network.
- **The NY-area LoRa APRS network is thin.** One member ran a LoRa APRS node for a while and got zero packets. Another said there is "exactly zero network" for LoRa APRS. Another gets 2 to 3 hops on Long Island, mostly from a local club's devices, and has a small net going in Suffolk County.
- **Culture:** the tester found LoRa APRS is oriented around tracking and discourages chat. Several said APRS use is mostly about reaching the nearest iGate and showing up on aprs.fi.
- **lora-aprs.org:** one member called the settings page "slop-py". The page's 1.3 s figure for an SF12 position packet (seen quoted in the thread, not through a summarizer) disagrees with our Semtech-formula figure of 3.28 s for 80 bytes.
- **Useful for us:** the `aprsorg/aprs-deviceid` repo (tocall list) maps a packet's destination field to a device or app.

### More lessons

8. **Tracking network, not a chat network.** *To apply:* the NJ pitch and the start guide say so plainly: 433.775 SF12 is for positions and short messages; heavy chat does not belong there. Do not recruit Meshtastic/MeshCore people with a "chat" promise.
9. **Treat lora-aprs.org as secondary.** Verify settings and numbers against firmware docs or source. *Applied:* airtime numbers in this folder come from the formula, not the site.
10. **Show what each station runs.** *To apply:* add device identification from the tocall list (for example APLRG1 for CA2RXU iGate; `APZRMB` for Ramble if confirmed) to the dashboard station table. Public data, no outreach needed.
11. **Visibility on aprs.fi matters to newcomers** (see lesson 4).

## Possible partners (idea from Charlie, Nov 28 2026, not started)

Two active NYMe members (one tried Ramble on LoRa APRS 433.775; one has a small LoRa APRS net in Suffolk County) are interested in APRS and may be willing to help grow NJ. Plan: wait until the dashboard has a few days of real data so there is something to show; then one friendly message with one specific, small ask (a test transmission to see whether K2GIA-10 hears it, and which settings their net uses). Use public material first (aprs-deviceid, Ramble's page) before asking for anything.

## Ramble 0.2.0 (Android) hands-on findings (Nov 28 2026, Charlie's phone)
- Install: sideloaded APK; Settings > Experimental features ("adds licensed protocols and multi-node") must be ON, then a new "Licensed protocols" section appears (toggle + callsign, entered without SSID, plus "APRS networks" and "APRS identities").
- APRS network form (Add network): Protocol APRS, Region, Frequency (default 144.390), Baud (default 1200); note on screen says Ramble cannot tune a KISS TNC. So APRS in Ramble is the 2 m KISS-TNC path; no LoRa 433.775 option seen yet (dropdowns not yet checked). No auto-discovery of existing APRS stations.
- Meshtastic network form: Name, Community, Protocol, Region, Frequency, then Bandwidth and Spread Factor fill in from the frequency ("LongFast @ slot 20"), plus a Public channel toggle. It is a profile only until a node is added.
- Add Node: Protocol Meshtastic or Multi-node; Connection BLE or TCP. BLE scan listed only nearby nodes.
- IMPORTANT: on first connect Ramble warns "Ramble does not use presets" and WRITES the network's explicit frequency, bandwidth and spread factor (and public channel name if defined) to the node. Connect it only to bench nodes, never gateways or the main roof node.
- Tested on KPN8 (bench Heltec V3, 2.8 alpha, Long Fast): connected, showed node name, channel list (Primary, CentralNJ, KPCOMMS, KPTESTING) and live traffic with SNR/RSSI and the last relay path.
- KPN8 now has explicit radio values (same numbers as Long Fast slot 20) instead of the preset; re-select Long Fast in the Meshtastic app to restore the preset if the 2.8 bench test needs it.
- Lesson 12: read an app's connect dialog before accepting; this one changes the node.
- MeshCore side (Nov 28, 13:36): second Ramble network "MC CNJMESH" (910.525 MHz, 500 kHz, SF10, same as CNJ's MeshCore settings) and KPC3 (Heltec T096 companion, BLE) connected; channels Public, test, CentralNJ-MC showed live traffic. Meshtastic and MeshCore networks sit side by side in one app, which is the model a LoRa APRS network type would need to fit. Charlie's wish: LoRa APRS in the same app. Open: whether Ramble can reach a LoRa APRS radio (APRS form so far is 2 m KISS TNC only); possible route is asking the Ramble authors (app is GPL-3.0) or NYMe members what hardware their 433.775 test used.
- APRS in Ramble (Nov 28, 13:42): "Define an APRS network" says "Amateur radio. Set the frequency now, connect a TNC later." Add Node for an APRS network offers BLE, TCP and USB. The APRS form holds only Frequency and Baud (no SF/BW/CR), so LoRa APRS settings (433.775, SF12, BW125, CR4/5) cannot be expressed; "NJ LORA APRS" profile created as a placeholder, no node added. Repo facts for reaching our gear: K2GIA-10 KISS is TCP 8001, TX-injection only (do not point Ramble at it; KISS frames get transmitted); K2GIA-9 tracker is on Bluetooth Classic and BLE KISS is untested.
- Nov 28, 14:02: Charlie asked Alec K2XAP in NYMe #aprs-stuff-if-interested whether Ramble works with LoRa APRS. If yes, follow-up: which KISS device, which connection (BLE/TCP/USB), what LoRa settings.
- Alec K2XAP's answer (Nov 28, 14:14, NYMe #aprs-stuff-if-interested): yes, Ramble works with LoRa APRS "with the tracker in TNC" mode; the network settings in Ramble "don't really do anything in APRS mode, they just let you keep the networks separate" (classic APRS and LoRa APRS side by side). So Ramble is a KISS client; the LoRa radio settings live on the tracker board, not in Ramble.
- Web check (Nov 28): CA2RXU tracker firmware since 2025-02-09 lets you choose BLE or BT Classic and KISS or TNC2 for its Bluetooth link (richonguzman/LoRa_APRS_Tracker README); tracker's USB-serial is debug/flash only, not KISS; the iGate firmware offers KISS over TCP and/or USB-serial (wiki.oarc.uk/packet:lora). Third-party write-up (hamradio.my) says enable BLE and KISS in the tracker's web config (AP mode).
- Our gear: K2GIA-9 (LILYGO T3 V1.6.1 tracker) is Bluetooth Classic today, has no config button (any setting change needs the IO15-to-GND fix or a re-flash), Classic pairing failed on the Pixel 7, and it sits on cnjmesh1 USB with a serial log service. Not a good first test board. Better: the T-Deck Plus on its arrival, flashed with CA2RXU Tracker firmware set to BLE + KISS, then Ramble > NJ LORA APRS > Add Node > BLE. A Ramble test message through it is a real transmission on 433.775 with K2GIA.

## K2GIA-10 settings read from its config backup (Nov 29 2026, secrets deliberately not recorded)
- (OUT OF DATE, describes K2GIA-10 before Nov 30; APRS-IS and beacon via APRS-IS have been on since Nov 30, confirmed Dec 4) APRS-IS: off (server rotate.aprs2.net:14580, filter m/150, gate messages to RF on, objects off). Beacon: via RF only, 15 min, path `WIDE1-1,WIDE2-1,RFONLY,NOGATE`, not via APRS-IS. Digipeater mode 3. Beacon position is the board's own (about 1.5 mi from the house, i.e. town-level); the dashboard map will show that point.
- LoRa: RX and TX on, 433.775 MHz, SF12, BW125, CR5, 20 dBm.
- Syslog on to 10.0.0.181:1514 (Step 8 repoints it to cnjmesh3). MQTT on to 10.0.0.181:1883, topic `aprs-k2gia-10`, user `somog`.
- TNC: TCP KISS server (8001) ON, serial KISS ON, accept own frames ON, APRS bridge off. Anyone on the home LAN who connects to 8001 can make it transmit.
- Wi-Fi: home 2.4 GHz network; auto-AP on with the firmware's default AP password. OTA username/password empty. NTP GMT offset still -4 (summer); it is -5 since Nov 1.
- Reading the backup file needs no change on the board; the file holds plaintext passwords and stays out of the repo.

## Nov 29 2026: first live end-to-end test (K2GIA-9 to K2GIA-10)

- Dashboard on cnjmesh3 installed and running; K2GIA-10 syslog now goes to cnjmesh3 (10.0.0.186:1514), which forwards unchanged to cnjmesh1. First syslog line (K2GIA-10's own beacon) arrived 17:38:43; the page showed it, firmware 3.2.4, 0 unreadable lines.
- APRSdroid (phone, Bluetooth SPP, TNC KISS) to K2GIA-9 sent a beacon at 18:32:37; K2GIA-10 digipeated it (path `K2GIA-10*`), seen again by K2GIA-9 12 s later. Same at 06:53 that morning. Addressed messages K2GIA-9 to K2GIA-10 work too.
- The `lora-aprs-70cm-relay` Discord channels were deleted Aug 30 (webhook leak). Charlie made a new `#lora-aprs-70cm-relay` in the Central & South NJ server and a webhook for his MeshCore Discord; the bridge was reinstalled on cnjmesh1 as a systemd service (script swapped for the repo copy, md5 1ed1c2f0...), webhook URLs only in the root-only `/opt/lora-aprs-discord/.env`, never in the repo.
- Bridge test at 19:32: the real RX line matched the bridge's guessed `RX / MESSAGE` pattern (it was never confirmed before), so received messages do reach Discord.
- One message produced two Discord posts: "Received" (K2GIA-10 heard it) and "Sent/Relayed" (K2GIA-10 digipeated it). The second shows the sender as `IA-9`: the 3.2.4 firmware drops the first 3 characters of the sender in `TX / MESSAGE` lines. This was predicted from the source and is now seen on a real line. Fix is in the bridge folder (another chat's), not applied.

## Nov 30 2026: feedback from Jon (N7UV, runs the Arizona network)

His points, what we checked, and what we decided.

- **SF12 is slow and costs airtime.** Checked: SF12/BW125/CR4/5 is 293 bps; an 80-byte packet is about 3.3 s at SF12, 1.8 s SF11, 0.86 s SF10, 0.45 s SF9, 0.26 s SF8, 0.14 s SF7 (Semtech formula, 8-symbol preamble, CRC on). 1200-baud AFSK is about 0.53 s for the same packet, so SF9 at BW125 is roughly equal to or a little faster than 2 m APRS. Sensitivity falls about 2.5 dB per step down (-7.5 dB SF7, -12.5 dB SF9, -20 dB SF12).
- **Decision for now:** stay on SF12 / CR5 so we stay compatible with the stations already heard (a different SF cannot hear them) and so we get a baseline before changing anything. Long-term goal is an Arizona-style organized network (lower SF, short packets, CAD, planned sites). A move to a lower SF has to be coordinated with the other NJ operators, not done by one station.
- **Digipeating at SF12 is generally unwise** (each repeat costs about 3 s of shared airtime). K2GIA-10 digipeats today (mode 3, WIDE2+WIDE1) because the band is quiet. Open question for Charlie: keep it, or switch Repeater Mode to OFF when iGate goes on.
- **Coding rate:** per Jon, CR does not affect interoperability if BW and SF match; CR4/5 gives the best rate, CR4/7 the best FEC, 4/6 and 4/8 add nothing. Our 3.2.4 source never sets implicit-header mode, which is consistent. Not tested over the air.
- **CAD (channel activity detection):** Jon recommends it on; says CA2RXU firmware has it on by default and to check the LoRa tab. In the 3.2.4 source we have there is no CAD or channel-scan code and no setting for it on the LoRa page, so either it is in newer versions only or not present. Check the LoRa tab after any firmware update.
- **Hardware:** per Jon, the LilyGO T3 V1.6.1 (K2GIA-9 and K2GIA-10) has a first-generation SX127x chip where CAD works poorly; he suggests Heltec V3 (SX1262). Checked: Heltec WiFi LoRa 32 V3 has a 433 MHz option, about $17.90 to $19.90 at heltec.org, up to about 21 dBm; it is in the iGate and tracker supported-board lists (tracker flasher lists "Heltec V3 TNC" and "Heltec V3 + GPS (DIY)"). The T-Deck Plus 433 is SX1262 per a forum post. Not flashed or compared by us yet.
- Added all of this to LORA-APRS-START-GUIDE.md (Part 1.4 airtime table, Part 2 board table and note, Part 3 digipeating caution and CAD, Part 7, quick reference, editor notes).

## CAD and firmware check, Dec 2 2026
- K2GIA-10's live LoRa section has no CAD option (screenshot): matches firmware 3.2.4. CAD is in CA2RXU V4.0.0 and later (releases page). The 3.2.4 page shows no version number; the syslog header does.
- Chip check: LILYGO T3 V1.6.1 = SX1276 (868/915) or SX1278 (433), both SX127x, per LILYGO's pages. That CAD works poorly on SX127x is Jon's claim, not tested by us. Heltec V3 = SX1262, 433 MHz version exists.
- F4MLV firmware (Jon's digipeater mod): not found in searches.
- Before upgrading K2GIA-10 to V4.x: download a backup, run tests/harness/build.sh and test_firmware.py against V4.0.4 (MIC-E syslog lines changed), check Repeater Mode afterwards.
- Discord post drafted for the LoRa APRS server; website LoRa APRS page is owned by the other chat (hand-off given to Charlie).
- Board confirmed by Charlie (Dec 2): K2GIA-10 is a LilyGO T3 V1.6.1 (433 MHz, SX1278); he bought two T3s direct from LILYGO and a T-Deck Plus is on the way (the only three nodes ordered). The "ESP32-S3" line in cnjmesh1-operations.md for K2GIA-10 is wrong (other chat's file, not edited here).
- **Update Dec 2 12:46 (supersedes the line above): K2GIA-10 was upgraded to CA2RXU V4.0.4.** Charlie used the iGate web flasher (richonguzman.github.io/lora-igate-web-flasher/installer.html) in Chrome with board "LoRa32 V2.1/1.6.1 (433MHz)", version V4.0.4, flashing type "Update Firmware without losing configuration (ota_update.bin)", over USB (COM8). First attempt in Firefox/older load gave "Failed to download manifest"; a clean reload in Chrome worked. Settings survived (WiFi 10.0.0.74, syslog 10.0.0.186, MQTT 10.0.0.181, APRS-IS, TNC server, NTP offset -18000, callsign, beacon path, LoRa SF12/CR5/BW125/433.775, 20 dBm). New V4 web page; the LoRa section has an "Enable CAD" switch under Tx, already on after the update (no change made). Verified on aprs.fi: K2GIA-9 beacon at 12:50:17 EST gated via qAR,K2GIA-10 after the upgrade. Still to check: dashboard signal numbers (MIC-E syslog change) and PropView RF connection.
- **Dec 2 12:50-13:00 post-upgrade checks, all passed:** dashboard API shows the K2GIA-9 beacon with RSSI -60, SNR 9.25, syslog and MQTT both matched (non-MIC-E packet; MIC-E still untested on V4). aprs.fi shows K2GIA-10 beacons every 15 min plus a new connection on each reboot (rotate.aprs2.net picks a new server each time). PropView on cnjmesh3 had stopped (it is run by hand, not as a service, from ~/APRS-PropView with `.venv/bin/python main.py`); restarted by Charlie, RF Connected, K2GIA-9 shown DIRECT via K2GIA-10. PropView will stop again if its terminal closes. Optional: install it as a systemd service with scripts/install_linux.sh from its README.
- Discord post on CAD and firmware rewritten with the real V4 result (message card, Dec 2). Website LoRa APRS page still belongs to the other chat.

- **Dec 2 13:07: PropView on cnjmesh3 is now a systemd service** (`aprs-propview`, unit in deploy/propview/, enabled at boot, Restart=always, RestartSec=10, runs ~/APRS-PropView as somog with the existing config and database). Status showed active (running) and "K2GIA-10: Connected". Logs: `journalctl -u aprs-propview -n 50 --no-pager`. Health-check timer (port answers and KISS link up, restart if not) is offered, not written yet.

## Community nuggets (Discord, Dec 2 2026)
- **Martin OK1DJO: look at Platy APRS for the T-Deck** (github.com/oumike/platy-aprs, flasher at platy.sumat.org). Checked from the project README and repo page: APRS firmware for ESP32-S3 handhelds including the T-Deck Plus (SX1262); GPL-3.0-or-later; early (v0.1.x, v0.1.9 was the newest seen, 27 Oct); README says the T-Deck Plus build is "newer and less tested". Features: LoRa APRS or BLE KISS TNC, beaconing (SmartBeaconing, fixed), messaging with acks/retries, station list, live monitor, offline OSM map tiles, APRS-IS client, iGate both ways, WIDE1-1 digipeater, web UI, signed OTA updates, SD backups and packet log. LoRa defaults follow the common convention (433.775, SF12, BW125, CR 4/5, 20 dBm, standard framing), so it should interoperate with CA2RXU iGates; not yet tested by us. CAD support: not stated anywhere we could read. Martin says it works with Pirata's Launcher (multi-boot from SD), so it can sit beside other firmware: not verified by us.
- CA2RXU tracker firmware has T-Deck Plus support since 2024.10.11 (tracker repo changelog), so there are two firmware candidates for the T-Deck Plus. Plan: try both when it arrives; do not enable Platy's digipeater or iGate on a handheld.
- Open idea (untested): Platy accepts "any BLE KISS device" as a radio link, which might include the TD-H9 as a 2 m APRS terminal. The TD-H9's BLE service (AF00) may differ from the common Mobilinkd KISS service, so check Platy's source before relying on it.
- **Luke AE5AU (Arkansas):** only one experimenting in his area, on the US default, not bandwidth-constrained, would push to faster settings once there is some adoption. Same logic as Jon: stay on SF12 until several NJ stations exist, then agree on a faster setting together.
- **CAD on SX127x vs SX126x, checked Dec 2 (Charlie asked us not to lean on one Discord source):** a vendor guide (nicerf.com) lists SX1276 CAD as preamble-only and SX1262 as full packet; the Gaillard/Pham paper found SX1276 CAD stable to roughly 400 m, SX1262 to roughly 1.3 km; both are blind to weak or distant signals. Jon's claim is directionally supported but "works poorly" is too strong for nearby stations. Also verified on aprs.fi: N7UV-4 is a T-Deck+ tracker on 433.775 running the CA2RXU tracker firmware.
- **T-Deck role decision (Dec 2):** tracker/messenger only. CA2RXU tracker has a digipeater mode in its emergency menu and no iGate (iGate is a separate firmware); Platy has iGate and digipeater but a mobile iGate or digipeater is discouraged by operators (forum consensus, weak source), and K2GIA-10 already covers home. Keep digi and iGate off on the T-Deck.


## Antenna idea (Dec 2 22:08)
- Charlie wants to keep in mind for LoRa APRS: SignalStuff **Super-Elastic Signal Stick, 440 MHz monoband, SMA male, black**, about $22 (seen on a Google Shopping page). Not bought. Before buying: check which connector each node has (T3 V1.6.1, T-Deck Plus) and that it matches SMA male. 433.775 MHz sits just below the 440 band, so the tuning fit is plausible but unmeasured.

## TODO: NJLORA group on ANSRVR (added Dec 2 23:03, Charlie's call)
- Goal: a "public channel" for NJ LoRa APRS stations. APRS has no built-in one; ANSRVR groups are the closest (checked Dec 2: aprs.org/cqsrvr.html, newenglanddigitalradio.com, hamwaves APRS queries PDF).
- Steps when ready: (1) message ANSRVR with `?` to list active groups and confirm NJLORA is free; (2) send ANSRVR `CQ NJLORA <hello text>` from a non-LoRa station (K2GIA-5 APRSdroid or K2GIA-1): this creates the group and makes Charlie the owner; (3) others join with `J NJLORA`; (4) test that K2GIA-10 (Rx+Tx) passes a group message to a LoRa station it has heard (untested).
- Open questions: do memberships expire after about 12 h (sources conflict)? Own-server alternative: ioreth bot (hickey fork has group distribution over RF and IS).
- Possible follow-on: mirror the group into the APRS New Jersey Discord (needs a relay; webhook kept out of the repo).

## In progress: daily WXBOT forecast to Discord (Dec 2)
- Plan: script logs into APRS-IS as K2GIA-12 (own SSID, not K2GIA-1 which Graywolf holds), asks WXBOT for forecasts (north: Newton 07860 / FWN, central: Charlie's zip / TTN, south: Atlantic City 08401 / ACY), posts to a new webhook for the APRS New Jersey Discord. Runs on cnjmesh1 or cnjmesh3.
- Test script: wxbot-relay/wxbot_test.py (pushed). Waiting on Charlie to run it and paste the output. Repo shows earlier WXBOT attempts in July were unsuccessful (reason not recorded).

## Message pasted by Charlie Dec 2 23:03 (attributed to Jon N7UV by Charlie; not independently checked)
- Phoenix digipeaters: all QRP Labs LightGateway Plus V1.0 (already in start guide). Jon's mobile: T-Deck Plus with an in-line bi-directional amp for over 1 W at the antenna; also used a T-Beam Supreme (good GPS only with the u-blox version) and the aprs.fi iPhone app. Portable: T-Deck.
- **T-Deck keyboard has no "=" key**, which some CA2RXU firmware remote-control functions need (K2GIA-10's manager messages such as ?TX=ON use "="). Do those from a phone client (K2GIA-5 APRSdroid), not the T-Deck. Not verified by us.
- Jon runs "the F4MLV moricef version" of CA2RXU firmware on the T-Deck. Searched Dec 2: no such build found (same as the earlier digipeater-mod search). CA2RXU's own tracker lists T-Deck Plus support since 2024.10.11.
- 33 cm: Jon says Phoenix noise is too high to build out there, so 70 cm is the focus. Opinion about Phoenix only.

## Standing lens: "how does this reach Discord?" (Charlie, Dec 2 23:08)
When we discuss new LoRa APRS ideas, also look at them as Discord relays. Current and candidate relays:
- **Exists:** text messages heard/sent by K2GIA-10 (lora-aprs-discord-bridge/ at the repo root, owned by another folder; one-way, webhooks in its .env).
- **Planned:** daily WXBOT forecasts (north/central/south NJ) to the APRS New Jersey Discord (wxbot-relay/, own webhook).
- **Planned:** NJLORA ANSRVR group mirrored into Discord. One-way only, APRS to Discord (relay joins the group with its own SSID and posts what arrives). Charlie does not want Discord-to-APRS.
- **Ideas:** "new NJ station heard" announcements from K2GIA-10's feed; daily digest from the dashboard (stations heard, packets, best RSSI); iGate-down alert to a private channel; NWS severe-weather alert relay.
- **Design note:** one small relay service logged into APRS-IS as K2GIA-12 (filter g/K2GIA-12) can serve both the WXBOT replies and the NJLORA group, with one webhook per Discord channel. Webhook URLs stay in a local .env, never the repo.

## Idea: shed weather station (Charlie, Dec 2 23:30)
- Pasted AI text, checked Dec 2. **2 m route is real:** Byonics WXTrak encodes Peet Bros Ultimeter (and a few others) data as APRS weather and needs a radio. **LoRa route partly checked:** CA2RXU tracker firmware transmits WX from a BME280/BMP280 (since 2023.10; sent only when standing still more than 15 min), and CA2RXU iGate firmware sends BME/BMP280/BME680 weather to APRS-IS. Not found: the "LoRa APRS Meteo firmware" and a LoRa board receiving Misol/Ecowitt sensors; treat as unverified.
- BME280 = temperature, humidity, pressure only. Wind and rain need a real station (Ecowitt etc.) plus a converter such as ecowitt2aprs on a Pi, which posts to APRS-IS (internet), not RF.
- Open: tracker firmware (RF only, shed must be in range of K2GIA-10, GPS needed?) vs iGate firmware (needs Wi-Fi at the shed). Check before buying. BME280 outdoors needs a radiation shield; V4 WX page has a temperature correction field.
- Discord lens: weather beacons gated by K2GIA-10 reach APRS-IS, so the K2GIA-12 relay (filter on the shed's callsign) could post readings to Discord. Current bridge ignores beacons.
- **Full weather station option (Charlie open to the cost, Dec 2 23:37):** Ecowitt GW2000 hub + WS90 7-in-1 sensor (wind, rain, temp, humidity, UV, light; solar powered), about $200-230 (Ecowitt shop lists the Wittboy at $229.99; one eBay listing about $202; cheaper GW1101/GW1201 + 7-in-1 from about $92). Davis Vantage Vue: sensor suite $395-425, with console $652-725. Bridge: ecowitt2aprs (open source, runs on an Orange Pi Zero or Pi Zero class board, posts to APRS-IS as its own callsign-SSID, not RF; author says still testing). US Ecowitt is 915 MHz, same ISM band as Meshtastic: check for interference. Not bought; nothing built.

## Resource: SQ2CPA LoRa APRS flasher site (Charlie asked to keep, Dec 3 11:42)
- https://flasher.lora-aprs.pl/en/article/lora-aprs-ca2rxu : landing page for browser-based flashing of CA2RXU's iGate/Digipeater and Tracker firmware (flasher by SQ2CPA, who also did the iGate web UI). Charlie likes the phone-app idea on it.
- **Phone app:** the Tracker firmware offers Bluetooth KISS/TNC (BLE or Bluetooth Classic, chosen in the firmware). Android: APRSdroid. iPhone: the aprs.fi app (BLE). The phone then sends and receives APRS through the device's LoRa radio. Page gives no pairing steps.
- **Boards listed:** LILYGO LoRa32, T-Beam (all), T-Deck, T-Deck Plus, T-Beam S3; Heltec V2, V3, V3.2, Wireless Stick/Tracker/Paper; RAK4631; QRP Labs, **RPC Electronics (1 W support added Aug 2025)**, and ESP32 boards with SX1278, SX1268 or LLCC68.
- Relevance: (1) RPC's boards are supported by CA2RXU firmware, which eases the SAK firmware worry (not confirmed for the SAK itself); (2) a phone keyboard avoids the T-Deck's missing "=" key for remote-control commands; (3) K2GIA-5 (APRSdroid) could pair with a tracker over Bluetooth.

## Dec 3: the two "who is on LoRa APRS near me" sites, checked

- **lora-aprs.live**: syslog-fed (iGates send their CA2RXU syslog to it). Home page only links to /search.html and /map.html (map is JavaScript-loaded). No API, docs, or syslog address published on the site. Nothing to relay from it. Community option for adding an iGate: the m7xsj aggregator (m7xsj.co.uk:1516, mirrors to lora-aprs.live).
- **lora.ham-radio-op.net**: EA2RCF "LoRa APRS MAP Backup", built on APRS Track Direct (github.com/qvarforth/trackdirect), fed from APRS-IS. Pages: /views/search.php, /views/latest.php ("Latest heard"), /views/about.php, /views/faq.php. No feed or API mentioned. Recommended by Innismir/N1WBV (Nov 2026). No iGate syslog path, because it takes APRS-IS data.
- Neither offers a feed to relay to Discord. A "new NJ station heard" post is better built from our own dashboard (`/api/packets`) or APRS-IS.

## Dec 3: one-way Discord relay built (relay/)

- `relay/aprs_discord_relay.py`, stdlib only. APRS-IS login as K2GIA-12, never touches RF, nothing goes Discord to APRS.
- `forecast` mode: asks WXBOT per region (north 07860, central = Charlie's zip kept in the Pi's relay.env, south 08401), joins the split replies, posts one Discord message per region, exits. Daily systemd timer (07:00 system time) in relay/.
- `listen` mode (not needed yet): posts messages addressed to K2GIA-12 (NJLORA group via ANSRVR) and decoded weather from stations in `WX_WATCH`. Format of ANSRVR group deliveries not yet seen, so first run is `--dry-run`.
- `--dry-run` prints instead of posting. Webhook only in relay.env (mode 600, git-ignored), never logged. `allowed_mentions` off.
- Tests: tests/test_relay.py (fake APRS-IS and fake Discord, 15 tests; whole suite 56 pass). NOT yet run against the real WXBOT, so WXBOT being alive is still unknown until step 4 of relay/README.md.
- Open: Charlie to create the webhook and run relay/README.md steps 1-5; NJLORA group creation; first live run of listen mode; weather station (only if he decides to buy).

## Dec 3: rf mode added (replaces the old Discord bridge's job)

- `relay/aprs_discord_relay.py rf` polls the dashboard's `/api/packets` and posts K2GIA-10's text messages (type message, kind rx or tx) to Discord. Same webhook as the forecast, or its own via `DISCORD_WEBHOOK_RF`. Service file: `relay/aprs-discord-rf.service`. Reads the dashboard because its parser is tested; the old bridge's RX line format was never confirmed against a real capture.
- The old `lora-aprs-discord-bridge/` (cnjmesh1, outside this folder) is untouched. Its webhooks were destroyed after the Aug 30 leak and nothing has been checked about whether it still runs; if it does, it posts nowhere useful.
- Public by design: APRS messages are public, and the post names the sender and addressee. Charlie set this scope in Aug 2026.

## Dec 3: Komplikated's MeshCore ham-app (Discord, shared by Charlie)

- A Discord member (Komplikated) described a MeshCore ham app branch ("feat/ham-shack"): Net Control (check-ins from callsigns in node names, ICS-309 export), ICS-213/Radiogram forms split across messages, callook.info callsign lookup, POTA/SOTA, ADIF/CSV log export, band-plan warnings (70 cm, 33 cm), grids worked, station-ID dashboard, and APRS-IS that sends only the user's own position (internet only, off by default, own passcode). He also said he is working on an APRS project.
- Status: "committed locally", i.e. not published. A web search found no public page for it (only the normal MeshCore apps). Not installable yet; ask for a build or link when released.
- Ideas for us (nothing built): (1) look up heard callsigns on callook.info (verify the API first) to flag which are in NJ, for the "who is near me" check and a "new NJ station" Discord post; (2) relay `listen` mode could watch chosen callsigns (APRS-IS `b/` filter) and post when a MeshCore ham's position shows up on APRS-IS; (3) NJLORA group could double as a simple net, with check-ins visible in Discord.

## Dec 3, 21:21: WXBOT is alive (relay dry run on cnjmesh3)

- `forecast --dry-run` as K2GIA-12 got answers from WXBOT for all three regions within seconds (APRS-IS login verified, server T2PANAMA). Resolves the July "unsuccessful" vs "worked" conflict: it works, at least tonight.
- A plain zip query returns only the current period, one line each (e.g. "Kendall Park NJ. Tonight,Mostly Cloudy Low 39"). The reply names the nearest NWS point (north zip came back as "3 Miles SE Swartswood NJ"; south as Atlantic City).
- Next: try `FORECAST_WHEN=tomorrow` for a fuller reply, then one real post, then the 07:00 timer. rf mode and second webhook still to do.

## Dec 3: relay watchdog (watchdog mode)

- `aprs_discord_relay.py watchdog` plus `relay/aprs-discord-watchdog.service/.timer` (every 10 min). Pattern copied from the existing watchdogs: alert once per problem to a private channel (`ALERT_WEBHOOK_URL` in relay.env, never in the repo), recovery message, flag set only after Discord accepts the post, no auto-restart. Checks: relay timer/service active, last forecast run not failed, forecast not stale (30 h), dashboard answering, K2GIA-10 silent for 3 h. `--test-alert` rehearses the route. 65 tests pass.
- Also seen in passing (outside this folder): `watchdogs/disk-temp-watchdog/watchdog.py` still has the token half of an old webhook URL as a default (the ID part is scrubbed and the webhook was deleted after Aug 30, so it is unusable); worth removing in the repo chat.

## Dec 3, 21:36: where the existing cnjmesh3 alert webhook goes

- On cnjmesh3, `disk-temp-watchdog.service` and `peer-check.service` set `CNJ_DISCORD_WEBHOOK`. A TEST post through that webhook landed in **#cnjmesh** (public community channel, about 29 online), not in a private alerts channel. Worth checking in the repo chat whether disk/temp and peer-check alerts are meant to go there; the graywolf watchdog README says alerts should use the private #cnj-infrastructure-alerts channel.
- Rule for this folder: never test-post through a webhook until its channel is identified (a GET on the webhook URL returns name and channel id without posting; filter out the token). The relay's ALERT_WEBHOOK_URL on cnjmesh3 was blanked; it needs a webhook from a private channel before the watchdog timer is installed.

## Dec 3, 21:47: relay live on cnjmesh3

Installed on cnjmesh3 under /opt/aprs-discord-relay/ (script plus relay.env, mode 600; installed by `git show origin/main:...`, because cnjmesh3's clone has unpushed August commits and `git pull` refuses to merge):
- Daily forecast timer `aprs-discord-forecast.timer`: first run Fri Dec 4 07:00 EST (system time zone is America/New_York). A real post at 21:26 on Dec 3 confirmed the weather webhook; three posts arrived.
- Watchdog timer `aprs-discord-watchdog.timer` every 10 min; first run: dashboard ok, igate-silent ok; posts nothing unless a check fails. TEST post confirmed in #cnj-infrastructure-alerts.
- NOT installed yet: rf mode (`aprs-discord-rf.service`, needs its own channel and webhook), listen mode (needs NJLORA).

Webhook map (names only, URLs live only in relay.env):

| relay.env setting | Channel | Server |
|---|---|---|
| DISCORD_WEBHOOK_URL | #nj-lora-aprs-weather-via-wxbot | APRS New Jersey |
| ALERT_WEBHOOK_URL | #cnj-infrastructure-alerts (private) | CNJ Mesh |
| DISCORD_WEBHOOK_RF | not set yet | planned: its own channel in APRS New Jersey |

Separate finding: the webhook in cnjmesh3's disk-temp-watchdog.service and peer-check.service posts to #cnjmesh (public MeshCore community channel). A stray relay TEST post went there once at 21:33 and was deleted by Charlie.

## Dec 3, 21:55: rf mode now matches the 2 m relay

- Read cnjmesh1/graywolf-discord/graywolf-discord-bridge.py: it has an RF channel and an Internet channel (two webhooks), posts messages only, drops ack/rej, text under 3 characters, non-printable junk, blocks ANSRVR/9W2KEY-12/CT7AQH-5/OTA, dedupes 120 s, caps 20 posts/min per webhook, and labels RF Direct / RF Message / Internet Message with From, To, Message, Via.
- `aprs_discord_relay.py rf` now does the same: kind rx goes to the RF channel (`DISCORD_WEBHOOK_RF`), kind tx goes to the Internet channel (`DISCORD_WEBHOOK_IS`), same blocklist (`RF_BLOCKLIST`), min length 3, same post style without Via (syslog TX lines carry no path). 65 tests pass.
- Why tx = internet: K2GIA-10's APRS-IS has been on since Nov 30 (filter m/150, Gate APRS-IS Messages to RF on; an internet message is sent over LoRa only if its addressee was heard on RF). A TX message may also be a digipeated copy or a query reply; verify with the first dry run.

## Dec 4, 18:03: APRS-IS filter widened to m/175

- K2GIA-10 APRS-IS filter changed from `m/150` to `m/175` on the iGate web page (APRS-IS section, then Save). The number is kilometers (about 109 miles), centered on the iGate's own last beacon position ("My Range").
- Why 175: straight-line distance from South Brunswick to the far corners of NJ is about 169 km to Cape May Point, 128 km to Salem County, 105 km to High Point. 175 covers all of NJ.
- Expect little change in what reaches Discord: an internet message is only sent over LoRa if its addressee was heard on RF, so the RF-heard rule is the real limit. The wider circle mostly adds APRS-IS traffic (and pulls in NYC and Philadelphia). Watch the T3 for instability after the change.
- Older mentions of `m/150` earlier in this file are history.

## Dec 4, 18:06: beacon via APRS-IS confirmed on

- Screenshot of the V4 Beaconing page: "Send beacon via APRS-IS" on, "Send beacon via RF" on, interval 15 minutes, position ambiguity ~110 m. So the APRS-IS server learns K2GIA-10's position every 15 minutes and the `m/175` filter has its center.
- The older line about "beacon via RF only, not via APRS-IS" (Aug-Nov, before Nov 30) is now marked out of date in place. Not re-checked: the beacon path (RFONLY,NOGATE or not), which lives on a different page.

## Dec 4, 18:30: rf service watches its own Discord webhooks

- Gap found: a deleted RF or Internet webhook would leave `aprs-discord-rf.service` showing `active` while every post failed, with the error only in the journal.
- Fix: `Health` tracker in `run_rf`. Three failed posts in a row to a channel raise one alert to the private `ALERT_WEBHOOK_URL`; an hourly GET on each webhook (posts nothing) raises one alert at once if Discord answers 404 or 401. Recovery messages when fixed. Network trouble alone ("unknown") never alarms.
- Still open: nothing watches cnjmesh3 itself from outside (the watchdog runs on cnjmesh3). Idea: a check from cnjmesh1; look at what the existing peer-check service covers first.
- Tests: 70 pass (5 new).

## Dec 4, 18:58: rf relay proven live end to end

- Charlie sent a message from K2GIA-9 (APRSdroid over Bluetooth, out over LoRa) to KD2ETU. K2GIA-10 heard it, the dashboard stored it as rx, and the relay posted it to #lora-aprs-rf-relay at 6:58 PM, within about a minute ("RF Message", From K2GIA-9, To KD2ETU). Screenshot seen.
- Not yet seen: a post in #lora-aprs-internet-relay (needs an internet message that K2GIA-10 transmits over LoRa).
- Outreach: invite sent by APRS message and email to KD2ETU (KD2ETU-10 is a LoRa iGate and digipeater, tocall APLG01, seen on the lora.ham-radio-op.net map). AC2F-10 (APLRG1, CA2RXU iGate) is next. Neither is heard by K2GIA-10 on RF so far; W2MMD-10 (Gloucester County club, Pitman) is the only other station in the dashboard within 200 km.
- Lesson: APRSdroid is K2GIA-5 in Internet mode and K2GIA-9 in Bluetooth mode, one at a time. Internet-mode sends need Start Tracking.

## Dec 4, 21:08: first scheduled forecast confirmed

- Charlie confirmed the 07:00 Dec 4 forecast post appeared in #nj-lora-aprs-weather-via-wxbot. The daily timer works.

## Dec 4, 21:14: internet channel still empty; checks moved to Dec 5

- Charlie confirmed #lora-aprs-internet-relay has had no posts (so no digipeated-copy mislabels yet either).
- Deferred to Dec 5 at a terminal, on cnjmesh3: `grep -rl "class Health" /opt/aprs-discord-relay/` (confirms the 18:30 health-alert version is installed) and `sudo journalctl -u aprs-discord-rf --since today --no-pager | tail -40`.

## Dec 4, 21:24: KD2ETU joined the APRS New Jersey Discord

- First outreach success: KD2ETU joined the Discord (#general), saw the invite attempt in #lora-aprs-rf-relay, and said he is moving his iGate (KD2ETU-10) off its old firmware to CA2RXU's.
- Checked: the OE5BPA project (lora-aprs/LoRa_APRS_iGate, tocall APLG01) was archived Sep 14, 2025; its final note points to CA2RXU. For an iGate the matching CA2RXU repo is richonguzman/LoRa_APRS_iGate (the archive note links the Tracker repo). Flasher: https://flasher.lora-aprs.pl/en/article/lora-aprs-ca2rxu
- Watch: whether K2GIA-10 hears KD2ETU-10 on RF after his update (dashboard rx rows); if so, messages between us land in #lora-aprs-rf-relay.

## Dec 4, 22:07: first acked LoRa message (K2GIA-9 to KD2ETU-10)

- KD2ETU asked to message KD2ETU-10. Charlie sent "test from K2GIA-9" from APRSdroid (Bluetooth, LoRa RF) at 22:07:49; APRSdroid showed it acked. KD2ETU saw it on aprs.fi, so K2GIA-10 gated it to APRS-IS.
- APRSdroid colors, checked in its source (MessageListAdapter.scala / StorageDatabase.scala): outgoing pending = pale green with "CALL n/7" retry count; acked = bright green (0xff30b030) with the callsign only; rejected = red; aborted = pinkish. Incoming = blue-grey.
- Unverified path of the ack: most likely KD2ETU-10 acked over APRS-IS and K2GIA-10 sent the ack over LoRa. The relay drops acks by design, so this alone posts nothing to #lora-aprs-internet-relay. Check on Dec 5: dashboard tx rows around 22:07 and the rf journal.

## Dec 4, 22:34: KD2ETU details (from Discord #general)

- KD2ETU-10 hardware: LilyGO T-Beam v1.1 (old firmware, moving to CA2RXU).
- He sent a message through his iGate in KISS "IP TNC" mode from a phone app (he named it "APRS Connect"). Same idea is possible here: K2GIA-10's KISS TCP server on port 8001 transmits whatever is sent to it, so a phone app on the home network could send over K2GIA-10 directly. Not tried.
- He also runs an AREDN node with no local tunnel partners (arednmesh.org). Outside this folder; Charlie plans to look this weekend.

## Dec 4, 22:27: KD2ETU-7 replied to K2GIA-9 over APRS-IS

- "Replying back to your test!" from KD2ETU-7 to K2GIA-9 (03:27 UTC Dec 5) was posted as an Internet Message by the 2 m relay (cnjmesh1/graywolf-discord, channel #aprs-internet-nj, also in the Meshtastic NJ and MeshCore NJ Discords). That bridge reads Graywolf's APRS-IS feed, not K2GIA-10. Why Graywolf's feed carries K2GIA-9 messages is not checked (2 m chat's area; it also carried the Dec 1 K2GIA-9 to K2GIA-1 test).
- The real test for this folder: did K2GIA-10 transmit the reply over LoRa (dashboard tx row, post in #lora-aprs-internet-relay, message in APRSdroid)? Ask Charlie; confirm in the Dec 5 journal check.

## Dec 5, 11:25: why #lora-aprs-internet-relay is empty (relay bug found)

- cnjmesh3 checks: the installed relay is the 18:30 version (`class Health` present); the rf journal shows a clean run since the 18:12 restart, no errors.
- The dashboard HAS Rick's reply: info `KD2ETU-7 ---> K2GIA-9:Replying back to your test!{00}`. That shape only comes from the parser's `TX / MESSAGE / ` branch (app/aprs.py), so K2GIA-10 DID transmit it over LoRa.
- Bug: `rf_event` matches info with `RF_INFO_RE` (`:ADDRESSEE(9 chars):text`), the RX shape. TX message rows are `SENDER ---> DEST:text`, so every TX message is silently dropped and the Internet channel can never post. Tests used the 3.2.4 TX sample, where the firmware cut 3 characters off the sender; V4.0.4 shows the full sender. TX rows also have no `sender` field (parser leaves it unset).
- Fix proposed, not built: parse `SENDER ---> DEST:text` for kind tx (take sender from it), add a test with the real V4 line.

## Dec 5, 11:30: relay fixes built (TX messages, message-id dedupe)

- `rf_event` now reads TX message rows (`SENDER ---> DEST:text{id`, `TX_INFO_RE`), taking sender and addressee from the line; RX rows unchanged.
- Dedupe: a message with an id is held for 30 minutes (`DUPE_SECS_MSGID`), others 120 s (`DUPE_SECS`). Stops APRSdroid retries posting again.
- Tests: 2 new (real V4 TX line from Dec 4; retry dedupe with a fake clock). 72 collected, 68 pass, 4 skip.
- Install on cnjmesh3: `git fetch` then `git show origin/main:lora-aprs-dashboard/relay/aprs_discord_relay.py | sudo tee /opt/aprs-discord-relay/aprs_discord_relay.py`, restart `aprs-discord-rf`. History is not reposted on start-up, so Rick's Dec 4 reply will not appear.

- Dec 5 11:31: installed on cnjmesh3 (`TX_INFO_RE` present at line 480), `aprs-discord-rf` restarted and active. Next proof: QRX test.

## Dec 5, 11:34: QRX registered; first post in #lora-aprs-internet-relay

- From K2GIA-9 (APRSdroid, Bluetooth, LoRa) sent `REG` to QRX at 11:34:01; acked; reply 11:34:18: "Registered K2GIA. Msgs will be held." QRX works for an RF-only LoRa station (path: K2GIA-10 gates up to APRS-IS, QRX answers, K2GIA-10 sends the reply over LoRa).
- Discord: `REG` posted once in #lora-aprs-rf-relay (no retry copies); QRX's reply posted in #lora-aprs-internet-relay as "Internet Message (sent by K2GIA-10)". First real post there: the TX-parsing fix works live.
- APRSdroid's list also shows KD2ETU-7's Dec 4 "Replying back to your test!", so that reply did reach K2GIA-9 over LoRa.
- Next: `HELP` to QRX.
- 11:36:44 `HELP` to QRX, posted once in #lora-aprs-rf-relay; reply 11:37:02: "I R N D CLR W A RLY IGNORE SPLIT WHICH SET S REG UNREG. HELP <cmd>". QRX setup done.

## Dec 5, 12:01: QRX added to the relay blocklist

- Charlie: nobody needs to see his mailbox commands (`I`, `R`, ...) to QRX in Discord. `QRX` added to `RF_BLOCKLIST` (code default and relay.env.example). The blocklist matches sender or addressee, so both his commands (RF channel) and QRX's replies and "New msg" notices (Internet channel) are dropped. Messages QRX re-sends with `RLY` carry the original sender, so they still post.
- On cnjmesh3 the setting lives in relay.env (copied from the example), so it is edited there.
- Dec 5 12:09: cnjmesh3's relay.env had no RF_BLOCKLIST line (built-in default applied); appended `RF_BLOCKLIST=ANSRVR 9W2KEY-12 CT7AQH-5 OTA QRX` (line 46), restarted aprs-discord-rf. The service loads relay.env via EnvironmentFile.
- Dec 5 12:10: verified. `I` to QRX answered "No msgs waiting."; nothing posted in either Discord channel.

## Dec 5, 13:45: APRSdroid connection types (checked in its source, ge0rg/aprsdroid master)

- TNC (KISS) links: Bluetooth SPP (Classic), USB Serial, TCP/IP. No BLE code at all.
- TCP/IP server field takes `host:port`; without a port it defaults to 14580 (APRS-IS), so a KISS TNC needs `:8001` typed in.
- So the older repo line (session-log.md / CLAUDE_CONTEXT backup, July) saying "APRSdroid cannot speak TCP/IP KISS at all" is wrong. APRSdroid could use K2GIA-10's KISS server directly: `10.0.0.74:8001` (TNC server must be on). Not tried.
- TD-H9 (BLE only) cannot pair with APRSdroid directly; Kelvin Hill's "BLE KISS TCP Bridge" app re-presents it as `127.0.0.1:8001` (docs/td-h9-app-field-reference.md). Not tried.
- CA2RXU iGate firmware has no Bluetooth (source checked): phones connect by USB serial or the KISS TCP server on port 8001 only. Shared with a friend (PE1OWG) setting up a CA2RXU iGate; his "callsign invalid, TX disabled" was a zero typed for the letter O (firmware `callsignIsValid`, unchanged across V4.0.0 to 4.0.5).

## Dec 5, 17:47: AC2F outreach

- QRZ shows no email; web search found no other contact. Plain messages to a CA2RXU iGate are acked but never shown (only `?` queries/HELP are handled), so messaging AC2F-10 can't reach him.
- aprs.fi (Charlie's screenshot): AC2F-10 is near East Freehold (Monmouth), CA2RXU iGate on APRS-IS (`TCPIP*`), beacons every 30 min, last heard a station directly 2026-06-27 (161 days: hears nothing on RF). Other SSIDs: AC2F-9 and AC2F-7, which may be devices he reads. Next: check their last-heard and device, then message the active one from K2GIA-9.
- Nearby active stations from the same page worth checking for LoRa: K4DXB (-9, -4), K2GE-15, W2GSA, KE2FKY-9.
- Dec 5 17:56-17:57: from K2GIA-5 (APRSdroid, APRS-IS) sent "Hi from K2GIA, LoRa APRS NJ Discord: discord.gg/zeyHrRfFW5 73" to AC2F-7 and AC2F-9 (both off air: -7 is a CA2RXU LoRa tracker last heard Mar 23; -9 an FTM-400 mobile last heard Nov 8, comment says he monitors 146.520). One try each, no resend. If AC2F-9 shows up on air, message it then or call on 146.520.

## Dec 5, 21:45: third T-Deck Plus candidate, radiohound/lora-aprs-pager (from a Discord #hardware post by its author)

- Checked from the repo README (cloned Dec 5): MIT licence, written from scratch for the LilyGO T-LoRa Pager; T-Deck Plus (433 MHz, SX1262) added in v0.1.0-alpha.8 the same day, "tried on one unit" plus one drive. Web installer (Chrome/Edge).
- Standalone: offline vector map from the SD card (browser map maker, US/EU), heading-up map, station list, beaconing (smart beaconing on by default), messaging with acks, messages read aloud (PicoTTS), setup on the device or from a phone via its own Wi-Fi hotspot. Low power about 19.5-25 mA screen-off, "2 to 3 days on 2000 mAh" (calculated).
- Defaults SF12 / 125 kHz / 433.775 / CR 4/5 (matches CA2RXU), settable SF5-12, BW, 420-450 MHz.
- Not in the README: Bluetooth or KISS link to a phone, APRS-IS, iGate, digipeater. Replaces the whole flash; cannot sit beside the LilyGO menu (needs a two-app layout); Launcher not mentioned. Keys `{ | } ~` cannot be typed. Tocall experimental `APZPGR`.
- Compared: CA2RXU tracker = mature, phone pairing (what K2GIA-9 runs); Platy = most features (BLE KISS, APRS-IS, iGate/digi, Launcher per Martin), GPL, v0.1.x; pager = best standalone map and read-aloud, newest, least tested on the T-Deck. The author asks for testers with a second unit.

## Dec 6, 10:42: 1 W LoRa APRS boards (Discord: Jason K4APR, John)

- John: mobile = LilyGO T-Beam 1W on CA2RXU tracker; fixed digipeater sites = QRP Labs LightGateway Plus 1.0 on F4MLV/CA2RXU firmware. His local network runs a faster ~5 kbps setting (not SF12). Hopes F4MLV releases his own firmware spin.
- Jason K4APR: all his units are 1 W (photos: "DigiGate" box, "ESP32-LoRa-Pi" box, a Pi HAT). About $100 each per Charlie.
- Checked in CA2RXU source (variants folders, Dec 6): 1 W boards supported (HAS_1W_LORA): tracker `ttgo-t-beam-1W`, `QRPLabs_LightTracker_Plus_1_0`, `RPC_Electronics_1W_LoRa_GPS`; iGate `ttgo-t-beam-1W`, `QRPLabs_LightGateway_Plus_1_0` (SX1268), `RPC_LORA_DIGIGATE_1W` (SX1268). T-Beam Supreme (`ttgo_t_beam_s3_SUPREME_v3`) is supported but NOT 1 W (plain SX1262, ~22 dBm).

## Dec 6, 11:15: H9 OPS (TD-H9) vs H9 Toolbox, suggested on Facebook (2 m topic, noted here only for the bulletin/group to-do)

- github.com/Deadly447/H9-OPS (GPLv3, last commit Nov 26): an Android app plus "P2" firmware (stock TD-H9 V1.0.38 with targeted patches: BLE KISS TNC, radio PIN, radio info, TX timing, Bluetooth watchdog). Offline-only by design (no internet permission, no APRS-IS/aprs.fi/iGating), aimed at emergency use: station list, raw log, radio-to-radio messages with acks, offline map, weather graphs, position sent as a message on tap or timer, alerts, objects. **Sends and lists bulletins** ("once or repeated for 1 or 4 hours") — a proper bulletin sender, unlike APRSdroid.
- Same BLE KISS UUIDs as H9 Toolbox (Mobilinkd 00000001-ba2a-46c9-ae49-01b0961f68bb), so the H9 OPS app might connect to a Toolbox radio for KISS; its PIN and radio-info parts are P2-specific. Untested.

## Dec 6, 11:45: who F4MLV is (John mentioned "F4MLV/CA2RXU firmware")

- Fabrice F4MLV (France, GitHub moricef). Runs a mountain-top CA2RXU digipeater F4MLV-10; sends fixes upstream to the CA2RXU iGate (PR #463 digi path substitution, issue #467 RF-to-IS dedupe); his iGate identifies as "CA2RXU_LoRa_iGate v4.0.2RXT" (a CA2RXU build with his changes; "RXT" not explained).
- Also writes "ESP32 LoRa Tracker LVGL-UI" (GPL-3, github.com/moricef/LoRa_APRS_Tracker, web installer moricef.github.io/LoRa_APRS_Tracker): touchscreen tracker firmware for the T-Deck Plus and Elecrow CrowPanel, OLED build for T-Beam V1.2. Fourth T-Deck Plus candidate, not yet read in detail.

## Dec 6, 11:50: T-Deck Plus firmware comparison (four candidates, read from each repo)

- **F4MLV "LVGL UI Edition"** (moricef/LoRa_APRS_Tracker, v2.12.1, updated Nov 16, GPL like CA2RXU): a fork of the CA2RXU tracker with a full touchscreen UI (LVGL), raster OSM tiles and vector NAV maps from SD, threaded conversations, contacts, quick reply from map/station list, per-station stats, APRS-IS upload over Wi-Fi, BLE TNC (KISS from CA2RXU, TNC2 over NUS), pocket screen lock (Q then Space), idle power saving, web config, `/screenshot` and `/log` over Wi-Fi. Own tocall APLVGL. Builds: T-Deck Plus 433 (variant `ttgo_t_deck_plus_433`), CrowPanel 3.5, T-Beam V1.2 OLED. Thanks N7UV for logs, so Jon uses it. Option "native LoRa APRS frames": leave Tx on text (other firmware ignores native).
- **Platy** (oumike/platy-aprs, v0.1.x, GPL): written from scratch; maps, APRS-IS client, iGate and digi modes, BLE KISS, web UI, OTA; Launcher dual boot per Martin.
- **lora-aprs-pager** (radiohound, MIT): from scratch; heading-up map, read-aloud, phone setup; T-Deck build one day old; no BLE/APRS-IS mentioned.
- **CA2RXU tracker** (plain): mature, text screens, no map, no APRS-IS.
- Recommendation: F4MLV first (CA2RXU core everyone runs plus the map/touch UI, actively maintained, used by N7UV); Platy second; pager to watch; plain CA2RXU as fallback.

- Dec 6 13:00: bulletin sent once from K2GIA-1 (Graywolf, 2 m, roof antenna) To BLN1: "New Jersey APRS Discord. NJ,NY,PA,DE join: discord.gg/zeyHrRfFW5" (64 chars). Plan: resend a few times spread out today, then once a day for a few days at different times. Check digipeating on aprs.fi raw packets for K2GIA-1.
- Dec 6 13:00 bulletin result: aprs.fi raw shows it sent 4 times ~31 s apart (12:59:27-13:01:01, same msg id {200}: Graywolf numbers bulletins and retries them like messages), then stopped. Digipeated by KB2EAR-1 and TOMRVR (Toms River), gated by N2DML-2, KC2GOW-2, KC2MDN-1, N2MH-15. Listed on aprs.fi/bulletin/ (13:15). Lesson: Graywolf is not a clean bulletin sender; 4 sends in 2 minutes counts as today's quota. H9 OPS app sends bulletins properly (once or timed repeats).

## Dec 6, 13:45: "on the air" channel built (onair mode); rf relay noise filters

- Charlie's idea, like the new-node channels on his Meshtastic/MeshCore Discords: a PUBLIC channel posting each station heard over the radio within 175 km, once a day, labelled 2 m or LoRa. Built as relay mode `onair` (one APRS-IS connection as K2GIA-13, receive only). Design and filters in relay/README.md. Not yet installed; first run is a dry-run count on cnjmesh3. APRS-IS is not reachable from the build sandbox, so the parser is tested with crafted packets only (uncompressed, compressed, Mic-E).
- Why the filters: Charlie's screenshots after K2GIA-1 moved to the roof antenna show much more 2 m traffic, including telemetry set-up messages a station sends itself (W2KGY-2 "UNITS..."), bot replies to other people (MPAD to KE2IIG-5), and NWS statements re-sent with the zone list reordered (KB2EAR-13 NWS_STMNT at 12:43 and 13:41).
- LoRa rf relay now drops PARM./UNIT./EQNS./BITS. messages and dedupes bulletins/NWS for 12 h (NWS keyed on "time,event").
- **For the 2 m chat (cnjmesh1/graywolf-discord, not this folder):** the same filters would help its #aprs-rf-nj posts in the Meshtastic NJ, MeshCore NJ and APRS NJ Discords: drop telemetry set-up messages; dedupe NWS_* on "time,event" for 12 h (or send NWS_* to an alerts channel); consider adding MPAD and other bots to its blocklist. Code to copy: `rf_event` and `dupe_window` in lora-aprs-dashboard/relay/aprs_discord_relay.py.
- Dec 6 13:50: Charlie: NWS_STMNT messages mean nothing to him, so don't relay them. LoRa rf relay now drops any message addressed to NWS* (the 12 h bulletin dedupe stays for BLN). For the 2 m chat: drop NWS_* too (instead of deduping). MPAD = Multi-Purpose APRS Daemon (DF1JSL's bot: weather, repeaters, satellites...); its posts are replies to people who queried it, so block it in the 2 m relay. Readable NWS alerts remain the separate open idea (NWS API feed).
- Dec 6 13:55: Charlie asked to stop MPAD posts now; this chat now handles 2 m too (his decision: "the channel morphed into 2 m, go with it"). Edited cnjmesh1/graywolf-discord: MPAD and QRX added to BLOCKLIST; new `is_noise` drops NWS_* statements and telemetry set-up messages (W2KGY-2 sends "UNITS.", not the spec's "UNIT.", so both match). LoRa relay: same prefixes plus sender == addressee. Onair dry run (13:48-13:50): 13 stations in ~2.5 min, mostly 2 m, reaching CT, Jim Thorpe PA and MD at 175 km; LoRa detection worked (K3YLE-9). Volume decision pending.
- Dec 6 13:55: UTC bot (time replies) also flooded #aprs-rf-nj; MPAD replies included a street address. Both relays now block bots/gateways as sender or recipient: MPAD UTC WXBOT QRX CQSRVR WLNK-1 EMAIL-2 SMSGTE (plus the old list). The LoRa relay's list lives in cnjmesh3's relay.env, so it was updated there too.
- Dec 6 13:58: WXNOW (another weather bot) appeared next. Instead of listing bots one by one, both relays now drop any message whose sender or addressee has no digit in its base call (real callsigns always do): covers MPAD, UTC, WXNOW, WXBOT, WLNK-1, EMAIL-2, NWS_*. Bulletins BLN0-9 still pass (digit). Trade-off: digit-less tactical calls are dropped too.
- Dec 6 14:00: installed and verified on both Pis: cnjmesh1 graywolf-discord has is_service (line 25); cnjmesh3 relay has the no-digit rule (line 545), RF_BLOCKLIST in relay.env updated, aprs-discord-rf restarted. Onair not yet installed as a service; open question: 2 m NJ-only, LoRa full 175 km.
- Dec 6 14:02: Charlie OK'd 2 m NJ-only, LoRa full 175 km. ONAIR_2M_STATES (default NJ) added; unknown town = 2 m skipped. Next: Charlie creates the public channel + webhook, then install the aprs-discord-onair service.
- Dec 6 14:03: REPEAT (repeater-finder bot) replies still posted: they arrive at K2GIA-1 as THIRD-PARTY packets (internet message transmitted by an iGate such as KB2EAR-1), whose outer source is the iGate, so the bot check missed them. Bridge now checks the inner sender and addressee of third-party packets against BLOCKLIST and is_noise.
- Dec 6 14:04: third-party fix installed on cnjmesh1 (line 228), graywolf-discord restarted.
- Dec 6 14:15: on-air LIVE. Channel #whos-on-the-air-nj (APRS New Jersey Discord), webhook in cnjmesh3 relay.env as DISCORD_WEBHOOK_ONAIR (line was appended twice, same value, harmless), ONAIR_2M_STATES=NJ. aprs-discord-onair.service enabled and running, APRS-IS login K2GIA-13 verified (T2PERTH). Watch the first hour's volume; hourly count line in journalctl -u aprs-discord-onair.
- Dec 6 14:29: antenna setup for now (Charlie): K2GIA-1 (2 m Graywolf) stays on the roof antenna; K2GIA-10 (LoRa iGate) is on a whip. Expect K2GIA-10 to hear less LoRa (it is often the only LoRa iGate nearby), so nearby LoRa stations may be missing from #whos-on-the-air-nj and #lora-aprs-rf-relay until it is back on a better antenna.
- Dec 6 14:42: new Discord invite https://discord.gg/NQh9t2FYxr (Charlie). Use it from now on; the old zeyHrRfFW5 link appears in earlier messages, the BLN1 bulletin and drafts.
- Dec 6 14:55: malformed-ack filter reverted at Charlie's request (one auto-ack isn't worth filtering yet). Re-apply from git history if they keep showing up.
- Dec 6 15:05: on-air 🆕 tag built — all-time 'known' list + 'since' in /var/lib/aprs-discord-onair/state.json on cnjmesh3; tags start after ONAIR_NEW_AFTER_DAYS (7) so the list fills first.
- Dec 6 15:10: on-air now also posts 💬 message senders heard over RF (town from last beacon seen; else only if K2GIA-1/-10 heard it, shown as "heard by"). Invite text Charlie uses: link first, then "NJ 2m & LoRa APRS Discord, pls join".
- Dec 6 15:45: 2 m bridge (cnjmesh1): paused-stations file /opt/graywolf-discord/paused.txt (no restart to edit) + 30-min repeat filter for messages (KE2CNN-7 retries). Charlie wanted a pause list for KE2CNN.
- Dec 6 16:25: built the dashboard's **NJ on the air** tab (Charlie's idea: live map of #whos-on-the-air-nj). On-air writes /run/aprs-discord-onair/today.json (RuntimeDirectory, 0644) every 15 s; dashboard serves it at /api/onair. Today's stations posted before this version get pins as they're heard again, without reposting. Needs the onair unit file reinstalled (RuntimeDirectory lines) + daemon-reload.
- Dec 6 16:50: NJ map moved off the receiver page to its own page (`/nj` on 8090, and alone on public port 8091) so only the map can be published. Plan (Charlie: publish in Discord + button on cnjmesh.me): tunnel hostname aprs.cnjmesh.me -> http://10.0.0.186:8091 on cnjmesh1's cloudflared; cnjmesh.me gets an APRS group with one button (repo copy edited; Netlify drag deploy). Public page has a Discord invite link in the footer.
- Dec 6 16:40: 2 m bridge posts now titled "📻 2 m RF Message" / "📻 2 m RF Direct" (was 📡 RF Message) in all servers, so they can't be mixed up with LoRa posts. NJ APRS Discord mirror (DISCORD_WEBHOOK_RF_NJAPRS / _INTERNET_NJAPRS) being switched on: Charlie making #2m-aprs-rf-relay and #2m-aprs-internet-relay.
- Dec 6 16:41: NJ APRS Discord mirror LIVE on cnjmesh1: DISCORD_WEBHOOK_RF_NJAPRS -> #2m-aprs-rf-relay, DISCORD_WEBHOOK_INTERNET_NJAPRS -> #2m-aprs-internet-relay (APRS New Jersey server; URLs only in /opt/graywolf-discord/.env). Bridge restarted clean with the 📻 2 m titles. Still pending from the map work: cnjmesh3 nj.html install, tunnel hostname aprs.cnjmesh.me on cnjmesh1, Cloudflare CNAME, Netlify deploy, Discord topic link.
- Dec 6 16:55: https://aprs.cnjmesh.me LIVE (cloudflared on cnjmesh1: ingress aprs.cnjmesh.me -> http://10.0.0.186:8091, backup /etc/cloudflared/config.yml.bak-dec6; Cloudflare CNAME aprs -> tunnel, proxied). 23 stations shown. Left: Netlify deploy of cnjmesh.me APRS button, Discord channel-topic link.
- Dec 6 17:40: built watchdogs/status-checker (todo 15, cnjmesh.me 'Currently unavailable'): cnjmesh3:8092 /status.json, tunnel status.cnjmesh.me, alerts via ALERT_WEBHOOK_URL in /opt/status-checker/status.env (copy of relay.env's #cnj-infrastructure-alerts webhook). 6 tests + Chromium check of the homepage script.
- Dec 6 17:38: status.cnjmesh.me CNAME + tunnel line done by Charlie (status checker live). Todo added: off-site option via UptimeRobot.
- Dec 6 17:40: saved Charlie's uploaded live site files to website/live-snapshots/2026-12-06/ (pre-APRS rollback copy). Durable 'Currently unavailable' to-do written in todos.md (UptimeRobot + Cloudflare Worker).
- Dec 6 17:46: Charlie deployed the new zip to Netlify (APRS button + 9 counters); says everything running OK. website/cnjmesh-me/ matches live.
- Dec 7 11:10: tools/find_lora_stations.py: lists LoRa stations (by tocall) in an area from APRS-IS, iGates included (on-air skips internet-only iGate beacons, so most Long Island iGates never post there). For Charlie's Long Island recruiting: W2SBL-10 = Symbol Technologies ARC (club email on ARRL page, net Mon 8 PM 146.940); N2VEN-10, KD2UWR-10 via QRZ.
- Dec 7 11:15: find_lora_stations.py fixed (read loop died on the first quiet 5 s: makefile+timeout). cnjmesh3's repo clone has diverged local commits (git pull refuses); harmless since installs use git show, clean up later.
- Dec 7 11:20: started lora-aprs-dashboard/RECRUITING.md (callsigns + status only, no emails). AD2KJ = Long Island cluster, Charlie has his email.
- Dec 7 14:20: tactical group channel built in both relays (GROUP_NAMES + DISCORD_WEBHOOK_GROUP). Moricef confirmed mainline Graywolf (incl. Charlie's 0.13.13) already has tactical group nets; his fork only adds 30 s dedupe of group repeats. Luke AE5AU: any app can send to a group, displaying incoming group messages is the weak part -> Discord channel is the display. Waiting on Charlie: group name + webhook.
- Dec 7 14:20: CA2RXU himself (the firmware author) joined the Discord.
- Dec 7 14:20: PENDING for Charlie at his workstation (cnjmesh1): install the graywolf-discord bridge with the new self-addressed filter (drops telemetry setup like W3NEP-2's typo'd "MQNS."), restart graywolf-discord, check status. Commit 61699b0. Also still pending: group name + webhook for the tactical group channel.
- Dec 7 16:30: outreach plan: Discord poll (single choice: running+helping / running / willing to set up / need help / not interested), Flash Night as a Discord Event Thu Jan 21 2027 8 PM ET (Interested = RSVP), pinned starter-kit post (CA2RXU web flasher, 433 MHz boards, 433.775 EU profile).
- Dec 7 17:33: correction: the roof Comet GP-3 dual-band (2 m/70 cm, ~25 ft RG-213) feeds Charlie's 2 m APRS radio. K2GIA-10 is on a whip, not the roof antenna. GP-3 is rated 430-450 MHz on 70 cm, so 433.775 is in band. Plan option: Comet CF-416A duplexer (1.3-170 / 350-540 MHz, 60 dB isolation) to put -10 on the GP-3 too. Idea from Kyle Y (Discord): diplexer to share one dual-band antenna between 2 m and LoRa.
- Dec 7 17:38: history: -10 was on the roof GP-3 until about Dec 5-6, when Charlie moved the GP-3 to his 2 m radio (to message 2 m stations about the Discord) and put -10 on a whip. The CF-416A duplexer would let both share the GP-3. The dashboard's rx history before vs after the swap is a ready-made roof-vs-whip comparison.
- Dec 7 18:34: DONE on cnjmesh1: bridge with self-addressed filter installed (backup at graywolf-discord-bridge.py.bak), graywolf-discord restarted and running.
- Dec 8: Charlie bought the Comet CF-416A (same unit Kyle Y runs) to share the roof GP-3 between the 2 m radio and K2GIA-10. Pending: install + roof-vs-whip comparison from dashboard data.
- Dec 8: APRS Connect (AxelStack LLC, aprsconnect.com; closed source; free over APRS-IS, Pro $3.99/mo for radio links). Has a Yaesu/Kenwood-style group listen list (Settings > Messages > Group messages, names up to 9 chars, several saved, on/off; over APRS-IS it asks the server for each group). This revives the NJAPRS tactical group idea: works with APRS Connect, Graywolf tacticals, Kenwood/Yaesu group codes. Also supports TD-H9 and CA2RXU tracker over BLE (Pro), KISS over TCP (Pro). Group-chat relay code is built; cnjmesh1/cnjmesh3 env + installs NOT yet run.
- Dec 8 15:40: malformed-ack filter back on (both relays), broadened to catch "AA: auto-ack" (KD2GXI->KD2GXI-7). Charlie asked after it reappeared.
- Dec 8 17:09: malformed/auto-ack filter installed and confirmed running by Charlie on cnjmesh1 (graywolf-discord, up 17:06:44) and cnjmesh3 (aprs-discord-rf and aprs-discord-onair, up 17:08:05). There is no aprs-discord-listen unit on cnjmesh3; only rf and onair run aprs_discord_relay.py. Not yet seen filtering a live ack.
- Dec 8 17:35 PENDING: (1) group chat: NJAPRS + #njaprs-group-chat webhook given Dec 7; GROUP_NAMES/DISCORD_WEBHOOK_GROUP not yet added to cnjmesh1 .env or cnjmesh3 relay.env (code already installed). (2) iGates & digis map layer: relay side installed Dec 8 17:08; dashboard.py + static/nj.html not yet installed on cnjmesh3 (/opt/lora-aprs-dashboard, restart lora-aprs-dashboard). (3) CF-416A arrives Dec 9: note swap time for whip-vs-roof comparison. (4) APRS Connect test of NJAPRS (phone K2GIA-6, Pro trial ends ~Dec 15).
- Dec 9 09:45: graywolf-discord: one shared dedupe key (msg_key: sender + text minus {msgid}) for packet-log and message-DB paths; fixes double posts of K2GIA-1's sent messages (DB 'Via: RF' + digipeated echo) and of messages heard via two digis. Same text from same sender within 30 min now posts once.
- Dec 9 09:58: compact Discord post format in graywolf-discord and the LoRa relay: '<icon> **From:** X · **To:** Y · **Msg:** text' + grey '-# **Via:** path · local time'; UTC header dropped. Dedupe unaffected. Not yet installed.
- Dec 9 10:30: **NJAPRS group plan (verified):** an APRS group is just an addressee name; no member list (APRS Connect docs: "addressed to a name instead of a callsign", up to 9 letters/digits, sent once with no message number/acks; over APRS-IS the app asks the server for each group). APRS-IS g/ filter passes every message to that addressee. Graywolf auto-adds g/<tactical> to its server filter for each enabled tactical, and has IS->RF rules of type "Message Dest". **Discord feed is now ONE source:** the onair service on cnjmesh3 adds g/NJAPRS to its APRS-IS filter and posts every NJAPRS message to #njaprs-group-chat ("👥 **NJAPRS** · CALL: **text**", same sender+text once per 30 min). The rf mode now skips group messages, and cnjmesh1's bridge must NOT get GROUP_NAMES/DISCORD_WEBHOOK_GROUP (would double-post). Limits: only messages that reach APRS-IS show (RF-only ones no iGate hears won't); internet-only senders (APRS Connect over IS) do NOT reach RF radios unless an iGate gates NJAPRS IS->RF (Graywolf rule Message Dest NJAPRS, test in simulation mode first; loop/duplicate behaviour unverified).
- Dec 9 10:25: **Charlie's NJAPRS goal (his words: leverage APRS itself to send and receive; Discord is secondary).** Plan, in order: (1) TD-H9 on APRS Connect over BLE (K2GIA-6, Pro trial), NJAPRS group with Send via = radio; (2) NJAPRS tactical in Graywolf (auto g/ filter); (3) cnjmesh3 relay.env GROUP_NAMES + webhook, install relay, restart rf + onair (cnjmesh1 gets no group env); (4) RF test; (5) Graywolf IS->RF rule Message Dest = NJAPRS, Allow, in SIMULATION first, then live (bridges LoRa/internet group traffic onto 2 m); LoRa-side gating via -10 unverified. Rollout after his test: a few regulars (Rick, K2ERK) -> on-air bulletin "NJ APRS group chat: add NJAPRS to your msg groups & say hi!" (1-2x/day for a few days) + DMs "Join NJ APRS group chat: add NJAPRS as a msg group. 73 K2GIA" -> pinned how-to in #lora-start-here -> Flash Night Jan 21. **When Charlie asks later: recap, draft all his messages, and give step-by-step instructions.**
- Dec 9 13:31: INSTALLED on cnjmesh1: graywolf-discord with shared dedupe + compact bold format (backup .bak), running.
- Dec 9 13:34: INSTALLED on cnjmesh3: relay (group feed via g/NJAPRS on onair, compact format), dashboard.py + nj.html (iGates & digis layer); GROUP_NAMES/DISCORD_WEBHOOK_GROUP added to relay.env; rf, onair, dashboard restarted and running. Pending: NJAPRS tactical in Graywolf + first test message.
- Dec 9 13:41: NJAPRS works end to end: NJAPRS tactical added in Graywolf, test from K2GIA-1 posted to #njaprs-group-chat the same minute. 13:59 Charlie announced it there (@everyone). Still parked: Graywolf IS->RF rule (simulation first), APRS Connect radio hookups, -9 reflash to BLE (V4), Graywolf 0.14.14 upgrade (Mic-E fix; re-check bridge after).
- Dec 9 19:07: K2GIA-9 T3 reflashed (factory) to CA2RXU LoRa APRS Tracker V4.0.2 (board LoRa32 V2.1/1.6.1, TNC 433MHz). Config: K2GIA-9 in all 3 profiles, Smart Beacon + GPS Eco off, Mic-E blank, path WIDE1-1, Disable GPS on, LoRa profile 1 433775000/SF12/CR5/125k/20 dBm, CAD on, Bluetooth BLE + KISS, device name LoRaTracker9. Stock APRSdroid (Classic only) can no longer pair; use APRS Connect or another BLE app. Back on the cnjmesh1 powered hub, /dev/serial/by-id/usb-1a86_USB_Single_Serial_58EF088583-if00 -> ttyACM0. Still parked: APRS Connect radio hookups.
- Dec 9 20:25-20:28: HOTG (#APRSThursday, ANSRVR group "N:HOTG ...", usually addressed to KC1IKA) now dropped by both relays at Charlie's request (volume). INSTALLED: cnjmesh1 graywolf-discord bridge (20:25), cnjmesh3 relay rf + onair (20:27). Pattern: text starts with N:HOTG / CQ HOTG / U HOTG / HOTG.
- Dec 9 21:00: K2GIA-9 now paired with Ramble over BLE (network NJ LORA APRS, 433.775; identity set to K2GIA-9 on the network home via the identity pill; callsign is app-side, nothing written to the TNC). K2XAP (Alec, NYMe; on the RECRUITING list) is active in Ramble's #ramble-app Discord and appears to be involved with the app. He says: Ramble supports APRS and LoRa APRS via TNC today; he is considering firmware for T114-class boards so the tracker caches packets and the app gets radio-level control (Ramble currently can't set or check frequency on a KISS TNC); his custom firmware speaks Meshtastic/MeshCore (or both) but those radio settings are too different to run alongside LoRa APRS on one device. Unconfirmed: that he is the developer.
- Dec 10 11:05 — Relays now drop every auto-answer message (text starting "AA:", per APRS spec addendum 1.1) in both the 2 m bridge and the LoRa relay. Trigger: KD2GXI -> KD2GXI-7 "AA: auto-ack" posted to #2m-aprs-rf-relay at 10:54 even though the Dec 8 "AA: auto-ack" filter should have matched it. Cause not yet found; checking the raw Graywolf log line and the installed copy on cnjmesh1.
- Dec 10 17:50 — AA: filter (5b1d7df) INSTALLED: cnjmesh1 graywolf-discord (running since 17:46:23) and cnjmesh3 aprs-discord-rf + onair. Checks on cnjmesh1 for the 10:54 KD2GXI -> KD2GXI-7 'AA: auto-ack' post: the live bridge copy already had the Dec 8 filter, and Graywolf's journal (10:53-10:56), the graywolf-discord journal (10:50-10:58) and the messages table (grep auto-ack) all came back empty, so the cause is still unexplained. The bridge logs only on a successful primary post and mirror posts are not logged. If one slips through again, check the same three places within minutes.
- Dec 10 18:05 — Relay-channel posts now go out as Discord silent messages (flag 1<<12, SUPPRESS_NOTIFICATIONS: no push or desktop alert for anyone, regardless of each member's notification settings; confirmed in Discord's webhook and message docs). 2 m bridge: rf, internet and all mirrors (MeshCore, NJAPRS); LoRa relay: rf and is channels. NOT silent: NJAPRS group chat, who's-on-the-air, alert channels. DISCORD_SILENT=0 in the env file turns it off. Silent messages can still show the channel as unread (white dot); only the alert is suppressed. Not yet installed.
- Dec 10 18:15 — CORRECTION to the 18:05 entry: #lora-aprs-70cm-relay (Meshtastic and MeshCore copies) is NOT fed by aprs_discord_relay.py; it is fed by lora-aprs-discord-bridge-v2.py on cnjmesh1 (/opt/lora-aprs-discord/, service lora-aprs-discord-bridge). That bridge now sends silent posts too (same flag, same DISCORD_SILENT=0 off switch). The cnjmesh3 aprs-discord-rf channel is a different feed. Not yet installed.
- Dec 10 19:37 — CHOSEN invite message for the 2 m APRS Discord invite run (63 chars, under the 67 limit): "NJ APRS Discord: https://discord.gg/NQh9t2FYxr join grp: NJAPRS". Not sent yet; recipients come from the on-air relay's list (today's file only, 175 km circle), minus Discord members, infra and non-NJ. The callsign list itself is generated, not committed.
- Dec 10 20:25 — DECISION (Charlie): the 2 m bridge's message dedupe key (sender + text, no addressee, 30 min window) is intentional and stays. It stops a sender repeating one text to many callsigns, which is what spam looks like. Side effect: the same text from K2GIA-1 to several stations posts to the relay once (seen during the Dec 10 Discord invite run, which suits it). Do not add the addressee to the key.
- Dec 10 20:35 — Exception to the dedupe decision above (Charlie): a "73" (text starting 73, 20 characters or fewer) now keys on the addressee as well, so a 73 to two stations posts twice while a retry to one station still collapses. Everything else stays sender + text. 2 m bridge only (the LoRa relay already keys on the addressee). Pushed, not yet installed on cnjmesh1.
- Dec 11 17:58 — K2GIA-9 and K2GIA-10 not on the aprs.cnjmesh.me "who's on the air" map (Charlie). (1) -10 is an iGate, so it sits in the "iGates & digis" layer, which is unticked by default. (2) -9 has no position source: CA2RXU Tracker V4.0.2 (checked src/configuration.cpp at that tag) has NO fixed latitude/longitude field. The only related settings are other.disableGPS, other.nonSmartBeaconRate (15), other.standingUpdateTime (15), beacons[].smartBeaconActive, beacons[].gpsEcoMode, so nothing was "forgotten" on Dec 9; a T3 with Disable GPS gets its position from the phone app. Before the Dec 9 reflash the dots came from APRSdroid beacons (phone GPS, Bluetooth Classic). Stock APRSdroid can no longer pair with the BLE build, and Ramble has so far only sent messages (no position). What the board does with GPS disabled and Smart Beacon off (does it send its own 15 min beacons, with what position) is NOT confirmed. (3) cnjmesh1 /var/log/k2gia9-serial.log at 17:57 (file covers the day since its daily rotation): 71 lines matching K2GIA-10>APLRG1 (about one per 15 min, so -10's beacon rate is normal), and zero other lines, so no K2GIA-9 transmissions logged today (not confirmed that V4.0.2 prints TX lines to serial). (4) APRS Connect features page (https://aprsconnect.com/features, fetched Dec 11): a CA2RXU-firmware LoRa tracker connects over Bluetooth LE as a radio channel in KISS or plain text; radio channels need Pro; beacons are set up separately and routed per beacon to any channels (radio, APRS-IS or both); position from GPS or a fixed location; each channel row has a manual BEACON button; "a fresh install transmits nothing until you turn beaconing on". Menu paths are not on the page. Next: add a BLE radio channel for LoRaTracker9 in APRS Connect (phone K2GIA-6), route a beacon to it, send once, and watch k2gia9-serial.log for a TX line and APRS-IS (b/K2GIA-9 or b/K2GIA-6) for the position. Pro trial ends ~Dec 15. Callsign on the air will be the app's (K2GIA-6 unless its SSID is set to 9); nothing is written to the TNC. Still NOT recorded for -9: beacon interval, symbol, comment text, telemetry, battery, display (unknown, not default).
- Dec 11 18:10 — Decision (Charlie): K2GIA-9 (old LilyGO T3 V1.6.1) stays as is, no GPS module and no phone app beaconing for it, so it will not have its own dot on aprs.cnjmesh.me. The position job moves to the LoRa APRS T-Deck Plus (real GPS) when it arrives. K2GIA-10 (iGate) shows under the "iGates & digis" layer on the map. When the T-Deck arrives: check which firmware supports it (unconfirmed) and record every config field here.
- Dec 11 18:15 — CORRECTION (Charlie): the Dec 9 19:07 K2GIA-9 entry says path WIDE1-1, and that is wrong. The real path is not recorded anywhere (earlier plans: WIDE1-1,WIDE2-1 or WIDE1-1,WIDE2-1,RFONLY,NOGATE). Treat every other value in that entry as unverified until checked against the setup-page screenshots. See K2GIA-9-CONFIG.md, which marks each field recorded or unknown.
- Dec 11 18:20 — Correction to the 18:15 entry: the Dec 9 flash turns (this chat, 932) show Charlie sent the V4.0.2 screenshots and was told to keep path WIDE1-1 (Claude's advice, replacing WIDE1-1,WIDE2-1 and the open RFONLY,NOGATE plan). So the repo value matches what was saved, but Charlie disputes it. Changing any -9 setting needs a factory reflash (no button, setup Wi-Fi opens only after a fresh flash). K2GIA-9-CONFIG.md now holds the field list from those turns.
- Dec 11 19:10 — Found Charlie's Dec 9 V4.0.2 setup-page photos still on disk (uploads from 6:58 to 7:05 PM) and recorded every field they show in K2GIA-9-CONFIG.md: Beaconing, Station, LoRa (4 profiles + CAD), Connectivity before and after, Hardware (display, battery, notifications, PTT). The path WIDE1-1 is the factory default and was left as is; Telemetry and Administration were never photographed. Earlier entries that said values were unverified or unrecorded are superseded by that file.
- Dec 11 19:20 — Path for K2GIA-9 corrected (Charlie): he set WIDE1-1,WIDE2-1 before saving on Dec 9, even though Claude had advised keeping WIDE1-1. The only photo of the page (6:58 PM) predates the edit. The Dec 9 19:07 entry's "path WIDE1-1" and the 18:15 / 18:20 entries are superseded: path = WIDE1-1,WIDE2-1. K2GIA-9-CONFIG.md updated.
- Dec 11 19:30 — HANDOFF.md rewritten (current state, open to-do list, working rules, lessons). The old Dec 4 to Dec 7 text was dropped; its history stays in this file. New APRS chat starts from HANDOFF.md, K2GIA-9-CONFIG.md and the last 60 lines of this file. Reminders for that chat: check the upload folder before asking for screenshots; K2GIA-9 has no fixed-position field (Ricardo asked, no reply yet); K3YLE-15 feed measurement not yet run; "73" dedupe exception not yet installed on cnjmesh1.
- Dec 11 20:15 — Ricardo (CA2RXU) answered on Discord #general (8:03 PM): "Use your board with the TNC mode (this won't ask for gps data)." His 7:14 PM question was whether the tracker has an attached GPS; Charlie said no GPS and that K2GIA-9 stays stationary just to send messages (T-Deck coming for "on the go"). Ricardo was answering the messaging case, not the map case. K2GIA-9 already runs the Bluetooth BLE + KISS (TNC) setup, which needs no GPS but also sends no position, so it still can't appear on aprs.cnjmesh.me by itself. Still unanswered: whether any CA2RXU build can beacon a fixed position, and the T3 user-button pads. Tracker README confirms the T3 (LilyGO LoRa32 v2.1) is supported as a Bluetooth TNC and as a tracker with an external GPS module.
- Dec 11 21:30 — Kyle Y (K3YLE-15) posted in #general: aprs_radio.py v1.5 (github.com/kyleyankan/prm-aprs-utils, folder aprs-incident-rf-bridge). It is a script for a ham with a radio plus KISS TNC (Direwolf/Graywolf KISS TCP 8001 or serial): it asks his Incident Feeder web service (default https://aprs-incidents.phlm.sh, endpoint /api/packets, objects near a point, ranked) for incidents near your lat/lon (default 10 miles, importance filter, max 10 objects), polls every 120 s, sends up to 6 packets per poll, re-sends unchanged objects every 30 min, and transmits them on 144.39 under YOUR callsign. v1.5 change: objects used to go out as third-party packets (some radios and apps listed them but did not map them); now plain objects from your callsign with NOGATE in the path so iGates don't send a duplicate back to APRS-IS; --third-party (or third-party = yes in the settings file) restores the old way. The feeder itself (a Pi) builds the objects from county dispatch, 511 traffic and weather service data and pushes them to APRS-IS as K3YLE-15 (the feed Charlie sampled). Facts above are from the folder's README (older than v1.5, so the third-party wording there is out of date). Impact: our relays skip objects, items and third-party packets, so nothing changes for Discord. For a #nj-incidents relay, his /api/packets (location filter plus ranking) is a better source than the raw APRS-IS firehose; its terms of use for outside programs are unconfirmed. Running his bridge on K2GIA-1 would put NJ incidents on 2 m RF under K2GIA-1; not decided, Central NJ feed coverage unconfirmed.
- Dec 12 07:10 — Charlie asked why Puerto Rico callsigns (WP4NVX to KP4LB-7, "Nitido mi hermano", "Desde El Coqui, Salinas PR", Dec 11 9:05 and 9:26 PM, Via KB2EAR-1* WIDE2) show in #2m-aprs-rf-relay. From the bridge source (cnjmesh1/graywolf-discord): a "third-party" packet is an internet message an iGate put on the air; the bridge unwraps it and picks the channel from the OUTER path, so a gated packet with no TCPIP in the outer path lands in the RF channel. So an iGate/digi KB2EAR-1 transmitted these on 2 m. Why an NJ iGate sent PR-to-PR chat is unconfirmed: iGates normally gate a message to RF only when they recently heard the addressee on RF, which would mean KP4LB-7 was on the air near KB2EAR-1 (a traveler) or that the gate is set broadly. Check pending: KP4LB-7's position on aprs.fi. Possible changes, not made: label third-party posts "gated from internet" in the Via line; optionally drop posts where both calls are outside NJ/NY/PA/DE/MD regions.
- Dec 12 07:15 — aprs.fi check for KP4LB-7 (Charlie's screenshot): last position Dec 11 21:05 EST in West Springfield, Massachusetts (about 1 mile from Springfield MA), path via KB1AEV-15* WIDE2-1 qAR W1DMR-1; companion KP4LB-D (D-STAR) last heard at the same spot Dec 9. So he is NOT near NJ; the earlier "visiting traveler near KB2EAR-1" guess is wrong. Why KB2EAR-1 put his messages from WP4NVX (Salinas, Puerto Rico) on 2 m is unconfirmed: it is not explained by "addressee heard locally on RF". Likely it gates messages more broadly than expected. The relay is working as designed. Option not built: tag third-party posts "(from internet)" in the Via line. A callsign-prefix filter (KP4/WP4/NP4) was considered and rejected: PR-prefix calls live in NJ too.
- Dec 12 07:25 — 2 m bridge (cnjmesh1/graywolf-discord): internet messages that an iGate put on 2 m now carry "gated from internet" in the grey Via line (example: "Via: KB2EAR-1* WIDE2 · gated from internet · 9:05 PM"). Journal path: third-party packet heard on RF. DB path: the message row's raw_tnc2 or via column contains ":}" or TCPIP. Six new offline tests (19 total, all pass). UNVERIFIED: what the live Graywolf DB stores in raw_tnc2 for a gated message (no real row seen yet); if a gated post appears without the tag, look at that row first. Not installed until Charlie runs the cnjmesh1 steps.
- Dec 12 11:10 — bluetmr (Discord DM, public repo github.com/rheiss/aprs_marinewx_discord, MIT, plain Python, no packages) built NWS marine forecasts for the NJ coast (zones ANZ338 New York Harbor, ANZ450 Sandy Hook to Manasquan, ANZ451 Manasquan to Little Egg, ANZ452 Little Egg to Great Egg, ANZ453 Great Egg to Cape May; source tgftp.nws.noaa.gov). Two scripts: aprs_marinewx_discord.py posts one embed per zone to a Discord webhook (headlines plus next 2 forecast periods, red/orange/blue by hazard; cron suggested at 6:15 AM; NWS issues about 4 AM and 4 PM), and aprs_marinewx_lora.py builds one APRS group bulletin per zone (BLN1MWX to BLN5MWX, 67 characters or less, example "SandyHk-Manasq SCA til 11A;GaleWtch Mon. NW15-20G25 3-5ft") and sends it as KISS over TCP or serial; preview by default, needs --send and a real APRS_CALLSIGN. Charlie replied he'd look and offered a channel plus webhook if bluetmr hosts it (his reply pending). Reviewed: read the LoRa script in full, skimmed the Discord one; ran the LoRa preview offline against his samples (--samples) and it printed five correct bulletins; did not post or transmit anything. Notes: K2GIA-10's KISS TCP 8001 (TX injection only) is exactly what --kiss-tcp needs; our earlier lesson is that bulletins reach almost no one (most apps hide messages not addressed to you); his roadmap item "post only when the forecast changes" matters (stale re-posts). Not decided: who hosts it, channel name, whether K2GIA-10 sends the LoRa bulletins.
- Dec 12 11:05 — bluetmr's marine forecast project: he will host it himself, most likely as an AWS Lambda function (not a cron on a local VM). Charlie will create the Discord channel and a webhook (or give him channel access) when he is home this evening. His repo's Lambda file only fetches and returns JSON today, so posting to Discord from Lambda is his to add; "post only when the forecast changes" needs somewhere to keep the last hash (Lambda keeps no state). Nothing for cnjmesh1 or cnjmesh3. Open: channel name, who makes the webhook.
- Dec 12 12:55 — Decision: bluetmr hosts the marine forecast project (repo github.com/rheiss/aprs_nynj_marinewx, renamed Dec 12; now Discord post, LoRa/APRS-IS bulletins and an APRS message bot, Linode deploy docs). Charlie does not host any of it. Charlie only creates the Discord channel and gives bluetmr Manage Webhooks on it (or a webhook). To ask bluetmr: post once a day (his docs say 6:15 AM and 4:15 PM, twice), silent posts (no suppress-notifications flag in his code), post only when the forecast changes (still on his to-do list). Our LoRa relay on cnjmesh3 already drops BLN bulletins. Review caveat: I did not run his tests or scripts (auto mode blocked it); read the bot, README and deploy files only. Nothing to install on cnjmesh1 or cnjmesh3.
- Dec 12 13:00 — Discord handle bluetmr is Rick KD2ETU (same profile picture as his "Rick KD2ETU" nickname in the APRS - NEW JERSEY server, per Charlie's screenshot; GitHub user rheiss, repo github.com/rheiss/aprs_nynj_marinewx). Same person as the first Discord recruit (Dec 4) and operator of iGate KD2ETU-10. Channel plan for his marine forecast feed: #nj-marine-weather, webhook name "NJ Marine Forecast", topic "NWS coastal marine forecast, NY Harbor to Cape May. Unofficial, check weather.gov/marine. Fed by bluetmr (KD2ETU)."
- Dec 12 16:25 — Handoff to the new APRS chat. Added to HANDOFF.md the items that lived only in the old chat: Jay's unsent reply drafts and the rule to get his OK before passing his tips on (no draft text, no callsign lists in the repo), Ricardo "let go", re-ranking Tier 2 (digi and iGate operators first), ticking the "iGates & digis" layer to find K2GIA-10, plus the marine feed plan and that one cnjmesh1 install covers both the "73" exception and the "gated from internet" tag. The cnjmesh1 install must run only once; either chat's steps work. From here the new chat owns all of it.
- Dec 12 16:25 — INSTALLED on cnjmesh1: graywolf-discord bridge at 2fbd10a (the "73" dedupe exception + "gated from internet" Via tag). Backup /opt/graywolf-discord/graywolf-discord-bridge.py.bak-dec12; grep count of "gated from internet" = 2; service active since 16:25:56. Not yet seen on a live gated post.
- Dec 12 16:45 — Marine feed channel created: #nj-ny-marine-weather (name changed from the planned #nj-marine-weather), webhook "nj-ny-marine-weather" made by Charlie (URL not in this repo). bluetmr1621 (Rick KD2ETU) has Manage Channel + Manage Webhooks on it; Charlie is fine with him editing or deleting it. Next: Charlie DMs Rick the webhook and the three asks (silent posts, once or twice a day, post only on change).
- Dec 12 16:47 — K3YLE-15 10-minute APRS-IS capture on cnjmesh3 (about 16:26 to 16:36 EST, b/K3YLE-15): 10 packets, 8 different objects (FIREKNWSY and TRAFZFKTK each sent live `*` then killed `_`). All in southeast PA (Limerick, Cheltenham, Chester County, North Wales, Bristol, Coatesville, Warwick; lat 39.98 to 40.23, lon -74.91 to -75.82); zero NJ. No timed re-send of the whole list seen: packets go out when an incident opens or closes (about one a minute), so the earlier "re-sent on a timer" guess is not supported. Central NJ coverage still unconfirmed; next check is Kyle Y's /api/packets for a Central NJ point (query format from his INSTALL.md: ?lat=&lon=&miles=&min=low|medium|high|critical&via=CALL).
- Dec 12 16:49 — Kyle Y's /api/packets for Central NJ (lat 40.49, lon -74.45, 25 miles, min=low, via K2GIA-15): count 0 at every level, no bulletins, feeder "sending": true. With the 10-minute capture (all SE PA), Central NJ is not covered today. #nj-incidents relay idea PARKED until the feeder adds NJ sources; re-run the same query to check.
- Dec 12 16:58 — Charlie DMed Rick (bluetmr) the #nj-ny-marine-weather webhook, his channel/webhook rights, the silent-post line ("flags": 4096 in post_to_discord(), optional if it gets noisy) and a reminder to keep the webhook out of GitHub. The "post only on change" ask was not sent. Rick now owns the feed; nothing to install on our side.
- Dec 12 17:02 — Antenna comparison (tools/antenna_compare.py) found nothing to compare. The dashboard DB on cnjmesh3 (Nov 29 to now) holds 529 direct receptions, almost all from our own K2GIA-9 and K2GIA-5 on the same desk; other stations only Dec 1 (SP0LND-14, 309, avg -124 dBm), Dec 3-4 (W2MMD-10, KG4JYA-11, WINLINK, around -143 dBm). Nothing received at all Dec 7, 8 and 10 to 12; Dec 9 only K2GIA-9 x3 (-37 dBm, the reading in HANDOFF, taken on the whip before the diplexer). K2GIA-10 is still transmitting (tx rows up to 16:50). So no other LoRa station is heard often enough to compare whip vs roof, and -9 is too close to count. Since the diplexer (Dec 10 evening) -10 has logged zero receptions; expected if nothing transmitted (-9 only sends when Ramble sends), but receive through the diplexer is not yet proven. Next: send one Ramble message from K2GIA-9 and confirm it shows on the dashboard.
- Dec 12 17:05 — Only non-own LoRa stations K2GIA-10 has heard (dashboard DB, Nov 29 to now): W2MMD-10 "GCARC Clubhouse" iGate, heard DIRECT at 94 km, -144 dBm / SNR -22 dB (edge of SF12 decode), Dec 3 06:53 and Dec 4 06:44 and 06:51 EST, while -10 was still on the roof GP-3 (before the Dec 5-6 whip swap). The KG4JYA-11 (AQI object near Clarksboro) and WINLINK (W2MMD-4 VARA FM gateway object) lines were third-party packets W2MMD-10 transmitted, so it gates IS to RF. Dawn timing suggests tropospheric enhancement (unconfirmed). Same club as Charlie's pending GCARC talk: good opener. SP0LND-14 (309 packets Dec 1) not yet examined.
- Dec 12 17:15 — Charlie has APRS Connect Pro (trial, may cancel) and wants to try it on LoRa through K2GIA-9. From aprsconnect.com/docs (ble-tnc, messaging, beaconing, fetched Dec 12): Radio > Add channel > Bluetooth LE TNC > Bluetooth device CHOOSE (scan ~20 s, LoRaTracker9 should be tagged LIKELY TNC) > Protocol Automatic. A BLE device stops advertising while connected, so Ramble must be disconnected first. Packets go out under the app's callsign (K2GIA-6), not K2GIA-9. Message routing: Settings > Messages > "Where messages go" (All channels default, RF first, APRS-IS first, RF only, APRS-IS only); per-message "Send via" EVERYWHERE or ticked channels. Diagnostics section at the bottom of each channel. Charlie's rule stands: no position beacon from the app over -9. Not documented: the label for routing a beacon away from a channel.
- Dec 12 17:20 — Callsign through a KISS TNC (checked): in KISS the app writes the source callsign into each frame, and the tracker's own callsign field is not used. Dashboard proof: Dec 5-6 K2GIA-5 (APRSdroid) was heard on LoRa at about -62 dBm, same level as K2GIA-9, so APRSdroid also sent as its own app callsign through -9. APRS Connect docs: no per-channel callsign is documented; "Your other callsigns" only receive/ack (never beacon or show on the map); to SEND as K2GIA-9 use a conversation's ⋯ menu "Message as <call>" (unmerged) or "Sending as <call>. Change" (merged); an extra beacon profile can transmit as another SSID. Earlier line "goes out as K2GIA-6" corrected: it goes out as whichever callsign the app sends with.
- Dec 12 17:27 — APRS Connect on Charlie's Android phone (screenshots): Messages screen shows RF pill grey (no radio channel connected yet) and IS green; banner "Beaconing is off" (matches his no-phone-position rule); filter "7 of 9 types". What's new items that matter here: per-channel digipeater path (Radio > channel page, "Same as the station" / None / own path, Pro); "Direct RF range" map layer (line + distance to every station your radio heard direct); reply from the message notification and Android Auto read-aloud; Settings > Messages > Group messages or + on Messages. Not useful on LoRa SF12: Send files by radio (up to 1.44 MB), packet terminal/calls.
- Dec 12 17:29 — APRS Connect Radio screen (Charlie's screenshot): Beaconing OFF (master switch, "starts every enabled beacon below"); Run in the background ON; Beacon now SEND (sends Station beacon immediately). Channels: APRS-IS CONNECTED, noam.aprs2.net:14580, 219 received, 0 sent, buttons RECONNECT and BEACON. Beacons: Station beacon K2GIA-6, position, smart rate, GPS, its own toggle ON (only held back by the master switch). Emergency distress beacon Off. RECONNECT ALL at top.
- Dec 12 17:30 — APRS Connect "Bluetooth LE TNC" add-channel page (screenshot): Off / No device chosen; Name (default "Bluetooth LE TNC"); BLUETOOTH DEVICE "No device chosen yet." CHOOSE; Protocol Automatic / KISS / Plain text (Automatic selected); Send TNC parameters ON ("Transmit delay and timing are sent when the link connects"); Transmit delay 200/300/500/700/1000 ms (300 selected); KISS port 0; Path on this channel: Same as the station (selected) / None / Its own path. Checked CA2RXU tracker source (main, ble_utils.cpp + kiss_utils.cpp): only KISS Data frames (cmd 0) are sent to LoRa, TNC parameter frames are ignored, so Send TNC parameters is harmless; the on-air source call is decoded from the app's AX.25 frame (srcAddr), confirming the app sets the callsign.
- Dec 12 17:37 — DECISION (Charlie): LoRa path stays WIDE1-1,WIDE2-1. APRS Connect channel "APRS Lora K2GIA-9" (device LoRaTracker9, F0:24:F9:92:B8:4A, Protocol Automatic, Send TNC parameters on, 300 ms, KISS port 0) uses "Same as the station" = WIDE1-1,WIDE2-1. In KISS the app's path is the one transmitted (the tracker's own path field only applies to its own beacons). Do not push WIDE1-1-only again.
- Dec 12 17:45 — APRS Connect Settings > Radio > Station identity (screenshot; found via Settings search "other callsigns"; the app menu is the ^ chevron above the bottom bar). Enabled ON ("Transmits whenever beaconing is on"); Callsign K2GIA-6; symbol House (QTH), overlay None (symbol cannot carry one); Beacon comment "via https://aprsconnect.com"; Other callsigns: none yet, "Add a callsign"; Position GPS selected (other chip FIXED LOCATION); Location privacy EXACT selected (other chips 600 FT, 1 MI, 12 MI, 70 MI). Master Beaconing is OFF, so nothing is sent from this identity until it is turned on.
- Dec 12 17:46 — APRS Connect Other callsign added: K2GIA-9, Acknowledge messages OFF, Merge conversations OFF (no save button on the page; button REMOVE THIS CALLSIGN).
- Dec 12 17:46-18:00 — APRS Connect Settings > Messages (Charlie's screenshots): Notifications ON, Missed messages ON, Group a station's SSIDs ON, Show messages in parts as one ON, Groups ALL/CQ/QST off, Message number = Reply-ack ({A7}; others Numbered, No number), Long messages Off (Automatic, Always), Retry interval 30 s (10/60), Attempts 6 (3/10; last attempt ~8 min after first), Where messages go = All channels by default (RF first, APRS-IS first, RF only, APRS-IS only; GLOBAL, not per channel), Send via = EVERYWHERE (APRS-IS, APRS LORA K2GIA-9), Retry when heard = Ask each time (Always, Never). Charlie set Where messages go to RF only at ~17:54 for the test: MUST be set back to All channels afterward.
- Dec 12 17:56-17:59 — RF-only test: sent "test diplexer" to K2GIA-6 from APRS Connect via K2GIA-9. cnjmesh3 DB: K2GIA-10 logged 4 transmissions (17:56:16, 17:56:50, 17:58:06, 17:59:46; app retries), sender K2GIA-6, info K2GIA-6:test diplexer.{00}, RSSI -55/-56 dBm, SNR 9.5-10.25. Each packet appears twice (second row has no RSSI/SNR). Earlier accidental beacon 17:39:53 also logged (RSSI -56, SNR 11.5). RESULT: the chain K2GIA-9 -> LoRa -> K2GIA-10 -> dashboard works. CAVEAT: -55 dBm means -9 and -10 are on the same desk (near-field), so this does NOT prove receive through the roof antenna/CF-416A diplexer. A real diplexer receive test needs a distant source (e.g. -9 carried away from the house) or a remote station's hit.
- Dec 12 18:04 — CORRECTION (Charlie): K2GIA-9 is a mobile-whip tracker sitting in the garage, never on the roof antenna. K2GIA-10 (iGate/digi) is the one on the roof GP-3 through the CF-416A. The "same desk" wording in the 17:02 antenna-compare entry and the "desk-adjacent, diplexer receive not proven" conclusion in the 17:56-17:59 test entry were wrong (unverified assumption). Revised reading: K2GIA-10 heard K2GIA-9's garage whip at -55 dBm, SNR ~10 (4 transmissions), which fits a real over-the-air path into the roof antenna and argues K2GIA-10 is on the UHF port, though the pigtail-to-port assignment is still not physically confirmed. K2GIA-9 is a usable steady source for the whip-vs-roof comparison: antenna_compare.py currently filters -9 and -10 out, so it should be changed to include -9 as a source. Follow-up: compare K2GIA-9 RSSI/SNR heard by -10 on the whip (Dec 6-10 17:00) vs roof/diplexer (Dec 11 on).
- Dec 12 18:06 — Charlie confirmed K2GIA-10 is on the 350-540 MHz (UHF) port of the CF-416A. With the 17:56-17:59 RF-only test (garage whip K2GIA-9 heard by -10 at -55 dBm, SNR ~10, 4 transmissions), DIPLEXER RECEIVE TEST PASSED: -10 receives 433.775 through the CF-416A UHF port and roof GP-3. Pigtail/port question closed. Still to do: set APRS Connect Where messages go back to All channels; whip-vs-roof RSSI comparison using K2GIA-9 as the source.
- Dec 12 18:20 — Wrote `APRS-CONNECT.md` (all APRS Connect screens, options, our current values, test procedure, open questions) and pointed HANDOFF.md at it. TD-H9 facts pulled from the repo: K2GIA-7 is the first TD-H9, BLE name TD-H9-7867(BLE), BLE service AF00 (AF01 TX, AF02 RX); the repo does not record its colour. APRS Connect docs (ble-tnc, fetched Dec 12) list the TD-H9 as supported: no pairing, close the maker's app first, radio menu APRS > APRS Switch on with callsign+SSID, Advanced Set > APRS RX CH = CH-A/CH-B (off from the factory), transmit delay is NOT sent to the TD-H9. **Only one BLE link is live; choosing a device stands down any other BLE channel**, so the LoRa -9 channel and a TD-H9 channel can't both be connected on one phone. Map: the "who's on the air" map only shows stations that reach APRS-IS over RF with a position and are not infrastructure symbols (relay/aprs_discord_relay.py onair_classify), so K2GIA-7 appears only if it beacons with a position on 2 m and an iGate (K2GIA-1 or any other) hears it. K2GIA-7 was last seen Oct 28 and was not on aprs.fi from Nov 4 (docs/aprs-2m-start-here.md); no resolution recorded.
- Dec 12 18:20 — APRS Connect second radio channel added for the TD-H9: name "APRS 2m K2GIA-7 (green TD-H9)", device TD-H9-7867(BLE) A8:BE:13:BC:17:B0, On, Protocol Automatic. Charlie says the first TD-H9 is the green one. Transmit delay card says it is not sent to a TD-H9 (set it in the radio's APRS menu). Still to see: path, KISS port, whether it connects, whether the LoRa -9 channel drops, Other callsign K2GIA-7, the K2GIA-1 message test. Details in APRS-CONNECT.md section 9.
- Dec 12 18:21 — APRS Connect Radio tab: TD-H9 channel "APRS 2m K2GIA-7 (green TD-H9)" CONNECTED (1 received, last heard 49 s ago); LoRa channel "APRS Lora K2GIA-9" toggled OFF by Charlie himself (correction: the app did not necessarily stand it down; docs say only one BLE link is live); APRS-IS connected, 2118 received. Master Beaconing still OFF. Next: Other callsign K2GIA-7, message to K2GIA-1 for an ACK test. Details in APRS-CONNECT.md section 9.
- Dec 12 18:29 — DECISION (Charlie): APRS Connect Station identity callsign changed from K2GIA-6 to K2GIA-7 so messages through the TD-H9 go out as -7 (the app's callsign applies to every channel). Consequences: LoRa via -9 would also go out as -7 when that channel is switched back on; K2GIA-6 should be added as an Other callsign (Acknowledge ON) so messages to -6 still arrive; the SSID map in HANDOFF (-6 = APRS Connect phone) is now stale until Charlie says which he keeps. Earlier at 18:23 a message to K2GIA-1 with All channels went out as K2GIA-6 and showed in #2m-aprs-internet-relay "Via: APRS-IS"; the TD-H9 channel then showed 1 sent, 4 received. Pending: RF-only test as K2GIA-7 and the Discord check.
- Dec 12 18:33 — Repo updated for the green TD-H9 (K2GIA-7) and APRS Connect: APRS-CONNECT.md now has the conversation screen layout, the docs' "Message as" / "Sending as" steps, a TD-H9 status block, new open questions and a numbered next-steps list (section 13); HANDOFF item 5 and the SSID map updated. Charlie's view on identity: wants to know which radio sent which message, one app callsign for every radio is confusing; a per-channel-callsign feature request to AxelStack was offered, not sent. 18:23 test message reached Graywolf over APRS-IS (internet relay channel), RF delivery on 2 m still unproven. The 2 m chat owns docs/td-h9-*.md and docs/aprs-2m-start-here.md; they were not edited from here and don't yet know the TD-H9 is on APRS Connect.
- Dec 12 18:36 — Graywolf web UI (cnjmesh1) Messages tab, Charlie's screenshot: Direct messages list shows K2GIA-7 "Testing again" (2 min old, 1 unread) and K2GIA-6 "Testing APRS Connect on 2 meter" (12 min old, 2 unread), plus QRX "All msgs cleared." and NJAPRS tactical (last K2GIA-1: Giants at Seattle...). So the APRS Connect identity change to K2GIA-7 took effect: the next message reached K2GIA-1 as K2GIA-7. The 2 unread on the K2GIA-6 thread may be two copies (RF and APRS-IS) or a retry; not yet checked. Charlie's Where messages go setting when "Testing again" was sent: not confirmed. To check: open each thread in Graywolf and read the per-message RF/internet tag.
- Dec 12 18:43 — APRS Connect "Message templates" page recorded in APRS-CONNECT.md section 8b (groups NETS, EMERGENCY, Charlie's own empty NJAPRS group; Add a template, Add a group, Restore defaults). Idea: put the NJAPRS rollout lines in as templates in the NJAPRS group (e.g. "NJ APRS group chat: add NJAPRS as a msg group and say hi!") so they send in one tap; not done.
- Dec 12 18:47 — NJAPRS added as a group in APRS Connect (Settings > Messages > Groups > Add a group): shows "On · every channel". Recorded in APRS-CONNECT.md section 8a. To check: the group's own page (narrow to radio only?), where the room appears in Messages, and a test message to NJAPRS reaching #njaprs-group-chat. Note the app's identity is now K2GIA-7, so a group message goes out from -7.
- Dec 12 18:49-18:50 — NJAPRS test from APRS Connect (Station identity K2GIA-7, TD-H9 channel connected, Where messages go presumably All channels [not confirmed]): "Testing Tidradio TD-H9 to NJAPRS group" posted in #njaprs-group-chat at 6:49 PM as "NJAPRS · K2GIA-7". That channel is fed from APRS-IS (onair service, g/NJAPRS filter), so it proves the group + identity path over the internet. 2 m RF delivery still unproven: look at the NJAPRS tactical thread in Graywolf Messages for an RF-tagged copy. APRS Connect sends group messages on every channel (room text: "Goes once to everyone listening for NJAPRS, on every channel. Nobody acknowledges a group message.").
- Dec 12 19:34 — APRS Connect Services tab recorded in APRS-CONNECT.md (section 7b) plus the full bottom tab bar (Messages, Map, Stations, Services, Packets, Radio). Services includes a QRX Missed Messages card with a badge of 2 (unopened). Not opened yet: QRX, Groups & Nets, Map, Stations, Packets.
- Dec 12 19:35 — APRS Connect QRX page recorded (APRS-CONNECT.md section 7b): two "QRX: msg to K2GIA stored. Will deliver on beacon." replies from about 6:35 and 6:39 PM, so two of Charlie's messages are now sitting in his QRX inbox (K2GIA registered Dec 5). CORRECTION 19:38: earlier text here and in APRS-CONNECT.md said they were sent to the bare callsign K2GIA; that was an inference from QRX's wording and was wrong. Nothing was sent to the bare callsign. Likely they are "Testing again" to K2GIA-1 (about 6:34 PM) and the unacked "test diplexer" to K2GIA-6; QRX holds per base callsign and names it. They will produce a "N waiting" notice on his next non-digi position beacon. Cleanup: COMMANDS > CLR in the app (shows the packet first), optionally I or RLY ALL first. Not done yet.
- Dec 12 20:06 — QRX screen (Charlie's screenshot): both "Mail you sent, caught by QRX" rows are labelled plain `K2GIA` and read "QRX: msg to K2GIA stored. Will deliver on beacon." (1h and 2h ago). The reply text comes from QRX itself, so QRX drops the SSID and names the base callsign; this matches Charlie's reading that it is app/service behavior, not a bare-callsign send. Whether the app also normalizes the label is unknown. The card says "Registered K2GIA. Msgs will be held." and "QRX has not said what is waiting"; Pull automatically is off. Next: tap CHECK THE MAILBOX to see the count; the two held messages are his own tests to -1 and -6.
- Dec 12 20:22 — Charlie disconnecting the TD-H9 from APRS Connect for the night. Radio checks (Menu 7.38 GNSS satellite count, 7.39 Site Type, APRS menu 3 Timed Beacon/PTT Linkage/Timing, menu 5 APRS RX CH and TX CH, squelch 1, APRS Switch) moved to Dec 13. Research pass 2 is in APRS-CONNECT.md section 15.
- Dec 12 20:23 — Radio tab screenshot: both radio channels toggled Off (LoRa K2GIA-9 and 2m K2GIA-7 green TD-H9); APRS-IS CONNECTED (6919 received, 5 sent); Beaconing master Off; Station beacon K2GIA-7 toggle On (held back); Emergency distress beacon Off. App is APRS-IS only for the night; anything sent from it still goes out as K2GIA-7 over the internet. Charlie likes the per-channel toggles for switching radios.
- Dec 12 20:24 — Charlie: the second TD-H9 is **orange** and has **H9 Toolbox firmware** installed [S]. Version, whether the optional KISS TNC is unlocked, and its SSID are not recorded. (docs/aprs-2m-start-here.md, owned by the 2 m chat, still says 'arriving Dec 1, no SSID'.) Per Dec 6 note, Toolbox BLE KISS uses the Mobilinkd UUIDs; APRS Connect lists Mobilinkd TNC4 in LE mode as a BLE TNC, so the orange radio might connect as an APRS Connect channel. Untested. In APRS Connect it would transmit under the app's Station identity (now K2GIA-7), not its own SSID.
- Dec 12 20:26 — Orange TD-H9 install record, recovered from the 'Part 3 CNJMesh Work' chat (Dec 5; not previously in the repo): **H9 Toolbox Firmware v0.1.10-rc.12** installed and verified Dec 5 (231 sectors, about 2 min), via dev.h9toolbox.com/firmware updater from the side USB-C port. Recovery backup `TD-H9-Unrecognised-HID-recovery-2026-12-05.h9hid` (925 KB) copied to Documents\td-h9 backups (OneDrive). Quick Change was included, so the Toolbox opens by **holding Back** on the channel screen (README), not Menu. The optional APRS/KISS modem update was **skipped**. Not recorded: final feature set chosen (33 cm controls were offered), App Manager apps, callsign/SSID, APRS settings. Charlie: nothing done past the install; finish its config Dec 13 alongside the green radio checks.
- Dec 12 22:01 — Map check DONE (backlog item): aprs.cnjmesh.me with 'iGates & digis' ticked (282 listed) shows **K2GIA-10** next to K2GIA-1 in South Brunswick; popup 'K2GIA-10 · LoRa digi · last heard 11 min ago · aprs.fi'. Header: 68 stations today, 64 on 2 m, 4 LoRa. K2GIA-7 not visible on the map (still open).
- Dec 13 09:28 — K2GIA thread screenshot (APRS Connect): header 'K2GIA', last heard 15h ago, 0.4 mi NE, RF pill grey (radio channels off), IS pill green. Bubbles: 17:56 'test diplexer.' to K2GIA-6 as K2GIA-6, Not delivered + RETRY (plus the received copy 'test diplexer.' 17:56); 18:23 'Testing APRS Connect on 2 meter' to K2GIA-1 as K2GIA-6, Delivered (radio + globe icons); 18:33 'Testing again' to K2GIA-1 as K2GIA-7, Delivered (radio + globe icons). Composer: 'Sending to K2GIA-6. Change'. Label format is 'to <recipient> · as <sender>'. K2GIA-1 appears only as the recipient of Charlie's own test messages.
- Dec 13 09:41 — Orange TD-H9 (H9 Toolbox): stock menu item is labelled **'Black light time'** on this radio (AA4TE calls it Menu 12 Backlight Timer). Charlie set it to **Continuous** for setup; reset to a timeout afterwards to save battery [S].
- Dec 13 09:43 — Decision (Charlie): orange TD-H9 is **not** another APRS radio. Green K2GIA-7 stays the dedicated 2 m APRS tracker. Orange gets no SSID for now; APRS beaconing on it stays off. Its use (voice, satellite, packet beta) not decided.
- Dec 13 09:44 — Orange TD-H9: **holding Back opens the QUICK CHANGE grid**, not the Toolbox (corrects the Dec 12 20:26 line). Grid fields [V photo]: 1 POWER HIGH, 2 SQUELCH 4, 3 TONE OFF, 4 RESUME CARR, 5 TX FREQ SIMP, 6 VOX OFF, 7 DUAL --, 8 WIDTH 25K, 9 BRIGHT 5. Bottom bar: 0 SETTINGS · MENU · BACK. Where the Toolbox app menu opens from is still to confirm (Menu on the channel screen, or MENU from this grid).
- Dec 13 09:45 — Orange TD-H9 home screen at power-on [V photo]: top bar 'POWER' (red) with a 0-3-5-7-10 scale; H, W, FM; 83%%; main VFO **144.39000**; icons: refresh arrows, S, note; lower box CH-002 144.39000 with a green arrow, right box 'OFF'. (Dec 5 photo showed CH-002 at 426.325 FM.) Meaning of the 'OFF' box and the top 'POWER' bar not confirmed.
- Dec 13 09:46 — Orange TD-H9: **Menu on the channel screen opens 'H9 TOOLBOX'** (page 01/0?) [V photo]: RADIO SETTINGS >, CHANNEL SETTINGS >, APRS >, RADIO TOOLS >, APPS >, DIAGNOSTICS >. Bottom bar: MENU OPEN · BACK RADIO.
- Dec 13 09:47 — Orange TD-H9 Toolbox > APRS (01/05) [V photo]: STATIONS & STATUS >, MESSAGES >, APRS SETTINGS >, APRS BEACON >, APRS RELAY & ROUTING >. Bottom bar: MENU OPEN · BACK UP.
- Dec 13 09:47 — Orange TD-H9 Toolbox > APRS > APRS BEACON (01/11, items 1-6 seen) [V photo]: BEACON TYPE **OFF** (help line 'Timed, PTT or Smart'), MIC-E START OFF, MIC-E TYPE OFF DUTY, REPORT VOLTAGE OFF, REPORT SATELLITES OFF, REPORT MILEAGE OFF. Items 7-11 not seen. Bottom bar: MENU PICK · BACK UP. Beaconing confirmed off, as wanted for a non-APRS radio.
- Dec 13 11:22 — Graywolf NJAPRS group screen [V]: the Dec 12 18:49 post 'Testing Tidradio TD-H9 to NJAPRS group' from **K2GIA-7** appears twice: one copy tagged **IS**, one tagged **RF**. So K2GIA-1 heard the TD-H9's 2 m transmission over the air (the RF leg from -7 to -1 works for a group post). Charlie's own posts from Graywolf (Dec 9/10, and today 11:18 'Two dipoles got married....', 11:20 'The ceremony was terrible, but the reception was awesome.') show the yellow transmit-tower icon. 'KGI' is Graywolf's avatar initials for K2GIA-7.
- Dec 13 13:01 — Charlie sent Jon N7UV (Arizona LoRa APRS network) a Discord DM inviting him to the NJ APRS Discord (same invite link as the APRS invite run), asking for Arizona lessons learned as the NJ LoRa community grows. Reply not yet received.

## Dec 17, 19:05: T-Deck Plus (K2GIA-8) with APRS Connect, checked in F4MLV source (v2.12.1)

- Charlie dislikes the T-Deck keyboard and wants to message from APRS Connect. Role: tracker (Dec 17).
- F4MLV has a BLE TNC: KISS by default on the T-Deck (the same BLE-KISS service as CA2RXU, which APRS Connect already uses with K2GIA-9), TNC2 plain text over Nordic UART as the option. Bluetooth is **off by default**; default BLE name `LoRaTracker` (rename, e.g. `LoRaTracker8`, so it isn't confused with -9's `LoRaTracker9`). Setting lives in web config (`bluetooth.active`, `deviceName`, `useKISS`).
- Source check: with BLE connected the main loop still runs GPS and beaconing, and every received LoRa packet is forwarded to the phone. So the T-Deck keeps beaconing as K2GIA-8 while the app handles messages. Not tested on air yet.
- Caveats from APRS-CONNECT.md: the app builds the frame, so messages go out under the app's Station identity (currently K2GIA-7, earlier -6), not -8; only one BLE link is live (T-Deck replaces -9 or the TD-H9); keep the app's Beaconing OFF so the phone doesn't send a second position.
- F4MLV wiki: Wi-Fi and BLE off by default to save memory; avoid running Wi-Fi and BLE together.

## Dec 17, 19:10: T-Deck firmware confirmed F4MLV; fill-in digipeater checked

- Charlie (19:08): going with F4MLV (not Platy) for the T-Deck Plus.
- From another chat: F4MLV has a digipeater fill-in mode. Verified in the F4MLV README and source (v2.12.1): `digipeatAlias` setting (default `WIDE1-1`, separate from the beacon path, selector in the Repeater screen) relays only packets no digi has repeated yet, uses up `WIDE1-1` and leaves `WIDE2-1`; self-echo guard (won't repeat its own beacon sent back) and won't repeat when the alias is already used (`ALIAS*`).
- Source: the on/off flag `digipeaterActive` starts **false at every boot** and is toggled from the menu/Repeater screen; it is not saved in config (no save found), so it falls back to off after any reboot. [read from source, not tested on the device]
- Plan (other chat's suggestion, Charlie not yet decided): leave fill-in off by default, turn it on only where K2GIA-10 doesn't reach. Dec 2 "no digi on the handheld" decision rested on a weak forum source; this narrows it to fill-in only, by choice. Risk: both K2GIA-10 and the T-Deck repeating the same packet (untested).

## Dec 17, 19:15: F4MLV defaults that matter for K2GIA-8 (read from source, v2.12.1)

- Beacon **path defaults to `WIDE1-1` only** (`other.path`). Must be changed to `WIDE1-1,WIDE2-1` in web config.
- 4 beacon profiles, callsigns NOCALL-7..-10, SmartBeacon on; profile 1 = runner symbol `[` and SLOW settings, profile 2 = `<` MEDIUM, profiles 3-4 = `>` (car) FAST. Set profile 1 to K2GIA-8, car symbol, FAST/car.
- LoRa profile "EU/WORLD" = 433.775 MHz, SF12, CR 4/5, BW 125 kHz, 20 dBm (matches our nodes). `repeaterMode` false, digipeater off at boot.
- Wi-Fi setting enabled by default but no network saved; APRS-IS off (server euro.aprs2.net if ever used; ours is rotate.aprs2.net). Bluetooth off, name LoRaTracker, KISS.
- Setup AP: `LoRa-Tracker-AP`, published default password, 192.168.4.1.

## Dec 18, 16:40: T-Deck (K2GIA-8) as the test tracker for the LoRaAPRSWarDriver app (separate private repo)

- Wardriver chat's instructions (Charlie relayed): on the T-Deck turn Bluetooth on (Setup > Bluetooth; BLE only on this board), Wi-Fi off, APRS-IS off, KISS or TNC2 both fine. On the Android phone do NOT pair in Android Bluetooth settings: open Chrome, loraaprs.io/wardriver, enter K2GIA-8, Connect, pick the device from Chrome's own picker (name `LoRaTracker`). Close any other app (APRS Connect) connected to the tracker first: one BLE link at a time.
- Checked in F4MLV v2.12.1 source: BLE name default `LoRaTracker`, KISS uses service `00000001-ba2a-46c9-ae49-01b0961f68bb` (TX char ...0003, RX ...0002), TNC2 uses Nordic UART `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`. Enabling Wi-Fi from the settings screen stops BLE ("coexistence"), so Wi-Fi stays off.
- The on-screen Bluetooth switch sets the running state; the persistent saved value is `bluetooth.active` in the web config (the touch switch handler shows no config save). Set it in the web config so it survives reboots. [read from source, untested on device]
- Changed plan: keep BLE name `LoRaTracker` (not `LoRaTracker8`) for the wardriver test, since the app's instructions say to pick that name. Rename later only if it clashes with K2GIA-9 in APRS Connect.
