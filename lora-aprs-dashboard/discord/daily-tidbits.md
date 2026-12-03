# LoRa APRS daily tidbits for the NJ APRS Discord

Short, checked facts Charlie can post one per day. Each says where it was checked. Add new ones at the bottom; move a line to "Posted" with the date when it goes out. No webhooks or personal details belong in this file (public repo).

## Pace
Baby steps (Charlie, Dec 3): not every day, and nothing that floods the channel. Charlie decides what and when to post; offer a tidbit only when he asks or something worth sharing comes up. The queue below is a pantry, not a schedule.

## Queue

1. **The standard setup.** US LoRa APRS runs on 433.775 MHz, usually SF12, 125 kHz, coding rate 4/5. One packet takes roughly 3 seconds on the air, so the channel fills up fast; that's why polite, sparse beaconing matters. (Checked: K2GIA-10's settings and the Platy and CA2RXU defaults, Dec 2.)
2. **Listen before you talk.** CA2RXU's iGate firmware added CAD (channel activity detection) in V4.0.0, Aug 2026: the node checks whether someone else is already transmitting before it sends. Update without losing settings using the web flasher's "Update Firmware without losing configuration" option. (Checked: 9M2PJU write-up; K2GIA-10 upgrade, Dec 2.)
3. **Who does your iGate hear?** On aprs.fi, open `aprs.fi/info/<your iGate callsign>` and look for "Stations heard directly ... on radio path". It is the quickest way to see who is near you. (Checked: aprs.fi iGate pages.)
4. **Reading an APRS path.** `qAR,<call>` means the packet came in over radio and that iGate put it on the internet. `qAC` with `TCPIP*` means the station itself sent it to the internet. (Checked: K2GIA-9 and K2GIA-10 packets on aprs.fi, Dec 2.)
5. **Free forecasts.** Send an APRS message to WXBOT with your zip code (or "tomorrow") and it replies with the National Weather Service forecast. (Checked: WXBOT bulletins on aprs.fi. Not yet tested over LoRa from NJ.)
6. **A chat room on APRS.** Message ANSRVR with `CQ <groupname> <text>`. If the group does not exist, it is created and you own it; anyone who joins gets the messages. (Checked: published ANSRVR command lists.) NJ idea: NJLORA.
7. **Your phone as the keyboard.** CA2RXU's tracker firmware can act as a Bluetooth TNC, so APRSdroid (Android) or the aprs.fi app (iPhone) can send and receive through the LoRa radio. (Checked: flasher.lora-aprs.pl, Dec 3. No pairing steps found yet.)
8. **iGates listen first.** CA2RXU's iGate receives first and only transmits when the frequency is quiet. (Checked: iGate README.)

## Ideas for live posts (once the baseline exists)
- "This week on K2GIA-10": stations heard, packets, best signal (from the dashboard).
- "New NJ station heard" the first time a new callsign shows up.
- Daily NJ forecasts (WXBOT relay, planned).

## Posted
- Dec 3: the SQ2CPA flasher page (flasher.lora-aprs.pl/en/article/lora-aprs-ca2rxu), shared by Charlie himself.
