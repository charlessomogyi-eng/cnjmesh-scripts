# LoRa APRS chat summary, Sat Dec 12, 2026 (APRS Connect chat)

Written at Charlie's request so a new chat can pick up. Read HANDOFF.md section 0b and APRS-CONNECT.md (sections 9, 13, 14) alongside this. Nothing secret is in this file (public repo).

## Rules from Charlie for this work
- Own only `lora-aprs-dashboard/`. Edits to other folders are fine when he asks ("it doesn't matter which chat updates it").
- Push repo changes yourself (git pull before push). Commit footer: `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` and the session line.
- Short replies. Check the repo before stating facts. Do not add things he did not ask for. Do not state a guess as fact (it happened twice this chat).
- LoRa path stays WIDE1-1,WIDE2-1 (rejected WIDE1-1-only advice twice).
- Keep webhooks, real passwords (except openly published community broker ones), private keys, exact home coordinates and neighbor equipment out of the public repo. Never repeat the APRS-IS passcode that already sits in older docs.
- Sonnet 5.5 model, no checkbox prompts, shell commands in their own code block with the node named and whether they finish or need Ctrl+C.

## Equipment and SSIDs
- cnjmesh1 (Pi 4B): Graywolf K2GIA-1 (2 m, 144.390, UV-5RM + Digirig, NA-771 whip), Discord bridges, MQTT broker, K2GIA-9 serial log. Powered USB hub holds K2GIA-9 and K2GIA-10.
- cnjmesh3 (Pi 3B+): dashboard (SQLite DB), aprs-discord-rf and aprs-discord-onair relays, timers.
- K2GIA-9: LilyGO T3 V1.6.1, CA2RXU Tracker V4.0.2 (BLE + KISS, name LoRaTracker9). In the garage on a mobile whip, NOT the roof. No GPS, no fixed-position field, so it has no dot on the NJ map (decision Dec 11: the T-Deck Plus will do position).
- K2GIA-10: LoRa iGate and digipeater (433.775 MHz, SF12, V4.0.4). On the roof Comet GP-3 through the Comet CF-416A diplexer, 350-540 MHz (UHF) port (Charlie confirmed).
- K2GIA-7: first (green) TidRadio TD-H9, BLE name TD-H9-7867(BLE). Second TD-H9 arrived Dec 1, SSID undecided.
- SSIDs: -1 Graywolf, -5 APRSdroid, -6 APRS Connect phone (since Dec 12 18:29 the app's Station identity is -7; which one the phone keeps is undecided), -7 TD-H9, -8 reserved T-Deck Plus, -9 T3 tracker, -10 LoRa iGate.

## Done this chat
1. Reconciled the pending list with a second (2 m) chat.
2. Installed the bridge update.
3. K3YLE capture: no NJ coverage, idea parked.
4. Rick KD2ETU's marine feed done.
5. Antenna compare script created (tools/antenna_compare.py). Not yet changed to use K2GIA-9 as the source (it currently filters -9 and -10 out as same-desk, which is wrong).
6. APRS Connect Pro (Android) set up over LoRa through K2GIA-9.
7. Diplexer receive test: K2GIA-10 logged four transmissions from the garage whip K2GIA-9 at -55 to -56 dBm, SNR about 10. Qualified result: an earlier reading was -37 dBm in a different setup, so the diplexer/roof loss is NOT measured.
8. Added the green TD-H9 to APRS Connect as a second BLE channel ("APRS 2m K2GIA-7 (green TD-H9)", Protocol Automatic, KISS port 0, path Same as the station). LoRa channel "APRS Lora K2GIA-9" switched off by Charlie. Only one BLE radio can be live at a time (local links run one of each kind).
9. Station identity changed to K2GIA-7 so messages go out as -7 (Graywolf shows the thread "K2GIA-7 Testing again").
10. NJAPRS group added in APRS Connect (Where: Group messages). A test post as K2GIA-7 appeared in #njaprs-group-chat at 6:49 PM.
11. Created `APRS-CONNECT.md`: every menu, option and radio field, our settings, test procedure, result log, unknowns, next steps (section 13) and research notes (section 14).
12. Updated HANDOFF.md, NOTES.md, K2GIA-9-CONFIG.md reference, and (at his request) docs/aprs-2m-start-here.md, docs/td-h9-app-field-reference.md, known-issues.md, session-log.md.
13. Research pass of the APRS Connect docs (features, beaconing, igate, digipeater, free-and-pro, aprs-services, other-callsigns, ble-tnc) and qrx.forkum.net.

## What APRS Connect does and does not do (from its docs)
- Free over APRS-IS. Pro ($3.99/month or $29.99/year) is needed for radio channels, other callsigns, per-channel path, IGate and digipeater. The 7-day trial converts to paid unless cancelled in Google Play. Charlie's trial ends about Dec 15. When Pro ends, channels and beacon profiles are kept but stop; APRS-IS, messaging and the map keep working.
- Layout: bottom tabs Messages, Map, Stations, Services, Packets, Radio. Settings via the ^ chevron then the gear. The ^ drawer (swipe up on the tab bar) also holds the IGate and Digipeater screens; their defaults are not documented.
- NO per-radio callsign. Identity is one callsign plus SSID for the whole app. "Message as" and "Sending as" exist only per conversation, and Other callsigns need Pro. Charlie's complaint (he wants to know which radio sent which message) is valid. A feature request to AxelStack was offered, not sent, not drafted.
- Beacons can be routed to chosen channels and can transmit as another SSID. Where routing is set is not documented (probably each beacon's editor).
- Settings > Messages options are global: Where messages go (All channels / RF first / APRS-IS first / RF only / APRS-IS only) and Send via.

## QRX (N0JLF, qrx.forkum.net)
- Registered for base callsign K2GIA on Dec 5. QRX holds mail per base callsign, so it names the base call without the SSID. Charlie's screenshot Dec 12 20:06 shows both stored entries as "QRX: msg to K2GIA stored. Will deliver on beacon." with no SSID.
- Two of Charlie's own test messages (to -1 and -6, unacked within QRX's 300 s wait) are held. The earlier claim that he sent to the bare callsign K2GIA was WRONG and is corrected.
- Next: tap CHECK THE MAILBOX, then CLEAR ALL (needs a second tap). Pull automatically is off.
- Limits differ between sources (app docs: 100 messages for 7 days; QRX site: 20 messages, 7 days, 67 characters). The service's own page is the authority.

## Mistakes I made and corrected (do not repeat)
- Said -9 and -10 were on the same desk. Wrong: -9 is a garage whip, -10 the roof GP-3.
- Said the app stood the LoRa channel down by itself. Charlie turned it off.
- Told him he sent to the bare callsign K2GIA. Unsupported inference.
- Said the diplexer test "passed" without qualification.
- Floated "TD-H9 has no GPS fix indoors" as likely. It is only a guess; nothing in the repo records the radio's fix state. Do not blame the GPS hardware without checking.
- Misread his "Is it because the gps in my TidRadios are cheap?" as being about QRX. Read each question against the message just before it.

## Proven versus unproven
Proven:
- -9 to -10 over the air through roof antenna and diplexer.
- An app message to K2GIA-1 arrives via APRS-IS (Discord #2m-aprs-internet-relay showed "Via: APRS-IS").
- Station identity -7 works.
- NJAPRS group posts reach #njaprs-group-chat.
Unproven:
- 2 m RF delivery from -7 to K2GIA-1.
- Whether Where messages go is back on All channels.
- Whether APRS Connect's IGate and Digipeater screens are off.
- Why K2GIA-7 is not on the NJ "who's on the air" map (not seen since Oct 28, missing from aprs.fi from Nov 4). Candidates: no GPS fix, Timed Beacon off, PTT Linkage on (silently kills timed beacons), APRS RX CH off, radio not on. The map only shows RF-gated packets with a position, within range of a NJ town centre.
- Why the app's DIGIPEATED stage did not light on the Dec 12 test message.

## Next steps (in order)
1. On the radio: check GPS status, Timed Beacon on, PTT Linkage off, APRS RX CH set to CH-A or CH-B, squelch 1. Watch Graywolf for a K2GIA-7 beacon. Then see whether K2GIA-7 appears on the map.
2. In APRS Connect: swipe up on the tab bar and confirm IGate and Digipeater are off; confirm Station identity still K2GIA-7; add K2GIA-6 as an Other callsign with Acknowledge ON.
3. RF-only test as K2GIA-7: send to K2GIA-1 and look for "From: K2GIA-7 · To: K2GIA-1" in #2m-aprs-rf-relay (not the internet relay); then set Where messages go back to All channels.
4. QRX: CHECK THE MAILBOX, then CLEAR ALL.
5. Decide the Pro trial (ends about Dec 15) and the per-channel-callsign feature request.
6. Fix tools/antenna_compare.py to include K2GIA-9 as the source and run a fair whip-versus-roof comparison (same spot for -9, -10 on whip, then roof).
7. If LoRa is wanted again: switch "APRS Lora K2GIA-9" on and the TD-H9 channel off (the identity callsign then goes out on LoRa too).

## Backlog carried over (details in HANDOFF.md section 1)
- Invite night 3 from K2GIA-1 (counts only in the repo; never invite KA2UGZ). Roof 2 m transmit check and whether relay posts arrive silent.
- Map: tick "iGates & digis" and search K2GIA-10.
- Graywolf checks: `g/NJAPRS` filter, KISS entry, `?HFR W 1000`. Confirm K2GIA-1 does not transmit a 100 Hz tone on 144.39.
- SP0LND-14's 309 packets on Dec 1 still unexamined.
- Jay's reply drafts (need his OK first). Graywolf 0.14.14. Flash Night Jan 21. T-Deck Plus. Solar iGate. GCARC talk date. NA7Q BLE pairing.
- Offered ideas, unanswered: NJAPRS rollout lines in the NJAPRS template folder; Discord ping for messages to any K2GIA SSID; APRS Connect Other callsign `K2GIA-*`; re-rank Tier 2 invites.

## Git
All work is committed and pushed to main of charlessomogyi-eng/cnjmesh-scripts.
