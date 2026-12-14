# APRS Connect: how Charlie has it set up and how to drive it

Written Dec 12 2026 so nobody has to send screenshots again. Read this file first, then say which screen you are on. Everything below was seen on Charlie's Android phone, app by AxelStack LLC (aprsconnect.com, closed source). Official docs: `https://aprsconnect.com/docs/` (pages used: `ble-tnc`, `messaging`, `beaconing`) and `https://aprsconnect.com/features`.

Tags: **[V]** seen on a screenshot or read from the docs or source at the time; **[S]** Charlie said it; **[?]** not confirmed.

Cost: free over APRS-IS. **Pro ($3.99/mo) is needed for radio channels.** Charlie owns Pro and can cancel; his trial or first month ran to about Dec 15 [S].

## 1. How the app is laid out

- Bottom tab bar, left to right (seen Dec 12 19:34): **Messages, Map, Stations, Services, Packets, Radio** [V]. Services shows a number badge when something is waiting (2 at 19:34). Only Messages, Radio and Services have been opened; Map, Stations and Packets not yet [?].
- **Settings**: tap the **^ chevron just above the bottom bar** to open the menu, then the **gear** [V]. Settings has a search box at the top: typing a word (for example "other callsigns") jumps to the right page [V].
- Do not confuse the **Messages tab** (your conversations) with **Settings > Messages** (the routing and retry options). This mix-up cost an hour on Dec 12.
- **Radio tab = live status and the channel list. Settings > Radio > Station identity = who you are on air.** Two different places.

## 2. Messages tab (home)

- Two status pills: **RF** (grey when no radio channel is connected) and **IS** (green when APRS-IS is connected) [V].
- Banner "Beaconing is off" shows while the master switch is off [V].
- Filter chip "7 of 9 types" [V].
- Tap a conversation to open it. Tap a sent message to open **Message detail** (section 8).
- **Conversation screen** (seen Dec 12 18:23 with the merged "K2GIA" thread) [V]: header shows the station, small radio/globe icons, "Last heard just now, 0.0 mi N", **RF** and **IS** pills (green = that side is connected) and a **⋯** menu top right (contents not seen yet [?]). Sent bubbles are brown with a status line: red "Not delivered ✕ **RETRY** >" or green "Delivered ▬▬▬▬ (radio and globe icons) >" (the icons show which side carried it; tap the > for the detail screen, section 8). Received bubbles are grey. Above the box: **"Sending to K2GIA-1. Change"** (picks which SSID of the OTHER station you write to: one in the conversation, one heard on air, or the bare callsign [V docs]). Box placeholder "Message K2GIA-1", counter "67 left" (long messages off), a button left of the box (not identified [?]) and an orange send arrow.
- The app received its own 17:56 "test diplexer." back in the K2GIA thread (grey bubble), while the sent copy stayed "Not delivered" [V]. Not explained [?].
- **Sending as another callsign (docs, `other-callsigns` page) [V docs]:** first add the SSID under Station identity > Other callsigns > Add a callsign. Then either (a) separate conversation: open the station's conversation, tap **⋯** top right, choose **"Message as K2GIA-7"** (the conversation shows in Messages after the first send; replies from it go out as K2GIA-7), or (b) merged conversation (the callsign's Merge conversations switch is on): use the **"Sending as"** line above the box, tap **Change**, pick the callsign; it lasts until you leave the conversation. Other callsigns need Pro. Never tried on Charlie's phone [?].

## 3. Radio tab

Top: **RECONNECT ALL** [V].
- **Beaconing** master switch: "starts every enabled beacon below". **Currently OFF, keep it OFF** (Charlie does not want the phone sending a position over LoRa) [V][S].
- **Run in the background**: ON [V].
- **Beacon now**: button **SEND** sends the Station beacon immediately. **Do not tap it.** On Dec 12 17:39 it sent one beacon to APRS-IS and one over LoRa with the phone's GPS position [V].
- **Channels** list (each row shows state, counters, and a **BEACON** button that is also a manual send, do not tap):
  - APRS-IS: CONNECTED, noam.aprs2.net:14580, buttons RECONNECT and BEACON [V].
  - "APRS Lora K2GIA-9": Bluetooth LE TNC, CONNECTED (section 5) [V].
- **Beacons** list:
  - Station beacon: K2GIA-6, position, smart rate, GPS, its own toggle ON (held back by the master switch) [V].
  - Emergency distress beacon: Off [V].
- **Add channel** button opens the channel type list (Bluetooth LE TNC is the one we use).

## 4. Settings > Radio > Station identity

| Field | Value now |
|---|---|
| Enabled | ON ("Transmits whenever beaconing is on") |
| Callsign | **K2GIA-7** (changed from K2GIA-6 by Charlie, Dec 12 18:29, so the TD-H9 sends as -7; it applies to every channel, including LoRa when it is switched back on) |
| Symbol | House (QTH), overlay None (symbol cannot carry one) |
| Beacon comment | via https://aprsconnect.com |
| Other callsigns | K2GIA-9 (listed as "Receives only"); "Add a callsign" to add more. Plan: add K2GIA-6 with Acknowledge ON so messages to -6 still arrive |
| Position | GPS selected (other chip: FIXED LOCATION) |
| Location privacy | EXACT selected (other chips: 600 FT, 1 MI, 12 MI, 70 MI) |

**Other callsign page (K2GIA-9):** Acknowledge messages OFF, Merge conversations OFF, no save button, red **REMOVE THIS CALLSIGN** at the bottom [V]. "Other callsigns" only **receive and ack**; they never beacon and never show on the map [V docs]. To **send as** another callsign you need the conversation `⋯` menu "Message as <call>" (unmerged) or "Sending as <call>. Change" (merged) [V docs, not tried].

**Key fact: the app, not the radio, decides the on-air callsign.** In KISS the app builds the whole AX.25 frame, so everything we send through -9 goes out as K2GIA-6 with the app's path. The tracker's own callsign/path fields only apply to the tracker's own beacons. Checked in the CA2RXU tracker source (only KISS Data frames, command 0, are transmitted; TNC parameter frames are ignored) and proven on air: APRSdroid went out as -5 through -9, and APRS Connect as -6 [V].

## 5. Bluetooth LE TNC channel (Radio > Add channel > Bluetooth LE TNC)

Fields on the add page, top to bottom [V]:
1. **Off / On** state ("No device chosen" until you pick one).
2. **Name** (default "Bluetooth LE TNC"). The name changed by itself after the device was chosen on Dec 12; check it and rename after choosing.
3. **Bluetooth device**: "No device chosen yet", button **CHOOSE**. Scan runs about 20 s; **SCAN** rescans; **CHANGE** later. The scan list tags probable TNCs "LIKELY TNC". Phones below Android 12 need Location on.
4. **Protocol**: Automatic (default) / KISS / Plain text. Automatic = KISS if the device offers the standard BLE KISS service, otherwise plain text. Plain text is for LoRa trackers set to TNC2 and adds a **Line ending** setting (Newline default, None).
5. **Send TNC parameters**: ON by default ("Transmit delay and timing are sent when the link connects"). Harmless on the CA2RXU tracker (it ignores them).
6. **Transmit delay**: 200 / 300 / 500 / 700 / 1000 ms (we use 300). Hidden for Plain text.
7. **KISS port**: 0 (change only if several radios sit behind one link).
8. **Path on this channel**: **Same as the station** (selected) / None / Its own path. Per-channel digipeater path is a Pro feature.
9. **Carried by** (transport type chips, see section 9) sits just above Diagnostics.
10. At the bottom of the channel page: **Diagnostics** section with connection details (use it when a channel will not connect).

**Our LoRa channel:** name "APRS Lora K2GIA-9", device LoRaTracker9 (CA2RXU V4.0.2, BLE MAC F0:24:F9:92:B8:4A), Protocol Automatic, Send TNC parameters on, 300 ms, KISS port 0, path Same as the station = **WIDE1-1,WIDE2-1** [V]. **Decision (Charlie, Dec 12): the LoRa path stays WIDE1-1,WIDE2-1. Do not suggest WIDE1-1 only.** Channel shows CONNECTED.

**One Bluetooth link at a time (docs):** only one BLE link is live. Choosing a device stands down any other BLE channel. A BLE channel can run alongside a Bluetooth Classic channel. A BLE device that is already connected to another app (Ramble, KISSLink, the TD-H9 Messenger) stops advertising and will not show in the scan: disconnect it there or power-cycle the radio [V docs].

## 6. Settings > Messages (every option, current choice in bold)

| Section | Options |
|---|---|
| Notifications | **On** |
| Missed messages | **On** |
| Group a station's SSIDs | **On** |
| Show messages in parts as one | **On** |
| Groups (listen list, names up to 9 letters/digits) | ALL, CQ, QST all **off**. NJAPRS can be added (an APRS group is just an addressee name) |
| Message number | **Reply-ack** `{A7}` (reply carries the ack, no separate ack) / Numbered `{A7` (older form, use it if a station shows a stray brace) / No number (stops at Sent, nothing retried) |
| Long messages | **Off** (split at 67 characters) / Automatic (only to stations that sent you a long message) / Always (up to 200 characters) |
| Retry interval | 10 s / **30 s** / 60 s (each retry waits one more interval than the last, up to 5 min, plus up to 5 s random) |
| Attempts | 3 / **6** / 10 (last attempt about 8 minutes after the first) |
| **Where messages go** (GLOBAL, all channels, not per message) | **All channels** (every copy on the radio and APRS-IS at once) / RF first (all attempts on the radio, then the same schedule over APRS-IS) / APRS-IS first / RF only (never APRS-IS; with no radio connected, messages wait) / APRS-IS only |
| **Send via** (which channels count on each side) | **EVERYWHERE** (every connected channel, including ones added later) / APRS-IS / APRS LORA K2GIA-9 (one chip per channel). Chips can be combined |
| Retry when heard | **Ask each time** / Always / Never (a message that ran out of retries can wait for its station to be heard again; up to three tries over two weeks) |

Notes:
- "Where messages go" is the setting we flipped to RF only for the diplexer test and back to All channels afterward. Changing it affects everything you send, not just -9.
- On Dec 12 the message detail still said "via radio and APRS-IS" for every attempt while RF only was selected. Either the label is generic or the setting had not applied [?]. The RSSI rows in the dashboard prove the packets went over the air either way.

## 7. What's new / extras noted (not all used)

Per-channel digipeater path (Pro); a **Direct RF range** map layer (line and distance to every station your radio heard direct); reply from the notification; Android Auto read-aloud (approved Nov 25 [S]); group messages (Settings > Messages > Groups or the + on Messages). Not useful on LoRa SF12: Send files by radio (up to 1.44 MB), packet terminal [V].

## 7b. Services tab (Charlie's screenshot, Dec 12 19:34)

Title "Services", a **Search services** box, and a list of cards, each with a short code chip, a one-line description, a **star** (favorite) and a **>** [V]:

| Card | Chip | Description (app's words, shortened) |
|---|---|---|
| APRS OTA | OTA | Go on the air from anywhere; chasers call in over APRS and every contact adds airtime |
| Groups & Nets | ANSRVR | Every group on ANSRVR, what each is for, and the ones you are in; join one and it becomes a room |
| WHO-IS | WHO-IS | Look up who holds a callsign, name and location, without leaving the radio |
| **QRX Missed Messages** | QRX, badge **2** | Holds the messages you miss while you are off the air and delivers them when you are back |
| Winlink | WLNK | Read and send Winlink email over APRS; the app answers the login check |
| REPEAT | REPEAT | Find the nearest repeaters by band and capability; tap a result to copy its frequency |
| WXNOW | WXNOW | Live weather readings from the stations nearest your last beacon |

- The QRX card is the app's built-in front end for the QRX missed-message service, relevant to Charlie's habit of missing LoRa APRS messages. The badge of 2 means something is waiting; its contents were not opened [?]. Graywolf's own QRX thread (K2GIA-1) is separate; the earlier QRX cleanup (CLR, RLY ALL, SET IDENT) is in HANDOFF.
- None of the other cards have been opened yet [?]. Searching and starring services is supported.

### QRX page (Services > QRX Missed Messages; screenshot Dec 12 19:35) [V]

Title "QRX, Missed message mailbox"; top right two chips **CMD** and **COMMANDS**; link `qrx.forkum.net`; text "Holds the messages you miss while you are off the air, and delivers them when you are back. Messages go to QRX." Sections:
- **SIGN UP** (with an (i)): orange button **REGISTER WITH QRX**. Charlie is already registered (REG sent Dec 5 from K2GIA-9; QRX holds per base callsign across SSIDs, so the button is probably harmless but was never tapped; per the app's docs it sends one message that covers every SSID of the callsign [V docs]. The docs also describe a mailbox card with CHECK THE MAILBOX, a **Pull automatically** switch (OFF until turned on; pulls at most every 15 minutes), PULL MESSAGES, READ, MOVE TO CONVERSATION, SKIP, DELETE READ, CLEAR ALL (second tap needed) and UNREGISTER at the bottom (second tap, deletes everything QRX holds). None of those were visible on Charlie's phone, probably because the app does not yet see him as registered [?]).
- **MAIL YOU SENT, CAUGHT BY QRX** (with an (i)): two entries, sender "K2GIA", text "QRX: msg to K2GIA stored. Will deliver on beacon.", 56 min and 1 h ago (about 6:39 and 6:35 PM). These are QRX's replies to two messages Charlie sent that were not acked on APRS-IS within QRX's 300 s wait window, so QRX stored them in his inbox. **Correction (Dec 12 19:38): they were NOT sent to the bare callsign K2GIA.** Every message sent in this session went to K2GIA-6, K2GIA-1 or NJAPRS. QRX keeps one inbox per base callsign and probably names that base callsign in its reply [?]. Best fit by timing: the 6:39 PM entry = "Testing again" to K2GIA-1 sent at about 6:34 (+5 min wait; Graywolf's ack may have gone out over RF only, so QRX never saw it on APRS-IS); the earlier "1h ago" entry = the unacked "test diplexer" to K2GIA-6 (17:56 to 18:04 retries). To confirm, open **Message history** on this page: it shows every exchange with QRX exactly as it went over the air [?].
- **All commands** card: "Every command as a guided form, with the exact packet shown before it is sent. For anything this screen does not cover."
- **Message history** card: "Every exchange with QRX, exactly as it went over the air."
- Services badge shows 2 = those two entries.

How QRX behaves (qrx.forkum.net, fetched Dec 12; commands and limits also in HANDOFF): after the wait window (300 s default, `SET TIMEOUT` 60 to 3600 s) QRX stores a message and tells the sender "msg to <call> stored. Will deliver on beacon." It delivers a notice with the number of waiting messages on the registered callsign's **next position beacon from a non-digi, non-iGate, non-weather SSID** (the app's beaconing is OFF; the TD-H9's own timed beacon would count). `CLR` clears the whole inbox; `I` shows the inbox; `RLY ALL` replays everything to the radio; limits 20 messages, 7 days, 67 characters.

## 8. Message detail screen (tap a sent message)

Shows the text, the send time, a status chip ("Sent", attempts "6/6") and a four-stage bar: **QUEUED, DIGIPEATED, ACK, DELIVERED**. Below is a log: "Queued, waiting for the channel", "Sent, attempt N, via radio and APRS-IS", then "Waiting, for <call> to acknowledge, attempt N of 6, last try hh:mm:ss, gives up in m:ss". At the bottom, **RAW PACKET** with a **COPY** button. The Dec 12 test packet was `K2GIA-6>APSTKA,WIDE1-1,WIDE2-1::K2GIA-6  :test diplexer.{00` (tocall APSTKA = APRS Connect) [V].
- DIGIPEATED lights only when the app hears its own packet repeated back; ACK needs the addressee to answer. Neither lit for a message to K2GIA-6, which is not on the air. That is expected for ACK; the missing DIGIPEATED is unexplained [?].

## 8a. Group messages page (Settings > Messages > Groups; Charlie's screenshot, Dec 12 18:47)

Title "Group messages". **Groups** card: "A message sent to a group's name reaches everyone listening for it. Switch a group off to stop hearing it; its room and history stay." Rows, each with an on/off toggle and a **>** arrow to the group's own page [V]:
- ALL: Off. CQ: Off. QST: Off.
- **NJAPRS: On · every channel** (added by Charlie at about 18:46 via Add a group).

**Add a group** card: a text box with placeholder CLUBNAME and an **Add** button; "Letters and numbers, up to 9. Use the same name as everyone else in the group." Footer: "ALL, CQ and QST come with Yaesu radios. Over APRS-IS a group brings in messages from anywhere in the world, so you can choose to hear one on your radio only, from its page."
- "every channel" means NJAPRS is heard on APRS-IS and on whichever radio channel is connected; the group's page can narrow it to the radio only [V page text, page itself not seen yet].
- Groups are separate from the Message templates "NJAPRS" folder (section 8b), which only holds canned texts.
- **NJAPRS room screen (Dec 12 18:49)** [V]: header "NJAPRS", subtitle "Group · heard on every channel", a **gear** icon (the group's own settings page, not seen yet [?]), a **⋯** menu, and the RF and IS pills. Empty room text: "Nothing sent to NJAPRS yet. Messages anyone sends to NJAPRS appear here, with who sent each one." Above the box: "Goes once to everyone listening for NJAPRS, on every channel. Nobody acknowledges a group message." Box shows the message and a "28 left" counter; button left of the box (templates, probably) and the orange send arrow. Charlie's first test text: "Testing Tidradio TD-H9 to NJAPRS group". The room opens from the NJAPRS row on this page.

## 8b. Message templates page (Charlie's screenshot, Dec 12 18:43)

Title "Message templates" with a back arrow. How he reached it was not stated; it is probably the button left of the message box in a conversation [?]. Canned messages are grouped; each group header has an **Edit** link. Seen (the top of the list is scrolled off, so earlier groups and templates are unknown [?]) [V]:

| Group | Template name | Text |
|---|---|---|
| (a group above NETS, name not seen) | Packing up | `Packing up, off the air in 15. Thanks all` |
| NETS | Net check-in | `Checking in from …` |
| NETS | Checking out | `Checking out of the net, 73` |
| EMERGENCY | I am OK | `I am OK. No assistance needed. Location in my beacon` |
| EMERGENCY | Delayed but safe | `Delayed but safe. Do not send help. Will update` |
| EMERGENCY | Need assistance | `Need assistance at my beaconed position. Not life threatening` |
| **NJAPRS** (Charlie's own group, no templates yet) | none | |

- The NJAPRS group card is in edit mode: **GROUP NAME** field (NJAPRS) and buttons **Done**, **Move up**, **Delete group**.
- Bottom buttons: **Add a template**, **Add a group**, **Restore defaults**, and a **Learn more** link.
- Heads-up: the EMERGENCY texts say the location is in your beacon. Beaconing is OFF on Charlie's phone, so they would not point anywhere. They are only sent when tapped.

## 9. TidRadio TD-H9 (K2GIA-7) as a second radio channel

From the APRS Connect `ble-tnc` doc [V docs]: the TD-H9 is a supported device. It uses its own Bluetooth service (the repo's `docs/td-h9-app-field-reference.md` records it as AF00, TX characteristic AF01 write-without-response, RX AF02 notify), so there is no pairing step. The maker's app must be closed first, because the radio accepts one Bluetooth connection at a time. The browser build does not support the TD-H9; the Android and Windows apps do.

Radio side (menu **APRS**), from the docs [V docs]:
- **APRS Switch**: on, with the callsign and SSID entered.
- **Advanced Set > APRS RX CH**: set to CH-A or CH-B, whichever holds 144.390. **Off from the factory; while off the channel shows 0 received.** Whether Charlie's radio has this set is not recorded in the repo [?].
- **Transmit delay is NOT sent to the TD-H9** (set it in the radio's APRS menu). Leave Send TNC parameters as is; it does nothing here.
- Last recorded radio state (Aug to Nov): GPS site type, Timed Beacon on, PTT Linkage off (both on stops timed beacons), squelch 1 (squelch 0 gave hiss), firmware V1.0.32 radio / V1.0.15 APRS as of Aug (1.0.38 offered, undecided). Bluetooth name to pick in the scan: `TD-H9-7867(BLE)` (the **(BLE)** suffix is the data one, not the headset one).

In APRS Connect, add the channel like section 5: Radio > Add channel > Bluetooth LE TNC > CHOOSE > `TD-H9-7867(BLE)`, Protocol Automatic (if it connects but nothing sends, try KISS), name it e.g. "APRS 2m K2GIA-7", path Same as the station (WIDE1-1,WIDE2-1, same as the radio's own path). Then add **K2GIA-7** under Settings > Radio > Station identity > Other callsigns (Acknowledge off, Merge off) so replies addressed to -7 are accepted.

**Configured Dec 12 18:19 (Charlie's screenshot):** channel "Bluetooth LE TNC 2" renamed **"APRS 2m K2GIA-7 (green TD-H9)"**, toggle **On** ("This channel is part of the transport set"), device **TD-H9-7867(BLE)**, MAC A8:BE:13:BC:17:B0 (scan showed it at -56 dBm tagged LIKELY TNC; the scan list also showed LoRaTracker9, MeshCore-KPC3, KPNM_b8c8, KPN8_1978 and others), Protocol Automatic. The Transmit delay card shows no slider for this radio: "Not sent to a TD-H9. The radio's own firmware is the TNC, and it takes no KISS parameters. Set the transmit delay in the radio's APRS menu." Rest of that page (18:20 screenshot) [V]: **KISS port** 0; **Path on this channel** = Same as the station (chips: Same as the station / None / Its own path; the note under it reads "Sends your station beacon's path: WIDE1-1, WIDE2-1"); **Carried by** chips Bluetooth TNC / **Bluetooth LE TNC** (selected) / USB TNC / Audio modem / Network TNC / APRS-IS (the channel's transport type, also present on every channel page; not seen on the LoRa channel yet [?]); **Diagnostics** ("A record of what this link did, for when the radio will not connect or stays quiet"). There is **no Send TNC parameters toggle** on a TD-H9 channel, and the Protocol, Transmit delay and Path cards each have an (i) help icon. The first TD-H9 is the green one [S].

**Radio tab at 18:21 [V]:** APRS-IS CONNECTED (2118 received, 0 sent); "APRS Lora K2GIA-9" toggle **OFF** (Charlie switched it off himself; whether the app would have stood it down on its own is not confirmed [?]); "APRS 2m K2GIA-7 (green TD-H9)" **CONNECTED**, 1 received, 0 sent, last heard 49 s ago. So a TD-H9 channel connects with Protocol Automatic and the radio's APRS receive is on. Each channel row has an on/off toggle, a > arrow into its page, and RECONNECT and BEACON buttons (BEACON is a manual send, don't tap). Run in the background row also has a > arrow. Beacons section lists the Station beacon (toggle ON, held back by the master switch) and an **Add beacon** row. To go back to LoRa, switch the K2GIA-9 channel on; the TD-H9 one may need switching off by hand.

**Two radios, one live link.** Because only one BLE link is live, the LoRa channel (-9) and the 2 m channel (TD-H9) cannot both be connected at once on the phone. Pick one in Radio, and expect the other to show disconnected. With both channels ticked in Send via and only one live, "All channels" simply uses the one that is connected plus APRS-IS. [V docs, behavior on this phone not yet tested]

Also: KISSLink and TD-H9 APRS Messenger cannot run at the same time as APRS Connect on the TD-H9 (one Bluetooth link). The radio's own timed beacon keeps working whether or not the app is connected.

### TD-H9 status (as of Dec 12 18:33)

- **Radio:** Charlie's first, green, TD-H9 = K2GIA-7 (BLE `TD-H9-7867(BLE)`, MAC A8:BE:13:BC:17:B0) [S][V]. The repo's radio notes live in `docs/td-h9-*.md` (owned by the 2 m chat); this file covers only the APRS Connect side.
- **Channel:** "APRS 2m K2GIA-7 (green TD-H9)" is On and CONNECTED. At 18:21 it showed 1 received; at 18:28, **4 received, 1 sent**, last heard seconds ago, so the radio's APRS receive is working and it transmitted the 18:23 message [V]. The LoRa channel "APRS Lora K2GIA-9" is switched OFF (by Charlie).
- **18:23 message** `Testing APRS Connect on 2 meter` to K2GIA-1 with Where messages go = All channels: app showed **Delivered**; #2m-aprs-internet-relay on Discord posted "From: K2GIA-6 · To: K2GIA-1 · Via: APRS-IS" at 6:23 PM [V]. That copy came over the internet. Whether Graywolf also heard the radio copy (a post in #2m-aprs-rf-relay) was not checked [?], so 2 m RF delivery is NOT proven yet.
- **Identity:** at 18:29 Charlie changed Station identity > Callsign from K2GIA-6 to **K2GIA-7** so the TD-H9 goes out as -7. Whether it stuck was not re-checked [?]. His reasoning, in his words: he wants to know which radio sent which message, and one app callsign for every radio is confusing and has no benefit [S]. The app has no per-channel callsign that I could find in its docs; "Message as" is per conversation. A feature request to AxelStack (a callsign on each channel) was offered, not sent.
- **Station identity page, seen at 18:29** [V]: Enabled toggle; Identity card (Callsign with (i), symbol button House (QTH) "Symbol on the map. Tap to change.", Overlay with (i) None greyed "This symbol cannot carry an overlay.", Beacon comment); Other callsigns (K2GIA-9 "Receives only", Add a callsign >); Position (GPS / FIXED LOCATION) and more below.

## 10. How to prove a radio channel works (no screenshots needed)

1. In Settings > Messages set **Where messages go** to RF only (temporary).
2. Open a conversation with a callsign that is not on the air (K2GIA-6 is fine), send `test diplexer`. The app retries up to 6 times.
3. **cnjmesh3**, finishes on its own. A row with sender K2GIA-6 and an RSSI means K2GIA-10 heard it over LoRa:
```
sudo python3 -c "import sqlite3,time;d=sqlite3.connect('/var/lib/lora-aprs-dashboard/lora-aprs.db');[print(r) for r in d.execute('select datetime(ts,\'unixepoch\',\'-5 hours\'),sender,rssi,snr,info from packets where kind=\'rx\' and ts>?',(time.time()-3600,))]"
```
4. Set Where messages go back to **All channels**.

For a 2 m channel the same idea works with Graywolf on cnjmesh1 (K2GIA-1 hears the TD-H9) or aprs.fi.

## 11. Result log

- Dec 12 17:56 to 18:04: six attempts of `test diplexer`, four heard by K2GIA-10 at -55 dBm, SNR about 10 (garage whip K2GIA-9 to the roof GP-3 through the CF-416A UHF port). Diplexer receive test passed. No ACK (nobody to ack) [V].

## 12. Things we have not found out [?]

- Whether Settings has more pages beyond Radio and Messages (other tabs unvisited).
- What the `⋯` menu in a real conversation offers, and whether "Message as K2GIA-9" is usable.
- Why RF only still showed "via radio and APRS-IS".
- How to move a single beacon off a channel (the docs give no label).
- How the app behaves when the LoRa and 2 m BLE channels are both defined (section 9).
- Whether the app stands one BLE channel down by itself when another is turned on (Charlie turned the LoRa one off by hand).
- What the conversation `⋯` menu contains, and whether the button left of the message box is the Message templates page (section 8b).
- Whether a per-channel callsign setting exists anywhere in the app.

## 13. Next steps for the TD-H9 / APRS Connect (as of Dec 12 18:33)

1. Check Station identity still says K2GIA-7 (reopen the page).
2. Add **K2GIA-6** under Other callsigns with Acknowledge ON, so messages sent to -6 are still received and acked (the HANDOFF SSID map still says -6 is the APRS Connect phone; Charlie has not said which he keeps).
3. Check that Settings > Messages > **Where messages go** is back on **All channels** (it may still be RF only from the test; not confirmed).
4. RF-only test as K2GIA-7: Where messages go = RF only, send `test 2m` to K2GIA-1, look for "From: K2GIA-7 · To: K2GIA-1" in #2m-aprs-rf-relay (not the internet relay) and for ACK in the app; then set it back to All channels.
5. If LoRa is wanted again: switch "APRS Lora K2GIA-9" on, the TD-H9 channel off, and remember the identity callsign now goes out on LoRa too.
6. Decide on the Pro trial (ends about Dec 15) and whether to send the per-channel-callsign feature request.
7. Check that K2GIA-7 appears on the NJ map once the radio beacons with a position and an iGate hears it (relay/aprs_discord_relay.py onair_classify); K2GIA-7 was last seen Oct 28.

## 14. Research notes (docs and repo re-read Dec 12 19:40)

Sources: aprsconnect.com/features, /docs (39 pages), /docs/beaconing, /docs/igate, /docs/digipeater, /docs/free-and-pro, /docs/aprs-services, /docs/other-callsigns, /docs/ble-tnc, qrx.forkum.net, and the repo's TD-H9, K2GIA-9 and K2GIA-10 files.

- **The ^ chevron is the app's drawer** ("swipe up on the tab bar"). The docs put the **IGate** and **Digipeater** screens there (both Pro, both need a connected radio channel). The IGate page says the APRS-IS to radio switch starts off and position reports start off, but does NOT say whether Radio to APRS-IS is on by default; the Digipeater page gives no default either. **Check both screens are off** with the TD-H9 connected, so the phone does not gate or repeat next to Graywolf (K2GIA-1) [?].
- **One local link of each kind at a time** (features page: Bluetooth, BLE, USB and audio run one of each; network links can run in any number). That confirms only one BLE radio channel can be live, so -9 and the TD-H9 cannot both be connected.
- **No per-channel callsign anywhere in the docs.** Identity is callsign plus SSID; extra SSIDs and club calls are just more beacons, and a beacon can transmit as another callsign. The docs do not say which callsign goes on air for a given radio. Charlie's criticism stands.
- **Beacons can be routed to any set of channels** and each channel's BEACON button sends the beacons routed to it (features page). The beaconing page does not say where that routing is set; probably in each beacon's editor (tap the Station beacon on the Radio tab) [?]. This could let the phone-GPS Station beacon go to APRS-IS and the TD-H9 only, never over LoRa.
- **Pro trial:** 7 days, converts to the paid plan unless cancelled in the store (Google Play). When Pro ends, radio channels and beacon profiles are kept but stop; APRS-IS, messaging and the map keep running.
- **QRX limits differ between sources:** the app docs say QRX holds up to 100 messages for 7 days; qrx.forkum.net says 20 messages per inbox, 7 days, 67 characters. The service's own page is the authority [?].
- **TD-H9 radio-side (repo manual notes):** its own Timed Beacon needs Site Type GPS (a fix) or Fix Coordinates; PTT Linkage and Timed Beacon both on silently kills timed beaconing; APRS RX CH must not be off. Its own APRS DIGI is a separate setting. A TD-H9 indoors with no GPS fix would send no beacon, which fits K2GIA-7 not showing on the map.
- **Diplexer receive test, qualified:** K2GIA-10 hears -9 through the roof GP-3 and the CF-416A UHF port at -55 dBm, SNR about 10 (Dec 12). HANDOFF records an earlier reading of -37 dBm, SNR 9.5 from a K2GIA-9 Ramble message, taken when -10 was on its whip. That is 18 dB stronger, but -9's position may have changed (hub then, garage now), so the loss through the diplexer and roof path is NOT measured. A fair test needs -9 in the same spot and -10 on the whip, then the roof.
- **K2GIA-10 digipeats** (Repeater Mode 3, WIDE2 + WIDE1, per the console reference and the Dec 5 test where it repeated -9's beacon and -9 heard the repeat); the app's DIGIPEATED stage did not light for the Dec 12 test message, unexplained [?].
- **TD-H9 GPS check (AA4TE field guide, qsl.net/aa4te/tdh9.html, read Dec 12 21:xx):** Menu 7.38 GNSS shows satellite count and coordinates (7.38.1 is GNSS On/Off); Menu 7.39 Site Type = GPS Coord or Fix Coord. Guide says wait for 3+ satellites (6+ ideal); with no fix the radio sends a null or stale position. APRS menu 3 Beacon Type holds PTT Linkage, Timed Beacon and Timing; APRS menu 5 Advanced Set holds APRS RX CH (OFF / CH-A / CH-B). Menu numbers are from that guide, not yet checked on Charlie's radio (firmware may differ) [?].

## 15. Research pass 2 (Dec 12 ~20:30): docs, stores, reviews, forums, checked against our setup

Sources: aprsconnect.com/docs (faq, beaconing, igate, digipeater, messaging, other-callsigns, ble-tnc, connect-to-aprs-is, connect-a-radio, background-and-battery, aprs-services), App Store page and version history, Google Play page, hamradio.my review, aprs.forum index (thread pages block robots, not readable), KM4ACK radio list. Reddit: no APRS Connect threads found.

Answers to earlier [?] items:
- **IGate and Digipeater are OFF until enabled** (connect-a-radio page). IGate defaults when on: Radio to APRS-IS gates everything heard; APRS-IS to Radio off; positions off; path empty. Digipeater has no stated default mode. Still glance at both screens once to confirm.
- **DIGIPEATED** = the app heard its own packet come back through a digipeater; it does not mean received. Delivered = the recipient acked.
- **Beacon routing**: per beacon, EVERYWHERE or named channels; a beacon pinned to disconnected channels is not sent and does not fall back.
- **Send via** named list never falls back either; acks use the same list.
- **Where messages go** default is All channels. OTA HOST/QSL are radio-only regardless.
- **APRS-IS login**: each app copy signs in as callsign plus a two-character suffix, so it does not knock other K2GIA logins off. Default filter is 150 km plus own traffic.
- **Station beacon path also applies to messages, acks and service replies.** A channel's "Path on this channel" overrides it.
- **Other callsigns**: Acknowledge off by default; keep it off only when the radio that owns the call acks for itself. Wildcard `K2GIA-*` allowed. Pro required or nothing is listened for. They never beacon or show on the map.
- **QRX in the app**: docs say 100 messages and 15 commands per 5 minutes (qrx.forkum.net says 20 and 30; the service page wins). How the app decides you are registered is not documented, so the missing mailbox card is unexplained. The **All commands** card can send `CLR` directly.
- **Background**: Run in the background screen shows "Exempt"/"Not exempt" from battery optimisation; if not exempt, deep sleep can drop links even with the switch on. Button: ALLOW UNRESTRICTED BATTERY USE. Samsung "sleeping apps" can also freeze it. Gaps show as RECEPTION PAUSED in the packet log.
- **Missed messages**: the server notifies about messages missed for up to 14 days (APRS-IS traffic only).
- **Stale GPS**: beaconing continues on a stale fix if last seen stopped, goes silent if last seen moving.
- Version history: TD-H9 BLE support added 1.13.1 (Sep 30); TD-H9 pairing fix 1.12.2; IGate/digipeater added 1.12.0.
- Feedback routes: APRS.Forum (Ideas & feature requests board), in-app private message, and an APRS Connect Discord (linked from aprsconnect.com).
- KM4ACK's radio list marks the TD-H9 "Not recommended" (his personal notes, no reason given in the list).

Checked against our setup:
- OK: noam server; Long messages Off; Message number Reply-ack; Retry 30 s x 6; Where messages go All channels (to re-confirm after RF-only tests); path WIDE1-1,WIDE2-1; NJAPRS group on every channel; master Beaconing OFF.
- Risk: Station identity is K2GIA-7 and the Station beacon uses the phone's GPS with a House symbol. If master Beaconing is ever turned on, the phone sends a -7 position too, alongside the TD-H9's own -7 beacon (two positions under one station). Keep Beaconing OFF, or route the Station beacon by name to APRS-IS only.
- To do: confirm battery Exempt; add K2GIA-6 as Other callsign with Acknowledge ON (nothing else acks -6).

### Radio tab, Charlie's screenshot Dec 12 20:21 [V]
Beaconing master **Off**; Run in the background **On**; Beacon now SEND (don't tap). Channels: APRS-IS CONNECTED noam.aprs2.net:14580, 6818 received, 5 sent, last heard 1 s; "APRS Lora K2GIA-9" (Bluetooth LE TNC) toggle **Off**; "APRS 2m K2GIA-7 (green..)" CONNECTED, TD-H9-7867(BLE), 51 received, 7 sent, last heard 46 s. Beacons: Station beacon K2GIA-7, position, smart rate, GPS, own toggle **On** (held back by the master switch); Add beacon. No second beacon exists.

## 16. From a YouTube review of APRS Connect (Charlie's screenshots, Dec 14 17:53)

Reviewer's own settings, not Charlie's. Video 18:55 long; "Chapter 3: Messaging and group features" starts around 6:07.
- **Messages screen** (same as section 3 table): Group a station's SSIDs On ("One conversation per callsign. Replies go to the SSID you last received from."); Show messages in parts as one On; Missed messages **Off** in his; Groups "ALL, CQ, QST, SRARC on"; Message number Reply-ack {A7} / Numbered {A7 / No number. Reviewer (6:16-6:40): with grouping on, messages from his -7 and -9 land in one thread; off gives one thread per SSID; he is leaving it on for now.
- **Offline maps** (new to us): per-US-state downloads with sizes, e.g. Pennsylvania 704.1 MB, Rhode Island 127.5 MB, Tennessee 452.5 MB (Stored), Texas 1472.0 MB, Virginia 1029.7 MB, Washington 703.8 MB, West Virginia 648.2 MB. New Jersey size not shown in the screenshot.
- **Display settings** (new to us): Appearance Auto / Light / Dark; Clock 12 / 24; Units US / Metric; Speed mph / kn; **Keep screen on Off / Map / Always** ("Map" presumably only while the map is open); Screen rotation portrait / auto / landscape; Animations toggle; Haptics toggle ("a light tap when you send, when a message is delivered, and on switches"). Charlie's own values not recorded.
- Relevance: Charlie messages between his own SSIDs (-1, -6, -7, -9), so "Group a station's SSIDs" On is what made the composer default to K2GIA-6 (Dec 13). Turning it Off would give a separate thread per SSID. Not changed; his call.
- **Group messages screen** (reviewer's, video ~8:29-9:11; Settings > Messages > Group messages): "A message sent to a group's name reaches everyone listening for it. Switch a group off to stop hearing it; its room and history stay." Groups listed, each with an on/off switch, all On, each "On · every channel": **ALL**, **CQ**, **QST**, **SRARC** (his local club, added by him). "Add a group" box: CLUBNAME field plus Add button; "Letters and numbers, up to 9. Use the same name as everyone else in the group." Footer: "ALL, CQ and QST come with Yaesu radios. Over APRS-IS a group brings in messages from anywhere in the world, so you can choose to hear one..." (cut off). Reviewer says ALL, CQ and QST are listed by default but he found them turned off and switched them on; says CQ/QST reach everybody's radio and are used at hamfests for announcements. Not verified on Charlie's phone: check his Group messages screen for which groups are on.
- Idea (ours, not from the video): a shared group name for NJ APRS users (up to 9 letters/digits, e.g. NJAPRS) would let everyone on the Discord hear one-to-many announcements. Untested; would need each user to add the same name.
- **Messages screen, delivery and retry** (reviewer's, video ~10:06-10:47; small text, read from the screenshot):
  - Four delivery options (radio buttons): **RF first** ("Every attempt on the radio. If none is acknowledged, the same schedule again over APRS-IS."), **APRS-IS first** (same, other way round), **RF only** ("Never over APRS-IS. With no radio connected, messages wait for one."), **APRS-IS only** ("Never on the radio. With APRS-IS disconnected, messages wait for it."). Which one is selected is not visible in the shot.
  - **Send via**: "The channels your messages and acks may use. The choice above decides the order between radio and APRS-IS; this decides which channels count on each side." Chips: EVERYWHERE (selected), APRS-IS, TH-D75, IC5200 (his radios). Note: "Every connected channel, including any you add later." He says he left it on everywhere so he never has to touch it.
  - **Retry when heard**: "A message that runs out of retries can wait for its station to be heard again, then try once more. Up to three tries over two weeks, spaced out so they are not all spent in one evening." Options seen: **Ask each time** (selected; "When a message fails, you are asked whether to wait for the station") and **Always** (more below, cut off).
  - From the transcript: he set the retry interval to 60 (unit not clear in the shot) and **six attempts**, "middle of the road". APRSdroid always used seven; most radios use four or five.
  - Relevance: **RF only** is the setting that guarantees the -7 to K2GIA-1 test never touches APRS-IS. Check which delivery option Charlie's phone has before that test.
- **Retry when heard, all three options** (reviewer's, video ~11:16): **Ask each time** (selected; "When a message fails, you are asked whether to wait for the station."), **Always** ("Every failed message waits for its station without asking."), **Never** ("A failed message stays failed until you retry it yourself."). A "Learn more" link sits at the bottom of the screen. On Send via he says: leave it on Everywhere unless you want to restrict sending to one specific radio.
- **Settings, lower half** (reviewer's, video ~11:41; small text, read from the screenshot; top of this block is the Services area):
  - **Show APRS commands**: toggle, Off. "Service screens send without showing the command."
  - **APRS OTA**: "Your default messages, saved messages, and where the list..." (cut off).
  - **#APRSThursday**: "No reminder."
  - **Service directory**: "Add or fix a service yourself."
  - **Privacy**: **Station queries** ("All but position - none received"); **Share usage data** toggle Off ("Nothing is sent, and anything queued has been deleted"); **Send crash reports** toggle On ("What broke, and what the app was doing first. Never a callsign or a position").
  - **Data**: **Backup** ("Export or import settings and conversations"); **Packet log** ("Export the raw feed, import a capture, or choose how long it..."); **Device IDs** ("480 devices").
  - He says he keeps Retry when heard on Ask each time because a message may be time-sensitive and make no sense if the station isn't heard again for two days.
  - Relevance: **Backup** is worth running once the phone is set up the way Charlie wants it. **Packet log** export could help the RF-only test (shows what the app heard raw). Both unverified on Charlie's phone.
- **Settings, App section** (reviewer's, video ~12:04-12:36; bottom of Settings): **Subscription** ("Monthly — active"); **Account** ("Optional · sign-in, password, two-step verification"); **Ask on APRS.Forum** ("Questions and answers from other operators"); **APRSConnect Support** ("Questions, problems, ideas — APRS Connect answers in a t..." cut off).
  - He says Account sign-in is optional, and signing in on two platforms (e.g. phone and the desktop version) keeps messages in sync between the two devices, so a conversation started on one can continue on the other. Desktop version: not checked by us.
  - Relevance: the Pro trial ends about Dec 15; Subscription is where Charlie sees or changes his plan. Support screen is the route for the per-channel-callsign request to AxelStack.
- **Services screen** (reviewer's, video 16:41-17:20, "Chapter 7: Using services and wrap-up"; small text, read from the screenshot). Bottom tabs: Messages, Map, Stations, Services (selected), Packets, Radio. Search box at top. Entries seen, each opens a guided screen with its commands and prompts:
  - **APRS OTA** (OTA): "Go on the air from anywhere. Chasers call in over APRS and every contact adds airtime."
  - **Groups & Nets** (ANSRVR): "Every group on ANSRVR, what each is for, and the ones you are in. Join one and it becomes a room."
  - **WHO-IS** (WHO-IS): "Look up who holds a callsign, name and location, without leaving the radio."
  - **QRX Missed Messages** (QRX): "Holds the messages you miss while you are off the air, and delivers them when you are back."
  - **Winlink** (WLNK): "Read and send Winlink email over APRS. The app answers the login check for you."
  - **REPEAT** (REPEAT): "Find the repeaters nearest you, by band and capability. Tap a result to copy its frequency."
  - **WXNOW** (WXNOW): "Live weather readings from the stations nearest your last beacon."
  - He says you do not have to remember the commands; each service shows a guide or prompt. He hit one problem once (cut off in the shot), thinks it may have been a glitch.
  - Relevance: **ANSRVR Groups & Nets** is the existing group service; a NJ group could be made there (idea only, untested). **REPEAT** lists nearby repeaters. **QRX** is what holds Charlie's own two test messages.

## 17. Desktop version and account sync (Dec 14, from aprsconnect.com docs)
Sources: aprsconnect.com/docs/windows-app, /features, /mac, /docs/web-app.
- Desktop apps exist for **Windows** (64-bit, Windows 10/11, installer from aprsconnect.com/download/windows, packets use device ID APSTKW), **Mac** (v1.16.1, macOS 14+ recommended) and **Linux**; also a **web app** at app.aprsconnect.com, nothing to install.
- Over APRS-IS everything works as on the phone (messaging, groups, map, packet log, beaconing, backup). **Radio channels need Pro** (USB/BLE/network TNC, audio modem).
- Closing the window leaves the app in the tray, **still receiving and beaconing**; Quit from the tray stops it. "Start with Windows" is on by default (Radio screen, Run in the background). A computer has no GPS, so position comes from a fixed location or other source.
- **Account**: Settings, Account (optional). Pro belongs to the aprsconnect.com account; one subscription covers Windows, web, Android, iPhone. Signing in syncs conversations, pinned stations, blocked list, settings. Two devices on the same callsign+SSID: only one beacons at a time.
- Data is local and encrypted under the Windows account unless you sign in and sync; keep a backup (Settings, Data, Backup).
- Not yet done by Charlie: install, account creation, sync direction choice. Check on the desktop first what each device sends/receives so blank desktop settings do not overwrite the phone's.
