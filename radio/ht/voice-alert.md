# APRS Voice Alert (144.390 + CTCSS 100 Hz)

Added 2026-12-13. Source: Bob Bruninga WB4APR (creator of APRS), "APRS Voice Alert",
aprs.org/VoiceAlert3.html (updated Aug 2010). A tip about it came from another ham chat; the
details below were checked against that page. It is an old, informal practice, so expect little
or no activity locally; test before relying on it.

## What it is

A proximity alert and calling channel for APRS **mobiles**. Radios sit on 144.390 MHz with CTCSS
100 Hz set for both transmit and receive (136.5 Hz in Europe, 91 Hz in Australia). The speaker
stays silent unless a signal carrying the tone arrives.

- Voice Alert mobiles beacon about once a minute with the tone on. Digipeated packets lose the
  tone, so only stations within simplex range open your speaker. Those short packet "pings" mean
  another Voice Alert mobile is close.
- Making contact: a brief voice call (about 4 seconds) on 144.390 with the tone, always saying
  "Voice Alert", and naming where to go. Bruninga's example: "Voice Alert, listening on 52"
  (146.520, which is already in `codeplugs/ham_calling_simplex_NIFOG_CHIRP.csv`).
  Then QSY immediately. Never continue a QSO by voice on 144.390.

## Rules from the page (quoted)

- "NEVER transmit PL-100 (or 136.5) packets unless you are ACTIVLEY LISTENING with CTCSS."
- "APRS Voice Alert is for 'ATTENDED OPERATIONS ONLY'. Never leave it on unattended."
- "Voice-Alert is a calling channel ONLY. QSY immediately to a normal voice channel."
- "NEVER turn your 144.39 speaker volume down." (To silence it, use a private-tone mute channel.)
- Fixed stations are discouraged from sending tone-tagged packets; they can monitor instead.

## How it applies to our radios

- **Voice HT (planned: AR-5RM or a UV-5R):** add the channel in `codeplugs/voice_alert_CHIRP.csv`
  (144.390, TSQL 100.0 in CHIRP, which is tone on both transmit and receive). It stays quiet unless
  a Voice Alert station is in range. In the car only, not at home.
- **Do not change the APRS radios.** K2GIA-1 (home iGate) is a fixed station, so it must not send
  tone-tagged packets. K2GIA-7 (TD-H9 mobile tracker) would only be in the spirit of the rules if
  it is attended and also listening with CTCSS 100, which is a different setup from a dedicated
  tracker. Adding a 100 Hz transmit tone to its beacon is a later decision, if ever.
- **Home iGate and Discord:** K2GIA-1 receives with no CTCSS, so it hears tone-tagged packets like
  any other and they already flow to the APRS Discord bridge. No change is needed there.

## Bruninga's three-channel layout (optional)

1. Voice Alert: 144.390 with CTCSS 100 (the file above)
2. Muted: 144.390 with a private CTCSS/DCS code, to silence the pings
3. Raw: 144.390 with no tone, to hear every APRS packet

Channels 2 and 3 are not in the CSV: a raw channel on a voice HT is easy to key by accident, and
voice on 144.390 is against the etiquette above.

## Idea to try

Drive test with another local ham running 144.390 + CTCSS 100: see at what distance the pings
open the speaker, then compare with the distance a normal APRS packet is heard.
