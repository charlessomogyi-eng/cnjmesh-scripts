# LoRa APRS in New Jersey: a start guide for hams

Draft for the "LoRa APRS" menu on cnjmesh.me. Written Nov 29 2026 from what we built and tested at K2GIA (home station K2GIA-10, tracker K2GIA-9). Where we have not tested something yet, the text says so.

**The short version.** LoRa APRS is regular APRS (positions and short messages) sent over LoRa radio on 70 cm instead of 2 m AFSK. A board of about $18, an antenna and a USB power source make a complete station. Three roles:

| Role | What it does | Example |
|---|---|---|
| **Home station** (digipeater and/or iGate) | Sits at home, repeats what it hears so the network grows, optionally passes packets to the internet | K2GIA-10 |
| **Tracker** | Beacons your position and sends messages, from a phone or on its own | K2GIA-9, T-Deck Plus |
| **Listener** | Just receives and logs | any iGate with TX off |

You need an amateur license (70 cm is open to Technician and up). Every packet carries your callsign.

---

## Part 1. What you are getting into

### 1.1 APRS in one minute

APRS is a ham radio system for sending small packets: "here is my position", "here is a short text message to W1ABC-9", "here is the weather at my house". Each packet has:

- a **sender** (callsign plus an SSID number, like `K2GIA-9`)
- a **path** telling digipeaters how far to repeat it
- the **payload** (position, message, status, and so on)

On 2 m, APRS uses 144.390 MHz in North America and is nearly 40 years old. It works, but N7UV's LoRa APRS talk (Nov 2026) points out that most stations are weather stations and mobile trackers, that the channel has little capacity for messaging, and that it has no room to grow.

### 1.2 What LoRa changes

LoRa is a spread-spectrum modulation (chirps). The practical effects for APRS:

- **It can decode signals below the noise.** At the settings we use (SF12), a packet decodes down to about **-20 dB signal-to-noise**. Ordinary FM or AFSK needs a signal well above the noise.
- **It is slow on the air at SF12.** At our settings the bit rate is only about 293 bps, and an 80-byte packet takes roughly 3.3 seconds (our calculation from the Semtech formula). One 70 cm channel is shared by everyone, so airtime is the scarce resource and we keep beacons infrequent. Part 1.4 shows how much a lower spreading factor helps.
- **The hardware is cheap.** A LilyGO board with an ESP32 and a LoRa chip is about $18. No separate radio, no TNC, no sound card.
- **It is regular APRS underneath.** The text is the same APRS text. A LoRa APRS iGate can put your packets on aprs.fi, and messages from the internet can come back out over RF.

### 1.3 Why 433.775 MHz

433.775 MHz is the common LoRa APRS frequency in the US and most of the world. It is inside the 70 cm amateur band, so only licensed hams are there. N7UV's deck points out that the 902 to 928 MHz ISM band, where Meshtastic and MeshCore live, is shared with many unlicensed devices and is noisy, while 433.775 is ham-only. His Arizona network (digipeaters on mountains, linked by RF) covers about 90 percent of Arizona's population.

### 1.4 The magic numbers (radio settings)

Every station must use the same radio settings, or they cannot hear each other.

| Setting | Value |
|---|---|
| Frequency (RX and TX) | **433.775 MHz** (written `433775000` in the firmware) |
| Spreading factor | **SF12** |
| Bandwidth | **125 kHz** (`125000`) |
| Coding rate | **4/5** (the iGate page just shows `5`) |
| Transmit power | up to 20 dBm on a T3 (we run 20) |

Read this twice: **a station on SF7 cannot hear a station on SF12.** Arizona and Southern California run a low spreading factor on the same frequency (N7UV says a typical packet there is on the air for about 100 ms), and lora-aprs.org lists SF7 for other regions too. The US and world default, and what New Jersey stations use today, is SF12 / 4/5. (Sources: lora-aprs.org and our own K2GIA-9 and K2GIA-10 tests.)

**After you flash, always open the LoRa settings and check them.** Newer firmware may ship with different defaults. A third-party write-up says V4.0.0 of the iGate firmware changed the transmit defaults to SF9 and CR 4/7, and we have not checked that ourselves.

**Airtime by spreading factor.** N7UV (who runs the Arizona network) pointed out how much this setting matters. These are our numbers from the Semtech formula: 125 kHz bandwidth, coding rate 4/5, an 80-byte packet.

| Setting | Bit rate | Time on air |
|---|---|---|
| SF12 | 293 bps | about 3.3 s |
| SF11 | 537 bps | about 1.8 s |
| SF10 | 977 bps | about 0.86 s |
| SF9 | 1,758 bps | about 0.45 s |
| SF8 | 3,125 bps | about 0.26 s |
| SF7 | 5,469 bps | about 0.14 s |
| *2 m APRS, 1200-baud AFSK, for comparison* | 1,200 bps | about 0.53 s |

- Each step down in spreading factor roughly **halves the airtime**. Transmitting is also the biggest drain on a battery, so lower SF means longer battery life.
- **SF9 at 125 kHz is about the same speed as 2 m AFSK**, a little faster. N7UV says performance there is far better than 1200-baud AFSK.
- The price of a lower SF is sensitivity. The radio chip's datasheet figures are about -7.5 dB signal-to-noise at SF7, -12.5 dB at SF9 and -20 dB at SF12. Shorter packets, but you need a stronger signal.
- **Coding rate:** N7UV says CR differences do not stop two stations from hearing each other as long as bandwidth and spreading factor match. CR 4/5 gives the fastest rate and CR 4/7 the best error correction. CR 4/6 and 4/8 add no extra benefit. (The iGate firmware we checked does not switch to implicit-header mode, which fits that.)

**What we do in New Jersey for now, and where we want to go.** We start on SF12 / CR 4/5 because it is the common default and what the stations we have heard use, and a station on a different SF cannot hear them. While the network is small and we are still finding out who is on the air, being compatible matters more than being efficient. The long-term goal is the Arizona model: agreed settings, short packets, channel activity detection on, and planned digipeater and iGate sites. Moving everyone to a lower SF would be a coordinated change, so we will discuss it with the local operators as the network grows, not one station at a time.

### 1.5 Words you will see

| Word | Plain meaning |
|---|---|
| **SSID** | The number after your callsign. `K2GIA-9` and `K2GIA-10` are two different stations from one license. Convention: -9 mobile, -7 handheld, -10 often an iGate or digipeater. |
| **Beacon** | A packet that says "I am here" (usually your position). |
| **Digipeater** | A station that hears a packet and transmits it again so it travels farther. |
| **iGate** | A station that passes packets between RF and the APRS internet system (APRS-IS). |
| **APRS-IS** | The internet network that collects APRS. aprs.fi shows it. |
| **Path** | Instructions in the packet saying who may repeat it, such as `WIDE1-1,WIDE2-1`. |
| **RFONLY / NOGATE** | Extra path words that tell iGates "do not put this on the internet". |
| **TNC / KISS** | A TNC turns a radio into a data device. KISS is the simple serial/TCP/Bluetooth language used to talk to one. |
| **RSSI / SNR** | Signal strength in dBm, and signal-to-noise in dB. SNR below 0 still decodes on LoRa. |
| **Syslog / MQTT** | Two ways an iGate can copy what it hears to another computer (see Part 6). |

### 1.6 How a packet travels

A tracker sends. A home digipeater hears it and sends it again. The tracker even hears the repeat. Here is what that looked like in our real logs (callsigns and position changed):

```
Tracker sends:     N0CALL-9>APDR16,WIDE1-1,WIDE2-1:=4000.00N/07500.00W$ ...
Digipeater repeats: N0CALL-9>APDR16,N0DIGI-10*,WIDE2-1:=4000.00N/07500.00W$ ...
```

Two things to notice. The digipeater replaced `WIDE1-1` with its own callsign, and the star `*` means "this one has already repeated the packet." In our test the tracker heard K2GIA-10's repeat about 12 seconds after it sent. `APDR16` is the destination code APRSdroid uses; it identifies the software, not a station.

**Use the standard path `WIDE1-1,WIDE2-1`.** Do not invent long paths. Every extra hop is more airtime for everybody.

### 1.7 Why now

LoRa APRS in NJ is still sparse. On Nov 29 K2GIA-10 was logging every packet it heard and, in the hours after, the only station it heard was our own test tracker, although a few other nearby stations were heard over the air in August. Every new home station and tracker makes the network more useful. There is a lot to learn, and learning it is the fun part.

---

## Part 2. What to buy

You need **433 MHz** hardware. The radio chip is built for one band. A 915 or 868 MHz board cannot be changed to 433, so check the frequency before you pay.

### 2.1 Boards we use

| Board | Use it for | Buy |
|---|---|---|
| **LILYGO T3 LoRa32 V1.6.1** (ESP32, first-generation SX127x radio, 0.96" OLED), about $17.80 | Budget home station, or a small tracker that uses your phone for GPS | https://lilygo.cc/products/lora3 (in the **Version** list pick **433 MHz, LILYGO [Q134]**) |
| **Heltec WiFi LoRa 32 V3** (ESP32-S3, newer SX1262 radio, OLED), about $17.90 to $19.90 | A home station with better receive and channel-activity detection. N7UV recommends this family over the T3 | https://heltec.org/project/wifi-lora-32-v3/ (choose the **433 MHz** band option) |
| **LILYGO T-Deck Plus** (keyboard, screen, built-in GPS, 2000 mAh battery), about $70.99 | A standalone mobile tracker and messenger, and a good on-the-road station | https://lilygo.cc/products/t-deck-plus (pick **Frequency: 433 MHz external antenna**; choose the warehouse nearest you) |

Check these before you order:

- When we looked on Nov 29 2026, **both pages showed "Sold out"**, and every T-Deck Plus option was greyed out. LILYGO stock changes often, and the page may be showing a regional listing. The US and Germany warehouses are options on the page. Look again when you are ready to buy.
- The T3's box includes the board, a JST battery cable, one antenna and two header pins. The battery is not included. We did not verify that the supplied antenna is the 433 MHz one, so confirm it before you transmit.
- The T-Deck Plus page lists **two GPS module choices (u-blox and L76K)**. We have not checked which one the tracker firmware likes best.
- **Why the Heltec V3 is on the list.** N7UV points out that the T3 V1.6.1 uses a first-generation SX127x chip, where channel-activity detection (CAD, the LoRa "listen before you talk") works poorly. He recommends boards with the second-generation SX126x chip, like the Heltec V3, which have better sensitivity and more transmit power. The T3 V1.6.1 chip family is confirmed from LILYGO's own pages (SX1276 for 868/915 MHz, SX1278 for 433 MHz, both SX127x); the claim that CAD works poorly on it is N7UV's, not tested by us. The Heltec V3 uses an SX1262 and is on the firmware's supported-board lists, and its listing shows a 433 MHz option, 20 dBm class power and the same price range as the T3. The T-Deck Plus 433 also uses an SX1262, according to a forum post. We have not flashed or compared these boards ourselves yet, and the Heltec choice in the iGate flasher's board list is unchecked.
- Do not buy the T3-S3 or other "T3" variants by mistake. Our guide is for the **T3 LoRa32 V1.6.1** (the firmware's README treats V1.6 and V2.1 as the same board).

### 2.2 Other boards that work

The firmware authors list many more: T-Beam, Heltec V3, RAK4631, QRP Labs LightGateway and others. N7UV says most of Arizona's digipeaters are 1 watt QRP Labs LightGateway Plus units. See the lists:

- iGate/digipeater boards: https://github.com/richonguzman/LoRa_APRS_iGate/wiki/Supported-Boards-and-Buying-Links
- Tracker boards: https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/1000.-Supported-Boards-and-Buying-Links

### 2.3 Things you also need

- **A USB cable that carries data.** Many micro-USB cables only charge. If no serial port shows up on your computer, try another cable. (Our T3 shows up as a `CH9102` serial device.)
- **A 70 cm antenna.** This is the number one mistake: Wi-Fi antennas (2.4 and 5 GHz) are useless on 433 MHz, even when they look similar. A 70 cm or dual-band 2 m/70 cm antenna works. For a fixed station, higher is better.
- **Never transmit without an antenna connected.**
- For the **T-Deck Plus**: the radio antenna jack is U.FL. To use an outdoor or car antenna you need a **U.FL to SMA pigtail**, and the case has a knock-out hole for an external connector. Check the connector gender on both ends.
- A computer with **Chrome or Edge** for flashing (the web flasher does not work in Firefox or Safari).
- A phone (Android for APRSdroid). iPhone users: the tracker firmware describes a BLE connection to the APRS.fi app. We have not tested that.
- Optional: a LiPo battery with a JST 2-pin 1.25 mm connector for the T3, and power for the home station (USB power is fine).

---

## Part 3. Build a home station (the iGate firmware)

The home station runs **CA2RXU's LoRa APRS iGate/Digipeater firmware**. Despite the name it can be a digipeater, an iGate, or both. Ours is a digipeater only (K2GIA-10).

> **Think twice before digipeating at SF12.** N7UV (Arizona) advises against it. Every repeated packet costs the channel another 3 seconds or so, and a quiet band can afford that, which is why K2GIA-10 does it for now. As stations are added the airtime adds up. Repeating is cheap at a low SF (about 0.14 s at SF7) and costly at SF12. If you only want to hear and be heard on the internet, run as an iGate with Repeater Mode **OFF** (Style B below) and leave repeating to a few planned sites.

### Step 1. Flash it

1. Open the web flasher in Chrome or Edge: https://richonguzman.github.io/lora-igate-web-flasher/installer.html
2. Connect the board by USB.
3. Choose your board. For the T3 V1.6.1, pick the LoRa32 V2.1 / 1.6 entry for **433 MHz**. (The firmware's own README says V1.6 is the same as V2.1. We did not re-check the flasher's menu wording today, so read it carefully.)
4. Choose the first-flash option. (The tracker flasher calls it "First flash or Factory reset". We did not re-read the iGate flasher's wording.)
5. The manual covers flashing and setup: https://drive.google.com/file/d/1Hff_Szd7ks8RC7_RiV6POxPJlclbO05M/view?usp=sharing
6. Project page and source: https://github.com/richonguzman/LoRa_APRS_iGate

### Step 2. Open the setup page

On first boot, with no Wi-Fi configured, the board makes its own Wi-Fi network.

- Network name: your callsign with a `-AP` ending (for example `K2GIA-10-AP`).
- Password: the firmware default is `1234567890`. Change it in the settings.
- Open a browser to the board's address. The standard ESP32 access-point address is `192.168.4.1`, and the OLED or the manual will confirm it.

After your Wi-Fi works, the board gets an address from your router. Reserve that address in your router so it does not change.

### Step 3. Enter the settings

Below is every section of the setup page, with the values K2GIA-10 runs (firmware 3.2.4). Values in angle brackets are yours. Passwords and exact position are left out on purpose.

#### Station

| Setting | Value | Notes |
|---|---|---|
| Callsign - SSID | `<YOURCALL>-10` | Your callsign plus SSID. Pick an SSID nobody else uses with your callsign. |
| Tactical Callsign | blank | |
| Beacon Comment | `LoRa APRS` | Short is better. It is sent with every beacon. |
| Beacon Path | `WIDE1-1,WIDE2-1,RFONLY,NOGATE` | Digipeater-only station. For an iGate station see the next table. |
| Symbol | Green star with L (`L#`, "Digipeater") | Other choices on the page: red diamond with L (`La`, RX+TX iGate), black diamond with L (`L&`, RX-only iGate), blue circle (`L_`, weather station). |
| Latitude / Longitude | `<your position>` | See the privacy note below. |
| Personal Note | anything | Only you see it in the web page. |
| Send Status at each Boot | off | |

**Privacy.** Your beacon tells the world where the station is. If you do not want your exact address public, use a nearby point or set **APRS Position Ambiguity** (below) to blur it. K2GIA-10's beacon is a town-level position.

#### WiFi Access

| Setting | Value | Notes |
|---|---|---|
| SSID / Passphrase | your home Wi-Fi | **2.4 GHz only.** The ESP32 cannot join 5 GHz. |
| Startup Delay | 0 minutes | Raise it if the board boots before your router is ready. |

#### APRS-IS

Pick a style first.

| | A. Digipeater only (what K2GIA-10 does) | B. Digipeater plus iGate |
|---|---|---|
| Enable APRS-IS connection | **off** | **on** |
| Server / Port | `rotate.aprs2.net` / `14580` | same |
| Passcode | not needed | your APRS-IS passcode (made from your callsign; the manual and aprs.fi explain how) |
| Filter | `m/175` | `m/175` is what K2GIA-10 has stored (changed from `m/150` on Dec 4 2026). It limits what the internet sends to you to a 175 km (about 109 mile) range around the station. |
| Gate APRS-IS Messages to RF | on | on |
| Gate APRS-IS Objects to RF | off | off |
| Beacon path | keep `RFONLY,NOGATE` | **remove `RFONLY,NOGATE`** or your own beacon will never reach the internet |
| Send beacon via APRS-IS | off | on |

Style A means your station stays on the air only, and nothing reaches the internet. We chose it on Aug 28 so the local network would grow first. Style B puts what you hear on aprs.fi and lets internet users message RF stations. Both are fine. If you turn iGate on, tell your neighbours.

#### Beaconing

| Setting | Value | Notes |
|---|---|---|
| Send beacon via RF | on | |
| Beacon on | Tx frequency | |
| Beacon Interval | `15` minutes | Fixed stations do not need more. Every beacon takes about 3 seconds of shared airtime. |
| APRS Position Ambiguity | No ambiguity | Options: ~110 m, ~1.1 km, ~11 km. Pick one to blur your position. |
| Send Real-GPS Beacon | off | Only for boards with GPS. |

#### Black List

Leave blank. It is a list of callsigns you want the station to ignore.

#### Digipeating

| Setting | Value | Notes |
|---|---|---|
| Repeater Mode | **WIDE2 (+WIDE1) Digi** | The other choices are OFF and "WIDE1 (fill-in) Digi". Use OFF if you only want to be an iGate (see the caution above). |
| Eco Mode | off (normal mode) | Eco is for solar sites without Wi-Fi. |
| Backup Digipeater Mode | off | For iGates: if the internet fails, switch to digipeating. |

#### LoRa

| Setting | Value |
|---|---|
| Enable LoRa RX / TX | both on |
| Rx and Tx Frequency | `433775000` Hz |
| Rx and Tx Spreading Factor | `12` |
| Rx and Tx Coding Rate | `5` |
| Rx and Tx Signal Bandwidth | `125000` (125 kHz) |
| Power | `20` |

**CAD (channel activity detection).** N7UV recommends turning it on whatever network you build. It is the LoRa version of listening before you transmit, so your packets collide less often. CA2RXU's iGate firmware added CAD in **V4.0.0** (16 Aug 2026, listed on the project's releases page), with a 10-second CAD timeout added in V4.0.2; V4.0.4 (14 Oct 2026) was the newest we found. Firmware 3.2.4 has no CAD setting: we checked its source and the live LoRa page of K2GIA-10 (Dec 2 2026), and there is no CAD checkbox. We then updated K2GIA-10 to V4.0.4 with the web flasher (Chrome, "Update Firmware without losing configuration"): all settings were kept, and the LoRa section now has an "Enable CAD" switch that was already on. So check the LoRa section of the version you flash and turn CAD on if you see it; if you do not see it, you are on an older version. Before updating, download a backup of your settings and check Repeater Mode afterwards. On the first-generation SX127x chip in the T3, N7UV says CAD works poorly. Independent sources partly back this up (checked Dec 2 2026): a vendor comparison guide lists SX1276 CAD as preamble detection only and SX1262 as full-packet detection (nicerf.com chip comparison), and an academic test (Gaillard and Pham, "Collision Avoidance in Dense LoRa Networks") found SX1276 CAD stable only to about 400 m versus about 1.3 km for the SX1262 in their setup. So it works at short range and is weaker than on SX126x, and CAD in general cannot see weak signals (a hidden station can still collide). We have not measured it on our own boards.

#### Display, Battery, WX Telemetry

Display: always on, timeout 4, no rotation. Battery and weather: everything off unless you wired a voltage divider or a BME280/BMP280 sensor.

#### Syslog and MQTT (optional)

Leave **off** unless you run a computer that collects them (Part 6). K2GIA-10 sends both to a Raspberry Pi on the home network.

#### TNC (KISS)

| Setting | K2GIA-10 | New station |
|---|---|---|
| Enable Serial KISS | on | off unless you need it |
| Enable TNC server (port 8001) | on | **off** |
| Accept own frames via KISS | on | off |
| Enable APRS Bridge | off | off |

Important: **anything sent to the TNC server on port 8001 is transmitted over the air.** Anyone on your home network who connects to that port can make your station transmit.

#### Reboot, WiFi Auto AP, OTA, Admin, Remote Management, NTP

| Setting | Value | Notes |
|---|---|---|
| Reboot Mode | off | |
| Enable Auto AP | on, timeout 10 minutes | The fallback setup network. **Change its password.** |
| OTA username/password | blank | Fill in if you use over-the-air updates. |
| Web interface authentication | **on** | Set your own username and password. |
| Remote Management | no managers, RF only | |
| NTP server | `pool.ntp.org` | |
| GMT Time Correction | `-5` in winter, `-4` in summer | Eastern time. It does not change by itself. K2GIA-10 is still on -4 and needs updating. |

**Save, and the board reboots.** On the "Backup" page you can download the whole configuration. That file contains your passwords in plain text, so keep it private. Never post it.

### Step 4. Mount it and power it

- The antenna matters more than the board. Higher is better. A 70 cm or dual-band antenna on a roof works well. Keep the coax short.
- Power: USB from a charger or a powered hub, or battery plus solar for a remote site.
- Attach the antenna **before** you power the board up. Never transmit into an open antenna port.

### Step 5. Is it alive?

- The OLED shows recent activity.
- The web page has a **Received packets** list. This is the supported way to watch it. Do not attach a serial monitor such as `screen` to the board's USB port.
- The board beacons every 15 minutes. If you have a tracker, send a beacon and see whether the home station logs it.

**If nothing is heard, that is normal for now.** Our own K2GIA-10 hears few stations. A quiet log does not mean something is broken; it means we need more stations.

---

## Part 4. Build a tracker

The tracker uses **CA2RXU's LoRa APRS Tracker firmware**: https://github.com/richonguzman/LoRa_APRS_Tracker

- Web flasher (Chrome or Edge): https://richonguzman.github.io/lora-tracker-web-flasher/installer.html
- Install guide: https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/01.-Installation-Guide-%23-Guia-de-Instalacion
- Config guide: https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/02.-Tracker-Configuration--%23--Configuracion-del-Tracker
- FAQ: https://github.com/richonguzman/LoRa_APRS_Tracker/wiki/00.-FAQ-(frequently-asked-questions)

Choose the **firmware version** in the flasher. On Nov 29 it offered V4.0.2 (Nov 26 2026) as the newest. Our K2GIA-9 runs V2.4.3.2 and everything below was tested on that, so setting names in V4 may differ a little.

### Option A. T3 board plus your Android phone (what K2GIA-9 does)

The T3 has no GPS. The phone provides the position and builds the packets, and the T3 is just a radio the phone talks to over Bluetooth. This is the cheapest way in.

**Flash.** In the tracker flasher, under *Board*, choose **LoRa32 V2.1/1.6.1 TNC (433MHz)** and flash "First flash or Factory reset". Do *not* choose the "+ GPS (DIY)" entry, which expects GPS hardware. If you later wire a GPS module, that entry is the one to use.

**Settings** (the first boot opens a Wi-Fi network called `LoRaTracker-AP`; connect to it and open the setup page):

| Setting | Value | Notes |
|---|---|---|
| Callsign | `<YOURCALL>-9` | There are three profile slots. Fill **all three** with your callsign, so nothing ever beacons as `NOCALL`. |
| Path | `WIDE1-1,WIDE2-1` | No spaces. |
| LoRa frequency | `433775000` | |
| Spreading factor / coding rate / bandwidth | `12` / `5` (4/5) / `125000` | |
| Disable GPS | **on** | The T3 has no GPS. |
| Smart Beacon Active | off | The tracker's own smart beaconing needs its own GPS speed, which this board does not have. It falls back to 15 minute beacons. (APRSdroid has its own SmartBeaconing on the phone, see below.) |
| Enable Bluetooth | on | |
| Bluetooth type | **Classic** (not BLE) | Classic is for Android with APRSdroid. |
| Bluetooth device name | `LoRaAPRSTracker` | You pick this name in APRSdroid later. |
| Battery, telemetry, BME | off | |

**The config button problem.** The tracker's setup network only opens by itself on the first boot after flashing. To get back in later you triple-press a user button, and the T3 V1.6.1 does not have one fitted. Without it, any change means flashing again. Fix: solder a small momentary switch between pad **IO15** and any **GND** (the firmware source defines the user button as GPIO15). Do it before you need it. We tried briefly touching the two pads with a wire as a stand-in and the board went into deep sleep instead, so do not rely on that trick.

### Option B. APRSdroid on your phone

APRSdroid is the Android app that builds APRS packets: https://aprsdroid.org/ (it adds its own comment, a link back to that site, to beacons unless you change it).

**One-time setup**

1. In APRSdroid, open **Preferences**. Enter your **callsign** and the **SSID** to match the tracker (K2GIA uses 9).
2. Under **Connection Preferences**:
   - **Connection Protocol**: **TNC (KISS)**
   - **Connection Type**: **Bluetooth SPP**
   - **Client Mode**: **on** (APRSdroid makes the connection)
   - **TNC Bluetooth Device**: tap it and pick **LoRaAPRSTracker** from APRSdroid's own list. **Do not pair it in Android's Bluetooth settings first.** On our Pixel 7 that pairing failed with no error, and picking the device inside APRSdroid worked.
3. Set the path to `WIDE1-1,WIDE2-1`.
4. **Location Source**: **SmartBeaconing** is a good choice when you are moving. It beacons more often at speed and less when you stop.
5. Look at the **Comment** field. The default adds the app's web address to every beacon, which makes each packet longer on the air. Replace it with something short or blank it.

**Every time you use it**

1. Power on the tracker. Give it a moment.
2. In APRSdroid, tap **Start Tracking**. This starts the Bluetooth connection. Tap it **before** you send messages: in our tests with APRSdroid in internet mode, messages sat in the sent list looking delivered and never went out until tracking was on.
3. **Be patient.** The first connection took several minutes and the phone showed nothing at all, no toast and no status change. We got a `Client connected` line in the board's serial log and nothing in the app. Do not assume it failed.
4. To check it right away, use **Send Position**. It forces one beacon instead of waiting for the timer.
5. To send a message, open the **Messages** screen, start a new message, enter the station's callsign and SSID (for example `K2GIA-10`), type, send. Each leg takes several seconds on the air at SF12, so allow a minute or so for the acknowledgement to come back.
6. Tap **Stop Tracking** when finished.

**Things to know**

- **Bluetooth Classic does not reconnect by itself.** Once it drops (phone asleep, out of range), it stays dropped until you start tracking again. This once looked like a range problem in our logs and was not. Check that Bluetooth is connected before you blame the antenna.
- APRSdroid keeps **one set of settings**. If you also use it in internet (APRS-IS) mode, switching to the tracker overwrites those, and switching back means re-entering them.
- The position in your packets comes from the **phone's GPS**.

### Option C. T-Deck Plus as a standalone mobile station

> **Status: not yet tested by us.** Our T-Deck Plus was still on its way when this was written. The steps below come from the firmware's documentation. We will update this section after we test it.

The T-Deck Plus has a keyboard, a screen, built-in GPS and a battery, so it does not need a phone.

1. Flash with the tracker web flasher and choose **T-Deck Plus** in the board list.
2. Use the same radio settings as Part 1.4 and a **different SSID** from your home station. We plan to use `-8` for ours (`-9` is already our T3 tracker). The usual convention is -9 for your main mobile and -8 for a second one.
3. GPS is built in, so leave **Disable GPS** off and use **Smart Beacon** with the "car" profile for driving.
4. Antenna: use a 433 MHz antenna on the U.FL jack. For the car, a 70 cm or dual-band magnetic mount on the roof plus a U.FL to SMA pigtail works far better than anything inside the case.
5. The firmware can also offer BLE with KISS. A New York group confirmed that the Ramble app works with LoRa APRS when the tracker is in TNC mode (we have not tried it).
6. Test at home first. Send a beacon and watch your home station hear it and repeat it. Then drive and note where it stops getting through.

---

## Part 5. Test it end to end

You have a home station and a tracker. Run these in order.

1. **Home station beacons.** Wait for it, or reboot it. Check the tracker's screen or log for it.
2. **Tracker beacon.** In APRSdroid tap **Send Position**. On the home station's **Received packets** page you should see your tracker's callsign, with the signal strength.
3. **The repeat.** The home station should send it again. The path will now include `<HOME-CALL>*`. The tracker may hear the repeat a few seconds later.
4. **A message.** Send a short message from the tracker to the home station. You should see an acknowledgement come back. In our test, messages from K2GIA-9 to K2GIA-10 worked.
5. **Read the numbers.** The log gives **RSSI** (signal strength; higher, meaning closer to 0, is stronger) and **SNR** (signal compared to noise). At SF12, anything above about -20 dB SNR can decode. If your SNR is near that, you are at the edge.

### Reading logs: "Received" and "Sent/Relayed"

Our Discord relay posts every message a station handles. One message may appear twice:

- **Received**: the home station *heard* it.
- **Sent/Relayed**: the home station *transmitted* it, either repeating someone else's packet or sending its own message.

So a message you send to your own home station, and which it repeats, shows up as Received and then Sent/Relayed. That is expected.

One more oddity on firmware 3.2.4: in "sent" log lines the first three characters of the sender's callsign are cut off (`K2GIA-9` becomes `IA-9`). It is a logging quirk, not a radio problem.

---

## Part 6. Optional extras, explained

### The TNC options on the setup page

- **Serial KISS (USB)**: the board talks KISS over its USB cable to a computer.
- **TNC server (TCP 8001)**: the board opens port 8001 on your network, and programs can send it KISS frames. Everything sent is **transmitted**.
- **Accept own frames**: a safety rule. Normally the iGate ignores frames that claim its own callsign (to stop loops). Turn this on only if you inject your own frames on purpose.
- **APRS Bridge**: links the KISS side to APRS-IS. Off by default.

### Syslog vs MQTT: two copies of what your station hears

Both are optional ways to copy the packets to another computer.

- **Syslog** sends a text line for every packet, including **signal strength, SNR, frequency error**, and for positions the **distance**. It sends the lines to one address and port over UDP (we use 1514).
- **MQTT** publishes the **packet text only**, without the signal numbers, to a message broker. It does **not** include your own transmissions.

Together they give the full picture. Our dashboard (below) joins them.

### Our dashboard

We wrote a small web dashboard that reads both feeds and shows a map, a packet list and statistics for one station. It lives in the `lora-aprs-dashboard/` folder of our public repository: https://github.com/charlessomogyi-eng/cnjmesh-scripts/tree/main/lora-aprs-dashboard . It runs on a Raspberry Pi on the home network and is for the owner's own use.

### Where else to look

- **lora-aprs.live**: map and logs from iGates that send their syslog to it.
- **lora.ham-radio-op.net**: a map of LoRa APRS stations in our region (from Innismir/N1WBV).
- **jonadams.com/rxt**: N7UV's RXT network dashboard, the model for what we are building.
- **lora-aprs.org**: settings and capacity information. Treat it as a secondary source and check numbers against the firmware.
- **aprs.fi**: shows only what reaches APRS-IS. Stations on RF only will not be there.

---

## Part 7. Good habits

- **Licensed operators only.** Your callsign must be in your beacon. No encryption.
- **Beacon sparingly.** Fixed stations: every 15 minutes. Moving stations: SmartBeaconing. A packet takes a few seconds on a shared channel.
- **Standard path only**: `WIDE1-1,WIDE2-1`.
- **Fixed stations that you do not want on the internet**: add `RFONLY,NOGATE` to the path.
- **Pick digipeater sites with care.** Higher is better, but every repeat costs the airtime again (about 3 seconds each at SF12), and several digipeaters in one area repeat each other's traffic.
- **Turn on CAD** (channel activity detection) if your firmware offers it. CA2RXU iGate V4.0.0 and later do; 3.2.4 does not.
- **Back up your configuration** and keep the file private.
- **Change the default passwords** (setup Wi-Fi, web page, OTA).

---

## Part 8. Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| Computer does not see the board | Charge-only USB cable. Try another cable. |
| Flasher does not work | Use Chrome or Edge. |
| Board will not join Wi-Fi | It is 2.4 GHz only. Check the SSID and password. It falls back to its own `-AP` network. |
| Home station hears nothing | Wrong frequency or SF. Antenna not 70 cm. Antenna low or indoors. Or simply nobody is near. |
| Two stations cannot hear each other | Different spreading factor or coding rate. |
| Can no longer open the tracker setup | No button on T3. Reflash, or fit a button on IO15. |
| Phone will not pair | Do not pair in Android settings. Pick the device inside APRSdroid. |
| Phone says nothing for minutes | Normal. Watch the board's serial log for `Client connected`. |
| Messages not leaving | Tap **Start Tracking**. Check that Bluetooth is still connected. |
| Message arrives but no ack | Home station may not hear the tracker well. Check RSSI and SNR. |
| Time on logs is wrong by an hour | Fix the GMT correction (`-5` winter, `-4` summer). |

---

## Part 9. Join us

We want New Jersey to be as busy with LoRa APRS as Arizona is. The path is simple: put up a home station, then a tracker, then tell us what you hear. Email, Discord and the cnjmesh.me contact details go here: `[add links]`.

Questions we would love to hear answered by your logs: who is on the air near you, how far does a tracker reach from your roof, and which spots in New Jersey would make good digipeater sites.

---

## Quick reference card

```
Frequency      433.775 MHz     Spreading factor  12
Bandwidth      125 kHz         Coding rate       4/5
Path           WIDE1-1,WIDE2-1 Beacon (fixed)    every 15 minutes
Digipeater     WIDE2 (+WIDE1)  Power (T3)        20 dBm
Airtime, 80 B  SF12 3.3 s   SF9 0.45 s   SF7 0.14 s   (2 m AFSK 0.53 s)
iGate flash    richonguzman.github.io/lora-igate-web-flasher/installer.html
Tracker flash  richonguzman.github.io/lora-tracker-web-flasher/installer.html
Tracker board  T3: "LoRa32 V2.1/1.6.1 TNC (433MHz)"    T-Deck: "T-Deck Plus"
APRSdroid      TNC (KISS), Bluetooth SPP, Client Mode on, pick the device inside the app
Buy            https://lilygo.cc/products/lora3  (433 MHz, LILYGO [Q134])
               https://lilygo.cc/products/t-deck-plus  (433 MHz external antenna)
```

---

## Notes for the editor (delete before publishing)

Checked on Nov 29 2026:
- K2GIA-10 values are from its configuration backup file (passwords, home Wi-Fi name and exact position left out).
- Product pages and variants are from lilygo.cc on that date. **Both showed "Sold out".** Prices were $17.80 (T3) and $70.99 (T-Deck Plus).
- The tracker flasher's board names and versions were read from the page. The setup values for the tracker are what K2GIA-9 runs.
- Setup-page labels and the Digipeater mode list are from the iGate 3.2.4 source.

Not verified, so double-check before publishing:
- The **iGate web flasher page** would not load for us (a fetch needed an approval that was not given). The board name to pick in it is taken from the firmware README, not from the flasher.
- The setup page address `192.168.4.1` is the standard ESP32 access-point address. It is not stated in the iGate source we have.
- The T3's supplied antenna band, and which T-Deck GPS module the tracker firmware prefers.
- Whether the iGate V4.x settings pages match 3.2.4, and the claim that V4.0.0 changed the defaults to SF9 / CR 4/7 (third-party).
- The Part 4C T-Deck Plus steps are untested.
- The claim that the Ramble app works through the tracker in TNC mode comes from a New York mesh member.
- N7UV's Arizona coverage numbers are from his Nov 23 2026 slide deck.
- The lora-aprs.org numbers (default settings, SF7 regions) were read through a page summarizer, not the page itself.
- The T-Deck SSID `-8` is a recommendation. Charlie has not confirmed it.
- Feedback from N7UV on Nov 30 shaped Parts 1.4, 2 and 3. We recomputed his bit-rate and airtime numbers ourselves (SF12 293 bps, 80-byte packet 3.3 s at SF12, 0.45 s at SF9). The sensitivity figures (-7.5, -12.5, -20 dB) are the standard Semtech datasheet values.
- From N7UV, not independently verified by us: CAD works poorly on the first-generation SX127x chip, CA2RXU's firmware enables CAD by default, CR 4/6 and 4/8 add nothing, and a typical packet in Arizona and Southern California is about 100 ms on the air. We found no CAD setting in the 3.2.4 iGate source or on K2GIA-10's live LoRa page, and the releases page lists CAD from V4.0.0, so the "on by default" claim can only apply to V4.x. The F4MLV digipeater firmware N7UV mentioned could not be found in searches.
- Heltec V3 433 MHz: the heltec.org listing and Meshtastic's device page both show a 433 MHz option. We did not check current stock, and one heltec.org table lists only 470-510 and 863-928 MHz, so confirm the 433 option when ordering.
- Placeholders to fill: Discord and contact links (Part 9).
- Check for any aprs.fi/APRS-IS passcode wording you would rather leave out.
