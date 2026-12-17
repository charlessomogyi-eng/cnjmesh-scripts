# T-Deck Plus (433 MHz) setup: handoff for a new chat

Written Dec 17 2026 for a fresh chat whose only job is to get Charlie's LILYGO T-Deck Plus (433 MHz) running as a LoRa APRS tracker and messenger. Everything below comes from this repo's notes. Items marked [?] are unconfirmed.

## 1. Who and how to work

Charlie (K2GIA), Kendall Park NJ, General class. Call him Charlie, rarely. He runs the "APRS - NEW JERSEY" Discord and wants New Jersey busy with LoRa APRS.

- Check, don't guess. Search the web and read the repo first. Say "unconfirmed" instead of guessing.
- Short replies. Don't add things he didn't ask for. No checkbox or multiple-choice questions.
- Give the full step-by-step instructions before starting any flash or setup.
- He runs every command himself. One command per fenced block, name the node, say whether it finishes or needs Ctrl+C. If he didn't paste a command's output, assume it was not run.
- Photos of any device screen or app config: write every field into the repo notes so he never resends them. Look in the chat's upload folder before asking again.
- Repo is public: no webhooks, real passwords, private keys, exact home coordinates, neighbors' equipment. Keep firearms material out.
- You own only `lora-aprs-dashboard/`. `git pull` before every push, and push your own changes.
- LoRa path stays `WIDE1-1,WIDE2-1`. Messages he sends over APRS stay within 67 characters.

## 2. Read the repo in this order

Repo: `charlessomogyi-eng/cnjmesh-scripts`, folder `lora-aprs-dashboard/`. If the chat has no copy, clone it with the GitHub tools.

1. `HANDOFF.md`: section 3 (setup facts), then items 6c, 6d and the rules in section 2.
2. `LORA-APRS-START-GUIDE.md`: Part 1.4 radio settings, "Option C. T-Deck Plus as a standalone mobile station", and the U.FL antenna note (grep "T-Deck").
3. `NOTES.md`: search for "T-Deck". The key entries are Dec 2 (role decision), Dec 5 (lora-aprs-pager) and Dec 6 (four-firmware comparison). Don't read the whole file. Newest entries are at the bottom.
4. `K2GIA-9-CONFIG.md`: every field of the working T3 tracker, as a model for what to record.

## 3. APRS in short

APRS (Automatic Packet Reporting System) is ham radio's position and short-message network. In North America 2 m APRS is on 144.390 MHz. A station beacons its position. A **digipeater** repeats packets to extend range. An **iGate** passes what it hears onto the internet (APRS-IS), which feeds sites such as aprs.fi. A path such as `WIDE1-1,WIDE2-1` tells digipeaters how many hops to repeat. A digipeater that repeats a packet replaces `WIDE1-1` with its own callsign and marks it with `*`.

## 4. LoRa APRS in short

The same APRS data over LoRa radio, on **433.775 MHz** (inside the ham-only 70 cm band). Settings used by every node in this repo: 433.775 MHz, **SF12, CR 4/5, BW 125 kHz**, path `WIDE1-1,WIDE2-1`. The common firmware is CA2RXU's (richonguzman). 433 MHz boards are required. 915/868 MHz boards can't be converted.

Our nodes:
- K2GIA-10: LoRa iGate and digipeater on the roof (LILYGO T3 V1.6.1, CA2RXU iGate V4.0.4). It should hear the T-Deck at home and gate it to APRS-IS.
- K2GIA-9: LILYGO T3 tracker, CA2RXU Tracker V4.0.2, Bluetooth LE with KISS. No GPS.
- K2GIA-1: Graywolf 2 m iGate and digipeater.
- SSID `-8` is reserved for the T-Deck Plus, **a recommendation Charlie has not confirmed [?]**. `-7`, `-9`, `-10` and others are taken (list in HANDOFF.md section 3).
- NJ map: https://aprs.cnjmesh.me (LoRa stations show as orange dots; the iGates & digis layer is unticked by default).

## 5. The T-Deck Plus

- Full hardware reference: `T-DECK-PLUS-HARDWARE.md` (Dec 17). Charlie's unit is the 433 MHz **SMA external-antenna** version with the stock 433 whip (no pigtail needed); he has a 32 GB microSD for it.

- Keyboard, screen, built-in GPS, 2000 mAh battery. SX1262 radio.
- Antenna jack is **U.FL**. For a real antenna you need a U.FL to SMA pigtail, and the case has a knock-out for an external connector. Check connector genders.
- The GPS module may be u-blox or L76K [?]. Which one Charlie got is not recorded.
- The keyboard has **no "=" key** [not verified by us]. CA2RXU remote commands such as `?TX=ON` need it, so do those from a phone client.
- Role decision (Dec 2): **tracker and messenger only. No digipeater and no iGate** on the handheld.
- What Charlie received exactly (variant, warehouse, antenna included) is not recorded [?]. Ask for a photo of the box label or the product page he ordered from.

## 6. Firmware candidates (all read from their repos, none flashed by us yet)

| Firmware | What it is | Links |
|---|---|---|
| **F4MLV "LVGL UI Edition"** | Fork of the CA2RXU tracker with a touchscreen UI, OSM maps from SD, threaded messages, APRS-IS over Wi-Fi, BLE TNC. Variant `ttgo_t_deck_plus_433`. N7UV uses it. Dec 6 recommendation: **try first**. | https://github.com/moricef/LoRa_APRS_Tracker and https://moricef.github.io/LoRa_APRS_Tracker |
| **Platy APRS** | Written from scratch by oumike. Maps, APRS-IS client, iGate and digi modes, BLE KISS, SmartBeaconing, messaging with acks, web UI, signed OTA, SD backups. v0.1.x. README says the T-Deck Plus build is "newer and less tested". Defaults follow 433.775 / SF12 / BW125 / CR 4/5, so it should interoperate with CA2RXU iGates [untested by us]. CAD support not stated. Reportedly works with the Launcher multi-boot from SD [not verified]. **Do not enable its digipeater or iGate on the handheld.** Recommended second. | https://github.com/oumike/platy-aprs and flasher https://platy.sumat.org |
| **CA2RXU tracker (plain)** | Mature, text screens, no map, no APRS-IS. T-Deck Plus support since 2024.10.11. Fallback. HANDOFF 6c says to read its wiki entry for the T-Deck Plus first. | https://github.com/richonguzman/LoRa_APRS_Tracker and https://richonguzman.github.io/lora-tracker-web-flasher/installer.html (board "T-Deck Plus") |
| **lora-aprs-pager** | By radiohound, MIT. Heading-up map, read-aloud. T-Deck build was one day old on Dec 5. To watch. | https://github.com/radiohound/lora-aprs-pager |

HANDOFF 6c names CA2RXU and Platy as the two to try. The Dec 6 comparison in NOTES.md added F4MLV and ranked it first. Re-check each project's current release before flashing, because all of them change often.

## 7. Plan

1. Give Charlie the full flashing steps first, from the chosen firmware's own docs. Confirm the USB port and any download-mode step.
2. Flash, then record **every setting** in NOTES.md (and a `K2GIA-8-CONFIG.md` modeled on `K2GIA-9-CONFIG.md`).
3. Radio settings as in section 4. GPS on, SmartBeacon "car" profile for driving. Beacon comment short.
4. First test outside or by a window for a GPS fix. Then check K2GIA-10 hears it, and look for the orange dot on aprs.cnjmesh.me and the station on aprs.fi.
5. Optional later: send a test message from the T-Deck to K2GIA-6 or K2GIA-1 and watch the Discord relay channels. Don't test-post through a webhook until the channel is known.
6. Update HANDOFF.md item 6c with the result when done.
