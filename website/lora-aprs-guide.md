# Part 1. The basics {#basics}

## 1.1 APRS in one minute

APRS is a ham radio system for sending small packets: "here is my position", "here is a short message to W1ABC-9", "here is the weather at my house". Each packet has:

- a **sender**: a callsign plus a number called the SSID, like `N0CALL-9`
- a **path**: instructions saying who may repeat it
- the **payload**: a position, message, status or weather report

Most people meet APRS on 2 meters, on 144.390 MHz in North America. **LoRa APRS** carries the same kind of packets over a different radio method on 70 cm.

## 1.2 What LoRa changes

LoRa is a spread-spectrum method that sends data as "chirps".

- **It hears very weak signals.** At the setting used here (SF12), a packet can be decoded at about 20 dB *below* the noise.
- **It is slow on the air.** An 80-character packet takes about 3 seconds. Everyone shares one channel, so we keep beacons infrequent.
- **The hardware is cheap and complete.** One small board is the radio, the modem and the computer. No sound card or interface cable.
- **It is still APRS.** An internet gateway can put your packets on [aprs.fi](https://aprs.fi), and messages from the internet can come back out over radio.

## 1.3 The two boxes you will hear about

| Station | What it does | Where it lives |
|---|---|---|
| **Home station** (iGate and/or digipeater) | Listens all the time. An **iGate** passes packets between radio and the internet. A **digipeater** repeats packets so they travel farther. One board can do both. | At home, antenna as high as you can get it |
| **Tracker** | Sends your position and your messages | In your hand, pocket or car |

A tracker has no internet connection of its own. **An iGate is its doorway.** When an iGate hears your tracker, it passes the packet to the internet. When no iGate hears you, your packet stays on the radio.

LoRa APRS and 2 meter APRS **cannot hear each other** over the air. Each needs its own iGate. Their packets only meet on the internet.

## 1.4 TNC, KISS and sound cards in plain words

- A **TNC** is a translator. It turns your text into radio signals, and radio signals back into text.
- A **sound card** only moves audio in and out. With a sound card, a program on your computer has to be the translator. This is common on 2 meters.
- **KISS** is the simple language an app and a TNC use to talk to each other. It travels over a cable, Bluetooth or your home network. It never goes over the air.

The chain looks like this:

**App on your phone** ⇄ *KISS* ⇄ **TNC** ⇄ **radio** ⇄ over the air

On a LoRa board the TNC is **software inside the firmware**, on the same board as the radio. That is why there is nothing extra to buy.

**Bluetooth comes in two kinds.** *Classic* and *Low Energy (BLE)* share a name but do not talk to each other. Your phone supports both. Your tracker uses one at a time, and your app has to use the same one.

## 1.5 Radio settings everyone must match

Stations with different settings **cannot hear each other**.

| Setting | Value | How the firmware writes it |
|---|---|---|
| Frequency (receive and transmit) | **433.775 MHz** | `433775000` |
| Spreading factor | **SF12** | `12` |
| Bandwidth | **125 kHz** | `125000` |
| Coding rate | **4/5** | `5` |
| Power | 20 dBm on a T3 board | `20` |

Some regions use faster settings on the same frequency. Arizona's network, for example, runs SF7. An SF7 station cannot hear an SF12 station. The firmware's own default for 433.775 MHz is SF12 with coding rate 4/5.

**After you flash a board, open the LoRa settings and check them.**

## 1.6 Words you will see

| Word | Plain meaning |
|---|---|
| **SSID** | The number after your callsign. One license can run many stations. Common habit: `-7` handheld, `-9` mobile, `-10` iGate. Give each of your stations a different number. |
| **Beacon** | A packet that says "I am here" |
| **Digipeater** | A station that repeats what it hears |
| **iGate** | A station that links radio and the internet |
| **APRS-IS** | The internet side of APRS. aprs.fi shows it. |
| **Path** | The part of a packet that says who may repeat it, such as `WIDE1-1,WIDE2-1` |
| **RFONLY / NOGATE** | Path words that tell iGates "keep this off the internet" |
| **RSSI** | Signal strength. Closer to zero is stronger. |
| **SNR** | Signal compared with noise. Below zero can still decode on LoRa. |

## 1.7 How a packet travels

Your tracker sends. A digipeater hears it and sends it again, farther.

```
Tracker sends:       N0CALL-9>APDR16,WIDE1-1,WIDE2-1:=4000.00N/07500.00W$ ...
Digipeater repeats:  N0CALL-9>APDR16,N0DIGI-10*,WIDE2-1:=4000.00N/07500.00W$ ...
```

The digipeater replaced `WIDE1-1` with its own callsign, and the `*` means "this station already repeated it". `APDR16` identifies the software (here, APRSdroid).

**Keep paths short.** `WIDE1-1` is the firmware default, and `WIDE1-1,WIDE2-1` allows one more hop. Do not go longer: every extra hop uses airtime that everyone shares.

# Part 2. What to buy {#buy}

You need a **license**: any US amateur class from Technician up. Your callsign goes out in every packet.

You also need **433 MHz** hardware. A 915 MHz or 868 MHz board cannot be changed to 433 MHz, so check before you pay.

## 2.1 Recommended boards

| Board | Good for | Where to buy |
|---|---|---|
| **LILYGO T3 LoRa32 V1.6.1** (small screen, about $17.80) | A home station, or a low-cost tracker that uses your phone for GPS | [lilygo.cc T3 LoRa32](https://lilygo.cc/products/lora3). In **Version**, pick **LILYGO 433MHz [Q134]**. |
| **LILYGO T-Deck Plus** (keyboard, screen, GPS, battery, about $70.99) | A mobile station that works without a phone | [lilygo.cc T-Deck Plus](https://lilygo.cc/products/t-deck-plus). Pick **433MHz External antenna**. |

- Prices and stock were checked on November 29, 2026, when **both pages showed "Sold out"**. Check again, and look at the warehouse options.
- Buy **two** T3 boards if you want your own home station and tracker to test against each other.
- Make sure you get the **T3 V1.6.1**, not the T3-S3 or another look-alike. The firmware lists it as "LoRa32 V2.1/1.6.1".

Many other boards work too. See the [home station board list](https://github.com/richonguzman/LoRa_APRS_iGate/wiki/Supported-Boards-and-Buying-Links) and the [tracker board list](https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/1000.-Supported-Boards-and-Buying-Links).

## 2.2 Other things you need

- **A USB cable that carries data.** Many cables only charge.
- **A 70 cm antenna** (or dual-band 2 m / 70 cm). Wi-Fi antennas look similar and do **not** work. Check that any antenna in the box is really for 433 MHz.
- **A computer with Chrome or Edge** for loading firmware.
- For phone use: an **Android phone** with [APRSdroid](https://aprsdroid.org/).
- Optional: a battery for a T3 tracker (not included). Check the plug and its polarity before connecting.
- For a car antenna on a T-Deck Plus you may need an adapter cable. Check the connectors on both ends.

**Never transmit without an antenna connected.** Attach it before you apply power.

# Part 3. Build a home station {#home}

The home station runs **CA2RXU's LoRa APRS iGate/Digipeater firmware**. Despite the name, it can be an iGate, a digipeater, or both.

## Step 1. Load the firmware

1. Connect the antenna, then plug the board into your computer.
2. Open the [iGate web flasher](https://richonguzman.github.io/lora-igate-web-flasher/installer.html) in Chrome or Edge.
3. Board: **LoRa32 V2.1/1.6.1 (433MHz)**.
4. Version: **V3.2.4** matches the setting names below. Newer 4.x versions exist and their pages may differ.
5. Type: **First flash or Factory reset**, then install.

Reference: [project page](https://github.com/richonguzman/LoRa_APRS_iGate) and [firmware manual](https://drive.google.com/file/d/1Hff_Szd7ks8RC7_RiV6POxPJlclbO05M/view?usp=sharing).

## Step 2. Open the setup page

1. On first start the board creates its own Wi-Fi network named **`NOCALL-10-AP`**.
2. Join it with the password **`1234567890`**. Your phone may warn that there is no internet; stay connected.
3. Browse to **`192.168.4.1`**.
4. If the network disappears before you connect (the default wait is 10 minutes), power the board off and on.

## Step 3. Choose your style, then enter the settings

First decide what the station should do.

| Style | Result |
|---|---|
| **A. iGate and digipeater** (most people) | What you hear goes to the internet, shows on aprs.fi, and internet users can message radio stations near you |
| **B. Digipeater only** | Everything stays on the radio. Nothing reaches the internet from your station. |

Then go through the page section by section. Values in `<angle brackets>` are yours.

### Station

| Setting | Value | Notes |
|---|---|---|
| Callsign - SSID | `<YOURCALL>-10` | Use another number if you already use -10 |
| Tactical Callsign | blank | |
| Beacon Comment | `LoRa APRS` | Keep it short. It goes out with every beacon. |
| Beacon Path | **A:** `WIDE1-1` **B:** `WIDE1-1,WIDE2-1,RFONLY,NOGATE` | With `RFONLY` or `NOGATE`, your beacon is kept off the internet |
| Symbol | **A:** red diamond with L (`La`) **B:** green star with L (`L#`) | Black diamond with L (`L&`) is a receive-only iGate |
| Latitude / Longitude | `<your position>` | See privacy below |
| Personal Note | anything | Only you see it |
| Send Status at each Boot | off | |

**Privacy:** your position is public. If you do not want your exact address shown, enter a nearby point or use **APRS Position Ambiguity** under Beaconing.

### WiFi Access

| Setting | Value | Notes |
|---|---|---|
| SSID / Passphrase | your home Wi-Fi | **2.4 GHz only** |
| Startup Delay | 0 minutes | Raise it if the board starts before your router after a power cut |

Once it joins your network, reserve its address in your router so it does not change.

### APRS-IS

| Setting | A: iGate | B: Digipeater only |
|---|---|---|
| Enable APRS-IS connection | **on** | off |
| Server / Port | `rotate.aprs2.net` / `14580` | leave as is |
| Passcode | your APRS-IS passcode | not needed |
| Filter | `m/150` | leave as is |
| Gate APRS-IS Messages to RF | on | not used |
| Gate APRS-IS Objects to RF | off | not used |

- The **passcode** is a number calculated from your callsign (without the SSID). Free "APRS passcode generator" tools are easy to find online. Use only your own callsign.
- `m/150` asks the internet side for traffic within 150 km of your station. The firmware default is `m/10`.
- **Gate messages to RF** means your station transmits messages that came from the internet. You are responsible for your station's transmissions.

### Beaconing

| Setting | Value | Notes |
|---|---|---|
| Send beacon via APRS-IS | **A:** on **B:** off | |
| Send beacon via RF | on | |
| Beacon on | Tx frequency | |
| Beacon Interval | `15` minutes | Fixed stations do not need more |
| APRS Position Ambiguity | none, or about 110 m / 1.1 km / 11 km | Blurs your position |
| Send Real-GPS Beacon | off | Only for boards with GPS |

### Black List

Leave blank. It is for callsigns you want ignored.

### Digipeating

| Setting | Value | Notes |
|---|---|---|
| Repeater Mode | **WIDE2 (+WIDE1) Digi** | It starts **OFF**. "WIDE1 (fill-in) Digi" repeats less. If a nearby station already covers your area, ask the group before adding another repeater. |
| Eco Mode | off | For solar sites without Wi-Fi |
| Backup Digipeater Mode | off | An iGate can switch to digipeating if the internet fails |

### LoRa

| Setting | Value |
|---|---|
| Enable LoRa RX / TX | both on |
| Rx and Tx Frequency | `433775000` |
| Rx and Tx Spreading Factor | `12` |
| Rx and Tx Coding Rate | `5` |
| Rx and Tx Signal Bandwidth | `125000` |
| Power | `20` |

### Display, Battery, WX Telemetry

Display: always on, timeout 4, no rotation. Leave battery and weather options off unless you wired a voltage divider or a BME280 / BMP280 sensor.

### Syslog and MQTT

Leave **off** unless you run a computer that collects them (see Part 6).

### TNC (KISS)

| Setting | Value for a new station |
|---|---|
| Enable Serial KISS | off |
| Enable TNC server (port 8001) | off |
| Accept own frames via KISS | off |
| Enable APRS Bridge | off |

### Reboot, Auto AP, OTA, Admin, Remote Management, Time

| Setting | Value | Notes |
|---|---|---|
| Reboot Mode | off | |
| Enable Auto AP | on, 10 minutes | The backup setup network. **Change its password.** |
| OTA username / password | blank | Fill in only for over-the-air updates |
| Web interface authentication | **on** | It starts off. Set your own username and password. |
| Remote Management | no managers | |
| NTP server | `pool.ntp.org` | |
| GMT correction | `-5` winter, `-4` summer | Eastern time. It does not change by itself. |

## Step 4. Save

Save, and the board restarts. The **Backup** page lets you download your configuration. That file contains your passwords in plain text: keep it private and never post it.

## Step 5. Mount it and check it

1. Put the antenna as high as you reasonably can and keep the coax short.
2. Power it from a USB charger.
3. Open its setup page from your home network and look at **Received packets**.
4. Style A: search your station's callsign on [aprs.fi](https://aprs.fi). It should appear after a beacon.

**A quiet log is normal.** LoRa APRS is still thin in New Jersey. That is why we want you on the air.

# Part 4. Build a tracker {#tracker}

The tracker runs **CA2RXU's LoRa APRS Tracker firmware**. Links: [web flasher](https://richonguzman.github.io/lora-tracker-web-flasher/installer.html) · [install guide](https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/01.-Installation-Guide-%23-Guia-de-Instalacion) · [configuration guide](https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/02.-Tracker-Configuration--%23--Configuracion-del-Tracker) · [FAQ](https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/00.-FAQ-(frequently-asked-questions))

The steps below were written using version **V2.4.3.2**. The flasher also offers newer 4.x versions, where names may differ.

## Option A: T3 board plus your Android phone

The T3 has no GPS or keyboard. Your phone supplies the position and the typing; the T3 is the TNC and radio.

### Step 1. Load the firmware

1. Connect the antenna, then plug the board into your computer.
2. In the tracker flasher choose board **LoRa32 V2.1/1.6.1 TNC (433MHz)**. Do not pick the "+ GPS (DIY)" entry unless you wired a GPS module.
3. Choose **First flash or Factory reset** and install.

### Step 2. Configure the tracker

**Read this first.** The setup network opens by itself only after a fresh install. It **closes after 2 minutes** if nobody joins. Once you save, the T3 has no fitted button to reopen it, so check every line before saving.

1. Join Wi-Fi **`LoRaTracker-AP`**, password **`1234567890`**.
2. Browse to **`192.168.4.1`**.
3. Enter these settings:

| Setting | Value | Notes |
|---|---|---|
| Callsign | `<YOURCALL>-9` | Fill **all three** profiles so nothing beacons as `NOCALL` |
| Path | `WIDE1-1,WIDE2-1` | No spaces |
| LoRa frequency | `433775000` | |
| Spreading factor / coding rate / bandwidth | `12` / `5` / `125000` | |
| Disable GPS | **on** | The T3 has no GPS |
| Smart Beacon Active | off | It needs a GPS on the tracker |
| Enable Bluetooth | on | |
| BLE switch | **off** (this selects Bluetooth Classic) | Classic is what these APRSdroid steps use |
| Bluetooth device name | `LoRaAPRSTracker` | You will pick this name in APRSdroid |
| Battery, telemetry, weather sensor | off | |

4. Save and let it restart.

**To change settings later**, either load the firmware again, or add a small push button between **GPIO15** (the pin labeled 15) and **GND** and press it three times. The firmware defines that button, but we have not fitted and tested one. Touching the two pins with a wire put our board into deep sleep, so do not rely on that.

### Step 3. Set up APRSdroid

In APRSdroid open **Preferences** and set:

| Setting | Value |
|---|---|
| Callsign | `<YOURCALL>` |
| SSID | `9` (the same as the tracker) |
| Connection Protocol | **TNC (KISS)** |
| Connection Type | **Bluetooth SPP** |
| Client Mode | **on** |
| TNC Bluetooth Device | **LoRaAPRSTracker**, picked from APRSdroid's own list |
| Digi path | `WIDE1-1,WIDE2-1` |
| Location source | **SmartBeaconing** when moving |
| Comment | short, or blank (the default adds a web address to every beacon) |

- **If pairing fails in Android's Bluetooth settings, skip it** and pick the tracker inside APRSdroid. That worked on a Pixel 7 where Android's own pairing failed without an error.
- The path your phone sends comes from **APRSdroid**, not from the tracker's setting.
- APRSdroid keeps only one set of settings. If you also use it over the internet, you will need to switch these back and forth.

### Step 4. Use it

1. Power the tracker (antenna attached).
2. Tap **Start Tracking**. This opens the Bluetooth connection. Do it **before** sending messages.
3. **Be patient.** The first connection can take several minutes with nothing shown on the phone.
4. Tap **Send Position** to send a beacon right away.
5. To send a message, open **Messages**, start a new one, enter the other station's callsign with its SSID, type and send. Allow a minute or so for the acknowledgement.
6. Tap **Stop Tracking** when you finish.

**Bluetooth does not always reconnect by itself.** After your phone sleeps or goes out of Bluetooth range, check the connection before blaming the antenna.

iPhone users: the firmware also offers BLE with KISS for the aprs.fi app. We have not tested it.

## Option B: T-Deck Plus on its own

> **Not yet tested by us.** These steps come from the firmware's documentation and code.

1. In the tracker flasher choose **T-Deck Plus**, then **First flash or Factory reset**.
2. Set your callsign with its own SSID (for example `-8`) and the radio settings from Part 1.5.
3. It has GPS, so leave **Disable GPS** off. Turn on **Smart Beacon** and choose a profile that matches how you move.
4. Use a 433 MHz antenna. In a car, an antenna on the roof works far better than one inside.
5. Test at home first, then drive and note where your home station stops hearing you.

The T-Deck has a keyboard, so it sends messages without a phone, and its menu can reopen the setup Wi-Fi.

# Part 5. Test from end to end {#test}

1. **Home station beacon.** Wait for one, or restart the home station. Your tracker should log it.
2. **Tracker beacon.** Send a position. The home station's **Received packets** page should show your tracker with its signal numbers.
3. **The repeat.** If digipeating is on, the home station sends your packet again, with its callsign and a `*` in the path.
4. **A message.** Send a short message from the tracker to another station and watch for the acknowledgement.
5. **Read the numbers.** At SF12, packets can decode down to about -20 dB SNR. Near that, you are at the edge.

One message can show twice in a log: once when the station **hears** it and once when it **repeats** it. That is expected.

# Part 6. Optional extras {#extras}

## TNC options on the home station

- **Serial KISS:** the board talks KISS over its USB cable.
- **TNC server (port 8001):** programs on your network can connect to the board. **Anything they send is transmitted**, so turn it on only if you need it.
- **Accept own frames:** normally the station ignores frames using its own callsign, to prevent loops. Turn on only if you send your own frames through KISS on purpose. Do not expect those messages to be passed to the internet by that same station.
- **APRS Bridge:** links the KISS connection to APRS-IS.

## Copies of what your station hears

- **Syslog** sends a text line for each packet, including signal strength and SNR.
- **MQTT** publishes the packet text to a message broker, without the signal numbers.

Both are for people who want to collect data or build their own displays.

## Places to look

- [aprs.fi](https://aprs.fi): shows only what reaches the internet
- [lora-aprs.live](https://lora-aprs.live): maps and logs from stations that send it their syslog
- [lora.ham-radio-op.net](https://lora.ham-radio-op.net): a regional LoRa APRS map
- [jonadams.com/rxt](https://jonadams.com/rxt/): N7UV's view of the Arizona LoRa APRS network

# Part 7. Good habits {#habits}

- Transmit only under your own license, with your callsign. No encryption.
- Beacon sparingly: every 15 minutes from a fixed station, SmartBeaconing when moving.
- Use short paths.
- Put digipeaters high, and coordinate so neighbors do not repeat the same traffic over and over.
- Change every default password.
- Back up your configuration and keep the file private.

# Part 8. Troubleshooting {#trouble}

| Problem | What to check |
|---|---|
| Computer does not see the board | Try another USB cable |
| Flasher does not work | Use Chrome or Edge |
| Board will not join Wi-Fi | 2.4 GHz only; check name and password |
| Nothing is heard | Frequency and SF; a real 70 cm antenna, mounted higher; there may simply be nobody in range |
| Two stations cannot hear each other | Their LoRa settings differ |
| Tracker setup network is gone | It closes after 2 minutes, or after saving. Load the firmware again (T-Deck: use its menu). |
| Phone will not pair | Pick the tracker inside APRSdroid |
| Messages do not leave | Tap **Start Tracking** and check Bluetooth |
| Message sent, no acknowledgement | The other station may be off or too far; check signal numbers |
| Not on aprs.fi | An iGate must hear you, and your path must not contain `NOGATE` or `RFONLY` |
| Log times off by an hour | Change the GMT correction |

Still stuck? Ask on the [LoRa APRS Discord](https://discord.gg/Hr77dhxjK5).

# Part 9. Quick reference and join us {#join}

```
Frequency       433.775 MHz       Spreading factor   12
Bandwidth       125 kHz           Coding rate        4/5
Path            WIDE1-1,WIDE2-1   Fixed beacon       every 15 minutes
Home station    LoRa32 V2.1/1.6.1 (433MHz)
T3 tracker      LoRa32 V2.1/1.6.1 TNC (433MHz)
T-Deck          T-Deck Plus
APRSdroid       TNC (KISS), Bluetooth SPP, Client Mode on
```

We want New Jersey to be busy with LoRa APRS. Put up a home station, add a tracker, and tell us what you hear: who is on the air near you, how far your tracker reaches, and which high spots would make good digipeater sites. Find us on the [contact page](contact.html).

## Questions? Join the discussion {#discord}

If you have questions, or want to be part of LoRa APRS discussions, join the [LoRa APRS Discord](https://discord.gg/Hr77dhxjK5).

## Test your node {#test-node}

Finished the steps? Try your node against **K2GIA-9** in **South Brunswick, NJ**. Send it the message `ping`. When it hears you, it should acknowledge and answer `pong, 73!`

It can only answer when it is switched on and your signal reaches it, directly or through a digipeater.
