# APRS to Discord relay (one way)

`aprs_discord_relay.py` logs in to APRS-IS as its own SSID (default K2GIA-12)
and posts to a Discord webhook. Nothing goes from Discord back to APRS.
Standard library only; needs Python 3 and an internet connection.

| Mode | What it does | How it runs |
|---|---|---|
| `forecast` | Messages WXBOT a zip code per region (north, central, south), waits for the NWS forecast replies, posts one Discord message per region (same webhook), exits | systemd timer, once a day |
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

## Listen mode (later)

Only after NJLORA exists on ANSRVR (see `../NOTES.md`). The format of ANSRVR's
group deliveries has not been seen yet, so run it first with `--dry-run` and
look at what arrives:

```
sudo python3 -I /opt/aprs-discord-relay/aprs_discord_relay.py listen --dry-run --env-file /opt/aprs-discord-relay/relay.env
```

That one runs until you press Ctrl+C.

## Safety

- Webhook URL lives only in `relay.env` (mode 600, git-ignored). It is never printed in logs.
- Posts use `allowed_mentions: none`, so nothing in a message can ping anyone.
- Listen mode is capped at `RATE_PER_MIN` posts a minute and drops repeats.
- The relay transmits only APRS-IS messages: the WXBOT queries, acks, and
  (if `NJLORA_JOIN=1`) one `J <group>`. It never touches RF.

## Tests

`python3 -m unittest discover -s tests` from `lora-aprs-dashboard/`
(uses a fake APRS-IS server and a fake Discord endpoint; no network).
