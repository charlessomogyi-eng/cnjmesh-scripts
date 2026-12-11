# K2GIA-9 config record (LilyGO T3 V1.6.1, CA2RXU LoRa APRS Tracker V4.0.2)

One place for every field of -9's setup page, so the screenshots never need resending. Read from Charlie's Dec 9 photos of the V4.0.2 setup page (taken 6:58 to 7:05 PM, before and during the edits). No passwords are recorded; where a field holds one, the table says "set".

**Status key:** [S] seen on a screenshot, [C] set during the flash chat (from the chat text, not a photo of the final value), [?] not captured on any screenshot.

Setup page left menu: Beaconing, Station, LoRa, Connectivity, Hardware, Telemetry, Administration, About / Info. One Save button (top right) writes everything and reboots. The page opens only on the first boot after a flash (join Wi-Fi `LoRaTracker-AP`, then 192.168.4.1); the T3 has no user button, so any later change means a factory reflash.

## Final values as saved Dec 9 (about 7:07 PM)

| Menu | Field | Value | Status |
|---|---|---|---|
| Beaconing, profiles 1 to 3 | Callsign | K2GIA-9 in all three (factory default was NOCALL-7) | [C] |
| Beaconing, profile 1 | Symbol, overlay | factory `[` and `/` (shown before edits); final value not photographed | [S] default, final [?] |
| Beaconing, profile 2 | Symbol, overlay | factory `>` and `/`; final value not photographed | [S] default, final [?] |
| Beaconing, profiles | Mic-E | blank | [C] |
| Beaconing, profiles | Comment, Status, Profile Label | blank in every shot | [S] |
| Beaconing, profiles | Smart Beacon active | off in all three (factory was on) | [C] |
| Beaconing, profiles | GPS Eco mode | off | [S] |
| Beaconing, profiles | Smart Beacon setting names | profile 1 "Human/Runner (Slow Speed)", profile 2 "Car/Motorcycle (Fast Speed)" style defaults, one profile "Bicycle (Mid Speed)"; the Smart Beacon numbers behind them were not shown | [S] |
| Beaconing (section) | Path | WIDE1-1,WIDE2-1 per Charlie (Dec 11): he changed the factory WIDE1-1 before saving, after being told to keep WIDE1-1. The last photo of this page (6:58 PM) still shows the default WIDE1-1; no photo of the final value | [C] |
| Beaconing (section) | Send comment after X beacons | 10 | [S] |
| Beaconing (section) | Fixed beacon rate | 15 minutes | [S] |
| Beaconing (section) | Standing update time | 15 minutes | [S] |
| Station | Email (to send GPS position) | blank | [S] |
| Station | Remember station time | 30 minutes | [S] |
| Station | Send encoded altitude | on (instead of encoded velocity and course) | [S] |
| Station | Disable GPS (for non moving stations/TNC) | on (off in the photo, turned on after) | [C] |
| Station | Simplified Tracker Mode | off | [S] |
| Station | Winlink password | set (6 characters, not recorded) | [S] |
| LoRa | Profile 1 | 433775000 Hz, SF12, CR5, BW 125000, 20 dBm | [S] |
| LoRa | Profile 2 | 434855000 Hz, SF9, CR7, BW 125000, 20 dBm | [S] |
| LoRa | Profile 3 | 439912500 Hz, SF12, CR5, BW 125000, 20 dBm | [S] |
| LoRa | Profile 4 | 915000000 Hz, SF12, CR5, BW 125000, 20 dBm | [S] |
| LoRa | Channel Activity Detection (CAD) | on | [S] |
| Connectivity | Enable Bluetooth | on (off in the first photo) | [S] |
| Connectivity | Bluetooth type | BLE (was BT Classic) | [S] |
| Connectivity | Protocol | KISS (was TNC2) | [S] |
| Connectivity | Bluetooth device name | LoRaTracker9 (was LoRaTracker) | [S] |
| Connectivity | Send GPS NMEA sentences | off | [S] |
| Connectivity | Wi-Fi AP password | set (10 characters, not recorded) | [S] |
| Hardware, Display | Enable display EcoMode | off | [S] |
| Hardware, Display | Display timeout (for EcoMode) | 4 seconds | [S] |
| Hardware, Display | Turn 180 degrees | off | [S] |
| Hardware, Display | Show symbol drawing on screen | on | [S] |
| Hardware, Battery | Send voltage in GPS beacon | off | [S] |
| Hardware, Battery | Send as encoded telemetry | off | [S] |
| Hardware, Battery | Force sending voltage info on every GPS beacon | off | [S] |
| Hardware, Battery | Monitor battery voltage and power-off/sleep if low | off | [S] |
| Hardware, Battery | Voltage power-off/sleep (per cell) | 2.9 V | [S] |
| Hardware, Notifications | Tx LED active, pin | off, pin 13 | [S] |
| Hardware, Notifications | Message Rx LED active, pin | off, pin 2 | [S] |
| Hardware, Notifications | Buzzer active; tone pin; Vcc pin | off; 33; 25 | [S] |
| Hardware, Notifications | Flashlight pin active, pin | off, pin 14 | [S] |
| Hardware, Notifications | Boot up, Tx, Message Rx, Station Rx, Low battery, Shutdown beeps | all off | [S] |
| Hardware, PTT trigger | Enable PTT trigger; PTT in reverse mode | both off | [S] |
| Hardware, PTT trigger | Time to enable before Tx; time to disable after Tx | 0 ms; 0 ms | [S] |
| Hardware, PTT trigger | Pin used for external amp trigger | 4 | [S] |
| Telemetry | all fields | not photographed (told to keep it off) | [?] |
| Administration | all fields | not photographed (left as is) | [?] |
| About / Info | | not photographed | [?] |

## Firmware facts (checked in the V4.0.2 source and in main, Nov 26, on Dec 11)
- There is no fixed latitude or longitude field anywhere in the setup page or the code. A beacon is built from the GPS receiver's reading, so with Disable GPS on there is no position to send. Related fields are only Fixed beacon rate, Standing update time, Smart Beacon and GPS Eco mode.
- The main loop never reads USB serial, so nothing can be sent in over USB.
- BLE KISS service `00000001-ba2a-46c9-ae49-01b0961f68bb` (TNC2 mode uses the Nordic UART UUIDs). No PIN or bonding in ble_utils.cpp. Written KISS data frames are transmitted on LoRa.
- The tracker has a user-button input on IO15 to GND (three presses reopen the setup Wi-Fi). The T3 has no button fitted.

## History
- Aug 26: V2.4.3.2 on Bluetooth Classic with APRSdroid supplying the position. Fields then: path WIDE1-1,WIDE2-1, same LoRa profile 1, Disable GPS on, Smart Beacon off.
- Dec 9 19:07: factory reflash to V4.0.2, BLE + KISS, name LoRaTracker9.
