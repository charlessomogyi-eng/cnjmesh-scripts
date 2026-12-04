# K2GIA-10 web console: every menu and field

> **Dec 2 2026: K2GIA-10 now runs V4.0.4.** This reference was written for 3.2.4 and its menus differ from the new V4 page (left menu: Station, Beaconing, Connectivity, APRS-IS, Digipeater, Remote Management, Black List, LoRa, Services, Hardware, WX Telemetry, Administration, About / Info). Field values carried over; the LoRa section now has an Enable CAD switch (on). Re-check this file against the V4 pages before relying on field names.

The settings page of K2GIA-10 (CA2RXU LoRa iGate firmware 3.2.4, open `http://10.0.0.74`). Written Nov 30 2026 so nobody has to guess or re-send screenshots. Ask about any section by its name here.

**Where this came from**
- Labels, options, ranges and the "note" text come from the firmware's own web page (`index.html` and `script.js` of release 3.2.4, kept under `tests/harness/.upstream/fw324/data_embed/`).
- The "Backup value" column comes from Charlie's configuration backup file (Backup > Download Conf.). **That backup was taken before the Nov 30 changes**, so it differs from the live board in the places listed in "Changed since the backup" at the end.
- Screenshots of the live page seen Nov 30 confirmed the Station, APRS-IS, Beaconing and Received packets sections look as described.
- No passwords, passcodes, usernames or Wi-Fi details are recorded here (this repo is public). Where a value is secret the table says "not recorded".

**How the page behaves**
- One long page. **Save** (green button, top right) writes every section at once and **reboots the board** (about a minute). Nothing applies until you Save.
- Some fields are greyed out until their on/off box is ticked. APRS-IS server, port, passcode, filter and the two "Gate" boxes are greyed out while "Enable APRS-IS connection" is off.
- The JSON key is the name used in the backup file. If you edit a backup by hand, use these keys.

---

## Top menu

| Item | What it does |
|---|---|
| **Configuration** | The settings page described below. |
| **Update OTA** | Firmware upload page (`/update`). If OTA username and password are set, it asks for them. |
| **Backup > Download Conf.** | Saves the current settings as a JSON file. Contains passwords in plain text, so never put it in the repo. |
| **Backup > Restore Conf.** | Loads a JSON file back. Overwrites everything on the page, so a stale backup undoes recent changes. |
| **Device > Reboot** | Reboots the board (no save). |
| **Received packets** | The last 10 packets the radio received (see next section). |
| **Save** | Saves all settings and reboots. |

## Received packets page

- Title "Last 10 received packets list". Columns: **Time, Frame, RSSI, SNR**.
- Refreshes by itself every 15 seconds.
- Shows what the radio **received** only. It does not list packets the board sent or repeated.
- The time is the NTP time plus the GMT offset in the NTP section, so a wrong offset shows a wrong hour here.
- Example seen Nov 30: `K2GIA-9>APDR16,WIDE1-1,WIDE2-1:=...` at RSSI -58, SNR 9.

---

## Station

Page note: "Add your Ham callsign and SSID. You can leave a comment describing your station. In the bottom there is a field for personal note that can only be seen in WEB GUI."

| Label | JSON key | Type / options | Backup value | Notes |
|---|---|---|---|---|
| Callsign - SSID | `callsign` | text | `K2GIA-10` | |
| Tactical Callsign | `tacticalCallsign` | text | empty | |
| Beacon Comment | `beacon.comment` | text | `LoRa APRS` | Sent with every beacon. |
| Beacon Path | `beacon.path` | text | `WIDE1-1,WIDE2-1,RFONLY,NOGATE` | `RFONLY,NOGATE` tells iGates not to put the beacon on the internet. Removed Nov 30. |
| Symbol | `beacon.overlay` + `beacon.symbol` (hidden) | list, 4 choices | `L` + `#` | `L#` Green Star with L - Digipeater; `L_` Blue Circle with L - Station with Wx Data; `L&` Black Diamond with L - Rx (only) iGate; `La` Red Diamond with L - Rx+Tx iGate. |
| Latitude | `beacon.latitude` | text | `40.411` | Town-level position, not the house. |
| Longitude | `beacon.longitude` | text | `-74.581` | Same. |
| Personal Note | `personalNote` | text | `Home Lora APRS Station` | Only visible on this page, never sent. |
| Send Status at each Boot | `beacon.statusActive` | checkbox | off | |
| Status | `beacon.statusPacket` | text | empty | The status text sent at boot when the box above is on. |

## WiFi Access

Page note: "Add all Wi-Fi Networks intended to be used."

| Label | JSON key | Type | Backup value | Notes |
|---|---|---|---|---|
| (network list) | `wifi.AP` | list of rows | 1 network | Each row has **SSID** and **Passphrase** and a delete button. Not recorded here. |
| Add network | button | | | Adds a blank SSID/Passphrase row. |
| Startup Delay | `other.startupDelay` | number 0 to 5, minutes | `0` | "To allow router/modem to start WiFiAP before connection." |

The board only does 2.4 GHz Wi-Fi.

## APRS-IS

Page note: "Enter you APRS-IS server and credentials." (sic)

| Label | JSON key | Type / range | Backup value | Notes |
|---|---|---|---|---|
| Enable APRS-IS connection | `aprs_is.active` | checkbox | **off** | Master switch. Turned on Nov 30. |
| Gate APRS-IS Messages to RF | `aprs_is.messagesToRF` | checkbox | on | Needs a valid passcode. An internet message is sent out over LoRa only if its addressee was heard on RF. Messages addressed to K2GIA-10 itself are treated as queries (see "Message queries" below). |
| Gate APRS-IS Objects to RF | `aprs_is.objectsToRF` | checkbox | off | |
| Server | `aprs_is.server` | text | `rotate.aprs2.net` | Each new connection can land on a different server. |
| Port | `aprs_is.port` | text | `14580` | |
| Passcode | `aprs_is.passcode` | text | not recorded | Standard APRS-IS passcode for the base callsign (K2GIA). |
| Filter | `aprs_is.filter` | text | `m/175` | Limits what the internet sends back: stations within 175 km (about 109 miles) of this station. `m` is "My Range", centered on the iGate's own last beacon position; all APRS-IS filter distances are km. Changed from `m/150` on Dec 4 2026 so the circle reaches Cape May from South Brunswick (169 km). |

## Beaconing

Page note: "Set APRS beacon attributes."

| Label | JSON key | Type / range | Backup value | Notes |
|---|---|---|---|---|
| Send beacon via APRS-IS | `beacon.sendViaAPRSIS` | checkbox | off | Default off. Turned on Nov 30; confirmed on in the V4 page Dec 4 2026 (beacon every 15 min, "~110 m forced Ambiguity", via RF also on). This is what gives the `m/` APRS-IS filter its center. |
| Send beacon via RF | `beacon.sendViaRF` | checkbox | on | |
| Send beacon now | button | | | Sends one beacon at once. Page text: ignored if APRS-IS and LoRa TX are both disabled. |
| (Select LoRa Beacon Frequency) | `beacon.beaconFreq` | list | `1` | `0` = Beacon on Rx Freq, `1` = Beacon on Tx Freq. |
| Beacon Interval | `beacon.interval` | number, minimum 10, minutes | `15` | |
| APRS Position Ambiguity | `beacon.ambiguityLevel` | list | `0` (backup); **`1` seen on the live page Nov 30** | `0` No Ambiguity; `1` ~110 m forced; `2` ~1.1 km forced; `3` ~11 km forced. |
| Send Real-GPS Beacon | `beacon.gpsActive` | checkbox | off | "Only for boards with GPS modules." This board has none. |

## Black List

Page note: "Add Callsigns with space between them to Blacklist (* wildcard allowed)."

| Label | JSON key | Backup value | Notes |
|---|---|---|---|
| Blacklist | `blacklist` | empty | Stations listed here are ignored. |

## Digipeating

Page note: "Define the Digipeater mode."

| Label | JSON key | Options | Backup value | Notes |
|---|---|---|---|---|
| Repeater Mode | `digi.mode` | `0` OFF; `2` WIDE1 (fill-in) Digi; `3` WIDE2 (+WIDE1) Digi | `3` | `3` is what K2GIA-10 runs. |
| Eco Mode | `digi.ecoMode` | `0` OFF (Normal Mode - WiFiAP and Serial Output enabled); `1` Ultra Eco Mode (Sleep till Packet Rx; WiFiAP/WebUI and Display disabled); `2` OFF (Normal Mode - WiFiAP disabled but Serial Output still enabled) | `0` | Page note: needs digipeating on and APRS-IS **off**. **Do not pick `1` or `2` on this board: the web page and Wi-Fi go away.** |
| Backup Digipeater Mode | `digi.backupDigiMode` | checkbox | off | Page text: if Wi-Fi or the server connection is lost in iGate-only mode, the device switches to Digipeater mode (WIDE1-1) and retries the connection every 15 minutes. |

## LoRa

Page note: "Config LoRa APRS Xmitting settings."

| Label | JSON key | Type / options | Backup value | Notes |
|---|---|---|---|---|
| Enable LoRa RX | `lora.rxActive` | checkbox | on | |
| Enable LoRa TX | `lora.txActive` | checkbox | on | |
| Rx Frequency | `lora.rxFreq` | text, Hz | `433775000` | |
| Tx Frequency | `lora.txFreq` | text, Hz | `433775000` | A hidden `lora.iGateFreq` field also exists. |
| Rx Spreading Factor | `lora.rxSpreadingFactor` | `5` to `12` | `12` | SF5 lowest battery use, SF12 highest sensitivity (page text). |
| Tx Spreading Factor | `lora.txSpreadingFactor` | `5` to `12` | `12` | |
| Rx Coding Rate | `lora.rxCodingRate4` | `5`, `6`, `7`, `8` (meaning 4/5 to 4/8) | `5` | |
| Tx Coding Rate | `lora.txCodingRate4` | `5` to `8` | `5` | |
| Rx Signal Bandwidth | `lora.rxSignalBandwidth` | 62.5, 125, 250, 500 kHz (stored in Hz) | `125000` | |
| Tx Signal Bandwidth | `lora.txSignalBandwidth` | same | `125000` | |
| Power | `lora.power` | number 0 to 20, dBm | `20` | |

Rx and Tx are set separately. Keep them identical unless there is a plan. There is **no CAD (listen before talk) setting** anywhere on this page in 3.2.4. Confirmed on the live page (Dec 2 2026): Enable LoRa RX/TX on, 433775000 Hz, SF12, CR 5, BW 125 kHz, power 20 dBm, no CAD checkbox. CAD arrived in CA2RXU V4.0.0. The 3.2.4 page does not show a firmware version number; the syslog header (`CA2RXU_LoRa_iGate_3.2.4`) does.

## Display

Page note: "OLED screen configuration."

| Label | JSON key | Type / range | Backup value | Notes |
|---|---|---|---|---|
| Always On | `display.alwaysOn` | checkbox | on | |
| Turn 180º | `display.turn180` | checkbox | off | |
| Display Timeout | `display.timeout` | seconds, minimum 2 | `4` | Only used when Always On is off. |
| Remember Station Time | `other.rememberStationTime` | number, minimum 1, minutes | `30` | The "recently heard" window. The `?APRSL` query answers with the stations heard in this many minutes. |

## Battery

Page note: "Battery Monitor & Health. Max Voltage on input pin is 3.3V. Calculate voltage divider accordingly." None of this is used on K2GIA-10 (mains powered). All settings are at their backup values and can be left alone.

| Label | JSON key | Type / range | Backup value |
|---|---|---|---|
| Send Internal Voltage | `battery.sendInternalVoltage` | checkbox | off |
| (Send Voltage As Telemetry) | `battery.sendVoltageAsTelemetry` | checkbox | off |
| Monitor Internal Voltage Health | `battery.monitorInternalVoltage` | checkbox | off |
| Internal Sleep Voltage | `battery.internalSleepVoltage` | 2.9 to 3.7 V | `2.9` |
| Send External Voltage | `battery.sendExternalVoltage` | checkbox | off |
| Use External I2C Voltage Sensor | `battery.useExternalI2CSensor` | checkbox | off |
| Monitor External Voltage Health | `battery.monitorExternalVoltage` | checkbox | off |
| External Sleep Voltage | `battery.externalSleepVoltage` | 3.0 to 24.0 V | `10.9` |
| External Voltage Pin | `battery.externalVoltagePin` | text | `34` |
| External Voltage divider R1 | `battery.voltageDividerR1` | 1 to 1000 kOhm | `100` |
| External Voltage divider R2 | `battery.voltageDividerR2` | 1 to 1000 kOhm | `27` |

Warning: the firmware checks the "Monitor ... Health" boxes at startup and goes to sleep if the voltage reading is under the sleep voltage plus 0.1 V, so leave them off on a board with no battery wiring.

## WX Telemetry

Page note: "Define Wx telemetry." Needs a BME/BMP280, BME680 or Si7021 sensor. K2GIA-10 has none.

| Label | JSON key | Type / range | Backup value |
|---|---|---|---|
| Activate Wx Telemetry | `wxsensor.active` | checkbox | off |
| Height Correction (Above Sea-Level) | `wxsensor.heightCorrection` | meters, minimum 0 | `0` |
| Temperature Correction | `wxsensor.temperatureCorrection` | -5 to 5 °C | `0` |

## Syslog

Page note: "Broadcast the system log over the network." This is what feeds the dashboard (RSSI and SNR come from here).

| Label | JSON key | Type | Backup value | Notes |
|---|---|---|---|---|
| Enable syslog | `syslog.active` | checkbox | on | |
| Log Beacon over TCP/IP | `syslog.logBeaconOverTCPIP` | checkbox | off | |
| Server | `syslog.server` | text | `10.0.0.181` (cnjmesh1) | The dashboard install repoints this to cnjmesh3 (`10.0.0.186`); check the live page. |
| Port | `syslog.port` | text | `1514` | UDP. |

## TNC

Page note: "TNC and KISS configuration."

| Label | JSON key | Type | Backup value | Notes |
|---|---|---|---|---|
| Enable Serial KISS | `tnc.enableSerial` | checkbox | on | KISS over the USB cable. |
| Enable TNC server (Port 8001) | `tnc.enableServer` | checkbox | on | KISS over the network. PropView connects here. |
| Accept own frames via KISS | `tnc.acceptOwn` | checkbox | on | |
| Enable APRS Bridge | `tnc.aprsBridgeActive` | checkbox | off | Links the KISS side to APRS-IS. |

Anything a client sends to port 8001 is **transmitted**. Receive-only clients (PropView on cnjmesh3) must have their transmit options off.

## MQTT

Page note: "Set your MQTT server."

| Label | JSON key | Type | Backup value | Notes |
|---|---|---|---|---|
| Enable | `mqtt.active` | checkbox | on | |
| Send (also) iGate Beacon | `mqtt.beaconOverMqtt` | checkbox | off | |
| Server | `mqtt.server` | text | `10.0.0.181` | cnjmesh1 broker. |
| Topic | `mqtt.topic` | text (default `aprs-igate`) | `aprs-k2gia-10` | |
| Username | `mqtt.username` | text | not recorded | |
| Password | `mqtt.password` | password | not recorded | |
| Port | `mqtt.port` | number (default 1883) | `1883` | |

MQTT carries the packet text only (no RSSI or SNR).

## Reboot Time

| Label | JSON key | Type / range | Backup value | Notes |
|---|---|---|---|---|
| Reboot Mode Active | `other.rebootMode` | checkbox | off | |
| Time before forced Reboot | `other.rebootModeTime` | 6 to 168, step 6, hours | `6` | Only matters if Reboot Mode is on. |

## WiFi Auto AP

Page note: "WiFi AP will start if there is no WiFi connection available. Timeout will count from startup or last client disconnected."

| Label | JSON key | Type / range | Backup value | Notes |
|---|---|---|---|---|
| Enable Auto AP | `wifi.autoAP.enabled` | checkbox | on | "Create WiFi AP when no network is available." |
| Password | `wifi.autoAP.password` | password | firmware default | The firmware's default is `1234567890`. Change it if you ever need that access point. |
| WiFiAP timeout (to search again) | `wifi.autoAP.timeout` | minutes, minimum 0 | `10` | 0 means the AP never stops. |

The access point is named `<callsign>-AP`.

## OTA

Page note: "Set your username and password to allow firmware updating over-the-air."

| Label | JSON key | Backup value |
|---|---|---|
| Username | `ota.username` | empty |
| Password | `ota.password` | empty |

Empty means no login is asked for on the Update OTA page.

## Admin

Page note: "Set your username and password to allow access to the web interface."

| Label | JSON key | Backup value | Notes |
|---|---|---|---|
| Web interface authentication | `webadmin.active` | on | |
| Username | `webadmin.username` | not recorded | |
| Password | `webadmin.password` | not recorded | |

## Remote Management

Page note: "Manage Station via APRS Messages. Leave empty to disable!"

| Label | JSON key | Backup value | Notes |
|---|---|---|---|
| Callsign-SSID of Managers, space separated, trailing * wildcard allowed (ex: AB1CDE-9, AB1CDE*) | `remoteManagement.managers` | empty | Empty = remote management off. |
| Managers commands only via RF (not APRS-IS) | `remoteManagement.rfOnly` | on | |

## NTP

Page note: "Set your GMT Time Zone."

| Label | JSON key | Type / range | Backup value | Notes |
|---|---|---|---|---|
| NTP Server hostname | `ntp.server` | text | `pool.ntp.org` | |
| GMT Time Correction Offset | `ntp.gmtCorrection` | -23.75 to 23.75, step 0.25, hours | `-4` | **Needs `-5` in winter (EST), `-4` in summer (EDT).** It does not change by itself. Affects the Received packets page and the board's own timestamps. |

The page footer shows the firmware build info and credits (CA2RXU firmware, SQ2CPA and CA3EAP settings page).

---

## Changed since the backup (Nov 30 2026)

| Setting | Backup | Now |
|---|---|---|
| APRS-IS: Enable | off | **on** (passcode entered on the page) |
| Beaconing: Send beacon via APRS-IS | off | **on** |
| Station: Beacon Path | `WIDE1-1,WIDE2-1,RFONLY,NOGATE` | `WIDE1-1,WIDE2-1` |
| Beaconing: APRS Position Ambiguity | No Ambiguity | ~110 m forced (seen on the live page; confirm) |
| Router | DHCP | Reserved IP 10.0.0.74 |
| NTP: GMT Time Correction Offset | -4 | change to **-5** (not done yet as of this note) |

Everything else is assumed unchanged but was not re-checked. To refresh this file, download a new backup and compare it with the "Backup value" columns.

## Message queries (answered by the iGate)

Send an APRS message to `K2GIA-10` (from an APRS app or over APRS-IS) whose text is one of these, and the iGate replies. Source: `query_utils.cpp` in 3.2.4.

| Send this | Reply |
|---|---|
| `?APRS?` (or `H`, `HELP`, `?`) | The list of queries. |
| `?APRSV` | Firmware name, version and date. |
| `?APRSP` | The iGate's position (2 decimals). |
| `?APRSL` | Stations heard in the "Remember Station Time" window, or "No Station Listened in the last N min." |
| `?APRSSR` | RSSI, SNR and frequency error of the last received packet. |

These manager-only commands work only from callsigns in **Remote Management** (and, when "Managers commands only via RF" is on, only over RF, not APRS-IS): `?EM=ON`, `?EM=OFF`, `?EM=?` (Eco Mode), `?TX=ON`, `?TX=OFF`, `?TX=?` (LoRa transmit), `?COMMIT` (saves for the next reboot). With Remote Management empty, nobody can use them.

Over APRS-IS, queries are only seen when "Gate APRS-IS Messages to RF" is on (the code sits inside that setting). This gives a way to test the iGate from anywhere, and it is how an existing LoRa APRS bot would reach it.

## Quick answers

- **Make it iGate-only (stop repeating):** Digipeating > Repeater Mode = OFF.
- **Stop it putting its own beacon on the internet:** put `RFONLY,NOGATE` back on the Beacon Path and turn off "Send beacon via APRS-IS".
- **Check what it just heard:** Received packets page.
- **Fix wrong hour on the page:** NTP > GMT Time Correction Offset.
- **Change SF, bandwidth or power:** LoRa section (Rx and Tx separately). Any change needs everyone else on the channel to match.
- **Where RSSI and SNR go:** Syslog section (UDP 1514 to the dashboard).
- **Where PropView connects:** TNC > Enable TNC server, port 8001.
