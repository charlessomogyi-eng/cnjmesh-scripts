# LILYGO T-Deck Plus (433 MHz): hardware reference

Written Dec 17 2026 for K2GIA-8 (SSID still unconfirmed). Sources: LilyGO wiki (wiki.lilygo.cc, T-Deck Plus pages), LilyGO GitHub `Xinyuan-LilyGO/T-Deck` (README, `examples/UnitTest/utilities.h`, `examples/Keyboard_ESP32C3`, schematics, antenna datasheets), lilygo.cc product page, the F4MLV firmware source (`moricef/LoRa_APRS_Tracker`, variant `ttgo_t_deck_plus_433`), Meshtastic docs, CNX Software, an OSS Malta review. Items marked [?] are unconfirmed.

## Charlie's unit (from his Dec 17 photo)

- T-Deck Plus, **433 MHz external-antenna variant**: SMA jack on the top edge, black whip labelled "433" screwed on. No U.FL pigtail needed. (Inside, the SMA jack is fed by an IPEX/U.FL lead; LilyGO's 433 antenna datasheet lists the connector as IPEX gen 1, about 2 dBi, "not matched to the device, reference only".)
- Came in LilyGO's clear plastic case with the T-Deck Plus card (ESP32-S3, QWERTY, LoRa, GPS, LCD).
- Rounded-corner screen (matters only for LilyGO's TouchFix image, see below).
- GPS module: **u-blox or L76K [?]**. Not recorded. Ways to tell: the box label/order page, or F4MLV's serial log (it probes the GPS at 38400 then 9600 baud and logs "T-Deck GPS detected at N baud").
- Warehouse, order date, firmware it shipped with: not recorded.
- microSD: Charlie has a **32 GB card** for it (Dec 17). Format FAT32 (F4MLV requirement); 32 GB is the largest size Windows formats as FAT32 by default.
- Role (Charlie, Dec 17): **tracker**. Matches the Dec 2 decision (tracker/messenger, no digi or iGate).

## Core

| Part | Detail |
|---|---|
| MCU | ESP32-S3FN16R8, dual-core LX7 240 MHz, 16 MB flash, 8 MB PSRAM |
| Wireless | 2.4 GHz Wi-Fi b/g/n, Bluetooth 5.0 LE (no Bluetooth Classic) |
| LoRa | SX1262 (module marked HPD16A on the schematic), up to +22 dBm, 433/868/915 MHz versions |
| GPS | u-blox MIA-M10Q or Quectel L76K (buyer's choice), on the HY2.0 Grove port's pins, UART TX 43 / RX 44 |
| Display | 2.8" IPS LCD, ST7789, 320 x 240, SPI, backlight GPIO42 |
| Touch | GT911 capacitive (Plus only; plain T-Deck has none), INT GPIO16 |
| Keyboard | separate ESP32-C3 "T-Keyboard" on I2C address 0x55, INT GPIO46, backlit (Alt+B toggles backlight) |
| Trackball | 4 Hall sensors (AN48841B) for up/down/left/right, center press = GPIO0 = BOOT |
| Audio | ES7210 codec + MSM381A3729H9CP mic array, MAX98357A amp + speaker |
| Storage | microSD (TF), CS GPIO39, shares the SPI bus with LoRa and LCD |
| Battery | 2000 mAh LiPo, voltage on GPIO4 (ADC) |
| Charging | TP4065B charger via USB-C. Blue LED on the bottom: on = charging, off = full |
| Power rail | SY8089 buck; GPIO10 (POWERON) must be HIGH to run peripherals on battery |
| Size | about 100 x 68 x 11 mm per wiki (other listings say 115 x 72 x 20 with case) |

## Controls and ports

- **Power switch:** slide switch on the right side (OSS Malta review). Off then on is the reliable way out of a boot loop.
- **RST (reset) button:** left side. Some newer units have a changed reset button [per a user report].
- **USB-C:** bottom edge [?, inferred from a review]. Power, charging, flashing, serial log (ESP32-S3 native USB). After some firmware (e.g. Meshtastic) the USB port is virtual and you must enter download mode by hand to reflash.
- **microSD slot:** on the edge of the case [exact side not confirmed by us].
- **Grove HY2.0-4P port:** used by the GPS on the Plus. Not usable for anything else.
- **6-pin header near RST (unpopulated):** programming port for the ESP32-C3 keyboard chip (TX, RX, BOOT, RST, GND, VCC). Only needed to reflash keyboard firmware with a USB-TTL adapter.

## Keyboard symbol layer (LilyGO stock C3 firmware, checked in source)

Symbol key (sym or Alt per firmware) gives: `# 1 2 3 ( ) _ - + @ * 4 5 6 / : ; ' " 7 8 9 ? ! , . $ 0`. **No `=`, `<`, `>`, `[ ]`, `{ }`, `%`, `&`.** So CA2RXU remote commands like `?TX=ON` can't be typed on the hard keyboard. F4MLV's compose screen also has an LVGL on-screen keyboard (toggle button bottom right); LVGL's default symbol page includes `=`, so that should work [untested on the device]. Phone clients still work.

## Full GPIO map (LilyGO utilities.h, matches F4MLV variant)

| Signal | GPIO | Signal | GPIO |
|---|---|---|---|
| POWERON (peripheral enable) | 10 | LoRa CS | 9 |
| SPI SCK | 40 | LoRa RST | 17 |
| SPI MISO | 38 | LoRa DIO1 | 45 |
| SPI MOSI | 41 | LoRa BUSY | 13 |
| TFT CS | 12 | SD CS | 39 |
| TFT DC | 11 | Backlight | 42 |
| I2C SDA | 18 | I2C SCL | 8 |
| Touch INT | 16 | Keyboard INT | 46 |
| Trackball up (G01) | 3 | Trackball down (G03) | 15 |
| Trackball G02 | 2 | Trackball left (G04) | 1 |
| Trackball center / BOOT | 0 | Battery ADC | 4 |
| GPS TX (to MCU RX) | 43 | GPS RX | 44 |
| I2S WS / BCK / DOUT (speaker) | 5 / 7 / 6 | ES7210 MCLK / LRCK / SCK / DIN | 48 / 21 / 47 / 14 |

Notes: only one SPI device may be selected at a time (LoRa "Radio init failed: -2" usually means TFT/SD CS not held high or GPIO10 low). Using the microphone makes GPIO0 (trackball press) unavailable. F4MLV sets GPS 38400 baud with a 9600 fallback.

## Download (flashing) mode

1. Power switch OFF.
2. Press and hold the trackball center.
3. Power switch ON, keep holding 2-3 s, release.
4. Black screen with backlight off = download mode. Backlight on = try again.
Alternatives: hold the trackball while plugging in USB; or with power on, hold trackball and tap RST. After flashing, cycle the power switch (or press RST): the S3 can sit in download mode until reset.

## LilyGO's own test images (in their GitHub `firmware/` folder)

- `tdeck-sx1262-factory-20261103-0x0.bin`: latest factory firmware, flash at 0x0, for checking the hardware.
- `T-Deck-Plus-TouchFix_*.bin`: touch repair, **rounded-corner screens only** (ours is rounded). Only if touch misbehaves.
- `T-Keyboard_Keyboard_ESP32C3_250620.bin`: keyboard chip firmware (needs USB-TTL on the 6-pin header).

## Known quirks (reviews and forums, not tested by us)

- Battery life is the common complaint; Wi-Fi, BLE and the screen are the big draws. F4MLV has idle power saving with screen, Wi-Fi and BLE off.
- Some units shipped with a faulty touchscreen (hence LilyGO's TouchFix).
- Screen is hard to read in sun (IPS LCD, not transflective).
- No water or drop rating.
- USB-C on the bottom means it can't stand up while charging.
