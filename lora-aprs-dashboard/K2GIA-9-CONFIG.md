# K2GIA-9 config record (LilyGO T3 V1.6.1, CA2RXU LoRa APRS Tracker)

Purpose: one place for every field of -9's setup page, so the screenshots never need resending.
Status key: **[R]** recorded in these notes (NOTES.md Dec 9 19:07 entry), **[A]** said in the Aug 26 chat when -9 ran V2.4.3.2 (screenshots seen then, only the text survived), **[?]** not recorded anywhere, value unknown. No passwords or exact coordinates are kept here.

## Now running: V4.0.2 (flashed Dec 9 19:07, factory reset, board "LoRa32 V2.1/1.6.1 TNC 433MHz")

| Menu or section | Field | Value | Status |
|---|---|---|---|
| Beacon profiles (3 slots) | Callsign | K2GIA-9 in all 3 | [R] |
| Beacon profiles | Smart Beacon active | off | [R] |
| Beacon profiles | GPS Eco mode | off | [R] |
| Beacon profiles | Mic-E | blank | [R] |
| Beacon profiles | Path | WRONG in the Dec 9 note (Charlie, Dec 11); real value not recorded. Earlier plans: WIDE1-1,WIDE2-1 or WIDE1-1,WIDE2-1,RFONLY,NOGATE | [?] |
| Beacon profiles | Symbol, overlay, comment, Smart Beacon numbers (slow/fast speed, rates, turn angle, turn slope, min turn time) | | [?] |
| Other / station | Disable GPS | on | [R] |
| Other / station | Fixed beacon rate (nonSmartBeaconRate) | firmware default 15 min | [?] unconfirmed it was left default |
| Other / station | Standing update time | firmware default 15 | [?] |
| Other / station | Send encoded altitude, Simplified Tracker Mode, email field | | [?] (V2.4.3.2: altitude on, Simplified off, email blank) |
| LoRa | Profile 1 | 433775000 Hz, SF12, CR5, BW 125k, 20 dBm | [R] |
| LoRa | Profiles 2 and 3 | | [?] |
| LoRa | CAD | on | [R] |
| Bluetooth | Enable, BLE, KISS | BLE + KISS | [R] |
| Bluetooth | Device name | LoRaTracker9 | [R] |
| Display | Eco mode, screen timeout, rotation | | [?] |
| Battery / telemetry | all | | [?] (V2.4.3.2: off) |
| Notifications | LED, buzzer | | [?] (V2.4.3.2: default) |
| PTT trigger | Enable, pin | | [?] (V2.4.3.2: off, pin 4) |
| Winlink, Wi-Fi AP | passwords set | | [?] (V2.4.3.2: set, not blank) |

## Firmware facts (checked in the V4.0.2 source, Dec 11)
- No fixed latitude or longitude field exists. Only `disableGPS`, `nonSmartBeaconRate`, `standingUpdateTime`, `smartBeaconActive` and `gpsEcoMode` relate to position.
- The main loop never reads USB serial, so nothing can be sent in over USB.
- BLE KISS service `00000001-ba2a-46c9-ae49-01b0961f68bb` (TNC2 mode uses the Nordic UART UUIDs); no PIN or bonding in ble_utils.cpp. Written KISS data frames are transmitted on LoRa.

## Previous config (V2.4.3.2, Aug 26, from the older chat)
- Callsign K2GIA-9 on all 3 profiles; profile 2 started as "Car/Motorcycle (Fast Speed)".
- Path WIDE1-1,WIDE2-1; 433775000 / SF12 / CR5 / BW125000 as LoRa option 1.
- Disable GPS on; Smart Beacon off (falls back to the 15 min fixed rate); Send Encoded Altitude on; Simplified Tracker Mode off.
- Bluetooth Classic, TNC2 first then KISS; device name LoRaAPRSTracker.
- Email blank; Battery and telemetry off; Winlink and Wi-Fi AP passwords set; LED and buzzer default; PTT trigger off (pin 4).

## To fill the [?] cells
Resend the V4.0.2 setup-page screenshots once (the Dec 9 flash chat), then every field goes in this table and the images are never needed again. Saving closes the setup page, so the only other way to read them is another reflash.
