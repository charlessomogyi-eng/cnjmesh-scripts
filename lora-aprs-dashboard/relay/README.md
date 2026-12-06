# APRS to Discord relay (one way)

`aprs_discord_relay.py` logs in to APRS-IS as its own SSID (default K2GIA-12)
and posts to a Discord webhook. Nothing goes from Discord back to APRS.
Standard library only; needs Python 3 and an internet connection.

| Mode | What it does | How it runs |
|---|---|---|
| `forecast` | Messages WXBOT a zip code per region (north, central, south), waits for the NWS forecast replies, posts one Discord message per region (same webhook), exits | systemd timer, once a day |
| `rf` | Stays running on cnjmesh3. Reads the dashboard and posts the **text messages K2GIA-10 hears or sends** ("Heard on RF: N0CALL-9 → K2GIA-10: hello"). Never posts positions, beacons, acks or garbage; repeats within 2 minutes are dropped; max 10 posts a minute; history is not reposted at start-up. This is the replacement for the old lora-aprs-discord-bridge | systemd service, always on |
| `listen` | Stays connected. Posts messages addressed to the relay's SSID (NJLORA group traffic from ANSRVR) and decoded weather from stations in `WX_WATCH` | systemd service, always on. **Not needed yet.** |

The Discord post names regions only ("North NJ", "Central NJ", "South NJ"),
never the zip codes.

## Set up (cnjmesh3, about 10 minutes)

1. **Discord webhook.** In the APRS New Jersey server: Edit Channel >
   Integrations > Webhooks > New Webhook. Pick the channel, copy the URL.
   Do not paste it in chat or in the repo.
2. **Copy the files** (finishes on its own):
   ```
   cd ~/cnjmesh-scripts && git pull
   sudo mkdir -p /opt/aprs-discord-relay
   sudo cp lora-aprs-dashboard/relay/aprs_discord_relay.py /opt/aprs-discord-relay/
   sudo cp lora-aprs-dashboard/relay/relay.env.example /opt/aprs-discord-relay/relay.env
   sudo chmod 600 /opt/aprs-discord-relay/relay.env
   ```
3. **Fill in `relay.env`:** `sudo nano /opt/aprs-discord-relay/relay.env`.
   Paste the webhook after `DISCORD_WEBHOOK_URL=`, put your own zip after
   `FORECAST_CENTRAL=`. Leave the rest alone for now.
4. **Dry run** (prints what it would post, posts nothing; takes up to a few
   minutes and finishes on its own):
   ```
   sudo python3 -I /opt/aprs-discord-relay/aprs_discord_relay.py forecast --dry-run --env-file /opt/aprs-discord-relay/relay.env
   ```
   If it says "WXBOT never answered", WXBOT is down or not serving that
   query; do not go on to step 5.
5. **One real post** (finishes on its own). Watch the Discord channel:
   ```
   sudo python3 -I /opt/aprs-discord-relay/aprs_discord_relay.py forecast --env-file /opt/aprs-discord-relay/relay.env
   ```
6. **Daily timer** (only after step 5 looks right):
   ```
   sudo cp lora-aprs-dashboard/relay/aprs-discord-forecast.service lora-aprs-dashboard/relay/aprs-discord-forecast.timer /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now aprs-discord-forecast.timer
   systemctl list-timers aprs-discord-forecast.timer
   ```
   The timer fires at 07:00 system time. Test it any time with
   `sudo systemctl start aprs-discord-forecast.service`, then
   `journalctl -u aprs-discord-forecast.service -n 30 --no-pager`.

## RF messages mode (same idea as the 2 m relay)

Two channels, like the 2 m relay: **RF messages** (heard by K2GIA-10) and
**Internet messages** (internet messages that K2GIA-10 transmits over LoRa,
because Gate APRS-IS Messages to RF is on). Make a webhook for each; put them
after `DISCORD_WEBHOOK_RF=` and `DISCORD_WEBHOOK_IS=` in `relay.env`. Either
one left empty falls back to the other, then to the forecast webhook.
Filters match the 2 m relay: messages only; no beacons, positions, acks,
junk, text under 3 characters, or blocklisted stations (`RF_BLOCKLIST`,
default ANSRVR 9W2KEY-12 CT7AQH-5 OTA); repeats within 2 minutes dropped;
max 10 posts a minute. A transmitted message may also be a digipeated copy or
a reply to a query, since the syslog line has no path; the first dry run will
show what actually appears. The dashboard must be running on the same Pi
(port 8090).

1. Test first. It runs until you press Ctrl+C, prints what it would post
   (nothing goes to Discord), and only shows messages that arrive while it runs:
   ```
   sudo python3 -I /opt/aprs-discord-relay/aprs_discord_relay.py rf --dry-run --env-file /opt/aprs-discord-relay/relay.env
   ```
2. If a message was heard while it ran and it printed, install the service
   (finishes on its own):
   ```
   sudo cp lora-aprs-dashboard/relay/aprs-discord-rf.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now aprs-discord-rf.service
   ```
3. Watch it (needs Ctrl+C to stop):
   ```
   journalctl -u aprs-discord-rf.service -f
   ```

## On the air mode (who's on the air, 2 m and LoRa)

A public channel, like the "new node" channels on the Meshtastic and MeshCore
Discords. Each station heard **over the radio** by any iGate inside the circle
is posted once a day:

    📻 **2 m** · **KE2BSB-9** · near Edison, NJ · via KB2EAR-1 · 1:45 PM · <https://aprs.fi/info/a/KE2BSB-9>
    📡 **LoRa** · **AC2F-7** · near Freehold, NJ · 6:02 PM · <https://aprs.fi/info/a/AC2F-7>

- Source: one APRS-IS connection (`r/LAT/LON/KM` filter), so both bands come from
  every iGate in the area; nothing needs changing on Graywolf or K2GIA-10.
- Band: LoRa if the station's firmware ID is a LoRa one (APLRG/APLRT/APLVG/APLG0/APLT0/APZPGR)
  or it was gated/digipeated by a known LoRa iGate (`ONAIR_LORA_IGATES`, plus any
  learned from their beacons); otherwise 2 m.
- Skipped: internet-only stations (`TCPIP`, `qAC`), weather (symbol `_` or weather
  data), digipeaters and iGates (symbols `#`, `&`, `/r`), objects, items, third-party.
- 2 m posts only for stations in `ONAIR_2M_STATES` (default NJ; unknown town = skipped); LoRa posts for the whole circle (Charlie, Dec 6).
- 🆕 marks a station never posted before. The all-time list lives in the state file (`known`, `since`) on cnjmesh3; tags start once the list is `ONAIR_NEW_AFTER_DAYS` old (default 7) so day one isn't all 🆕 (Charlie, Dec 6).
- 💬 posts stations heard sending APRS messages over RF (acks, bots, NWS, telemetry skipped). Town comes from the station's last beacon seen this run; with none, it posts only if `ONAIR_LOCAL_IGATES` (K2GIA-1, K2GIA-10) heard it, as "heard by K2GIA-1" (Charlie, Dec 6).
- Map: on-air writes today's posted stations to `ONAIR_MAP_FILE` (default `/run/aprs-discord-onair/today.json`, from the unit's `RuntimeDirectory`, mode 0644) every 15 s; the LoRa dashboard shows them on its **NJ on the air** tab. Pins follow later positions; the list is also kept in the state file so a restart doesn't empty the map.
- Town from the NWS points API (cached); the circle's centre goes in relay.env,
  not the repo. Use a town centre, not your house.
- Hourly journal line with the day's counts (`on-air counts ...`), which is the
  counting test in `--dry-run`.

Install on cnjmesh3 (after adding the ONAIR_ lines to relay.env):

    sudo cp lora-aprs-dashboard/relay/aprs-discord-onair.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now aprs-discord-onair

## Listen mode (later)

Only after NJLORA exists on ANSRVR (see `../NOTES.md`). The format of ANSRVR's
group deliveries has not been seen yet, so run it first with `--dry-run` and
look at what arrives:

```
sudo python3 -I /opt/aprs-discord-relay/aprs_discord_relay.py listen --dry-run --env-file /opt/aprs-discord-relay/relay.env
```

That one runs until you press Ctrl+C.

## Watchdog (alerts a private channel)

`watchdog` mode runs every 10 minutes from a timer and posts to a **private**
channel (the same kind of channel the other watchdogs use), once per problem,
with a recovery message when it clears. It never restarts anything. It checks:

- the forecast timer and the RF service are active (each is skipped if not installed)
- the last daily forecast run did not fail (WXBOT silent, or Discord refused)
- a forecast has run within 30 hours (timer not firing, or the Pi was off at 7 AM)
- the dashboard answers
- K2GIA-10 has produced something on the dashboard within `IGATE_SILENT_HOURS` (3)

The RF service also watches its own two webhooks and uses the same
`ALERT_WEBHOOK_URL`. It alerts once if posts to a channel fail 3 times in a row,
and once, within the hour, if Discord says a webhook was deleted (it checks with a
GET, which posts nothing). Both send a recovery message when fixed. After a
change, restart it: `sudo systemctl restart aprs-discord-rf.service`.

Set up on **cnjmesh3**: put the private channel's webhook after
`ALERT_WEBHOOK_URL=` in `relay.env`, then:

```
sudo cp lora-aprs-dashboard/relay/aprs-discord-watchdog.service lora-aprs-dashboard/relay/aprs-discord-watchdog.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now aprs-discord-watchdog.timer
```

Rehearse the alert route (posts one TEST message, finishes on its own):

```
sudo python3 -I /opt/aprs-discord-relay/aprs_discord_relay.py watchdog --test-alert --env-file /opt/aprs-discord-relay/relay.env
```

## Safety

- Webhook URL lives only in `relay.env` (mode 600, git-ignored). It is never printed in logs.
- Posts use `allowed_mentions: none`, so nothing in a message can ping anyone.
- Listen mode is capped at `RATE_PER_MIN` posts a minute and drops repeats.
- The relay transmits only APRS-IS messages: the WXBOT queries, acks, and
  (if `NJLORA_JOIN=1`) one `J <group>`. It never touches RF.

## Tests

`python3 -m unittest discover -s tests` from `lora-aprs-dashboard/`
(60 tests in all; relay tests use a fake APRS-IS server and a fake Discord endpoint; no network).
