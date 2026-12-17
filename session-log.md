# CNJ Mesh — Session Log (full narrative history)
**For AI assistants:** This is the full, append-only narrative history — every session, in order, unedited. It is long and NOT meant to be re-read in full each session. Fetch `todos.md` and `cnjmesh1-operations.md` first; only pull this file when you need backstory on WHY something is configured a certain way, or the detailed story behind an open to-do. New entries always get appended to the end — never edit or delete past entries.

Last updated: 2026-07-17

---

## Who You're Talking To
- **Charles**, K2GIA — experienced operator, ~25 years IT/backup/recovery background (Dell Technologies SE)
- Based in Kendall Park / South Brunswick, NJ
- Built CNJ Mesh from scratch into a 300+ node Meshtastic network, later expanded to dual-protocol (Meshtastic + MeshCore)
- Not a software developer but highly technical — explain things plainly, don't over-explain basics he clearly already knows

---

## Infrastructure Quick Reference

### Hosts
| Host | Hardware | IP | User | Role |
|---|---|---|---|---|
| cnjmesh1 | Pi 4B Rev 1.5 | 10.0.0.181 | somog | Main hub — all primary services |
| cnjmesh2 | Pi Zero 2W | 10.0.0.91 | somogyic | Meshtastic gateway (CJG1) |
| cnjmesh3 | Pi 3B+, case installed | 10.0.0.133 | somog | Awaiting replacement Pi — original unit faulty. SD card re-imaged with Pi OS 64-bit full is ready. After boot: immediately run `sudo raspi-config` → Localisation Options → WLAN Country → US → reboot. Then install Docker. |

### Services on cnjmesh1
- Mosquitto MQTT — `/opt/stacks/mqtt/`, config `/opt/stacks/mqtt/config/mosquitto.conf`
- Malla — port 5008 (**never remove**)
- Meshview — port 8080, pablorevilla fork at `~/meshview/` (**never remove**)
- Grafana — port 3000
- MeshMonitor — port 8081
- CoreScope — port 3001, public at `corescope.cnjmesh.me`
- MeshCore Hub — ports 8083/8000, public at `meshcorehub.cnjmesh.me`, config at `/opt/stacks/meshcore-hub/`
- mesh-discord-shim — port 8084, `/opt/stacks/mesh-discord-shim/`, docker-compose based. Rebuild: `cd /opt/stacks/mesh-discord-shim && sudo docker compose down && sudo docker compose up -d --build`
- meshing-around — `/opt/meshing-around/`, weather/EAS bot
- Graywolf APRS — K2GIA, iGate + WIDE1-1 digipeater, Digirig serial ID beb31e2f → `/dev/ttyUSB2`, port 8082
- mesh-mqtt-pg-collector, meshcore-packet-capture, meshcore-mqtt-bridge
- Cloudflare tunnel: `a05e5efa-8c67-48f8-a71c-833f5258dfce`, config `/etc/cloudflared/config.yml`

### Services on cnjmesh2
- Mosquitto MQTT — config at `~/meshtastic-mqtt/mosquitto/config/mosquitto.conf`
- OkToMqtt filter
- Always `cd ~/meshtastic-mqtt` before docker compose commands

### Nodes / Radio Hardware
| Node | Hardware | ID / Address | Notes |
|---|---|---|---|
| CJG1 | Heltec V4 | !0aca423c, 10.0.0.18 | Feeds cnjmesh2, TCP enabled |
| CJG2 | Heltec V3 | !9ea3e8d4, 10.0.0.234 | Feeds cnjmesh1, WiFi instability history |
| KPR1 | Heltec V3 MeshCore repeater | pubkey prefix 0a | /dev/ttyUSB1 on cnjmesh1 |
| KPR2 | Heltec V4 MeshCore repeater | pubkey prefix 97 | Upstairs Alfa antenna, 910.525/62.5/SF7/CR5/TX22 |
| Client 1 | Heltec V3 MeshCore companion | — | /dev/ttyUSB3, serial flapping, RAK replacement planned |
| Observer | WisMesh Pocket v2, RAK4631 | pubkey A8C40BF3, prefix A8 | /dev/ttyACM0, 910.525/BW62.5/SF7/CR5 |
| KPN2 | LilyGo T-Deck Plus | 10.0.0.140 | MAC 80:b5:4e:ce:c3:14 |
| KB2EAR-2 | Neighbor repeater | pubkey prefix 60 | 772m away, close neighbor |

### USB Device Map on cnjmesh1
| Device | What it is |
|---|---|
| /dev/ttyACM0 | Observer (WisMesh Pocket RAK4631) |
| /dev/ttyUSB1 | KPR1 (CP2102, serial 0001) |
| /dev/ttyUSB2 | Digirig (unique serial beb31e2f) — APRS PTT |
| /dev/ttyUSB3 | Client 1 (CP2102, serial 0001) |

After any USB changes always restart meshcore-packet-capture: `docker restart meshcore-packet-capture`

### meshcore-packet-capture
- Config files bind-mounted to host at `/opt/meshcore-packet-capture/config.d/`
- Container recreate command:
```
docker run -d \
  --name meshcore-packet-capture \
  --restart unless-stopped \
  --privileged \
  --group-add dialout \
  --device /dev/ttyACM0:/dev/ttyACM0 \
  -v /opt/meshcore-packet-capture/config.d:/etc/meshcore-packet-capture/config.d \
  ghcr.io/agessaman/meshcore-packet-capture:latest
```

### mesh-discord-shim
- Location: `/opt/stacks/mesh-discord-shim/`
- Env file: `/opt/stacks/mesh-discord-shim/.env`
- Webhooks:
  - `NEW_NODE_WEBHOOK` → MeshCore NJ Discord `#cnj-new-node-relay`
  - `PUBLIC_CHAT_WEBHOOK` → MeshCore NJ Discord `#centralnj-mc-channel-relay`
  - `NJ_MQTT_WEBHOOK` → MeshCore NJ Discord `#meshcore-nj-mqtt`
- Channel filtering: only CentralNJ-MC and meshcore-nj-mqtt messages posted — Public channel intentionally excluded
- Deduplicates by packet_hash to prevent duplicate posts
- Discord category: `mesh-to-discord-relays-no-public`

### MeshCore Hub Channels
- Public — key: `8b3387e9c5cdea6ac9e5edbaa115cd72`
- CentralNJ-MC — key: `dcc94b369feeee309800ee15a12403ed`
- meshcore-nj-mqtt — key: `90746153489710a870d23abb50cc9e42` ← new statewide NJ community channel

### MQTT Credentials
| Broker | Host | Credentials |
|---|---|---|
| Local (cnjmesh1) | localhost | meshdev / [REDACTED - broker password, scrubbed Aug 30 2026] |
| CNJ Mesh public | mqtt.cnjmesh.me | meshuser / [REDACTED - broker password, scrubbed Aug 30 2026] |
| SJMesh | mqtt.sjmesh.net:1883 | meshuser / mesh4life |
| MeshOmatic | us-east.meshomatic.net:31883 | user_somog / (in mosquitto.conf) |

### MQTT Public Access — IMPLEMENTED: Cloudflare Tunnel WSS ✅
**Completed 2026-07-12.** Public MQTT access on `mqtt.cnjmesh.me` uses **Cloudflare Tunnel with WebSocket Secure (WSS) over port 443** — no port forwarding, no public A record.

**What was configured:**
- DNS: CNAME `mqtt` → `a05e5efa-8c67-48f8-a71c-833f5258dfce.cfargotunnel.com` (Proxied), added via Cloudflare dashboard
- Ingress rule added to `/etc/cloudflared/config.yml`: `mqtt.cnjmesh.me` → `http://localhost:9001` (before the `http_status:404` catch-all)
- `cloudflared` restarted, confirmed active/running with registered tunnel connections
- Mosquitto's existing WebSocket listener on port 9001 (already present in `mosquitto.conf`, `allow_anonymous false` + password file) handles the traffic — no Mosquitto config changes were needed

**Verification performed:**
- Local WS test on cnjmesh1: `python3` + `paho-mqtt` (transport="websockets") connecting to `localhost:9001` → Success
- Public WSS test from cnjmesh1: same script pointed at `mqtt.cnjmesh.me:443` with `tls_set()` → Success (after fixing a `/etc/hosts` gotcha below)
- Phone test over cellular (WiFi off) using MyMQTT app to `mqtt.cnjmesh.me:443` — reached the server (got a PUBACK decode error, which is expected: MyMQTT doesn't support MQTT-over-WebSocket transport, so it can't complete the handshake — this was a client limitation, not a server problem)

**⚠️ `/etc/hosts` gotcha (fixed):** `/etc/hosts` on cnjmesh1 had a stale entry `172.18.0.2 mosquitto mosquitto.cnjmesh.me f7ae1469a8af mqtt.cnjmesh.me` — an old Docker-internal override that hijacked IPv4 resolution of `mqtt.cnjmesh.me` to a container-internal address (172.18.0.2, not a real Cloudflare IP), causing "connection refused" when testing from cnjmesh1's own shell. IPv6 resolution was unaffected and worked correctly the whole time via real DNS — this was not a general IPv6 problem, just an IPv4-only stale override. Fixed by removing `mqtt.cnjmesh.me` from that line (kept `mosquitto`/`mosquitto.cnjmesh.me` for internal container use). Note: `/etc/hosts` has the immutable attribute set (`chattr +i`, likely due to cloud-init's `manage_etc_hosts`) — future edits need `sudo chattr -i /etc/hosts` first, then `chattr +i` again after editing.

**Still to do:** rotate `meshuser`/`[REDACTED - broker password, scrubbed Aug 30 2026]` (and/or `meshdev`/`[REDACTED - broker password, scrubbed Aug 30 2026]`) credentials before/soon after this is announced publicly, since the broker is now internet-reachable.




- **Graywolf PTT:** `/dev/ttyUSB2`, `serial_rts`, stored in `/var/lib/graywolf/graywolf.db` table `ptt_configs` column `device`
- **Graywolf watchdog DISABLED** — was restarting every 5 min breaking PTT. Do NOT re-enable.
- **POLLERR errors are cosmetic** — APRS works through them
- **Code edits:** always use Python script approach (`cat > /tmp/fix.py`), never sed for complex edits
- **MeshOmatic** — their MQTT broker goes down periodically. Not a CNJ Mesh problem.

---

## What Was Done — July 11-12, 2026
- meshcore-packet-capture bind-mount completed ✅
- mesh-discord-shim updated — #cnj-new-node-relay and #centralnj-mc-channel-relay working ✅
- Fixed event type mismatch (`channel_message` vs `channel_msg_recv`) ✅
- Fixed duplicate message posting via packet_hash deduplication ✅
- Created `meshcore-nj-mqtt` channel — statewide NJ community channel for RF + MQTT users ✅
- Registered `meshcore-nj-mqtt` on MeshCore Hub ✅
- Added `#meshcore-nj-mqtt` Discord relay to mesh-discord-shim ✅
- Discord category `mesh-to-discord-relays-no-public` created ✅
- cnjmesh3 original Pi unit faulty — returning to vendor, replacement Pi 3B+ needed

## What Was Done — July 12, 2026 (later session)
- **SSH key auth set up for GitHub on cnjmesh1** ✅ — generated `~/.ssh/id_ed25519_github`, added to GitHub account, configured `~/.ssh/config`, switched `~/cnjmesh-scripts` remote from HTTPS to SSH. Token-free push/pull confirmed working end-to-end.
- **cnjmesh1 backup script created and tested** ✅ — `scripts/cnjmesh1-backup.sh`. Backs up `/opt/stacks/`, meshing-around, graywolf-discord, cloudflared config, graywolf.db, mesh-discord-shim seen_nodes.db, and a full `pg_dumpall` of the mesh-mqtt-pg-collector Postgres DB (container: `mesh-mqtt-pg-collector-postgres-1`, user/db: `meshtastic`). Fixed initial failure — script now reads `POSTGRES_USER`/`POSTGRES_PASSWORD` from the container's own env instead of assuming defaults. Verified dump output is non-empty (238k+ lines).
- **Backup runbook documented** ✅ — `docs/backup-runbook.md`. Covers what's backed up, what's not (SD card image, unmounted Docker volumes), when to run it (ad hoc, before risky changes), and manual restore steps.
- **PowerShell pull script created and tested** ✅ — `scripts/pull-cnjmesh1-backup.ps1`. Runs on Charles's laptop, finds latest backup via SSH, skips if already downloaded, pulls via `scp` into `OneDrive\Documents\cnjmesh-backups\` for automatic OneDrive sync. Confirmed working via right-click "Run with PowerShell" (direct `.\script.ps1` invocation blocked by an execution policy above CurrentUser scope, likely machine/Group Policy — not resolved, but right-click method works fine so not pursued further).
- **Note:** a GitHub PAT was pasted into chat during this session and used for a couple of pushes before SSH was fully working. It's still valid (Charles's policy: 90-day PATs are fine to let expire naturally) but should be considered exposed since it appeared in chat text.
- **Open item:** an uploaded status doc ("Part 96", from a prior chat) contained additional details not yet reconciled into this file — notably that Charles's session that day confirmed **Cloudflare Tunnel WSS** (not port-forwarding + DNS A record) as the plan for public MQTT access on `mqtt.cnjmesh.me`. This file's MQTT section below still describes the port-forward approach and needs updating. Also unreconciled: fuller KPR1 pubkey (`0acd65fb`), Digirig audio bus ID, community contact notes (Tilly, y0gurt, ozneteast, Tck, KB2EAR, OC, Compy), and GitHub repos found (MeshCoreDiscordBridge, agessaman MQTT firmware fork, mesh-api, docker-mqtt-mosquitto-cloudflare-tunnel).

## What Was Done — July 13, 2026 (CJG1/CJG2 firmware + flapping investigation)
- **CJG1 and CJG2 firmware upgraded via serial/USB** ✅ — done specifically to rule out old firmware as the cause of long-standing (months-old) intermittent WiFi flapping on these two Meshtastic gateway nodes. CJG1: `2.7.18.fb3bf78` → `2.7.24.472b14c`. CJG2: `2.7.15.567b8ea` → `2.7.24.472b14c`. **Firmware upgrade alone did NOT fix the flapping** — CJG1 flapped again after upgrade, confirming old firmware was not the (sole) cause.
- **DHCP reservations on the Xfinity gateway (10.0.0.1) were found missing for both nodes** despite Charles being fairly confident they were previously set — both showed as plain DHCP instead of Reserved IP. Re-added: `esp32s3-A3E8D4` (CJG2) → `10.0.0.234`, `esp32s3-CA423C` (CJG1) → `10.0.0.18`, both with comments set to their gateway names. Cause unconfirmed — possibly a router firmware update or reset event; both being missing simultaneously suggests a systemic event rather than two independent coincidences. Confirmed still holding as of later in the session.
- **Ruled out via investigation:** band steering (Split Bands is ON — `C4Somogyi-24` 2.4GHz and `C4Somogyi` 5GHz are genuinely separate SSIDs, not steered), MAC filtering (set to Allow-All), physical distance/signal (nodes are ~20 ft from router), USB/serial contention (both nodes were fully disconnected from laptop after flashing, flapping still occurred later).
- **Found and changed:** 2.4GHz WiFi Mode was set to `802.11 g/n/ax`. ESP32 (the chip in all Heltec boards, including CJG1/CJG2) has no 802.11ax support at all — mixed-mode APs including ax alongside older standards are a known source of intermittent-connect issues for legacy/simple WiFi chipsets. **Changed Mode to `802.11 g/n` only** (ax removed) as a single-variable test — saved and applied. Channel Selection was left on **Automatic** (not yet changed) so that if flapping stops, we know it was the Mode change specifically and not a combination of changes. Channel Bandwidth was already conservatively set to 20 (not 20/40) — left as is.
- **Confirmed unaffected by the Mode change:** the Pi 4B (cnjmesh1) and Pi Zero 2W (cnjmesh2) — neither supports 802.11ax regardless of band, so removing ax from the 2.4GHz mode list doesn't change how they connect. 5GHz devices (gaming consoles, TVs, etc. on `C4Somogyi`) are on a completely separate SSID/edit page, unaffected by this 2.4GHz-only change.
- **Xfinity gateway admin portal (10.0.0.1) notes for future reference:** contrary to widespread Xfinity forum reports that these settings are locked/greyed-out on modern gateways, **this particular gateway's `Gateway > Connection > Wi-Fi > Edit 2.4GHz` (and presumably Edit 5GHz) page DOES expose Mode, Channel Selection/Channel, Channel Bandwidth, and Security Mode as editable fields** — worth checking here directly rather than assuming they're locked based on general community reports.
- **Next step / open experiment:** monitor CJG1 and CJG2 over the next several days to see if the Mode change (ax removed) resolves the flapping. If flapping continues, the next single-variable test would be switching Channel Selection from Automatic to Manual (fixed channel — 1, 6, or 11) to rule out the router silently switching channels mid-connection as the cause. If neither router-side change resolves it, next escalation is a dedicated separate access point behind the Xfinity gateway, since Xfinity's automatic WiFi management is known to override/limit customer control in ways that can be difficult to fully diagnose from this admin portal alone.

### UPDATE — same day, ~2:25 PM: Live test results after Mode change
- **CJG2 (Heltec V3, 10.0.0.234) stabilized** — took about 5 minutes to settle after the Mode change/radio restart, then connected cleanly and stayed connected. No flapping observed since.
- **CJG1 (Heltec V4, 10.0.0.18) is still actively flapping** — directly observed cycling between "Not connected" and briefly-connected in the Meshtastic app in real time, confirmed via screenshots. This is a live, ongoing, rapid cycle — not just slow-to-settle like CJG2 was.
- **⚠️ CORRECTION to prior documentation:** earlier notes (and Charles's own recollection) had assumed CJG2 (the Heltec V3) was the historically flaky node. Based on today's direct observation, **it is CJG1 (the newer Heltec V4) that is currently flapping**, while CJG2 (V3) is now stable. This may mean: (a) CJG2's prior instability was genuinely fixed by today's firmware upgrade and/or Mode change, and CJG1 has a separate, previously-overshadowed or newer issue; (b) the two nodes are physically positioned differently in ways that matter (obstruction, power supply quality) independent of hardware generation; or (c) a V4-specific WiFi driver/hardware quirk not previously distinguished from V3 in past notes. Not yet determined which.
- **Mode change (ax removal) is confirmed NOT sufficient on its own to fix CJG1** — it fixed (or coincided with fixing) CJG2, but CJG1's flapping continued well after the change had time to settle.
- **Next steps for CJG1 specifically:** (1) check physical power supply quality/cable — brief brownouts can mimic this exact rapid connect/disconnect pattern; (2) check physical position/obstruction relative to router, even if raw distance is similar to CJG2's; (3) proceed with the already-planned Manual Channel Selection test (fixed channel 1/6/11) on the router, since Mode alone didn't resolve it.

**Power supply detail:** all nodes (CJG1, CJG2, and others) use SinitoAula 5V/1A (5W) USB wall adapters + etguuds braided USB-A→USB-C cables, both bought as multi-packs. Since CJG2 (now stable) is very likely on the same adapter/cable model as CJG1 (flapping), a model-wide power issue seems less likely — but an individual defective unit from the multi-pack (bad solder joint, worn connector, etc.) is still plausible and not yet ruled out. **Planned test (not yet done as of this session):** physically swap CJG1's specific adapter/cable with a different individual unit — ideally CJG2's — and observe whether flapping follows the node or stays with the original power hardware. If CJG1 stabilizes on different physical hardware, that confirms a bad individual unit. If it still flaps, power is likely not the cause and the Manual Channel Selection test is the next step.


- **Claude Code installed on cnjmesh1** ✅ — via npm (`npm install -g @anthropic-ai/claude-code`), v2.1.207, Node v24.14.0. Authenticated via OAuth to charles.somogyi@gmail.com (Claude Pro). Runs from `~/cnjmesh-scripts`, working folder trusted.
- **Public MQTT over Cloudflare Tunnel WSS — fully implemented and verified** ✅ — see "MQTT Public Access" section above for full detail. DNS CNAME added manually via Cloudflare dashboard (Charles's preference — avoids CLI Cloudflare auth), ingress rule added to cloudflared config.yml via direct bash/Python edit (not Claude Code — Charles opted for direct SSH commands for this one), cloudflared restarted cleanly. Verified working via local WS test, public WSS test, and phone-over-cellular test.
- **Found and fixed a stale `/etc/hosts` override** ✅ — was hijacking `mqtt.cnjmesh.me` IPv4 resolution to a stale Docker-internal IP, causing false "connection refused" when testing from cnjmesh1's own shell. Not a real IPv6 or DNS problem — see detail above. `/etc/hosts` has immutable attribute (`chattr +i`) due to cloud-init; remember to toggle it off/on around any future manual edits.
- **paho-mqtt installed** on cnjmesh1 (`pip install paho-mqtt --break-system-packages`) — useful for future MQTT testing/scripting since the packaged `mosquitto_sub` (v2.0.21) lacks WebSocket transport support.



### Quick Wins
1. **Explore LetsMesh.net integration** — see `docs/letsmesh-and-ozneteast-notes.md` for full research and starting point. Decided 2026-07-12 to pursue this path over (or alongside) the custom mqtt.cnjmesh.me broker for reaching other regional operators.
2. **CJG1 (Heltec V4) is still actively flapping** after the 2.4GHz Mode change (ax removed) — CJG2 (V3) stabilized from the same change, but CJG1 did not. Next test: check CJG1's power supply/cable and physical position, then try switching router Channel Selection from Automatic to Manual (fixed channel 1/6/11) if those don't explain it. See "UPDATE — same day, ~2:25 PM" under the July 13 investigation section above for full detail — note this corrects earlier assumption that CJG2/V3 was the flaky one; it's actually CJG1/V4.
3. Invite NJ MeshCore operators to join meshcore-nj-mqtt channel (share QR from meshcorehub.cnjmesh.me/channels)
4. Get Tilly and y0gurt to point their observers at mqtt.cnjmesh.me — or, per LetsMesh pivot, help them set up as LetsMesh observers with correct NJ IATA code instead
5. NWS alerts for MeshCore NJ Discord — verify on next real alert
6. NWS Middlesex focused forecasts for north/south channels
7. Add meshcore-packet-capture health check / auto-restart on Observer disconnect
8. Rotate the GitHub PAT that was pasted into chat this session (still valid, but exposed)
9. Reconcile remaining "Part 96" status doc details into this file — community contact notes and GitHub repos found (MeshCoreDiscordBridge, agessaman MQTT firmware fork, mesh-api)
10. Rotate meshuser/[REDACTED - broker password, scrubbed Aug 30 2026] (and/or meshdev/[REDACTED - broker password, scrubbed Aug 30 2026]) MQTT credentials now that mqtt.cnjmesh.me is publicly reachable over WSS

### Back Burner
- Remove dead MeshOmatic section from mosquitto.conf — verify first
- Remove dead meshshadow section from cloudflared config — verify first
- Rotate Discord webhook URLs — low priority
- Rotate MeshOmatic password — low priority

### Medium Projects
11. Node tagging in hub (KPR1, KPR2, Observer)
12. KPR1 retirement decision
13. Discord server security review
14. APRS Discord silent-alert monitor
15. T096 + Alfa mobile setup (needs SMA→RP-SMA adapter)
16. LoRa APRS 433MHz arriving July 14 — configure 433.775/62.5kHz
17. Broker-to-broker bridging with LV Mesh / SJ Mesh for meshcore-nj-mqtt
~~18. Upgrade Meshtastic gateway nodes CJG1 and CJG2 firmware~~ — **DONE 2026-07-13**, both upgraded to `2.7.24.472b14c` via serial. Did not resolve flapping on its own — see todo #2 above for the follow-up WiFi Mode investigation, which is the current active thread on this issue.

### Longer Projects
18. cnjmesh3 full setup — awaiting replacement Pi 3B+
19. cnjmesh3 becomes upstairs RF hub — Observer + KPR2 + LoRa APRS node
20. Client 1 replacement with RAK/WisMesh
21. Cross-mesh bridge via mesh-api
22. MeshOmatic relay script
23. KPR2 watchdog

---

## GitHub Repo
`github.com/charlessomogyi-eng/cnjmesh-scripts`
Cloned on cnjmesh1 at `~/cnjmesh-scripts`

## How to Start Each Claude Session
Say **"read my GitHub context file"** and Claude will run:
```
curl -s https://raw.githubusercontent.com/charlessomogyi-eng/cnjmesh-scripts/main/CLAUDE_CONTEXT.md
```
No re-explaining needed.

## How to End Each Claude Session
At the end of every session, Claude must:
1. Update the todo list in this file with completed items and any new items
2. Update the "What Was Done" section with changes made this session
3. Push the updated file to GitHub using the token Charles provides
4. Remind Charles to provide his GitHub token if not already given

---

## LoRa APRS / K2GIA-10 — Session July 14-15, 2026

### Infrastructure
- **K2GIA-10**: LilyGO T3 LoRa32 V1.6.1, reserved IP `10.0.0.74`, firmware CA2RXU_LoRa_iGate v3.2.4. Web UI at `http://10.0.0.74`, login `admin` / blank password (still needs a real password set).
- **aprs-tnc-web**: browser-based APRS messaging UI, deployed at `/opt/aprs-tnc-web` on cnjmesh1, port 8085. Built as a **local arm64 image** (`aprs-tnc-web-local:latest`) — the upstream `ghcr.io/sq2cpa/aprs-tnc-web` image is amd64-only and fails on the Pi's arm64 with `exec format error`. To rebuild: `cd /opt/aprs-tnc-web/repo && docker build -t aprs-tnc-web-local:latest .`, then `docker-compose.yaml` image line already points at the local tag.
- **lora-aprs-discord bridge**: `/opt/lora-aprs-discord/`. `.env` holds `DISCORD_WEBHOOK_LORA`, `DISCORD_WEBHOOK_LORA_MESHCORE` (both post to `lora-aprs-70cm` channel in the Central/South NJ Meshtastic Discord and the MeshCore-NJ Discord respectively), `SYSLOG_PORT=1514`.

### KEY ARCHITECTURE FINDING — read before doing more KISS work
K2GIA-10's KISS TCP server (port 8001) is **TX-injection only**. It accepts frames from a connected KISS client and transmits them over LoRa, but it does **not** echo transmitted or received frames back to any connected client — confirmed via a raw unfiltered 60-second socket sniff during an active message send (zero frames received). The "Accept own frames via KISS" toggle does NOT control this — per the firmware's own wiki, that toggle only affects whether the iGate accepts inbound frames from a TNC app sharing the iGate's own callsign; it's unrelated to echo/monitoring.

**Do not build any future LoRa monitoring/relay tooling on the KISS TCP port.** Use the syslog feed instead (see below).

### Working data source: syslog TX feed
K2GIA-10's built-in Syslog feature (Configuration page, Syslog section) broadcasts real-time log lines over UDP, including actual TX events with full packet content. Confirmed real-world format for a message-type TX:
```
<165>1 - K2GIA-10 CA2RXU_LoRa_iGate_3.2.4 - - - TX / MESSAGE / <FROM> ---> <TO> :<text>{<msgid>
```
Beacon-type TX events use a different format (no `MESSAGE /` marker) and are correctly ignored by the current regex.

K2GIA-10's Syslog Server/Port is currently set to `10.0.0.181` (cnjmesh1) port `1514` — previously was `lora.link9.net:1514` (the public LoRa-APRS.live aggregator; that's still a legitimate destination, worth eventually running *both* if a fan-out is wanted).

`lora-aprs-discord-bridge-v2.py` is deployed at `/opt/lora-aprs-discord/lora-aprs-discord-bridge-v2.py`, listens on UDP 1514, parses the MESSAGE format above, posts to both webhooks. **Not yet fully confirmed posting to Discord end-to-end** — last test was interrupted by the ANSRVR/APRS-IS investigation below. Verify this first next session: run the bridge, send a test message via aprs-tnc-web, confirm it actually lands in both Discord channels.

The old KISS-based bridge (`lora-aprs-discord-bridge.py`, v1) is obsolete — left in place but should not be run; superseded by the v2 syslog-based script.

### K2GIA-10 does NOT self-gate its own outgoing messages to APRS-IS
Confirmed via aprs.fi raw packet history for K2GIA-10 (50+ packets over 24hrs): every single entry was the identical periodic position beacon via `TCPIP*` — none of tonight's test messages (multiple self-addressed tests, a CQ broadcast, and two messages to `ANSRVR` for #APRSThursday) appeared there at all, despite APRS-IS connection being enabled and confirmed connected (`rotate.aprs2.net:14580`, valid passcode, "Gate APRS-IS Messages to RF" also on).

Working theory (not yet verified against firmware source): an iGate's gate-to-IS logic triggers off *received/decoded RF packets*, not off self-originated TX. The periodic beacon is gated via a separate dedicated "send beacon to APRS-IS" path that bypasses RX entirely, which is why beacons reach IS but locally-composed messages don't.

**Open item for next session:** check `richonguzman/LoRa_APRS_iGate` firmware source on GitHub directly to confirm or rule this out before spending money on hardware. If confirmed, the fix is a second, cheap ($15-25) ESP32 LoRa board running the same firmware as an RX-only iGate elsewhere in the house — it would genuinely receive K2GIA-10's real RF transmission (unlike K2GIA-10 hearing itself) and gate it normally. Not yet purchased — Charles wants the source-code check done first given past experience sinking effort into MQTT bridging before verifying feasibility (see May-June 2026 history).

### LoRa RF confirmed genuinely working
- Radio settings confirmed FCC-compliant: 433.775 MHz, SF12 (RX+TX), CR 4/5, BW 125kHz (RX+TX), 20dBm. Verified via search: no numeric bandwidth cap applies to LoRa's "unspecified digital code" modulation on 70cm under 47 CFR §97.307(f) — the 100kHz limit some people cite only applies to Baudot/AMTOR/ASCII.
- Syslog TX log entries independently confirm real transmissions matching aprs-tnc-web's retry counts — e.g. a message retried twice showed two separate `TX / MESSAGE` syslog lines.
- The "Aborted" status on every test message in aprs-tnc-web is expected, not a failure: all tests were self-addressed (to K2GIA-10 itself) or to `ANSRVR` which never received them (see above) — no ACK was ever possible in either case. Not a sign of RF failure.
- Nearest visible LoRa APRS iGate on lora-aprs.live map: KD2ZHO-2 near Newark/Bloomfield NJ, ~30+ miles away. Realistic likely reason K2GIA-10 hasn't heard anyone in 38+ days: genuine lack of nearby users on this mode/band, not a config problem. Stock antenna range is more like 5-15 miles suburban.

### Also unsubscribed from #APRSThursday HOTG group tonight
Sent `CQ HOTG ...` test messages to `ANSRVR` (checked in), then sent `U HOTG` to unsubscribe once we determined the check-in likely never reached APRS-IS anyway (per the self-gating issue above). If the check-in silently succeeded despite that, the unsubscribe covers it either way.

### Not yet done (carried over from July 14 handoff, still pending)
- Roof UHF/VHF antenna swap test for K2GIA-10 (temporarily disconnect UV-5RM, connect K2GIA-10 via PL-259-to-SMA-male adapter) — still the best next real-world range test once/if a second iGate or the source-code check resolves the self-gating question.
- K2GIA-10 web UI admin password still not set (still `admin`/blank).

---

### CONFIRMED (post-session follow-up): self-gating is a genuine firmware limitation, not a missed setting

Checked richonguzman/LoRa_APRS_iGate wiki and GitHub discussions directly:
- Wiki, iGate Configuration page: "Enable APRS-IS Connection: to upload all Rx LoRa packets." -- RX only, explicit.
- Wiki, describing stationMode 2 (what K2GIA-10 runs): "Rx will be sent to APRS-IS, Messages will be sent via Lora." -- confirms the RX-to-IS / TX-to-RF split directly from the developer's own docs.
- GitHub Discussion #214 ("Add API to send APRS messages from igate") is an OPEN feature request asking the developer to add exactly this capability. Developer response: "sure can do! but give me a few days..." -- confirms this does not exist in the firmware as of the discussion. Not a config we missed; a feature that hasn't been built yet.

**Conclusion: the second RX-only iGate plan is correct and necessary, not a workaround for a misconfiguration.** Cheap ESP32 LoRa board (5-25), same firmware, same LoRa radio params (433.775MHz/SF12/BW125k/CR5) as K2GIA-10, own callsign/SSID, Enable LoRa TX OFF, Enable APRS-IS Connection ON with its own passcode. No KISS/TNC setup needed -- just RX + gate. Can sit anywhere in the house with WiFi/USB power; does not need to run on/through either Pi.

---

### cnjmesh3 REPLACEMENT hardware live -- July 16, 2026

Original cnjmesh3 Pi 3B+ unit was faulty (kernel panics), returned to vendor. Replacement Pi 3B+ arrived and is now up.

- New IP: 10.0.0.186 (DHCP-assigned, reserved) -- NOT 10.0.0.133 as the old context entry says. New hardware has a new MAC (B8:27:EB:62:6C:5A), old .133 reservation was bound to the dead unit's MAC and is now orphaned/irrelevant.
- Freshly flashed via Raspberry Pi Imager (Pi OS Lite 64-bit), hostname cnjmesh3, user somog, SSH enabled w/ password auth, WiFi C4Somogyi-24 configured during imaging.
- SSH login confirmed working: ssh somog@10.0.0.186
- Nothing installed yet -- clean slate. Note: initial flash attempts stalled repeatedly at 7-10% (bad state on the laptop, not the SD cards/reader/hardware -- confirmed by testing 2 different cards, 2 different USB ports, with and without caddy, all failing identically). Laptop reboot fixed it; root cause was likely memory pressure (86% RAM used, 115 background processes) rather than anything card/reader-related. If this recurs, reboot the laptop before troubleshooting hardware.

### cnjmesh3 role (per existing plan, item 19 -- confirmed correct, reaffirmed 2026-07-16)
cnjmesh3 = upstairs RF hardware hub. Physically local to where the 2nd-story window antenna feeds are, so it can serially connect: MeshCore Observer, KPR2 repeater, and (new) the second LoRa APRS iGate node (once that hardware arrives -- ordered 2026-07-15, see LoRa APRS section above).

General principle for the cnjmesh1/cnjmesh3 split going forward: things that need a physical/serial connection to RF hardware in the upstairs room move to cnjmesh3. Pure software/dashboard services that don't need to be physically near any radio can stay on cnjmesh1. Corescope, MeshCore Hub, and MeshOmatic all need to stay in mind during this migration -- not yet decided which of these move vs. stay; MeshCore Hub in particular likely needs to move to cnjmesh3 since it talks to the Observer over USB serial, but this needs confirming, not assumed. Not yet decided whether KPR2 needs an actual serial/USB connection to cnjmesh3 (it's a repeater -- typically standalone RF-only, no host connection needed) or whether Charles means something else by "serially connect... kpr2" -- clarify next session before doing this migration work.

Not yet planned/built: actual list of what to install on cnjmesh3 (Docker, MeshCore Hub stack, etc.) -- next session's starting task.

### 2nd LoRa APRS node -- antenna placement decided
K2GIA-10 currently runs an Abree dual-band whip (~$20, decent rated antenna -- corrected from earlier note that called it a "stock/stub" antenna, which was inaccurate) -- not connected to the good grounded roof UHF/VHF feed (that's dedicated to graywolf/UV-5R M).

Decision: the new 2nd LoRa APRS RX-only iGate will use an indoor antenna for now, likely placed in the garage. Reasoning: its only job is to hear K2GIA-10 within the same house (a short indoor hop), not reach distant stations -- a much lower bar than K2GIA-10's own long-range iGate duty. Charles already has extensive antenna infrastructure on the house (roof UHF/VHF + Meshtastic antennas via grounded bus-bar project box, 2 Meshtastic gateway antennas + KPR2 antenna out 2nd-story windows, Observer antenna to be added upstairs too) and does not have unlimited space/desire for more outdoor penetrations right now. Test indoor-to-indoor first once both nodes are running; if the new node can't hear K2GIA-10 reliably, fall back to the already-planned roof-antenna swap test for K2GIA-10 (see earlier LoRa APRS section -- coax loss math already confirmed clean for that swap).

### Clarified: 2nd LoRa node does NOT fix APRSdroid
Important distinction Charles raised and worth keeping straight: the 2nd LoRa iGate solves the self-gating problem (messages reaching APRS-IS), but does NOT change APRSdroid's fundamental limitation -- APRSdroid still cannot speak TCP/IP KISS at all (only Bluetooth-Serial TNC, direct APRS-IS, AFSK, Kenwood). K2GIA-10 has no Bluetooth, only TCP KISS. These are two unrelated problems. aprs-tnc-web (browser tool) remains the way to compose/send LoRa APRS messages from a computer; a dedicated tracker board (e.g. T-Deck Plus) remains the option for phone-free standalone messaging, per the original July 14 handoff doc.

---

### New to-dos -- July 16, 2026 (end of session)

**KPR1 retirement.** Charles doesn't want to run 2 MeshCore repeaters going forward, especially with KPR1 stuck in the garage (worse location than KPR2). Plan: retire/decommission KPR1. Not yet scheduled -- needs a session to actually pull it down and update any docs/dashboards referencing it (CoreScope, MeshCore Hub node list, this context file's KPR1 entry, etc.).

**Replace Kendall Park Client 1 (currently old/junked Heltec V3).** This is the device the meshcore-mqtt bridge on cnjmesh1 connects to via /dev/ttyUSB2 -- already flagged as having a serial flapping issue, already planned for replacement with a Heltec V4 or second WisMesh Pocket (see meshcore-mqtt bridge notes above). New idea from Charles: check if the V3's old case still exists and is intact -- if so, could reuse the V3 itself (not junk it) as a portable/movable MeshCore client rather than buying new hardware for that role. Worth checking case condition before deciding whether to buy new hardware or refurbish the V3.

**Correction logged this session:** MeshCore tooling (Observer, KPR1/KPR2, meshcore-mqtt bridge, CoreScope) does NOT feed Malla or meshview -- those are Meshtastic-only tools fed by CJG1/CJG2 via Mosquitto MQTT. MeshCore has its own separate toolchain (CoreScope, MeshCore Hub, mesh-discord-shim's MeshCore relays). Keep these two ecosystems straight going forward -- don't conflate them.

### New to-dos — July 17, 2026 (from sidebar chat: MeshCore regioning, radio tuning, CoreScope incident, watchdog)

**Radio tuning (KPR1, KPR2, Observer):** Apply the Capital District Mesh radio-tuning whitepaper (cdme.sh/repeaters/radio-tuning-whitepaper) §9.4.2 table to CNJ Mesh repeaters. First step: gather each repeater's current SNR-positive neighbor count (via CoreScope or CLI), then generate the specific `set txdelay` / `set direct.txdelay` / `set rxdelay` values per repeater based on that count. Paper's proposed new static defaults if not doing per-repeater tuning: `txdelay=1.1`, `direct.txdelay=0.5`, `rxdelay=2`. Not yet started — neighbor counts not yet gathered.

**CoreScope data-pipeline outage — diagnosed, not resolved.** Dashboard showing 0 Transmissions/Nodes/Last-24h while historical counts (37 Observers) persist — points to a live ingest failure (MQTT broker connection or CoreScope-side), not the "No packets from meshomatic" banner (confirmed a red herring, Meshomatic contact isn't a CoreScope dependency). Diagnostic commands to run:
```bash
docker ps | grep corescope
docker logs corescope --tail 150 | grep -iE "mqtt|connect|disconnect|error"
mosquitto_sub -h localhost -p 1883 -t '#' -v -C 10
docker logs $(docker ps -qf name=mosquitto) --tail 200
```
If `mosquitto_sub` shows no traffic, problem is upstream (broker/publishers). If traffic's present but dashboard still zeroed, try `docker restart corescope`.

**Deploy cnj-watchdog.** Built in a separate session (files in that session's outputs: `watchdog.py`, `.env.example`, `cnj-watchdog.service`, `cnj-watchdog.timer`, `README.md`) — a custom Python watchdog that listens briefly on the MQTT broker each run, tracks idle time across runs via `state.json`, checks configured Docker containers, and alerts to Discord only on state change (down→alert, recovered→alert). Chosen over Uptime Kuma specifically because CoreScope's own incident showed its web server stayed up even while the data pipeline was dead — a simple port/HTTP check would have missed it; this watchdog checks the real MQTT data path instead. Not yet deployed. Deployment steps: copy files to `/opt/cnj-watchdog` on cnjmesh1, configure `.env` (real Discord webhook URL + actual container names, confirm via `docker ps --format '{{.Names}}'`), enable systemd timer, verify via `systemctl list-timers` + `journalctl`.

**MeshCore regioning — talking points to bring back to NY/NE Mesh Discord.** Not yet actioned. Key points to raise: (1) push for nested region hierarchy, not flat namespace; (2) geography should win over political boundaries where real communities overlap; (3) don't let a short Discord poll lock in long-term technical naming/hierarchy without seeing a full proposal doc; (4) CNJ Mesh (300+ nodes) is positioned to propose its own regional naming convention (e.g. `us` → `nj` → `cnj`/`nnj`/`snj` → local metro) rather than just adopting another region's scheme; (5) explicit ask for a cross-border NJ/PA tag (e.g. `lv-cnj`) so LVMesh (Pennsylvania, in RF range of CNJ Mesh) doesn't get isolated by a state-line-drawn region boundary. Background: MeshCore's protocol-level regions are sender-chosen, opt-in, non-enforced tags (up to ~32 per repeater) — separate and distinct from MeshMapper's own unrelated "regions" concept (administrative coverage-map boundaries, doesn't affect routing). MeshMapper itself evaluated and deemed not needed for CNJ Mesh — it's a wardriving/drive-tested-coverage tool, different niche than CoreScope/MeshCore Hub/Meshomatic's live monitoring.


### cnjmesh3 upstairs RF hub — Observer + KPR2 migration COMPLETE — July 17, 2026

**Completed:**
- Docker installed on cnjmesh3 (v29.6.2, arm64), confirmed working without sudo (docker group applied).
- **Observer (WisMesh Pocket v2, RAK4631)** physically relocated upstairs to cnjmesh3, connected via USB at `/dev/ttyACM0` (confirmed via dmesg: `Product: WisCore RAK4631 Board`, serial `06308D8BE14915FD`). `meshcore-packet-capture` deployed via docker run (privileged, --group-add dialout, --device /dev/ttyACM0), config.d copied directly from cnjmesh1 (`10-letsmesh.toml`, `20-meshomatic.toml`, `30-local.toml` — all unchanged, since `30-local.toml` already targeted `10.0.0.181:1883`, which is correct for cnjmesh3 too). Confirmed live: connected to all 4 brokers (letsmesh-us, letsmesh-eu, meshomatic, local), actively capturing real packets with SNR/RSSI data.
- **KPR2 (Heltec V4 MeshCore repeater)** physically relocated upstairs to cnjmesh3, connected via USB at `/dev/ttyACM1` (confirmed via dmesg: `heltec_wifi_lora_32 v4`, serial `E8F60AC9DEB4`). `meshcore-mqtt` bridge built from source (`git clone https://github.com/ipnet-mesh/meshcore-mqtt.git` → `docker build -t meshcore-mqtt:local .`) since the running instance on cnjmesh1 is a custom local build, not the public ghcr.io image. Deployed via docker run pointed at `/dev/ttyACM1`, MQTT_BROKER=10.0.0.181, using the actual working credentials from cnjmesh1's live container (`meshdev`/`[REDACTED - broker password, scrubbed Aug 30 2026]` — note: this differs from what's in cnjmesh1's `.env.docker` file on disk, which says `meshuser` — the live container was evidently started a different way; `meshdev`/`[REDACTED - broker password, scrubbed Aug 30 2026]` is the confirmed-working pair). Confirmed live: connected to MQTT broker, serial connection to `/dev/ttyACM1` established, subscribed to all configured events.

**Architecture decision (locked in):** Mosquitto broker, MeshCore Hub, and CoreScope all **stay on cnjmesh1** — no reason to run a second broker or move the dashboard/hub services, since cnjmesh3's two new containers just publish outward to cnjmesh1's existing broker over the LAN (`10.0.0.181:1883`). cnjmesh3's role is purely: physically host devices that need a local USB/serial connection (Observer, KPR2), nothing else.

**K2GIA-10 explicitly NOT moved to cnjmesh3** — stays connected to cnjmesh1 via USB for now. Separate, not-yet-started task: physically relocate K2GIA-10 upstairs for antenna height (it's WiFi-based/standalone, no serial dependency on any Pi, so this is purely a placement/antenna task, independent of the cnjmesh3 serial migration).

**Also completed this session (quick hits):**
- K2GIA-10 web UI admin password set (was blank since initial setup — fixed via toggling "Web interface authentication" off/on to unstick a frozen password field, then setting a real password).
- graywolf-discord-bridge watchdog confirmed working end-to-end via an actual timer fire (not just a manual script run) — stopped the bridge, waited for the 5-min timer, confirmed both auto-restart and the Discord alert landed correctly.

### New to-dos — July 17, 2026 (post-cnjmesh3-migration)

**Verify CoreScope, MeshCore Hub, and Meshomatic still working correctly after the Observer/KPR2 move.** Charles flagged that Observer was previously registered with Meshomatic and wasn't sure if anything about that registration is tied to Observer's prior physical host (cnjmesh1). Working theory: Observer's Meshomatic/letsmesh registration is tied to the Observer's own identity (IATA code "CNJ", pubkey A8C40BF3) via the packet-capture config, not to which Pi it's physically plugged into — so this should be unaffected by the move. Not yet confirmed live — check next session.

**Add monitoring/watchdogs to cnjmesh3.** Charles uses **UptimeRobot** (not Uptime Kuma) for cnjmesh1's existing monitoring. Neither new cnjmesh3 container (meshcore-packet-capture, meshcore-mqtt-bridge) exposes a web UI/HTTP endpoint, so there's nothing for UptimeRobot's normal pull-based checks to hit. Recommended approach: UptimeRobot **push/heartbeat monitoring** (cnjmesh3 pings UptimeRobot periodically via a cron job) rather than extending the Cloudflare Tunnel to cnjmesh3 — no need to build a fake HTTP endpoint just to satisfy a pull-based checker. Not yet built.

**Cloudflare Tunnel exposure for cnjmesh3 — resolved as not needed for now.** Neither current cnjmesh3 service needs public/Cloudflare access. Revisit only if a future service on cnjmesh3 needs one.

**K2GIA-10 upstairs relocation for antenna height** — not yet started, separate task from the cnjmesh3 serial migration (see above).


---

## Session — July 17, 2026 (evening/night): CoreScope root-cause fix, watchdogs, cnjmesh3 completion, community outreach

### CONFIRMED WORKING — Meshomatic, LetsMesh, MeshCore Hub verification after cnjmesh3 migration
Verified via CoreScope logs that Observer's move to cnjmesh3 did NOT break anything:
- `[local]` MQTT source connects and subscribes cleanly to the real broker
- `[meshomatic]` source connected, actively receiving status/foreign-advert traffic
- Both `letsmesh-us` and `letsmesh-eu` confirmed connected with JWT on-device auth in meshcore-packet-capture logs on cnjmesh3
- MeshCore Hub (3 containers: collector, web, api) all healthy on cnjmesh1, unaffected

### MAJOR FIND — CoreScope 8+ day data outage: ROOT CAUSE FOUND AND FIXED

**Symptom:** CoreScope dashboard showing 0 Transmissions/0 Nodes/0 Last-24h for 8+ days (12883+ min per the "No packets from meshomatic" banner), while historical counts (37 Observers) persisted. This was the same unresolved issue flagged in an earlier sidebar chat — now actually fixed.

**Root cause:** CoreScope's `local` MQTT source in `/home/somog/meshcore-data/config.json` was configured as `mqtt://localhost:1883`. CoreScope runs its **own embedded MQTT broker** inside its own container (confirmed via `docker exec corescope netstat -tlnp` showing something listening on container-internal port 1883, and the container's port mapping `1884->1883/tcp`). Because CoreScope's container runs in Docker's default `bridge` network mode (isolated network namespace), `localhost:1883` inside that container resolved to **its own internal broker**, not cnjmesh1's real Mosquitto. It was talking to itself — clean connects, clean subscribes, zero real messages, forever. `allow_anonymous false` on the real broker meant an anonymous connection (which is what `local` source was using, no credentials configured) would have failed outright if it had ever actually reached the real broker — it never did, so no auth error ever surfaced either.

**Fix applied:**
1. Backed up original config: `docker exec corescope cat /app/data/config.json > /tmp/corescope-config-backup.json` (on cnjmesh1)
2. Confirmed the Docker bridge gateway IP from inside the container: `docker exec corescope ip route | grep default` → `172.17.0.1`
3. Edited `/home/somog/meshcore-data/config.json` (host-side bind-mounted file) via Python: changed the `local` mqttSources entry's `broker` from `mqtt://localhost:1883` to `mqtt://172.17.0.1:1883`, added `username: meshdev`, `password: [REDACTED - broker password, scrubbed Aug 30 2026]` (same creds already used by other services)
4. `docker restart corescope`
5. **Confirmed fixed** — logs show `MQTT [local] connected to tcp://172.17.0.1:1883`, followed by real `foreign advert` and `status` messages flowing in, `[broadcast] sending N packets to N clients` events firing. Dashboard should now show live Transmissions/Nodes/Last-24h counts climbing instead of stuck at zero. This fix persisted through a container restart, confirming it's not just an in-memory fluke.

**Note on the also-broken `lincomatic` and `wsmqtt` mqttSources entries in the same config file:** these are leftover example/template entries with fake credentials (`your-username`/`your-password`, `wsmqtt.example.com`) — NOT real Charles infrastructure, safe to ignore or clean up later, not part of tonight's outage.

### cnj-corescope-watchdog — BUILT AND DEPLOYED (on cnjmesh1)
New monitoring specifically for the failure mode just found — checks CoreScope's own `[ingestor] [stats] tx_inserted=N ...` log line (printed roughly every 5 min) and alerts if `tx_inserted` stops climbing, which is a genuine "is data actually flowing" check (unlike a port/HTTP check, which would have shown "healthy" the whole 8-day outage since CoreScope's web server stayed up throughout).

Files:
- `/opt/corescope-watchdog/watchdog.sh`
- `/opt/corescope-watchdog/state.json` (auto-created, tracks last_value/stall_count/alerted)
- `/etc/systemd/system/corescope-watchdog.service`
- `/etc/systemd/system/corescope-watchdog.timer` (OnBootSec=2min, OnUnitActiveSec=5min)

**Alerts post to a NEW dedicated Discord webhook/channel** — `#cnjmesh` in the "CNJ Mesh various meshes" server, webhook created 2026-07-17 by somogyic. This channel is intended going forward as the general home for CNJ-MeshCore-related alerts (not just CoreScope). Webhook URL is in the watchdog script itself (`/opt/corescope-watchdog/watchdog.sh`) — do not lose track of this webhook if that script is ever rebuilt.

**Three real bugs found and fixed while building this script tonight — same watchdog script, three separate root causes, all now resolved:**
1. `--tail 200` was too shallow — CoreScope logs so many Meshomatic status lines (~1/sec) that 200 lines only covered ~3 min, but `[stats]` only prints every ~5 min. Fixed: bumped to `--tail 2000`.
2. `2>/dev/null` on the `docker logs corescope` command was discarding almost the entire log stream. **CoreScope logs almost everything to stderr, not stdout** — confirmed via `docker logs corescope --tail 2000 2>/dev/null | wc -l` (32 lines) vs `docker logs corescope --tail 2000 | wc -l` (thousands). Fixed: removed the `2>/dev/null` suppression.
3. Even after removing `2>/dev/null`, `$LATEST` still came back empty — because bash's `$(...)` command substitution only captures **stdout**, not stderr, by default; removing a redirect just let stderr flow to the terminal instead of being captured. Fixed: added `2>&1` inside the substitution specifically (`docker logs corescope --tail 2000 2>&1 | grep ...`) so stderr gets merged into stdout *before* being captured.

**Confirmed working end to end:** manual run produced a real `state.json` (`{"last_value": 12, "stall_count": 0, "alerted": false}`), timer installed and fired its first scheduled run cleanly.

### cnjmesh3 — Observer + KPR2 migration: FULLY COMPLETE (carried over from earlier tonight, now also verified downstream)
See the earlier same-day entry above for full build detail (Docker install, physical USB moves, meshcore-packet-capture and meshcore-mqtt-bridge deployment). Tonight's additional confirmation: the whole downstream chain (Meshomatic, LetsMesh, MeshCore Hub, and now CoreScope once its unrelated pre-existing bug was fixed) all correctly receive data that originates from cnjmesh3, proving the "cnjmesh3 publishes outward to cnjmesh1's broker over the LAN" architecture decision was sound.

### Quick hits completed tonight
- K2GIA-10 web UI real password set (was blank) — required toggling "Web interface authentication" off/on first to unstick a frozen password field
- graywolf-discord-bridge watchdog: confirmed firing correctly via the actual systemd timer (not just manual script execution) — stopped the bridge, waited for the real 5-min timer, confirmed both auto-restart and Discord alert landed
- graywolf-discord-bridge watchdog: hostname `cnjmesh1` removed from the alert message text (Charles doesn't want the Pi hostname published to the Discord community) — logic unchanged, `sed` edit only

### Community outreach — Tilly message drafted (NOT YET SENT)
Charles wants to reach out to Tilly (MeshOmatic admin, based in Old Bridge NJ — east of Kendall Park) about testing MQTT connectivity to `mqtt.cnjmesh.me`. Final drafted message (ready to send, Charles has not sent yet):

> "Hey Tilly — following up on the MQTT bridging convo from a while back. Since you mentioned that goes against MeshCore's core design, I didn't pursue a bridge — but I did make my broker (mqtt.cnjmesh.me) publicly reachable over WSS/port 443 via Cloudflare Tunnel, no port forwarding or VPN needed on your end.
>
> If you're up for it: point CoreScope (or an observer) at:
> Broker: mqtt.cnjmesh.me
> Port: 443
> Transport: WebSocket Secure (wss)
>
> I'll send credentials whenever's good. If we tie in both ways — you pulling from my broker and me pulling from yours — you'd see what my observer sees and I'd see what your observer sees, so we'd both get a wider combined picture in CoreScope than either of us has alone.
>
> None of this is urgent or important — just floating it. No worries at all if you're not up for it or don't want to go down this path right now."

**Important scope-setting established this session, worth remembering for any future community outreach:** MQTT connectivity to `mqtt.cnjmesh.me` (or LetsMesh) provides **shared visibility/analytics only** — it does NOT enable actual cross-network messaging or a real RF bridge. This is architectural in MeshCore (Tilly's own prior confirmation: "goes against the core of MC"), not a config limitation. The only theoretical path to real MQTT-to-RF bridging is the agessaman MQTT firmware fork, which is NOT yet merged upstream and would require non-standard firmware on repeaters. Similarly clarified tonight: if Charles and ozneteast both report into LetsMesh as observers, they get a shared benefit through **LetsMesh's own global map/analyzer tools** (seeing both coverage areas together) — but this does NOT unlock direct messaging between them either; same architectural ceiling applies regardless of which broker/aggregator is used.

**⚠️ Still outstanding before sending outreach messages to Tilly/ozneteast/y0gurt:** credentials (`meshuser`/`meshdev` + `[REDACTED - broker password, scrubbed Aug 30 2026]` password) need rotating before being shared further externally — this was already flagged as overdue back in the July 12-13 session ("rotate meshuser/[REDACTED - broker password, scrubbed Aug 30 2026]... now that mqtt.cnjmesh.me is publicly reachable over WSS") and remains undone. Sharing the current credentials with three more external people makes this more urgent, not less.

### New to-dos — July 17, 2026 (end of session)

1. **Rotate `meshuser`/`meshdev` MQTT credentials** on cnjmesh1's Mosquitto before sending the Tilly (or any future ozneteast/y0gurt) outreach message — carried-over overdue item, now higher priority given external sharing is imminent.
2. **Send the drafted Tilly message** (see above) once credentials are rotated — get his CoreScope/observer pointed at `mqtt.cnjmesh.me:443` (wss), confirm two-way visibility works.
3. **Clean up the fake/template `lincomatic` and `wsmqtt` entries** in CoreScope's `mqttSources[]` config (`/home/somog/meshcore-data/config.json`) — not real infrastructure, currently generating harmless but noisy repeated connection-attempt log spam every ~30s.
4. **Confirm CoreScope dashboard is now actually showing live data** (Transmissions/Nodes/Last-24h counts climbing) from the browser/UI itself, not just from log evidence — quick visual sanity check, not yet done.
5. Everything else carried over from the earlier July 17 entries above (radio tuning, KPR1 retirement, Client 1 replacement, MeshCore regioning talking points, K2GIA-10 upstairs relocation) remains open and untouched tonight.


---

## Session addendum — July 17, 2026 (LetsMesh investigation + reference tools)

### LetsMesh map/observer investigation — findings, unresolved
- Confirmed via `analyzer.letsmesh.net/status/observers?region=CNJ`: "CNJ Mesh Observer" (pubkey A8C40BF3...3A26B975) shows **ONLINE**, region correctly tagged **CNJ** (not JVI — resolves earlier ambiguity from the same-day entry above).
- LetsMesh map (`analyzer.letsmesh.net/map`) zoomed to NJ shows solid statewide node density — NW corner near Sparta down through Trenton/Philly-Camden area, coastal presence from Sandy Hook down to Atlantic City. Good shareable content for Discord if desired.
- **Packets page** (`analyzer.letsmesh.net/packets` or similar route) initially showed "0 packets" / "No packets found" with a "Reconnect" button showing red — this was a **disconnected live WebSocket feed**, not a real data problem. Mobile browsers commonly suspend background WebSocket connections when a tab isn't in the foreground; hitting "Reconnect" is the fix, not a config issue on Charles's end.
- After reconnecting: **Latest 500 Packets, all tagged region CNJ, real current timestamps (~3:40-3:47 PM same day)** — Adverts, TextMessages, GroupText, Responses all actively flowing. This contradicts the earlier-noted "38+ days since last heard a station directly" from Observer's own local syslog — **not reconciled**, worth investigating next session which figure is actually accurate (stale old log line vs. genuinely fresh CNJ regional activity Observer is now hearing).
- **Still NOT showing on the map itself** despite packets clearly flowing on the Packets page — unresolved, Charles chose not to dig further tonight. Worth checking next session: map-specific filters/toggles, data lag between packets feed and map rendering, or whether map only plots certain packet/node types.
- **KB2EAR-2 (known-nearby MeshCore repeater, ~772m from Charles per existing notes) is NOT appearing** in the CNJ packet feed — genuinely odd given the very close range. Not urgent, but flagged as worth checking: whether it's simply not advertising in the observed window, a "Group by Hash" deduplication/display quirk, or an "All Observers" filter scoping issue (the packets page may only be showing what Charles's own Observer heard, not what *any* observer heard — needs confirming next session).
- **Clarified: packet/map data is per-Observer, not a directory of "everyone in the region."** A node only appears if it was actually heard on RF by *some* observer within the displayed dataset — it's not self-reported/opt-in the way a directory listing would be.

### GitHub tools for future MQTT/bridging reference — SAVED, not yet evaluated in depth
Three projects flagged across earlier sessions as relevant if Charles wants to revisit "open up MQTT communications" further:

1. **agessaman's MQTT firmware fork** — modified MeshCore *repeater* firmware with MQTT support built directly in. This is the only one of the three that could theoretically enable genuine two-way MQTT-to-RF bridging (message in via MQTT, real LoRa transmission out) — the capability stock MeshCore firmware doesn't have. **Status: NOT yet merged upstream.** Would require flashing non-standard firmware onto a repeater, no official community support.
2. **mr-tbot's mesh-api** — cross-mesh bridging, AI-on-mesh, emergency alerts. Broader scope, not yet actually investigated in any session — only named/filed.
3. **MeshCoreDiscordBridge (Hude06)** — bidirectional Discord bridge via serial connection. Different problem than MQTT-to-RF bridging (this connects MeshCore directly to Discord, not to another MQTT-based mesh network) — most directly relevant to the new to-do below.

None of these three have been cloned, tested, or evaluated for current maturity/viability — purely reference pointers for a future session.

### New to-do — tinkering project, explicitly low priority
Charles wants to test: **sending MeshCore messages to a Discord channel and vice versa** (Discord → MeshCore). Explicitly framed as "not important, worth a test for the sake of tinkering" — no urgency, casual experiment. **MeshCoreDiscordBridge (Hude06)** above is the most obviously relevant starting point for this, given it's specifically a bidirectional Discord↔MeshCore bridge via serial — worth looking at first when Charles wants to pick this up.


---

## New to-dos — July 21, 2026 (cnjmesh1 hardware failure, pending recovery)

**cnjmesh1 hardware failure — CONFIRMED, board replacement ordered.**
- Root cause chain: root filesystem hit 100% (disk-full), followed by a manual hard power cycle mid-write while services were crash-looping. This is the suspected trigger for corrupting the Pi 4's bootloader EEPROM.
- Diagnosis fully ruled out: SD card (tested 3 different cards — original, old backup, fresh Pi OS Lite 64-bit flash — all showed zero green LED), official power supply (confirmed correct 5.1V/3A unit), monitor/cable (tested on 2 different monitors, both showed no signal), and EEPROM corruption (attempted official `rpi-eeprom-recovery` SD card process — zero green LED even during recovery attempt, meaning the board itself has a genuine hardware fault, not a recoverable EEPROM issue).
- **Replacement Pi 4 board ordered July 21.** Original SD card (last confirmed good backup July 12-13, plus subsequent config changes) is intact and should boot normally once the new board arrives — no reimaging needed.
- **When new board arrives:** (1) insert original SD card, boot, verify services come up; (2) restore SJMesh bridge config into `/opt/stacks/mqtt/config/mosquitto.conf` on cnjmesh1 from `docs/sjmesh-bridge-backup.md` (already committed to this repo); (3) manually redo CoreScope's `config.json` local MQTT source fix (`mqtt://172.17.0.1:1883`, `meshdev`/`[REDACTED - broker password, scrubbed Aug 30 2026]` creds) — NOT backed up anywhere, was lost with the dead board; (4) corescope-watchdog's `state.json` — not backed up, safe to lose/regenerate; (5) confirm SJMesh bridge, CoreScope, MeshCore Hub, meshview, Malla, mesh-discord-shim, Graywolf APRS all come back healthy.
- **What stayed up during the outage (confirmed via git 2026-07-20 notes):** MeshOmatic and LetsMesh (both US and EU) — cnjmesh3's Observer/KPR2 connect to these directly, independent of cnjmesh1's broker. Everything else (Mosquitto/MQTT, MeshCore Hub, CoreScope, mesh-discord-shim, meshview, Malla, Graywolf) was fully down for the duration.

**New: build and deploy a disk + temperature watchdog for all three Pis.**
- Purpose: directly prevents recurrence of the July 19-20 disk-full → hard power cut → dead board failure chain.
- Design (matching existing watchdog pattern — Python + systemd timer, alert-only on state change, posts to `#cnjmesh` Discord webhook):
  - Disk usage: warning at 80%, urgent at 90% (via `shutil.disk_usage('/')`)
  - Temperature: warning at 70°C, urgent at 80°C (via `vcgencmd measure_temp`) — Pi 4/3 throttle around 80°C
- Deployable to cnjmesh2 and cnjmesh3 immediately (both currently up); add to cnjmesh1 once the new board is stable.
- Not yet built.


**KPR1 retirement — now confirmed, queued for cleanup once cnjmesh1 is back.**
- MC companion reconnected to wall power July 21, back on MC network — unrelated to cnjmesh1 outage.
- KPR1 will NOT be reconnected once cnjmesh1's new board is up. Effectively retired as of this outage.
- Cleanup needed once cnjmesh1 is back and stable (documentation only, nothing urgent/destructive):
  1. Mark KPR1 row in this file's device table as retired/decommissioned
  2. Flip KPR1 to ARCHIVED status in the `whorepeated` tool
  3. Mark KPR1 as retired/offline in CoreScope's node list, if it has that concept
  4. Mark KPR1 as retired/offline in MeshCore Hub's node list, if applicable
  5. `/dev/ttyUSB1` on cnjmesh1 becomes free once KPR1's physically disconnected — relevant if that port gets reused later
- No community Discord announcement planned — Charles's call, not considered necessary for this repeater.


---

## Antenna inventory and placement constraints — July 21, 2026

Full picture logged for future reference, since antenna real estate is now fully allocated and any new hardware placement decisions need to work around this.

**Fixed constraint (top priority, non-negotiable):** Icom 2730 requires a rooftop UHF/VHF antenna at all times. This is Charles's primary radio and takes precedence over any other device competing for the same roof position.

**Current allocation:**

| Antenna / Location | Device(s) | Notes |
|---|---|---|
| Comet GP3 (roof, UHF/VHF) | Icom 2730 | Dedicated, not shared — this is the fixed constraint above |
| Separate roof antenna | KPN6 (LoRa Meshtastic node) | |
| Alfa antenna (2nd floor, out window) | CJG1, CJG2 | Both Meshtastic gateways |
| 2nd floor, out window | MC Observer, KPR2 | MeshCore hardware |

**Graywolf APRS (K2GIA-M, UV-5R M + Digirig) — decision made this session:**
- Previously used the good rooftop UHF/VHF feed shared conceptually with the Icom 2730 setup — but Charles has decided this is not sustainable; the rooftop antenna needs to stay fully dedicated to the Icom 2730.
- **Plan:** move Graywolf (UV-5R M + Digirig) upstairs to cnjmesh3's location, on a whip antenna — not rooftop.
- **Accepted tradeoff:** meaningfully reduced RF range/coverage for APRS digipeating and iGate traffic vs. rooftop gain. Considered acceptable given the roof antenna's higher-priority use.
- **What's needed:** UV-5R M + Digirig physically relocate to cnjmesh3, connected via USB same as today (RTS-line PTT dependency, so this is a physical move, not just a software/config change). A new whip antenna needed for this location.
- K2GIA-10 (the separate WiFi-based LoRa APRS iGate board, not Graywolf) has no serial/antenna dependency tied to this move — already flagged separately as a second, RX-only board with its own antenna placement (indoor/garage, decided July 16).

**Why this matters:** every existing "good" antenna position (roof x2, Alfa out the 2nd floor window) is already spoken for by higher-priority gear. Any future hardware needing a strong outdoor position will need to either share/timeshare an existing feed or accept an indoor/whip compromise like Graywolf is now doing.


---

## Session — July 21, 2026 (evening): disk/temp + peer-check watchdogs built and deployed to cnjmesh2/cnjmesh3

### New watchdogs — BUILT, DEPLOYED to cnjmesh2 and cnjmesh3, CONFIRMED WORKING

**`watchdogs/disk-temp-watchdog/`** — checks root filesystem usage and CPU temp on the host it runs on.
- Thresholds: disk warning 80%/urgent 90%, temp warning 70°C/urgent 80°C.
- Alert-only on state change (ok→warning→urgent→ok), same pattern as corescope-watchdog.
- Deployed to cnjmesh2 (`Node 2`) and cnjmesh3 (`Node 3`). Confirmed clean output on both, e.g. `Node 3: disk=15.7% (ok) temp=40.2C (ok)`.

**`watchdogs/peer-check/`** — each Pi pings the OTHER two Pis' IPs and alerts if one stops responding. No third-party tool, no cost. Solves the "is a Pi itself online/offline" gap that disk/temp alone doesn't cover (a dead Pi can't self-report). Deliberately NOT a central monitor — each Pi checks the others independently, so one Pi being down doesn't blind you to the rest; only fails if two Pis go down simultaneously.
- Deployed to cnjmesh2 (checks Node 1 + Node 3) and cnjmesh3 (checks Node 1 + Node 2).
- Confirmed working: both cnjmesh2 and cnjmesh3 independently alerted `CNJMESH Node 1 appears OFFLINE` when cnjmesh1's outage was detected — correct behavior, not a duplicate bug, since each Pi alerts independently.
- Alerts once on down, once on recovery — no repeat spam while state is unchanged, confirmed in practice (checked every 5 min, only 1 alert per actual transition).

**Both post to the existing `#cnjmesh` Discord channel/webhook** (same one corescope-watchdog and graywolf's watchdogs already use — confirmed appropriate to share, not a new channel).

**Node label scheme adopted (privacy — hostnames not posted publicly):** cnjmesh1 = "Node 1", cnjmesh2 = "Node 2", cnjmesh3 = "Node 3" in all Discord-facing alert text, via `NODE_LABEL` env var per host. Real hostnames never appear in alerts.

**Two real bugs found and fixed during deployment (both pushed to git, affects all hosts going forward):**
1. `systemd` `Environment=NODE_LABEL=Node 2` (no quotes) silently truncated at the space, dropping the number — fixed by quoting: `Environment="NODE_LABEL=Node 2"`. Hit on both cnjmesh2 and cnjmesh3 deploys, same fix applied both times.
2. Discord webhook posts returned `HTTP Error 403: Forbidden` — root cause: missing `User-Agent` header, which Discord's endpoint requires. Fixed in both `watchdog.py` and `peer-check.py` by adding `User-Agent: cnjmesh-watchdog/1.0` to the request headers. This means the corescope-watchdog-style webhook POST pattern should be checked for the same issue if ever rebuilt from scratch.

### Full inventory of what posts to #cnjmesh, going forward (once cnjmesh1's back)
- **corescope-watchdog** (cnjmesh1 only) — CoreScope data-pipeline stall detection
- **graywolf-discord-bridge watchdog** (cnjmesh1 only) — auto-restarts the Discord bridge
- **graywolf.service watchdog** (cnjmesh1 only) — alert-only, no auto-restart (PTT risk)
- **aprs_monitor.py** (cnjmesh1 only) — 48hr dead-air + service crash checks
- **disk-temp-watchdog** (all 3 Pis) — disk % and CPU temp
- **peer-check** (all 3 Pis) — online/offline detection between Pis

### To-do when cnjmesh1's new board is stable
Deploy disk-temp-watchdog and peer-check to cnjmesh1 too, same steps as cnjmesh2/cnjmesh3:
- `NODE_LABEL=Node 1`
- peer-check `PEERS=Node 2:10.0.0.91,Node 3:10.0.0.186`
- Confirmed no naming/path conflicts with existing cnjmesh1 watchdogs (corescope-watchdog, graywolf x2, aprs_monitor) — separate folders (`/opt/disk-temp-watchdog/`, `/opt/peer-check/`) and separate systemd unit names, safe to coexist.


### Undervoltage detection added to disk-temp-watchdog — confirmed deployed to cnjmesh2 and cnjmesh3
Discussed and deliberately scoped down: added undervoltage (relevant given tonight's board failure — undervoltage during a write can cause similar corruption to a hard power cut). Skipped RAM monitoring (no history of RAM issues, not evidence-based). Held USB device presence checks until Graywolf's move to cnjmesh3 stabilizes the expected device list.
- Confirmed working on both: `Node 2: disk=17.9%(ok) temp=45.6C(ok) undervolt=ok`, `Node 3: disk=15.7%(ok) temp=39.7C(ok) undervolt=ok`
- No alerts fired (power supplies clean on both, as expected)
- Same alert-on-change pattern, same #cnjmesh channel


### Future consideration — switch watchdog alerts from Discord to email
Charles raised a concern: Discord dependency (platform could go away) and alerts being visible to the whole community rather than private. Decided to stick with Discord (#cnjmesh) for now, but revisit later. Planned approach when ready: Gmail SMTP with an app password (no server to run), convert disk-temp-watchdog.py and peer-check.py to use Python's built-in smtplib instead of/alongside the Discord webhook. Not started.


### Service-to-node mapping — confirmed for peer-check SERVICES alerts
- **cnjmesh1 hosts:** meshview, Malla, MeshCore Hub, CoreScope, MQTT broker, mesh-discord-shim, LoRa APRS (Graywolf/K2GIA-10, 2m)
- **cnjmesh2 hosts:** malla2.cnjmesh.me (new info, not previously documented — confirmed by Charles 2026-07-21)
- **cnjmesh3 hosts:** Observer + KPR2, feeding MeshOmatic and LetsMesh directly — if cnjmesh3 goes down, MeshOmatic/LetsMesh stop receiving CNJ Mesh data (not a locally-hosted service, but an outbound feed that stops)

peer-check's SERVICES env var (added 2026-07-21) uses this mapping so down-alerts say what's actually affected, not just "node down":
- cnjmesh2 config: `Node 1:meshview,malla,meshcorehub,mqtt,LoRa APRS 2m;Node 3:MeshOmatic feed,LetsMesh feed`
- cnjmesh3 config: `Node 1:meshview,malla,meshcorehub,mqtt,LoRa APRS 2m;Node 2:malla2.cnjmesh.me`
- cnjmesh1 config (once back): `Node 2:malla2.cnjmesh.me;Node 3:MeshOmatic feed,LetsMesh feed`


### Cross-posting to Meshtastic Discord — CONFIRMED WORKING on cnjmesh2 and cnjmesh3
Charles created a new "cnjmesh general" channel in the "Central & South New Jersey Meshtastic" Discord server specifically for this. Webhook: `[REDACTED - webhook URL, scrubbed Aug 30 2026]` (webhook name "Spidey Bot", channel #cnjmesh in that server).

peer-check now cross-posts Node 1 and Node 2 alerts (meshview/malla/malla2 — Meshtastic-relevant) to both #cnjmesh (CNJ server) AND the new Meshtastic server channel. Node 3 (MeshOmatic/LetsMesh feed, MeshCore-specific) stays CNJ-only, correctly not cross-posted — not relevant to that audience.

Confirmed via live test on both cnjmesh2 and cnjmesh3: Node 1 down-alert (with services listed: meshview, malla, meshcorehub, mqtt, LoRa APRS 2m) appeared correctly in both Discord servers.

**Config per host (peer-check.service env vars):**
- cnjmesh2: `SERVICES=Node 1:meshview,malla,meshcorehub,mqtt,LoRa APRS 2m;Node 3:MeshOmatic feed,LetsMesh feed` / `CROSS_POST_LABELS=Node 1,Node 2`
- cnjmesh3: `SERVICES=Node 1:meshview,malla,meshcorehub,mqtt,LoRa APRS 2m;Node 2:malla2.cnjmesh.me` / `CROSS_POST_LABELS=Node 1,Node 2`
- cnjmesh1 (once back): `SERVICES=Node 2:malla2.cnjmesh.me;Node 3:MeshOmatic feed,LetsMesh feed` / `CROSS_POST_LABELS=Node 2` (no Node 1 self-reference needed once it's the one running this)


### SERVICES mapping corrected — full domain names, CoreScope nuance clarified
Charles requested full domain names (e.g. `malla.cnjmesh.me`) instead of generic tool names (`malla`) — more actionable, matches what you'd type into a browser. Also clarified: CoreScope is hosted ON cnjmesh1, not cnjmesh3, so the two nodes affect it differently:
- **cnjmesh1 down** → `corescope.cnjmesh.me` itself is unreachable (fully down)
- **cnjmesh3 down** → `corescope.cnjmesh.me` stays reachable but its DATA goes stale, since Observer/KPR2 (physically on cnjmesh3) stop publishing — same symptom as the original 8-day CoreScope outage, different root cause

**Corrected SERVICES per node:**
- Node 1 (cnjmesh1): `malla.cnjmesh.me, meshview.cnjmesh.me, mqtt.cnjmesh.me, meshcorehub.cnjmesh.me, corescope.cnjmesh.me, LoRa APRS 2m`
- Node 2 (cnjmesh2): `malla2.cnjmesh.me`
- Node 3 (cnjmesh3): `MeshOmatic feed, LetsMesh feed, corescope.cnjmesh.me data going stale (Observer/KPR2 offline)`


### Full-domain SERVICES mapping — CONFIRMED DEPLOYED and tested on cnjmesh2 and cnjmesh3
Live, tested, and confirmed working in Discord (both #cnjmesh and the Meshtastic cross-post channel) as of 2026-07-21:

**cnjmesh2's peer-check config (reports on Node 1 and Node 3 going down):**
```
SERVICES=Node 1:malla.cnjmesh.me,meshview.cnjmesh.me,mqtt.cnjmesh.me,meshcorehub.cnjmesh.me,corescope.cnjmesh.me,LoRa APRS 2m;Node 3:MeshOmatic feed,LetsMesh feed,corescope.cnjmesh.me data going stale
```

**cnjmesh3's peer-check config (reports on Node 1 and Node 2 going down):**
```
SERVICES=Node 1:malla.cnjmesh.me,meshview.cnjmesh.me,mqtt.cnjmesh.me,meshcorehub.cnjmesh.me,corescope.cnjmesh.me,LoRa APRS 2m;Node 2:malla2.cnjmesh.me
```

**TO-DO when cnjmesh1's new board is back online:** deploy the equivalent config, reporting on Node 2 and Node 3 going down (cnjmesh1 doesn't need to report on itself):
```
SERVICES=Node 2:malla2.cnjmesh.me;Node 3:MeshOmatic feed,LetsMesh feed,corescope.cnjmesh.me data going stale
```
Plus the standard `CROSS_POST_WEBHOOK` and `CROSS_POST_LABELS=Node 2` (Node 3/MeshCore-only doesn't cross-post to the Meshtastic server, same logic as the other two hosts).


### SERVICES wording corrected again — "not reporting into" vs "down", CoreScope nuance refined
Charles flagged: MeshOmatic/LetsMesh themselves don't go down if cnjmesh3 does — only CNJ's OWN feed into them stops. Corrected wording to make that distinction clear. Also refined CoreScope: it pulls from 4 sources (local Observer/KPR2 via cnjmesh3, plus community-wide meshomatic/letsmesh-us/letsmesh-eu from OTHER people's observers). If cnjmesh3 goes down, only the `local` source stops — CoreScope's dashboard stays partially live with community data, just missing CNJ's own nodes' contribution. Not full staleness.

**Corrected Node 3 SERVICES text (needs deploying to cnjmesh2 and cnjmesh3's peer-check config, not yet done):**
```
Not reporting into MeshOmatic,Not reporting into LetsMesh,corescope.cnjmesh.me: your own Observer/KPR2 data stops updating (community data from others continues)
```
Note: semicolons separate different NODEs in the SERVICES format, commas separate items within one node's list — this replacement string uses commas only since it's all one node's (Node 3's) item list.


### Node 1 SERVICES corrected — "LoRa APRS 2m" was wrong, split into two real distinct services
Charles caught: "LoRa APRS 2m" doesn't exist — Graywolf (UV-5R M + Digirig) is standard AFSK APRS on the 2m band, no LoRa involved. LoRa APRS is a completely separate thing on the 70cm band (K2GIA-10, 433.775 MHz). Also found while fixing: there's a SECOND APRS-related service on cnjmesh1 not previously in the SERVICES list — the LoRa APRS Discord bridge (`/opt/lora-aprs-discord/lora-aprs-discord-bridge-v2.py`), which relays K2GIA-10's LoRa APRS messages to Discord, listens on cnjmesh1 UDP 1514, posts to `lora-aprs-70cm` channel in both the Meshtastic and MeshCore-NJ Discord servers.

**Corrected Node 1 SERVICES (needs deploying to cnjmesh2 and cnjmesh3, config-only, deliberately NOT test-fired to avoid more alert spam tonight):**
```
malla.cnjmesh.me,meshview.cnjmesh.me,mqtt.cnjmesh.me,meshcorehub.cnjmesh.me,corescope.cnjmesh.me,APRS 2m (Graywolf),LoRa APRS 70cm relay (K2GIA-10)
```


### Decision — container-level watchdog deferred, Pi-level peer-check is sufficient for now
Discussed building a local container-watchdog on cnjmesh1 (checking actual `docker ps` status per service — malla, meshview, meshcorehub, corescope — since peer-check only confirms the Pi itself responds to ping, not that every container is genuinely healthy). Decided to defer this — peer-check's existing Pi-level online/offline detection (with full service list in the alert) is good enough for now. Can build per-service container checks later if a specific service turns out to need closer monitoring.


### TO-DO tomorrow: rename "APRS 2m (Graywolf)" to "Graywolf APRS 2M" in peer-check SERVICES config
Charles's preferred naming. Update on cnjmesh2 and cnjmesh3's peer-check.service files (find/replace `APRS 2m (Graywolf)` -> `Graywolf APRS 2M`). Not urgent, cosmetic wording only.



---

## What Was Done — July 22-23, 2026 (cnjmesh1 new Pi 4 board bring-up — extended session)

### Context
Original cnjmesh1 board died from disk-full + hard power cycle mid-write (see prior session). New Pi 4 board physically installed, original SD card (last good backup) inserted and booted fine. This session covered bringing the new board fully back online — network, disk, WiFi link quality, and physical hardware reconnection.

### Root cause #1 — disk filled to 100%, twice
- **First occurrence:** `/var/lib/docker/containers/f0b305a3.../[id]-json.log` (the `mosquitto` container's Docker log file) had grown to **37GB** with zero log rotation ever configured. This had accumulated slowly over the ~5 months the container has existed, not a sudden spike. Cleared via `sudo truncate -s 0 [logfile]`, freeing 35GB.
- **Permanent fix applied:** `/etc/docker/daemon.json` created with `{"log-driver": "json-file", "log-opts": {"max-size": "10m", "max-file": "3"}}`, then `sudo systemctl restart docker`. This caps ALL containers' logs at 30MB total going forward — but **only applies to newly-created/recreated containers**, not retroactively to already-running ones. Mosquitto specifically was recreated via `cd /opt/stacks/mqtt && sudo docker compose up -d --force-recreate mosquitto` to pick up the new limit — confirmed via `docker inspect mosquitto --format '{{.HostConfig.LogConfig}}'` showing `max-file:3 max-size:10m`.
- **TO-DO:** the other 11 containers on cnjmesh1 still have unlimited logging (only Mosquitto was recreated so far). Should recreate the rest of the stacks (`docker compose up -d --force-recreate` per stack) to close this gap fleet-wide, not just for the one container that already caused a problem.
- **Separately found, NOT yet fixed:** Malla's `data_retention_hours` is commented out in `/opt/stacks/malla/config.yaml` (defaults to `0` = never delete). Malla's SQLite DB (`/var/lib/docker/volumes/mqtt_malla_data/_data/meshtastic_history.db`) is already 624MB and will grow forever uncapped. **TO-DO:** decide on a retention window (90 days / 2160 hours suggested but not agreed) and uncomment+set `data_retention_hours` in that config, then `docker compose restart` the malla stack. Deliberately deferred this session to focus on the more urgent disk-full issue.

### Root cause #2 — wrong WiFi network (5GHz instead of 2.4GHz)
- Router has two separate SSIDs: **`C4Somogyi-24`** (2.4GHz — what ALL Meshtastic/MeshCore hardware requires, since ESP32-based gear has no 5GHz support) and **`C4Somogyi`** (5GHz, no `-24` suffix — for phones/laptops/etc). This distinction was not previously documented in this context file for cnjmesh1 itself (was documented for CJG1/CJG2's mode issues but not that cnjmesh1's own WiFi must be on the `-24` network specifically).
- Mid-session, an assistant editing mistake (edited the wrong Netplan-generated NetworkManager profile — the one named after the 5GHz `C4Somogyi` AP) combined with a later revert left cnjmesh1 connected to the 5GHz network for a period. Confirmed and fixed via `sudo nmcli con up "C4Somogyi-24"` — the pre-existing correct 2.4GHz connection profile.
- **Lesson for future sessions:** always verify actual connected SSID with `nmcli -f active,ssid,chan dev wifi | grep yes` before assuming which Netplan/NetworkManager profile is "the" WiFi config — there can be multiple saved profiles (one per SSID) and NetworkManager doesn't always pick the intended one automatically after a profile edit/revert.

### Root cause #3 — static IP setup, and Raspberry Pi OS network stack notes
- cnjmesh1's SD card is running **Debian Trixie** (confirmed via `VERSION_CODENAME`), which is newer than Bookworm. Both Bookworm and Trixie have **fully replaced dhcpcd with NetworkManager** — `/etc/dhcpcd.conf` edits have zero effect on these OS versions (the file either doesn't exist or isn't read). On Trixie specifically, **Netplan is the intended source of truth**, rendering to NetworkManager underneath — but the actual live WiFi connection this session turned out to be a **native NetworkManager connection file** at `/etc/NetworkManager/system-connections/C4Somogyi-24.nmconnection`, NOT a Netplan-managed one (no matching Netplan YAML existed for the `-24` SSID, only for the unused 5GHz one).
- **Static IP correctly set via:** `sudo nmcli con mod "C4Somogyi-24" ipv4.addresses 10.0.0.181/24 ipv4.gateway 10.0.0.1 ipv4.dns "10.0.0.1,8.8.8.8" ipv4.method manual`, then `sudo nmcli con up "C4Somogyi-24"` to activate.
- Router's Xfinity gateway (10.0.0.1) Reserved IP for `cnjmesh1` (MAC `88:A2:9E:FE:3F:9A`) confirmed correctly pointing to `10.0.0.181` — same known "stuck reservation" Xfinity bug from the original board-swap session eventually resolved itself / accepted the new binding once the Pi claimed the static IP directly (exact mechanism unconfirmed, but end state is correct and stable across a reboot).
- **cnjmesh1 static IP `10.0.0.181` confirmed persistent across a full `sudo reboot`** — verified via `ip addr show wlan0` post-reboot.

### Root cause #4 — degraded WiFi link (retries/bitrate), largely resolved by a clean reboot
- Before reboot: `iwconfig wlan0` showed severe degradation — **~74,000-100,000+ Tx excessive retries, bitrate stuck at 5.5 Mb/s**, vs. cnjmesh3 (healthy reference) showing ~964 retries and 72.2 Mb/s on the same router/SSID.
- Tried and did NOT fix it alone: `sudo iwconfig wlan0 power off` (power management was already off by the time retries were still climbing — ruled out as the cause).
- Also found via `dmesg -T | grep wlan0`: cnjmesh1's wlan0 was cycling in/out of promiscuous mode every ~4 seconds continuously — cnjmesh3 showed ZERO such messages. Cause not fully identified (not caused by NetworkManager auto-scan or any running iwlist/nmcli scan process — checked and ruled out).
- **`sudo reboot` resolved the vast majority of the degradation**: post-reboot, bitrate recovered to 52 Mb/s, retries dropped to 319 (both now comparable to cnjmesh3's healthy numbers). Promiscuous mode toggling reduced in frequency (every ~9-10 sec instead of ~4 sec) but did not fully disappear — likely low-priority/cosmetic given performance is now healthy.
- **Kernel version mismatch found, not yet acted on:** cnjmesh1 is on kernel `6.12.62+rpt-rpi-v8`, cnjmesh3 is on `6.18.34+rpt-rpi-v8` (same `brcmfmac` driver, different kernel version). **TO-DO:** `sudo apt update && sudo apt full-upgrade` on cnjmesh1 to bring it in line with cnjmesh3 — may also resolve the residual promiscuous-mode toggling as a side effect.

### Root cause #5 (separate, unrelated) — HDMI hotplug interrupt storm from crash-cart monitor
- While troubleshooting the above with a physical crash-cart monitor/keyboard attached, `uptime` showed load average 19-21 (severe, on what should be a lightly-loaded Pi 4). `top` identified `irq/45-` and `irq/46-` kernel interrupt threads pinning two CPU cores near 100%.
- `cat /proc/interrupts | grep -E "45:|46:"` identified these as **`vc4 hdmi hpd connected` / `disconnected`** — i.e., the physical HDMI cable to the crash-cart monitor was rapidly flickering connect/disconnect (loose cable/connector), firing ~30,000 interrupts each in ~14 minutes.
- **Fix: unplugged the HDMI cable** (SSH access via `.181` was already working by this point, monitor no longer needed) — load average dropped from ~20 back to normal within a couple minutes. This was a real, separate contributor to session-long sluggishness (console responsiveness, apparent WiFi slowness, web service slowness) — worth remembering for any FUTURE crash-cart sessions: check `uptime` / `top` early if things feel unexpectedly slow, don't assume it's the network.

### Hardware reconnection — physical devices at permanent location
- Per the previously-documented USB device map, `/dev/ttyACM0` (Observer) and by extension KPR2 were already relocated to cnjmesh3 in an earlier session — correctly NOT reconnected to cnjmesh1.
- **KPR1 (MeshCore repeater) — retired, will NOT be reconnected to cnjmesh1 going forward.** This confirms/finalizes the "queued for cleanup" status noted in the prior board-failure session. `/dev/ttyUSB1` is now permanently free on cnjmesh1.
- **Reconnected to cnjmesh1 at its permanent location, via a powered USB 3.0 hub (blue port on the Pi):**
  - Digirig (Graywolf APRS PTT)
  - Client 1 / KPC1 (MeshCore companion) — note: same device previously flagged as having a serial-flapping issue, replacement still planned but not yet done
  - K2GIA-10 (LoRa APRS node, separate WiFi-based board, not directly USB-dependent on the Pi but was included in the same physical relocation/hub setup)
- **TO-DO:** run `dmesg | tail -30` and `ls -l /dev/ttyUSB* /dev/ttyACM*` after next boot at the permanent location to confirm all three devices enumerate on their expected ports through the hub (not yet verified as of end of this session — hub was just connected).
- **TO-DO — KPR1 cleanup, still not done (carried over from prior session):** mark retired in this repo's context file (this entry now serves that purpose), flip to ARCHIVED in the `whorepeated` tool, mark retired in CoreScope/MeshCore Hub node lists if applicable.

### Session process notes (for future assistant sessions)
- This was a very long, high-friction session (12+ hours) with significant back-and-forth, including real mistakes (editing the wrong WiFi profile, premature "this is fixed" claims that weren't fully verified, losing track of an already-identified WiFi retry problem while chasing IP/SSID confusion). Worth reading this whole entry carefully before assuming state, rather than re-verifying from scratch.
- Charles was working from a crash-cart (monitor+keyboard physically on the Pi, no copy/paste, no mouse initially) for a large portion of this session — commands given during that period were kept to single-line/no-typing-heavy where possible; this constraint should be checked for at the start of future sessions if Charles mentions "crash cart" again.
- Standing rule reinforced this session: **before giving ANY step-by-step command, be explicit about which node it runs on** ("Run this on cnjmesh1" / "Run this on cnjmesh2", etc.) — Charles has multiple SSH/PuTTY sessions open simultaneously across cnjmesh1/2/3 and ambiguity here caused real confusion.


### Late-session addendum — July 23, 2026 (post-reboot hardware reconnect + verification)

- **Digirig USB path changed after hub reconnection:** was `/dev/ttyUSB2`, now `/dev/ttyUSB1` (confirmed via `udevadm info` serial match `beb31e2f...`). **Graywolf's PTT config in `/var/lib/graywolf/graywolf.db` (`ptt_configs` table) updated to match** via direct SQL UPDATE. `graywolf.service` restarted successfully on the corrected path — confirmed active/running.
- **Client 1/KPC1 also shifted path:** was `/dev/ttyUSB3`, now `/dev/ttyUSB0` (CP2102, serial `0001`).
- **K2GIA-10 (LoRa APRS board) enumerates as `/dev/ttyACM0`** (CH340-family USB-serial chip, distinct from the CP2102 devices) — not previously documented which device path it uses.
- All three devices now connect to cnjmesh1 via a **powered USB 3.0 hub**, plugged into one of the Pi's blue (USB 3.0) ports. KPR1 intentionally NOT reconnected — confirmed retired, `/dev/ttyUSB1`'s old KPR1 slot is now free/reused by Digirig.
- **cnjmesh1 ↔ cnjmesh3 MQTT dependency verified working post-reboot:** `meshcore-packet-capture` on cnjmesh3 actively capturing live packets with `MQTT: 3/3` (all three configured brokers, including local `10.0.0.181:1883`, succeeding). `meshcore-mqtt-bridge` on cnjmesh3 showed occasional brief disconnect/reconnect cycles (with a `Timeout queueing message` warning) but self-recovers each time — not a hard failure, flagged as worth monitoring if it persists, not urgent.
- **Post-reboot load average ran persistently high (9-11) for at least 30+ min** — NOT the HDMI interrupt issue (that was already resolved/unplugged by this point). Identified as legitimate backlog processing: `mqtt_filter.py` (meshtastic-oktomqtt-filter), Meshview's `startdb.py`, `mosquitto`, and `dockerd` all showing real, sustained CPU use post-restart, RAM nearly exhausted (down to ~37MB free, 1GB+ in swap) on this Pi's 1.8GB total RAM. All Docker containers remained "Up"/healthy throughout — nothing crashed or looped. Not fully resolved/explained by end of session — **TO-DO:** check `uptime`/`top` again fresh next session; if load has NOT settled down after a full period of normal operation (not just tens of minutes post-reboot), investigate `mqtt_filter.py` specifically for a possible backlog/stuck-reprocessing issue given it was pegged at 50-64% CPU continuously.
- **Backup run and pulled successfully** at end of session: `cnjmesh1-backup-2026-07-23_2112.tar.gz` (57MB), via `sudo ./scripts/cnjmesh1-backup.sh` (note: script needs `sudo` to read root-owned `graywolf.db` — running without sudo fails partway through with a permission error, worth fixing the script itself to check for/require sudo upfront rather than failing mid-run). Pulled to laptop via `pull-cnjmesh1-backup.ps1`, saved to OneDrive, auto-syncing.

### Confirmed working end-of-session state (July 23, 2026, ~21:15 EDT)
- cnjmesh1: static IP `10.0.0.181` on `C4Somogyi-24` (2.4GHz), survived a full reboot, WiFi link healthy (52 Mb/s, low retries), disk 36GB free with Mosquitto's log capped permanently, all 12 Docker containers up.
- All USB hardware (Digirig, Client 1, K2GIA-10) reconnected via hub, correctly identified, Graywolf verified working on corrected path.
- cnjmesh1 ↔ cnjmesh3 data flow (MQTT broker dependency) confirmed live and working.
- Fresh backup taken and safely pulled off-Pi.
- **Open items carried forward:** Malla retention not yet set (624MB, growing forever), only Mosquitto (not the other 11 containers) has picked up the new Docker log-rotation limit, cnjmesh1 kernel behind cnjmesh3's, elevated post-reboot load average not fully explained, backup script should require sudo upfront rather than failing partway through.


### TO-DO — expanded fleet health check (proposed July 23, 2026, not yet built)
Idea raised after tonight's session, where several real problems (RAM/swap exhaustion, elevated load average, unbounded container logs) went completely unmonitored until they caused visible symptoms. Proposed additions, either as new checks in `disk-temp-watchdog` or a new dedicated `health-check` watchdog (not yet decided which):
- Load average (1/5/15 min) — not currently monitored at all; tonight's HDMI interrupt storm and post-reboot backlog both would have been caught early by this.
- RAM/swap usage % — tonight's Malla/Meshview slowness traced directly to swap exhaustion (zram at 1.1GB/1.8GB used); not currently monitored.
- Docker container status — count of expected vs. actually running/healthy containers per host; current watchdogs only check Pi-level reachability (peer-check), not per-service health.
- Largest Docker container log file size — early-warning version of tonight's 37GB Mosquitto log-fill incident; would alert well before disk actually fills, rather than after.
Existing disk-temp-watchdog already covers: disk %, CPU temp, undervoltage. Not yet scoped: alert thresholds for the new checks, whether to consolidate into disk-temp-watchdog or build separate, deployment to all 3 hosts (cnjmesh1/2/3).

### Swap mechanism change note — Trixie uses zram (rpi-swap), not dphys-swapfile
Confirmed both cnjmesh1 and cnjmesh3 are running Debian Trixie, which replaces the old `dphys-swapfile` swap mechanism entirely with `rpi-swap` (zram-based). `/etc/dphys-swapfile` does not exist on this OS version — any old swap-size tuning from a prior OS version would not carry forward, not because of the board swap specifically, but because the underlying swap mechanism itself changed with the OS. Current config lives at `/etc/rpi/swap.conf` (all defaults) with overrides in `/etc/rpi/swap.conf.d/`. **cnjmesh1's zram swap increased from 1.8GB to 3GB tonight** via `/etc/rpi/swap.conf.d/override.conf` (`[Zram]` / `FixedSizeMiB=3072`) — done in response to observed RAM/swap pressure (52MB RAM free, 1.1GB/1.8GB swap used) coinciding with slow response times on malla.cnjmesh.me and meshview.cnjmesh.me. **Important: applying an `rpi-swap` config change required a full reboot to take effect** — `sudo systemctl restart rpi-swap` alone triggered a reboot (not a graceful in-place restart), which is worth expecting/warning about before running this again on cnjmesh2 or cnjmesh3 if the same tuning is ever needed there.


### TO-DO — cnjmesh1 OS/kernel upgrade (not urgent, whenever convenient)
cnjmesh1 is on an older Trixie image (kernel `6.12.62+rpt-rpi-v8`) than cnjmesh3 (`6.18.34+rpt-rpi-v8`). This is a software/SD-card-image age difference only — NOT a hardware issue, and unrelated to the new Pi 4 board purchase. Everything is working fine as-is; this is purely a "bring it current" cleanup task, no ticking clock. To do whenever convenient:
```
sudo apt update && sudo apt full-upgrade
sudo reboot
```


### TO-DO — check Malla for a known XSS vulnerability (CVE-2026-43980), upgrade if affected
Found while checking upstream repos for updates (July 23, 2026 session). **Malla has a real, moderate-severity (CVSS 6.3) stored XSS vulnerability**: node names (long_name/short_name) received via MQTT are stored without sanitization and rendered unescaped into the DOM. Any participant on a public Meshtastic MQTT broker (which CNJ Mesh's Malla instance pulls from) could set a malicious node name containing JavaScript that executes in every dashboard visitor's browser — phishing overlays, redirects, arbitrary script injection, dashboard DoS. Published May 30, 2026 (GHSA-ch57-39q2-4crm / CVE-2026-43980). Affected: all commits up through `c8a2ed3ce9365c58fd357f66d7fc1b16bbf9b43c`. **Patched**: commits from `4086e2b5f61615a813b70b25bc76095083552135` onward.

**To check if currently affected, run on cnjmesh1:**
```
docker inspect mqtt-malla-web-1 --format '{{.Created}}'
docker inspect mqtt-malla-web-1 --format '{{.Config.Image}}'
```
If the container was created/pulled before May 30, 2026, it's very likely still running the vulnerable version. Fix: pull the patched image and recreate — `cd /opt/stacks/mqtt && sudo docker compose pull && sudo docker compose up -d` (adjust stack path/command if Malla lives in a different compose project — not yet confirmed which compose file governs `mqtt-malla-web-1` specifically, worth checking with `docker inspect mqtt-malla-web-1 --format '{{.Config.Labels}}'` first, same approach used earlier tonight to locate Mosquitto's actual compose file).

Also checked Meshview (pablorevilla-meshtastic/meshview) for comparison — no security advisories or notable version-gap concerns found as of this session.


### IMPORTANT — peer-check watchdog DISABLED tonight (July 23, 2026, ~22:20 EDT) — must re-enable next session
Stopped on BOTH cnjmesh2 and cnjmesh3 (`sudo systemctl stop peer-check.timer` + `sudo systemctl stop peer-check.service` on each) to stop Discord alert spam while cnjmesh1's recurring high-load issue (see below) was still unresolved late at night. **Config untouched, nothing lost — just paused.** To re-enable on each host: `sudo systemctl start peer-check.timer`.

### TO-DO — cnjmesh1 recurring high load average, cause NOT YET confirmed (carried over, needs fresh investigation)
Pattern seen twice tonight: shortly after a reboot, cnjmesh1 develops sustained load average in the 9-12 range along with severe (100-600ms) but NON-lossy ping latency to/from cnjmesh2 and cnjmesh3 (0% packet loss, just very slow). Two different reboots produced this same pattern.
- **First occurrence** was conclusively explained: a flaky crash-cart HDMI cable was firing ~30,000 `vc4 hdmi hpd connected/disconnected` interrupts in ~14 minutes, pinning 2 CPU cores. Fixed by unplugging the monitor.
- **Second occurrence (end of this session)**, load was elevated again (10.20) after the swap-size-change reboot, monitor status at the time uncertain (Charles believes it may still have been connected or just unplugged) — did NOT get to confirm whether this was the same HDMI cause recurring, or a different cause (e.g. legitimate post-reboot Docker/MQTT backlog processing, same pattern separately observed and explained earlier in the session with `mqtt_filter.py`/`meshview startdb.py` pegged at high CPU). Ran out of session time before running `top`/`cat /proc/interrupts` to check — **this is the first thing to check next session**:
```
top -bn1 | head -12
cat /proc/interrupts | grep -E "45:|46:"
```
If interrupts 45/46 are climbing again, it's the monitor (confirm physically disconnected, not just powered off — check the actual HDMI cable). If not, look at `mqtt_filter.py`/`startdb.py`/`mosquitto` CPU usage per the earlier session pattern — may just be normal backlog catch-up that takes longer than expected to settle, worth timing how long it actually takes to normalize on a clean, monitor-free boot.


### Philosophy note — keep monitoring simple, don't over-engineer (Charles, July 23, 2026)
Explicit guidance: peer-check (ping-based) stays as-is, no new parallel service-level check system. The "expanded fleet health check" TO-DO above (load avg, RAM/swap, container status, log size) and any service-vs-ping distinction should stay LOW PRIORITY / someday-maybe, not something to actively build unless a specific real missed outage justifies it later. Goal is these environments working reliably enough that Charles can focus on actual radio contacts, not on tooling. Default to the simplest fix that closes a real, already-experienced problem — avoid speculative monitoring architecture.


### IMPORTANT correction — do NOT recommend a hardware/RAM upgrade for cnjmesh1
Charles explicitly corrected this assumption: cnjmesh1 is a 2GB Pi 4 (confirmed via `free -h` showing ~1.8Gi total usable). The OLD board (before it died) ran this exact same workload/service stack fine on the same 2GB spec for months. So the RAM/swap pressure seen the night of the new-board bring-up (July 22-23, 2026) is NOT a hardware capacity ceiling — something changed or is temporarily elevated (likely post-reboot backlog catch-up on Malla/Meshview/MQTT after being down for days), not an inherent under-spec. **Do not suggest upgrading to a 4GB/8GB Pi as a fix** — Charles has explicitly ruled this out as unnecessary spending ($150-200) for a workload that's proven itself fine on this exact hardware before. If RAM/swap pressure persists after a full quiet settling period post-reboot, investigate for a specific bug/leak/backlog cause in one of the containers (Malla, Meshview, mqtt_filter.py) rather than defaulting to "needs more RAM."


### General maintenance practice — regular apt upgrades on all 3 Pis (not just cnjmesh1)
Established July 23, 2026, after tonight's session revealed cnjmesh1 had drifted out of sync with the current OS networking model (dhcpcd → NetworkManager/Netplan/rpi-swap changes) simply from not being updated in a while, causing real confusion mid-session. Going forward: run on each Pi (cnjmesh1, cnjmesh2, cnjmesh3) roughly monthly, not just as a one-off fix:
```
sudo apt update && sudo apt full-upgrade
sudo reboot
```
Nothing urgent/bleeding-edge needed — just avoid letting any one Pi's OS drift far out of date relative to the others, since that mismatch itself caused real troubleshooting confusion tonight (assuming dhcpcd config would work, when it had been silently replaced).

### IMPORTANT — Mosquitto log-fill theory challenged by Charles, needs real investigation (not settled)
Charles pushed back on the "slow accumulation over ~5 months" explanation given earlier tonight for the 37GB Mosquitto log: **he reports the disk filled to 100% again overnight** after being cleared, which directly contradicts a slow-trickle theory. The only actual growth-rate measurement taken tonight (~2KB per 30 seconds, via `ls -lh` before/after a `sleep 30`) would take many days to refill 30GB, not overnight — so either that 30-second sample happened to catch a quiet moment while something else spikes intermittently, or the real cause of rapid refill is something other than steady Mosquitto logging (e.g., a specific error condition, a reconnect storm, some other container spiking, or a burst of legitimate high-volume MQTT traffic). **Do not treat "slow accumulation, one-time historical buildup" as a settled conclusion** — this needs real investigation next session: monitor disk usage and `docker logs`/log file sizes across all containers over a longer continuous window (not a single 30-second spot check) to actually catch what's growing and how fast, especially watching for anything correlating with a spike rather than assuming steady growth.


### TO-DO — stale Fing Agent alerting on old (dead) cnjmesh1 board, needs cleanup
Fing monitoring app is generating repeated "Fing Agent 'Home' is offline" alerts for `AGENT-88:A2:9E:3E:0E:7E` — this is the OLD, now-dead cnjmesh1 board's MAC address, not the new board's. Fing was installed/activated on the original board before it died; MAC addresses are hardware-specific (burned into the NIC), so the replacement Pi 4 has a genuinely different MAC (`88:a2:9e:fe:3f:9a`, confirmed on wlan0) and was never registered as a Fing agent. The alert is technically correct (that specific old hardware really is gone), just stale/no-longer-relevant.
**Fix (low priority, whenever convenient):**
1. In the Fing app/dashboard, delete or deactivate the old agent entry (`AGENT-88:A2:9E:3E:0E:7E`) to stop the alerts.
2. If Fing monitoring on cnjmesh1 is still wanted going forward, install/activate a fresh Fing Agent on the new board — it will register under its current real MAC automatically.
Confirmed: cnjmesh1 (new board) has no wired network connection, WiFi-only — so `eth0` MAC lookup isn't relevant here, the mismatch is purely old-hardware-vs-new-hardware, not a misconfiguration.


### RECURRING ISSUE — cnjmesh1 WiFi silently "stuck" despite looking healthy (2 nights in a row, July 23-24, 2026)
**Pattern:** WiFi interface (`wlan0`) reports normal/healthy stats (`iwconfig` shows good bitrate, reasonable signal, TX packet counter actively incrementing) and the router's own device list shows cnjmesh1 as online with a correct ARP entry (confirmed on a separate device on the network too) — yet ALL actual traffic fails completely, including ping to the router's own gateway one hop away. Not a DNS issue, not a routing table issue, not an IP addressing issue, not Tailscale (was ruled out and disabled July 24 morning), not a Cloudflare/tunnel-specific issue (general internet, e.g. `ping 1.1.1.1`, fails too). Every individual diagnostic layer looks correct in isolation; only actual packet flow is broken.

**Occurrence 1 (night of July 22-23):** Manifested as severe but non-zero packet loss/latency (100-600ms, degraded but partially working) plus 74k-100k+ WiFi retry counts and a bitrate collapsed to 5.5 Mb/s. **Fixed by:** full `sudo reboot`.

**Occurrence 2 (morning of July 24, before work):** Manifested as complete/total traffic failure (0% of pings getting through at all) despite `iwconfig` showing a genuinely healthy link (72.2 Mb/s, -58dBm, reasonable retry count for uptime). Diagnosed Tailscale as a red herring — coincidentally also broken (couldn't reach its own coordination server) but not the actual cause once ruled out via DNS/route checks. **Fixed by:** a lighter-weight fix this time — `sudo nmcli con down "C4Somogyi-24" && sudo nmcli con up "C4Somogyi-24"` (no full reboot needed) — restored connectivity within seconds.

**Not yet identified:** the actual root cause. Both occurrences were "fixed" by forcing NetworkManager to fully renegotiate the WiFi association (either via full reboot, or via down/up), which clears whatever state is broken, but doesn't explain WHY it breaks in the first place. Worth considering for next investigation:
- Whether this is specific to THIS Pi 4 board's WiFi chip/antenna (hardware quality issue with the replacement unit specifically) vs. a software/driver quirk affecting any Pi similarly positioned
- Whether it correlates with anything time-based (both occurrences happened several hours after a prior WiFi state change — first after initial setup, second ~10 hours after the swap-config-triggered reboot) — could suggest a slow-building driver/firmware issue that accumulates over hours rather than being present from boot
- Whether cnjmesh2/cnjmesh3 have ever shown similar symptoms (not confirmed either way — worth asking/checking historically)
- Consider building a lightweight recurring check (NOT over-engineered — see the "keep monitoring simple" philosophy note above) that specifically tests actual gateway reachability (not just interface stats) and can alert/auto-recover via the same `nmcli con down/up` fix, if this keeps recurring.

**Also cleaned up as part of this investigation:** Tailscale (`tailscaled`) was found running on cnjmesh1, in a broken/non-functional state (couldn't reach its own coordination server). Charles confirmed it was likely installed at some point for casual remote SSH access, never fully vetted/used, and no other services depend on it. **Stopped AND disabled permanently** (`sudo systemctl stop tailscaled && sudo systemctl disable tailscaled`) — will not start on future reboots.


### Update to Fing Agent TO-DO (July 24, 2026 morning) — timing suggests it may be a LIVE process, not just stale/dead hardware
A second "back online" alert for the same old MAC (`AGENT-88:A2:9E:3E:0E:7E`) fired at 8:48 AM — right around the same time cnjmesh1's WiFi connectivity was restored (see recurring WiFi issue entry above, fixed ~8:44 AM via `nmcli con down/up`). Charles flagged the timing as suspicious, and it's a fair point: this could mean the Fing Agent SOFTWARE is still actually installed and running as a live process on the NEW board (since it's the same reused SD card), just still reporting under the OLD registered agent ID/identity string it generated back when first set up on the original dead hardware — rather than this being purely a stale/coincidental alert about hardware that's truly gone. Not yet confirmed either way. **To check when picking this up:**
```
ps aux | grep -i fing
sudo systemctl list-units | grep -i fing
```
If Fing Agent IS found running live on cnjmesh1, the fix is different than previously assumed: don't just delete the old cloud-side agent entry — also may need to re-register/reset the local agent's identity so it reports under a fresh ID matching the new hardware, not just clean up the dashboard side.

### RESOLVED: Fing Agent confirmed running LIVE on cnjmesh1 (July 25-26 health check)
Full system health check (temp, RAM, swap, disk, USB, containers, systemd services) came back clean across the board — 43.8°C, throttled=0x0, disk 39% used, all 12 docker containers + Meshview (systemd, not docker) all up since last boot with no gaps. **`fingagent.bin` was found actively running as PID 100151**, confirming the suspicion above: the Fing Agent software is genuinely live on the new board, not a stale/coincidental cloud alert. Per the note above, cleanup needs to both stop/remove the live process AND handle the cloud-side old-MAC entry, not just one or the other. Not yet actioned — still open.

### K2GIA (2m Graywolf, whip antenna) range test — NEGATIVE result
Charles moved the UV-5R M off the roof dual-band antenna to a small whip (documented tradeoff — roof feed is dedicated to the Icom 2730) and sent a CQ test at 4:57 PM ET ("test after moving station to a small whip. SB NJ. Any copy?"). Verified via aprs.fi raw packets for K2GIA: last packet before/at the antenna swap was a routine beacon at 16:31:47 EDT; the CQ never appears anywhere in aprs.fi's log. **Nothing heard it** — no digipeater, no iGate. Consistent with expected whip vs. roof-antenna performance difference.

### K2GIA-10 (LoRa APRS, roof antenna) range test — INCONCLUSIVE (not negative)
K2GIA-10 relocated to the roof dual-band antenna (powered/data via cnjmesh1, /dev/ttyACM0). Sent a CQ via aprs-tnc-web (port 8085) — app confirmed "CQ Sent Successfully." Checked aprs.fi through 22:37 EDT same night: only routine 15-min position beacons appear, all via TCPIP*/qAC (internet path), no RF-digipeated packets, and the CQ message itself never appears (expected — K2GIA-10's firmware doesn't self-gate its own outgoing messages, a previously-known limitation, not new). **Result is inconclusive, not a negative**, because self-confirmation isn't possible without either (a) another station's iGate hearing it, or (b) the second RX-only board (in transit, LILYGO-83352) being installed. Suggested next step, not yet done: coordinate a live test window via CNJ Mesh/MeshCore NJ Discord and ask a nearby operator to actively watch their iGate/aprs.fi during the test, rather than passively hoping a random iGate catches it.

### Meshview coverage regression — see todos.md for full writeup and next steps
Confirmed real (not imagined): used to see NYC/distant nodes regularly, now rarely. Confirmed via comparison with a neighboring MTX1 Meshview instance that the missing distant nodes are RF-connected on his map (not MQTT-bridged), meaning the gap is on the RF-hearing side, not a Meshview bridging config issue. CJG1/CJG2 WiFi itself confirmed solid (past "flapping" concern was phone↔app only, not node↔WiFi — corrected assumption from earlier sessions). **Same night, independently, Malla's Gateway Diversity metric was observed to have dropped from "much higher" historically to 1** — strong corroborating signal that a mosquitto bridge or upstream broker (not a local feeder) is the actual cause, since a bridge dying would explain losing "everyone else's" gateways while your own local one survives as the "1." Full details and the exact diagnostic commands to run next are in todos.md. Also decided: KPN6 (roof node) MQTT stays disabled per Charles's preference for all-RF operation, even though enabling it (uplink only) would likely help — this is a deliberate tradeoff, not an oversight.

### USPS/LilyGO shipment (order LILYGO-83352, tracking 9214490422577101899358) — still stalled
"Package Acceptance Pending" in Los Angeles since July 16, no movement for 8+ days as of July 24. Filed a USPS Missing Mail Search request — **ID: MRC 26 2611 5622**. LilyGO support email drafted (not yet confirmed sent). This shipment likely contains the second RX-only ESP32 LoRa board needed to resolve K2GIA-10's self-gating limitation above.

### Misc this session
- Claude Code installed and working on Charles's Windows laptop (v2.1.219, C:\Users\charl\.local\bin\claude.exe, PATH configured, logged in).
- Graywolf API auth mechanics documented: session cookie `graywolf_session`, login via `POST /api/auth/login` with JSON `{"username","password"}` (meshdev/[REDACTED - broker password, scrubbed Aug 30 2026]). Packet log ring buffer is capped at ~1000 packets / 30 min — not useful for anything older than that; use aprs.fi for historical checks instead.


---

### Session — July 25, 2026 (evening/overnight) — APRS hub outage root-caused, Graywolf put behind Cloudflare Access, MeshCore audit
Long session. Three real outcomes.

**1. The "dead antenna" mystery was a dead USB hub.** Days of K2GIA looking deaf (69 RX packets in 37h, nothing heard on TX, "no signal" from the whip) turned out NOT to be the antenna. `lsusb` on cnjmesh1 showed only hubs, no Digirig; `dmesg` had zero USB events for it this boot — the Digirig had fallen off the bus entirely, behind a powered USB hub that stopped driving its downstream ports (failed/unplugged brick behavior). Moving the Digirig to a direct Pi USB port brought the whole bus back at once (CP2102N on ttyUSB0 = Digirig PTT, C-Media USB audio, plus a second CP210x on ttyUSB2). Confirmed the whip was working all along: the aprs.fi log showed K2GIA gating through KB2EAR-13 every 30 min all day until it hard-stopped at exactly 16:31:47 on 7-24 — the moment the hub died. Clean cliff = interface drop, not a fading antenna. Lesson logged: check the USB/interface chain before theorizing about RF.

**2. Graywolf PTT device-pinning — dead end (see operations note).** Tried to pin the Digirig to a stable `/dev/serial/by-id/...` path so a future USB reshuffle can't renumber PTT (it had renumbered ttyUSB0->ttyUSB1). The by-id symlink exists and is permanent, but the PTT/serial device field could not be found in the Graywolf 0.13.13 web UI (not in Channels edit, not in Audio Devices edit — config is in the SQLite DB, set via UI only). Parked; revisit after confirming the exact UI page via the Graywolf Discord/handbook. No custom udev rule was left behind.

**3. Graywolf now behind Cloudflare Access.** Added `graywolf.cnjmesh.me` to the cloudflared ingress (-> localhost:8082) and a DNS route, then created a Zero Trust self-hosted Access app with an email + PIN policy (same MFA model as the existing Malla app, ~24h session). Graywolf is TX-capable, so this closes the "open to the internet" hole — anyone hitting the hostname now gets the Cloudflare login wall first. Gotcha encountered: typing an address into the Private IP field triggered a stuck `use_clientless_isolation_app_launcher_url` error (known Cloudflare bug) — fixed by recreating the app cleanly via the "Public DNS" path and never touching the Private IP field. Note: activating the app required (re-)confirming the Zero Trust Free plan ($0).

**4. Confirmed-done housekeeping:** the ACK/REJ Discord filter TODO is DONE (three filter layers already present in graywolf-discord-bridge.py at message-match and SQL levels).

**5. MeshCore audit (done via another AI) reviewed.** Correct root cause on the meshcore-mqtt-bridge queue-fill (broker restart severed it, no auto-recover). Feedback given: the real finding is the bridge can't self-heal after a broker restart — needs a restart policy check, reconnect-logic check, and ideally a watchdog (same pattern as CoreScope/graywolf). Also flagged a hardware-mapping conflict: audit says ttyACM0=Heltec V4 observer / ttyACM1=RAK4631, standing notes say the reverse — verify on cnjmesh3. Both captured in todos.

**Also discussed (no action):** ISS-via-APRS (possible but wants a directional/Arrow antenna, not the fixed setup); antenna-contention planning for getting the Icom back on the roof (one mast at the eave can't cleanly hold 2x 2m + LoRa — the two 2m radios can't share an antenna since they're same-band; leaning toward UV-5R/APRS on the good antenna since it's the always-on job and the Icom is occasional).


---

### July 26, 2026 — meshcore-mqtt-bridge watchdog DEPLOYED (urgent hardening item, DONE)
Closed the highest-priority hardening item from the July 25/26 audit. The bridge (`meshcore-mqtt:local` on cnjmesh3) has `restart: unless-stopped` but that only covers a crash — the real failure is it stays running while going deaf after a Mosquitto restart (fills its 1000-msg queue, never reconnects), silently killing the MeshCore Hub feed on any routine cnjmesh1 maintenance. Confirmed the container config has NO reconnect/keepalive env var (`MQTT_BROKER=10.0.0.181`, `MQTT_PORT=1883`, QOS 1, retain true — nothing to flip), so a watchdog was the correct fix.

Deployed on cnjmesh3:
- `/opt/meshcore-mqtt-watchdog/watchdog.sh` — greps `docker logs --tail 40 meshcore-mqtt-bridge` for the unhealthy signature (last MQTT status line = `MQTT: stopped`, and/or `Queue: 1000/1000` with no later `MQTT: connected`) and issues `docker restart`. Healthy line format confirmed: `MQTT: connected | Queue: 0/1000 | Dropped: 0`. Optional Discord alert via `DISCORD_WEBHOOK` var (currently empty = silent auto-heal).
- `meshcore-mqtt-watchdog.service` (oneshot) + `.timer` (OnBootSec=2min, OnUnitActiveSec=3min) — runs every 3 min, enabled at boot. Verified `active (running)` with a real NEXT trigger and a first successful fire; dry-run correctly reported healthy.

Follow-ups (optional, not blocking): (1) paste the #cnjmesh webhook into the script for restart pings; (2) end-to-end proof by deliberately restarting Mosquitto on cnjmesh1 and watching the watchdog heal the bridge within 3 min (same validation approach used for the graywolf watchdog).


---

### July 26, 2026 — CoreScope "no packets from meshomatic in 64h" — FIXED (dead template sources were starving the ingestor)
The persistent CoreScope banner ("No packets from meshomatic in 3841 min" ≈ 64 h) was NOT a meshomatic-side outage. Root cause: two leftover template mqttSources in `/home/somog/meshcore-data/config.json` — `lincomatic` (ssl://mqtt.lincomatic.com:8883, not Charles's server) and `wsmqtt` (wss://wsmqtt.example.com/mqtt, a literal RFC-2606 placeholder domain with `your-username`/`your-password` creds) — were jamming the ingestor's connection loop with endless 30-second connect timeouts and retries (attempt #6000+). This starved the real `meshomatic` source of a clean connection slot. (These were previously logged as "harmless/cosmetic log spam" — that was WRONG; they were actively degrading ingest.)

Fix: removed both by name via a backup-first Python edit, then `docker restart corescope`. Result: `MQTT [meshomatic] connected ... attempt #1` in ~1 second, `Running — 2 MQTT source(s) connected`, and live status packets flooding in (incl. "CNJ Mesh Observer (EWR)" — Charles's own observer echoing back through the meshomatic cloud). Remaining sources: `local` + `meshomatic`. The banner clears on its own as fresh packets age in.

MeshOmatic MQTT access confirmed (screenshots): user `user_somog`, WebSocket host `mqtt.meshomatic.net:443` topic `meshcore/#`, TCP direct `us-east.meshomatic.net:31883`. **Access level is "Limited": max 2 simultaneous connections per account, and SNR/RSSI signal fields are filtered** unless you request Full Access from an admin. (Another reason the dead sources hurt — they were burning connection slots against that cap.)

Follow-up (see todos): immediately after the restart the Observers page showed the `local` source disconnected and the CNJ Mesh Observer row reading "6d ago / 0/hr" — but that snapshot was ~3 min post-restart, so likely restart-settling artifacts, not a real local-path outage. Needs a recheck after 10+ min of clean uptime before treating as real. Also captured a monitor idea: a per-source freshness watchdog so a stale CoreScope source pings Discord instead of relying on eyeballing the UI (this whole thing went unnoticed for 64 h precisely because nothing alerted).


---

### July 26, 2026 (evening quick-wins) — peer-check re-enabled + 1-hour down-delay
- **Re-enabled peer-check on cnjmesh2 and cnjmesh3** — both timers had been `inactive (dead) since July 23 22:24` (stopped during the cnjmesh1 WiFi troubleshooting and never restarted). So there was NO peer monitoring on 2/3 for ~2.5 days. `sudo systemctl start peer-check.timer` on each; both now active (waiting) with next-fire confirmed.
- **Raised down-alert delay to 1 hour** — added `Environment="DOWN_THRESHOLD=12"` to the peer-check.service on cnjmesh2 and cnjmesh3 (12 checks × 5-min interval = 60 min down before alerting). Purpose: no alert for planned reboots or carrying a Pi between rooms. Default was 3 (15 min). Committed service template updated to document this. Tradeoff accepted: a genuinely dead Pi also won't alert for an hour.
- **Confirmed cnjmesh1 does NOT run peer-check** — the "deploy to cnjmesh1 too" step from an earlier session was never done. cnjmesh1-down is still detected (both peers watch it + UptimeRobot), but cnjmesh2/3 each have only one watcher instead of two. Logged as a todo to close the redundancy gap (deploy on cnjmesh1 with DOWN_THRESHOLD=12), not urgent.

**Design confirmed (answering Charles's questions):** peer-check is edge-triggered — it sends exactly ONE down alert per outage (when the debounce threshold is crossed) and ONE "back online" on recovery; it does NOT re-alert every interval while down. It also lists affected services in the down alert and cross-posts Node 1/2 alerts to the Meshtastic community server. Note surfaced: there is NO periodic "still down" reminder — if the single down alert is missed, nothing repeats it. A daily still-down reminder could be added if wanted (not built).

---

### July 26, 2026 (night) — cnjmesh3 ACM device pinning — CLOSED (urgent hardening item)
Resolved the hardware-mapping conflict first: dmesg evidence from the original relocation session (confirmed in this repo) already had it right — `/dev/ttyACM0` = Observer (RAK4631/WisMesh Pocket, serial `06308D8BE14915FD`), `/dev/ttyACM1` = KPR2 (Heltec V4, serial `E8F60AC9DEB4`). The July 25 audit that flagged a conflict had it backwards; it was a secondhand review, not a fresh device check. Confirmed live via `udevadm info` on cnjmesh3 — matches standing notes exactly.

Discovered the OS had already auto-generated stable `/dev/serial/by-id/` symlinks for both boards (standard udev behavior for USB serial devices with unique serial numbers) — no custom udev rule needed. Recreated both containers to bind to those by-id paths instead of the raw ACM numbers, container-internal path kept identical (`/dev/ttyACM0`/`/dev/ttyACM1`) so no TOML config or env var changes were needed:

- `meshcore-packet-capture`: `--device /dev/serial/by-id/usb-RAKwireless_WisCore_RAK4631_Board_06308D8BE14915FD-if00:/dev/ttyACM0`
- `meshcore-mqtt-bridge`: `--device /dev/serial/by-id/usb-Espressif_Systems_heltec_wifi_lora_32_v4__16_MB_FLASH__2_MB_PSRAM__E8F60AC9DEB4-if00:/dev/ttyACM1`

Both verified healthy post-recreate with real traffic, not just container-up: packet-capture logs show live captured packets from the Observer (SNR/RSSI data, MQTT 3/3 → connected to local as 4th), and the bridge log shows `Serial Connection started`, MeshCore CONNECTED event on `/dev/ttyACM1`, and `MQTT: connected`. A future reboot or cable reshuffle can no longer cross-wire the Observer and KPR2 containers — each is now bound to a specific USB serial number, not an enumeration slot.

---

### July 27, 2026 (early AM) — CoreScope `local`/Observer feed recheck — CONFIRMED HEALTHY, item closed
Hours after the meshomatic config fix and the ACM by-id pinning work, rechecked whether the `local` source (Observer feed, tcp://172.17.0.1:1883) had genuinely settled or was still stuck disconnected as briefly seen right after the CoreScope restart.

Confirmed healthy two independent ways:
1. `meshcore-packet-capture` logs on cnjmesh3 show continuous live packet captures with `MQTT: 4/4` — all 4 configured brokers (letsmesh-us, letsmesh-eu, meshomatic, local) successfully receiving every packet, varying SNR/RSSI confirming real RF traffic, not stale data.
2. Mosquitto's own broker log on cnjmesh1 independently confirms it: `meshcore_client_A8C40BF_4` (the Observer's packet-capture client) is seen publishing to `meshcore/EWR/A8C40BF.../packets` roughly every 15 seconds, and the broker is actively forwarding those messages to subscribed clients in real time.

Note for future sessions: an initial `mosquitto_sub -t 'meshcore/#'` run through `docker exec` + `timeout` appeared to return nothing, which looked like a red flag — but cross-checking the broker's own log for that exact client ID showed the subscribed client (`auto-C4937B9B-...`) WAS receiving live PUBLISH messages the whole time. The empty terminal output was a display/buffering artifact of piping `mosquitto_sub` through `docker exec`+`timeout` in this terminal environment, not a real absence of data. **If a `mosquitto_sub` check ever again shows unexpected silence, cross-check `docker logs mosquitto` for the subscribing client's ID before concluding data isn't flowing** — the broker log is the more reliable source of truth than the terminal's own display in this setup.

Item removed from `todos.md` — fully resolved, no further action needed.

---

### July 27, 2026 (early AM, cont'd) — CoreScope local source: attempted IP fix, made things worse, reverted
Tried switching CoreScope's `local` mqttSource from the Docker bridge gateway (`172.17.0.1:1883`) to the LAN IP (`10.0.0.181:1883`), reasoning it was the same class of fragility as the original 8-day CoreScope outage. Backed up config first (`config.json.bak-20260726-2211`).

Result: worse, not better. On the new address, connection attempts climbed to #6 with zero successful "connected" log lines — previously (old address) it did eventually connect, just with instability. Reverted to the backup and restarted; confirmed both `mqttSources` broker lines back to `172.17.0.1:1883`.

While investigating, found the real symptom via Mosquitto's own broker log (not CoreScope's log, which doesn't show enough detail): CoreScope's client connects successfully (CONNACK accepted, auth fine) under a fresh random client ID, then closes ~15 seconds later with `disconnected due to protocol error` — a protocol-level issue, not a timeout or auth failure. This repeats continuously with a new client ID each cycle. Root cause NOT identified — added as a proper open investigation item in `todos.md` with suggested next steps (version compatibility check, packet capture, topic-subscribe syntax review) rather than guessing further tonight.

Confirmed CoreScope's config also has a `meshomatic` mqttSource, connecting via `wss://mqtt.meshomatic.net:443/mqtt` — this is a legitimate, separate national community relay CoreScope was configured to also pull from, unrelated to and not requiring anything from the original meshomatic.net account signup. Worth remembering this distinction came up as a point of confusion tonight.

---

### July 27, 2026 (early AM, cont'd) — CoreScope Observer confirmed healthy in UI; note on Observers vs Nodes search
Verified via the CoreScope Observers page (not the home-screen node search, which doesn't index observers) that CNJ Mesh Observer is Online: last status update and last packet observation both ~1 min ago, 33,936 total packets, 10 pkts/hr, 6d5h uptime, battery 4075 mV, no anomalies. Confirms the `local` source's periodic reconnect cycling (documented above) isn't currently causing meaningfully stale data in practice — it recovers fast enough that CoreScope's home screen shows no "no packets" warning for either `local` or `meshomatic`.

Noted for future reference: CoreScope's home-screen search box ("Find your nodes to start monitoring them") only indexes **Nodes** (claimable mesh devices), not **Observers** (listening stations like the RAK4631). Searching an observer's name there will always return "No nodes found" — this isn't a bug, just an unlabeled category split in the UI. Observers must be found via the dedicated **Observers** tab in the top nav instead.

---

### July 27, 2026 (late night, Opus) — Tilly packet_bridge: CNJ side built & deployed, bridge-subscribe not yet active
Full detail is in todos.md under the cross-mesh bridge item. Summary:
- Confirmed KPR2 firmware v1.16.0-07a3ca9 (06-Jun-2026) supports CMD_SEND_RAW_PACKET (cmd 65, added v1.15.0). Method: `docker stop meshcore-mqtt-bridge` on cnjmesh3 to free /dev/ttyACM1, then `pipx install meshcore-cli` and `~/.local/bin/meshcli -r -s /dev/ttyACM1 ver` (the `-r` repeater flag is required).
- Built Tilly's fork (github.com/Tilton53/meshcore-mqtt) as a NEW image `meshcore-mqtt:bridge` on cnjmesh3, leaving the working `meshcore-mqtt:local` untouched.
- Recreated the container from the new image with packet_bridge env vars (endpoint b, peer a, link backhaul-1). Container healthy; KPR2's normal capture/status feed fully working on the new image.
- Config loads perfectly and a hand-built worker gets `_bridge_topics={'meshcore/bridge/v1/backhaul-1/a/tx':'a'}` — BUT the running process never logs `Subscribed to bridge topic:` and its MQTT client connects as `meshcore-mqtt-8da2a76f` (random suffix) instead of the `meshcore-mqtt-backhaul-1-b` bridge naming. So packet_bridge is NOT active in the live process yet.
- Next step (cheapest first): `docker ps -a | grep meshcore` on cnjmesh3 to check for a stale/duplicate OLD container still running — the random client ID suggests the old `:local` instance may still be up alongside the new one. Then LOG_LEVEL=DEBUG restart, then trace the on_connect callback. A "queue 1000 vs 128" lead was a confirmed red herring — do not rechase it.
- Meta note: this diagnosis burned a lot of tokens on source-diving that a `docker ps -a` and a DEBUG restart should have short-circuited. Next session: check for duplicate containers and turn on DEBUG logging FIRST before reading source.

---

### July 28, 2026 — Tilly packet_bridge: LOCAL subscribe bug RESOLVED (was pre-fix code)
Last night's "bridge not subscribing" bug is fixed. Root cause: we built from Tilly's pre-fix code. He pushed a fix adding a `topic_root` field (env: `PACKET_BRIDGE_TOPIC_ROOT=meshcore/bridge`) — without it, the bridge silently never subscribed. Fixed by: git pull in ~/meshcore-mqtt-tilly, docker build -t meshcore-mqtt:bridge . (rebuild REQUIRED after pull), recreate container with the new TOPIC_ROOT env var + persistent dedup volume (-v ~/meshcore-bridge-data:/data, dedup_db=/data/packet-bridge-b.sqlite3) + LOG_LEVEL=DEBUG. Verified: client ID now `meshcore-mqtt-backhaul-1-b`, and `Subscribed to bridge topic: meshcore/bridge/v1/backhaul-1/a/tx` fires. CNJ endpoint b is fully live. The queue-1000 and duplicate-container theories from last night were both red herrings.

Remaining blocker for end-to-end: broker reachability. Tilly can't reach mqtt.cnjmesh.me (Cloudflare tunnel = WSS not raw TCP 1883). Both endpoints need a shared reachable broker before any packets actually cross.

---

### July 28, 2026 — Two investigations: CoreScope local-source lead found, Mosquitto WS listener bug found (neither fixed yet — both documented for pickup)

**CoreScope `local` source ("No packets from local in 2049 min" recurring bug):** Found a strong candidate root cause via web search — eclipse-mosquitto GitHub issue #2681 describes a client disconnecting with "protocol error" due to sending a zero packet identifier on SUBSCRIBE/QoS>0 PUBLISH, which Mosquitto 2.0.11+ (you're on 2.0.22) strictly rejects per MQTT spec. Matches the connect→subscribe→protocol-error pattern logged July 26-27 almost exactly. NOT YET CONFIRMED — attempted a tcpdump capture (had to install tcpdump first) but the 20s window only caught keepalives, missed a real connect cycle. Also discovered: `local` has now fully stopped retrying (zero mentions in a 2-hour log window) rather than cycling — container's been up since July 27 02:20. Next session: restart CoreScope first (likely fixes it short-term), then re-run tcpdump right after restart to catch and inspect a real SUBSCRIBE packet's identifier bytes.

**Tilly bridge — Cloudflare/WSS investigation:** Confirmed cloudflared itself is healthy (ruled out Tilly's "tunnel is dead" guess with evidence — 2 days uptime, no crash loop) and the tunnel config correctly points mqtt.cnjmesh.me at localhost:9001 (Mosquitto's websockets listener). But found a real bug: port 9001's WS handshake never completes, even tested purely locally bypassing Cloudflare — curl WS-upgrade attempts hang and return empty/0 bytes. Ruled out: wrong Mosquitto version, missing config line, port not published, stale config. Suspected: the WS listener's accept loop may be stuck in the long-running Mosquitto process (zero "New connection" log lines for port 9001 vs. instant logging for 1883). NOT YET DONE: `docker restart mosquitto` — deliberately held off since it's a live broker every service depends on; next session should do the restart then immediately retest the WS handshake locally and via the public hostname.

Both threads are real, active leads — not guesses — but require the next session to actually execute the restarts/captures to confirm.

---

### July 28, 2026 (evening) — EMERGENCY: cnjmesh1 root disk hit 100% full, root cause found and resolved
SGA reported Malla stuck loading. Traced through mqtt-malla-capture-1 logs (`OSError: No space left on device`) to `df -h` showing cnjmesh1's root filesystem at 100% full, 0 bytes free. Found the actual culprit via a full container-log-size scan: **mqtt-filter had a 35GB unrotated Docker log** (Malla's own capture log was a comparatively minor 1.1GB). This matches a previously-flagged suspect from months ago ("leak/backlog cause in mqtt_filter.py") — now confirmed as the real, dominant cause. Truncated both log files (`sudo truncate -s 0 <path>` — safe, doesn't touch the running container). Disk recovered from 100%/0 free to 43%/32GB free immediately.

This is the second time an unrotated container log has filled the root disk (first was the 37GB Mosquitto log tied to the original board failure months ago). Log rotation is still only applied to Mosquitto — mqtt-filter and ~10 other containers remain unbounded. This needs to actually get finished, not firefought container-by-container as each one happens to hit the ceiling. Also worth investigating separately why mqtt-filter specifically produces so much log volume (35GB is a lot for a filtering service — possible verbose logging or an error retry loop).

---

### July 30-31, 2026 — Malla emergency: disk-full root cause fixed, retention set, current status = reachable but slow (not resolved)
Continuation of the disk-full incident logged earlier. Summary of everything done and current confirmed state:

**Fixed:** cnjmesh1 root disk (was 100% full due to mqtt-filter's 35GB unrotated log) truncated back to 32GB free. Malla's own 1.1GB log also truncated. Both mqtt-malla-capture-1 and mqtt-malla-web-1 restarted and confirmed healthy/ingesting live data (real packets flowing, e.g. AgentFourtyTwo, Rak Roof Bot, Sense Card).

**Set:** `data_retention_hours: 2160` (90 days) uncommented in `/opt/stacks/malla/config.yaml` (was `0` = never delete). Restarted both malla containers to pick it up.

**NOT confirmed:** whether retention pruning actually shrinks the existing 1.7GB database — checked immediately after restart and size was unchanged (still 1.7GB). No prune/retention/delete log lines found in either container's logs. Likely explanation: pruning may only apply going forward, or run on a delayed/scheduled basis rather than immediately at startup — Malla's exact retention-enforcement mechanics are NOT understood, only the config option's existence is confirmed. Worth checking again after some real time has passed (a day+) to see if the DB has actually shrunk.

**Root cause of ongoing slowness:** confirmed via mqtt-malla-web-1 logs — a single "Gateway statistics" query took 50 seconds to compute, directly consistent with querying a 1.7GB unpruned SQLite database. This explains: SGA's original "stuck loading" report, a direct local `curl` to port 5008 timing out at both 5s and 8s windows, and tonight's final confirmed state.

**CURRENT STATE as of end of session:** Malla is reachable, Cloudflare Access (email+PIN login) works fine — but the site itself loads very slowly due to the large, still-unpruned database. This is NOT the disk-full problem (that's fixed) — it's a separate, ongoing performance issue tied to dataset size. Cloudflare Access itself was investigated as a possible culprit for an "totally down" report mid-session but self-resolved before a root cause was found — worth noting Access wasn't confirmed broken, may have been transient or related to the same backend slowness (a login redirect timing out while the backend was still catching up).

**Next session:** (1) check if DB size has dropped after retention had time to run; (2) if not, investigate Malla's actual retention/pruning mechanism (check its GitHub docs/source for how `data_retention_hours` is enforced — scheduled job vs on-write vs manual trigger); (3) if pruning genuinely isn't happening, may need a manual one-time cleanup query against the SQLite DB directly, or check for a Malla CLI/admin command that triggers it.

---

### July 31, 2026 — cnjmesh2: removed malla2 from the oktomqtt filter, pointed it at the raw topic (matches cnjmesh1's Malla)
**Goal (Charles):** make `malla2.cnjmesh.me` on cnjmesh2 run the same as `malla.cnjmesh.me` on cnjmesh1 — i.e. drop the oktomqtt filter dependency. Temporary for now, possibly permanent.

**Why this works / what was confirmed first:** cnjmesh1's Malla (`mqtt-malla-capture-1`) never used its filter either — it subscribes directly to raw `msh/US/#` (`MALLA_MQTT_TOPIC_PREFIX=msh`, `MALLA_MQTT_TOPIC_SUFFIX=/US/#`). cnjmesh2's Malla (`malla-capture`) was instead downstream of oktomqtt, subscribed to `filtered/msh/+/+/+/#`. oktomqtt's own INPUT was already `msh/US/#`, so the raw topic is present on cnjmesh2's local broker — pointing Malla straight at it means the same data with no gap. Confirmed both configs against the install-maps before touching anything.

**Change made (cnjmesh2, `~/meshtastic-mqtt/docker-compose.yml`):** edited `malla-capture`'s two topic env vars:
- `MALLA_MQTT_TOPIC_PREFIX`: `filtered/msh` → `msh`
- `MALLA_MQTT_TOPIC_SUFFIX`: `/+/+/+/#` → `/US/#`
Edit was done via a Python script (`/tmp/malla_topic_fix.py`) that required each old line to appear exactly once before touching anything, backed up the file, and printed a diff. **Backup on the Pi: `~/meshtastic-mqtt/docker-compose.yml.bak-preoktomqtt`.**

Then `cd ~/meshtastic-mqtt && docker compose up -d malla-capture` (had to be `up -d`, not `restart`, to pick up the env change; named the service so oktomqtt was untouched at this step). Verified in `docker logs malla-capture`: connected to `mosquitto:1883`, **subscribed to `msh/US/#`** (raw, not filtered), existing DB intact (661 nodes / 151,200 packets carried over), live packets flowing, and a real decrypt succeeded on its own (SBNJ Kendall Park Roof Node 6, key 1/1) — so Malla is decoding the raw stream itself with no oktomqtt in the path. Active-node count ticked up across stats lines = stable ongoing ingest.

**Then disabled the filter (cnjmesh2):** `docker stop oktomqtt`. Because its restart policy is `unless-stopped`, a manual `docker stop` keeps it down across Docker daemon restarts AND full host reboots. The ONLY thing that revives it is an explicit full-stack `docker compose up -d` (no service named) from `~/meshtastic-mqtt`, which reconciles against the compose files (both still define oktomqtt) and would recreate it.

**Note on file layout:** cnjmesh2's compose is split across TWO files that Compose auto-merges — `docker-compose.yml` (main, all four services) and `docker-compose.override.yml` (an oktomqtt-only block with extra env vars: `CHANNEL_KEYS`, `NO_DECRYPT_DEFAULT`, `ALLOW_NO_BITFIELD`, `REJECT_LOG_FILE`, `EXEMPT_NODES`, `SHOW_STATS`, `DEBUG`). Both carry an obsolete `version: '3.8'` line (harmless Compose warning). If oktomqtt is ever made permanent-removed, it has to come out of BOTH files.

**HOW TO REVERSE (temporary → back to filtered):**
1. `docker start oktomqtt` (cnjmesh2) — brings the filter back.
2. Revert the two env lines in `~/meshtastic-mqtt/docker-compose.yml` back to `MALLA_MQTT_TOPIC_PREFIX=filtered/msh` and `MALLA_MQTT_TOPIC_SUFFIX=/+/+/+/#` (or just restore `docker-compose.yml.bak-preoktomqtt` over it).
3. `cd ~/meshtastic-mqtt && docker compose up -d malla-capture` to re-point Malla at the filtered topic.

**IF MADE PERMANENT instead:** remove the `oktomqtt` service block from BOTH `docker-compose.yml` and `docker-compose.override.yml` (with backups), then re-run `collect-inventory.sh` on cnjmesh2 and this gets pushed. Left as a todo until Charles decides.

**Pi Zero 2 W caution (512MB RAM board) — flagged, not yet a problem:** malla2 now eats the raw firehose instead of oktomqtt's validated/deduped output, so more volume + it does its own per-packet decrypt. Three gauges to watch on cnjmesh2 over the next day: (1) RAM/swap (`free -h`, `docker stats`) — 512MB shared across malla-capture + malla-web + mosquitto; (2) DB/SD growth — raw stream writes more rows to `meshtastic_history.db`, confirm Malla retention/cleanup is actually bounding it (same disk-fill risk that hit cnjmesh1 twice); (3) Docker log rotation — malla-capture logs per-packet, confirm cnjmesh2's `/etc/docker/daemon.json` has the 10MB×3 cap so the container log can't balloon. If any get tight, re-enabling oktomqtt is the quickest volume-reduction safety valve — another reason it was left stoppable rather than deleted.

**Housekeeping still due:** `install-map-cnjmesh2.md` needs a `collect-inventory.sh` regen to reflect oktomqtt's stopped state + the new malla-capture topic values (the committed map still shows the old `filtered/msh` config and oktomqtt running). Not a reversal risk — full reversal detail is captured above.

---

### July 31, 2026 (cont.) — cnjmesh2: added Docker log rotation (was completely unbounded)
Follow-up to the oktomqtt/malla2 change above. While checking whether the raw-firehose switch created any resource risk on the Pi Zero 2 W (512MB), found cnjmesh2 had **NO `/etc/docker/daemon.json` at all** and all containers running with `{json-file map[]}` — i.e. zero log rotation, unbounded growth. This is the exact setup that filled cnjmesh1's root disk twice (37GB Mosquitto log, 35GB mqtt-filter log). cnjmesh2 had plenty of headroom (45G free / 19% used, Malla DB only 68M, RAM tight-but-stable at ~198Mi avail + 197Mi swap, not thrashing) so nothing was failing — this was preventive.

**Fix applied (cnjmesh2):** created `/etc/docker/daemon.json` with `json-file` driver, `max-size: 10m`, `max-file: 3` (matches cnjmesh1's pattern — 30MB cap per container). Validated the JSON, `sudo systemctl restart docker` to load the default, then `docker compose up -d --force-recreate malla-capture malla-web mosquitto` (daemon defaults only apply to newly-created containers). Named those three explicitly so oktomqtt stayed stopped — confirmed via the compose output (only the three recreated) and inspect. All three now show `{json-file map[max-file:3 max-size:10m]}`. oktomqtt (still stopped) will only get the cap if/when it's ever recreated — moot while stopped, and it's slated for removal if the change goes permanent.

Note: both cnjmesh2 compose files still carry an obsolete `version: '3.8'` line (harmless Compose warning) — optional future cleanup, not done.

---

### July 31, 2026 (cont.) — cnjmesh1: full outage post-mortem (ROOT CAUSE: Xfinity bill) + 6 chronic findings
**Reported symptom:** malla.cnjmesh.me and meshview appeared down; Charles felt "something very off" with cnjmesh1 since the post-death board replacement, and asked about an OS upgrade. Started as OS-upgrade + diagnose-root-cause, became a live outage investigation.

**ROOT CAUSE OF THE OUTAGE: Xfinity/Comcast service was suspended for non-payment.** The uplink was blackholed at the gateway. Everything downstream failed as symptoms:
- `apt update` → `Temporary failure resolving` on every mirror (couldn't reach DNS).
- cloudflared → `failed to dial to edge with quic: timeout: no recent network activity`, retrying endlessly; then `systemctl restart cloudflared` hit a **start timeout** because a startup DNS lookup (`cfd-features.argotunnel.com`) blocked >10s.
- Malla/Meshview "down" publicly = tunnel down, not the apps.
Resolved the moment Charles paid the bill: gateway ping recovered (0% loss), internet + DNS restored, `systemctl reset-failed cloudflared && restart` came up clean, tunnel re-registered edge connections and **stabilized** (no flapping after link settled), and **`https://malla.cnjmesh.me/` confirmed reachable end-to-end (302 in 6.5s)**. Meshview was healthy locally the whole time (302 on localhost:8080).

**DIAGNOSTIC PATH (for the runbook):** the tell that isolated it to the gateway (not the Pi) — `ip route` showed correct `default via 10.0.0.1`, wlan0 UP/associated to C4Somogyi-24, NetworkManager `connected`, signal healthy (-63 dBm), ARP resolved the router MAC — i.e. **every layer on the Pi was correct**, yet `ping 10.0.0.1` = 100% loss and `10.0.0.1:53` unreachable. Config perfect + gateway won't pass traffic = problem is upstream of the Pi. **>> RUNBOOK: when cnjmesh1 loses all outbound (apt/tunnel/DNS all failing at once) and the Pi's own route/WiFi/ARP check out, CHECK THE XFINITY UPLINK / BILL FIRST before rabbit-holing into DNS, IPv6, cloudflared, or memory. This cost ~2 hours of symptom-chasing.**

**SIX CHRONIC FINDINGS (real, none are emergencies, all deferred to a clear-headed session — NOT to be done post-outage/tired):**

1. **[PRIORITY — DATA LOSS RISK] Malla DB is 2.0GB on a Docker NAMED VOLUME, likely NOT backed up.** Actual path: `/var/lib/docker/volumes/mqtt_malla_data/_data/meshtastic_history.db` (2.0G + 77M uncheckpointed WAL). The PowerShell DR backup-pull targets bind-mount paths under stack dirs; a named volume under `/var/lib/docker/volumes/` is almost certainly NOT covered. If cnjmesh1's SD card dies (this is the REPLACEMENT board, no track record), the entire Meshtastic history is lost. **FIX: extend backup to cover the named volume (or `docker run --rm -v mqtt_malla_data:/v -v ...:/backup ... tar` it). Verify before any DB prune.** NOTE: cnjmesh2's Malla is a bind mount (`~/meshtastic-mqtt/malla`) — inconsistent between boxes.

2. **`collect-inventory.sh` doesn't resolve named-volume source paths.** The 2GB DB was invisible in install-map-cnjmesh1.md because the script surfaces bind mounts but not named-volume `/var/lib/docker/volumes/...` sources. **FIX: enhance the script to resolve named volumes to their host paths + sizes.**

3. **Malla slowness root cause = 2GB DB + uncheckpointed 77MB WAL.** The 24h gateway-stats aggregation takes **58.3s** (logged: "Gateway statistics computed in 58.278s"), cached only 300s — so every cold-cache page load times out browsers. App is healthy (returns 200), just grinding a huge DB on a starved box. **FIX: WAL checkpoint + retention/prune on the DB (after backup is confirmed). CoreScope's own project added an hourly WAL checkpoint for exactly this class of problem (v3.8.2 release note).**

4. **Docker memory cgroup accounting/limits DISABLED.** `docker stats` shows `0B / 0B` for ALL containers = kernel memory cgroup controller not enabled (missing `cgroup_enable=memory cgroup_memory=1` in `/boot/firmware/cmdline.txt`). Means NO per-container memory limits are enforceable → no guardrail against one container eating all RAM → contributes to the swap pressure/fragility. Likely a post-swap regression (fresh Trixie install never had the line re-added). **FIX: add to cmdline.txt — REQUIRES REBOOT, plan it, watch it come back up (16 containers slow to recover under swap).**

5. **Tooling baseline not restored post-swap.** No `dig`, `nslookup` installed (had to diagnose DNS with getent/ping/bash-/dev/tcp). Another "replacement board never brought to original's baseline" item. **FIX: `apt install dnsutils` + audit what else the original had.**

6. **Xfinity link up but jittery post-restore.** Gateway ping 175–313ms, cloudflared briefly flapped connections while settling. Common after suspend-clear. **FIX (optional, when convenient): power-cycle the Comcast gateway to force clean re-provision. NOT a Pi action.**

**CAPACITY VERDICT (answers Charles's opening "something feels off"):** it wasn't one thing. The OUTAGE was purely Xfinity (Pi was healthy). The chronic "off" feeling = the replacement board was never restored to baseline (findings 4,5) AND the box is over-subscribed (16 containers, 1.8GB RAM, ~40-90MB free, 1.5GB swap, no memory guardrails) with a bloated Malla DB. NO OOM kills observed (kernel isn't reaping) so it's fragile/slow, not actively crashing. The offload-vs-headroom-vs-rebuild decision from the top of session is still open — now with data behind it — and deliberately deferred to a fresh session, not decided tired post-outage.

**Confirmed NOT problems (ruled out this session):** OS is current Trixie (kernel 6.12.62, nothing to upgrade to). WiFi power-save correctly off. resolv.conf correct. Disk fine (54% / 26G free). Meshview healthy (systemd services meshview-db/meshview-web, NOT docker). Route/WiFi/ARP config all correct.

---

### July 31, 2026 (cont.) — cnjmesh1: manual Malla DB backup taken; session closed
Took a manual consistency-safe snapshot of the Malla DB while addressing the backup-gap finding above: `docker exec mqtt-malla-web-1 python3 -c "...sqlite3 .backup..."` inside the container (in-place page-copy, `sqlite3` CLI not present in the image so used Python's `sqlite3.backup()` API), then copied the resulting snapshot out of the Docker named volume to the host. **Result: `/home/somog/backups/malla-backup-20260731.db`, 2.0G, confirmed present.** This is a one-time manual backup, NOT yet automated — `cnjmesh1-backup.sh` still does not cover the named volume (see todos.md). Still needs to be copied off-Pi (scp to laptop / OneDrive) — not yet done as of session close.

Noted during this: the ~5-8 min it took to copy 2GB visibly degraded cnjmesh1 further (Charles reported malla.cnjmesh.me giving a Cloudflare "host error" on his phone during the copy) — consistent with the box's chronic memory/swap pressure (finding #4 above), not a new problem. Should clear once the box is idle.

**Session closed here at Charles's request (token budget).** Malla's slowness is NOT resolved — explicitly deferred, not forgotten. Do not assume DB size is the confirmed root cause of the 58s query; verify via query plan/indexes (read-only) before any VACUUM next session.

---

### July 31, 2026 (cont.) — CORRECTION: malla.cnjmesh.me confirmed DOWN, not just slow. Session stopped here (credit budget).
Earlier same-session entries said Malla was "healthy, just slow on cold cache" — that was true at the time it was checked (58s query, then returned 200) but is **NOT the current state**. After the manual 2GB DB backup copy, Charles reported a Cloudflare "host error" on his phone. Follow-up local checks confirmed a real outage, not cache coldness:
- `curl localhost:5008` (local, bypassing tunnel): **timeout, 0 bytes, 15s and 20s** — consistent failure, not a one-off.
- `docker restart mqtt-malla-web-1`: container restarted, but **still not serving 30+ seconds later** (still timing out at 20s).
- Container `docker ps` shows `Up`, but the Flask process inside is not accepting/responding to requests.

**Root cause NOT confirmed.** Leading hypothesis, not verified: the box's chronic memory/swap pressure (findings #4 in the outage post-mortem above) was pushed over the edge by the 2GB backup-copy I/O load, and malla-web can't fully start/serve under current memory conditions even after a restart. Not proven — could also be the 2GB DB itself blocking startup (e.g. WAL recovery, index load) rather than memory. **DO NOT ASSUME CAUSE — diagnose fresh next session with `docker logs mqtt-malla-web-1` (was not captured before session end) and `free -h` (was not captured after the failed restart).**

**STATUS AT SESSION CLOSE: malla.cnjmesh.me / mqtt-malla-web-1 is DOWN — confirmed via local curl, not just tunnel/public access.** This is NOT resolved. Stopped here at Charles's request due to session credit budget, not because the issue was fixed. Next session: start with `docker logs --tail 30 mqtt-malla-web-1` and `free -h` on cnjmesh1 before any further action.

---

### Aug 1, 2026 — cnjmesh1: Malla DB pruned to 30 days + VACUUMed (speed fix FAILED); gateway-unreachable pattern recurred 3rd time
**Malla DB work (continuation of July 31 outage session):** Confirmed via Malla's own upstream repo (`github.com/zenitraM/malla`, `AI.md`) that the project is explicitly "vibe coded" by its author with scalability/maintainability NOT a priority — corroborates that the slow query is an application-code issue, not a DB-tunable one. Investigated actual ingestion rate before pruning: DB spans Jan 19 - Jul 31 (193 days); rate has climbed steadily and accelerated sharply (~3,160 rows/day in the oldest ~90-day slice vs ~172,000 rows/day in the most recent 30 days) — consistent with cnjmesh1 progressively picking up meshcore-hub, KPR1 bridge, CoreScope, and more Meshtastic gateway/bridge traffic over these months. This is real traffic growth, not DB-age artifact.

Given the 6-month history, chose 30-day retention (not 90/60, which barely reduced volume; not 7/14, to preserve more history). **Executed: deleted 689,299 rows older than 30 days, then VACUUM (813.3s / ~13.5 min).** DB shrank 2.0GB → 1.7GB — a real, confirmed reduction. Restarted malla-capture/malla-web.

**RESULT: DID NOT FIX THE SPEED PROBLEM.** Query time before any DB work: ~45-48s. After VACUUM+ANALYZE+690K-row-delete+VACUUM (2 full VACUUM passes total across the session): **still ~41s.** Conclusively rules out DB size/bloat/missing-index/stale-stats as the cause — three separate remediation attempts, minimal effect. **Root cause is very likely in Malla's application code** (single-threaded Flask dev server + likely inefficient Python-side stats computation), not the database. This needs a source-code-level look, not further DB operations. DO NOT run further VACUUM/prune cycles expecting a speed fix — that avenue is exhausted.

Also installed `malla-warmcache.service` + `.timer` (curl to :5008 every 4 min via systemd) to keep the 5-min Flask cache warm so real visitors don't hit the ~41-48s cold path. **Testing was inconclusive/failed** — a curl immediately after a confirmed-successful warm-up run still timed out at 10s. Timer is left installed and enabled, but its effectiveness is UNVERIFIED. Do not assume it's working.

**Net Malla DB outcome: database is smaller, cleaner, backed up (see below) — but malla.cnjmesh.me speed is NOT fixed. This was the wrong root-cause tree; next session needs to look at Malla's actual Python code (gateway_service.py or similar), not more DB tuning.**

---

**SEPARATE, MORE URGENT: gateway-unreachable pattern recurred a 3rd time, this time affecting reachability from OTHER LAN hosts (not just cnjmesh1's own uplink).**

Roughly a day after the July 31 outage (which was root-caused to the Xfinity bill and resolved), Charles reported cnjmesh1 alerting as down again (Malla AND fing both alerting). Diagnosed: disk usage had jumped 54%→85% (8.4G free) in one day — plausibly from the 1.7-2GB Malla backup snapshot + DB rewrite churn left on the Pi overnight; inodes fine (12%), no filesystem corruption in dmesg, so NOT a disk-health issue.

Attempted to scp the Malla backup off cnjmesh1 to Charles's laptop to reclaim space — **failed: laptop could not reach cnjmesh1 at all.** `ping 10.0.0.181` failed (expected — Windows blocks ICMP by default, not conclusive) but critically **`Test-NetConnection -ComputerName 10.0.0.181 -Port 22` also failed (`TcpTestSucceeded: False`)** — a real, non-ICMP failure. Charles's existing SSH session to cnjmesh1 (opened earlier) remained alive and responsive throughout (TCP connections can survive a routing blip that blocks new connections). From inside that live session: `wlan0` UP, correctly addressed (`10.0.0.181/24`), but **`ping 10.0.0.1` (gateway) = 100% loss** — the IDENTICAL signature from the July 31 outage (Pi-side config perfect, gateway unreachable), now observed a 3rd time.

**THIS TIME the fix was NOT executed** — Charles needs to be physically home to power-cycle the Comcast gateway (unplug 60s, plug back in, wait 3-5 min), and had to step away. **>> PENDING ACTION: power-cycle the Xfinity/Comcast gateway when Charles is home. Verify after with `Test-NetConnection -ComputerName 10.0.0.181 -Port 22` from the laptop — `TcpTestSucceeded: True` = fixed.**

**PATTERN NOTE for runbook:** "Pi config correct, WiFi associated, gateway unreachable" has now happened 3x in ~36 hours (July 31 outage, and twice more Aug 1). The July 31 instance was confirmed caused by an Xfinity billing suspension and resolved by payment — but recurrence AFTER payment/restoration suggests either (a) the link genuinely destabilized and needs the deferred gateway reboot, or (b) something router-side (possibly related to the replacement Pi's new WiFi MAC — flagged July 31, never fully investigated) is causing intermittent drops. **If the gateway power-cycle does not produce a lasting fix, escalate to investigating the MAC-address/router-config angle rather than re-diagnosing from the Pi side again — the Pi's own config has now checked out clean 3 times in a row.**

**Charles's assessment, worth preserving verbatim in spirit:** frustration that this is recurring "every day" and questioning whether the hardware is worth continuing to troubleshoot vs. replacing. Noted for the offload/rebuild capacity decision still pending from July 31 (see prior entries) — this recurring connectivity issue is a separate axis from the memory/capacity issue, and should be evaluated separately (network/gateway problem vs. Pi capacity problem) rather than conflated.

---

### Aug 2, 2026 (~5am) — Malla root cause CONFIRMED: single-threaded Flask dev server, not DB size. Gunicorn fix identified but NOT completed.

**CORRECTION to earlier same-session entries:** a 3.2s query time was observed and mistakenly reported as the pruning fix working. It was NOT — a later request in the same session logged `Gateway statistics computed in 42.999s`, confirming the query cost is essentially UNCHANGED from before any pruning/VACUUM work. The 3.2s reading was luck (landed on a warm cache), not a fix.

**Real root cause, confirmed:** Malla runs on Flask's single-threaded dev server (`/app/.venv/bin/malla-web`, confirmed via `docker inspect`). While the ~40s dashboard stats computation runs, other request types (packets page, API endpoints) DO get served (different code path), but concurrent/dashboard requests queue or time out behind it. This is what produces the "up and down" experience Charles reported — not truly down, but effectively unusable because whether any given request lands during the ~40s window is unpredictable.

**Fix identified: run Malla under gunicorn (multi-worker) instead of the Flask dev server.**
- Confirmed factory function: `create_app()` at line 68 of `/app/src/malla/web_ui.py` — NOT a module-level `app` object (an `from malla.web_ui import app` import fails). Correct gunicorn target string: `"malla.web_ui:create_app()"`.
- `pip install gunicorn` inside `mqtt-malla-web-1` succeeded cleanly (gunicorn 23.0.0 installed, confirmed via error banner on next run — no image rebuild needed, base image already has what gunicorn needs).
- Test run on port 5009 (side-by-side, NOT touching live 5008): result was inconsistent/unresolved — gunicorn logged "Address already in use" on a second attempt (implying an earlier `-d` backgrounded instance WAS running), but curl to that port got instant "Connection refused" rather than a real response. Did not get this fully working before stopping for the night — this discrepancy needs to be understood before proceeding (worker startup timing? a stale/orphaned process? needs clean investigation, not more live trial-and-error at 5am).

**NEXT SESSION — do this first, in order:**
1. `docker exec mqtt-malla-web-1 ps aux | grep gunicorn` — check for orphaned/stuck gunicorn processes from tonight's testing; kill any found.
2. Retest gunicorn on port 5009 cleanly (foreground, watch full startup output, confirm each of the 3 workers actually binds — don't background with `-d` until confirmed working foreground first).
3. Once confirmed serving on 5009: make it permanent by editing the `mqtt-malla-web-1` service `command:` in `/opt/stacks/mqtt/docker-compose.yml` to launch gunicorn (`gunicorn -w 3 -b 0.0.0.0:5008 "malla.web_ui:create_app()"`) instead of the default entrypoint, then `docker compose up -d --force-recreate malla-web`.
4. NOTE: `pip install gunicorn` done via `docker exec` tonight is NOT persistent — it lives only in the running container's writable layer and will be LOST on next recreate/restart. The permanent fix needs gunicorn baked in properly: either add it via a custom Dockerfile layer, or reinstall as part of an entrypoint override/init script in compose. Do not just flip the `command:` without re-solving the gunicorn-install-persistence problem first, or the container will fail to start post-recreate.

**CoreScope: confirmed healthy tonight** — 200 response in 0.7s, clean ingest logs, no errors, no action needed.

**Session ended here (~5am) at Charles's judgment — mid-fix, deliberately not pushed further live. This is the correct stopping point: root cause is finally understood and correct, fix is scoped and partially validated, remaining work is clear and bounded for next session.**

---

### Aug 2, 2026 — ROOT CAUSE FOUND & RESOLVED: cnjmesh1 daily disk-fill = unrotated mqtt-filter log (30GB/day). Filter retired.

**The recurring daily disk-full problem on cnjmesh1 is finally root-caused and fixed** — not just cleared-and-recurring as it had been.

**Symptom:** cnjmesh1 hits 100% disk daily; Charles clears space, it refills next day, making the environment unreliable. (This session it was found AT 100% full, load avg 12.6, 54MB free RAM — Docker daemon so wedged that `docker inspect`/`docker logs` hung for 30+ min.)

**Root cause (confirmed, not inferred):** the `mqtt-filter` container (image `meshtastic-oktomqtt-filter:latest`) was writing a SINGLE json.log file that reached **30GB** — over half the 58GB disk — because (a) cnjmesh1 has NO Docker log rotation configured, and (b) the filter runs with `SHOW_STATS=true` + per-packet processing, emitting a huge volume of log lines continuously. Confirmed via `du` on `/var/lib/docker/containers/*/*-json.log`: the 30GB file mapped to container `mqtt-filter`; second-largest was mqtt-malla-capture-1 at 787MB.

**What mqtt-filter does (confirmed via its on-disk README at `/opt/stacks/mqtt/meshtastic-oktomqtt-filter/README.md`):** enforces the Meshtastic "Ok to MQTT" firmware-2.5+ privacy opt-in bitfield + decrypts packets, republishing only authorized packets from INPUT `msh/US/#` to OUTPUT `filtered/msh/US`. Defined in `/opt/stacks/mqtt/compose.override.yaml` (NOT the main compose.yaml — that's why an earlier grep of compose.yaml missed it; same override-file pattern as cnjmesh2's oktomqtt).

**Why stopping it is safe (confirmed, not assumed):**
- Malla-capture on cnjmesh1 subscribes to RAW `msh/US/#` (`MALLA_MQTT_TOPIC_PREFIX=msh`, `SUFFIX=/US/#`) — confirmed via live `docker inspect` AND the compose.override.yaml. It does NOT read the filter's output.
- Grep of `/opt/stacks/` + `/home/somog/` for `filtered/msh` found NO consumer — only the filter's own config files reference it. Nothing subscribes to `filtered/msh`.
- Therefore the filter was producing a consent-filtered topic that NOTHING consumed = pure overhead + the log flood.

**Charles's decision:** retire the OkToMqtt filter permanently. Rationale: the broader Meshtastic ecosystem (maps, public brokers, tools) largely does not honor the OkToMqtt flag anyway, so enforcing it locally into a topic nobody reads is effort without payoff.

**Actions taken this session:**
1. `sudo truncate -s 0` on the 30GB mqtt-filter json.log → disk 100% → 51% instantly (emergency space recovery to un-wedge the Docker daemon).
2. `cd /opt/stacks/mqtt && docker compose stop mqtt-filter` → stopped the flood source. Disk stable at 52% afterward, confirmed NOT climbing → proves the filter was the daily-growth source.

**REMAINING TO-DO (do next, when box is calmer):**
1. **Make the filter retirement permanent** — it's only `stop`ped; a future `docker compose up -d` (no service named) would restart it and reintroduce the flood. Remove/comment the `mqtt-filter` service block from `/opt/stacks/mqtt/compose.override.yaml` (with a backup) so it can't come back. Also clean up the leftover duplicate config files noticed in that dir: `mosquitto.env2`, `config/mossquitto.conf2`, `docker-compose.override.yaml1` (odd numeric-suffixed backups/cruft — verify they're unused, then remove).
2. **Add Docker log rotation on cnjmesh1** (it has NONE — this is the amplifier that let one container reach 30GB unbounded, and protects EVERY other container going forward). Create `/etc/docker/daemon.json` with json-file + max-size 10m + max-file 3 (same as we did on cnjmesh2 Aug 1), then `sudo systemctl restart docker`. NOTE: the restart bounces all 16 containers and will be SLOW on this loaded box — do it when it can be watched, not at end of a session. This is the belt-and-suspenders that permanently prevents ANY container from refilling the disk.
3. Re-run `collect-inventory.sh` on cnjmesh1 after the above to refresh install-map (it currently shows mqtt-filter as running).

**Also confirmed healthy this session:** CoreScope (200 in 0.7s, clean ingest). KPR1 bridge (`meshcore-mqtt-kpr1-bridge`) shows MESHCORE connected but MQTT DISCONNECTED — flagged, likely downstream of the disk emergency (Mosquitto struggling at 100% disk); recheck now that disk is recovered. cnjmesh3 health check was started but not completed (KPR2 `meshcore-mqtt-bridge` + Observer `meshcore-packet-capture` publishing to 10.0.0.181:1883) — finish next session.

---

### Aug 2, 2026 (cont.) — mqtt-filter PERMANENTLY REMOVED (not just stopped)
Followed through on the permanent removal:
1. Backed up `/opt/stacks/mqtt/compose.override.yaml` → `.bak-preremove` (sudo).
2. Rewrote compose.override.yaml to contain ONLY the `malla-capture` topic override (`MALLA_MQTT_TOPIC_PREFIX=msh`, `SUFFIX=/US/#`) — removed the entire `mqtt-filter` service block. Malla's raw-topic settings preserved.
3. `docker rm mqtt-filter` — deleted the stopped container object.

Result: mqtt-filter cannot return on reboot OR on `docker compose up -d` (no longer defined in compose). Image `meshtastic-oktomqtt-filter:latest` and source repo `/opt/stacks/mqtt/meshtastic-oktomqtt-filter/` remain on disk if ever wanted again. **Daily disk-fill root cause is now PERMANENTLY resolved.**

Remaining (lower priority now that the flood source is gone): (1) Docker log rotation on cnjmesh1 still absent — worth adding as belt-and-suspenders for any future container, but no longer urgent; needs the docker-daemon restart, do when box is calm. (2) Re-run collect-inventory.sh on cnjmesh1 to refresh install-map (no longer shows mqtt-filter). (3) Clean up leftover cruft files in /opt/stacks/mqtt: mosquitto.env2, config/mossquitto.conf2, docker-compose.override.yaml1.

---

### Aug 3, 2026 (~1:25am) — KPR1 "MQTT disconnected" DIAGNOSED: it's the external Tilly AWS broker, not local infra
Rechecked KPR1 (`meshcore-mqtt-kpr1-bridge` on cnjmesh1) after the disk fix — still `MESHCORE: connected | MQTT: disconnected`, so NOT a side effect of the disk-100% emergency (that theory ruled out). Dug into its config:

**Root cause: KPR1's bridge points at `MQTT_BROKER=mqtt.aws.tillyandthefish.com` (Tilly's EXTERNAL AWS broker), NOT the local Mosquitto.** So the disconnect is an OUTBOUND connection to someone else's internet-hosted broker failing — has nothing to do with cnjmesh1's local Mosquitto, disk, or network. This matches the git note that KPR1 is the "experimental cross-network packet_bridge" publishing outward to Tilly's AWS broker (a separate MQTT relationship from everything else). Local infra (CoreScope, Hub, Malla) is UNAFFECTED — they use the local broker.

Credentials in use: `meshdev`/`[REDACTED - broker password, scrubbed Aug 30 2026]`, topic prefix `meshcore`, port 1883, QOS 1, retain true. Serial side healthy (`/dev/ttyUSB3` — note: install-map says ttyUSB1, path has shifted; docs stale on that detail).

**Assessment:** low concern. Could be down because Tilly's AWS broker is offline, their creds changed, or an AWS network path issue — all outside Charles's control. AND KPR1 is already flagged for RETIREMENT (Charles didn't want 2 repeaters; KPR1 is in the garage, worse location than KPR2). So this experimental external bridge failing is not worth a fix — either ping Tilly to ask if their AWS broker is up (if keeping the experiment alive), or let it fold into the KPR1 retirement. NOT a late-night fix; captured for the health-check sweep.

---

### Aug 3, 2026 — CORRECTION on KPR1: it's being REPURPOSED to Tilly's fork, not retired
Previous entry framed KPR1's MQTT-disconnect as "ties to retirement" — that's WRONG per Charles. KPR1 is being dedicated to **Tilly's fork** (which is why its bridge points at `mqtt.aws.tillyandthefish.com`). This is an IN-PROGRESS integration that isn't working yet, NOT a node winding down. The MQTT-disconnect means the Tilly-fork integration is incomplete/broken and needs to be finished — this is an active TODO, not something to let lapse.

**TODO (keep on list): Get Tilly's fork up and running on KPR1.** The bridge connects to the radio fine (serial /dev/ttyUSB3, MESHCORE connected) but can't reach Tilly's AWS broker (`mqtt.aws.tillyandthefish.com`, user meshdev, port 1883). Next steps to diagnose: (1) confirm with Tilly whether the AWS broker is up + creds current, (2) test reachability from cnjmesh1 to that host:port, (3) check whether it needs TLS/8883 vs plain 1883, (4) confirm what "Tilly's fork" specifically requires vs the standard meshcore-mqtt bridge config. Reference Tilly's fork repo (git.meshworks.ru / nytera meshworks-malla was a different thing — confirm the correct Tilly fork repo) and coordinate with Tilly directly.

---

### Aug 2, 2026 — dracoling follow-up: two refinements to the Malla diagnosis

**1. "Suddenly hit a wall a couple weeks ago" is a diagnostic signal, not just frustration.** Charles told dracoling things were "humming until a couple weeks ago, then suddenly hit a wall." SUDDEN onset (vs gradual slowdown) points to a THRESHOLD being crossed — DB crossing a size where the gateway-stats query no longer fits in the 2GB Pi's RAM/cache and starts constantly paging through swap/disk. Aligns with: the DB crossing ~2GB, and/or the mqtt-filter disk-fill starting to bite around the same time. The timing correlation with mqtt-filter's log growth is worth checking.

**2. dracoling's key leads:**
- Runs Malla on a MEDIUM VIRTUAL SERVER, not a Pi. Explicitly flagged: "on a pi you might be running into disk lag trying to keep the whole thing loaded." = confirms our swap-bound-Pi finding. A 2GB Pi with DB too big to stay resident = constant disk paging during the query.
- Their fix history: "had to do a serious database cleanup at one point." Offered to dig up those cleanup notes TOMORROW — **take them up on it.**
- **CRITICAL LEAD: "if you're on a recent-ish version it should be clearing out old records regularly."** i.e. RECENT MALLA VERSIONS AUTO-PRUNE. If Charles is on an OLDER version, that's WHY the DB grew unbounded (we confirmed it wasn't auto-pruning — retention setting did nothing). This means the REAL root-cause fix may be **upgrading Malla to a self-pruning version**, NOT gunicorn. Reframes the shelved upgrade question: the upgrade may BE the fix, not optional polish.

**Revised next-session priority order for Malla:**
1. Check what Malla VERSION cnjmesh1 is running vs latest (does current version auto-prune? when was that feature added?). If we're old and newer auto-prunes -> upgrading is the root-cause fix.
2. Check access logs for bot/scraper load (dracoling's first lead) — esp. on public malla2. Cheap to verify.
3. Get dracoling's database-cleanup notes.
4. THEN decide gunicorn vs upgrade vs both, informed by 1-3. Gunicorn addresses concurrency/blocking; a self-pruning upgrade addresses DB growth; bot-blocking addresses load. These are THREE different levers for what may be overlapping causes — don't fixate on one.
Note the XSS/security angle (CVE-2026-43980, all versions <=0.1.7) also argues for upgrading — but confirm a newer version actually fixes it AND doesn't break our raw-topic/config setup before pulling.

---

### Aug 2, 2026 — KEY timeline ambiguity to resolve (from dracoling thread)

Charles noted to dracoling: **"I started to see issues, then the pi died, I replaced it, so unsure if due to the replacement or just a continuation of what I was observing before the old pi died."**

This is an important open question that NARROWS the diagnosis if resolved:
- If the slowdown PREDATED the board swap (issues seen before the original Pi died) -> argues AGAINST the replacement board being the cause, and FOR something that carried over. The Malla DB persists on a Docker named volume (`mqtt_malla_data`) across the hardware swap, so if the problem followed the DATA not the hardware, it reinforces dracoling's DB-size / Malla-version angle over any hardware explanation.
- If it started only AFTER the swap -> points more at the new board / its config regressions (cgroups disabled, tooling baseline, etc. — see July 31 findings).

**Resolvable next session:** line up (a) when the Malla slowdown actually began (its logs / the DB's own record timestamps / when the DB crossed ~2GB) against (b) when the board was physically replaced. This dates the onset and tells us which side of the swap it started — turning "unsure" into a fact.

Charles also told dracoling he's rebooting cnjmesh1 tomorrow "when I have time to actually monitor services starting" — consistent with the deliberate-reboot guidance already logged. Do the health-check sweep after that reboot.

**Status of the dracoling thread:** productive. Leads captured (bot/scraper load + Anubis; auto-pruning in recent Malla versions; DB cleanup notes coming; medium-VM vs Pi RAM/disk-lag angle; this timeline question). All folded into the revised Malla next-session plan above. dracoling offered to dig up their DB-cleanup notes tomorrow.

---

### Aug 2, 2026 — RESOLVED via Malla README: no version upgrade needed; three CONFIG features fix everything

Read the full Malla README (github.com/zenitraM/malla). Definitive answers:

**Charles was RIGHT that there's nothing to "upgrade" version-wise:** "No releases published" — no tags, no version numbers, no changelog. Rolling `main` / `:latest` only (105 commits). Only "upgrade" = pull a newer `:latest`.

**BUT all three of dracoling's leads are REAL, DOCUMENTED features — and they're CONFIG, not version-gated. This is the fix, and it's low-risk (config, not migration):**

1. **Auto-pruning = `data_retention_hours` config (THIS is what dracoling meant by "clears out old records").** Set `MALLA_DATA_RETENTION_HOURS` to a positive number -> deletes packet_history + node_info older than that, every hour, in background. Default `0` = disabled. **Charles's DB grew unbounded simply because this was never enabled — NOT because of an old version.** Fix: set e.g. `MALLA_DATA_RETENTION_HOURS=720` (30d) or `1440` (60d). Permanent self-pruning, ends the manual-prune cycle. (Note: this deletes rows but per SQLite won't shrink the file without a VACUUM — but ongoing it caps growth.)

2. **Gunicorn = officially supported, the RIGHT way (supersedes our 5am manual pip-install fumble).** Set env `MALLA_WEB_COMMAND=/app/.venv/bin/malla-web-gunicorn`. There's a `malla-web-gunicorn` script AND a `docker-compose.prod.yml` for it. Auto-detects workers from CPU cores. Also tunable: `MALLA_GUNICORN_WORKERS`, `MALLA_GUNICORN_THREADS`. This is the proper fix for the single-threaded-Flask blocking problem — via env var, no manual install, no image hacking. NOTE: our Aug-2-5am manual `pip install gunicorn` in the container was NON-persistent and the wrong approach — use MALLA_WEB_COMMAND instead.

3. **Anubis (bot-blocking, dracoling's first lead) = officially supported.** README has `trusted_proxy_client_ip_header: X-Real-IP` explicitly "Recommended for Anubis," plus `trusted_proxy_ips`. So putting Anubis in front to block AI/scrapers is a documented, supported integration.

**REVISED PLAN (all config changes, low-risk, do together next session):**
1. Set `MALLA_DATA_RETENTION_HOURS` (decide window — 30 or 60d) — stops unbounded DB growth permanently.
2. Set `MALLA_WEB_COMMAND=/app/.venv/bin/malla-web-gunicorn` — fixes the single-threaded blocking (the "up and down").
3. Optionally pull a fresh `:latest` while at it (gets any recent fixes incl. possibly the XSS CVE — verify) — but NOT required for the above two, which work on current image.
4. Bot-check the public malla2 access logs; add Anubis if scraper load is heavy there.
These are env-var/config changes in the compose files — far lower risk than the migration/gunicorn-hacking we were contemplating. Remember to preserve the raw-topic override (`MALLA_MQTT_TOPIC_PREFIX=msh`, `SUFFIX=/US/#`) on cnjmesh1.

**This supersedes earlier hedged notes** about "upgrade may be the fix" and the 5am manual-gunicorn approach. The real answer: enable retention + gunicorn via config. Charles's skepticism about upgrades was correct.

---

### Aug 3, 2026 — RECURRING OVERNIGHT OUTAGE PATTERN (Fing alerts) — needs dedicated investigation

**Charles flagged a real, recurring, TIMED pattern via Fing agent alerts:**
- Aug 2, 11:03 PM — Fing Agent "Home" (AGENT-88:A2:9E:3E:0E:7E) went OFFLINE — soon after we finished the session.
- Aug 3, 3:56 AM — came BACK ONLINE.
- ~5 hour overnight outage. Charles says this has been a COMMON/recurring thing.

**Why this matters:** recurring + overnight + roughly same times = points at something SCHEDULED, not random flakiness. This may be behind a lot of the "it was down when I checked" frustration across the whole week. This is a DISTINCT investigation from the disk-fill (already fixed) and the Malla slowness — a separate axis.

**Suspects to investigate (do NOT guess — verify each next session):**
1. **Scheduled jobs / cron / systemd timers running overnight** — check `crontab -l`, `sudo crontab -l`, `systemctl list-timers --all` on cnjmesh1 (and other Pis). Look for anything firing in the 11pm / late-night window. Candidates: Charles's own backup scripts, logrotate, **apt unattended-upgrades** (runs early-AM, can restart network/services), any watchdog doing aggressive restarts.
2. **DHCP lease renewal / networking flap** — ties directly to the recurring "nmcli connection down/up fixes it" gateway issue we saw MULTIPLE times this week. If the router's lease expires overnight and the Pi's renewal flaps, the Pi drops off the network at lease-expiry and recovers later. Check DHCP lease time on the router + NetworkManager renewal behavior. THIS IS LIKELY CONNECTED to the gateway-unreachable pattern (Pi config perfect, gateway unreachable, fixed by nmcli bounce — that's a DHCP/L2 renewal signature).
3. **WHICH device is the Fing agent** — MAC 88:A2:9E:3E:0E:7E. Determine if the Fing agent runs on cnjmesh1 (fing-agent.service is in cnjmesh1's install-map) or elsewhere, AND whether "offline" = just the Fing agent process died vs. the whole Pi/network dropped. Different problems. (cnjmesh1 install-map lists `fing-agent` — so this is very likely cnjmesh1 itself or its network dropping.)
4. Cross-reference: do the overnight outage times correlate with anything in `journalctl` on cnjmesh1 for that window? `journalctl --since "2026-08-02 22:45" --until "2026-08-03 04:15"` — look for network down/up, service restarts, OOM, scheduled job execution, cloudflared drops.

**Priority: HIGH.** A nightly scheduled event knocking the box/network offline would explain the recurring "down when I check it" experience and possibly the recurring gateway issue. Investigate as its own focused item. Likely the same root as the gateway-unreachable pattern — treat them as possibly-one-problem until proven otherwise.

### Aug 3 — SECOND monitor corroborates the overnight outage (UptimeRobot)
Independent confirmation of the Aug 2-3 overnight outage from a SECOND monitor:
- **UptimeRobot: meshview.cnjmesh.me DOWN at 10:33 PM Aug 2** (alert@uptimerobot.com).
- Fing: agent offline 11:03 PM Aug 2; back online ~3:56 AM Aug 3.
Two independent monitors, two services, same window = REAL outage, not a flaky sensor. Rules out monitor error.

**Refinements this adds:**
1. **Outage START is ~10:30-11:00 PM** (UptimeRobot fired 10:33, earlier than Fing's 11:03). Tighter window for log search: `journalctl --since "2026-08-02 22:20" --until "2026-08-03 04:15"` on cnjmesh1. Note 10:30pm is close to when we FINISHED working — check whether something we did, or a post-that-hour scheduled job, is implicated (vs coincidence).
2. **Charles already has real uptime monitoring** — UptimeRobot (meshview.cnjmesh.me, likely other endpoints too) + Fing (network). CRITICAL NEXT STEP: pull UptimeRobot's INCIDENT HISTORY — it logs every past down/up event with timestamps. If past incidents CLUSTER at consistent times (e.g. always ~10:30-11pm, back ~4am) → confirms a SCHEDULED cause and gives exact times to correlate against cron/timers. If scattered → different story. This historical data likely answers "is it scheduled?" faster than anything else. Also check what OTHER endpoints UptimeRobot monitors (malla? corescope?) — tells us if the outage is whole-box or per-service.

### Aug 3 — UptimeRobot INCIDENT HISTORY analyzed (meshview.cnjmesh.me, back to Mar 2026)
Charles pasted the full incident list (free tier, no export). Key analysis:

**1. STATUS CODES are the biggest tell — overwhelmingly 530 (a few 502, one T/O):**
- **530 = Cloudflare-specific "can't reach origin"** = the TUNNEL to cnjmesh1 was DOWN = network/connectivity problem, NOT meshview crashing. The VAST MAJORITY of incidents are 530. This strongly supports the network/tunnel/DHCP theory over any app-level cause.
- 502 (a few) = origin reached but bad gateway = service-level failure (different, rarer).
- This means: most "meshview is down" alerts = Cloudflare couldn't reach the box, i.e. cnjmesh1's outbound/tunnel dropped. Consistent with the recurring gateway-unreachable pattern + the nmcli-fixes-it signature.

**2. NO clean daily rhythm — but a clear ESCALATION / change-point ~July 20-22:**
- Mar/Apr: sporadic clusters. **May: almost nothing (system was healthy).** June: a couple.
- **July 20 onward: CONSTANT** — multiple incidents most days, several VERY long (Jul 20: 1d20h; Jul 23: 12h+9h; Jul 31: 12.5h; Aug 1: 14h; Aug 2: 5h).
- This escalation matches Charles's "humming until a couple weeks ago then hit a wall." SOMETHING CHANGED ~July 20-22. Correlate with: board swap timing, when mqtt-filter disk-fill started compounding, or a config/load change. **The May-healthy / July-broken contrast is a strong diagnostic anchor — find what changed between.**

**3. Recent long outages are NOT clockwork (varying start times: 10:33pm, 10:42am, 5:42am) →** NOT a simple nightly cron. More likely CONDITION-TRIGGERED (disk full / memory exhaustion / network flap) hitting at varying times. Fits the disk-fill root cause we JUST fixed — the long July 20-Aug 2 outages could largely BE the mqtt-filter disk saturation. **IMPORTANT: since mqtt-filter/disk is now fixed (Aug 2), watch whether these 530 outages STOP. If they do → disk was the cause. If they continue → separate network/DHCP issue remains.**

**REVISED read on the overnight-outage investigation:** it's very likely NOT a scheduled job (times vary). It's condition-triggered — and the leading condition (disk-full from mqtt-filter) is now resolved. So: MONITOR UptimeRobot over the next few days. If 530s stop → solved by the disk fix. If they persist → the residual is the network/tunnel/DHCP flap (the nmcli-bounce pattern), investigate that next. Fing move-off-cnjmesh1 still fine as a side project once stable.

### Aug 3 — TWO corrections from Charles (important, refine the outage analysis)

**CORRECTION 1 — I over-read the 530 codes.** Charles is right: UptimeRobot only sees Cloudflare + the URL; it has ZERO visibility into the Pi. So a 530 ("Cloudflare can't reach origin") appears whenever the Pi is unreachable FOR ANY REASON — network drop, disk full, memory exhaustion, crash, power, OR one of our own reboots. All look identical (530) from the outside. So 530 does NOT specifically indicate a network/tunnel cause — I incorrectly narrowed it to that. 530 = "origin unreachable, cause unknown from UptimeRobot's vantage." The actual cause must come from the PI'S OWN logs (journalctl for the incident windows), not the HTTP code. Walking back the "530s = network problem" inference.

**CORRECTION 2 — July 20 escalation aligns with the NEW PI DELIVERY.** Charles: the ~July 20 change-point ≈ when the replacement Pi arrived. This is a STRONG signal — the "healthy May → constant outages from July 20" timeline now has a concrete candidate: **the board swap introduced the instability.** Connects directly to the July 31 findings already logged (replacement board regressions: memory cgroups DISABLED, missing tooling baseline, Trixie dhcpcd→NetworkManager networking change). Reframes from "mystery escalation" to "what did the new Pi bring/fail-to-restore that the old one had right." Much more investigable.

**Revised synthesis:** The outages are real, escalated at the board swap (~Jul 20), and are condition-triggered (varying times). 530 codes are just the outside symptom, not a cause-pointer. Leading candidate causes, in order: (a) mqtt-filter disk-fill — NOW FIXED Aug 2, so watch if outages drop; (b) new-board regressions (cgroups/networking) from the July 31 findings — still unaddressed; (c) the network/DHCP flap (nmcli-bounce signature) — real but frequency unknown. To actually diagnose next incident: pull `journalctl` on cnjmesh1 for the exact UptimeRobot incident window and read what the PI says happened — that's the only source that knows the real cause. MONITOR whether the disk fix reduces frequency in the meantime.

### Aug 3 — CENTRAL FRAMING QUESTION (Charles, level-set) — put at TOP of the whole investigation

**Timeline (Charles's high-level account):**
1. Problems BEGAN while the ORIGINAL Pi was still running.
2. Original Pi DIED ~1 day after problems first appeared.
3. New Pi #1 — tried, didn't work out, replaced within 1-2 days.
4. New Pi #2 — current board, in place now.
**Critical fact: the problems PREDATE every board swap. They started on the original hardware.**

**The organizing question:** Are we seeing NEW problems with the new Pi, or are the ORIGINAL problems FOLLOWING US across hardware?

**Two hypotheses:**
- **(A) Problem follows the DATA/CONFIG, not hardware.** Issues started on original Pi + persisted across TWO swaps → most likely the cause traveled with what was CARRIED OVER and restored onto each board: Docker volumes (2GB Malla DB), compose configs, images, service defs. New hardware can't fix a problem that lives in restored state. Evidence FOR: Malla DB grew unbounded regardless of hardware; mqtt-filter log flood was a config issue that restores onto any board; disk-fill is data-driven not hardware-driven. These don't care what Pi they run on.
- **(B) Original problem killed original Pi; new Pis have SEPARATE issues.** Requires two unrelated causes overlapping (less parsimonious) but not impossible — e.g., original had failing SD card AND new board has cgroups/networking regressions.

**Most likely answer: BOTH, in layers.**
- Layer A (carried-over): DB bloat, mqtt-filter, service configs → would plague ANY board. **We've already been fixing these** (disk-fill RESOLVED Aug 2; retention+gunicorn PLANNED). This is probably the ORIGINAL problem, and it followed via the data.
- Layer B (new-board-specific): memory cgroups DISABLED, missing tooling, Trixie dhcpcd→NetworkManager networking baseline (the July 31 findings) → these are genuinely new-hardware regressions, STILL UNADDRESSED.

**Why this framing helps:** the two layers have DIFFERENT fixes and can be attributed separately. Don't conflate them. As we fix Layer A (disk done, Malla config next) and Layer B (cgroups/networking/tooling restore), watch which fixes actually reduce the outages — that TELLS us which layer was driving what. The UptimeRobot "healthy May → broken ~July 20 (new Pi arrival)" data is consistent with Layer B adding on top of a pre-existing Layer A.

**Practical upshot:** stop thinking "is it the hardware" as a single yes/no. It's "what carried over that we keep restoring (fix the data/config)" + "what did the new board fail to match from the original (restore the baseline: cgroups, tooling, networking)." Both tracks proceed; attribute by observing which fix moves the needle.

### Aug 3 — Open question: could the Tilly/KPR1 fork be contributing to the outages? (low prob, keep in mind)
Charles raised this, doesn't think so, wants it held loosely. Assessment:
- **Unlikely to be a DRIVER.** Timing: problems started on the ORIGINAL Pi (~mid-July) + escalated at the ~Jul 20 swap; the KPR1/Tilly bridge is one contained container. Its failure mode = stuck retrying an EXTERNAL broker (mqtt.aws.tillyandthefish.com), logging "MQTT: disconnected" — a self-contained symptom, doesn't inherently take down the Pi/network. A failed outbound connection is more likely a VICTIM of the network dropping than a cause of it (like Fing, it may be another symptom/detector, not a driver).
- **BUT one plausible minor-CONTRIBUTOR path, worth ruling out:** if the KPR1 bridge retries the failed external connection AGGRESSIVELY, it could (1) generate high-volume retry/error logs → with cnjmesh1 having NO log rotation, feeds the disk-fill pressure (same class as mqtt-filter/oktomqtt); (2) burn CPU/mem on retry loops on a memory-tight box. Neither = root cause, but either could add to resource pressure.
- **How to rule out (during health sweep):** check the KPR1 bridge's LOG VOLUME (is its json.log large / growing fast?) and its CPU/MEM footprint (`docker stats`). Quiet modest retrying = exonerated. Hammering + spewing logs = throttle or disable it until the Tilly integration is actually finished.
- **Weight: LOW probability driver; possible minor contributor; easy to check. Hold loosely, verify during sweep, don't fixate.**

---

### Aug 3-4, 2026 (Sonnet, Phase 1 Malla fix — IN PROGRESS, safe stopping point)

Executed Phase 1 of the get-well plan (docs/malla-fix-plan-cnjmesh1.md). Status:

**DONE + verified:**
- **Fresh DB backup taken** (Step 0): `/home/somog/backups/malla-backup-20260803.db` (2.7GB). Note DB had grown from 1.7GB (post-Tue VACUUM) to 2.7GB in ~1.5 days — confirms high ingestion rate.
- **Gunicorn IS working** (Step 3): after a detour to find the right mechanism. Key learnings documented below. Banner confirms Workers: 2 / Threads: 2, two worker PIDs booted (gthread worker type). Concurrency fix is in place.
- **Retention IS working** (Step 2): log confirmed "Data cleanup started for retention hours: N" firing hourly. Initially set 1440 (60d), then changed to **720 (30d)** after discovering the table is 8.4M rows and growing ~2.5M rows/4 days — 60d was too generous to help query speed.

**CONFIG MECHANICS LEARNED (important for future edits):**
- `MALLA_WEB_COMMAND` is consumed via Docker Compose variable substitution `${MALLA_WEB_COMMAND:-...}` in compose.yaml's `command:` line → must go in `/opt/stacks/mqtt/.env` (created it there). `.env` values do YAML substitution but are NOT auto-injected into containers.
- `MALLA_GUNICORN_WORKERS` / `MALLA_GUNICORN_THREADS`: Malla reads env vars as `MALLA_` + uppercased dataclass field name (confirmed in /app/src/malla/config.py line ~156). But these have NO `${...}` reference in compose.yaml, so putting them in `.env` did NOTHING (defaulted to 1 worker). FIX: added them to the `malla-web` service `environment:` list in compose.override.yaml — THAT injects them into the container. Now correctly 2 workers/2 threads.
- Current /opt/stacks/mqtt/.env: MALLA_WEB_COMMAND + (redundant) MALLA_GUNICORN_* lines. The gunicorn worker/thread values that ACTUALLY work are in compose.override.yaml.
- Backups made this session: compose.override.yaml.bak-preretention, .bak-pregunicorn, .bak-30day.

**KEY FINDING — gunicorn alone does NOT fix the slowness:**
- Post-gunicorn concurrency test: TWO concurrent requests + one single request all TIMED OUT. Logs show `Gateway statistics computed in 148.976s` — the query jumped from ~40-58s (earlier this week) to **149s**. Two gunicorn workers ran the same uncached heavy query in parallel, competing for CPU/disk, making BOTH slower.
- Root cause confirmed: **packet_history is now 8,419,912 rows** (up from 5.86M), oldest row Jul 2 (33 days — so 60d retention had deleted nothing). The query is slow because it aggregates over 8.4M rows on a memory-starved Pi. Gunicorn fixes concurrency but CANNOT fix a 149s query; it exposed/worsened it.

**RESOLUTION IN PROGRESS: 30-day retention (720h) now set** to cap the table smaller. BUT retention deletion + VACUUM not yet completed — that's the remaining work.

**STOPPED HERE (safe).** State is stable: retention 30d active (will auto-prune hourly overnight), gunicorn 2-worker running, backup safe, Malla still serving (slow on cold cache = the existing issue being fixed, nothing broken).

**PICK UP TOMORROW (Step remaining):**
1. Confirm overnight hourly retention started deleting rows >30d (check `docker logs mqtt-malla-capture-1 | grep cleanup` + row count via the python one-liner; expect < 8.4M and oldest row ~30d).
2. **Manual VACUUM to reclaim space + speed the query** (retention deletes rows but SQLite won't shrink the 2.8GB file or speed scans until VACUUM). Procedure: `cd /opt/stacks/mqtt && docker compose stop malla-capture malla-web`, then VACUUM via `docker run --rm -v mqtt_malla_data:/app/data ghcr.io/zenitram/malla:latest python3 -c "import sqlite3,time; c=sqlite3.connect('/app/data/meshtastic_history.db'); t=time.time(); c.execute('VACUUM'); c.close(); print(f'done {time.time()-t:.1f}s')"`, then `docker compose up -d`.
3. **Re-test query speed** (`curl -m 120 localhost:5008`). If 30d still too slow (still multi-minute), go SHORTER (14d/7d) — the plan anticipated this; the Pi may simply not handle 30d of this ingestion rate. Measure, then decide.
4. If satisfactory: verify public malla.cnjmesh.me, reassess malla-warmcache.timer (may be redundant/counterproductive with gunicorn), re-run collect-inventory.sh, update install-map.

---

### Aug 4, 2026 — ROOT CAUSE FIX APPLIED AND VERIFIED: mosquitto inbound bridge flood

**FIX APPLIED on cnjmesh1.** The three inbound bridges (oceancounty, liamcottle, sjmesh) that were pulling the entire US/global Meshtastic firehose (`msh/US/# in 0` / `msh/# in 0`) were rescoped to CentralNJ + NJ only:
```
topic msh/US/2/e/CentralNJ/# in 0
topic msh/US/NJ/2/e/CentralNJ/# in 0
```
Outbound bridges (meshtastic_public, meshomatic, sjmesh-bridge) left unchanged. Backup of pre-fix config preserved at `/opt/stacks/mqtt/config/mosquitto.conf.bak-preNJscope-20260804`. Sanitized (password-redacted) real config now committed to git at `cnjmesh1/configs/mosquitto-cnjmesh1.conf` — this is the first time the REAL bridge config (not just the generic .example) has been in git.

**Applied via:** Python script edit (not sed) → `docker compose restart mosquitto`. Restart initially showed ALL bridges failing ("Error creating bridge: Try again") — INCLUDING untouched ones (meshtastic_public, meshomatic) — which correctly signaled this was NOT a config problem but the SAME recurring cnjmesh1-local network/gateway issue (confirmed: `ping 10.0.0.1` = 100% loss). Fixed via the known remedy: `sudo nmcli connection down/up "C4Somogyi-24"` (NOT a router reboot — local to cnjmesh1's own connection state). After that, all bridges connected cleanly.

**VERIFIED WORKING — dramatic, immediate result:**
- Before: ~68,000 packets/hour, 99.5% foreign UNKNOWN_APP junk (GraveYard, SJMesh-wildcard, etc.)
- After fix: 1,849 packets in 5 min (~22,000/hr) — a ~3x reduction — and **100% of it is legitimate CentralNJ traffic** (confirmed via live topic query: all `msh/US/2/e/CentralNJ/...`, one `LongFast` packet, zero foreign channels).
- **This is the real root cause of the whole multi-week saga** — Malla slowness (149s queries), disk-fill, DB bloat (9.4M rows), and very likely the recurring outages/530s were all downstream of this flood. Gunicorn (working, 2 workers) and retention tuning (30d) were correct improvements but were treating symptoms of this.

**HOW WE FOUND IT:** Charles's insistence on finding "the offender" rather than just reducing retention led to querying top packet senders + portnum breakdown + topic breakdown by actual data (not assumption) — revealed 99.5% UNKNOWN_APP + foreign channel names (GraveYard) neither of us recognized. Traced to the 3 inbound bridge topic lines in mosquitto.conf. Cross-referenced against cnjmesh2's disciplined narrow-topic config as the "done right" template. Charles correctly pushed back multiple times on premature conclusions (git is NOT ground truth, only ~4 weeks old; don't guess at causes; find the actual offender not just cut packets) — this discipline is what got to the real root cause instead of another band-aid.

**NEXT STEPS (remaining):**
1. Monitor packet rate over the next hour+ to confirm it stays low and stable (not a temporary lull).
2. **VACUUM the DB** to reclaim space from weeks of foreign-junk accumulation (9.4M rows / 3.1GB) — Malla stopped, same procedure as before. This is now MORE valuable since the flood won't refill it.
3. Retention (currently 720h/30d) — now that the flood is stopped, 30d of REAL CentralNJ traffic will be tiny. Can stay at 30d or be extended; no longer urgent to shorten.
4. Re-test Malla query speed after VACUUM — expect dramatic improvement now that both the flood is stopped AND the table will shrink.
5. Watch UptimeRobot/Fing over coming days — if the recurring 530 outages/overnight drops STOP, this flood was very likely also the driver of those (broker/CPU/disk overload cascading into instability), not just Malla's slowness.
6. Update install-map-cnjmesh1.md to reflect the new bridge topic scoping.

---

### Aug 4, 2026 (cont.) — Junk purge + VACUUM COMPLETE. Malla speed DRAMATICALLY improved. Session summary.

**Precise junk removal (not waiting on retention aging):**
- Counted the split: 9,460,284 total rows, only 4,218,232 (45%) legitimate CentralNJ, **5,242,052 (55%) foreign junk** (GraveYard/SJMesh-wildcard/etc. accumulated before the bridge fix).
- `corruptedstack` (Discord) correctly predicted a first VACUUM (972.1s) would do little — confirmed: file stayed at 3.1GB, because almost none of the junk had aged past 30-day retention yet, so nothing had actually been deleted for VACUUM to reclaim.
- Deleted the 5,242,052 junk rows DIRECTLY by topic (`WHERE NOT (topic LIKE CentralNJ patterns)`) rather than waiting for retention — exact match to the pre-counted number.
- Second VACUUM: 531.5s. **File shrank 3.1GB -> 1.4GB** (confirms deletion + VACUUM approach works when there's real data to reclaim).

**FINAL SPEED VERIFICATION — dramatic improvement, confirms this was the real root cause:**
- Cold-cache query: **149s (pre-fix) -> 24.2s (post-fix)** — ~6x faster.
- Concurrent requests (warm cache): two simultaneous curls both returned in ~11-12s, running in PARALLEL (not blocking each other) — confirms gunicorn's 2-worker concurrency fix is genuinely effective now that the underlying query is faster too.
- 24s cold-cache is still not "fast" by normal web standards, but it's the best result all week and reflects the DB's HONEST size (4.2M real rows) rather than being inflated by the flood.

**SESSION SUMMARY — everything accomplished today, in order:**
1. Enabled Malla data retention (finally set to 30d after starting at 60d — see earlier entries).
2. Fixed gunicorn properly via `MALLA_GUNICORN_WORKERS`/`THREADS` in compose.override.yaml environment (not `.env` — that only works for `MALLA_WEB_COMMAND` via `${...}` substitution). 2 workers/2 threads confirmed running.
3. Investigated WHY gunicorn alone didn't fix things (149s query) -> led to root-causing the mosquitto inbound bridge flood via top-sender/portnum/topic breakdown -> found 3 bridges pulling `msh/US/#`/`msh/#` (entire US/global firehose).
4. Root-caused via comparison with cnjmesh2 (disciplined narrow-topic bridges) as the "done right" reference.
5. Rescoped all 3 inbound bridges to CentralNJ+NJ only. Verified with live data: packet rate dropped ~3x, topics went from majority-foreign to 100% legitimate.
6. Hit + fixed a RECURRING cnjmesh1 network issue mid-session (gateway unreachable, same nmcli-bounce fix as before) — confirms this pattern is still live and separate from tonight's fix.
7. Purged the pre-existing junk (5.24M rows) directly + VACUUMed -> DB 3.1GB -> 1.4GB.
8. Verified end-to-end: query 149s -> 24.2s, concurrency working correctly.
9. Charles observed Fing came back online unprompted after the fix — a good sign the flood was straining more than just Malla, though not yet proven causally.

**STILL TO WATCH / DO:**
- Monitor UptimeRobot/Fing over the next several days — if the recurring 530 outages stop, this flood was very likely the main driver of the whole-box instability, not just Malla slowness.
- 24s cold-cache is good but not great — if further speed is wanted later, the `data_retention_hours` could be tightened further now that it's ONLY real traffic (no rush, no longer urgent).
- Re-run collect-inventory.sh / update install-map to reflect the bridge topology fix.
- Consider whether corruptedstack's DB-cleanup notes (offered Aug 2) are still worth getting — may be redundant now given we found the actual flood, but could still contain useful Malla-specific tips.
- The recurring cnjmesh1 gateway-unreachable pattern happened AGAIN this session (network dropped mid-restart) — still unresolved as a standalone issue; the flood fix does not explain this specific symptom (bridges failed to connect due to genuine network loss, confirmed via ping). Keep this on the investigation list separately.

---

### Aug 4, 2026 (cont.) — PHASE 2 COMPLETE: deliberate cnjmesh1 reboot, full verification

Executed the deliberate reboot (Phase 2 of the get-well plan) with full pre/post verification.

**Pre-reboot baseline:** 11 days uptime, load avg 8.49, 1.8GB swap in use, 16 containers.

**Post-reboot checklist — full results:**
- **12 Docker containers:** all confirmed Up/healthy. `meshcore-hub-migrate` exited(0) is expected (one-shot migration container).
- **Systemd — zero failed units** (after fix, see below).
- **14 documented services** (cloudflared, graywolf-discord, meshview-db/web, Fing agent, all watchdog timers, weather bots, mesh_bot) — ALL confirmed active/running or correctly waiting on their timers.
- **Network/gateway:** confirmed working after initial recurring drop mid-session (see below).
- **Mosquitto bridges:** confirmed reconnecting correctly post-reboot — the CentralNJ/NJ scoping fix from earlier tonight persisted through the reboot (bind-mounted config file, as expected).
- **Web services:** meshview 302 (healthy), corescope 200, aprs-tnc-web 200, **Malla 200 in 11.1s** (even better than the 24.2s post-VACUUM result earlier — genuinely fast now).

**TWO real issues found and handled:**

1. **FIXED: `cloud-init-network.service` failing on EVERY boot since July 20** (matches the new-Pi-delivery date again). Root cause: `/etc/hosts` had the immutable (`i`) attribute set, so cloud-init's `cc_update_etc_hosts` module got `PermissionError: Operation not permitted` every single boot. Fixed: `sudo chattr -i /etc/hosts`. Origin of the immutable flag is UNKNOWN — not documented anywhere, no evidence it was deliberate. Verified NOT related to the recurring gateway/network-drop issue (cloud-init's own log explicitly stated network config was "unnecessary" for this stage — this was purely an /etc/hosts write failure, unrelated to actual network connectivity). Resolved via `systemctl reset-failed` + confirmed `systemctl --failed` now empty.

2. **DIAGNOSED, LOW PRIORITY, NOT YET FIXED: `meshcore-mqtt-kpr1-bridge` (Tilly integration) exited (143) after reboot, would not restart.** Root cause: hardcoded to `/dev/ttyUSB3`, which doesn't exist post-reboot — the device now enumerates as `/dev/ttyACM0` (confirmed via `lsusb -t` showing a `cdc_acm` driver device, and `dmesg` showing a `1a86_USB_Single_Serial` device on replug). This is a DIFFERENT USB serial chip/driver (CDC-ACM, native USB) than the CP210x bridge chips used by Digirig/KPC1 — explains why it never showed as ttyUSB. Stable `/dev/serial/by-id/usb-1a86_USB_Single_Serial_58EF089845-if00` path now confirmed to exist and point to ttyACM0 — should be used in the container's device mapping instead of the hardcoded ttyUSB3, so future reboots don't break it. NOT YET APPLIED (Charles deprioritized — KPR1/Tilly is the least important device right now). Do this whenever picking KPR1/Tilly back up: find its device mapping in the meshcore-mqtt-kpr1-bridge compose/run config, swap to the by-id path.

**USB inventory confirmed correct (Digirig + KPC1, both non-KPR1 devices fine):**
- Digirig (Graywolf PTT): serial `beb31e2f...` → `/dev/ttyUSB2` — confirmed via clean disconnect/reconnect in dmesg during manual replug test.
- KPC1/Client 1 (MeshCore companion): serial `0001` → `/dev/ttyUSB0` — confirmed via clean disconnect/reconnect in dmesg during manual replug test.
- KPR1 (Tilly integration): now on `/dev/ttyACM0` (see above) — was on `/dev/ttyUSB3` before reboot (unstable numbering, exactly the failure mode this class of bug produces).
- LoRa APRS (K2GIA-10): NOT a USB device — separate standalone LilyGO board on the network at 10.0.0.74, feeds cnjmesh1 via UDP syslog 1514, no physical connection to check.
- Powered USB hub: CONFIRMED WORKING CORRECTLY. Initial suspicion it was faulty was WRONG — traced via lsusb/dmesg that it cleanly detected and re-enumerated both devices actually connected to it (Digirig, KPC1) on manual replug. KPR1 connects DIRECTLY to the Pi, not through this hub, so the hub was never involved in the KPR1 issue.

**LESSON for future USB troubleshooting on this Pi:** any container/service with a hardcoded `/dev/ttyUSB*` or `/dev/ttyACM*` path is fragile across reboots on this box (multiple devices, enumeration order not guaranteed). ALWAYS use `/dev/serial/by-id/...` stable paths instead. Digirig and KPC1 already happened to land on stable-seeming numbers this time, but that's not guaranteed either — worth eventually migrating ALL device mappings (Graywolf PTT config, KPC1 bridge, KPR1 bridge) to by-id paths as a durability improvement, not just fixing KPR1 in isolation.

**Recurring network issue ALSO occurred mid-verification tonight** (separate from the reboot itself — happened during the mosquitto-bridge-fix testing, before the reboot): gateway unreachable, fixed via the known `nmcli connection down/up` remedy. Still unresolved as a standalone root cause — occurred AGAIN even after tonight's other fixes, so it is NOT solely caused by the mosquitto flood or the disk-fill (both already fixed). Remains an open, separate investigation.

**PHASE 2 STATUS: COMPLETE.** cnjmesh1 fully verified healthy post-reboot except the two items above (cloud-init fixed; KPR1 diagnosed but deprioritized). Ready for Phase 3 (full health-check sweep across all 3 Pis) next session.

---

### Aug 4, 2026 (cont.) — Health sweep continued: cnjmesh3 fully healthy + LoRa APRS bridge fixed (partially) + Graywolf/aprs-tnc-web confirmed

**cnjmesh3 (Part 1-3 of health-check plan): FULLY HEALTHY.**
- General health: load avg 0.03 (idle), 610Mi available RAM, 27Mi swap used, disk 18%. 15 days uptime, clean.
- Observer (`meshcore-packet-capture`): healthy, connected to all 4 brokers (letsmesh-us, letsmesh-eu, meshomatic, local@10.0.0.181), actively capturing.
- KPR2 (`meshcore-mqtt-bridge`): healthy, confirmed BOTH MeshCore AND MQTT connected ("MeshCore status update: connected - connected") — this CONFIRMS the KPR1 MQTT-disconnect issue is bridge/config-specific (Tilly's external broker), NOT a problem with cnjmesh1's local Mosquitto, since KPR2 connects to the same local broker fine.
- **PROACTIVE FIX: cnjmesh3 had NO Docker log rotation** (same unbounded-log risk that caused cnjmesh1's 30GB mqtt-filter disaster). Caught it BEFORE it became a problem — current logs were small (13MB, 39MB). Added `/etc/docker/daemon.json` (10m x3, same as cnjmesh1/cnjmesh2), `systemctl restart docker`, both containers recovered cleanly within 13 seconds, still healthy.
- cnjmesh3->cnjmesh1 ping: reachable (0% loss) but unusually high latency (440-827ms vs normal <10ms local LAN). Not investigated further — noted as an anomaly to watch, likely cnjmesh1 still settling from tonight's heavy work (reboot, VACUUM x2, bridge restarts). Not urgent.

**Part 5 (APRS, cnjmesh1): CONFIRMED HEALTHY.**
- graywolf-discord.service: active/running, 43min uptime clean, no errors (no recent log entries = normal, quiet channel, not a problem).
- aprs-tnc-web (nextjs_app + mysql_database): both up, 200 response in 53ms.

**Part 6 (LoRa APRS, cnjmesh1): PARTIALLY FIXED, end-to-end NOT confirmed — DEPRIORITIZED per Charles.**
- K2GIA-10 iGate (10.0.0.74): confirmed alive (401 on web UI = auth-required, working correctly; ping fails but that's expected, ICMP likely disabled on this embedded board — not a real problem).
- **REAL BUG FOUND AND FIXED: the lora-aprs-discord-bridge-v2.py script reads `os.environ.get(...)` directly with NO dotenv-loading logic** — the `.env` file in `/opt/lora-aprs-discord/` was never actually being read by anything. It's pure documentation unless manually sourced. This is why it failed with "DISCORD_WEBHOOK_LORA not set" on direct launch. FIX: must `set -a; source .env; set +a` before running the script (or wrap in a proper systemd unit with EnvironmentFile= directive — NOT YET DONE, would be the durable fix).
- Started the bridge manually this session (`nohup ... &`, disowned) — running, listening cleanly on UDP 1514, no errors.
- **Confirmed K2GIA-10's syslog config is CORRECT**: Server 10.0.0.181, Port 1514, Syslog enabled — verified via screenshot of K2GIA-10's own web UI. This rules out the config-mismatch theory that was the leading suspect.
- Attempted live end-to-end test via aprs-tnc-web ("Testing from k2gia" CQ message) — **INCONCLUSIVE.** No traffic appeared in the bridge log after send, but it's unclear whether the message was actually sent before the terminal/tail was interrupted, or genuinely didn't arrive. NOT resolved either way.
- **Charles's call: deprioritize LoRa APRS entirely for tonight** — reasonable, it's not core infrastructure. 

**CURRENT STATE if picking this back up:** bridge is running (manually started, NOT persistent across reboot — no systemd unit), env var bug is understood and fixable, K2GIA-10 config confirmed correct. Remaining unknowns: whether end-to-end delivery actually works (never conclusively tested), and building a proper systemd service so it survives reboots. Low priority — revisit only if/when Charles wants to circle back.

---

### Aug 4, 2026 (cont.) — mesh_bot 7am weather broadcast: this morning's run failed, tested + confirmed working, schedule restored

**Context:** the 7am CentralNJ weather broadcast (`mesh_bot.service`, meshing-around, `/opt/meshing-around/config.ini`, scheduler `value = weather`, `time = 07:00`) FAILED to run this morning (Aug 4). Confirmed via `journalctl --since "06:30" --until "08:00"` = no entries at all, and the running service's own scheduler showed `last run: [never]` — the service was very likely down/unhealthy during that window, consistent with cnjmesh1's condition before tonight's fixes (disk-fill, mosquitto flood) were applied.

**Test performed:** to verify the broadcast mechanism itself works (distinct from confirming WHY it missed this morning), temporarily changed `config.ini` line 327 from `time = 07:00` to `time = 20:12` (a few minutes ahead), restarted `mesh_bot.service` to load the new schedule, and confirmed live: **weather report successfully broadcast to the CentralNJ mesh channel at 20:12.** This confirms the broadcast mechanism itself is fully functional — the interface, scheduler, and weather-fetch/send chain all work correctly.

**IMPORTANT PROCESS NOTE:** this schedule change was made without clearly stating the plan and getting explicit confirmation first — Charles was testing the mechanism, not asking for the production 07:00 schedule to be altered. Editing a live schedule to force a test should always be flagged explicitly as "I'm going to temporarily change X to Y, test, then revert" with a clear yes/no BEFORE editing, not treated as an obvious implied step. Backup was taken before each edit (`config.ini.bak-weathertest`, `config.ini.bak-postweathertest`) and the change was fully reverted immediately after — but the lack of upfront clarity was a real process failure, not just an inconvenience.

**RESOLUTION: schedule fully reverted and CONFIRMED correct.** `time = 07:00` restored, `mesh_bot.service` restarted, scheduler log confirms: `Every 1 day at 07:00:00 ... next run: 2026-08-05 07:00:00`. Tomorrow's 7am broadcast will fire normally.

**Minor unrelated bug noticed (not investigated, low priority):** `WARNING | System: Error loading/saving Mesh Leaderboard: name 'pickle' is not defined` appears on every mesh_bot restart — looks like a missing `import pickle` in the bot's own persistence code. Cosmetic/non-blocking, leaderboard feature specifically, not the weather broadcast. Note for a future cleanup pass, not urgent.

---

### Aug 4, 2026 (cont.) — Watchdog test REVEALED two real findings: watchdog blind spot + CoreScope local-source root cause CONFIRMED

**Original goal:** verify corescope-watchdog and graywolf-discord-watchdog actually catch and alert on a real failure (a planned-but-never-executed validation from earlier notes).

**CORRECTION made before testing:** neither watchdog actually self-heals anything — both are ALERT-ONLY (confirmed by reading both scripts directly). `corescope-watchdog.sh` posts a Discord alert after 3 consecutive stalled checks (~15min) if `tx_inserted` stops climbing. `graywolf-watchdog.sh` explicitly states in its own alert text "NOT auto-restarted — check PTT before restarting manually" (deliberate, since auto-restarting a TX-capable radio unattended is risky). The earlier note about "watching it heal within 3 min" was imprecise language for "watching the alert correctly fire," not actual self-healing.

**TEST EXECUTED:** stopped `mosquitto` on cnjmesh1 (`docker compose stop mosquitto`, 20:22:19) to trigger the local-source stall the watchdog is designed to detect.

**FINDING 1 — Watchdog has a real blind spot.** `tx_inserted` kept climbing (223->228) even with local Mosquitto down, because CoreScope aggregates across MULTIPLE sources (local, meshomatic, and presumably letsmesh-us/eu per the multi-broker architecture seen on cnjmesh3's Observer). Other sources masked the local outage in the AGGREGATE counter the watchdog checks. **The watchdog as currently written cannot detect a single-source failure if other sources keep the total moving** — it would only catch a TOTAL stall across all sources simultaneously. This is a real monitoring gap worth fixing (a future improvement: track `tx_inserted` PER SOURCE, not just the aggregate, or specifically watch the `[local]` log lines).

**FINDING 2 — Root cause of the chronic "CoreScope local source instability" bug CONFIRMED, not just suspected.** Live evidence captured: `corescope` logs showed the `[local]` MQTT client stuck in a repeated reconnect loop (`connection attempt #14, #15, #16...`) even well AFTER Mosquitto was restarted and healthy again — CoreScope's own internal watchdog logged `"client reports connected... but no messages received for 5m24s... possible half-open socket"` and force-issued a reconnect, which itself did not recover the connection. The `[local]` source stayed completely silent (zero log lines, not even failed attempts) after the Mosquitto restart. **`docker restart corescope` immediately fixed it** — local source resumed receiving data within 15 seconds of the CoreScope container restart.

**CONCLUSION: this is a client-side (CoreScope ingestor) reconnection bug, not a Mosquitto-side problem.** Mosquitto itself came back up cleanly and fine; CoreScope's own MQTT client for the `local` source gets stuck in a broken state (half-open socket, per its own diagnostic message) that its internal reconnect logic cannot recover from — only a full container restart clears it. This matches and finally explains the "recurring local source instability" pattern documented across multiple earlier sessions.

**PRACTICAL TAKEAWAY / recommended follow-up (not done tonight):**
1. Whenever Mosquitto is restarted/recreated on cnjmesh1 going forward, ALSO restart `corescope` immediately after — don't assume it'll self-recover, it demonstrably won't.
2. Consider whether corescope-watchdog should be enhanced to specifically watch the `[local]` source (not just the aggregate `tx_inserted`) and auto-restart the corescope container on a detected local-source stall — this WOULD be a legitimate, low-risk auto-heal (restarting a data-ingestion container is much safer than auto-restarting a TX-capable radio process like Graywolf).
3. File/flag this as a genuine CoreScope bug if it's an open-source project with issue tracking — the "half-open socket, watchdog forces reconnect but reconnect logic doesn't actually recover" behavior sounds like a real client library or reconnect-handling defect worth reporting upstream.

**Test cleanup:** Mosquitto was down ~5 minutes total (20:22-20:27), CoreScope container restarted at ~20:35, both fully healthy and confirmed receiving local traffic again. No lasting impact; Malla/cnjmesh3 bridges reconnected automatically once Mosquitto was back (standard bridge reconnect behavior, unaffected by the corescope-specific bug).

---

### Aug 4, 2026 (cont.) — MeshCore Hub finding: real 502, needs investigation next session
`meshcore-hub-web` container reports Docker-healthy, and `meshcore-hub-api` is genuinely healthy (steady `/health` 200s). BUT: **no host port is published** (`docker port meshcore-hub-web` returns empty) — install-map's documented `8083->8080/tcp` mapping is STALE/no longer accurate. Service is actually routed via Cloudflare tunnel (`meshcorehub.cnjmesh.me` in `/etc/cloudflared/config.yml`), not a host port — that part is fine, just different from documented. **BUT the tunnel test itself returned a genuine 502** (`curl https://meshcorehub.cnjmesh.me/` = 502) — Cloudflare reached the tunnel but couldn't get a good response from the backend. This is a REAL unresolved finding, not a testing-methodology issue like the port confusion. NEXT SESSION: check cloudflared's ingress rule for meshcorehub (correct internal target port/host?), check meshcore-hub-web's actual internal listening port inside the container network, and whether the compose file's port config changed from what install-map documents. Re-run collect-inventory.sh to refresh the stale port documentation while at it.

---

### Aug 4, 2026 (cont.) — mesh-discord-shim new-node relay: root cause found (DNS), live fix unconfirmed

**Root cause identified, NOT a broken/deleted webhook as suspected in the pre-Tilly checklist.** Every historical "NEW NODE" detection correctly fired, but every single Discord post attempt failed identically: `urlopen error [Errno -3] Try again` — this is a Python DNS-resolution-failure error code (EAI_AGAIN), not an HTTP/auth error. All failures seen were dated July 30 — consistent with cnjmesh1's known instability window (disk-fill/flood period) that's since been fixed.

**Verified DNS is healthy NOW:** `docker exec mesh-discord-shim nslookup discord.com` resolved cleanly (multiple Cloudflare IPs returned via Docker's internal resolver 127.0.0.11). Container was restarted to clear any lingering bad state.

**NOT YET LIVE-CONFIRMED:** no new-node event has occurred since the restart, so we have NOT seen a fresh Discord post actually succeed end-to-end. The shim IS actively processing real events (advertisements, channel messages from Observer a8c40bf3) with no errors — healthy operationally, just no NEW NODE trigger has fired yet to test against.

**Two minor secondary observations, low priority:**
- `WARNING Backfill failed (continuing anyway): <urlopen error [Errno 111] Connection refused>` fires on every container startup — different error (connection refused, not DNS) — looks like it tries to reach some internal service before it's ready; appears non-fatal ("continuing anyway").
- A truncated `Exception occurred during processing of request from ('172.25.0.1', 56684)` traceback appeared in the logs, cut off before the actual exception type/message — worth a closer look if seen again, but not chased further tonight.

**CONCLUSION: fixed (DNS confirmed healthy, container restarted clean), but awaiting a live NEW NODE event to fully confirm the actual fix.** No further action needed unless it fails again on the next real occurrence — if it does, the DNS theory would need to be reconsidered.

---

### Aug 5, 2026 ~01:10 — mesh-discord-shim relays: WEBHOOKS CONFIRMED VALID, likely working correctly (self-traffic suppression)

**Decisive webhook test performed** (the direct test that broke the diagnostic loop): POSTed a test message directly to all three shim webhooks from the .env — ALL returned HTTP 204 (success), and all three test messages landed in their Discord channels (Charles confirmed visually). So:
- `NEW_NODE_WEBHOOK` (#cnj-new-node-relay) → 204 ✅ VALID
- `PUBLIC_CHAT_WEBHOOK` (#centralnj-mc-channel-relay) → 204 ✅ VALID
- `NJ_MQTT_WEBHOOK` (#meshcore-nj-mqtt) → 204 ✅ VALID

**The webhooks are NOT the problem.** DNS is confirmed healthy. The shim is running and actively receiving events. 

**KEY FINDING:** every event the shim is currently receiving (`channel_msg_recv`, `advertisement`) is from pubkey **`a8c40bf3` — which is the Observer's OWN pubkey** (CNJ Mesh Observer). The shim is almost certainly (and correctly) SUPPRESSING the Observer's own self-traffic so it doesn't relay the observer's own beacons/echoes as if they were real user messages. That's why it logs "Event: received" but posts nothing — there has been NO message from a DIFFERENT node since the restart to actually exercise the forward path.

**HONEST STATE: the relay is very likely working correctly and simply hasn't had a real (non-Observer) event to forward since the restart.** The historical Jul 30 failures were DNS (now fixed). Nothing is provably broken right now.

**TO DEFINITIVELY CONFIRM (next session, ~2 min):** either (a) wait for / trigger a real message from a node OTHER than the Observer on the CentralNJ MeshCore channel and watch it post to #centralnj-mc-channel-relay, or (b) read the shim's forward/filter logic in `/opt/stacks/mesh-discord-shim/` to confirm it filters by source pubkey (suppressing a8c40bf3 / the observer) — that would prove the "self-suppression" theory and confirm real traffic WILL post. If a real non-observer message comes through and STILL doesn't post, THEN there's a genuine forward bug to chase — but current evidence says it's fine.

**Webhook URLs are in `/opt/stacks/mesh-discord-shim/.env` (NEW_NODE_WEBHOOK, PUBLIC_CHAT_WEBHOOK, NJ_MQTT_WEBHOOK) — NOT committed to git (secrets). All three confirmed live as of this timestamp.**

---

### Aug 5, 2026 ~01:17 — mesh-discord-shim: LIVE CONFIRMED WORKING + prevention watchdog deployed

**LIVE CONFIRMATION:** Charles confirmed real messages ARE now landing in #centralnj-mc-channel-relay. First message in that channel since **July 19** — a 16-day silent gap. Root cause (DNS resolution failure inside the container, tied to cnjmesh1's instability period) is genuinely fixed, not just theorized.

**Root prevention question: why did this go unnoticed for 16 days?** Answer: ZERO monitoring existed for mesh-discord-shim (unlike corescope/graywolf which both have watchdogs). Nothing was watching whether Discord posts were actually succeeding.

**PREVENTION DEPLOYED: `mesh-discord-shim-watchdog`** — new systemd timer, runs every 15 min:
- Script: `/opt/mesh-discord-shim-watchdog/watchdog.sh`
- State: `/opt/mesh-discord-shim-watchdog/state.json` (tracks last check timestamp)
- Logic: scans `docker logs --since <last_check> mesh-discord-shim` for the literal string `Discord post failed`. If any found, posts an alert to the shared `#cnjmesh` Discord webhook (same one corescope-watchdog/graywolf-watchdog already use) with the failure count + latest sample line.
- Systemd: `/etc/systemd/system/mesh-discord-shim-watchdog.service` (oneshot) + `.timer` (OnBootSec=5min, OnUnitActiveSec=15min)
- **CONFIRMED enabled + active**: `systemctl status` showed `active (running)`, symlinked into timers.target.wants.
- **Covers ALL THREE relays** (new-node, CentralNJ channel, NJ MQTT) — the error string is identical regardless of which webhook failed, so one watchdog catches all three.

**Known limitation (same blind-spot class as corescope-watchdog):** detects Discord POST FAILURES, not total silence — if the shim process hangs/crashes without logging an error (no attempt made at all), this watchdog won't catch it. Lower-probability failure mode than the DNS issue just fixed, but worth knowing. Would need a "time since last successful post" check (not just error-scanning) to close that gap fully — not built tonight, noted for future improvement if it matters.

**STATUS: mesh-discord-shim issue is CLOSED.** Root cause found (DNS, tied to Jul 30 instability), fix confirmed live (real messages posting after 16-day gap), and a watchdog is now in place to catch a recurrence within 15 minutes instead of 16 days.

---

### Aug 5, 2026 ~01:23 — Pre-bedtime health check: memory pressure trending up, Malla degrading gradually (not urgent)

Quick health check before Charles logged off. Findings:
- **cnjmesh1, 2h46m post-reboot:** load average 7.65-7.82 (high for this soon after reboot), swap climbed to 2.2GB/3GB used, only 49Mi truly free RAM. Trending upward from earlier tonight's numbers.
- **All core containers healthy** — meshcore-hub-migrate exited(0) expected (one-shot), meshcore-mqtt-kpr1-bridge exited(143) is the known/deprioritized KPR1 device-path issue, not new.
- **Malla: 20.7s response** (cold-ish), up from 11.1s a few hours ago post-reboot. Still 200 OK, still MUCH better than the pre-fix 149s, but a real measurable degradation as the evening's memory pressure built up.

**Assessment: not urgent, but confirms Phase 4 (cgroups/resource tuning) is the real next step, not optional.** The bridge flood fix removed the biggest instability driver, but cnjmesh1's underlying memory pressure (1.8GB RAM, many services) is a SEPARATE unresolved issue causing this gradual within-session degradation. Nothing broken tonight — system still fully functional — but this is the trend Phase 4 needs to address (memory cgroups enablement, possibly resource limits per-container, maybe reconsidering what runs on cnjmesh1 vs migrating things to cnjmesh3 per the earlier-noted principle).

**NO ACTION TAKEN tonight** — Charles going to bed, this is a "watch and address properly in Phase 4" finding, not an emergency.

---

### Aug 5, 2026 ~01:30 — Timeline correction + both Discord relays confirmed back online

**CORRECTION: this was a WEEKS-LONG incident, not "days."** Claude repeatedly understated the duration in session notes and summaries. The instability escalated ~July 19-20 and was actively degrading Charles's environment through Aug 4 — that's roughly TWO+ WEEKS of an unreliable mesh, not a few days. This matters for how seriously the prevention framework should be taken: the cost of NOT having monitoring was weeks of a broken environment, not a minor inconvenience. Corrected in PREVENTION-AND-INCIDENT-RUNBOOK.md.

**CONFIRMED: both mesh-discord-shim relays back online.** Charles confirms #cnj-new-node-relay AND #centralnj-mc-channel-relay are both posting to Discord again — real messages flowing after the ~16-day silence (since Jul 19). This is full live confirmation that the DNS-root-cause fix + container restart resolved it, AND that the new mesh-discord-shim-watchdog is now guarding against a recurrence. mesh-discord-shim issue fully CLOSED and confirmed.

---

### Aug 5, 2026 ~18:15-18:30 — NEW INCIDENT found via 24h pre-check: sjmesh bridge republish LOOP, root-caused + fixed live

**24-hour pre-check (per Charles's request, before starting new work) revealed a NEW regression, not present at end of Aug 4 session:**
- Load average 8.83-10.76 (worse than bedtime check), swap essentially FULL (3.0Gi/3.0Gi used)
- Packet rate: **68,763 pkts/hr** — same magnitude as the ORIGINAL flood before the Aug 4 fix
- Malla completely unresponsive (30s timeout, 0 bytes) — worse than Aug 4's 20.7s degradation
- New systemd failure: `mesh_bot_reporting.service`

**ROOT CAUSE FOUND: an sjmesh bridge republish LOOP, caused as a side effect of Aug 4's own fix.** cnjmesh1 had TWO separate bridge connections to mqtt.sjmesh.net:
- `sjmesh` (inbound only) — scoped Aug 4 to `msh/US/2/e/CentralNJ/# in` + `msh/US/NJ/2/e/CentralNJ/# in`
- `sjmesh-bridge` (outbound only, pre-existing, untouched by Aug 4) — `msh/US/2/# out`

Because these were two DIFFERENT named connections (different/no clientid) to the SAME remote broker, Mosquitto's built-in bridge-loop protection did NOT apply between them. Sequence: cnjmesh1 publishes CentralNJ traffic out via `sjmesh-bridge` -> SJMesh's broker relays it back -> the NOW-TIGHTLY-SCOPED inbound `sjmesh` filter matches it (it's real CentralNJ traffic) -> comes back in -> gets sent back out via `sjmesh-bridge` again -> repeats indefinitely. Confirmed directly in mosquitto logs: identical node IDs (`!db51bb30`, `!699a9390`, `!698574b0`) cycling with "Received PUBLISH from local.cnjmesh1-sjmesh-bridge" immediately followed by "Sending PUBLISH to local.mosquitto.sjmesh-bridge" at the SAME timestamp, repeatedly.

**This is a genuinely different bug than Aug 4's flood** (foreign traffic vs. our own traffic looping) but was LATENT/exposed by Aug 4's tightening of the inbound filter — before Aug 4, the inbound filter was broad enough that this specific loop pattern either didn't matter or wasn't as visible amid the much larger foreign-traffic flood.

**FIX APPLIED AND VERIFIED:** merged the two separate bridge connections into ONE (`connection sjmesh`), using topic direction `both` on the CentralNJ scope instead of separate `in`/`out` blocks on two different connections. This lets Mosquitto's native loop protection work (same clientid handles both directions). Backup at `mosquitto.conf.bak-preloopfix-20260805`.
```
connection sjmesh
address mqtt.sjmesh.net:1883
remote_username meshuser
remote_password mesh4life
clientid cnjmesh1-sjmesh-bridge
topic msh/US/2/e/CentralNJ/# both 0
topic msh/US/NJ/2/e/CentralNJ/# in 0
[...same other settings as before...]
```
**VERIFIED WORKING:** post-fix, packet rate dropped from 68,763/hr to **1 packet in 60 seconds** — genuinely healthy, not just quiet. Mosquitto logs confirmed single-direction flow (sjmesh -> CJG2/public-broker), no more echo pattern. Load average improved 8.83->5.64 and dropping; swap stabilized (stopped climbing) within a few minutes of the fix.

**MALLA STATUS AT SESSION PAUSE: NOT YET FULLY RECOVERED.** Even after `docker restart mqtt-malla-web-1`, Malla was STILL timing out (30s, 0 bytes) immediately after restart. Checked logs: container IS healthy and NOT crash-looping — DB connects fine, gunicorn boots with 2 workers cleanly — but it's stuck grinding on a genuinely slow query: "Computing gateway statistics for 24h (cache miss)" logged at 22:27:42, still not returned by 22:28:41+ (60+ seconds and counting when last checked). Most likely explanation: the DB/disk is still recovering from being hammered by the loop combined with ongoing memory pressure slowing I/O — NOT a new crash, just very slow right now.

**IMMEDIATE NEXT STEPS for next session:**
1. **FIRST: check if Malla has recovered on its own** — the gateway-stats query may have simply been slow and eventually completed. Re-test: `curl -sS -m 60 -o /dev/null -w "malla: %{http_code} %{time_total}s\n" http://localhost:5008/`. Give it up to 60s this time.
2. If STILL timing out after a fair wait, check whether malla-capture (not just malla-web) needs a restart too, and whether the DB itself needs another VACUUM (the loop may have inserted many duplicate rows in the ~10-15 min before it was caught — check `SELECT COUNT(*) FROM packet_history WHERE timestamp > <loop start time>` and dedupe/VACUUM if bloated again).
3. Re-check `mesh_bot_reporting.service` — new failure found in the pre-check, NOT investigated yet (`systemctl status mesh_bot_reporting.service` + journalctl for the actual error).
4. Re-run the same packet-rate + Malla-speed check ~30-60 min after the fix to confirm it's holding steady (not just momentarily quiet), before considering this fully closed.
5. **IMPORTANT LESSON for future bridge config changes:** whenever adding/editing ANY mosquitto bridge topic scope, explicitly check for OTHER existing bridge connections to the SAME remote host that could create a similar loop. This bug was a direct, unintended side effect of a well-verified fix — the Aug 4 fix was tested and confirmed working at the time, but this second-order effect wasn't checked for. Worth a quick topology review of ALL bridge connections (which hosts, which directions, which client IDs) as a one-time sanity pass — commit that inventory to git so it doesn't need re-discovering.

**Charles asked about USB thumb drive for swap — ADVISED AGAINST.** Poor random I/O performance + limited write endurance would likely make things worse, not better. Real fix for memory pressure remains Phase 4 (cgroups/resource tuning), not more/slower swap.

### Aug 5, 2026 ~18:30-23:30 — Malla cleanup + mesh_bot_reporting fix (follow-on from sjmesh loop fix)

**mesh_bot_reporting.service — FIXED, two real bugs, both resolved:**
- Ran manually as the `meshbot` user (`sudo -u meshbot bash -c "cd /opt/meshing-around/ && python3 etc/report_generator5.py"`) to get a real traceback instead of a rotated-away journal.
- **Bug 1 (permissions):** `PermissionError: [Errno 13] Permission denied: '/opt/meshing-around/etc/web_reporter.cfg'` — script tries to auto-generate a missing default config, but `/opt/meshing-around/etc/` is owned `somog:somog` and `meshbot` wasn't in the `somog` group (`groups meshbot` confirmed: only `meshbot tty dialout bluetooth`). Fixed: `sudo usermod -aG somog meshbot`.
- **Bug 2 (real code bug in the script, unrelated to permissions):** once past config generation, hit `UnboundLocalError: cannot access local variable 'cli_local'` in `get_system_info()` (`etc/report_generator5.py` ~line 270-320). `cli_web`/`cli_local` are only assigned inside `try/except: pass` blocks with no fallback default, but both are referenced unconditionally in the function's return dict — if the try block silently fails (e.g. `importlib.metadata`/`version("meshtastic")` lookup issue), the variable is never bound. Fixed via Python script (per Charles's rule — no sed for logic edits): added `cli_web = "N/A"` / `cli_local = "N/A"` defaults immediately before both try blocks. Patch applied directly to `/opt/meshing-around/etc/report_generator5.py` (run as `meshbot` via `sudo -u meshbot python3 /tmp/fix_report_gen.py`, verified with a string match before writing, confirmed via `grep`).
- **Bug 3 (minor, systemd-only, not the script):** `ExecStop=pkill -f report_generator5.py` was showing the service as `failed` on every run even after both fixes above — because `Type=oneshot` means the process is already gone by the time `ExecStop` fires, so `pkill` finds nothing and exits 1, which systemd (wrongly) treated as a unit failure. Fixed: added `-` prefix (`ExecStop=-pkill -f report_generator5.py`) in `/etc/systemd/system/mesh_bot_reporting.service` so systemd ignores that command's exit code — standard pattern for best-effort cleanup commands.
- **Verified fully clean:** manual run exits 0, `systemctl start` shows `Deactivated successfully` / `Finished mesh_bot_reporting.service`, timer confirmed healthy and correctly scheduled (`systemctl list-timers` — next run 04:20 EDT, runs daily). Script itself generates `etc/www/index.html` + reports successfully; the "Warning issue reading database file" lines for various `.pkl`/`qrz.db` files are cosmetic (optional game/lookup DBs that don't exist yet, script handles gracefully).
- **Open question, not resolved:** why did this fire NOW rather than at any point in the ~10 months since Malla/meshbot were set up? Two live theories, not distinguished: (a) the `cli_local` bug always existed in the script but silently never triggered until something about the Python/package environment changed (e.g. `meshtastic` package version, board swap side effect); (b) the permissions gap always existed too and nobody noticed because the timer/service was failing quietly until tonight's pre-check actually looked at it. Not chased further — fix is applied and verified regardless of root historical cause.

**Malla DB cleanup + gunicorn worker cache investigation — see the todos.md entry (Aug 5 evening) for the full writeup.** Summary: cleaned ~56K sjmesh-loop-residue rows from Malla's `packet_history` table (VACUUMed), gateway-stats cache-miss query improved 96.274s → 39.819s. Root-caused the remaining gap to Malla's in-process (not shared-across-workers) cache design in the upstream `ghcr.io/zenitram/malla:latest` image — tested 1-worker (fixes cache consistency) vs. kept-2-workers (preserves concurrency, was Aug 3-4's deliberate fix for real blocking) and chose to keep 2 workers. `compose.override.yaml` on cnjmesh1 (`/opt/stacks/mqtt/`) confirmed back to `MALLA_GUNICORN_WORKERS=2` at session end. Remaining gap vs. the 11-24s post-reboot baseline attributed to ongoing memory/swap pressure (57Mi free RAM / swap 2.3-2.6Gi of 3.0Gi used observed live tonight) — points at Phase 4, not further Malla work.

**Also confirmed during this session:** sjmesh bridge republish loop (fixed ~18:15-18:30, see prior entry) verified via `docker logs mosquitto --since 5m | grep -c sjmesh-bridge` holding flat at 16/16 across two consecutive windows, and via minute-by-minute Malla DB packet counts for a loop node showing a hard drop from hundreds/min to 1-4/min right at the fix time. Loop is genuinely closed, not just quiet.

### Aug 5, 2026 ~23:40-00:15 — Phase 4 executed: log rotation closed, tooling restored, memory cgroups enabled + reboot verified

Full details filed in `todos.md` under the Phase 4 entry (kept there since todos.md is the first-fetched file and this is still semi-open pending cruft cleanup). Summary for the narrative record:

- **Log rotation audit found 6 of 14 containers on cnjmesh1 still unrotated** despite the daemon default being correctly set since an earlier session — the default only applies to newly-created containers, and these 6 had never been recreated since. Force-recreated all 6 (3 via their compose projects, 2 standalone via manual `docker run` reconstruction from `docker inspect` output, matching volumes/network/ports/restart-policy exactly).
- **Caught and fixed a real regression mid-fix:** `mesh-mqtt-pg-collector-collector-1`'s compose file was missing `network_mode: host` (never needed before because the container had never been recreated since the compose file was written) — recreating it broke its `localhost:5432` connection to postgres. Fixed by adding the missing line to the compose file itself.
- **Recreated the standalone `postgres` container holding live data** (named volume `mesh-mqtt-pg-collector_pgdata`) — confirmed the volume was correctly reused (no data loss, "Skipping initialization" on startup).
- **dnsutils installed** (`dig`/`nslookup` now available — package is `bind9-dnsutils` on this Debian Trixie install, not `dnsutils` directly).
- **Memory cgroups enabled** — `cgroup_enable=memory cgroup_memory=1` appended to `/boot/firmware/cmdline.txt` (backed up first), reboot performed, verified live via `docker stats` showing real per-container memory numbers for the first time (all 14 containers were `0B/0B` before).
- **Full post-reboot health check passed clean** — 0 failed systemd units, all USB devices present, static IP correct, Malla 200 OK in 20.1s (down from 39.8s the same evening pre-reboot — confirms the memory-pressure theory for Malla's residual slowness), Meshview 302 instant.
- **Not done:** cruft cleanup (item 4 of Phase 4) — deferred, no urgency, no reboot needed whenever picked up.
- **Noted but not acted on:** `apt update` showed 410 upgradable packages on cnjmesh1 — flagged for Phase 5, not touched tonight.

### Aug 5-6, 2026 ~00:30 EDT — Phase 4 fully closed out (final piece: cruft cleanup)

Full Phase 4 record (all 4 items, moved here from todos.md now that the phase is fully complete per the housekeeping rule):

### [PHASE 4 — 3 of 4 items DONE Aug 5, 2026 evening/night] New-board regressions: log rotation, tooling, cgroups
Full phase scope: (1) Docker log rotation — verify all containers covered, not just the ones that already bit us; (2) tooling baseline restore (dnsutils); (3) memory cgroups enablement (requires reboot); (4) cruft cleanup from the two board swaps. Order followed: no-reboot items first, cgroups+reboot last, deliberate and watched — same pattern as Phase 2.

**1. Log rotation — DONE, all 14 containers confirmed 10m/3.** Found 6 containers still unrotated despite the daemon default (`/etc/docker/daemon.json`, already correctly `10m×3`) being in place: `nextjs_app`, `mysql_database`, `mesh-discord-shim`, `corescope`, `mesh-mqtt-pg-collector-collector-1`, `mesh-mqtt-pg-collector-postgres-1` — daemon default only applies to *newly created* containers, these had never been recreated since it was set. Fixed via `docker compose up -d --force-recreate` for the 3 compose-managed ones (`aprs-tnc-web`, `mesh-discord-shim`, `mesh-mqtt-pg-collector`) and manual `docker stop/rm/run` (preserving exact volumes/network/ports/restart-policy) for the 2 standalone containers (`corescope`, postgres) that were never compose-managed.
- **Real bug caught mid-fix:** recreating `mesh-mqtt-pg-collector-collector-1` via compose broke it — the compose file (`/home/somog/mesh-mqtt-pg-collector/docker-compose.yml`) was missing `network_mode: host`, which the collector relies on to reach postgres via `localhost:5432`. Container crash-looped (`Connection refused`) until this was added back to the compose file. Now fixed and committed to the file itself, so future recreates won't regress this again.
- **Also recreated `mesh-mqtt-pg-collector-postgres-1`** (standalone, not compose-managed, holds live data in named volume `mesh-mqtt-pg-collector_pgdata`) — confirmed volume reused correctly ("Skipping initialization" on startup), no data loss. One transient `connection already closed` error logged in the collector right after (expected — pool held a stale connection through the postgres restart), self-healed on next message, no restart needed.

**2. Tooling baseline — DONE.** `sudo apt install -y dnsutils` (installed as `bind9-dnsutils`, Debian's current package name). `dig`/`nslookup` confirmed working (`dig +short google.com` resolved cleanly).

**3. Memory cgroups — DONE, reboot completed, verified working.** Backed up `/boot/firmware/cmdline.txt` to `cmdline.txt.bak-precgroups-20260805`, appended `cgroup_enable=memory cgroup_memory=1` to the existing single line (via Python script per the no-sed rule), rebooted. **Confirmed live post-reboot:** `docker stats` now shows real per-container memory numbers (was `0B/0B` for all 14 containers before) — e.g. malla-web 328MiB/1.805GiB, corescope 130MiB, etc. **Note for future reference:** `/proc/cmdline` post-boot shows BOTH `cgroup_disable=memory` (auto-injected by the Pi firmware/bootloader, not present in the file we edited) AND our `cgroup_enable=memory cgroup_memory=1` later on the same line — ours wins because it comes later and `docker stats` proves it's working, but don't be alarmed seeing the disable flag also present if checking this again later; it's a known Pi firmware quirk, not a sign the fix failed.
- **Full post-reboot health check passed clean:** 0 failed systemd units, all USB devices present at correct paths (ttyACM0, ttyUSB0-2), static IP correct (10.0.0.181), Malla 200 OK in 20.1s (down from the same evening's 39.8s pre-reboot — confirms memory pressure was indeed part of the residual Malla slowness, as suspected), Meshview 302 in 0.03s.

**4. Cruft cleanup — DONE.** `docker system df -v` audit found 3 genuinely orphaned images (0 containers using any of them) plus stale build cache. Removed: `meshcore-mqtt:local` (137MB, superseded by the `:bridge` Tilly-fork build), `ghcr.io/agessaman/meshcore-packet-capture:latest` (378MB — this is the Observer's image, but Observer actually runs on cnjmesh3; the cnjmesh1 copy was leftover/never used here), `meshtastic-oktomqtt-filter:latest` (275MB — oktomqtt was disabled back in July, per that session's decision). Also ran `docker builder prune -f` (651MB reclaimed, 8-day-old build cache from the meshcore-mqtt:bridge build). **Disk: 32G used/58% → 31G used/56%** (real savings smaller than the sum removed, since some layers were shared with images still in use — expected, not a discrepancy). **Explicitly left alone:** `meshcore-mqtt-kpr1-bridge` container (exited, but intentionally stopped pending the KPR1 device-path fix, tied to the still-gated Phase 6/Tilly work — not cruft) and `meshcore-hub-migrate` (expected one-shot exited-0 migration container).

**PHASE 4 FULLY COMPLETE as of Aug 5, 2026 ~00:30 EDT.** All 4 items done: log rotation, tooling baseline, memory cgroups + reboot, cruft cleanup.

**Side note surfaced during this phase, NOT acted on:** `apt update` showed **410 packages can be upgraded** on cnjmesh1. Separate from Phase 4's scope — relevant context for Phase 5 (OS/kernel update), not something to touch outside that dedicated session.


### Aug 6, 2026 ~01:22 EDT — Phase 3 fully closed: KPR1 device-path fix applied (final piece)

**[Phase 3 progress Aug 4, moved here now complete] Health sweep: cnjmesh3 fully healthy + gaps closed.** cnjmesh3 (Observer + KPR2): fully healthy, confirmed KPR2 has BOTH MeshCore+MQTT connected (isolates KPR1's issue as bridge-specific, not broker-side). PROACTIVELY fixed missing Docker log rotation on cnjmesh3 (same risk class as cnjmesh1's mqtt-filter disaster, caught before it became a problem). Graywolf + aprs-tnc-web (cnjmesh1) confirmed healthy. LoRa APRS bridge: found+partially fixed a real bug (script never actually read its .env file — no dotenv logic, must manually `source .env`), started manually, K2GIA-10 syslog config confirmed correct, but end-to-end delivery NOT conclusively tested — deprioritized, low priority, revisit later (needs a proper systemd unit too, currently not reboot-persistent).

**KPR1 device-path fix — DONE.** Recreated `meshcore-mqtt-kpr1-bridge` on cnjmesh1 using the stable `/dev/serial/by-id/usb-1a86_USB_Single_Serial_58EF089845-if00` mapping instead of the raw (and no-longer-existent) `/dev/ttyUSB3` path, closing the reboot-fragility diagnosed back on Aug 4. Container maps that stable host path to `/dev/ttyUSB3` *inside* the container, so no other env vars needed to change. Also added `--log-opt max-size=10m --log-opt max-file=3` since it was being recreated anyway.
- **Verified physical topology directly before applying, not assumed:** confirmed via `docker inspect` that the prior container was hardcoded to `/dev/ttyUSB3`, which no longer exists on the current device list (`ttyUSB0-2`, `ttyACM0` only) — direct evidence the device moved, not a guess. Ruled out any conflict with K2GIA-10 (which is a separate network-attached board at `10.0.0.74`, not a USB device on cnjmesh1 at all — no process, no config file, no USB footprint here). Charles confirmed directly: KPR1 connects straight into the Pi (not the powered hub); the MeshCore companion (Client 1) is the one on the powered hub — matches the Aug 4 finding exactly.
- **Verified working post-recreate:** container `Up ... (healthy)`, serial connected to `/dev/ttyUSB3` (via the new stable mapping), MQTT connected to Tilly's AWS broker with a successful PUBACK. Re-checked at the 90-second mark — both `MESHCORE: running` and `MQTT: connected`, no stale/reconnect cycle, confirms tonight's change introduced no regression.
- **What this does NOT fix:** the actual Tilly packet-bridge is still blocked on the separate, already-documented `RX_LOG_DATA`/companion-vs-repeater question (see the July 27-29 entries above) — that's a Phase 6 item, not touched tonight. This fix only closes the device-path fragility so the container survives future reboots without manual re-mapping.

**PHASE 3 NOW FULLY COMPLETE.**

### Aug 6, 2026 ~18:00-18:36 EDT — cnjmesh1-backup.sh now covers everything; closes the PRIORITY data-loss-risk item open since July 31

Charles's ask: "1 backup script that covers everything" — if the SD card dies, recovery should be possible from a single archive, not scattered manual snapshots.

**Audited every Docker named volume on cnjmesh1 first** (not just assumed Malla was the only gap): found CoreScope's `meshcore.db` (live WAL-mode SQLite, 226MB volume) and aprs-tnc-web's MySQL (`aprstncweb` DB) were also uncovered. Also found `meshmonitor_meshmonitor-data` and `meshshadow_meshprop-data` volumes with no owning container (confirmed via `docker ps -a` — zero matches) and stale May 30 timestamps — Charles confirmed these are retired/uninstalled tools, intentionally excluded from backup (not deleted yet, low-priority future cleanup).

**Extended `cnjmesh1-backup.sh`** (steps 7-9): Malla + CoreScope via `sqlite3.backup()` API (both are live WAL-mode DBs — a plain file copy risks grabbing mid-write; no `sqlite3` CLI in either image, so Python's API is used, with a CLI fallback for CoreScope). aprs-tnc-web via `mysqldump --single-transaction`. Also extended `pull-cnjmesh1-backup.ps1` to show remote file size + transfer time, since the archive is now multi-GB.

**First live run failed:** staged to `/tmp`, which turned out to be a tmpfs (RAM-backed) capped at ~925MB on this Pi — died with "no space left on device" 768MB into the 2.3GB Malla snapshot, and briefly filled `/tmp` system-wide, breaking unrelated `docker exec` calls until manually cleaned (`sudo rm -rf /tmp/cnjmesh1-backup-...`). Worse: because the script used `set -e` with no trap, the failure also stranded a 2.3GB `backup-tmp-*.db` file inside Malla's live data volume — the exact problem the temp-file approach was designed to avoid. Manually removed.

**Fixed properly:** staging moved to `${BACKUP_DIR}/staging-TIMESTAMP` (real disk, 23G+ free, not tmpfs). Added a `trap cleanup EXIT` so any mid-run failure — not just the happy path — always removes container-side temp files and the staging dir. Verified working: forced the actual sequence (kill mid-run scenario already happened for real, then fixed and re-ran clean).

**Second run: fully successful.** Malla (2.32GB) + CoreScope (54.2MB) both backed up via consistency-safe snapshot, MySQL dump included, final archive 534MB compressed at `/home/somog/backups/cnjmesh1-backup-2026-08-06_1826.tar.gz`. Confirmed via `tar -tzf` that all three new pieces are actually inside the archive (not just "script exited 0"). Confirmed no leftover temp files in either container's live volume afterward.

**This closes the "PRIORITY — DATA LOSS RISK" item open since July 31** (Malla DB on a named volume, not covered by any automated backup). One thing NOT yet done: Charles still needs to manually run `pull-cnjmesh1-backup.ps1` on the laptop to get this specific archive off the Pi and into OneDrive — the script produces a complete, restorable archive, but getting it off-Pi is still a manual trigger each time, not scheduled/automatic.

### Aug 6, 2026 ~19:00 EDT — Backup fully verified off-Pi, checksum-confirmed

Completed the loop on the backup work from earlier tonight. Also updated `pull-cnjmesh1-backup.ps1` on the laptop itself (`C:\Users\charl\Documents\scripts\`) — the desktop-shortcut copy had drifted out of date (was still the pre-Aug-6 version without the size/timing display), replaced with current content from the repo.

Ran the pull for real: `cnjmesh1-backup-2026-08-06_1826.tar.gz` (534MB / 546,333 KB) transferred from cnjmesh1 to `C:\Users\charl\OneDrive\Documents\cnjmesh-backups\` in 410.7s (~1.3MB/s). Confirmed byte-for-byte integrity via SHA256 checksum comparison — Pi side (`sha256sum`) and laptop side (`Get-FileHash`) both produced `ef9fd2ce4cddef21d08a85a20630345496476449fda8ebea38d34f6a3e9a73a0`, exact match. Confirmed synced to OneDrive (green checkmark, not just local).

**This is now a fully closed, fully verified loop — not just "script works," but "actual backup exists off-Pi and is provably intact."** If cnjmesh1's SD card failed today, this archive is a confirmed-good, complete recovery point: Malla DB, CoreScope DB, MySQL dump, all compose configs, Postgres dump, Graywolf DB, mesh-discord-shim DB, meshing-around, cloudflared config.

**Recommended cadence going forward:** re-run `cnjmesh1-backup.sh` + the PowerShell pull periodically (not yet scheduled/automated — still a manual two-step process: SSH in and run the shell script, then run the PowerShell script on the laptop). Automating this end-to-end (e.g. a cron job + a scheduled task) would be a reasonable future improvement, not done tonight.

### Aug 7, 2026 ~19:00-19:25 EDT — MAJOR CORRECTION: `meshcore-mqtt-kpr1-bridge` was bridging the wrong physical device since July 28

**Summary: the container named `meshcore-mqtt-kpr1-bridge`, and every prior session's "KPR1 device-path fix" (including the Aug 6 by-id fix), was actually talking to the LoRa APRS node — not KPR1.** This was discovered via direct physical unplug testing, not inferred, and corrected. If Tilly's fork has been receiving traffic through this bridge, it's been from the wrong radio — worth flagging to Tilly.

**How this was found:** during a routine health check, `lsusb -t` showed 3 separate CP210x (Silicon Labs) devices on the bus, but only 2 had ever been tracked (Digirig + "KPC1"). Investigating this led to systematically unplugging each of the 4 serial-connected boards one at a time and checking which `/dev/ttyUSB*`/`/dev/ttyACM*` node disappeared — the only reliable way to get ground truth, since serial numbers turned out to be unreliable (see below).

**Confirmed device map (by physical unplug test, Aug 7 2026):**
| Device | Serial (factory) | Connection | Notes |
|---|---|---|---|
| LoRa APRS node | `58EF089845` (1a86/QinHeng, unique) | Powered hub | **This is what `ttyACM0` actually is — NOT KPR1** |
| KPC1 (companion, Heltec V3) | `0001` (10c4/CP210x, generic — shared) | Powered hub | |
| KPR1 (repeater, Heltec V3) | `0001` (10c4/CP210x, generic — shared with KPC1) | **Direct to Pi** | Cannot be distinguished from KPC1 by serial number alone |
| Digirig (Graywolf PTT + audio) | `beb31e2f33c6ef1186b171527a5e3baa` (unique) | Direct to Pi | Confirmed correct, unaffected by this finding |

**Root cause of the original mistake:** back on July 28/Aug 4, whoever first plugged in KPR1 and identified its device likely actually had the LoRa APRS node connected/tested at that moment (or confused the two 1a86-adjacent findings), and the serial `58EF089845` got permanently mislabeled as "KPR1" in the container name and in every doc since. The Aug 6 "KPR1 device-path fix" (pinning `by-id/usb-1a86_..._58EF089845-if00`) was technically a correct, working fix — just for the wrong physical device. It's been stable and reboot-proof this whole time, just bridging the wrong radio's traffic to Tilly's broker.

**Also newly discovered: KPR1 and KPC1 share an identical generic factory serial (`0001`)**, a limitation of the cheap/generic Heltec V3 boards not having unique serials programmed. This means `/dev/serial/by-id/` can NEVER reliably distinguish these two boards — any future fix attempted via by-id for either one has a 50/50 chance of silently binding to the wrong board. Do not attempt an by-id fix for KPR1 or KPC1 specifically for this reason.

**Real fix applied — custom udev rules keyed to physical USB port, not serial number:**
```
# /etc/udev/rules.d/99-meshcore-boards.rules
SUBSYSTEM=="tty", KERNELS=="1-1.4", SYMLINK+="kpr1"
SUBSYSTEM=="tty", KERNELS=="1-1.2.4", SYMLINK+="kpc1"
```
This creates permanent `/dev/kpr1` and `/dev/kpc1` symlinks that survive reboots (port-based, not tty-number-based) and correctly distinguish the two boards despite their identical serials. **Caveat: this ties the identity to the physical USB port** — if KPR1 or KPC1 are ever moved to a different port (including a different port on the powered hub, or a different port on the Pi), the symlink will need updating (edit the `KERNELS==` value to match the new port, found via `lsusb -t` or `dmesg`).

**Container recreated correctly:** `meshcore-mqtt-kpr1-bridge` now uses `--device /dev/kpr1:/dev/ttyUSB3` (internal path unchanged, only the host-side source changed). **Verified via a real unplug/replug test** (not just log inspection) that this is genuinely bound to KPR1: unplugging KPR1 made `/dev/kpr1` disappear on the host (confirmed via `ls`); plugging it back in and restarting the container produced a clean `CONNECTED` event.

**Byproduct fix — Digirig's serial number was independently confirmed correct** during this same testing (unplug test: unplugging Digirig made `ttyUSB3` disappear, matching its known unique serial `beb31e2f...`). No change needed there, but good to have independent reconfirmation.

**Open follow-up, not done tonight:** worth applying the same `/dev/kpc1` stable symlink to wherever KPC1's device path is actually consumed (if anything currently reads it — the `meshcore-hub` `observer` service's `SERIAL_PORT` env var was found unused/dead earlier, so there may be nothing currently depending on KPC1's raw path, but worth a final check before considering this fully closed).

### Aug 7, 2026 ~19:30 EDT — cnjmesh3 USB device mapping re-verified clean (context: same-day cnjmesh1 USB misidentification)

Given the significant cnjmesh1 finding above (KPR1/LoRa APRS node mislabeling), checked cnjmesh3 for the same class of issue. **Confirmed clean, no action needed** — this was already fixed correctly in an earlier session (see the July 29 entry on stable by-id paths for Observer/KPR2), this was just fresh re-verification:
- Observer (RAK4631, unique serial `06308D8BE14915FD`) → `meshcore-packet-capture` container confirmed using the by-id path, not raw `ttyACM0`
- KPR2 (Heltec V4, unique serial `E8F60AC9DEB4`) → `meshcore-mqtt-bridge` container confirmed using the by-id path, not raw `ttyACM1`

Both devices have genuine unique factory serials (unlike KPR1/KPC1 on cnjmesh1) — cnjmesh3 was never exposed to the shared-generic-serial ambiguity problem. No fix needed here; cnjmesh1 was the only affected host.

### Aug 8, 2026 — KPC1's role permanently changed: reflashed as serial companion for cnjmesh1, phone use moved to T-Deck (KPN2)

Between the Aug 7 session (where KPC1 was diagnosed as unusable over USB serial, apparently BLE-only firmware) and the successful NWS weather-bot build (done in a separate Gemini-assisted session), **KPC1 was reflashed to `companion_radio_usb` firmware** to make the weather bot's direct-serial send path work. This resolved the Aug 7 "meshcore-cli gets no response from KPC1" finding — it wasn't a misdiagnosis, the firmware genuinely changed between sessions.

**Real consequence:** KPC1 is no longer usable as Charles's personal BLE-paired messaging companion (a device only runs one companion role/transport at a time — this was correctly anticipated back on Aug 7 before the reflash). **Charles has moved his personal MeshCore messaging to his T-Deck — referred to as both "KPN2" (its earlier July 14 WiFi/IP designation, `10.0.0.140`, MAC `80:b5:4e:ce:c3:14`) and "KPC2" (its MeshCore role, per the Aug 8 build session's node inventory) — same physical device, two names from two different contexts, worth reconciling in future notes.** Runs standalone (not tethered to any Pi), with shared channel keys allowing direct RF messaging with KPC1.

**Current state (confirmed working):**
- `/home/somog/nws_mesh_broadcast.py` on cnjmesh1 sends via `meshcore-cli` direct serial to `/dev/kpc1`, targeting `CentralNJ-MC` by **channel index 2** (not by key directly — confirmed via `meshcore-cli -s /dev/kpc1 get_channels`; index 0 = Public)
- Correct send syntax: `chan <index> <message>` — NOT `-c` (that flag toggles color output) and NOT `msg` (expects a specific node name, not a channel)
- Two modes: `forecast` (daily NWS high/low/conditions/wind) and `alert` (polls NWS active alerts, de-dupes against `/tmp/last_nws_alert.txt`, only sends new alert IDs)
- Transmission verified successful over `/dev/kpc1` to channel index 2
- **Scheduling (cron) was set up, tested, then deliberately torn down** (`crontab -r`) — **no automated broadcasts are currently running.** This was intentional, pending the channel-etiquette/ownership confirmation flagged in the original plan (`docs/` weather-bot execution brief) — scheduled bots on a private community channel need explicit buy-in before going live, not just technical readiness.

**Open follow-ups:**
1. Re-enable scheduling once channel etiquette/ownership is explicitly confirmed with Charles (not yet done as of Aug 8)
2. KPN2/T-Deck's role as Charles's new personal companion should be reflected wherever KPC1 was previously assumed to be "the" personal companion device in older notes
3. Update `cnjmesh1-operations.md`'s device table — KPC1's role there should note it's now dedicated to the weather-bot/cnjmesh1 integration, not general-purpose

### Aug 9, 2026 — SJMesh outbound bridge fixed (missing topic stanza), KPN6 MQTT disabled by design, health check confirms major Malla improvement

**SJMesh bridge — root cause found and fixed.** Charles noticed his SJMesh test messages (sent via KPN6) weren't reaching SJMesh's community, despite MQTT module being enabled and correctly configured (server 10.0.0.181, correct SJMesh channel PSK `0DXa/9pTEZURzZ9sWEHOWg==` matching badwolf's Discord-shared key). Root cause: cnjmesh1's `sjmesh` mosquitto bridge stanza (`mqtt.sjmesh.net:1883`, creds `meshuser`/`mesh4life` — already correct, contrary to an earlier wrong guess of `[REDACTED - broker password, scrubbed Aug 30 2026]` mid-session) only had topic lines for `CentralNJ`, with no topic stanza at all for the `SJMesh` channel itself. Confirmed via badwolf's pinned Discord topic-tree screenshot that `msh/US/2/e/SJMesh/` is a real, active topic. Fix: added `topic msh/US/2/e/SJMesh/# both 0` to the sjmesh connection block in `/opt/stacks/mqtt/config/mosquitto.conf` (backup: `mosquitto.conf.bak-presjmeshtopic-20260809`). First edit attempt landed in the wrong block (oceancounty) due to a non-unique anchor line matching multiple bridge stanzas — caught via verification, restored from backup, redone with a block-scoped script anchored to `connection sjmesh` specifically. Restarted mosquitto, confirmed via logs: bridge connects, subscribes to all 3 topics (CentralNJ both, CentralNJ/NJ in, SJMesh both — new), SUBACKs received, live SJMesh packets flowing (`!dd2680e7`, `!6217bfdf`, etc.).

**KPN6 MQTT — found enabled, root cause of "still not working" identified, then disabled by decision.** Despite the bridge fix, KPN6's own test messages still never reached cnjmesh1's broker at all (confirmed via live `docker logs -f` during an actual send — zero trace). Root cause: KPN6 has no WiFi (deliberate, Charles doesn't want this node network-reachable) and MQTT Client Proxy was off — meaning MQTT module was "enabled" but had literally no path to reach 10.0.0.181, regardless of any channel/topic config. Charles declined enabling proxy (would make MQTT dependent on phone/BLE proximity) and declined WiFi (defeats the original no-network-access intent). **Decision: disable MQTT entirely on KPN6** — no viable path exists without compromising one of the two original constraints. This reverses the Aug-era "leave it off" default that had somehow been turned on before this session (exact timing/reason unknown) — now off again, this time with the reasoning explicitly documented.

**SJMesh moved to CJG2 instead — confirmed working end-to-end.** Since CJG2 already has WiFi and feeds cnjmesh1's broker normally, added SJMesh channel there (same PSK) with uplink enabled. Confirmed live: Compy's own `#mesh-relay` Discord bridge showed "Central Jersey GW2 | cnjmesh.me (MQTT) · SJMesh · Test to SJMesh" — genuine independent confirmation from the far side, not just local queue-success.

**KPR2 region investigation — no custom regions actually configured, LetsMesh map's "Regions" field is not device config.** Charles asked how KPR2 ended up with 9 region tags (ABE, PCT, EWR, DYL, PVD, CON, BDL, SWF, CNJ) shown on the LetsMesh map. Live CLI check on cnjmesh3 (`meshcli -r -s /dev/ttyACM1`, interactive mode, `region` command) returned `*^ F` — meaning only the default wildcard region exists, flood-allowed, nothing custom set. This directly contradicts the map's displayed region list. Conclusion: LetsMesh's "Regions" field is NOT reading the repeater's actual on-device config — most likely reflects which regional Observers have reported hearing KPR2, a derived/aggregate view, not ground truth for the device. Decision: hold off on configuring actual regions on KPR2 until a naming convention emerges from the NY/NE Mesh Discord (per the still-open July 17 talking-points item) — premature to pick tags alone, since region filtering only has value once neighboring repeaters coordinate on the same scheme.

**Health check (first full check-in in several days) — results notably improved, not regressed:**
- **Malla cold-cache response: 1.17s**, confirmed via full container restart (`docker restart mqtt-malla-web-1`) + immediate first-request test — genuinely cold, not a cache-hit artifact (an initial untrusted reading of 0.48s without a restart was correctly flagged as likely a cache hit given the known cache-per-worker ~2-3min effective interval, and re-tested properly). This is a ~17x improvement over the last confirmed cold baseline of 20.1s (Aug 5). **The [MONITOR — OPEN] Malla performance item from todos.md is now considered resolved/closed** given this 4-day-later cold re-confirmation.
- **Malla DB row count: 6,485,346** (down from ~9.4M peak during the original bloat incident).
- **30-day retention window confirmed fully settled at steady-state**: oldest row in `packet_history` = 2026-07-11 (29 days old as of this check) — not still working through backlog, genuinely capped at the 720-hour (30-day) window. Retention job log-confirmed firing hourly, continuously, for the full 48h window checked (`mqtt-malla-capture-1` container — note: the `MALLA_DATA_RETENTION_HOURS` env var lives on the **capture** container, not the web container; checking the wrong container earlier in the session gave a false "not set" reading).
- **Correction to prior assumption:** Malla's compose file lives at `/opt/stacks/mqtt/compose.override.yaml` (shared `mqtt` stack), not a separate `/opt/stacks/malla/` directory as previously assumed/searched.
- Disk: 57% used, 24G free. Memory: tight (106Mi free, 1.3Gi/3.0Gi swap used) but not at prior crisis levels. All 15 containers up 2 days (mosquitto only 44min, expected from tonight's restart), all healthy where healthchecks exist.
- **New issue found, not yet investigated:** `oceancounty` bridge (`mqtt.oceancountyme.sh:8883`) failing to connect on a persistent, tight ~10-11 second retry loop throughout the entire session — connects then immediately closes every cycle, no exceptions seen. Unrelated to tonight's other work. Charles noted the operator might go by "OC" on Discord rather than Compy (Compy = SJMesh, confirmed separately, not oceancounty).

**Process note:** several edit-and-verify cycles this session required 2-3 attempts before landing correctly (sjmesh topic line initially inserted into the wrong bridge block due to a duplicate anchor string across 3 connection stanzas) — caught each time via a verify-before-restart discipline (grep the result before touching the live service), which is worth continuing as standard practice given mosquitto.conf has several near-identical repeated blocks.

### Aug 9-10, 2026 (late night into early morning) — Meshview investigation, CJG1 flapping clarified, OC given channel admin, and the big one: agessaman/meshcore-bot weather forecast installed + debugged end-to-end

**Meshview investigation — confirmed healthy, sparse graph explained.** Charles compared CNJ's meshview.cnjmesh.me node graph (7 nodes) against a neighbor's richer instance (MTX1-hosted, 20+ nodes) and asked if something's unhealthy. Confirmed Meshview itself is fine: runs as **native systemd services** (`meshview-db.service`, `meshview-web.service`, NOT Docker — corrects an earlier wrong assumption that it was containerized), `packets.db-wal` actively being written, nightly retention cleanup (`~/meshview/dbcleanup.log`) running cleanly with no errors. Root cause of the sparse graph: **CJG1 and CJG2 share the same physical antenna** (the Alfa antenna, 2nd floor, out the window) — they're not independent RF listening posts, just two devices feeding two separate downstream pipelines (CJG1→cnjmesh2, CJG2→cnjmesh1/this Meshview instance). Running both doesn't add RF coverage; it only adds redundancy across which Pi stays fed. Real lever for a richer graph would be antenna placement/height, not adding more feeder devices. Checked all Meshtastic-relevant mosquitto bridges (CJG2→mqtt.meshtastic.org, liamcottle, sjmesh) — all 3 healthy/connected; only `oceancounty` is down, and it's a minor CentralNJ-scoped feed, not a diversity source. **Correction to earlier session note:** the "CJG1 WiFi flapping" issue was clarified by Charles to be phone-to-CJG1 **Bluetooth pairing** flapping only (his phone's Meshtastic app connecting to the node) — NOT the node's actual WiFi-to-router connection, which is stable. Any future troubleshooting on this should target Bluetooth/BLE pairing (forget+re-pair device in phone settings), not WiFi/network config.

**OC (Ocean County Mesh Discord contact) given channel-scoped admin.** Added Discord user `takinglives3` (OC) as a member-level permission override on the `#ocean-county-mesh` channel specifically (Manage Channel, Manage Permissions, Manage Messages) — NOT server-wide Administrator. Confirmed this broke the channel's permission sync from its parent category as expected (Discord's normal behavior for channel-level overrides). Sent OC the oceancounty MQTT bridge connection details (broker `mqtt.oceancountyme.sh:8883`, client ID `cnjmesh1-oceancounty-bridge`, username `oceanmesh`, our topic subscriptions) via DM so he can check his own broker/logs for why our connection attempts keep getting immediately closed. He confirmed it's his broker and said he'd check his own bridging config. No resolution yet — waiting on his follow-up.

**CentralNJ-MC key broadcast to ~70 Discord members.** Charles sent the CentralNJ-MC MeshCore channel key (`dcc94b369feeee309800ee15a12403ed`) as a message *within* the CentralNJ-MC channel itself, which relays via `mesh-discord-shim` to a Discord channel with ~70 members — meaning it's now visible to everyone there, not just previously-trusted holders. Assessed as low-stakes for a hobby LoRa mesh (worst case is more chatter/noise on the channel, not a security-sensitive exposure) — **no rotation needed, explicitly decided against it.**

**Weather bot: agessaman/meshcore-bot installed and deeply debugged (long session).** Decision was already made earlier (agessaman/meshcore-bot over the custom script, given KPC1 was already dedicated hardware) — this session was installation + fixing real bugs found during testing that weren't apparent from docs alone.

- **Install:** cloned to `~/meshcore-bot`, `pip install -r requirements.txt --break-system-packages` (upgraded shared `meshcore` lib 2.3.7→2.3.8 — worth knowing if anything else on cnjmesh1 depends on that exact version). Configured via `configparser` script (not nano, per Charles's standing preference): `serial_port=/dev/kpc1`, `bot_name=CNJWeatherBot`, `monitor_channels=CentralNJ-MC`, `weather_channel=alerts_channel=CentralNJ-MC`, `weather_alarm=07:05`, `my_position_lat/lon=40.4045/-74.5496` (Kendall Park).
- **Channel scan glitch, not a real bug:** first test run's channel fetch skipped index 2 (CentralNJ-MC) entirely, only finding 4 of 5 real channels — looked like a config error but a direct `meshcli -s /dev/kpc1 get_channels` in interactive mode confirmed CentralNJ-MC (`dcc94b369feeee309800ee15a12403ed`) was correctly present at index 2 all along. Second run found it fine. One-time scan hiccup, not a config issue — don't re-diagnose this if it recurs once in isolation.
- **`install-service.sh` gotcha:** the installer creates a **fresh, default `config.ini`** at `/etc/meshcore-bot/config.ini`, separate from the tested one at `~/meshcore-bot/config.ini`. Easy to miss — the bot would silently run on defaults (wrong device, wrong channel, wrong schedule) unless the tested config is explicitly copied over: `sudo cp ~/meshcore-bot/config.ini /etc/meshcore-bot/config.ini`. **This is now the live config path — all future edits must target `/etc/meshcore-bot/config.ini`, not `~/meshcore-bot/config.ini`.** Runs as systemd service `meshcore-bot`, as dedicated user `meshcore` (added to `dialout` group for serial access), `WorkingDirectory=/opt/meshcore-bot`.
- **Root cause found: the scheduled `Weather_Service` daily forecast was Open-Meteo-only, never NWS, despite `weather_provider=noaa` being set.** That config key only governs the on-demand `wx` command (in `wx_command.py`, which does call real NWS `api.weather.gov` and pulls `shortForecast`/`detailedForecast`). The scheduled job's `_get_weather_forecast()` (in `weather_service.py`) hardcoded a call to `api.open-meteo.com` with no NWS path or fallback at all — this was **verified by reading the full function source**, not inferred from grep fragments (an earlier grep-based conclusion in this same session was wrong and had to be corrected once already). This is why the very first test send showed "Clear 77°F" instead of a real forecast sentence.
- **Fix #1 (NWS data source):** patched `_get_weather_forecast()` to call `api.weather.gov/points/{lat},{lon}` → resolve `forecast` URL → fetch periods → pull `detailedForecast` text, reusing the file's existing `self._get_api_json()` HTTP helper (same session/retry logic the working `wx` command uses, ruling out a User-Agent/auth issue — confirmed via direct `curl` test that NWS returns 200 with or without a custom User-Agent for this endpoint). Backup: `weather_service.py.bak-prenws-20260809-*`.
- **Fix #2 (more detail per Charles's request):** expanded from 1 period ("Tonight" or "Today" only) to first 2 periods joined with ` | ` (e.g. "Tonight: ... | Monday: ..."), matching what Charles publishes elsewhere. Backup: `weather_service.py.bak-2period-20260809-231744`.
- **Root cause #2 found: MeshCore's message limit is ~143 characters** (confirmed directly from the app's own `0/143` character counter on a live message compose screen) — both fixes above were still getting silently truncated mid-sentence (e.g. cutting off at "Chance o—"). This is a hard protocol-level constraint, not a config knob.
- **Fix #3 (the real fix — multi-message chunking):** discovered the bot's `command_manager.py` already has a purpose-built **`send_channel_messages_chunked(channel, chunks: list[str], ...)`** method (rate-limit-spaced sequential sends) plus a safe splitter **`split_text_into_utf8_chunks(text, max_bytes)`** (splits on word/newline boundaries, never mid-codepoint) — this is the same mechanism used by the bot's DARC/MoWaS alert service and DM auto-splitting, just not wired up to the weather forecast send path. Patched `_send_daily_forecast_async()` to split the full forecast text into 140-byte chunks and send via the chunked method instead of the old single `send_channel_message()` call. Backup: `weather_service.py.bak-chunked-20260810-210850` (this is the correct pre-chunk-fix restore point if ever needed).
- **Live-tested and confirmed working end-to-end:** full 2-period NWS forecast now arrives as 2 sequential mesh messages, no truncation, verified on both the RF channel (CentralNJ-MC) and the Discord relay (`mesh-discord-shim` → `centralnj-mc-channel-relay`). This is genuinely equivalent to what the Meshtastic-side `meshing-around` bot does with multi-message sends — MeshCore's tight message limit isn't a hard ceiling on detail once chunking is wired up correctly.
- **Weather alerts also confirmed working, separately, no code changes needed:** the bot's native `_poll_weather_alerts` feature (polls NWS `api.weather.gov` alerts every 600000ms = 10 min, per `poll_weather_alerts_interval` config) fired correctly for a live Severe Thunderstorm Watch and reached both CentralNJ-MC and the Discord relay. This is a genuinely separate code path from the forecast (confirmed via source read) — was already working correctly before any of tonight's forecast patches.
- **A nano indentation gotcha hit and resolved:** manually editing the chunking fix in nano introduced a tab/space mismatch (`TabError`), then a follow-up blanket tab→space conversion attempted via Python script shifted indentation depth and caused an `IndentationError` instead. Resolved by having Charles manually retype the leading whitespace on the specific broken line(s) in nano until `python3 -c "import ast; ast.parse(...)"` (works even without write permission to `__pycache__`, unlike `py_compile` which needs write access there) confirmed valid syntax. **Lesson for future manual nano edits to this file: mixing Tab-key presses with space-indented surrounding code is the #1 cause of breakage — retype leading whitespace as spaces only, or better, always ask Claude for a python-script-based edit instead of nano for anything beyond a single-line value change.**
- **Confirmed alarm restored to `07:05` after all test cycles** (`sudo grep weather_alarm /etc/meshcore-bot/config.ini` → `07:05`; `journalctl` confirms `Scheduled daily weather forecast at 07:05 (EDT)`). **This got momentarily lost track of mid-session — worth double-checking at the start of any future session that touches this bot, since it's easy to leave a test time active by accident.**

**Explicitly NOT done tonight — real open items for next session:**
1. **Alert message formatting is garbled** (e.g. "🟠 Severe Thunders Watch Kent til 9PM by NWS MOUN" — "Thunderstorm" cut to "Thunders", office name cut to "MOUN"). Root cause is almost certainly the same one fixed for the forecast: `_poll_weather_alerts`'s send path likely still calls the old single `send_channel_message()` with aggressive pre-truncation logic (`event[:15]`, `office[:10]`, etc. — confirmed these exist in the file) instead of the chunked method. Same fix pattern as tonight's forecast fix should apply — needs its own separate patch to the alert-sending code path (different function than `_send_daily_forecast_async`).
2. **Forecast doesn't mention geographic location.** NWS's own `/points/` response already includes `properties.relativeLocation.properties.city`/`state` (confirmed via live curl test: returns exactly "Kendall Park, NJ" for the configured coordinates, 0 distance offset — dead-on match, not a fallback/nearest-city guess). Planned edit (not yet applied — confirmed via `grep -n "relativeLocation\|location_str"` returning empty) was to capture that in `_get_weather_forecast()` and prepend `"{city}, {state}: "` to the final returned string. Straightforward, low-risk addition given chunking is already handling any extra length — just needs to actually be typed into the file next session.
3. **Greeter plugin is on and responding to random channel activity** (e.g. replied "How goes it, carbon companion! I'm CNJWeatherBot" to someone's wave emoji on CentralNJ-MC) — not wanted for a weather-only bot; adds noise on a tight-airtime community channel. Should be disabled in config (`[Greeter_Command] enabled = false` or similar).
4. Worth auditing which other non-weather command plugins (joke, dadjoke, magic8, dice, sports, etc. — all ~45 plugins loaded by default per every startup log) are actually desired to respond on CentralNJ-MC vs. should be scoped out, given this is meant to be a weather-only bot on a shared community channel.
5. Confirm tomorrow's real 7:05am production send actually reaches the Discord relay (it worked in tonight's manual tests, but the very first-ever 7:05am send — before any of tonight's fixes — reportedly did NOT reach Discord even though it landed on the RF channel fine; worth one more real-world confirmation now that the code has changed significantly since then).

**Full working code paths for reference (as of end of session):**
- Live config: `/etc/meshcore-bot/config.ini` (NOT `~/meshcore-bot/config.ini`)
- Patched file: `/opt/meshcore-bot/modules/service_plugins/weather_service.py`
- Backups (chronological): `.bak-prenws-20260809-*` → `.bak-2period-20260809-231744` → `.bak-chunked-20260810-210749` (aborted, unused) → `.bak-chunked-20260810-210850` (pre-chunking-fix, the one to restore to if the chunking fix ever needs to be undone) → `.bak-location-20260811-181003` (pre-location-prefix-fix)
- Service: `systemctl {start|stop|restart|status} meshcore-bot`, logs via `journalctl -u meshcore-bot`

### Aug 11, 2026 — Weather bot follow-up: real production 07:05 confirmed, location prefix added, Hello_Command disabled

**Real 07:05 production forecast confirmed working the morning after.** Arrived on CentralNJ-MC and reached the Discord relay (`centralnj-mc-channel-relay`), chunked correctly, no truncation. Resolves the prior open question about whether the very first (pre-fix) 07:05 send's failure to reach Discord was a real problem — it wasn't; today's genuine unattended production run worked cleanly on both RF and Discord.

**Location prefix added.** NWS's `/points/` response includes `properties.relativeLocation.properties.city`/`state` — confirmed via live curl test this resolves to "Kendall Park, NJ" with `distance: 0` for the configured coordinates (NWS's own nearest-place lookup, not something hardcoded or guessed). Patched `_get_weather_forecast()` in `weather_service.py` to capture `rel_loc`/`city`/`state`/`location_str` right after the points lookup succeeds, and to prepend `"{city}, {state}: "` to the final joined forecast string. Applied via a single moderate-length `python3 -c '...'` script (backup + anchor-based text replace) rather than nano this time — avoided the tab/space indentation issue that bit the chunking fix earlier in the session. Verified via `ast.parse()` syntax check and a full visual read of the resulting function before restarting. Backup: `weather_service.py.bak-location-20260811-181003`. Forecasts going forward read like "🌤️ Daily Weather: Kendall Park, NJ: Tonight: ...".

**Charles pushed back (correctly) on whether coordinates leak anywhere** — worth recording the verified answer for future reference: `my_position_lat`/`my_position_lon` are used in exactly one place, sent directly to `api.weather.gov` (NWS's public government API) to resolve the forecast grid cell — no different from typing coordinates into weather.gov manually. Confirmed via live grep of `/etc/meshcore-bot/config.ini` that both `[PacketCapture]` and `[MapUploader]` (the two services that could theoretically upload location data to `map.meshcore.dev` or an MQTT analyzer) are `enabled = false`. Nothing location-related leaves the Pi except the NWS API calls this feature requires to function at all.

**`Hello_Command` disabled.** Root-caused a random-language greeting response ("Shalom, biological droid! I'm CNJWeatherBot", "Ahoy, water-based organism!...") that was firing on CentralNJ-MC — initially suspected `Greeter_Command`, but that was confirmed already `enabled = false`. The actual culprit was the separate `Hello_Command` plugin (`enabled = true` by default), which responds to "hello"-type messages with randomized playful replies — unrelated to new-user greeting logic. Disabled via the same `configparser` pattern used throughout the weather bot work. Confirmed off via grep + service restart. CNJWeatherBot now responds only to its weather forecast/alert functions, no chit-chat.

**Still open for a future session:** alert message formatting is garbled (e.g. "Severe Thunders Watch Kent til 9PM by NWS MOUN") — the alert-sending code path likely still uses the old single-message send with aggressive character-count truncation (`event[:15]`, `office[:10]` confirmed present in the alert-formatting code) instead of the same chunked-send fix already applied to the forecast. Needs its own patch in the alert-sending function specifically (separate from `_send_daily_forecast_async`, which is already fixed). Also: Charles is interested in a daily sunrise/sunset message (~3pm), reusing the existing `Sun_Command` plugin's calculation logic on a new scheduled job — not started, flagged as a good next pickup given the pattern is now well-understood.

### Aug 12, 2026 — cnjmesh1 dead Docker volume cleanup

Ran a broader "what's running that we don't want" sweep on cnjmesh1 (containers, images, volumes, non-default systemd services). Most findings were already-known/expected (meshcore-bot.service = the now-confirmed-working weather bot from Aug 9-12, not a surprise). Found 3 genuinely dead volumes plus 2 trivial anonymous ones:

- `meshmonitor_meshmonitor-data` (285.5MB) — confirmed dead weeks ago (no owning container since at least early Aug), finally removed
- `meshshadow_meshprop-data` (133.4MB) — same, finally removed
- `grafana_grafana-storage` (52.7MB) — no Grafana container exists at all; Grafana appears in a very early infra inventory but was apparently never actually deployed, or removed without cleanup. Volume removed.
- Two anonymous 143-byte volumes (`3eebd6d2...`, `6e2c923f...`) — unreferenced, trivial size, likely leftover from past container recreations. Removed.

**Important catch before deleting anything:** a third anonymous volume in the same batch, `4a735b3a...`, was found to be actively backing the live `corescope` container — confirmed via `docker ps -a --filter volume=<id>` before touching anything. **Left untouched.** Good reminder that anonymous-looking volume names aren't automatically safe to assume are cruft.

Total reclaimed: ~471MB. Done with a verified backup from the prior night as a safety net; not re-verified again specifically for this change since it was a low-risk, already-confirmed-dead removal.

### Aug 12, 2026 — Malla DB row-count baseline recorded (cnjmesh1 vs cnjmesh2)

Checked in response to a question about whether cnjmesh1's hourly retention-prune job (30-day/720h window) was still working through backlog or had caught up. **Confirmed caught up**: oldest row is exactly ~30.0 days old, matching the retention window precisely — the job is now doing steady-state maintenance (trimming ~1 day off the back per hour), not grinding through old backlog. Row count is down to 6.49M from the 8.42M recorded when the retention fix was first applied — real, effective pruning.

**Baseline snapshot (for future growth-rate tracking):**
| | cnjmesh1 | cnjmesh2 |
|---|---|---|
| `packet_history` rows | 6,487,394 | 164,831 |
| Oldest record | ~30 days ago (retention-capped) | ~178 days ago (no retention cap) |
| Retention setting | 720h (30d), enforced hourly | None configured |

cnjmesh2 covering ~6x the time span with ~40x fewer rows confirms cnjmesh1 genuinely handles much higher real packet volume/day — not just a retention-setting difference, an actual traffic-load difference between the two boxes.

### Aug 12, 2026 — MAJOR FINDING: SJMesh bridge confirmed source of a duplicate-packet flood consuming ~93% of Malla's database

**Started from:** a routine question about why cnjmesh1's Malla instance had 40x the message count of a much larger NYC-area mesh (malla.nyme.sh — 2,496 nodes, 90-day retention, ~3.1M messages) despite cnjmesh1 having only 501 nodes and a shorter 30-day retention window. That ratio didn't make sense and led to a deep investigation.

**Side-fix along the way — CentralNJ channel decryption enabled:** discovered Malla's `default_channel_key` was never configured (commented out in `/opt/stacks/malla/config.yaml`), meaning it could log packet metadata (sender, gateway, signal strength) but never decode the actual payload/type for ~99.9% of traffic on the CentralNJ channel — explaining why nearly the entire DB showed `portnum_name = 'UNKNOWN_APP'`. Set the real channel PSK (provided by Charles), restarted the malla containers, confirmed live in logs: packets now decoding correctly (`✅ Successfully decrypted... TELEMETRY_APP`, real node names appearing). This does NOT retroactively decode the ~6.5M already-stored rows (no backfill mechanism found in Malla's own code/docs) — but the existing 30-day retention will naturally cycle the whole DB through to fully-decoded data within ~30 days as old undecoded rows age out and new decoded ones replace them.

**The real bombshell — duplicate packet flood:** with decryption working, dug into why one single `portnum_name` (`UNKNOWN_APP`) still dominated. Query confirmed: **343,625 distinct `(mesh_packet_id, from_node_id)` combinations show duplication, totaling 6,055,298 excess/duplicate rows out of 6,487,440 total — 93.3% of the ENTIRE database.**

**Root cause isolated via a real, controlled live test** (not inferred): the single largest offender — one packet (`mesh_packet_id 2144644198`), from an unrecognized node (`!699a9390` / decimal `1771738000`, confirmed via multiple local community members' own Meshtastic apps that this is not a locally-visible node), relayed through gateway `!3c0b7b6e` — had been republished **723,476 times** over the full 30-day retention window (steady rate, ~once every 3.6 seconds, continuously — not a short burst).

Tested and ruled out step by step:
- Ruled out `oceancounty` bridge as the source (confirmed via mosquitto logs: it's stuck in a continuous connect/immediate-disconnect loop, can't be relaying anything — a pre-existing, separately-known issue)
- Ruled out MQTT retained-message replay as the mechanism (`mosquitto_sub --retained-only` timed out — no retained message present; this is genuine live republishing, not a stale retained artifact being redelivered to reconnecting clients)
- **Confirmed via controlled test:** temporarily commented out the `sjmesh` bridge connection block in `/opt/stacks/mqtt/config/mosquitto.conf` (backed up first to `mosquitto.conf.bak-sjmesh-test`), restarted Mosquitto, watched the specific topic live with a continuous `mosquitto_sub` session (not restarted between checks) — **the duplicate packet stopped appearing entirely** the moment SJMesh was disabled. Confirms SJMesh is the actual relay path carrying this flood into cnjmesh1's local broker.

**Notable: this may be a recurrence of a previously-fixed issue.** The mosquitto.conf itself has a comment directly above the sjmesh bridge block: *"was 2 separate connections causing a republish loop, fixed 2026-08-05."* Either that fix didn't fully hold, or a different node on the SJMesh network is now hitting the same class of bug.

**Real-world external confirmation this is a known Meshtastic community problem, not unique to cnjmesh1:** found a dedicated technical writeup (Lemuridae Labs, "Meshtastic MQTT Series - Data Filtering") describing the identical pattern — *"several nodes on the Meshtastic MQTT broker have been seen to be rather poorly behaved, sending thousands of packets a minute, repeating the same information over and over again... an unnecessary burden on other consumers"* — with their own example graph showing one bad node sending 5,000+ msgs/min while everything else sits near zero. Their documented mitigation is a client/node blocklist at the broker/bridge level. Also found **CVE-2024-45038**, an official Meshtastic security advisory for a denial-of-service vulnerability in MQTT handling (device crash from a malformed MQTT packet when downlink is enabled), fixed in firmware 2.4.1 — plausibly related if the offending gateway/node is on older firmware, not confirmed either way.

**Current state as of end of session:** SJMesh bridge is temporarily disabled (config commented out, Mosquitto restarted without it, confirmed no more duplicate packets arriving). Original config backed up at `/opt/stacks/mqtt/config/mosquitto.conf.bak-sjmesh-test`. The ~6.05M existing duplicate rows are untouched — will either age out naturally over the next ~30 days via existing retention, or can be manually cleaned up sooner with a one-time deduplication query + VACUUM (not done tonight — deferred as a deliberate, larger operation for a calmer session, given the DB size and expected VACUUM runtime).

### Aug 14, 2026 — Problem A RESOLVED: SJMesh node-blocking via custom relay (Sonnet session, not this one)

The Mosquitto ACL approach documented as a dead end earlier the same day (`docs/sjmesh-duplicate-block-handoff-2026-08-14.md`) was correctly abandoned — confirmed via testing (deny rules don't apply to bridge-injected content, tested twice) and additionally via research in this follow-up session: Mosquitto bridge `topic` directives have no exclude/deny syntax, and there's an open upstream Mosquitto feature request for bridge-level topic exclusion — confirming it genuinely doesn't exist as a built-in capability, not something we configured wrong.

**What was actually built and deployed:**
1. Native `sjmesh` Mosquitto bridge stays permanently disabled (commented out in `mosquitto.conf`) — this part matches the safe state already documented.
2. **A standalone Python relay** (`paho-mqtt`) at `/opt/sjmesh-relay/` on cnjmesh1 replaces it: connects to SJMesh's broker directly as a normal client, subscribes to the same two CentralNJ topic patterns the native bridge used, drops any message on `!699a9390`'s two topic variants in code (real code-level filtering, not a broker ACL), republishes everything else to the local broker.
3. Deployed as a systemd service (`sjmesh-relay.service`, enabled + running), credentials in `/opt/sjmesh-relay/.env` (chmod 600, not committed to git — sensitive).
4. **Verified working, same rigor as our own earlier tests:** `mosquitto_sub` on the bad topic sat silent for 60s (confirmed blocked); `mosquitto_sub` on the broader CentralNJ topic showed other nodes' legitimate traffic still flowing normally.
5. **Cleaned up all leftover cruft from the failed ACL attempt:** removed `/opt/stacks/mqtt/config/aclfile`, stripped the 3 `local_username` lines from `mosquitto.conf` (oceancounty, liamcottle, and the disabled sjmesh stanza), restarted Mosquitto, confirmed clean — liamcottle reconnected fine, oceancounty remains in its pre-existing, unrelated, already-known retry loop (untouched, unaffected by any of tonight's work).
6. **Database cleanup for this one node's accumulated rows (part of, but not all of, Problem B):** backed up `meshtastic_history.db` first, deleted the 723,464 rows matching `!699a9390` (`from_node_id = 1771738000`), ran `VACUUM`. Confirmed 0 remaining rows for that node. Total DB row count dropped **6,490,554 → 5,767,096**. Capture container restarted, confirmed ingesting normally afterward.

**Correction/clarification carried over accurately from the source session:** the original 93.3%/6.05M-row figure was always total duplicate bloat across ~343,625 distinct duplicate groups — `!699a9390` alone was only ~723K of that (~11%). This session's fix and cleanup addresses that one node specifically. **The other ~89% of duplicate bloat, from ~343,624 other node/packet groups, remains completely unaddressed — this is Problem B, tracked separately in todos.md, not started.**

### Aug 15-16, 2026 — Problem B RESOLVED: remaining duplicate-row bloat cleaned, 2 more loop nodes found and blocked, retention bumped to 90 days

Follow-on session to the Aug 14 Problem A fix, picking up the previously-deferred Problem B (the other ~89% of the original 93.3% duplicate-bloat figure that blocking `!699a9390` alone never touched).

**Root-cause diagnostic first, not a blind bulk delete.** Ran a grouped query (`GROUP BY mesh_packet_id, from_node_id HAVING cnt > 1`, then grouped again by `from_node_id`) against the then-5.77M-row `packet_history` table to see whether the remaining duplication was concentrated or spread thin. Took a couple minutes given the Pi's memory pressure at the time (58Mi free RAM, 1.5Gi/3.0Gi swap in use) but completed. Result: **343,408 duplicate groups, 5,331,594 excess rows** — and the **top 15 nodes alone accounted for 5,192,626 of those (97.4%)**. Not spread thin at all.

**Two more loop nodes identified.** Converting the top offenders to hex revealed `0x698574b0` (630,406 excess rows from only 4 distinct packets — averaging ~157K duplicates per packet) and `0xdb51bb30` (546,831 excess rows from 1,396 packets) — both are the OTHER two node IDs from the original Aug 5 session-log entry documenting a confirmed republish loop (the third was `!699a9390`, already fixed in Problem A). They'd been cleaned from the DB once back on Aug 5 but never actually blocked at the source — so they'd been silently flooding and re-accumulating for the ~10 days since. A third high-duplication node, `0x0aca423c`, was identified as CJG1 — Charles's own local Meshtastic node — and correctly left alone, since its duplication is from legitimate multi-gateway relay of real traffic, not a loop bug.

**Fixed at the source, reusing Problem A's infrastructure.** Rather than building a second relay or re-attempting the failed ACL approach, both new bad topics were simply added to the existing `/opt/sjmesh-relay/relay.py`'s `BLOCKED_TOPICS` set (a clean Python string-replace edit, verified with `py_compile` before running), and the systemd service was restarted. Verified silent via the same `mosquitto_sub`-for-30-seconds method used in Problem A — both topics confirmed blocked (`timeout 30 mosquitto_sub ...` exited via timeout with zero output on both).

**Database cleanup — table-rebuild instead of plain DELETE, given memory constraints.** Backed up `meshtastic_history.db` first (`meshtastic_history.db.bak-preDedup-20260815`). Pulled the exact live schema (`CREATE TABLE packet_history`, all 10 indexes) via `sqlite_master` before writing the rebuild script, rather than assuming/guessing it. The rebuild: created `packet_history_new` with an identical schema, inserted only `MIN(id)` per `(mesh_packet_id, from_node_id)` duplicate group — with a `CASE` in the `GROUP BY` to correctly keep rows where either field is NULL as individually distinct rather than accidentally collapsing them all into one group — then dropped the old table, renamed the new one into place, rebuilt all 10 indexes, and ran a final `VACUUM`. Script was written to a file, copied into the `mqtt-malla-web-1` container via `docker cp`, and run there directly (not as an inline one-liner, given its length).

**Result, fully verified:**
- Copy step: 91.1s. Old table 5,768,887 rows → new table 437,292 rows (5,331,595 removed — matches the diagnostic's 5,331,594 almost exactly, off by one from natural growth in the minutes between the check and the run).
- VACUUM: 56.7s.
- File size: 2.0G → **151M**.
- Capture container restarted cleanly afterward, confirmed decrypting/logging live packets again (`Database stats: 532 nodes, 437302 packets`).
- Malla web container restarted, cold response time: **2.563s → 0.525s** — a real, measured 5x speedup, not a cache-hit artifact (both timed via full container restart + immediate `curl`).
- Charles independently confirmed via Malla's own live dashboard — Total Messages card read 437,289, matching within a few packets of natural ingestion since the rebuild.
- **Cross-check against the original Aug 12 diagnosis:** Problem A (723,464) + Problem B (5,331,595) = 6,055,059 total rows removed across both sessions — lines up almost exactly with the original 6,055,298-row/93.3% duplicate-bloat finding from Aug 12. Confirms the original root-cause diagnosis was accurate, and both fixes together have now fully addressed it.

**Health check, before vs. after (requested by Charles specifically, good practice worth repeating going forward):**
| | Before | After |
|---|---|---|
| Disk used | 36G | 35G |
| Disk available | 20G | 22G |
| Free RAM (raw) | 58Mi | 40Mi |
| Buff/cache | 470Mi | 509Mi |
| **Available RAM** (the metric that actually matters) | 394Mi | 436Mi |
| Swap used | 1.5Gi/3.0Gi | 1.4Gi/3.0Gi |
| Malla cold response | 2.563s | 0.525s |

Modest disk change (backups intentionally kept on disk as insurance account for most of the gap — see below). Memory essentially flat to slightly improved once "available" (not raw "free") is used as the real metric — confirms the DB's size was never the actual memory/swap bottleneck on this box, consistent with something flagged earlier in the session when Charles asked whether shrinking the DB would free up more swap headroom (it doesn't directly — swap is a fixed zram allocation, independent of disk usage — but lighter queries do reduce memory pressure indirectly, which is the mechanism behind the RAM/swap numbers holding steady or improving slightly here).

**Retention bumped 30 → 90 days, same session, Charles's request.** Found two settings claiming to control this: `MALLA_DATA_RETENTION_HOURS=720` (env var on `mqtt-malla-capture-1`, set in `/opt/stacks/mqtt/compose.override.yaml`) and `data_retention_hours: 2160` (in `/opt/stacks/malla/config.yaml`) — confirmed via `docker exec ... printenv` that the env var is the one actually live, config.yaml's value is dead/unused (though it already happened to say 2160, pure coincidence, not evidence it was ever active). Updated the env var 720 → 2160 via Python script edit (needed `sudo`, file is root-owned), recreated `mqtt-malla-capture-1` via `docker compose up -d --force-recreate malla-capture` to apply, confirmed live: container logs explicitly show `"Data cleanup started for retention hours: 2160"` and normal packet decryption resumed immediately after.

**Not yet done, intentionally deferred:** the two pre-cleanup DB backups (`meshtastic_history.db.bak-preDedup-20260815`, 2.0G, and `meshtastic_history.db.bak-preclean-20260814`, 2.2G — ~4.2G combined) are still sitting on disk as insurance. Safe to delete once Charles is fully confident in the result; not done yet, no urgency given 22G still free.

**Guardrails followed, consistent with the project's standing rules:** every command named cnjmesh1 explicitly; Python scripts used for all file edits (never sed); backup taken before any destructive DB operation; plan stated and explicit approval given before the production DB rebuild; before/after health check run at Charles's request and compared directly rather than presented in isolation.

### Aug 15-16, 2026 (continued) — Prevention watchdogs deployed: broker ingest-rate + disk/temp, addressing Charles's "how do we never let this happen again" question

Direct follow-on to the Problem B cleanup earlier this session. Charles asked the right question after seeing the DB cleanup results: the loop nodes caused weeks of cascading damage (DB bloat → Malla slowness → eventually disk-fill → hard power-off → SD card corruption → new Pi purchase), and he wanted to know how to prevent a repeat, not just clean up this occurrence.

**Framing established before building anything:** clarified one nuance in Charles's causal chain — the actual disk-to-100% mechanism in the original saga was unrotated Docker container logs (a 37GB Mosquitto log, later a 35GB mqtt-filter log), not the Malla DB directly (which topped out around 2.2-3GB, real bloat but not what triggered the emergency). The loop nodes were a common root cause feeding both problems, but there are genuinely three independent failure points worth separately hardening: (1) the flood at the source, (2) disk filling to 100%, (3) hard power-off causing corruption. Pointed Charles at his own `docs/PREVENTION-AND-INCIDENT-RUNBOOK.md` and `docs/RESILIENCE-PLAN.md`, which had already identified the two highest-value fixes weeks ago (broker ingest-rate watchdog, disk-space watchdog) but neither had ever actually been built/deployed.

**Discovery: disk-temp-watchdog already existed, fully built, just never deployed.** Found via `find /opt /home/somog -name "*watchdog*"` — a complete, working script (`watchdogs/disk-temp-watchdog/watchdog.py` in this repo) covering disk %, CPU temp, AND undervoltage detection (a plausible contributor to the original SD corruption, not just disk-fill), matching the exact alerting pattern used by the other working watchdogs (state-change-only alerts, same Discord webhook). It had simply never been copied to `/opt/` or registered as a systemd service anywhere — confirmed via the `find` results only showing it under `/home/somog/cnjmesh-scripts/`, never under `/opt/`, and no matching systemd unit existing. Genuinely good news: no build needed, just deployment.

**Deployed disk-temp-watchdog to cnjmesh1:** copied script + service + timer files, replaced the two `REPLACE_ME` placeholders (Discord webhook URL, `NODE_LABEL=Node 1`) via a Python script edit, enabled the timer (`OnUnitActiveSec=5min`), ran once manually to verify. Confirmed working: `status=0/SUCCESS`, disk=58.5%(ok), temp=46.2°C(ok), undervolt=ok. **Still open: same deploy to cnjmesh2 and cnjmesh3** — not done this session, script is already written host-agnostic per its own docstring.

**Built broker ingest-rate watchdog fresh — the "would have caught everything" one from the runbook.** Investigated the actual DB schema/fields first rather than assuming: confirmed `channel_id` reflects the Meshtastic channel name (e.g. "LongFast," a common default, unrelated to CentralNJ scoping) and is the WRONG field to filter on for "foreign traffic" — the bridge topic-scoping operates on the `topic` field's path instead. Checked real topic-path distribution over 6hrs: 59 CentralNJ-topic vs. 377 "other" (likely legitimate local direct-uplink traffic from CJG1/CJG2, which don't route through a CentralNJ-scoped bridge topic at all) — concluded a "foreign %" check would false-alarm constantly on normal traffic given this ambiguity, so skipped that half of the original spec and kept only the well-scoped, reliable signal: raw ingest rate (pkts/hr) plus whether any single node dominates that traffic (the exact repeated signature across all three loop-node incidents found so far).

Confirmed Malla's SQLite DB is a direct bind mount (`/var/lib/docker/volumes/mqtt_malla_data/_data` → `/app/data`), so the watchdog reads the file straight from the host filesystem (read-only URI connection) rather than needing `docker exec` on every run — simpler and faster.

Thresholds set from real observed data this session (baseline ~50-72 pkts/hr): warn at 1000/hr, urgent at 5000/hr (well above normal variance, well below any real flood — the original saga's flood ran ~68,000/hr). Single-node dominance warns at ≥50% share of last hour's traffic (with a minimum 20-packet floor to avoid false alarms on very quiet periods where one real packet could look like 100%).

**Real deployment friction worth noting for future sessions:** the first attempt to write the watchdog script via one large nested-heredoc Python-writes-a-Python-file approach hit a genuine paste-size limit in Charles's terminal (PuTTY) — the paste got truncated mid-file, producing a real `SyntaxError: unterminated triple-quoted string`. Fixed by splitting into three smaller, separate heredoc commands (one per file: `.py`, `.service`, `.timer`) instead of one giant combined command. Worth remembering for any future large file-write via pasted terminal commands — keep individual heredocs under some reasonable size, don't assume one big paste will go through cleanly.

**Deployed and tested exactly like disk-temp-watchdog:** copied files, fixed the two placeholders, enabled the timer (`OnUnitActiveSec=15min`), ran once manually. First real run: `rate=57/hr(ok) top_node=0x9830ea3c(8.8%,ok)` — healthy, matches the observed baseline.

**End-to-end Discord delivery proven, not just internal logic.** Rather than trusting the code path alone, manually forced the watchdog's saved state to "urgent"/"warning" (simulating a prior bad state), then re-ran it — since the real current state is healthy, this triggered genuine "back to normal" alerts through the actual send path. Charles confirmed both messages landed in real time in the **#cnjmesh** Discord channel (same channel corescope-watchdog and both graywolf watchdogs already use, per Charles's own established preference from earlier sessions — confirmed via `conversation_search` when Charles asked which channel, since it wasn't stated anywhere in this session's own context): "CNJMESH Node: Broker ingest rate back to normal (57pkts/hr). CNJMESH Node: no single node dominating ingest anymore." Full pipeline confirmed working, not just assumed.

**Result — both of the runbook's top two "would have caught everything" watchdogs are now live and proven on cnjmesh1**, closing out the actual root-cause prevention work behind the whole multi-week saga, not just the one-time cleanup. `docs/PREVENTION-AND-INCIDENT-RUNBOOK.md` updated to reflect both as deployed rather than TODO.

**Remaining prevention work, not done this session (see updated runbook for full list):** disk-temp-watchdog on cnjmesh2/cnjmesh3; per-Pi heartbeat/uptime self-report (1.3); memory/load watchdog (1.4); scheduled-job success monitors for the weather bots (1.5); finishing the Docker log-rotation rollout to every container (the actual disk-to-zero mechanism in the original saga, still not fully closed); the SATA SSD upgrade (still a "future idea," would remove the SD-corruption risk entirely as a backstop even if everything else somehow failed again).

### Aug 15-16, 2026 (continued) — Ingest-rate watchdog: added 24h alert cooldown per Charles's request

Charles's concern after seeing the watchdog work: what happens if a node's dominance hovers right at the 50% threshold and flaps back and forth across it? Each flip would fire a new Discord alert — potentially many times an hour, not the intended occasional heads-up. He wanted a hard guarantee of no more than one alert per problem per day.

Added a cooldown mechanism to `/opt/ingest-rate-watchdog/watchdog.py` (both on cnjmesh1 live and in this repo): each of the two alert conditions (`rate_state`, `hot_node_state`) now tracks its own `*_last_alert` timestamp in `state.json`. A state change only actually sends a Discord message if at least `ALERT_COOLDOWN_SECONDS` (24h) have passed since that condition's last alert — the internal state (`ok`/`warning`/`urgent`) still updates and gets tracked every run regardless, only the Discord send itself is gated. This means a flapping condition updates its true status silently in `state.json` but the person only gets notified once per day at most, not once per flap.

**Verified working, not just assumed:** manually set `state.json` to simulate "an alert just fired seconds ago" (fake `rate_last_alert`/`hot_node_last_alert` timestamps at current time, paired with stale `urgent`/`warning` states), then ran the watchdog for real. Confirmed via output: internal states correctly flipped back to `ok` (reflecting real, healthy traffic) but the alert timestamps stayed unchanged, meaning `send_discord()` was never invoked. Charles independently confirmed nothing new posted to #cnjmesh during the test — proof the suppression works end-to-end, not just in the state-tracking logic.

Deployed via a Python `str_replace`-style script edit (5 discrete find-and-replace operations: import/constant addition, `default_state()` update, new `cooldown_ok()` helper, and gating both existing alert blocks) rather than rewriting the whole file, to minimize risk of corrupting the already-working script. `py_compile` confirmed clean syntax before and after.

**Real friction note:** the deploy command used `py_compile` without `sudo`, which failed with a `PermissionError` trying to write `__pycache__` under the root-owned `/opt/ingest-rate-watchdog/` directory — cosmetic, unrelated to whether the actual file edit succeeded (it had). Re-ran the same compile check with `sudo` to get a clean confirmation. Worth remembering: `py_compile` on a root-owned script always needs `sudo` too, not just the edit itself.

## Aug 15, 2026 (evening) — disk-temp-watchdog deployed to cnjmesh2 and cnjmesh3

Completed the last open piece of the Aug 15-16 watchdog rollout: `disk-temp-watchdog` was already live on cnjmesh1 and sitting finished-but-undeployed in git for cnjmesh2/cnjmesh3. Deployed to both tonight.

**Deploy steps (same on both hosts):** `git pull`, copy `watchdog.py` to `/opt/disk-temp-watchdog/`, copy the `.service`/`.timer` units to `/etc/systemd/system/`, then `sed` in the real Discord webhook (`https://discord.com/api/webhooks/[REDACTED - webhook ID, scrubbed Aug 30 2026]/...`, pulled from `/opt/corescope-watchdog/watchdog.sh` on cnjmesh1) and each host's `NODE_LABEL`.

**Bug hit and fixed:** the first `sed` pass on cnjmesh2 set `Environment=NODE_LABEL=Node 2` unquoted. Since the value contains a space, systemd parsed only `Node` as the value and logged `Invalid environment assignment, ignoring: 2` — the watchdog ran but posted as `Node:` with no number, silently mislabeling itself. Fixed by quoting the full assignment: `Environment="NODE_LABEL=Node 2"`. Applied the quoted form on cnjmesh3 from the start, avoiding the bug there entirely.

**Confirmed working on both, via `journalctl -u disk-temp-watchdog.service`:**
- cnjmesh2: `Node 2: disk=16.6%(ok) temp=47.2C(ok) undervolt=ok`
- cnjmesh3: `Node 3: disk=17.1%(ok) temp=41.9C(ok) undervolt=ok`

Both timers enabled and active. `disk-temp-watchdog` is now live on all three Pis. `ingest-rate-watchdog` remains cnjmesh1-only by design (Malla's DB only lives there).

**Not yet done:** never confirmed the alert path actually posts to `#cnjmesh` Discord from cnjmesh2/cnjmesh3 specifically (cnjmesh1's was verified end-to-end during initial build; these two have only been observed in the healthy/`ok` state so far, no threshold crossed to trigger a real send). Worth a deliberate test (e.g. temporarily lower a threshold) if full confidence in the alert path on these two hosts matters before relying on it.

**Also noted:** `install-map-cnjmesh2.md` and `install-map-cnjmesh3.md` already listed these units as installed (stale from July 26/31, before this session's fix) — left untouched rather than hand-edited, since they're meant to be regenerated via `scripts/collect-inventory.sh`, not manually patched. Re-run that script on both hosts next time either is touched, to pick up the corrected `NODE_LABEL` env var.

---

### [ARCHIVED Aug 16, 2026] Full Tilly/KPR1 packet-bridge debugging narrative (moved from todos.md during cleanup)

### [ACTIVE] Get Tilly's fork running on KPR1
KPR1 (cnjmesh1) is being dedicated to Tilly's fork — that's why `meshcore-mqtt-kpr1-bridge` targets `mqtt.aws.tillyandthefish.com`. Integration NOT working yet: MESHCORE/serial connected (/dev/ttyUSB3), but MQTT to Tilly's AWS broker is disconnected. Finish it: confirm broker up + creds with Tilly, test host:port reachability from cnjmesh1, check TLS/8883 vs 1883, confirm the correct Tilly fork repo + its specific config requirements. Coordinate with Tilly.



### Active / Recent (July 27, 2026 session)

- **CoreScope `local` source (Observer feed) is genuinely unstable — root cause NOT found, needs real investigation, not a quick fix.** CoreScope's UI showed "No packets from local in 101 min" hours after the meshomatic fix + ACM pinning work, despite the underlying MQTT broker being fully healthy (independently confirmed: `meshcore-packet-capture` on cnjmesh3 was successfully publishing `MQTT: 4/4` to all brokers including `local`, and Mosquitto's own broker log on cnjmesh1 showed it actively receiving and forwarding those exact packets to subscribers in real time). So the packets ARE reaching the broker — CoreScope's own ingestor client just isn't maintaining a stable subscription to receive them.

  **=== July 28, 2026 session — NEW findings, promising lead identified, NOT yet confirmed/fixed. Pick up here. ===**
  - Symptom recurred: "No packets from local in 2049 min" (~34h) seen in the CoreScope mobile UI — same long-running bug, not a one-off.
  - **Strong candidate root cause found via web search:** eclipse-mosquitto GitHub issue #2681 and similar reports describe this EXACT pattern — a client disconnects with "protocol error" because it sends an MQTT control packet (commonly SUBSCRIBE, or any QoS>0 PUBLISH) with a **packet identifier of zero**. Per MQTT spec, these packet types must carry a non-zero 16-bit packet identifier; Mosquitto 2.0.11+ enforces this strictly and disconnects violators immediately. **You are running Mosquitto 2.0.22** (confirmed via `docker exec mosquitto mosquitto -h`), well past that enforcement point. This matches the connect→subscribe→protocol-error-disconnect sequence logged back on July 26-27 almost exactly.
  - **NOT YET CONFIRMED** — attempted a live packet capture to check the actual SUBSCRIBE packet's identifier bytes, but the 20-second capture window (`sudo timeout 20 tcpdump -i any -A -s 0 'port 1883' -w /tmp/corescope_capture.pcap` on cnjmesh1 — tcpdump had to be installed first via `apt-get install -y tcpdump`) happened to catch only keepalive PINGs, no real CONNECT/SUBSCRIBE cycle.
  - **`docker restart corescope` DONE (July 28, 2026 session, on cnjmesh1).** Restores service short-term as expected for a stopped-retrying client.
  - **Follow-up tcpdump attempt FAILED — needs a fixed command, not yet re-run.** `sudo timeout 60 tcpdump -i any -A -s 0 'port 1883' -w /tmp/corescope_capture.pcap` on cnjmesh1 produced two errors: (1) `WARNING: any: That device doesn't support promiscuous mode` (cosmetic — the `any` pseudo-interface never supports promisc, add `-p` to suppress cleanly) and (2) `/tmp/corescope_capture.pcap: Permission denied` — likely a stale `/tmp/corescope_capture.pcap` from the earlier 20-second attempt still present with mismatched ownership/mode. **Next step:** `sudo rm -f /tmp/corescope_capture.pcap` first, then re-run with `-p`: `sudo timeout 60 tcpdump -p -i any -A -s 0 'port 1883' -w /tmp/corescope_capture.pcap` — ideally timed right after another `docker restart corescope` to actually catch a connect/SUBSCRIBE cycle rather than idle keepalives.
  - **Recommended next session order:** (1) fix + re-run the tcpdump capture (see above) timed right after a `docker restart corescope`, to catch a real connect/subscribe cycle and confirm/rule out the zero-packet-identifier theory with actual evidence; (2) if confirmed, this is very likely NOT fixable on the Mosquitto/config side (it's a CoreScope client-library bug) — the fix would need to be a CoreScope code change or a Mosquitto config workaround if one exists (worth checking if Mosquitto has any strict-compliance opt-out flag, though this wasn't found in prior research).
  - **✅ NEW DATA POINT (July 28, ~2:10 PM): restart alone does NOT durably fix it.** A `docker restart corescope` was done (in a since-transferred chat session). Symptom returned: "No packets from local in 65 min" seen ~65 minutes post-restart. This RULES OUT "client just got stuck once, needed a bump" as the explanation — it's reproducing reliably within about an hour of a clean restart, which is more consistent with a genuine recurring bug (matches the zero-packet-identifier theory's profile: it would recur every time the client attempts to subscribe, not just once). Reinforces that the tcpdump capture (see above, command not yet successfully re-run) is the right next diagnostic — needs to be timed within that first hour after a restart to reliably catch the failure in the act.


  - **What was ruled out:** not a DNS/addressing issue in the simple sense. CoreScope's `local` mqttSource uses `mqtt://172.17.0.1:1883` (the Docker bridge gateway) instead of the LAN IP `10.0.0.181:1883` that the stable cnjmesh3 packet-capture client uses — this looked like the obvious fix (same category as the original 8-day CoreScope outage root cause), but switching CoreScope's config to `10.0.0.181:1883` and restarting made things WORSE, not better: connection attempts climbed to #6 with zero successful connects logged (previously it did eventually connect on the old address, just with instability). **Reverted back to `172.17.0.1:1883`** (backup used: `config.json.bak-20260726-2211`) — do not re-attempt the IP swap without a different theory first.
  - **What the actual failure looks like (on the OLD/current 172.17.0.1 address):** Mosquitto's log shows CoreScope's client connecting successfully (`CONNACK ... (0, 0)` = accepted, auth fine) under a fresh random client ID each time (`auto-XXXXXXXX`), then ~15 seconds later closing with **`disconnected due to protocol error`** — not a timeout, not an auth failure, a protocol-level issue. This repeats continuously with a brand new client ID each cycle. This smells like a bug or version mismatch between CoreScope's Go MQTT client library and this Mosquitto version/config, possibly related to QoS/keepalive negotiation — but this is a guess, not confirmed.
  - **Suggested next steps (not yet done):** (1) check CoreScope's own GitHub issues/changelog for "protocol error" or Mosquitto compatibility reports; (2) check Mosquitto's version (`docker inspect mosquitto --format '{{.Config.Image}}'`) against CoreScope's tested/supported broker versions; (3) try capturing a raw packet trace (`tcpdump` on port 1883 during a connect cycle) to see exactly which MQTT control packet triggers the protocol error; (4) consider whether the `meshcore/#` + `meshcore/+/+/packets` dual-topic subscribe in CoreScope's config is itself malformed in a way Mosquitto rejects only after the first PINGREQ cycle.
  - **Do not confuse this with the July 23 issue** (pingresp-not-received disconnect/reconnect loop) — that was a different symptom (timeout, not protocol error) from before this session's meshomatic config fix; whether they're the same underlying cause or two different bugs is unknown.



- **Audit `whorepeated` / path-lookup scripts for 2-char hex truncation** — KPR2's short path prefix `97` collides with WSMZ997-Fence, so the full `977f` is required to disambiguate. Confirm `/opt/whorepeated/merge_contacts.py` and `path_lookup.py` aren't truncating to 2 hex chars anywhere and misattributing KPR2-relayed packets. (Audit-flagged July 26.)
- **Explicit K2GIA-10 mobile RF-reach test** — CA2RXU firmware doesn't self-gate its own outgoing packets, so aprs.fi only ever shows `TCPIP*, qAC` (internet) and real over-the-air reach is unproven. Until the stuck RX board arrives, confirm reach with a mobile test: take a 433.775 LoRa APRS RX out and see if K2GIA-10 is actually heard, or arrange a cooperating listener. (Independent of the USPS-stuck RX board.)
- **Graywolf PTT device pinning (Digirig stable path)** — point Graywolf at `/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_beb31e2f33c6ef1186b171527a5e3baa-if00-port0` so PTT survives ttyUSB renumbering. Field could NOT be found in the 0.13.13 web UI (config lives in SQLite `/var/lib/graywolf/graywolf.db`). **Approach: (1) ask Graywolf Discord / check handbook for the correct 0.13.13 UI page FIRST, and confirm the app actually honors a by-id symlink; (2) direct SQLite edit is a LAST RESORT only** — the live service writes that DB, the schema is undocumented, and an edit can be overwritten or corrupt config. Do not lead with DB surgery.
- **Whip message-reach test (next APRS session)** — tonight's "did my message get out over the whip" was never cleanly answered because it was tested against Compy/KD2QED-7 in South Jersey (40+ mi, too far for a whip to fairly ack). Re-run it against **KB2EAR** (<1 mi, confirmed iGate KB2EAR-13): send a message, watch for the ACK in the Graywolf thread, and cross-check aprs.fi for the message packet carrying a `qAR,KB2EAR-13` path. That's the clean round-trip confirmation.
- **Is the 2m station digipeating, or only iGating?** iGate is confirmed (qAR paths + IGATED counter). Digipeater is a SEPARATE toggle on Graywolf's Digipeater page and its status is unconfirmed. Check the Digipeater page; if enabling, use fill-in (WIDE1-1 only) for a home whip — full WIDE2-2 keys too much and competes with the Icom for airtime.
- **APRStastic experiment (Meshtastic<->APRS gateway)** — afourney/aprstastic on GitHub. Needs a DEDICATED spare Meshtastic node (NOT CJG1/CJG2 — they're live MQTT feeders), ideally the spare Heltec V4, and probably its own Pi to stay off cnjmesh1's crowded USB bus. Two decisions before building: (1) OK with CNJ mesh node positions appearing on the public aprs.fi map? (2) which node + which Pi. Alpha software (0.0.1aXX) — hobby project, not production.

## Active / Recent (July 22-24, 2026 sessions)

- **Malla data retention not set** — `data_retention_hours` is commented out (defaults to 0/never) in `/opt/stacks/malla/config.yaml`. Database already 624MB and growing forever. Decide on a window (90 days / 2160 hours suggested) and set it.
- **Docker log-rotation cap only applied to Mosquitto** — the other 11 containers on cnjmesh1 still have unbounded logs. `/etc/docker/daemon.json` sets the default for *new* containers, but each existing one needs `docker compose up -d --force-recreate <service>` to actually pick it up.

  **✅ THIS PREDICTED FAILURE ACTUALLY HAPPENED — July 28, 2026 (evening).** SGA reported Malla (`malla.cnjmesh.me`) stuck on "Loading..." indefinitely (Network Nodes + Traceroute both showed 0 entries). Root cause traced through: `mqtt-malla-capture-1`'s own logs showed `OSError: [Errno 28] No space left on device` → checked `df -h` → **cnjmesh1's root filesystem (`/dev/mmcblk0p2`) was 100% full, 0 bytes available.** Found via `sudo find /var/lib/docker/containers/ -name "*-json.log" -exec du -h {} \; | sort -rh`: **`mqtt-filter` container had a 35GB unrotated log file** (by far the dominant space consumer — Malla's own capture log was only 1.1GB, a distant second). This is the exact "leak/backlog cause in one of the containers (Malla, Meshview, **mqtt_filter.py**)" scenario flagged as a suspect months ago in prior session notes — now confirmed, `mqtt-filter` was the real culprit.
  - **Immediate fix applied:** `sudo truncate -s 0 <logpath>` on both the 35GB `mqtt-filter` log and the 1.1GB `mqtt-malla-capture-1` log — safe, doesn't touch the running container, frees space instantly. Disk went from 100% full / 0 available → 43% used / 32GB available immediately after.
  - **Still needed (not yet done):** apply the actual Docker log-rotation limit to `mqtt-filter` specifically (the real offender) via force-recreate, so its log can't silently regrow to 35GB again. Same applies to `mqtt-malla-capture-1` and the remaining ~9 other containers that never got the rotation limit. Correct compose service name for the Malla capture container was NOT `mqtt-malla-capture-1` (that's the container name) — got a "no such service" error using it directly; need to run `docker compose ps --format "table {{.Name}}\t{{.Service}}"` from `/opt/stacks/mqtt` to find the real service name before retrying `--force-recreate`. Same likely applies to `mqtt-filter`'s compose service name — check before using the container name directly.
  - **Worth investigating separately (not started):** WHY is `mqtt-filter` generating 35GB of logs in the first place? That's an enormous volume for what should be a lightweight filtering service — worth checking if it's logging every single message at a verbose level, hitting some error in a tight retry loop, or has a genuine bug. Fixing rotation prevents disk-full recurrence but doesn't address why it's so chatty to begin with.
  - **Reminder for future sessions:** this general failure MODE (a container's unrotated Docker log silently filling the root disk) is now confirmed to have happened at least twice — the original 37GB Mosquitto log that contributed to the board failure months ago, and this 35GB `mqtt-filter` log tonight. Strongly worth just finishing the log-rotation rollout to ALL containers rather than firefighting one at a time as each one happens to hit the ceiling.
- **cnjmesh1 kernel/OS upgrade** — running an older Trixie build than cnjmesh3. Not urgent, whenever convenient: `sudo apt update && sudo apt full-upgrade && sudo reboot`. (Also: do this roughly monthly on all 3 Pis going forward, not just cnjmesh1 — see cnjmesh1-operations.md's maintenance note.)
- **Malla CVE-2026-43980 (stored XSS)** — check if the running image predates the May 30, 2026 patch (`docker inspect mqtt-malla-web-1 --format '{{.Created}}'`), pull/recreate if so.
- **[OPTIONAL] peer-check symmetric debounce / maintenance-mode toggle** — recovery ("back online") currently fires immediately with no debounce, so a peer flapping right at the threshold can still emit down/up alert pairs (bit us mildly during the cnjmesh1 board swap). Options if it ever becomes a nuisance: (a) require N stable-up checks before declaring recovery, or (b) a maintenance toggle (e.g. `touch /opt/peer-check/silence-<ip>`) to mute a peer while deliberately working on it. Low priority — flapping only really happens during planned hardware work.
- **cnjmesh1 recurring WiFi "stuck" issue — root cause still unknown.** Two occurrences (night of July 22-23, morning of July 24) where the interface looks completely healthy (good bitrate/signal, TX counter incrementing, router shows it online, correct ARP on other devices) but zero traffic actually passes, including to the gateway. Fixed both times by forcing a reconnect (full reboot, or `nmcli con down/up`) — but why it happens isn't understood. Worth a lightweight recurring check if it keeps happening (see philosophy note in cnjmesh1-operations.md re: not over-building this).
- **Mosquitto log-fill rate — genuinely unresolved, don't trust the "slow accumulation" explanation.** Charles reports the disk filled to 100% again overnight after being cleared once — that's inconsistent with the ~2KB/30sec growth rate actually measured. Needs real sustained monitoring next time it happens, not a single spot-check.
- **Stale Fing Agent alerts** — Fing is alerting on the OLD (dead) cnjmesh1 board's MAC (`88:A2:9E:3E:0E:7E`), not the new board's. Deactivate/delete that old agent entry in the Fing app. Possible wrinkle: timing of a July 24 alert suggests Fing Agent software might still be a *live process* on the new board reporting under the old ID — worth checking with `ps aux | grep -i fing` before assuming it's purely stale/coincidental.
- **Fing Agent for the NEW board** — if still wanted, install/activate fresh (will register under the new correct MAC).
- **rename "APRS 2m (Graywolf)" → "Graywolf APRS 2M"** in peer-check's SERVICES config on cnjmesh2 and cnjmesh3 (Charles's preferred wording, cosmetic only).
- **cnjmesh1's own peer-check deployment** — confirmed NOT installed on cnjmesh1 (July 26). Only cnjmesh2 + cnjmesh3 run peer-check. cnjmesh1-down IS still detected (both peers watch it, plus UptimeRobot), but cnjmesh2/3 are each watched by only ONE peer instead of two — minor redundancy gap (a cnjmesh2 outage goes unreported only if cnjmesh3 is also down at that moment). To close: deploy peer-check on cnjmesh1 with PEERS=Node 2 + Node 3, NODE_LABEL=Node 1, and DOWN_THRESHOLD=12 to match the others. Small new install, not urgent.
- **USB drive for swap (optional, only if RAM pressure recurs)** — Charles is looking for an old spare thumb drive to test rpi-swap's file-based/hybrid swap mode as a lower-risk alternative to pushing zram size further. Not urgent, not needed unless the RAM pressure issue comes back.
- **Second RX-only ESP32 LoRa board** — ordered, in transit. Needed because K2GIA-10's iGate firmware doesn't self-gate its own outgoing messages to APRS-IS. **Also on order/in transit (as of July 27): 433MHz antennas for LoRa APRS, and cases for the LoRa APRS nodes** — once all three arrive, this is ready for final assembly/deployment.

## Carried over from mid-July sessions (status uncertain — verify before assuming still open)

- **CJG1 (Heltec V4) WiFi flapping** — was still actively flapping after a Mode change that fixed CJG2. Next test ideas noted: power supply/cable check, physical position, router channel (Auto → fixed 1/6/11).
- **Radio tuning (KPR1→ now N/A since retired, KPR2, Observer)** — apply the Capital District Mesh whitepaper §9.4.2 txdelay/rxdelay tuning. Neighbor counts never gathered, nothing started.
- **MeshCore regioning talking points** — prepared but never actually brought back to the NY/NE Mesh Discord.
- **Meshview coverage regression since July 21 Pi swap — confirmed RF-side, not bridging.** Used to see NYC/distant nodes (Rockefeller Center, Mt Kemble, etc.) regularly on meshview.cnjmesh.me; now rarely. Confirmed via comparison with MTX1's map (sbnj.meshview.comfx.com, ~1 mile away) that those distant nodes are RF-connected (neighbor/traceroute lines), not MQTT-bridged dots — so the gap is in what my own feeders (CJG1/CJG2) hear vs. before, not a bridge issue on the Meshview side. CJG1/CJG2 WiFi itself was confirmed NOT flapping (only phone↔node app connection flapped in the past — corrected assumption). **Corroborating evidence found same night: Malla's Gateway Diversity metric dropped from "much higher" historically to 1** — meaning almost all previously-diverse gateway sources (beyond my own local feeder) have stopped arriving at the broker. This points at a dead mosquitto bridge stanza or upstream broker outage rather than a feeder RF problem. **Next step:** check bridge connection status and configured stanzas: `docker logs mosquitto --tail 100 | grep -iE "bridge|connecting|connected|disconnect"` and `grep -iE "connection|address|topic|bridge" /opt/stacks/mqtt/config/mosquitto.conf` on cnjmesh1. Also verify which single gateway is the surviving "1" and confirm Malla's MQTT source didn't narrow after a restart.
- **KPN6 (roof-antenna node) MQTT is pre-configured for cnjmesh1 (10.0.0.181, user meshdev) but currently disabled (module toggle off).** Decision made: **leave it off** — Charles wants KPN6 to stay pure-RF, no internet uplink, even though enabling it (uplink-only, without touching downlink) would likely improve Meshview's distant-node coverage. Channels 3-7 (CentralNJ, CNJ-MQTT, SJMesh, CNJTest, CentNJ-MQTT) have MQTT downlink enabled too (MQTT→RF), which is the more RF-philosophy-relevant setting if this is ever revisited. Open sub-question, not yet answered: was KPN6 ever an active feeder during the period when more distant nodes were visible? If yes, its being turned off (separate from the Pi swap) may be the real explanation for reduced coverage, independent of the Malla bridge finding above.
- **Rotate `meshuser`/`meshdev` MQTT credentials** — flagged as overdue multiple times since mid-July (broker is public over WSS). Still appears unrotated.
- **Send the drafted Tilly outreach message** (LetsMesh/observer invite) — was blocked on credential rotation above; unclear if ever sent.
- **[MONITOR idea] Per-source freshness watchdog for CoreScope.** The meshomatic outage went unnoticed for ~64 h because nothing alerted on a stale *source*. Consider a watchdog (cnjmesh1, same pattern as the meshcore-mqtt-bridge + CoreScope ingest-stall watchdogs) that checks each CoreScope MQTT source's "last packet" age and pings #cnjmesh Discord if any source (local, meshomatic) goes stale past a threshold. CoreScope already surfaces this on the Observers page and via the in-app banner — the watchdog would just push it to Discord so it's not dependent on eyeballing the UI.
- **LetsMesh map discrepancy** — CNJ packets clearly flowing on the Packets page but node not appearing on the map itself. Never resolved, not investigated further.
- **KB2EAR-2 not appearing in CNJ packet feed** despite being ~772m away — flagged as odd, not investigated.
- **K2GIA-10 physical relocation upstairs** for antenna height — decided, not yet done (unrelated to any Pi migration, it's WiFi-based).
- **Tinkering project (explicitly low priority):** MeshCore ↔ Discord bidirectional bridge test, via MeshCoreDiscordBridge (Hude06).
- **mr-tbot's mesh-api** — flagged as a reference pointer for future cross-mesh bridging, never actually evaluated.

## Older items, likely stale or superseded — sanity-check before acting on any of these

*(These are from the July 13 session and predate several major changes — cnjmesh3's full setup, the KPR1 retirement, and K2GIA-10's arrival all happened since. Listed here only so nothing's silently lost; several are probably already done or no longer relevant.)*

- **[SOMEDAY, after software/config todos are closed out] Physical workshop organization.** Charles wants to get the physical workshop organized — cables, boards, adapters, cases currently scattered vs. a real system (labeling scheme, parts bins, inventory sheet). Explicitly deferred until after the current CNJ Mesh software/infrastructure todo list is closed out (per July 27, 2026 session) — logged here specifically so it isn't forgotten, per Charles's own request to "keep me honest."

- Explore deeper LetsMesh.net integration (see `docs/letsmesh-and-ozneteast-notes.md`)
- **Cross-mesh bridge with Tilly/LVMesh — UPDATE July 27, 2026 (afternoon): Tilly built a real raw packet bridge mode, reversing the earlier "not possible" finding above.** He forked/extended `meshcore-mqtt` at `https://github.com/Tilton53/meshcore-mqtt` (see `README.md` for full docs) and added a `packet_bridge` config block that solves every concern from the earlier investigation:
  - Genuine loop prevention via `dedup_ttl_ms` + a per-instance `dedup_db` (packet hash tracking, not just topic naming)
  - Hop-limited via `max_bridge_hops` so even multi-link chains can't loop forever
  - `tx_delay_min_ms`/`tx_delay_max_ms` (his config: 3000–5000ms) intentionally delays bridged retransmission so a faster native RF repeater path wins and the bridge copy gets deduped as redundant — bridge is a fallback, not competing with real hops
  - Behaves like an actual repeater retransmission, not a new packet under your own node identity — addresses the earlier "identity spoofing" concern
  - Observer/analytics functionality (the old visibility-only approach) is unchanged/unaffected — this is additive

  **Tilly's config (his side, "endpoint a"):**
  ```yaml
  packet_bridge:
    enabled: true
    link_id: backhaul-1
    endpoint_id: a
    peer_ids: [b]
    envelope_ttl_ms: 30000
    dedup_ttl_ms: 120000
    dedup_db: packet-bridge-a.sqlite3
    max_queue: 128
    max_bridge_hops: 2
    transmit_priority: 0
    tx_delay_min_ms: 3000
    tx_delay_max_ms: 5000
  ```

  **Mechanism clarification from Tilly (2:28 PM):** this does direct raw packet transmission between the two bridged nodes/devices themselves — NOT injection into the wider mesh directly. His suggestion: set the bridge node's own TX power LOW, so the effect is: bridge node receives via MQTT → transmits at low power → your actual repeater (KPR2/etc.) hears that low-power transmission locally and rebroadcasts it for real at normal power. Framed by Tilly as "an MQTT replacement for a repeater-to-repeater RF link" specifically for cases where two repeaters can't hear each other directly over RF — i.e. this is meant to patch a *specific missing RF link between two repeaters that should logically connect*, not a general internet-wide relay. Good conceptual model to keep in mind when configuring TX power on whichever device ends up running the CNJ-side bridge.

  **Strategic framing from Tilly (2:29 PM):** he sees this as a temporary stopgap for connecting separated mesh "islands" across the state while real RF repeater links get filled in over time — not a permanent replacement for RF. Notably self-obsoleting by design: because bridged packets always carry the tx_delay, once a real (faster) RF path exists between two areas, the mesh will naturally prefer that lower-latency native link over the bridge without anyone needing to manually retire the bridge config.

  **Confirmed from full README read (July 27, 2026):**
  - **✅ CRITICAL REQUIREMENT — RESOLVED July 27, 2026 (Opus session): KPR2 firmware CONFIRMED to support command 65.** KPR2's firmware is **`v1.16.0-07a3ca9` (Build: 06-Jun-2026)**. The raw-packet capability (`CMD_SEND_RAW_PACKET`, MeshCore PR #2543) was introduced in **v1.15.0** (released 2026-04-19); KPR2 is one full minor version newer, so command 65 is supported. **The firmware prerequisite for Tilly's packet_bridge is met.** How this was checked (for future reference — took several wrong turns first): the version comes from the repeater's serial text CLI, NOT the companion binary API. Steps that worked, all on cnjmesh3: (1) `docker stop meshcore-mqtt-bridge` to free `/dev/ttyACM1`; (2) `sudo apt-get install -y pipx && pipx install meshcore-cli`; (3) `~/.local/bin/meshcli -r -s /dev/ttyACM1 ver` — the **`-r` flag is REQUIRED** (repeater serial mode); without it meshcli tries companion-API mode and fails with "Are you sure your node is a serial companion?". Note also: plain `picocom`/raw-terminal `ver` returns "Unknown command" because the raw text needs the meshcli repeater-mode framing; and `infos` is a companion-mode command, not repeater — use `ver`/`board`/`role` for repeaters. **Remember to `docker start meshcore-mqtt-bridge` when done reading, or KPR2's normal MQTT feed stays down.**

  - Topic structure confirmed exactly: endpoint `a` (Tilly) publishes to `meshcore/bridge/v1/backhaul-1/a/tx`; endpoint `b` (CNJ) subscribes to that exact topic and publishes to its own `meshcore/bridge/v1/backhaul-1/b/tx`.
  - Bridge messages always force `QoS 1` and `retain=False` internally, regardless of the instance's general MQTT QoS/retain settings — not a configurable choice.
  - Confirmed stronger than Tilly's chat summary: *"Native RF arrival during delay cancels MQTT injection"* — if the real RF packet arrives before the jitter window (tx_delay) expires, the MQTT-injected copy is cancelled outright, not merely deduped after transmission.
  - This is a genuinely separate code path from the existing bridge's normal event/command topics (`meshcore/message/...`, `meshcore/command/...`) — packet_bridge is additive, doesn't change or risk the existing working setup.

  **✅ LOCAL SUBSCRIBE BUG RESOLVED July 28, 2026 — root cause was PRE-FIX CODE, not a config/duplicate-container issue.** Tilly pushed a fix (his repo `83d5316 → 4f25e5f`) adding a `topic_root` field to packet_bridge — his note: *"added a bridge_topic_root because if it used the main topic both radios would try to do the companion commands."* Last night's build predated this, which is exactly why the bridge-subscribe silently never fired. Fix sequence that WORKED (all on cnjmesh3): (1) `cd ~/meshcore-mqtt-tilly && git pull` to get his fix; (2) confirmed the new env var name from his updated `.env.docker.example`: **`PACKET_BRIDGE_TOPIC_ROOT=meshcore/bridge`** (note: full path `meshcore/bridge`, not bare `bridge`); (3) `docker build -t meshcore-mqtt:bridge .` to rebuild from fixed code (the running image was stale — rebuild is REQUIRED after a git pull, the container doesn't auto-pick-up source changes); (4) recreated container adding `-e PACKET_BRIDGE_TOPIC_ROOT=meshcore/bridge`, plus a persistent dedup volume `-v ~/meshcore-bridge-data:/data` with `PACKET_BRIDGE_DEDUP_DB=/data/packet-bridge-b.sqlite3` (fixes the ephemeral-db issue), and `LOG_LEVEL=DEBUG`. Verified live: logs now show `Raw packet bridge enabled: publishing local packets to meshcore/bridge/v1/backhaul-1/b/tx; subscribing to ['meshcore/bridge/v1/backhaul-1/a/tx']`, client ID is correctly `meshcore-mqtt-backhaul-1-b` (not random suffix), and `Subscribed to bridge topic: meshcore/bridge/v1/backhaul-1/a/tx` fires. **CNJ side (endpoint b) is now fully built, configured, and subscribed.** The queue=1000 red herring and duplicate-container theory from last night were both wrong — it was simply pre-fix code.

  **⚠️ STILL BLOCKING end-to-end (the remaining real blocker): shared broker reachability — see below.** Tilly (endpoint a) still cannot reach CNJ's broker (`mqtt.cnjmesh.me`) from outside because it's Cloudflare-tunnel-only (WSS, not raw TCP 1883). Both endpoints must share a reachable broker. Until that's solved, CNJ's side is correctly listening but there's nothing on `a/tx` to receive.



  **DONE this session:**
  1. KPR2 firmware confirmed `v1.16.0-07a3ca9` (06-Jun-2026) → supports command 65 (see resolved item above). Firmware prereq met.
  2. Built Tilly's fork into a NEW local image, WITHOUT touching the working one. On cnjmesh3: `cd ~ && git clone https://github.com/Tilton53/meshcore-mqtt.git meshcore-mqtt-tilly && cd meshcore-mqtt-tilly && docker build -t meshcore-mqtt:bridge .` — build succeeded. Confirmed the fork contains real packet_bridge code (`packet_bridge.py` module + integration in mqtt_worker.py, bridge_coordinator.py, config.py, main.py).
  3. Recreated the `meshcore-mqtt-bridge` container from the new `meshcore-mqtt:bridge` image, preserving ALL existing env vars and ADDING the packet_bridge block as env vars. Full working `docker run` is captured below. Endpoint=`b`, peer=`a`, link=`backhaul-1`, dedup_db=`packet-bridge-b.sqlite3`, all timing values matched to Tilly's (envelope_ttl 30000, dedup_ttl 120000, max_hops 2, tx_delay 3000–5000).
  4. **ROLLBACK path proven:** the old image `meshcore-mqtt:local` is untouched and still present. To revert to the pre-bridge state, re-run the container with `meshcore-mqtt:local` and drop all `-e PACKET_BRIDGE_*` args. (Full rollback command was worked out this session.)

  **CONFIRMED WORKING after deploy:**
  - Container comes up healthy on the new image. Serial to KPR2 (`/dev/ttyACM1`) connects, MQTT connects, KPR2's normal packet capture + status/event publishing all flow normally (verified live in mosquitto log: `meshcore/EWR/.../packets` streaming, `meshcore/status` + `meshcore/events/connection` publishing).
  - Config loads perfectly: `docker exec meshcore-mqtt-bridge python -c "from meshcore_mqtt.config import Config; c=Config.from_env(); print(c.packet_bridge)"` returns `enabled=True endpoint_id='b' peer_ids=['a']` etc. Validation passes. Instantiating a worker by hand (`MQTTWorker(Config.from_env())`) builds `_bridge_enabled=True` and `_bridge_topics={'meshcore/bridge/v1/backhaul-1/a/tx': 'a'}` correctly.

  **⚠️ OPEN BUG — packet_bridge NOT active in the actual running process (this is the thing to fix next):**
  - The `Subscribed to bridge topic:` log line (mqtt_worker.py ~line 767, fires in the on_connect callback right after the `meshcore/command/+` subscribe) NEVER appears in the running container's logs, even after a clean restart. So the live process is NOT subscribing to `meshcore/bridge/v1/backhaul-1/a/tx` — meaning it would not receive Tilly's packets.
  - Corroborating evidence: in mosquitto's log the bridge client connects as **`meshcore-mqtt-8da2a76f`** (random-suffix client ID) — NOT the `meshcore-mqtt-backhaul-1-b` bridge-naming pattern that mqtt_worker.py lines 211-212 construct when `_bridge_enabled` is true. So the *running* process built its MQTT client with bridge DISABLED, even though a fresh `Config.from_env()` in the same container returns bridge ENABLED.
  - The contradiction (config-loads-enabled vs process-ran-disabled) is NOT yet explained. Ruled out this session: env vars ARE present in the container (`PACKET_BRIDGE_ENABLED=true`, `PACKET_BRIDGE_PEER_IDS=a` confirmed via `docker exec ... printenv`-style check); launch cmd IS `python -m meshcore_mqtt.main --env` (confirmed via `/proc/1/cmdline`, no stray `--config-file`); no config file present in `/app`; installed package source matches the cloned source (`inspect.getsource` matched); `from_env()` path in main.py is clean (`elif env: config = Config.from_env()`, no mutation). A queue-size "1000 vs 128" lead was a RED HERRING (the 1000 was the MESHCORE component's queue in the status line, not the MQTT bridge inbox — do not chase that again).
  - **NEXT STEP to try:** the divergence means the running process's Config differs from a fresh `from_env()` despite identical inputs. Prime suspects not yet checked: (a) is there a stale `meshcore-mqtt-8da2a76f` client / an OLD container instance still running alongside the new one? `docker ps -a | grep meshcore` to check for duplicates — the random client ID pattern is suspicious and might be the OLD `:local` container that wasn't fully removed, still holding the feed while the new one's bridge half is what's silent. (b) Add `LOG_LEVEL=DEBUG` to the run and restart to see if on_connect logs anything about bridge setup being skipped. (c) Check whether the on_connect callback in the running mqtt_worker actually reaches the bridge-subscribe loop or returns early — add a temporary debug print. Start with (a); it's the cheapest and the random client ID strongly hints at a duplicate/stale container.

  **⚠️ SECOND BLOCKER (surfaced 6:44 PM July 27 via Tilly) — shared broker reachability. This blocks the whole bridge regardless of the local subscribe bug.**
  - Tilly tried `mosquitto_sub -h mqtt.cnjmesh.net ...` (note: he typed `.net`, actual is `mqtt.cnjmesh.me`) and got **"Unable to connect (Lookup error)"**. Root issue: CNJ's Mosquitto broker is exposed ONLY via Cloudflare Tunnel, which proxies HTTPS/WSS — NOT raw TCP on 1883. A plain TCP `mosquitto_sub`/bridge client from outside cannot reach it.
  - packet_bridge requires BOTH endpoints (CNJ `b` and LVMesh `a`) to connect to a SHARED broker. As currently exposed, Tilly cannot reach CNJ's broker at all → bridge can't complete end-to-end even after the local subscribe bug is fixed.
  - **Options to resolve (decide with Tilly):** (a) expose CNJ's broker over real TCP — Cloudflare Spectrum (paid), a direct port-forward + DNS, or a WSS listener the bridge client can use; (b) put both endpoints on a private overlay network (Tailscale/WireGuard) and point both bridges at a broker IP on that network; (c) use a DIFFERENT shared broker both can already reach — Tilly's broker, or a neutral third-party MeshCore broker. Option (b) or (c) is likely least friction. Note the meshcore-mqtt README supports TLS/WSS MQTT (`MQTT_TLS_ENABLED`, port 443) — if CNJ's Cloudflare tunnel can expose a WSS MQTT endpoint, the bridge could potentially connect that way, worth investigating.
  - **✅ LIKELY RESOLUTION offered by Tilly (July 28, ~12:52 PM):** he has an AWS setup already running and offered it as the shared broker — **`mqtt.aws.tillyandthefish.com`** (also `https://corescope.aws.tillyandthefish.com/` for his CoreScope instance). Costs him ~$3/month, already pulling national US data. Charles said he'd try connecting to it "this evening" (July 28). Connection details Tilly provided: **port 1883, username `meshdev`, password `[REDACTED - broker password, scrubbed Aug 30 2026]`** (same credential pair as CNJ's own local broker — this is the well-known Meshtastic public-broker default, not a unique secret on either side). **This is almost certainly the fastest path to a working end-to-end bridge test** — skip fixing CNJ's own Mosquitto WS listener bug entirely for now; just repoint the CNJ bridge container's `MQTT_BROKER` env var at `mqtt.aws.tillyandthefish.com`. The CNJ-side Mosquitto WS bug (documented above) still needs fixing eventually for CNJ's OWN infra but is NO LONGER a blocker for getting the packet_bridge itself working.

  - **⚠️ DECIDED July 28 (afternoon): use KPR1 as the dedicated packet_bridge radio, NOT KPR2. Do not repurpose or touch KPR2's config for this project.** Realization mid-session: pointing the existing `meshcore-mqtt-bridge` container (currently bound to KPR2 on cnjmesh3) at Tilly's remote AWS broker would mean KPR2 stops publishing to CNJ's own local broker for the duration — i.e. Malla/Meshview/CoreScope's KPR2 feed goes quiet while bridge-testing. Charles does NOT want this: KPR2 is CNJ's main repeater and its local reporting is exactly the working setup he doesn't want disrupted for this side project.
    - **The fix: reconnect KPR1** (Heltec V3, pubkey prefix `0a`, previously retired — see `cnjmesh1-operations.md` device table and `session-log.md` retirement entries from the July 2026 board-failure recovery) as a SEPARATE, DEDICATED device just for packet_bridge duty. KPR1 was retired specifically because Charles didn't want two full competing repeaters on the mesh — using it purely as a bridge endpoint (not as a real repeater broadcasting/relaying independently) sidesteps that original concern entirely, since Tilly's design already calls for low TX power / non-competing behavior on bridge radios.
    - **✅ (1) & (2) DONE July 28, 2026 evening.** KPR1 physically reconnected on cnjmesh1 (direct Pi USB2 port, NOT the powered hub — deliberately avoided per its July 24 failure history) at `/dev/ttyUSB3` (CP2102, Heltec V3). `pipx`/`meshcore-cli` freshly installed on cnjmesh1. `meshcli -r -s /dev/ttyUSB3 ver` → **v1.16.0-07a3ca9 (Build: 06-Jun-2026)** — same build as KPR2, confirms command 65 (`CMD_SEND_RAW_PACKET`) is supported.
    - **✅ (3) DONE July 28, 2026 evening — CNJ endpoint b is FULLY LIVE on Tilly's broker.** New dedicated container `meshcore-mqtt-kpr1-bridge` running on cnjmesh1, bound to KPR1 on `/dev/ttyUSB3`, image `meshcore-mqtt:bridge` (built fresh on cnjmesh1 from Tilly's fork this session). Pointed at `MQTT_BROKER=mqtt.aws.tillyandthefish.com:1883` (user meshdev/[REDACTED - broker password, scrubbed Aug 30 2026]). KPR2's existing `meshcore-mqtt-bridge` container left completely untouched on `10.0.0.181`. Verified live: `MQTT: connected` + PUBACKs to Tilly's broker; serial connected to KPR1; `Raw packet bridge enabled: publishing local packets to meshcore/bridge/v1/backhaul-1/b/tx; subscribing to ['meshcore/bridge/v1/backhaul-1/a/tx']`; `Subscribed to bridge topic: meshcore/bridge/v1/backhaul-1/a/tx` fired. **BOTH prior blockers now resolved** — the topic_root subscribe bug (fixed via Tilly's patch) AND shared-broker reachability (sidestepped by using Tilly's AWS broker instead of CNJ's Cloudflare-only WSS). The full working `docker run` is captured in the code block below (updated for KPR1).
      - Deploy gotcha hit + fixed: first start crash-looped on `unable to open database file` — the `-v ~/meshcore-kpr1-bridge-data:/data` host dir was root-owned but the container runs as uid 1000. Fixed with `sudo chown -R 1000:1000 ~/meshcore-kpr1-bridge-data` then `docker restart`. (Same fix will apply if this volume is ever recreated.)
    - **⚠️ NEW BLOCKER found July 28-29, 2026 (late session) — ZERO packets have crossed the bridge either direction since it went live.** Full-session log grep shows only the one initial `b/tx` announcement + one subscribe — no actual bridged packet data ever, on either topic. Tilly confirmed on his end too (checked his broker's retained values, saw only the initial connection message, no tx traffic).
    - **Root cause identified: KPR1's serial link is flapping continuously.** `MeshCore connection appears stale` fires on a repeating ~3.5 min cycle (confirmed via `RX_LOG_DATA` re-subscribe timestamps: 23:40, 23:44, 23:48, 23:51, 23:55, 23:58, 00:02, 00:05, 00:09, 00:12, 00:16, 00:19...), each time disconnecting and reconnecting (`Waiting 1s before MeshCore reconnection`). MQTT side shows `disconnected` in the same windows too, but that's downstream fallout from the same stale-detection logic, not a separate broker/MQTT problem (PUBACKs still flow fine elsewhere). **This is the SAME failure signature already documented for KPR2 in the July 27 evening entry above** ("KPR2's serial connection itself is cycling... stale→disconnected→recovery→reconnected cycle") — so this looks like a systemic issue with this meshcore-mqtt client's serial-stale-detection logic, not specific to KPR1's hardware/antenna.
    - **Theory, NOT yet tested:** the connection may only be "live" for ~30-90 sec per cycle before going stale — possibly too narrow a window to reliably catch a real incoming RF packet and fire a genuine `RX_LOG_DATA` receive (vs. the resubscribe-only churn observed so far). `MESHCORE_TIMEOUT` env var is currently `30` — untested whether raising it reduces/stops the stale-flagging. **Next step: try bumping `MESHCORE_TIMEOUT` higher (e.g. 60-120) on the KPR1 container and watch whether the stale/reconnect cycle slows or stops.**
    - **❌ MESHCORE_TIMEOUT is NOT the real lever — RULED OUT July 29, 2026 (~00:50 AM).** Tested two values: `120` → first stale event at ~11-12 min after restart. `300` → first stale event at 00:39:24 start → 00:49:33 stale = **~10 min 9 sec**, essentially IDENTICAL timing to the `120` run despite a 2.5x higher timeout value. This rules out MESHCORE_TIMEOUT as the actual cause — something else is capping the connection around the 10-12 min mark regardless of this setting. **Do NOT keep raising this value further; it's not the lever.** Current container still running with `MESHCORE_TIMEOUT=300` (harmless to leave as-is, just not the fix).
    - **✅ REAL ROOT CAUSE FOUND July 29, 2026 (~01:00 AM) — source-code confirmed, not a guess.** Traced the exact trigger in `~/meshcore-mqtt-tilly/meshcore_mqtt/meshcore_worker.py`:
      - Line 738: `if healthy and self._is_stale(timeout_seconds=180):` — **the 180-second threshold is HARDCODED as a literal argument**, completely ignoring `MESHCORE_TIMEOUT`/env config. This is WHY raising the env var from 30→120→300 had no effect on timing — it was never wired to this check at all. **MESHCORE_TIMEOUT env var only affects something else (unconfirmed what) — NOT the staleness detection that's causing the flapping.**
      - `_is_stale()` (line 1334) itself: `return time.time() - self._last_activity > timeout_seconds` — straightforward, checks time since `_last_activity` was last touched.
      - `_last_activity` gets updated in 4 places: on connect (line 299), inside `update_activity()` calls after successful commands (lines 661/664), after auto-fetch restart (line 825), and one more (line 1205, not yet inspected). **None of these are a simple periodic heartbeat** — they're event-driven (connect, command success, auto-fetch restart).
      - **The mismatch not yet explained:** if `_last_activity` were ONLY set at connect, staleness should trip in exactly 180 sec every time — but observed real-world timing was ~10-12 min both times (~600-720 sec). This means something IS calling `update_activity()` a few times after connect (resetting the 180s clock), then stops — and THAT stopping point, not the 180s constant itself, is the actual thing to find. Line 1205's caller was not yet inspected — **next step, check what's around line 1195-1210** to see the 4th activity-update trigger, which may be the periodic one that eventually stops firing.
    - **✅ ROOT CAUSE FULLY IDENTIFIED July 29, 2026 (~01:10 AM) — line 1205 is `_on_meshcore_event()`, fires on EVERY MeshCore event (CONNECTED, ADVERTISEMENT, RX_LOG_DATA, etc.), and calls `update_activity()` first thing.** This means the 180s stale clock resets every time KPR1 produces ANY event. **The real conclusion: this is NOT a software/container/timeout bug at all — KPR1 genuinely stops emitting any MeshCore events (no self-advertisements, no RX activity, nothing) after roughly 10-12 minutes of being connected**, and 180 sec after its last real event, the stale check correctly fires.
    - **Practical implication: stop tuning MESHCORE_TIMEOUT env var — confirmed disconnected from this bug AND the real cause is elsewhere.** The actual question going forward is **why does KPR1 stop producing any events after ~10 min** — candidates: (a) the known-compromised/garage antenna genuinely isn't hearing/generating enough RF activity to keep periodic self-advertisements flowing (MeshCore repeaters typically self-advertise on an interval — worth checking KPR1's own advertise-interval setting), (b) a KPR1-side firmware/radio hang after some minutes of runtime (same firmware v1.16.0-07a3ca9 as KPR2, which has its own separately-documented, still-unresolved serial staleness bug — increasingly looks like a firmware-level issue shared by both radios rather than two coincidental bugs), (c) the meshcore-cli/serial library itself failing to receive/relay events after some idle period even though the physical serial port stays open.
    - **✅ KPR1 confirmed FULLY ALIVE via direct serial CLI July 29, 2026 (~01:15 AM), independent of the Docker bridge.** With `meshcore-mqtt-kpr1-bridge` stopped (port freed), ran `meshcli -r -s /dev/ttyUSB3 ver` → responded instantly (`v1.16.0-07a3ca9`). Then `meshcli -r -s /dev/ttyUSB3 advert` → `OK - Advert sent`, confirming KPR1's radio can transmit on-demand right now, no issue with the hardware/antenna itself in terms of basic function.
    - **Self-advertise interval RULED OUT as the ~10-12 min trigger, per MeshCore's own docs (github.com/meshcore-dev/MeshCore):** default repeater self-advertise interval is **240 minutes (4 hours)**, far longer than the observed ~10-12 min staleness window. So it's NOT self-advertising traffic keeping `_on_meshcore_event()` fed early on. **Still open: what IS generating the events that keep `update_activity()` firing for the first ~10-12 min, and why does it stop?** Candidates not yet checked: real overheard neighbor/mesh traffic (would stop if nothing else is transmitting nearby — consistent with a garage-antenna low-RF-activity environment), or some internal meshcore-cli/library polling behavior unrelated to actual radio activity.
    - **Command reference confirmed this session (via official MeshCore CLI docs):** `get advert.interval` reads current interval (minutes); `set advert.interval <minutes>` sets it (rounds down to nearest even number, 60-240 range per one source). Not yet run against KPR1 — worth checking to see its actual configured value, though this is now a secondary check since 240min default rules out advertising as the cause regardless of value (any real value would be >>12 min).
    - **✅ ANTENNA/RF THEORY DEFINITIVELY RULED OUT July 29, 2026 (~01:20 AM) — KPR1 has real, active RF traffic.** `get advert.interval` → 60 min (also rules out self-advertising as the ~10-12min trigger — far too infrequent). `neighbors` → one confirmed neighbor `60EEDD01` (matches documented KB2EAR-2, pubkey prefix `60`) at SNR 3.25. `stats-radio` → noise_floor -103, last_rssi -106, tx_air_secs 46, rx_air_secs 72 (real TX/RX airtime accumulated). `stats-packets` → **recv: 224, sent: 143, flood_rx: 222, recv_errors: only 8** — KPR1 is genuinely busy and actively hearing/relaying real mesh traffic, NOT starved for RF. The garage/compromised-antenna theory is dead — this radio works fine.
    - **CONCLUSION (evidence-based, NOT a confirmed external bug report — web-searched, no matching GitHub issue found on Tilton53/meshcore-mqtt or upstream ipnet-mesh/meshcore-mqtt): the disconnects are NOT explained by KPR1 hardware/antenna/RF** — the radio keeps genuinely receiving packets (224 recv) the whole time. What's actually confirmed, first-hand, from our own logs and source code tonight: `_on_meshcore_event()` (which calls `update_activity()`) is not being triggered often enough to keep the 180s stale-timeout in `meshcore_worker.py:738` from tripping, DESPITE real RX activity continuing. Whether that's a defect in this specific client's event-forwarding path, a serial buffering/library issue, or something else entirely has NOT been isolated — this needs actual runtime debugging (e.g. temporary logging inside `_on_meshcore_event` to see exactly what events DO fire and when they stop) to go from "unexplained" to "root-caused." **Same open question likely applies to KPR2's separately-documented staleness issue (July 27 evening entry above) since both run identical client code — worth testing together once isolated, not yet confirmed to be the same cause.**
    - **✅✅ ACTUAL ROOT CAUSE FOUND July 29, 2026 (~01:30 AM) — MODE MISMATCH, sourced from Tilly's own README, not a guess.** Log evidence: the bridge NEVER dispatches `RX_LOG_DATA` — only `EventType.CONNECTED`, once per ~10min reconnect cycle (grep of full container log confirmed zero RX_LOG_DATA dispatches ever). With no RX events reaching the library, nothing calls `update_activity()`, so the 180s stale check trips ~180s after each CONNECTED and forces a reconnect. That's the complete mechanism for the flapping.
      - **WHY no RX_LOG_DATA: KPR1 is running as a REPEATER, but Tilly's packet_bridge requires a COMPANION radio.** Tilly's README (§"Two-radio raw packet bridge") states plainly: *"Each instance needs one USB companion radio."* The `RX_LOG_DATA` event the bridge depends on is emitted by **companion-mode** firmware over the companion serial API. A repeater does NOT emit RX_LOG_DATA to the library — it exposes a raw text CLI instead (which is why KPR1 answers `-r` repeater commands like `ver`/`advert`/`neighbors`, and why the companion command `infos` returned "Unknown command"). 
      - **The `log start` attempt was a DEAD END (correctly ruled out):** `log start` toggles the repeater's *internal* packet-logging (the `log` serial-dump command) — completely different from the companion `RX_LOG_DATA` event stream. It had no effect on the flapping, as observed. Do not re-try this.
    - **DECISION NEEDED next session — how to reconcile the mode mismatch (NOT yet resolved):** the packet_bridge fundamentally wants a companion radio, but KPR1 was chosen specifically to be a low-power bridge radio and KPR2 is the real repeater. Two paths to investigate:
      1. **✅ CHECKED July 29, 2026 (~01:30 AM) — KPR2 shows the IDENTICAL pattern: only CONNECTED dispatched, ZERO RX_LOG_DATA, same flapping (KPR2 cycles every ~3.5 min: 01:08/01:11/01:15/01:19/01:22/01:26/01:29).** This CONFIRMS the mode mismatch is universal — KPR2 is also a repeater, also emits no RX_LOG_DATA, also can't feed the packet_bridge. **Important correction to a prior assumption: KPR2's bridge was NEVER actually moving raw packets.** Whatever it appeared to do (status/event/packet-status publishing to the local broker for Malla/Meshview/CoreScope) did NOT include the packet_bridge raw-packet path — that path has never fired on either radio. This ALSO explains KPR2's separately-documented July 27 staleness issue: same root cause (no RX_LOG_DATA → nothing calls update_activity → 180s stale trip). **There is NO working pattern to copy — both radios are repeaters, packet_bridge needs a companion. This is the confirmed universal blocker.**
      2. **CORRECTION: "need a companion radio" was WRONG — repeaters CAN emit RX packet data.** Per MeshCore's official CLI reference (deepwiki agessaman/MeshCore): `log start` = "Begins writing RX metadata to /packet_log" and IS a repeater command. So the companion-vs-repeater theory is dead; repeaters can do this via `log start`. Do not reflash anything based on the mode-mismatch idea.
      3. **BUT `log start` did NOT actually produce RX_LOG_DATA events to the bridge — RULED OUT July 29, 2026 (~01:45 AM) with a clean test.** Ran `log start` on KPR1 (returned "logging on"), restarted the bridge, let it soak a full 10 min, then grepped for `Received RX_LOG_DATA|RX_LOG_DATA packet|Dispatching event.*RX_LOG` → **completely empty.** So enabling repeater packet logging via `log start` does NOT translate into the `RX_LOG_DATA` companion-API events that Tilly's bridge subscribes to. These appear to be two different mechanisms: `log start` writes RX metadata to the repeater's `/packet_log` file (readable via the `log` dump command over serial text CLI), whereas the bridge's `meshcore.subscribe(RX_LOG_DATA, ...)` expects RX_LOG_DATA events over the **companion binary API** — which a repeater-mode connection may simply not emit regardless of `log start`.
      - **✅ SOURCE-TRACED July 29, 2026 (~02:00 AM) — the RX_LOG_DATA mechanism is now fully understood down to the library code (meshcore lib v2.3.8, inspected from PyPI source).** Chain of facts:
        - `reader.py:721` dispatches `Event(EventType.RX_LOG_DATA, ...)` ONLY inside the `elif packet_type_value == PacketType.LOG_DATA.value:` branch — i.e. only when the device pushes a binary **LOG_DATA frame** over the companion serial protocol. The debug line right before it is `"Received RF log data:"` — this line NEVER appears in KPR1/KPR2 logs, confirming the device is not pushing these frames.
        - The reader parses the **companion binary protocol** (type byte, pubkey, SNR, RSSI, payload as raw binary). The library's own `examples/rf_packet_monitor.py` uses `MeshCore.create_serial(port)` (plain companion serial API) + `subscribe(RX_LOG_DATA)` — identical to what the bridge does. So the bridge's connection method is correct/standard.
        - **`log start` (repeater text-CLI) is a DIFFERENT protocol/path entirely** — it writes RX metadata to the repeater's `/packet_log` FILE (readable via the `log` dump command over text CLI). It does NOT cause the device to emit companion-protocol LOG_DATA push frames. This is definitively why it had zero effect.
        - The meshcore library has **no companion command method to "enable RF log push"** (checked `commands/device.py` — only tuning, stats, etc.). So emitting LOG_DATA frames is a **firmware/device-config behavior**, not something the bridge or library triggers on connect.
      - **THE ONE REMAINING FACT NEEDED (genuinely exhausted local investigation — this lives in Tilly's working config, not in any code/docs on the CNJ side): what makes a MeshCore device start pushing companion-protocol LOG_DATA frames over serial?** Tilly's endpoint demonstrably does this (his bridge works), so his device config/firmware/mode has whatever setting enables it. Concrete question for Tilly: "what makes your radio emit RX_LOG_DATA / RF log push frames over the companion serial connection — is it a firmware build, a device setting, or a specific companion command? Mine (a repeater) connects via the companion API fine but never pushes LOG_DATA frames." Everything else in the bridge (container, config, broker connection, topic subscribe) is confirmed working — this single firmware-behavior fact is the only blocker left.
    - **Tilly's side ALSO cycling (~105 sec, per his broker log same night)** — `Client meshcore-mqtt-backhaul-1-a closed its connection` following a connect, on his own broker. Similar symptom to what we just fixed. He's running via systemd + venv (not Docker), config at `/home/meshcore-mqtt/config.yaml`, not env vars — so the equivalent fix on his end would be a timeout value in that YAML config, not an env var. **Worth flagging to him: his endpoint may need the same kind of timeout increase.**
    - **Remaining — not yet done:** (a) coordinate with Tilly on his own reconnect cycling (see above) since a stable connection is needed on BOTH ends for a packet to cross; (b) once both sides are stable, watch for an actual packet crossing the bridge; (c) set KPR1's TX power LOW per Tilly's original suggestion once traffic is flowing, so its bridge retransmissions get picked up by KPR2 locally without KPR1 competing as an independent repeater.
    - **Note: KPR1 device path is raw `/dev/ttyUSB3`, NOT a `/dev/serial/by-id/` symlink.** The by-id path can't be used here because KPR1 (CP2102 serial `0001`) collides with Client 1 on ttyUSB0 (also CP2102 serial `0001` — generic factory default). Both generate the identical by-id symlink. If ttyUSB renumbering after a reboot becomes a problem, a udev rule keyed on USB physical port path (not serial) would be needed to pin a stable name. Low priority unless it actually bites.
    - This is genuinely the cleanest path: reuses existing owned hardware, keeps KPR2 (the thing Charles explicitly said not to disrupt) completely isolated from this experiment, and gives the bridge a permanent dedicated home instead of requiring a broker-swap tradeoff every time someone wants to test.


  - Also flagged earlier same day: the `meshdev`/`[REDACTED - broker password, scrubbed Aug 30 2026]` credentials are the well-known Meshtastic public-broker defaults — overdue for rotation now that broker access is being shared externally.

  **=== July 28, 2026 session — INVESTIGATED the WSS path directly, found a real bug (not a config/tunnel problem). Pick up here. ===**
  - Confirmed cloudflared IS healthy (`systemctl status cloudflared` — running 2 days, no crash loop) — Tilly's "tunnel appears dead" guess from the day before was WRONG, ruled out with evidence, not assumed.
  - Confirmed `/etc/cloudflared/config.yml` ingress: `mqtt.cnjmesh.me → http://localhost:9001` — this is correct plumbing (9001 is Mosquitto's `protocol websockets` listener per `mosquitto.conf`). Tunnel config itself is NOT the problem.
  - **Real bug found: Mosquitto's WebSocket listener on port 9001 does not complete the WS handshake AT ALL, even when tested completely locally (bypassing Cloudflare entirely).** Evidence: `curl` WS-upgrade requests to `http://localhost:9001/` (with and without `Sec-WebSocket-Protocol: mqtt` header) both hang for the full timeout then return "Empty reply from server" / 0 bytes. A `python3` paho-mqtt WSS connection attempt to the public `mqtt.cnjmesh.me:443` also timed out. Cloudflare's own edge returns a 502 for the public hostname — CONFIRMED this is Cloudflare faithfully reporting a dead local upstream, not a tunnel-side fault.
  - **Ruled out (with evidence, not guesses):** wrong image/version (`eclipse-mosquitto` 2.0.22 — recent, not a known-buggy release); missing `protocol websockets` config line (present, correctly placed after `listener 9001`); port not published/mapped (confirmed `9001/tcp -> 0.0.0.0:9001` via `docker inspect`); stale config not reloaded (config file predates container start by 5 days, so it was loaded correctly from container boot).
  - **Suspected but NOT YET CONFIRMED:** the WS listener's internal accept loop may be stuck/dead within the long-running Mosquitto process — plain TCP connections to port 9001 are accepted at the OS level (curl connects, `ss -tlnp` shows LISTEN), but ZERO "New connection from..." log lines ever appear for port 9001 attempts, unlike port 1883 which logs every single TCP connection instantly. This asymmetry is the strongest clue that the WS listener thread itself isn't functioning, even though the socket is bound.
  - **NOT YET DONE: a `docker restart mosquitto`** — this is the obvious next test (WS listener likely comes back on restart if it's a stuck-thread issue) but was deliberately NOT done this session because Mosquitto is a live, actively-depended-on broker (KPR2's feed, Malla, Meshview, CoreScope, the new Tilly packet_bridge connection, several Meshtastic bridges — all confirmed live and connected in tonight's logs). Every client observed tonight has shown solid auto-reconnect behavior, so a restart is low-risk, but it's a judgment call on timing, not yet made.
  - **Next session: do the Mosquitto restart, then immediately re-test both** (a) `curl` WS upgrade to `localhost:9001` locally, and (b) the public `mqtt.cnjmesh.me:443` from an external test if possible. If WS still fails after a clean restart, the bug is deeper (real Mosquitto WS bug or a libwebsockets issue) and would need a version bump or listener reconfig, not just a bounce.



  **KPR2 bridge (cnjmesh3, CNJ local broker) — original reference:**
  ```
  docker stop meshcore-mqtt-bridge && docker rm meshcore-mqtt-bridge && docker run -d --name meshcore-mqtt-bridge --restart unless-stopped \
    --device /dev/serial/by-id/usb-Espressif_Systems_heltec_wifi_lora_32_v4__16_MB_FLASH__2_MB_PSRAM__E8F60AC9DEB4-if00:/dev/ttyACM1 \
    -e MQTT_QOS=1 -e MQTT_RETAIN=true -e MESHCORE_ADDRESS=/dev/ttyACM1 -e MQTT_BROKER=10.0.0.181 -e MESHCORE_BAUDRATE=115200 \
    -e "MESHCORE_EVENTS=CONTACT_MSG_RECV,CHANNEL_MSG_RECV,CONNECTED,DISCONNECTED,LOGIN_SUCCESS,LOGIN_FAILED,MESSAGES_WAITING,DEVICE_INFO,BATTERY,NEW_CONTACT,ADVERTISEMENT" \
    -e MQTT_USERNAME=meshdev -e MQTT_PASSWORD=[REDACTED - broker password, scrubbed Aug 30 2026] -e MQTT_TOPIC_PREFIX=meshcore -e MESHCORE_CONNECTION=serial -e MESHCORE_TIMEOUT=30 -e LOG_LEVEL=INFO -e MQTT_PORT=1883 \
    -e PACKET_BRIDGE_ENABLED=true -e PACKET_BRIDGE_LINK_ID=backhaul-1 -e PACKET_BRIDGE_ENDPOINT_ID=b -e PACKET_BRIDGE_PEER_IDS=a \
    -e PACKET_BRIDGE_ENVELOPE_TTL_MS=30000 -e PACKET_BRIDGE_DEDUP_TTL_MS=120000 -e PACKET_BRIDGE_DEDUP_DB=packet-bridge-b.sqlite3 \
    -e PACKET_BRIDGE_MAX_QUEUE=128 -e PACKET_BRIDGE_MAX_HOPS=2 -e PACKET_BRIDGE_TRANSMIT_PRIORITY=0 -e PACKET_BRIDGE_TX_DELAY_MIN_MS=3000 -e PACKET_BRIDGE_TX_DELAY_MAX_MS=5000 \
    meshcore-mqtt:bridge
  ```
  Note: `PACKET_BRIDGE_DEDUP_DB=packet-bridge-b.sqlite3` is currently INSIDE the container (ephemeral — wiped on recreate). For permanent use, add a `-v` mount to a host path so dedup state persists. Deferred until the bridge is confirmed active. Also: `PACKET_BRIDGE_PEER_IDS` is comma-separated (code does `.split(",")`); single peer `a` is correct for the 2-endpoint CNJ↔LVMesh link.

  **KPR1 bridge (cnjmesh1, Tilly's AWS broker) — LIVE as of July 28, 2026:**
  ```
  docker run -d --name meshcore-mqtt-kpr1-bridge --restart unless-stopped \
    --device /dev/ttyUSB3:/dev/ttyUSB3 \
    -e MQTT_QOS=1 -e MQTT_RETAIN=true -e MESHCORE_ADDRESS=/dev/ttyUSB3 -e MQTT_BROKER=mqtt.aws.tillyandthefish.com -e MESHCORE_BAUDRATE=115200 \
    -e "MESHCORE_EVENTS=CONTACT_MSG_RECV,CHANNEL_MSG_RECV,CONNECTED,DISCONNECTED,LOGIN_SUCCESS,LOGIN_FAILED,MESSAGES_WAITING,DEVICE_INFO,BATTERY,NEW_CONTACT,ADVERTISEMENT" \
    -e MQTT_USERNAME=meshdev -e MQTT_PASSWORD=[REDACTED - broker password, scrubbed Aug 30 2026] -e MQTT_TOPIC_PREFIX=meshcore -e MESHCORE_CONNECTION=serial -e MESHCORE_TIMEOUT=30 -e LOG_LEVEL=DEBUG -e MQTT_PORT=1883 \
    -v ~/meshcore-kpr1-bridge-data:/data \
    -e PACKET_BRIDGE_ENABLED=true -e PACKET_BRIDGE_LINK_ID=backhaul-1 -e PACKET_BRIDGE_ENDPOINT_ID=b -e PACKET_BRIDGE_PEER_IDS=a -e PACKET_BRIDGE_TOPIC_ROOT=meshcore/bridge \
    -e PACKET_BRIDGE_ENVELOPE_TTL_MS=30000 -e PACKET_BRIDGE_DEDUP_TTL_MS=120000 -e PACKET_BRIDGE_DEDUP_DB=/data/packet-bridge-b.sqlite3 \
    -e PACKET_BRIDGE_MAX_QUEUE=128 -e PACKET_BRIDGE_MAX_HOPS=2 -e PACKET_BRIDGE_TRANSMIT_PRIORITY=0 -e PACKET_BRIDGE_TX_DELAY_MIN_MS=3000 -e PACKET_BRIDGE_TX_DELAY_MAX_MS=5000 \
    meshcore-mqtt:bridge
  ```
  Remember `sudo chown -R 1000:1000 ~/meshcore-kpr1-bridge-data` before first start (container runs as uid 1000). Dedup DB persists via the `-v` mount, unlike KPR2's ephemeral one.

  **Firmware check attempted July 27, 2026 (evening) — inconclusive, stopped due to a newly-discovered SEPARATE instability.** Tried triggering a fresh `device_query` command via MQTT to get KPR2's firmware version/build. Command was published successfully but no response ever came back on `meshcore/device_info`. Root cause investigation found: KPR2's **serial connection itself** (not the MQTT side) is cycling — `docker logs meshcore-mqtt-bridge` showed a full stale→disconnected→recovery→reconnected cycle taking ~40 seconds, right around the time the query was sent. Command likely got dropped mid-recovery. **This is a different, previously undocumented instability from the earlier CoreScope `local` source issue** — that one was MQTT-broker-side; this is the bridge's serial link to KPR2 itself going stale periodically. Not yet root-caused. **Next attempt should either:** (a) retry the device_query a few times in a row to beat the timing window, or (b) connect directly to KPR2 via a MeshCore CLI/BLE session (bypassing the MQTT bridge entirely) to read firmware version, sidestepping this instability altogether. Stopped for the night rather than continuing to fight two separate flaky layers back-to-back.



  1. Requires a serial MeshCore connection (per README: "Requires serial MeshCore connection") — confirm which physical companion node on CNJ's side will run this (likely reuses the existing cnjmesh3 MeshCore companion setup, or a dedicated one — TBD).
  2. Mirror Tilly's config with these changes: `endpoint_id: b`, `peer_ids: [a]`, and a **unique** `dedup_db` filename (e.g. `packet-bridge-b.sqlite3` — must NOT match Tilly's filename/instance). `link_id: backhaul-1` must match exactly on both sides. `envelope_ttl_ms`, `dedup_ttl_ms`, `max_bridge_hops`, `tx_delay_min/max_ms` should also match Tilly's values (or be explicitly agreed if changed) since they govern shared behavior between both ends.
  3. Add this `packet_bridge` block to the relevant `config.yaml` (likely on cnjmesh3, alongside the existing `meshcore-mqtt-bridge` config — needs confirming whether this is the same container/config or a separate instance).
  4. Test with both sides live, watch for: successful cross-link message delivery, no duplicate/looping messages, and confirm RF-preferred routing behavior (i.e. a message that arrives via real RF repeater hop suppresses the bridged copy as expected).
  5. Read `https://github.com/Tilton53/meshcore-mqtt/blob/main/README.md` in full before implementing — this summary is based on what Tilly pasted in chat, not a full read of the repo's docs.



- NWS alerts — verify behavior on a real/live alert
- meshcore-packet-capture health check / auto-restart on Observer disconnect
- Node tagging in MeshCore Hub (KPR2, Observer)
- Discord server security review
- APRS Discord silent-alert monitor
- **Alfa antennas (2x, in transit as of July 27):** one for the **T-Deck** (KPN2, LilyGo T-Deck Plus, hasn't been used in a while — this revives that item), one for a **MeshCore companion** node. Still needs an SMA→RP-SMA adapter for at least one of these (was the original blocker on the old "T096 + Alfa mobile setup" note — confirm if still needed once antennas arrive and connector types are checked).
- Broker-to-broker bridging with LV Mesh / SJ Mesh for meshcore-nj-mqtt
- Cross-mesh bridge via mesh-api (duplicate of the item above, kept for visibility)
- MeshOmatic relay script
- KPR2 watchdog
- Remove dead MeshOmatic section from mosquitto.conf (verify first)
- Remove dead meshshadow section from cloudflared config (verify first)


### Aug 16, 2026 — Weather bot items closed out by Charles
Charles confirmed: the 7am CentralNJ Meshtastic weather report is running fine as-is (closing the still-open CJG1 7am→7:05am schedule-change item — leaving it at 7am, not pursuing the 7:05 alignment with the MeshCore side). Also confirmed the weather bot alert formatting (previously garbled truncation, e.g. "Severe Thunders Watch Kent til 9PM by NWS MOUN") has been running fine — closing that item too. The underlying Aug 8 fragmentation investigation (341-char message exceeding Meshtastic's 200-char limit) never recurred. All three related weather-bot todo items removed from todos.md per standing housekeeping rule.

---

## 2026-08-17 — APRS 2m callsign change, roof antenna, cpal/POLLERR investigation, first APRS OTA session

**Graywolf/K2GIA-1:**
- Changed Graywolf Station Callsign from bare `K2GIA` to `K2GIA-1` (digi+iGate combo SSID convention). Confirmed no live code (graywolf-discord-bridge.py, aprs_monitor.py) has hardcoded `K2GIA` string matching — safe, config-only change, no script updates needed. iGate passcode unaffected (calculated from base callsign, SSID-independent).
- Established full K2GIA SSID map: K2GIA (Charles personally), K2GIA-1 (Graywolf), K2GIA-5 (APRSdroid), K2GIA-7 (planned TidRadio TD-H9), K2GIA-9 (planned LoRa tracker), K2GIA-10 (existing LoRa fixed station).
- UV-5R M physically reconnected to roof dual-band VHF/UHF antenna (previously whip). Confirmed working via aprs.fi raw packets — multi-hop digipeat paths (KB2EAR-1/-13, KC2MDN-2, KM2ARC-15) and later confirmed "heard on RF" directly by the APRS OTA bot.

**cpal/ALSA POLLERR audio capture bug — investigated in depth, not resolved:**
Long diagnostic session (SQLite messages table schema discovery, journalctl timeline correlation, ALSA hw_params inspection, ruling out PipeWire contention, testing hw vs plughw device paths, real-time scheduling research). Root-caused to a known open cpal GitHub bug (#730) combined with a very thin default ALSA buffer (482 frames / ~10ms at 48kHz) that cpal doesn't expose as configurable anywhere (checked audio_devices table schema directly — no buffer/period column exists). Switching `plughw`→`hw` had no effect. Confirmed NOT blocking actual function — TX, iGate, and a full APRS OTA session all worked fine despite continuous POLLERR errors during testing. Session-log entry from Jul 11-12 previously called this "cosmetic" — Aug 17 antenna change likely increased RX/demod load enough to make it far more frequent/severe, though not conclusively proven. Untried next step: systemd real-time scheduling override (`CPUSchedulingPolicy=rr`) for graywolf.service — standard Linux pro-audio XRUN mitigation. Charles explicitly chose not to reach out to the Graywolf developer yet, citing a pattern of past outreach turning out to be unnecessary once an issue is dug into further. Full writeup: `docs/aprs-2m-graywolf-reference.md`.

**First APRS OTA session (aprsota.org):**
- Full handbook read (all pages) and saved to memory for future step-by-step instruction requests.
- PING confirmed working end-to-end; second PING got a PONG explicitly confirming "heard on RF" — validated the roof antenna + new callsign together.
- Learned/corrected: 150km APRS-IS server filter only governs general/passive traffic pulled in — messages addressed directly to K2GIA-1 always deliver regardless of filter or distance, confirmed by receiving directed OTA-relayed messages from Germany, Manitoba, and Nevada.
- Hosted first op (K2GIA-1 op 1, FN20rk): 8 QSOs, 13 pts, 2 unanswered. Learned/corrected mid-op: QSL confirmations must be sent `@chasercallsign QSL ...` addressed to OTA, never as a direct message to the chaser — several early contacts were incorrectly thanked via direct message and had to be re-confirmed properly through OTA once a chaser (Peter, DL7PJ-5) pointed out the correct handbook procedure.
- Chased K0TFU-6 (Jared, the APRS OTA developer, live from a DBARA club meeting) and K9CMP-9 — both confirmed successfully.

**Documentation:**
- Two new reference docs added: `docs/aprs-2m-graywolf-reference.md` and `docs/lora-aprs-reference.md`, consolidating scattered APRS knowledge that previously only existed in chat/memory.
- `cnjmesh1-operations.md` APRS section updated (stale bare-K2GIA references fixed, points to new doc).
- `todos.md` cleaned: two items resolved (digipeat status confirmed, whip test superseded by roof antenna), one new item added (cpal fix, low priority).

**Also touched (unrelated to APRS):** Filed reference notes on APRS-Agent (map.aprsagent.com, a Turkish self-hostable APRS-IS bridge/AI-gateway project) and a third-party Meshview instance hosted by community member "mtx" — both reference-only, not implemented, not touching cnjmesh1.

---

## 2026-08-18 — OTA Discord filtering, CentralNJ MQTT gap investigation (ongoing)

**OTA excluded from Discord bridge — DONE.** Added `OTA` to `BLOCKLIST` in `graywolf-discord-bridge.py`. Initial pass only blocked `from_call` (matching existing DB-path logic) — corrected after Charles clarified he wanted OTA excluded as both sender and recipient, so `process_db()` now also captures `to_call` and checks both against BLOCKLIST. Verified against live file on cnjmesh1 before patching (not assumed from git) after a prior mismatch scare tonight. Patched via Python script (not sed, per standing rule), service restarted clean, confirmed via `systemctl status`. Live file and git now match.

**CentralNJ MQTT gap — root cause not yet found, actively being investigated.** Full diagnostic trail: ruled out the native SJMesh mosquitto bridge being the cause (it's intentionally, permanently disabled since Aug 14 — replaced by `sjmesh-relay.service`, a standalone Python client-to-client relay, working as designed). Confirmed relay's TCP connections looked healthy (`ss -tnp`) but live 30s/3min listen tests on `msh/US/2/e/CentralNJ/#` came back completely empty, while general broker traffic (`msh/#`, e.g. CJG2's own LongFast telemetry) was confirmed actively flowing at the same time — so this is isolated to CentralNJ/SJMesh specifically, not a broker-wide issue. Restarting `sjmesh-relay.service` reconnected cleanly and immediately blocked one bad-node packet on resubscribe (likely a retained-message delivery, not new traffic) but no further legitimate traffic followed in the next several minutes. Historical `docker logs mosquitto` review showed the relay was genuinely relaying CentralNJ packets at normal frequency as recently as ~23:36 EDT the previous night — so whatever's wrong started recently, this isn't a long-standing break. Left an overnight unattended `mosquitto_sub` logger running (see todos.md) to get a real answer instead of continuing to guess from short sampling windows. **Not resolved as of end of session.**

---

## 2026-08-18 (continued) — CentralNJ MQTT "gap" resolved as false alarm; Malla DB path/schema corrected

**Resolution:** the CentralNJ MQTT investigation from earlier tonight was a false alarm caused by short live-listening windows (30s, 3min via `mosquitto_sub`) repeatedly landing in normal gaps between bursts of CentralNJ traffic — not an actual break in the pipeline. Confirmed via a direct database query against Malla's real DB (see corrected path/schema below): the most recent CentralNJ packet at time of check was from `19:01:17` EDT, with steady activity throughout the afternoon/evening. SJMesh relay, mosquitto broker, and Malla ingestion are all healthy. Overnight `mosquitto_sub` monitor (PID 441186) was killed once this was confirmed — no longer needed.

**Correct Malla database location (was guessed wrong earlier — corrected here for future reference):**
- Real path: `/var/lib/docker/volumes/mqtt_malla_data/_data/meshtastic_history.db` (found via `docker inspect mqtt-malla-capture-1` → Mounts). NOT `/opt/stacks/mqtt/meshtastic_history.db` as initially guessed.
- Table: `packet_history` (not `channel` column as guessed — real relevant columns: `timestamp` (REAL, unix epoch), `topic` (TEXT, full MQTT topic string), `from_node_id`, `to_node_id`, `portnum`, `portnum_name`, `gateway_id`, `channel_id`, `mesh_packet_id`, `rssi`, `snr`, `hop_limit`, `hop_start`, plus several boolean/metadata fields added later (`via_mqtt`, `want_ack`, `priority`, `pki_encrypted`, etc.)
- Useful query pattern for filtering by channel — topic LIKE match is more reliable than assuming a clean `channel`/`channel_id` value: `SELECT datetime(timestamp,'unixepoch','localtime'), from_node_id, topic FROM packet_history WHERE topic LIKE '%CentralNJ%' ORDER BY timestamp DESC LIMIT 15;`
- Other files present in the same volume worth knowing about: `malla-backup-20260731.db`, `malla-backup-20260803.db` (dated backups), `meshtastic_history.db.bak-preclean-20260814`, `meshtastic_history.db.bak-preDedup-20260815` (pre-cleanup backups from the Aug 14/15 dedup work documented earlier).

**Original question still open, narrowed down:** Charles's original report (not seeing certain messages on KPN6's app / Discord that he used to see) is not fully resolved. What's now ruled out: SJMesh relay, broker, Malla ingestion — all confirmed healthy and actively receiving CentralNJ traffic. What's NOT yet tested: the Discord bridge's handling of this specific traffic, and KPN6's actual RF reception of CJG1/CJG2's downlink (KPN6's own MQTT stays intentionally off, so it only ever hears this as rebroadcast RF — that link specifically was never directly verified this session). Next step for a future session: pick a specific live timestamp/packet from Malla's DB and check in real time whether that same packet appears in Discord and/or on KPN6's app, rather than general sampling.

**Also this session:** clarified for Charles why a custom relay script and a native Mosquitto bridge are functionally equivalent from the remote broker's perspective (both are just ordinary MQTT client connections) — the script was only necessary because Mosquitto's native bridge has no per-packet filtering capability, not because of any asymmetry in how the two connection types are treated by SJMesh.


---

## 2026-08-18 (continued) — sjmesh-relay heartbeat watchdog built and deployed

**Malla XSS (CVE-2026-43980) — reviewed, not yet acted on.** Confirmed via upstream advisory (GHSA-ch57-39q2-4crm) that a real fix already exists and is merged (patched commits >=4086e2b5f61615a813b70b25bc76095083552135) — this is NOT a "no fix available, must decide patch/fork/restrict" situation as the old todo framing suggested. Given rolling `:latest` deployment with significant custom state (the Aug 15 dedup rebuild's custom-verified schema, custom MQTT topic env vars), decided against a blind pull — recommended approach: note current image digest first for rollback, back up DB, pull latest, verify no migration/schema errors before trusting it. Not yet executed this session.

**sjmesh-relay heartbeat + dedicated watchdog — DONE.** Root problem: tonight's whole CentralNJ MQTT investigation took ~2 hours partly because there was no reliable way to distinguish "relay is dead" from "SJMesh is just quiet right now" (traffic-based inference from Malla's DB can't tell the two apart, since CJG1/CJG2 also publish native CentralNJ traffic independent of this relay). Fix: added a `heartbeat_loop()` background thread to `/opt/sjmesh-relay/relay.py` that touches `/opt/sjmesh-relay/heartbeat` every 60s, independent of actual message traffic — this measures the relay *process's* health directly rather than inferring it. Built a new watchdog (`watchdogs/sjmesh-relay-watchdog/`, matching the existing `disk-temp-watchdog`/`ingest-rate-watchdog` pattern: Python + systemd service/timer, 5-min interval, 24hr alert cooldown) that alerts to Discord if the heartbeat file goes stale for 10+ minutes. Deployed and verified live on cnjmesh1: `systemctl status sjmesh-relay-watchdog.service` shows a clean successful run, output `cnjmesh1: sjmesh-relay heartbeat=ok (last heartbeat 55s ago)`. Both `relay.py` (previously never committed to git despite being live production code — supporting docs existed but not the actual script) and the new watchdog files are now in git.

**Process note:** hit repeated multi-line heredoc paste corruption in Charles's terminal tonight (same issue as earlier in the session) while trying to apply the relay.py patch directly. Worked around it by base64-encoding scripts and using single-line `echo '...' | base64 -d | sudo tee ...` commands instead — reliable, no corruption. Worth defaulting to this method for any future multi-line file creation/edits on cnjmesh1 rather than heredocs, given this has now happened twice in one session.

---

## 2026-08-23 — TD-H9 ODmaster APRS messaging bug RESOLVED via Kelvin Hill's KISSLink BLE APRS Console

Picked back up the Aug 20-22 TD-H9/ODmaster messaging bug investigation. Ruled out **BLE-Bridge-W11** (Kelvin Hill's tool) as a fix path — confirmed via his own PDF manual it's Windows-11-only (bridges BLE KISS to a local loopback TCP port for desktop APRS clients like PinPoint), no Android build, not usable standalone from a phone. Manual did confirm the TD-H9's BLE KISS GATT profile (service AF00, char AF01 TX / AF02 RX), which later matched KISSLink's auto-detection.

Discovered via screenshots from Kelvin's FB group ("Bluetooth (Low Energy) KISS TNC Console & APRS Messenger," 174 members) that he maintains a full portfolio of BLE APRS apps distributed through Google Play **closed testing** links (not publicly searchable) — model-specific (TD-H9, RT-950) and general/radio-agnostic versions, the latter being his stated future-development priority. Got added to his tester list by sending my Google Play Store account email; installed **KISSLink BLE APRS Console** (`com.bughunter.kisslink`, radio-agnostic, has full user manual) via a direct package-ID link opened in Chrome — tapping the same link inside other apps didn't trigger the Play Store redirect reliably.

**Setup:** Settings → source callsign K2GIA, SSID 7, digipeater path WIDE1-1,WIDE2-1. Control → scanned, connected to `TD-H9-7867(BLE)`, auto-profiled correctly as split AF01/AF02 BLE KISS. Sent a test RF message to K2GIA-1 via the Msgs tab.

**Confirmed working via Basic-mode diagnostic log share:** proper addressed APRS packet (`K2GIA-7>APKJH2,WIDE1-1,WIDE2-1::K2GIA-1  :Test from KISSLink{001`) transmitted over BLE→RF through the TD-H9, digipeated by KB2EAR-13, ACKed by Graywolf (K2GIA-1) in 3 seconds — full correct round trip. APRS-IS was disconnected in-app throughout, confirming RF-only delivery (a copy also surfaced in the `aprs-internet-nj` Discord bridge labeled "Via: APRS-IS" — expected, that's just the IGate-relay leg of the same RF transmission, not a second/different send).

**Net result:** ODmaster's Send Message bug no longer blocks real APRS messaging on K2GIA-7. Full incident writeup and resolution details: `docs/td-h9-odmaster-aprs-messaging-bug.md`. Corresponding `todos.md` entry removed per standing housekeeping rule (resolved items get deleted, not left as closed-out clutter).

**Still open, non-blocking:** TidRadio ODmaster bug report thread — no obligation to keep chasing now that a working alternative exists, but a brief closing note would be courteous since the original report was solid and reproducible. Kelvin's `TD-H9 APRS Messenger` (presumably a leaner, TD-H9-specific alternative to KISSLink) not yet tried — optional, not needed given KISSLink already works. ODmaster itself remains useful for TD-H9 channel/radio programming, unrelated to the messaging bug.

**Side task:** cleared ~10 months of accumulated phone screenshots (4,090 files, 2.39 GB) via Files by Google's Screenshots album bulk-select, to free space for the app installs above.

---

## 2026-08-23 (cont'd) — K2GIA-5 (APRSdroid) setup + APRS bulletins/CQ + cross-band bridging research (reconciled from two stray chats)

Note: this work happened across two separate chat sessions that should have continued in the main thread — reconciled here into git so nothing is lost. The other sessions' own git commits never reached GitHub (no push credentials in those sandboxes), so this entry and the new doc files represent the first time this content actually lands in the repo.

**K2GIA-5 (APRSdroid) walked through in detail.** Purpose confirmed: always-on phone-based node, Internet/APRS-IS only (deliberately no RF hardware — Charles already has K2GIA-1 and K2GIA-10 for RF, doesn't want a third radio or Bluetooth/cable TNC just for this). Connection Protocol set to Internet (APRS-IS). SmartBeaconing configured for phone-carry use (Fast Speed lowered from default 100 km/h to 25 km/h, appropriate for walking pace rather than vehicle-mounted). Confirmed APRSdroid has no metric/imperial toggle (open GitHub issues #98, #133) — all speed/distance is km/h and km regardless of phone locale. Full field reference: `docs/k2gia-5-aprsdroid-reference.md`.

**Also clarified APRSdroid's radio capabilities generally**, since Charles was watching a tutorial video and wanted to understand what it's actually for: natively supports classic Bluetooth SPP TNCs (e.g. Mobilinkd), audio/AFSK via cable, USB KISS TNCs, or Internet-only — but **cannot talk to BLE-only radios like the TD-H9 directly**, which is why Kelvin Hill's BLE KISS TCP Bridge app exists as an optional translation layer (documented in `td-h9-app-field-reference.md`, not currently used since KISSLink/TD-H9 APRS Messenger already work directly).

**Resolved: bulletins vs. CQ for broadcast messaging.** Reviewed Graywolf's own source code and confirmed APRS bulletins (`BLN1`-`BLN9`) are the correct convention for a general "anyone listening" message, not `CQ` (which has no special APRS meaning — it's a voice/CW convention). Graywolf will transmit a `CQ`-addressed message without complaint (no validation blocks it), but no receiving station treats it as a broadcast. Live-tested both `BLN1` and `CQ` from K2GIA-1 — both transmitted over RF fine, neither ACKed, as expected for both cases. Full writeup: `docs/aprs-bulletins-and-bridging-reference.md`.

**New open issue found: K2GIA-7's KISSLink APRS-IS Companion tab won't connect**, despite all fields (server, port, callsign K2GIA-7, passcode 16025) being correctly filled in and matching values that work elsewhere. Not yet root-caused. Practical effect: K2GIA-7 is currently RF-only for receiving, not APRS-IS — relevant because a cross-node test message from K2GIA-5 (Internet-only) to K2GIA-7 may not arrive while this is disconnected. Noted in both new/updated docs; next step when revisited is checking the Basic/Verbose log on that tab specifically for a connection error.

**Cross-band bridging (2m APRS ↔ 433MHz LoRa APRS) briefly researched.** Reticulum was evaluated and ruled out — it has no native APRS packet awareness at all, would require building a custom encapsulation layer rather than using it as a drop-in bridge. Real options if ever pursued: APRX (most established, already referenced in earlier CA2RXU research), HAM-router, APRStac — none implemented, reference only, similar in spirit to the still-open APRStastic Meshtastic↔APRS decision already noted in `lora-aprs-reference.md`.

**Files added/changed this entry:** `docs/k2gia-5-aprsdroid-reference.md` (new), `docs/aprs-bulletins-and-bridging-reference.md` (new), `docs/td-h9-app-field-reference.md` (added IS Companion disconnected note to the IS tab section).

---

## 2026-08-23 (evening) — APRSdroid (K2GIA-5) messaging root-caused: Tracking gate, not a delivery bug

Spent a long stretch chasing what looked like a broken APRS-IS message delivery path between K2GIA-5 (APRSdroid) and both K2GIA-1 (Graywolf) and K2GIA-7 (TD-H9). Multiple test messages sent from APRSdroid appeared in its own sent list but never showed up anywhere on the receiving end — checked via KISSLink's Msgs tab, TD-H9 APRS Messenger's Msgs tab (both apps' own independent APRS-IS connections), and Graywolf's own SQLite messages table directly on cnjmesh1. All three came back empty for every test sent that afternoon.

Ruled out along the way, in order: passcode (correct, `16025`), APRS-IS server (found and fixed a stale `euro.aprs2.net` setting, changed to `rotate.aprs2.net` to match every other K2GIA station), link type (TCP connection was already correct — HTTP POST/UDP are send-only alternates, not relevant). None of these were the actual cause.

**Root cause found via APRSdroid's Export Log feature** (found in the app's overflow menu — no live in-app log view, only an export): the exported log showed background APRS-IS RX traffic but not a single TX line for any of the test messages, despite them appearing "sent" in the app's own UI. This led to checking the message compose screen more carefully, where a small, easy-to-miss toast read: **"The message will be sent as soon as you start tracking."**

**APRSdroid queues composed messages locally and does not actually transmit them until "Start Tracking" is toggled on** — a genuinely non-obvious design choice (messaging gated behind the position-beaconing on/off state) that isn't clearly surfaced in the UI. This fully explains every symptom: messages appearing "sent" locally, no TX in the log, a `0/7` delivery counter that never advanced, and nothing arriving anywhere.

Confirmed fix: tapped Start Tracking, queue flushed, two test messages ("Test aprsdroid to home station," "Test aprsdroid to mobile") landed on Graywolf's own web UI within about a minute, correctly tagged as arriving via IS. K2GIA-5 → K2GIA-1 delivery is now proven working end-to-end.

**Not yet re-tested with this fix in place: K2GIA-5 → K2GIA-7.** All earlier attempts at that specific path happened before Tracking was understood to be required, so none of them are valid negative results — they simply never had a chance to send. Left as an open item for next APRS session.

Also incidentally corrected a stray finding from earlier the same day: KISSLink's APRS-IS Companion on K2GIA-7 had been observed showing "Disconnected" and was initially written up in `known-issues.md` as an active bug. Later the same day, on a fresh connection attempt, it connected successfully without any changes — meaning it was never actually broken, just an untested/stale state that got misread as a persistent issue on first observation. Corrected the writeup in `known-issues.md` and `docs/td-h9-app-field-reference.md` accordingly, and generalized the lesson: don't treat a single disconnected-status screenshot as proof of a standing bug without a fresh retest.

**Files updated:** `docs/k2gia-5-aprsdroid-reference.md` (Tracking-gate finding, server correction, updated open items), `known-issues.md` (corrected the KISSLink IS entry, added the APRSdroid Tracking entry), `docs/td-h9-app-field-reference.md` (corrected IS Companion status note), `todos.md` (updated open item to reflect the real remaining test: K2GIA-5 → K2GIA-7 with Tracking enabled).

Good stopping point for APRS work today — RF messaging (KISSLink, TD-H9 APRS Messenger, Graywolf) and now internet/APRS-IS messaging (APRSdroid → Graywolf) are both proven working. Remaining loose thread is purely the K2GIA-5 → K2GIA-7 internet path, which is a quick retest whenever picked back up.

## 2026-08-26 — K2GIA-9 (LoRa APRS Tracker) flashed, configured, digipeat CONFIRMED WORKING end-to-end

Tracker board (LilyGo T3 V1.6.1, no onboard GPS) delivered today. Flashed via CA2RXU's Tracker WebFlasher as "LoRa32 V2.1/1.6.1 TNC (433MHz)" (the non-GPS build — initially almost picked the wrong "+ GPS (DIY)" build, caught before flashing). Full config walkthrough done live in WebUI: callsign K2GIA-9 (all 3 beacon profiles, not left at NOCALL-9), path WIDE1-1,WIDE2-1, LoRa params matching K2GIA-10 exactly (433.775MHz/SF12/CR4:5/BW125), Disable GPS ON (documented first-class use case for boards without GPS hardware, not a workaround), Smart Beacon Active turned OFF (depends on GPS speed data that doesn't exist), Bluetooth Classic enabled and named `LoRaAPRSTracker`.

**Real confusion resolved along the way:** Charles initially thought the board might be "no good" after 2 months waiting, on discovering it had no GPS. Clarified this is a supported mode (phone-supplied GPS over Bluetooth), not a defect — board still fully serves its original purpose (portable messaging without needing a computer/browser, unlike the aprs-tnc-web-only path APRSdroid's TCP/IP KISS incompatibility with K2GIA-10 had left as the only option before tonight).

**Bluetooth pairing was the main obstacle of the night.** Android Settings-level OS pairing to `LoRaAPRSTracker` failed silently and repeatedly on Charles's Pixel 7 — device visible/selectable, tapping it did nothing, zero indication in the board's live serial log (confirmed via WebFlasher's Logs & Console over USB) that any connection attempt was even reaching the board. Ruled out: board health (clean boot logs every single time), USB interference (Bluetooth and USB are separate subsystems, confirmed via docs), TD-H9 competing for Bluetooth (powered it off entirely, no change). Found via web search that this matches an open, unresolved upstream GitHub issue (richonguzman/LoRa_APRS_Tracker #275) plus a documented pattern of ESP32 Bluetooth Classic SPP devices failing to pair specifically on modern Android (works on Android 6, fails on Android 12+) — a real firmware/OS compatibility gap, not something wrong with the setup.

One dead-end explored and NOT resolved: tried the IO15-to-GND pad-touch button workaround (documented in `docs/lora-aprs-reference.md` from earlier tonight) to get back into the WiFi config AP and double-check the Bluetooth toggle. Instead of reopening the config AP, the board printed "going into deep sleep" and stopped responding — recovered fine via USB unplug/replug, no lasting damage, but this contradicts the documented expected behavior and the root cause was never confirmed. Flagged in `known-issues.md` as not-confirmed-safe; the full-reflash fallback remains the trusted method if config access is needed again.

**The actual fix: skip Android Settings entirely, connect from inside APRSdroid's own Bluetooth device picker.** `LoRaAPRSTracker` showed up there as selectable despite never having OS-paired. Selected it, set Connection Protocol to TNC(KISS)/Bluetooth SPP/Client Mode, changed SSID from 5 to 9 (reusing the same APRSdroid instance as K2GIA-5 — no multi-profile support exists, so this overwrote K2GIA-5's config; switching back will need to happen manually next time K2GIA-5 is needed). Toggled Start Tracking. Nothing visible happened on the phone for several minutes — no toast, no status change. Checked back at the live serial log and found it *had* connected: `[INFO][Bluetooth] Client connected!`, followed five seconds later by a real LoRa TX of a position beacon (using the phone's GPS, since K2GIA-9's own GPS is disabled).

**The critical confirmation:** ten seconds after that, the log showed the same packet being re-heard with `K2GIA-10*` now in the path — direct proof K2GIA-10 heard K2GIA-9 over real 433.775MHz RF and digipeated it, not just internet-gated it. This also cross-references and finally confirms something that had been sitting unconfirmed in the repo: K2GIA-10 runs stationMode 2, which per the firmware's own changelog is the combined iGate+Digipeater mode — so K2GIA-10 has genuinely been a real digipeater all along, not iGate-only. The packet also appeared in the `aprs-internet-nj` Discord bridge, correctly understood as just the second leg (K2GIA-10's iGate function re-uploading the already-RF-received packet to APRS-IS) — Charles briefly wondered if this meant "APRS doesn't care about frequency," clarified: APRS-IS (the internet backbone) doesn't care about frequency once a packet is on it; actual RF reception absolutely still does, and that RF leg (K2GIA-9→K2GIA-10) was the real, frequency-dependent part of tonight's proof.

Not yet tested: an actual addressed message (vs. the automatic position beacon tonight's test produced) from K2GIA-9. High confidence it'll work given everything else confirmed clean end-to-end, but not directly proven — added as a low-priority todo.

**Bonus, unplanned:** Charles sent a real CQ-style "Looking for a copy, k2gia-9" message into the NJ LoRa APRS Discord and got a live response from a local operator (Innismir/N1WBV) pointing at lora.ham-radio-op.net for other NJ LoRa stations — a real community contact thread now in progress, independent of tonight's technical work.

Also reviewed a community-written "APRS over LoRa 101" PDF (Mike DiTurno KC8OWL) Charles had — confirmed CNJ Mesh's LoRa APRS build (same CA2RXU firmware/flasher, same iGate+Tracker pairing, same "expect silence without local users" reality) already matches the standard community playbook exactly; no gaps surfaced that weren't already known, aside from the already-flagged K2GIA-10 antenna/elevation upgrade being the main lever for extending real-world range.

**Files updated:** `docs/lora-aprs-reference.md` (full K2GIA-9 config, digipeat confirmation with log evidence, Bluetooth findings, IO15 caution, lora-aprs.live syslog gap), `known-issues.md` (Bluetooth pairing workaround, IO15 caution, APRSdroid single-profile limitation), `todos.md` (lora-aprs.live syslog fan-out, addressed-message test, FTRN hot-node investigation, Compy/Winlink RF test — the latter two from earlier conversation tonight, unrelated to the LoRa APRS work but captured same session).

## 2026-08-27 — Overnight K2GIA-9 log review, USB-to-cnjmesh1 hookup

Charles shared the K2GIA-9 serial console log that had been sitting open on his laptop overnight (21:05 Aug 26 through 19:38 Aug 27). Several findings that update/correct the previous session's docs:

**Addressed-message test (flagged as not-yet-done in the previous session) turned out to already be confirmed**, sitting unnoticed in the log: a real `::K2GIA-10 :` message went out at 22:20:45 and got ACKed back (with `RFONLY` in K2GIA-10's reply path — correct behavior) at 22:21:02. That todo item is resolved.

**Two more real, unattended contacts came in overnight** — N2YDC-1 (signal report) and N2YDC-5 (73/sign-off) — both auto-ACKed cleanly with nobody watching. K2GIA-9 is now clearly a real, discoverable, working station.

**Correction to last session's docs:** "CQ" as a literal message address isn't simply ignored/dropped everywhere as previously written. Two real stations (WA1PLE-4, N1DWM) DID receive it and sent back explicit `rej` responses — meaning some client software actively parses and rejects it as invalid, rather than nothing happening at all. Net result is the same (doesn't work as a broadcast), but the mechanism was documented incorrectly.

**The actual explanation for "I had to walk close to the tracker this morning" was found in the log, and it's not a range issue:** Bluetooth disconnected at 09:05:29 and simply never reconnected on its own for the rest of the day (10+ hours, confirmed by log silence through 19:38). Charles had been reasonably suspecting antenna/range problems and second-guessing whether K2GIA-9's Bluetooth was worse than his other LoRa nodes' — the real answer is simpler and more specific to this app/firmware combo: the connection just doesn't auto-reconnect once dropped, at all, regardless of distance. Walking closer and reopening the app was what forced a fresh connection attempt, not proximity itself fixing a weak signal.

**K2GIA-9 physically plugged into cnjmesh1's powered hub** (temporary — for stable power/testing, not a mobile deployment). Landed on `/dev/ttyACM2`, confirmed via `udevadm` to have its own distinct unique serial (`58EF088583`) — same CH340/QinHeng chip family as K2GIA-10 (`58EF089845`) but a genuinely different unit, so no KPC1/KPR1-style serial-collision risk. No existing service on cnjmesh1 reads this connection yet — pure power/parking for now.

**Broader conversation, unlogged elsewhere:** worked through a lot of "why is APRS confusing" ground — RF vs. APRS-IS being two genuinely separate layers stitched together, why LoRa's real advantage (low power, noise resistance, cheap hardware) doesn't show up when contact happens via internet gating anyway, and general reconsideration of whether to keep actively using LoRa APRS given the friction tonight versus the mature, populated 2m network already in place. No firm decision — Charles is sitting with it, leaning toward just leaving both K2GIA-9 and K2GIA-10 plugged into Pis for now and seeing what organically happens rather than actively driving usage.

**Files updated:** `cnjmesh1-operations.md` (K2GIA-9 added to USB device table), `docs/lora-aprs-reference.md` (addressed-message confirmation, overnight contacts, CQ-reject correction, Bluetooth no-auto-reconnect finding, USB-to-cnjmesh1 note), `known-issues.md` (Bluetooth no-auto-reconnect gotcha), `todos.md` (removed resolved addressed-message test item).

## 2026-08-28 — KPN6 finally documented on cnjmesh1 (previously invisible to every prior audit), local LoRa APRS neighbors discovered via MQTT

**KPN6 found and documented.** Charles was certain a full port-by-port USB audit of cnjmesh1 had been done and should show 2 more "Direct to Pi" devices beyond KPR1/Digirig. Extensive searching of every prior audit (the real Aug 7 one, which only covered 4 devices: LoRa APRS node/K2GIA-10, KPC1, KPR1, Digirig) found no trace of a 3rd/4th direct device. Turned out to be a genuine gap, not something mis-searched: ran a fresh `for dev in /dev/ttyUSB* /dev/ttyACM*; do udevadm info...` + `lsusb -t` sweep, which revealed `/dev/ttyACM1` — an Espressif native-USB JTAG/serial device (serial `90:70:69:84:1F:E0`), never mentioned anywhere in the repo under any name. Charles confirmed this is **KPN6** (the roof-antenna MeshCore/Meshtastic node, deliberately no-WiFi/network-unreachable by design). Its USB connection to cnjmesh1 had simply never been written down in any prior session, despite being live and connected the whole time. Documented in `cnjmesh1-operations.md`. Since KPN6 has a genuinely unique factory serial (unlike KPC1/KPR1's shared `0001`), a stable by-id symlink should auto-generate — no custom port-keyed udev rule needed, unlike the KPC1/KPR1 situation. Not yet verified whether anything currently references it via the raw `ttyACM1` path instead of by-id.

**KPN6 firmware updated 2.7.23 → 2.7.25** during this same session (both within the current stable branch — low-risk patch, no breaking changes, unlike 2.8.0-alpha which was evaluated and explicitly avoided due to its node-ID scheme change, opt-in-by-default telemetry/position, and self-documented bootloop risk).

**Real local LoRa APRS neighbors discovered, overturning the "nearest station is 30+ miles away" assumption.** While reviewing the `aprs-k2gia-10` MQTT topic (set up earlier this same session, after switching K2GIA-10 off APRS-IS entirely per Charles's decision — see below), live traffic showed K2GIA-10 hearing multiple real local stations directly over RF: **W2MMD-10** (repeatedly beaconing "GCARC Clubhouse," relaying Winlink gateway bulletins for W2KBF-10/-11, W2MMD-3/-4), **K2ZA-10** (whose packets show `W2MMD-10*` as a digipeat hop — a real multi-hop local LoRa mesh already in motion), and **AC2F-10** (another real LoRa APRS station, "LoRa APRS 433.775"). Since K2GIA-10's APRS-IS connection was off at the time this was observed, every one of these is confirmed genuine local RF, not internet-sourced. Note on timing: Charles clarified the MQTT tail session that produced this had actually been started the *previous* night, not same-day as initially assumed when reviewing the output — dating corrected here. Also clarified: KPN6 was only temporarily unplugged from cnjmesh1 (for the firmware upgrade, done on a laptop) and replugged into the exact same physical port — not moved to a different port.

**K2GIA-10 switched off APRS-IS entirely, by decision (earlier this session).** Reasoning: a 2m station (K2GIA-1) already provides IS access for Charles's own traffic, and since APRS-IS makes all packets equivalent regardless of origin once gated, a second device also gating to IS added nothing. Wanted to keep digipeating for the local LoRa mesh's benefit, just stop feeding IS. Done via K2GIA-10's WebUI (`http://10.0.0.74`, admin login): unchecked "Enable APRS-IS connection" and "Send beacon via APRS-IS" (left "Send beacon via RF" on). Also set Beacon Path to `WIDE1-1,WIDE2-1,RFONLY,NOGATE` (belt-and-suspenders) so that even if some other/future iGate hears K2GIA-10's own beacon, it's instructed not to gate it either — protects against nearby iGates other than K2GIA-10 itself, which the APRS-IS toggle alone can't cover. Also confirmed **Digipeating → Repeater Mode = "WIDE2 (+WIDE1) Digi"** was already correctly configured — settles a previously-unconfirmed question about whether K2GIA-10's digipeat function (separate from its now-disabled iGate function) was genuinely active.

**MQTT enabled on K2GIA-10** (separate from APRS-IS — this is the local cnjmesh1 broker, not internet-facing) — topic `aprs-k2gia-10`, credentials `somog`/(existing broker password), server `10.0.0.181:1883`. This is what surfaced the local-neighbor discovery above. "Send (also) iGate Beacon" left off, consistent with the RFONLY/NOGATE decision.

**Files updated:** `cnjmesh1-operations.md` (KPN6 added to USB device table with full audit evidence).

## 2026-08-30 — Real webhook leak & abuse incident, git history scrubbed, meshcore-bot found dead 9 days, new watchdog built

**The incident.** Charles committed two real Discord webhook URLs directly to `CLAUDE_CONTEXT.md` (for the LoRa APRS 70cm relay set up over the prior two nights). Within hours, an automated attacker found them — almost certainly via GitHub's public secret-scanning ecosystem, which actively watches the live commit stream for exactly this URL pattern — and abused both, posting `@everyone` spam, a self-promotional "join our Discord" invite, and inappropriate images through the compromised channels to 53 real members. The attacker's own message explicitly named the repo, the exact commit hash, and the target file, confirming the leak source directly.

**Immediate response:** Charles deleted both affected Discord channels, which destroys their webhooks instantly — this fully stopped the abuse, no further posts possible through that credential.

**Git history scrub, done properly.** Editing just the current file (as Charles initially did, redacting `CLAUDE_CONTEXT.md`) leaves the raw URLs sitting in old commits forever — a real gap, caught and explained clearly to Charles. Used `git filter-repo --replace-text` in a fresh clone to rewrite literal string matches across the *entire* history (290 commits), verified zero remaining occurrences via `git log --all -p | grep -c`, then force-pushed. Did this three separate times as the audit widened:
1. The two APRS relay webhooks (already dead, pure hygiene)
2. Two more real, still-**live** credentials found once actually looking: the "corescope-watchdog" Discord webhook (used by `disk-temp-watchdog` on cnjmesh1/2/3) and a "Spidey Bot" webhook reference
3. The `meshdev`/`large4cats` MQTT broker password, also found live in history, separately confirmed scoped to a local-only (non-internet-facing) Mosquitto broker with pub/sub-only access — real but lower-urgency than the internet-facing webhooks

**Important distinction repeatedly reinforced with Charles:** scrubbing git history stops *future* discovery — it does not revoke the actual live credential, and does not undo anything a bot may have already grabbed via a full repo clone before the scrub (a real, unresolvable unknown — no way to confirm either way, though Charles's own reasoning that mass-cloning full repos is likely too expensive for a high-volume automated scanner is a plausible, though unconfirmed, mitigating factor). The only thing that actually closes the risk is rotating the still-live credentials, which Charles explicitly deferred to a properly scheduled session rather than doing piecemeal tonight.

**Full webhook inventory captured** by walking both Discord servers' own Integrations pages directly (ground truth, not documentation-based) — MeshCore-NJ (9 webhooks) and Central & South NJ Meshtastic (6 webhooks, 4 overlapping in purpose with the first server). Found that "Spidey Bot" — the webhook the original leak-audit had flagged as needing rotation — doesn't actually exist anymore in either server; likely replaced/renamed at some point without a note being left. Also found **two webhooks Charles did not create** (`Meshmonitor - Roof dd2680e7`, `snj-wx-bot`), both by "compywiz" (Compy, from the Winlink conversation two nights prior) — flagged as explicitly not-to-touch without talking to him first.

**Agreed rotation process for when time is scheduled:** grep each of the three hosts (cnjmesh1/2/3, separately — independent filesystems) for a webhook's numeric ID before touching anything, since tonight repeatedly proved documentation/memory alone is unreliable (KPN6's USB connection went undocumented for an unknown period until an actual port audit found it two nights ago; "Spidey Bot" turned out to be stale). Once the real usage is confirmed, regenerate in Discord, Charles pastes the new URL directly in chat (never into a git-tracked file), live-edit the affected service file(s) via a direct command (e.g. `sed`) on each host, confirm the service actually posts with the new value, and never commit the real value anywhere.

**Separate finding, same session: meshcore-bot found dead for 9 days.** Charles noticed the 7:05am CentralNJ-MC weather report had stopped and went looking. `systemctl status meshcore-bot` showed `failed (Result: start-limit-hit) since Wed 2026-08-19 22:39:58 EDT` — silently dead for over a week, undetected until Charles happened to check the channel's own message history. Original crash logs had already rotated out of the journal, so root cause was never determined — but `sudo systemctl reset-failed meshcore-bot && sudo systemctl restart meshcore-bot` brought it back cleanly, confirmed via live `journalctl -f` showing normal RF reception, correct channel scoping (only *acting* on CentralNJ-MC despite passively *hearing* Public-channel traffic too, which is expected/unavoidable RF behavior, not a config bug), and `apscheduler` jobs running successfully with no errors. Real test of full recovery is tomorrow's actual 7:05am send.

**New watchdog built and deployed:** `meshcore-bot-watchdog` (`watchdogs/meshcore-bot-watchdog/` in git) — checks `systemctl is-active meshcore-bot` every 15 minutes via a systemd timer, posts to Discord only on a state change (dead → alerts once; recovered → confirms once), same pattern/style as the existing `ingest-rate-watchdog`/`disk-temp-watchdog`. Deployed live on cnjmesh1 tonight; webhook set via a live `sed` against the already-deployed `/etc/systemd/system/meshcore-bot-watchdog.service` file, per Charles's explicit preference going forward: **paste real webhook values directly in chat, apply them live on the host, never write them into any file that gets committed to git.** This directly closes the exact failure mode that caused the 9-day silent gap — same class of gap as the DNS-failure/16-day-silence incident that `mesh-discord-shim-watchdog` was built to catch back in early August.

**Deploy friction, unrelated to the watchdog itself:** cnjmesh1's local clone had stale pre-rewrite git history from before tonight's three force-pushes, causing `git pull` to fail with "divergent branches." Fixed with `git fetch origin && git reset --hard origin/main` (safe here — pure deployment clone, no local-only commits to lose). Worth remembering for any host that hasn't pulled since tonight's rewrites — same fix applies.

**Files updated:** `todos.md` (full incident summary + rotation todo + process), `session-log.md` (this entry), `watchdogs/meshcore-bot-watchdog/` (new, 3 files), `CLAUDE_CONTEXT.md` (redacted, documents the incident inline).

## 2026-09-01 — meshcore-bot weather alert truncation bug fixed, Fing Agent email-alert investigation (unresolved), small todos cleared

**Weather alert truncation bug found and fixed.** Charles noticed a live NWS alert on CentralNJ-MC read "🟠Severe Thunders Watch Kent til 12AM by NWS MOUN" — garbled abbreviations, not full text. This was already root-caused in an earlier session (referenced in `known-issues.md`) but never actually fixed: the daily forecast function got a chunking fix (let `send_channel_message` split long text into multiple mesh messages automatically) a while back, but the separate weather-*alert* function never got the same treatment — it still had hardcoded character-slicing (`event[:15]`, `office[:10]`, a 130-char single-message cutoff for the URL) left over from before the chunking fix existed.

Pulled the live file directly off cnjmesh1 (`~/meshcore-bot/modules/service_plugins/weather_service.py` — this is a separate project, not part of the `cnjmesh-scripts` repo, cloned fresh from `agessaman/meshcore-bot` upstream) and patched `_format_alert_compact` to remove all the manual truncation, matching the forecast's already-proven pattern of just building full text and letting the sender chunk it. Applied via a small, safe Python patch script (exact-match-or-abort, not a blind sed) run directly on the Pi — **this fix is NOT in the `cnjmesh-scripts` git repo**, since `meshcore-bot` isn't part of this repo at all; it only exists live on cnjmesh1's filesystem. Restarted the service, confirmed a clean startup via live log (weather service started, alert polling active, normal RF/routing traffic, no errors). Real confirmation is still pending — needs an actual NWS alert to fire and be observed at full length, not yet happened since the fix.

**meshcore-bot-watchdog confirmed still needed and correctly scoped** — this bug wasn't something the watchdog (built two nights prior) should have caught anyway; it only checks whether the service is running at all, not whether its output is correctly formatted. Discussed and confirmed no watchdog makes sense for this specific class of cosmetic-formatting bug — the real test is just watching the next genuine alert.

**Fing Agent explored as a possible peer-check replacement — real capability, but investigation left unresolved.** Confirmed Fing Agent is already installed and live on cnjmesh1 (`snap.fing-agent.fingagent.service`, single legitimate `fingagent.bin` process, stable since Aug 11 — the old "duplicate/live process" concern from a prior session's stale-agent investigation is resolved, there's only one). Confirmed via Fing's own help docs that Fing Web (browser-based, no install) is a real, working dashboard for the account, and that global email notifications are correctly configured (`Manage Account → Notifications`, `charles.somogyi@gmail.com`, "Summary email, grouped by event type").

**Did not resolve:** how to set up **per-device** email alerts specifically for cnjmesh1/2/3. Found `Notify on state change` and a bell icon on each device's detail page, but the bell only toggles on/off — doesn't appear to offer a channel choice (email vs push) the way the global Notifications page does. Where/whether per-device channel selection exists in the current Fing Web UI was not found before the session ended. Also unconfirmed: only `cnjmesh2` was directly seen in the device list (Raspberry Pi, `10.0.0.91`, correctly identified) — cnjmesh1 and cnjmesh3 were not directly confirmed present, though there's no specific reason to expect they're missing (Charles's two home networks, C4Somogyi 5GHz and C4Somogyi-24 2.4GHz, are very likely just two radios on the same underlying LAN, not genuinely segmented — but this is an assumption, not confirmed).

**Real, better long-term idea surfaced but not built:** Charles independently identified that peer-check's original false-alert problem was very likely router-reboot-driven (all Pis look "down" simultaneously to each other during a router blip, indistinguishable from a real outage from a LAN-local ping's perspective). Discussed a proper replacement pattern — external heartbeat services (Healthchecks.io, or self-hosted Uptime Kuma on a genuinely separate 4th device, not one of the 3 mesh Pis, to avoid recreating the same single-point-of-failure problem) — plus the deeper point that host-level pinging (Fing included) can never detect "the Pi is up but the actual service silently died," only service-level heartbeats (like `sjmesh-relay`'s existing pattern) can. Not started; logged as a real design idea in `todos.md`.

**Small todos knocked out this session:**
- Removed `hello-world` container (`zealous_joliot`) from cnjmesh2 — pure test cruft, `docker rm`.
- Confirmed cnjmesh3 already has the Docker log-rotation `daemon.json` fix in place (matches cnjmesh1/cnjmesh2) — no action needed, was just unverified until now.
- peer-check cosmetic rename ("APRS 2m (Graywolf)" → "Graywolf APRS 2M") — explicitly deprioritized, since peer-check itself is still disabled and the label wouldn't show anywhere until re-enabled.

**Also touched on, not acted on:** briefly discussed Meshtastic firmware 2.8.0 (alpha, major breaking changes — node-ID scheme, opt-in telemetry/position, new default modem preset) vs. 2.7.25 (safe patch within KPN6's current stable branch) for KPN6 — decided 2.8.0 wasn't worth the risk for what it offered, KPN6 stayed on 2.7.25 (upgraded from 2.7.23 two nights prior).

**Files updated:** `todos.md` (removed 2 completed items, updated Fing Agent entry with Sep 1 findings, added peer-check-replacement idea and Fing per-device-email as open items), `session-log.md` (this entry). **Not updated:** the actual `weather_service.py` fix lives only on cnjmesh1, not in this git repo — worth remembering that `meshcore-bot` as a whole is an external project, not tracked here, if a similar fix is ever needed again.

## 2026-09-02 — Fing per-device email alert investigation resolved

Continuation session focused solely on the Fing per-device email alert gap left open from Sep 1.

**Root cause of the confusion found:** Fing splits devices across multiple separate "networks" in its own model. `Home` is the one continuously monitored (badge: "Monitoring active") — this is what actually drives alerting/offline detection. `C4Somogyi`, `C4Somogyi-24`, and `Net 10.0.0.0/24` turned out to be stale one-off **manual scans** (7-11 months old, per their timestamps) with no live monitoring or alerting behind them at all. Charles had been looking at `C4Somogyi-24`'s manual-scan device list, which only showed cnjmesh2 clearly and made cnjmesh1/cnjmesh3 look plausibly absent — a red herring.

Switched to `Home`: all three Pis confirmed present and online. cnjmesh3 and cnjmesh2 were already correctly named; cnjmesh1 was present but auto-labeled "Fing Agent" (Raspberry Pi 4B Rev 1.5 — the box running Fing's agent software gets that generic label by default). Charles renamed it to `cnjmesh1` in the Fing UI during the session.

**Mechanism clarified (this was the actual unresolved question from Sep 1):** there is no per-device email-vs-push channel picker in Fing Web. It's two independent settings: each device's own `Notify on State Change` toggle (binary on/off, page: device detail → Notifications), plus one account-level `Manage Account → Notifications → Network Events → Email` checkbox that governs delivery channel for every device with alerts enabled. Confirmed via Fing's own help docs (`help.fing.com`, "Configure Device Alerts" article).

**Not yet done:** the actual toggling — `Notify on State Change` still needs to be turned on for cnjmesh1, cnjmesh2, and cnjmesh3 individually, and the Network Events email checkbox needs confirming. Session ended before doing this.

**Files updated:** `todos.md` (Fing entry rewritten with the resolved mechanism and narrowed remaining steps), `session-log.md` (this entry).

## 2026-09-02 (cont'd) — Fing per-device email alerts, fully resolved and configured

Follow-up to the earlier same-day investigation. Completed the actual configuration:
- Root cause of the missing-device confusion: `C4Somogyi`/`C4Somogyi-24`/`Net 10.0.0.0/24` in Fing are stale one-off manual scans (7-11mo old), not live-monitored. `Home` is the actual continuously-monitored network, and all three Pis (cnjmesh1, cnjmesh2, cnjmesh3) are present and online there. cnjmesh1 was showing as generic "Fing Agent" (it's the box running the agent) — renamed to `cnjmesh1` in the UI.
- Enabled `Notify on State Change` individually on cnjmesh1, cnjmesh2, and cnjmesh3's device pages (was off — default "Do not notify").
- Confirmed account-level `Manage Account → Notifications → Network alerts`: email address correct (`charles.somogyi@gmail.com`), and changed `Email format` from "Summary email, grouped by event type" to **"Single email for each event"** so an offline Pi triggers an immediate individual email rather than waiting for a digest.

**Status: DONE.** Fing will now send an immediate email (plus mobile push) if cnjmesh1, cnjmesh2, or cnjmesh3 goes offline. Removed from `todos.md`.

## 2026-09-02 (cont'd) — peer-check formally retired

Decision made: peer-check (Pi-to-Pi LAN ping monitoring, disabled since July 28) is retired for good, not just disabled. Root cause of its original false-alert problem (router reboots make every Pi look "down" simultaneously — indistinguishable from a real outage) makes plain ping-based peer monitoring structurally unreliable. Host-offline detection is now handled by Fing (per-device alerts confirmed working, see earlier entry today). Service/timer files left in place on cnjmesh2/cnjmesh3 (harmless, not cleaned up), but the approach itself won't be revisited.

Service-level heartbeat idea (catching a service silently dying while the host stays reachable — Fing/peer-check both blind to this) kept open as its own separate, low-priority todo, distinct from host-offline monitoring.

## 2026-09-02 (cont'd) — Monitoring picture consolidated, reviewed with Charles

Added a "Monitoring — Current State" section to `cnjmesh1-operations.md` summarizing the three-layer setup discussed and finalized today: Fing (host-level), watchdogs→Discord (service-level, 4 active), and peer-check (retired). Charles confirmed satisfaction with current coverage.

Flagged (not new information, just resurfaced as still-open) two real non-monitoring gaps worth prioritizing: the still-unrotated leaked credentials from the Aug 30 incident (corescope-watchdog webhook, meshuser/broker MQTT password — both confirmed live in git history, top priority per `todos.md`), and the unpatched Malla XSS (CVE-2026-43980). Neither addressed this session, no action taken — just re-flagged during the monitoring review.

## 2026-09-02 (cont'd) — Watchdog audit: graywolf-watchdog and graywolf-discord-watchdog pulled into git, aprs_monitor scoped out

Investigated the three services flagged as "no watchdog" in the monitoring summary written earlier today — turned out to be a stale claim, not accurate:
- **`graywolf-discord-watchdog.timer`** and **`graywolf-watchdog.timer`** were both already live on cnjmesh1 (enabled+active), predating this session (present in the July 24 CLAUDE_CONTEXT backup). Neither was ever committed to git. Pulled both scripts + service units + timer units off cnjmesh1 and committed under `watchdogs/graywolf-watchdog/` and `watchdogs/graywolf-discord-watchdog/`. `graywolf-watchdog` is alert-only (no auto-restart, PTT risk); `graywolf-discord-watchdog` auto-restarts on failure.
- **`aprs-monitor.service`** (the separate 48hr dead-air/crash checker for Graywolf) confirmed disabled+inactive, with no documented reason found anywhere in this repo's history for why. Charles clarified he doesn't want/need dead-air monitoring — he only needs to know if Graywolf itself is down, which `graywolf-watchdog` already provides. Decision: leave `aprs-monitor.service` disabled, not pursuing further.
- **`mesh-discord-shim`** confirmed as the one genuine remaining gap — Docker container, no watchdog ever existed for it. Not yet built.

**Files updated:** `todos.md`, `cnjmesh1-operations.md` (both corrected to reflect actual state), `watchdogs/graywolf-watchdog/*`, `watchdogs/graywolf-discord-watchdog/*` (new).

## 2026-09-02 (cont'd) — aprs_monitor.py dead-air check: rejected, closed permanently

Charles's explicit decision: APRS message traffic (or silence) is not a reliable indicator of Graywolf's health — a quiet channel doesn't mean anything is broken. The 48hr dead-air check in `aprs_monitor.py` is therefore the wrong monitoring approach, not just deprioritized. `graywolf.service` being up (already confirmed via the now-git-committed `graywolf-watchdog.timer`) is sufficient for what Charles needs. `aprs_monitor.py` stays disabled permanently — closed, not revisit-later.

## 2026-09-02 (cont'd) — mesh-discord-shim protocol scope was undocumented; confirmed MeshCore

Charles correctly flagged that neither the existing docs nor this session's earlier explanation actually stated which mesh protocol `mesh-discord-shim` covers — a real documentation gap, not a nitpick. Confirmed via live logs (`docker logs mesh-discord-shim`): it subscribes to pubkey `a8c40bf3`, which is the MeshCore Observer (WisMesh Pocket Mini). Logs show `advertisement` and `channel_msg_recv` events. **Confirmed: MeshCore-only, unrelated to Meshtastic or APRS.** `cnjmesh1-operations.md` updated in both places this service is mentioned to state the protocol explicitly going forward, not just "what it does."

Container name in docs was also stale — `docker logs mesh-discord-shim-mesh-discord-shim` failed; actual container name is just `mesh-discord-shim`.

## 2026-09-02 (cont'd) — mesh-discord-shim-watchdog built

Charles wants a watchdog on everything, no exceptions. Built `mesh-discord-shim-watchdog` from scratch (`watchdogs/mesh-discord-shim-watchdog/`), matching existing repo conventions (JSON state file, Discord alert-only-on-state-change, 24hr cooldown, systemd timer every 5 min). Two checks: (1) is the `mesh-discord-shim` Docker container actually running (`docker inspect`), (2) has it logged any event in the last 30 minutes (`docker logs --since`) — a log-freshness heuristic rather than a true heartbeat file, since the container doesn't have one. Deliberately NOT modeled on the rejected APRS dead-air approach: MeshCore advertisement events are frequent/automatic (multiple/minute observed), so 30min total silence is a much stronger signal than APRS message-volume silence ever was — documented this distinction directly in the script and README so a future session doesn't confuse the two or second-guess the threshold.

**Not yet deployed** — code is in git, but hasn't been copied to cnjmesh1 or enabled via systemctl. Deploy steps documented in the watchdog's own README.

## 2026-09-02 (cont'd) — mesh-discord-shim-watchdog deployed, hit the known NODE_LABEL quoting bug again

Charles deployed the new watchdog to cnjmesh1 and confirmed it working (`container=ok log=ok`). Hit the exact same `Environment=NODE_LABEL=Node 1` unquoted-space bug previously documented for cnjmesh2/cnjmesh3 in July (`systemd` silently truncates at the space, dropping everything after it — confirmed in output as `Invalid environment assignment, ignoring: 1`, label showed as bare "Node" instead of "Node 1"). Fixed in git by quoting: `Environment="NODE_LABEL=Node 1"`. Deployed webhook uses the still-unrotated corescope-watchdog webhook (see HIGH PRIORITY item in todos.md) — Charles's explicit choice, flagged before proceeding, not committed to git (`.env`, gitignored).

**Still needs on cnjmesh1:** re-copy the corrected `.service` file and restart the timer (see next chat turn for commands).

## 2026-09-02 (cont'd) — mesh-discord-shim-watchdog confirmed working; all identified monitoring gaps closed

Charles confirmed clean output after the NODE_LABEL fix: `Node 1: container=ok log=ok`, no errors. Watchdog is deployed and running on its 5-minute timer.

This closes out the full "watchdog on everything" pass from today: `graywolf-watchdog` and `graywolf-discord-watchdog` (already existed, now in git) plus `mesh-discord-shim-watchdog` (built new today) means all three services originally flagged as gaps now have working, git-committed watchdogs. `cnjmesh1-operations.md`'s monitoring summary updated to list all 7 active watchdogs and reflect zero known gaps as of today (CoreScope local-source and the still-unrotated corescope-watchdog webhook remain separately tracked, non-monitoring items).

## 2026-09-02 (cont'd) — cnjmesh1 backup taken, pulled off-Pi, verified

Ran `cnjmesh1-backup.sh` — clean run, all 10 components confirmed present and passing minimum-size checks (`/opt/stacks/`, meshing-around, graywolf-discord, cloudflared config, Graywolf DB, mesh-discord-shim DB, Postgres dump, Malla DB, CoreScope DB, MySQL dump). Archive: `cnjmesh1-backup-2026-09-02_2036.tar.gz`, 162MB.

Pulled via `pull-cnjmesh1-backup.ps1` on Charles's laptop — confirmed success, 162MB in 57.5s, landed in `C:\Users\charl\OneDrive\Documents\cnjmesh-backups\`. Script also checked cnjmesh3 in the same run: already up to date locally, but that backup itself is dated `2026-07-26` — over a month old, worth a fresh cnjmesh3 backup at some point (not done today, cnjmesh1-only session).

`docs/backup-runbook.md` was stale (dated July 12, didn't mention the Aug 6 Malla/CoreScope/MySQL additions or the Aug 11 verification step) — corrected to reflect the script's actual current coverage.

## 2026-09-02 (cont'd, late) — CoreScope "No packets from meshomatic" banner flagged as recurring nuisance

Charles reports this banner (currently showing 22,127 min / ~15.4 days) has been recurring for months and wants it resolved permanently — open to either removing the MeshOmatic source from CoreScope entirely, or contacting the MeshOmatic owner first to understand why the feed's been quiet. Reminded him of the important historical nuance: this specific banner was once confirmed a red herring unrelated to CNJ's own data health (CoreScope pulls from `local`/`letsmesh-us`/`letsmesh-eu` independently), though the one real 8-day outage that DID matter (the `local`-source-misconfigured-to-localhost bug) also happened to coincide with this banner showing a large minute count at the time — so historically the two have looked similar without actually being the same issue. No config change made tonight — deferred to a future session, logged in `todos.md` with both options and the next diagnostic step (pull CoreScope's current `config.json`).

## 2026-09-02/03 (late) — SJMesh missing from Meshview node graph: root cause found (relay topic omission, NOT the flood fix)

Charles noticed SJMesh nodes no longer appear on `meshview.cnjmesh.me/nodegraph` and asked whether the MQTT connection was gone. Investigated against git rather than guessing.

**Root cause:** the `msh/US/2/e/SJMesh/#` topic — added deliberately to the native Mosquitto `sjmesh` bridge on Aug 9, 2026 (after diagnosing why KPN6 test messages weren't reaching SJMesh's community) — was never carried into `sjmesh-relay/relay.py` when the relay permanently replaced that bridge on Aug 14. Confirmed by reading the committed relay source: `SUBSCRIBE_TOPICS` contains only the two CentralNJ patterns. **This was an omission during the bridge→relay swap, not a deliberate anti-flood scoping decision** — Charles pushed back on an earlier framing of mine that conflated this with the Malla dedup/flood work, and he was right to: `BLOCKED_TOPICS` is surgical (exactly three loop-node IDs, `!699a9390`/`!698574b0`/`!db51bb30`, on their CentralNJ paths only), and the SJMesh channel was never implicated in the flood.

Also corrected an earlier overstatement of mine: I'd described the narrowed scope as "never supposed to be permanent," which contradicts the record — the native bridge was disabled intentionally and permanently, with the relay as its designed replacement. The accurate framing is that the architecture change was permanent by design, but its side effect on Meshview's node graph was never documented or considered at the time.

**Planned fix (deferred to next session, not applied):** add `("msh/US/2/e/SJMesh/#", 0)` to `SUBSCRIBE_TOPICS`, plus defensive SJMesh-path variants of the three blocked node IDs. **Must also verify** Meshview's own independent `[mqtt] topics` list in `~/meshview/config.ini` includes the SJMesh topic — relaying into the local broker only helps if Meshview subscribes to it. Full detail in `todos.md`.


## 2026-10-13 — Handoff merge 1/6: K2GIA / K2GIA-10 range tests, Graywolf API, Meshview/Malla coverage (source chat Jul 24-25, 2026; follow-ups Oct 9 and Oct 13)

Source: handoff file `handoff-k2gia-lora-range-tests-meshview-malla-2026-10-13.md`, merged by a Claude Code session on Oct 13. Nothing was run on any equipment to produce it or to merge it. Existing Jul 24-26 session-log entries are accurate and were not edited; this entry records what the handoff adds or corrects.

**What the handoff says happened (tags as in the handoff):**
- Jul 24: UV-5R M moved from roof antenna to a small whip (~16:54, [S]); K2GIA CQ sent ~16:57 [S]; K2GIA-10 connected to the roof antenna that evening [S]. aprs.fi showed neither CQ [V]. Result inconclusive: aprs.fi shows only gated packets.
- Jul 24: Graywolf API cookie-login method worked out; packet buffer had aged out the 16:57 CQ [V].
- Jul 24/25: the repo push of this chat landed as commit `ccf3d18` (Jul 26 18:31 UTC); the hash chat reported (`fbbfc76`) differs because the Aug 30 `git filter-repo` scrub rewrote history [V for `ccf3d18` existing, I for the cause].
- Jul 25 20:25 EDT cnjmesh1 health check: up 1d 22:57, load 1.27/1.39/1.37, 43.8 C, throttled=0x0, 12 containers up, disk 39% [V]. Jul 25: Charles decided not to enable MQTT on KPN6 [V].
- Jul 25: Meshview compared against MTX1's; Malla "gateway diversity" shown as 1 [S]. A dead-Mosquitto-bridge theory was floated and never confirmed.
- Oct 8-9: APRSThursday net log shared; assistant said K2GIA was absent after reading only page 1 (incomplete check). Oct 13: GitHub push troubleshooting (see merge 5/6).

**Corrections recorded by the handoff (earlier assistant errors):** K2GIA and K2GIA-10 were conflated repeatedly; "Pushed fbbfc76" was later wrongly doubted (it landed as `ccf3d18`); a bearer-token Graywolf method was guessed wrongly; "nothing heard it" should read "nothing relayed it to APRS-IS"; the dead-bridge explanation is unproven.

**Conflicts with the repo, flagged and NOT silently resolved:** (1) `todos.md` "Meshview ad-hoc Python processes" is stale — Meshview is systemd (`install-map-cnjmesh1.md`); update note added to `todos.md`. (2) `todos.md` Aug 16 SBNJ/FTRN-siting explanation vs. session-log ~2093 "dead mosquitto bridge" theory — both left; todo added saying the bridge theory is unproven. (3) UV-5R M antenna location now unknown — todo added. (4) Handoff proposes rewording `CLAUDE_CONTEXT.md` step 5 (token reminder) — see merge 3/6 and 5/6, handled once there.

**Docs updated:** `known-issues.md` (3 APRS bullets), `todos.md`, `docs/aprs-2m-graywolf-reference.md` (Graywolf API section), `docs/lora-aprs-reference.md` (Jul 24 test result).


## 2026-10-13 — Handoff merge 2/6: APRS messaging (TD-H9 / KISSLink / APRSdroid / Graywolf) (source chat Aug 20-24, 2026; follow-up Q&A Oct 5-13)

Source: `handoff-aprs-td-h9-messaging-2026-10-13.md`. No equipment touched in the merge. The handoff says the Aug 23-24 doc pushes it made (known-issues, k2gia-5 reference, field reference, ODmaster bug doc, manuals, Icom reference) succeeded and already exist in the repo; no repo write was attempted by that chat after Aug 24.

**What happened (per handoff):** Aug 23: KISSLink at K2GIA-7 sent a correct `::ADDRESSEE:text{id` packet, digipeated by KB2EAR-13 and ACKed in ~3 s [V]; TD-H9 squelch 0 to 1 stopped hiss [S]; APRS Messenger failed until SSID field changed from 1 to 7 [V]; APRSdroid sent nothing until Start Tracking was on [V]; APRSdroid server changed to `rotate.aprs2.net` [S]. Aug 24: TidRadio said the ODmaster messaging fix is planned for Android 2.6.5 [V repo]. Oct 5-13: Q&A only (Graywolf vs TD-H9 TNC, Ramble, PocketCHIRP BLE-KISS-to-TCP router, APRSPH Messenger, dl1gkk article) — no system changes. An APRS connection primer was written to a scratch file Oct 8 and **never committed; its text is not in this merge** (not provided).

**Changes made by Charles on his own devices:** squelch, KISSLink/Messenger identity, SSID field, APRSdroid server + Tracking + SmartBeaconing fast speed. The corrected APRS-IS filter was never entered. "Upload RF-heard packets" on K2GIA-7 not changed.

**Conflicts / flags:** (1) the repo's "settled" APRS-IS filter is probably wrong (OR semantics) — update notes added, old text kept, tagged [S]; (2) `docs/aprs-bulletins-and-bridging-reference.md` IS-Companion "open issue" is stale (resolved Aug 23 per `known-issues.md`) — note appended; (3) `todos.md` "K2GIA-9 on order" is stale — note appended; (4) public-repo exposure of passcode, home coordinates and a retailer order number — flagged in `todos.md`, **not scrubbed** (needs Charles's decision); (5) "Upload RF-heard" default vs. actual device state — todo added.

**Corrections (earlier assistant errors per handoff):** a fabricated Play Store link was given; Messenger failure cause guessed wrongly first (message-ID dedup; real cause SSID field); IS Companion "Disconnected" misread as a bug; the "settled" filter was wrong; Kelvin's bridge first dismissed as Windows-only; "tracker supports BLE KISS" stated as if it applied to K2GIA-9 (unproven); a fresh chat wrongly guessed the repo is private.

**Docs updated:** `known-issues.md`, `todos.md`, `docs/k2gia-5-aprsdroid-reference.md`, `docs/aprs-bulletins-and-bridging-reference.md`, `docs/td-h9-app-field-reference.md`.


## 2026-10-13 — Handoff merge 3/6: CNJ Mesh ops, APRS (Graywolf/LoRa/check-in nets), backups, GitHub push breakage (source chat Sep 2 - Oct 13, 2026)

Source: `handoff-cnjmesh-ops-aprs-github-2026-09-02-to-2026-10-13.md`. Nothing run on equipment in the merge. The Sep 2-3 work (Fing alerts, peer-check retirement, watchdog audit, mesh-discord-shim-watchdog, cnjmesh1 backup, CoreScope meshomatic banner, SJMesh root cause) is already logged above in this file and was not duplicated.

**New in this handoff:**
- Sep 2-3 (SD image): `dd | gzip` of cnjmesh1 `/dev/mmcblk0` to the laptop started after a sudoers prep step; completion never confirmed; sudoers rule not documented. See `docs/backup-runbook.md` update note.
- Sep 22: Charles asked about a Discord post on a "moricef" Graywolf fork with LoRa APRS "RXT". The first analysis wrongly treated the screenshots as his own environment; he corrected that (they came from Discord). Outcome: watched, not adopted — note added to `docs/lora-aprs-reference.md`. The note was committed in that chat as `3b87611` and never pushed.
- Sep 23: weekly APRS check-in nets (HOTG/ANSRVR, KV50S Fri, Hamfinity Sun, SARES Tue) documented — committed in that chat as `1a9426e`, never pushed; corrected text is in `docs/aprs-bulletins-and-bridging-reference.md`. Two patch files for `3b87611`/`1a9426e` were delivered Oct 5; whether they were applied is unknown.
- Sep 22 - Oct 5: every push from that cloud chat failed with HTTP 403 "not in this session's authorized repository set" (proxy-injected credentials only; a pasted token made no difference). Probable cause: GitHub connector not linked / repo not attached to the session [I]. Reads still worked. Repo last commit before this merge: Sep 6 (`97249af`).

**Corrections recorded in the handoff (earlier assistant errors):** mesh-discord-shim protocol was undocumented (MeshCore-specific; fixed Sep 2); NODE_LABEL unquoted-env bug recurred; RXT screenshot misattributed; "LoRa APRS will never be Graywolf-native" overclaimed; "stock" firmware/Graywolf unsupported by the repo; the Sep 23 net doc had several invented details (Charles "participates occasionally", Mike "runs" the net, Malaysia, "all run a full UTC day", "routes over APRS-IS", the `CQ`-addressee-workaround claim) — removed in the corrected text; Tuesday time conversion wrong (is Mon noon to Tue noon EDT); the Sep 24 "sessions have a baked-in authorized-repo list" explanation was a guess; the Oct 5 fallback told Charles to run `git am`/`git push` himself, violating the repo's hard rules.

**Conflicts flagged:** (D1) Graywolf watchdog "disabled" vs "active alert-only" in `cnjmesh1-operations.md` — note added, not resolved; (D2) backup-runbook says SD image not documented vs attempted — note added; (D3/D4) `CLAUDE_CONTEXT.md` token workflow and reminder step — see merge 5/6; (D5) `CQSRVR` unexplained in `docs/lora-aprs-reference.md` — note added; (D6) `cnjmesh1-operations.md` header date stale — bumped; (D7) session-log Jul 14-15 "unsubscribed from HOTG" wording — clarified in the nets table note.

**Docs updated:** `docs/lora-aprs-reference.md`, `docs/aprs-bulletins-and-bridging-reference.md`, `docs/backup-runbook.md`, `cnjmesh1-operations.md`, `todos.md`.


## 2026-10-13 — Handoff merge 4/6: APRS RX recovery + GitHub push investigation (source chat Sep 24 and Oct 13, 2026)

Source: `handoff-aprs-github-2026-10-13.md`. No equipment touched in the merge. Much of its Sep 24 portion is [S] (taken from a pasted summary of the earlier chat).

**Sep 24 (EDT):** K2GIA-1 Graywolf RX dead (RX 14 vs TX 1738, DCD dark, ~120 Bad FCS, cpal/ALSA POLLERR flood) [S]; RT-scheduling override added, no effect [S]; `graywolf-discord.service` restarted 15:50 [V journal]; by-id creation times show the hub devices re-enumerated ~15:51 and the Digirig replugged ~15:55 [V times, I interpretation]; Digirig replug restored RX at once [S]; `ls -l /dev/serial/by-id/` at 16:25 showed the swapped ACM numbers and Digirig on ttyUSB3 [V]; `CQ HOTG` (16:32) and `U HOTG` (16:37) to ANSRVR succeeded [V]; ANSRVR rows show "rejected / retry budget exhausted" though they worked [V]; 19:07 CQ message reached Discord per Charles [S].

**Oct 13:** GitHub push investigation — cloud session push fails with HTTP 403 from the git proxy even with embedded tokens; `gh api` says "Use add_repo", which doesn't exist in that session; matches public issues #84581/#96609 [S]. Claude GitHub App installed Oct 13 and claude.ai shows "GitHub Integration" connected, but push still failed in that chat. Local commit `45ca39f` (Digirig wording in `cnjmesh1-operations.md`) existed only in a temporary container; its `.patch` **was not supplied** to this merge, so that wording change was not applied.

**Contradictions with repo, handled by appended notes (old text kept):** POLLERR "cosmetic/TX-iGate unaffected" in `known-issues.md`, `cnjmesh1-operations.md`, `docs/aprs-2m-graywolf-reference.md`; `todos.md` RT-scheduling "not yet tried"; `todos.md`/session-log "PTT by-id pinning not done" vs. DB already by-id; USB table ACM0/ACM2 swapped; KPC1/KPR1 `0001` ambiguity; session-log ~2316 records OTA only in the bridge BLOCKLIST while the script lists ANSRVR, 9W2KEY-12, CT7AQH-5 and OTA; `docs/lora-aprs-reference.md` CQ line; `CLAUDE_CONTEXT.md` push workflow (note added, line 37-38 left).

**Corrections recorded by the handoff:** "PTT on by-id since June 1" unsupported; "CQ is a general-query address" not established (repo says CQ is treated as an invalid addressee); ttyACM0/58EF088583 is K2GIA-9 per repo; KPC1/KPR1 can't be told apart by by-id; a browser site-permission changelog attribution was wrong; an assumption that a new session type would accept the GitHub App install was a guess.

**Docs updated:** `known-issues.md`, `cnjmesh1-operations.md`, `docs/aprs-2m-graywolf-reference.md`, `docs/lora-aprs-reference.md`, `CLAUDE_CONTEXT.md`, `todos.md`.


## 2026-10-13 — Handoff merge 5/6: KPR3 / KPC2 cutover to 500 kHz (MeshCore) (source chat Oct 4 - Oct 13, 2026; main work Oct 11)

Source: `handoff-kpr3-500khz-cutover-2026-10-13.md`. No equipment touched in the merge; every change below was made by Charles in the MeshCore phone app. That handoff's own repo read was partial (`docs/` unread), so several of its "repo has nothing" claims were checked here — see conflicts.

**Timeline (Oct 11 unless noted):** Oct 4 asked whether a MeshCore node can have TX turned off; Oct 11 asked how to silence KPR3 during the Yagi swap (no documented TX-disable for repeater firmware; `set repeat off` / `tempradio` / lower `set tx` offered, unverified); 9-element Yagi on a ~13 ft mast; decision to move to 910.525 MHz / 500 kHz / SF10 / CR5 (values from Tck); KPR3 changed and rebooted twice, KPC2 changed and rebooted; KPC2 briefly returned to 62.5 to regain admin access, then to 500; KPC2 on 500 saw W Boro and KB2EAR; View Path ~8:04 PM showed KPR3 repeating at 7.0 dB, 1 hop; remote admin login from KPC2 to KPR3 still fails (unresolved). "KPR3 heard at 5:34 PM" was KPC2's own reply to a 62.5 login, not a KPR3 broadcast (Charles corrected the assistant).

**End state:** KPR3 and KPC2 on 500 kHz; KPR1, KPR2, KPC1, Observer on 62.5 kHz [S]. KPR3 TX power unknown. Nothing changed on Pis, KPR1/2, KPC1, Observer.

**Corrections recorded by the handoff:** `flood.advert.interval 0` is invalid (range 3-168 h); the "Yagi forces ~18 dBm" claim was wrong (EIRP cap 36 dBm per the thread, CFR unverified); the back-lobe/range explanation of the failed login is unproven and probably wrong; the missing reboot-confirmation warning; one blank reply.

**Conflicts with repo:** KPR3/500 kHz new (true). Claim "no 910.525/62.5/KPC2 anywhere" false (`docs/meshcore-repeater-settings.md`, `docs/nyme-sh-summary.md`, `docs/nws-weather-bot-reference.md`). KPN2/KPC2 are the same T-Deck per session-log Aug 8 — handoff's "KPR2/KPC2 canonical, KPN2 old label" is consistent. KPR1 "retired" vs "not retired" pre-existing inconsistency in `cnjmesh1-operations.md`. Observer model naming inconsistent. README B2 "match the regional settings" now has concrete values (update note added).

**Docs updated:** `cnjmesh1-operations.md`, `docs/meshcore-repeater-settings.md`, `known-issues.md`, `todos.md`, `README.md`.


## 2026-10-13 — Handoff merge 6/6: KPN2 (T-Deck Plus) WiFi / IP reservation + T096 battery connector (source chat Oct 9 - Oct 13, 2026)

Source: `handoff-kpn2-wifi-tdeck-2026-10-09.md`. No push was attempted in that chat; the repo had no way to receive its findings. The merge touched no equipment.

**Timeline (Oct 9, ET):** Charles asked how to identify KPN2 on home WiFi to reserve its IP. `docker logs mosquitto` on cnjmesh2 showed no `meshuser` hits; `arp -a` on cnjmesh2 showed only CJG1 (10.0.0.18) and CJG2 (10.0.0.234). Before/after ping-sweep diffs showed no new ESP32 — the T-Deck was off / its WiFi U.FL antenna had popped off inside the case; reseated. WiFi still 0.0.0.0 with correct-looking settings. **Root cause found ~11 PM: a trailing space after the SSID** (`C4Somogyi-24 `). Retyped without it, saved, WiFi connected. `ping 10.0.0.140` + `arp -a` on cnjmesh2 confirmed `esp32s3-CEC314`, MAC `80:b5:4e:ce:c3:14`; DHCP reservation set in the Xfinity app and router rebooted; IP confirmed in the phone Meshtastic app. Phone TCP connection to 10.0.0.140 stuck on "Connecting"; browser "Unable to connect" — MUI holds the single client slot (confirmed on the community Discord). BaseUI switch attempt (Settings -> shutdown menu -> Bluetooth icon programming mode -> press-hold) rebooted, outcome ambiguous. Separate topic: Heltec T096 battery connector (JST SH 1.25 mm vs the 10,000 mAh pack's PH2.0). Oct 13 17:17: handoff requested.

**Real changes:** SSID corrected on KPN2 via Meshtastic web client (USB) [V]; DHCP reservation in the Xfinity router [V]; WiFi antenna reseated [V]. No Pi, container, service or repo change.

**Conflicts / flags:** (1) The handoff says the repo has no mention of KPN2, its IP or MAC — false for `session-log.md` (July node table, line ~53; Aug 8 entry) and `CLAUDE_CONTEXT-backup-2026-07-24.md`; true only for `cnjmesh1-operations.md`, now fixed. (2) Handoff says KPN2 "does NOT connect to cnjmesh1/cnjmesh2 Mosquitto" and uses an "external broker", but only cnjmesh2's logs were checked and `mqtt.cnjmesh.me` (CNJ's own public broker) also uses `meshuser` — unverified, flagged. (3) todos Alfa-antenna and `meshuser` rotation items given dependency/clarification notes. (4) Firmware `2.7.15.567b8ea` dev vs stable `2.7.19` is [I]; the handoff's stable-version claim was not re-verified here.

**Corrections recorded by the handoff:** 10.0.0.234 was first declared KPN2 (it is CJG2); `http://10.0.0.140` was never going to work; `meshuser` traffic was never going to appear in cnjmesh2's local Mosquitto; T096 is Heltec, not LilyGo; BaseUI success is unproven; Bluetooth programming mode cannot coexist with WiFi. The Bluetooth programming-mode PIN shown in that chat was intentionally not recorded here.

**Docs updated:** `known-issues.md`, `cnjmesh1-operations.md`, `todos.md`.

## 2026-10-13 (later) — Cleanup of the handoff merge, at Charles's direction

Five deliberate edits to existing lines, one commit each (no history rewrite, no force-push):
1. `cnjmesh1-operations.md` "APRS Reference": the Digirig line ("check current path with `udevadm` ... paths shift after USB reconnects") replaced with `ls -l /dev/serial/by-id/` guidance and the conditions under which USB indexes renumber. The Oct 13 merge note was changed to say the line was corrected; the missing `.patch` is no longer pending.
2. Retailer order number and full personal name removed from `docs/td-h9-odmaster-aprs-messaging-bug.md` (the sentence that a full bug report with packet evidence was sent was kept). Same full name removed from the "Who You're Talking To" line in this file and in `CLAUDE_CONTEXT-backup-2026-07-24.md`. Past git history still contains the old text and was not rewritten.
3. `CLAUDE_CONTEXT.md`: step 5 of "How to End Each Session" (token reminder) removed; Charles manages his own tokens.
4. `todos.md`: the note naming a second GitHub account replaced by "The repo owner account is charlessomogyi-eng; make sure that account is the one logged in."
5. `todos.md` "DECISION NEEDED — public repo": order number/name marked done; APRS-IS passcode deliberately left (derived from the callsign by a public algorithm); coordinates item left open.

Not changed (flagged for Charles): personal email in an earlier entry of this file, WiFi SSID and Pi usernames containing his surname, and the K2GIA-1 coordinates.

## 2026-10-13 (evening; merged Oct 14) — Handoff merge 7: Observer (cnjmesh3) moved to 500 kHz

Source: `handoff-observer-500khz-2026-10-13.md`, a follow-on to the KPR3/KPC2 cutover (merge 5/6). About 10:30–10:41 PM Eastern Oct 13 (02:30–02:41 UTC Oct 14). Everything below was run by Charles on cnjmesh3; tags per the handoff ([V] pasted output). No equipment touched in the merge.

**What was run on cnjmesh3:** stopped `meshcore-packet-capture` (up 2 months, healthy; also `meshcore-mqtt-bridge` running); `meshcore-cli infos` showed companion firmware v1.16.0-07a3ca9, tx_power 22, radio 910.525 / 62.5 kHz / SF7 / CR5; `set radio 910.525,500,10,5` -> `ok`, read-back 910.525 / 500 / SF10 / CR5 with no reboot needed; reboot test, settings still held (reboot itself unproven); restarted the capture container: 4/4 brokers, packets within ~5 s, more after a final restart ~02:40 UTC. 255,241 packets had been captured before the first stop (since the container's 2-month uptime).

**Finding — Observer clock ~27 h ahead of the Pi:** +100,693 s at 02:32 UTC, +97,027 s after reboot (offset shifted ~1 h, rate correct). `clock sync` -> "No time sync needed"; setting the time -> `ERR_CODE_ILLEGAL_ARG` (6); the capture tool never corrects a clock that is ahead. Brokers still accept JWT logins. Effect on the Observer's own adverts/messages unknown; reset method unproven (full power cycle untried).

**Doc handling:** the KPR3 handoff's network-split entries in `known-issues.md` and open items in `todos.md` were **updated in place** (no second entries), as asked. New: Observer clock known issue, Observer node row and radio-change runbook in `cnjmesh1-operations.md`, CoreScope-UI and clock todos. Unchanged: the Observer model conflict (v2 vs plain vs Mini) — handoff says revision still unconfirmed; `install-map-cnjmesh3.md` (nothing about the container or device changed; refresh only if a fresh date is wanted); `README.md` generic Observer wording (optional per the handoff). The Observer's advertised lat/lon was deliberately not recorded. Packet `type` numbers in the capture log were not interpreted.

**Still open (also in `todos.md`):** KPR2 to 500 kHz (method not chosen), KPR1 and KPC1 still on 62.5, KPR3 remote-admin login from KPC2 on 500 kHz, Observer clock, CoreScope UI check.

## 2026-10-14 — Handoff merge 8: KPR2 moved to 500 kHz (cnjmesh3)

Source: `handoff-kpr2-500khz-2026-10-14.md` (follow-on to merges 5 and 7). About 10:27–10:53 AM Eastern Oct 14 (14:27–14:53 UTC). Everything was run by Charles on cnjmesh3; no equipment touched in the merge. Existing known-issues/todos/ops entries were updated in place.

**Steps [V]:** `docker stop meshcore-mqtt-bridge` (it holds KPR2's port); `meshcore-cli infos` -> "No response ... use -r" (KPR2 is repeater firmware); `meshcore-cli -s $K -r` console; `get radio` -> `910.5250244,62.5,7,5`; `set radio 910.525,500,10,5` -> "OK - reboot to apply" (a 120 s timeout then cut the session before any reboot); after reconnecting, `get radio` already showed `...500,10,5` **before any reboot** (so it reports the saved value only); `reboot` twice left the console connected with no error (unexpected); KPR2's buttons didn't work as expected; Charles also power-cycled the Observer; 14:49 UTC `docker restart meshcore-packet-capture` (reconnected to 4 brokers); ~14:50 `get radio` still 500, `advert` -> "OK - Advert sent"; 14:53 `docker restart meshcore-mqtt-bridge` (healthy, "MeshCore CONNECTED ... /dev/ttyACM1"). **The bridge was down ~25 min, so KPR2's MQTT feed has a gap.**

**Evidence it is on 500 kHz [I, not proven]:** the Observer logged a type-4 advert at 14:50:18 UTC at -25 dBm (134 bytes) with relayed copies at -53/-115/-91 dBm; earlier packets from 14:49:32 had a ~-23 dBm copy, probably KPR2 already repeating. The log doesn't name the sender. Whether/when KPR2 rebooted is unknown.

**Other findings:** the Observer clock is still ~26.9 h ahead after a power cycle (disproves the earlier hypothesis); the capture container logged 1,232 packets overnight on 500 kHz; `meshcore-mqtt-bridge` sends a companion handshake to a repeater that doesn't answer it — what it really gets from KPR2 is unclear (low-priority todo, predates today).

**Corrections recorded by the handoff:** the assistant wrongly expected the console to drop on `reboot`; wrongly wondered whether KPR2 was companion firmware (repo already said repeater); suggested a power switch the bare V4 doesn't have; suggested a power cycle would reset the Observer clock.

**Docs updated:** `known-issues.md` (split entry, feed entry, clock entry, new repeater-console entry), `todos.md` (KPR2 item, clock item, two new items), `docs/meshcore-repeater-settings.md`, `cnjmesh1-operations.md` (status line, KPR2 entry, runbook). Not changed: `install-map-cnjmesh3.md`. Open: confirm KPR2 on 500 (second advert or CoreScope), KPC1 and KPR1 still on 62.5 (confirm), KPR3 admin login, Observer clock, bridge/KPR2 data question; carried: KPR1 "retired" wording and Graywolf watchdog Pi check, Tilly bridge, SJMesh relay fix, meshomatic decision, credential rotation.

## 2026-10-14 (later) — Handoff merge 9: KPC1 cutover, weather-bot outage, watchdog findings

Source: `handoff-kpc1-bot-watchdog-2026-10-14.md`, ~10:27–11:17 AM Eastern (14:27–15:17 UTC) Oct 14. Run by Charles; no equipment touched in the merge. KPR2 and the Observer clock were already merged (merge 8). Existing entries updated in place.

**KPC1 [V]:** `/dev/kpc1 -> ttyUSB2`, `/dev/kpr1 -> ttyUSB0` (symlinks Sep 24 15:52); `infos` on `/dev/kpc1` -> "CNJWeatherBot", companion v1.16.0-07a3ca9, tx 22/22, prefix `df8a4432`, radio 910.525 / 62.5 / SF7 / CR5; `set radio 910.525,500,10,5` -> `ok`, read back 910.525 / 500 / SF10 / CR5. KPR1 untouched (its bridge container healthy, up 2 months). KPR1 stays on 62.5 kHz until Tilly moves (Charles says he will when he gets home [S]).

**Weather bot [V]:** `meshcore-bot.service` was `failed (Result: start-limit-hit)` since Sep 24 15:44:21 EDT (~19 days; main process had exited status 0 after 5.8 s; journal rotated). Cause [I]: a Sep 24 USB event; the `/dev/kpc1` symlink is 8 minutes later and the aprs-github handoff has the hub/Digirig re-enumerating ~15:51–15:55 the same day — plausibly the same event. Same failure as Aug 19. Recovered ~11:13 AM with `reset-failed` + `start` after the KPC1 radio change: connected, 350 contacts, 5 channels, live Public message from a Tck-operated node on 500 kHz; `is-active` -> `active` at 11:14. Not yet confirmed that it transmits on 500 kHz. Not investigated: startup warning "NO RF DATA found for channel message..." and many `[62B blob data]` lines.

**Watchdog [V]:** `meshcore-bot-watchdog.timer` (every 15 min since Aug 30) logged `meshcore-bot=dead` all morning; state file showed `last_alert` Sep 24 15:49:42, so it tried to alert 5 minutes after the failure — whether Discord received it is unknown. Design gaps (swallowed post failures still saved as alerted, once-per-24 h cooldown with no reminders, `REPLACE_ME` webhook loses alerts silently, no recovery attempt) recorded in `known-issues.md`; on re-reading the repo copy I also noted the cooldown can suppress the "back up" message. The live webhook is configured (not recorded). A restart-triggered dead -> active "back up and running" post was expected ~11:18 AM; result unknown. No watchdog change built or deployed (needs Charles's approval).

**Corrections recorded by the handoff:** the bot was wrongly called meshing-around; wrong expectations about the KPR2 `reboot` and the Observer clock (already in merge 8); a KPR2 button power cycle didn't work.

**Docs updated:** `known-issues.md` (split/feed entries, two new entries), `todos.md` (mapping and KPC1 done, KPR1 note, new items), `cnjmesh1-operations.md` (status, KPC1 row, bot identity, two runbooks), `docs/meshcore-repeater-settings.md`. Not changed: `install-map-*.md`; the "KPR1 RETIRED" Node Reference row (pending Charles's confirmation — evidence for "connected" is in `todos.md`); the Graywolf watchdog wording (still open).

## 2026-10-14 (midday) — LoRa APRS Discord: nickname request; "LoRa APRS U.S." Discord shut down
From Charles in chat, with a screenshot of `#welcome` in the LoRa APRS Discord. The server admin asked members to set a per-server name of the form "Name CALLSIGN"; added as a todo in `todos.md`. Charles also said he had pointed everyone to the LoRa APRS Discord because he was shutting down the "LoRa APRS U.S." Discord, which is now closed — recorded in `docs/lora-aprs-reference.md` (it was not in the repo; which server the Aug 26 "NJ LoRa APRS Discord" outreach refers to is unresolved). Same chat: a read-only scan of the whole repo produced a high-level index (kept in the chat, not committed).

## 2026-10-14 (noon) — KPR2 on 500 kHz confirmed; N2ZAV possible APRS test partner
Charles shared two screenshots from the MeshCore app on KPC2 (CentralNJ-MC channel, ~11:58 AM–12:00 PM). His messages were "Heard 3 Repeats"; the repeat list showed Kendall Park Repeater 2 (`97`) at 7.75 dB, KPR3 (`29`) at 8.25 dB and KB2EAR-2 (`60`) at -11.25 dB. Since KPC2 is on 500 kHz, a 62.5 kHz KPR2 could not have been heard, so **KPR2 is confirmed on 500 kHz** ([V] screenshot); "probably" wording in `known-issues.md`, `todos.md`, `cnjmesh1-operations.md` and `docs/meshcore-repeater-settings.md` updated in place. Also on the channel: N2ZAV replied ("Cool!", 10:59 AM) and said at 11:05 AM he is working on an APRS digipeater and maybe LoRa 70cm APRS on a tower near Easton, PA; Charles said they would test once it is up. Recorded in `todos.md` as a possible K2GIA-10 reach-test partner, and his two posts are a ready-made live test of the `mesh-discord-shim` relay to `#centralnj-mc-channel-relay`.

## 2026-10-14 (afternoon) — cnjmesh.me website review for the 500 kHz change
Charles asked whether the site's MeshCore text reflects the move to 500 kHz. Finding: `getting-started.html` (repo and live) still lists 62.5 kHz / SF7; the other pages carry no radio numbers. The repo backup is also behind the live site (live has the `CentralNJ-MC` how-to and a News page not in the repo). Logged in `todos.md`; nothing changed on the live site. Charles's context [S]: the 500 kHz move was prompted by a possible FCC compliance concern, and some people say 500 kHz raises the noise floor.

## 2026-10-15 (early) — MeshOmatic banner and CARTO "API KEY REQUIRED" watermark
Charles sent CoreScope Live and MeshOmatic screenshots. The "No packets from meshomatic" banner (79656 min, about 55 days) is the existing open item in `todos.md`; it predates the 500 kHz changes. The "API KEY REQUIRED" watermark is a separate, new item: CARTO basemap tiles now need a free API key. Both logged in `todos.md`. Nothing changed on the servers.

## 2026-10-15 (late morning) — SP0LND balloon notes filed
Charles shared three Discord screenshots about SQ2CPA's SP0LND balloons (Poland, flying over North America). Filed as `docs/spolnd-balloons-notes.md` plus a future to-do in `todos.md`. Nothing tested or changed on any station.

## 2026-10-15 (midday) — LoRa APRS physical work reconciled and logged
Charles asked which LoRa APRS node is on the roof antenna, which should move upstairs to cnjmesh3, and which needs a button. Reconciled from the repo and logged as a not-yet-started checklist (`todos.md`, `docs/lora-aprs-reference.md`). Findings: no LoRa APRS node is permanently on the roof antenna; the repo has two upstairs plans (K2GIA-10 vs the RX-only board); the button is for K2GIA-9 and its IO15 pin needs verifying first. Nothing changed on any device.

## 2026-10-15 (evening) — website live-tiles / embedded-map idea logged
Charles asked how lvmesh.com integrates CoreScope and whether cnjmesh.me could do the same with CoreScope or Malla. Research and the open steps are logged in `todos.md`. Nothing built or changed.

## 2026-10-15 (evening) — website live-tiles / embedded-map idea DROPPED
Charles decided not to pursue it (does not want to draw attention to the community's infrastructure or invite people to poke at it) and asked for the to-do to be removed. Removed from `todos.md`. Nothing was ever built or changed. Related items that remain: confirm Malla's CVE-2026-43980 patch status (existing item) and the MeshCore 500 kHz settings page fix (`website/pending/getting-started.html`).

## 2026-10-16 — Weather alert truncation still present (Sep 1 fix did not take effect)
Charles's Discord relay screenshot: 7:05 AM daily forecast arrived intact in 3 chunks (forecast fix works), but the 3:56 PM NWS alert still read "🟠 Severe Thunders Watch Kent til 10PM by NWS MOUN". Repo history shows the Aug forecast patches were applied to `/opt/meshcore-bot/modules/service_plugins/weather_service.py` (the copy the service runs), while the Sep 1 alert patch was applied to `~/meshcore-bot/modules/service_plugins/weather_service.py` (the git clone) — likely the wrong copy [S, unverified]. Diagnostic and re-patch steps are in `todos.md`. Cosmetic extras noted: doubled "CNJWeatherBot:" prefix in the relay; forecast chunk 3 overlaps chunk 2.

## 2026-10-16 (evening) — APRS Q&A, Nooelec idea
Answered: TD-H9 (K2GIA-7) is not a Pi iGate; phone + KISSLink IS tab + "Upload RF-heard packets to APRS-IS" box makes it a receive-only mobile iGate (RF to internet only); with app off or box unticked it is RF only (radio still beacons via its own GPS and can digipeat if DIGI enabled). Parked Nooelec SDR / OrcSDR (theorc.dev) idea in `todos.md`.

## 2026-10-16 (evening) — LV Mesh / 500 kHz Discord notes filed
Filed notes from a Discord screenshot (Tck and Charles) on LV Mesh's stance (stay on 62.5 kHz for now, bridge to 500 kHz planned, per Tck, secondhand). See `docs/meshcore-repeater-settings.md` (Update 2026-10-16) and the WATCH item in `todos.md`.

## 2026-10-16 (evening) — LoRa APRS Discord rename done
Charles set his per-server nickname in the LoRa APRS Discord (right-click/dropdown, Edit Per-server Profile, click the name in the preview, save) to "Charlie K2GIA", as the admin requested. Todo closed. Note: in the current Discord UI there is no separate nickname box; you click the name in the profile preview.

## 2026-10-16 (night) — meshcore-bot alert truncation fixed in the live copy
Compared the two copies of `weather_service.py` on cnjmesh1: `/opt/meshcore-bot/` (what `meshcore-bot.service` runs; changed Aug 11; has the Aug forecast fixes but the old alert truncation) vs `~/meshcore-bot/` (git clone; changed Sep 1; has only the Sep 1 alert formatter and none of the forecast work). The Sep 1 alert patch therefore never took effect. Wrote `cnjmesh1/meshcore-bot-custom/patch_alert_chunking.py` (exact-match-or-abort, compile check, timestamped backup; tested on a stand-in built from the dump), ran it on cnjmesh1 with sudo at 20:52: it printed OK and the backup name; the bot restarted and came up active with the weather service loaded. Not yet confirmed on a live alert. Lesson: patch `/opt/meshcore-bot/`, not `~/meshcore-bot/`; check `ls -l` dates on both.

## 2026-10-20 (evening) — NWS alert filter, Discord relay doubled-name fix, new-node wording
Trigger: a TEST tsunami alert for Texas ("by NWS NATI") was relayed into `#centralnj-mc-channel-relay`. Upstream meshcore-bot has no test or sender filter. Charles wanted land-only, Mount Holly-only alerts.
- **meshcore-bot (cnjmesh1, live `/opt/meshcore-bot`):** applied `cnjmesh1/meshcore-bot-custom/patch_alert_njfilter.py` (skips titles containing TEST and any office other than NWS Mount Holly; logs "Weather alert skipped (CNJ filter)"). Dry run OK, applied, service restarted by Charles at 20:23:54, healthy. Filter not yet seen in action (needs a test or non-Mount-Holly alert).
- **mesh-discord-shim (cnjmesh1, `/opt/stacks/mesh-discord-shim`):** `patch_strip_sender_prefix.py` strips a duplicate leading "<sender>: " (MeshCore text already carries the name); confirmed in Discord at 8:59 PM ("KPC2: Test message", name once). `patch_new_node_wording.py` replaced "We see you, <name>! Welcome to NJ MeshCore" with "📡 Node heard: **{name}**" (not yet seen in the channel). `app.py` is copied into the image, so each change needed `docker compose up -d --build`; the watchdog posted a red "container is DOWN" alert in `#cnjmesh` during a rebuild gap (expected). Startup log "Backfill: 0 existing nodes marked seen" is normal: saved list had 1519 rows.
- Details, backups and unverified points are in `todos.md`. Not done: plain-English alert wording, cnjmesh3 CNJ region check, website deploy, Malla update. New goal logged: learn APRS in depth (see `todos.md`).

## 2026-10-22 (evening) to 2026-10-23 (evening) — cnjmesh2 resets diagnosed, journals made persistent, alert office-name fix, full backup audit + extra backup, spare SD plan
**Trigger.** Oct 22 20:34 ET Charlie found malla2.cnjmesh.me down (Cloudflare 1033) while checking gateway diversity; cnjmesh2 was unreachable (ping: Destination Host Unreachable, steady green LED) and he had to power-cycle it. He asked to get the todo list to 1-2 items; most of two evenings went to cnjmesh2, logging and backups instead (he noted this pattern: a daily operational issue eats the time meant for todos). Preferences set this session (saved in his memory): use his name rarely; for Pi work give commands/suggest restarts proactively and keep a pending list at the end of replies (he is not tracking every step); partnership tone, no hedging; no checkbox question prompts.

**cnjmesh2 (10.0.0.91, Pi Zero 2 W, Wi-Fi only) — four unclean events in ~a week, three explained tonight.**
- Oct 22 ~20:30: hung until Charlie power-cycled at ~20:40. Evidence after reboot: single boot in the journal (the Oct 16 journald/watchdog fixes had been applied after that boot started, so they only took effect at this reboot: journal was RAM-only and the hardware watchdog was probably not armed; logs lost). `throttled=0x0`, 416 MB RAM (257 used, swap 77), `bcm2835-wdt` active with a 15 s timeout, `Storage=persistent` now loaded. My earlier "hung 17:17-18:17" inference was wrong (no RTC; stale fake-hwclock stamps).
- Oct 22 20:54: ~14 min after the reboot it froze again. Persistent journal showed last lines `mmc1: Controller never released inhibit bit(s)`, `brcmfmac: brcmf_sdio_read_control: read 2048 control bytes failed: -5`, `brcmf_sdio_rxfail ...`; last entry 20:54:49, next boot 20:55:27 with no shutdown messages; the 1-minute wifi-selfheal timer never ran again, so a full freeze. Reset in under a minute (most likely the watchdog). Matches raspberrypi/firmware issue #1962 (same messages on Bookworm; one user reports 6.6.74+rpt fine, 6.12.47+rpt (cnjmesh2's kernel) bad; cause unconfirmed upstream).
- Oct 23 ~01:00: the new flight recorder logged a healthy line every minute until 00:59:34 (load ~0.1, memavail 174 MB, temp 41.9C, `throttled=0x0`, wifi -43 dBm, gw ok, 0 SD errors), then nothing, with no kernel errors; back up by itself ~01:00:50 and stable 19+ h since. This killed Charlie's long-lived PuTTY session. `/sys/class/watchdog/watchdog0/bootstatus` reads 0 (ambiguous).
- **Conclusion (honest):** Wi-Fi SDIO/brcmfmac wedge is the main suspect (proven pre-freeze evidence for one event only); power glitch or kernel hang not excluded. I called it "root cause" too early on Oct 22 and corrected it Oct 23.
- **Built/installed:** `cnjmesh2/flight-recorder/` (installed by Charlie 21:01 Oct 22 via `git show origin/main:...` because cnjmesh2's own clone had diverged history; clone not repaired). `cnjmesh1/ping-watch/` written, NOT installed.
- **Decisions:** keep cnjmesh2 and let the watchdog recover it; wired Ethernet is impossible (Pis sit by their antennas); moving its jobs is not viable (other Pis lack headroom); plan = swap power supply/cable, then USB Wi-Fi dongle with onboard Wi-Fi disabled, then replace; rule agreed: if it ever needs a hand reset again, stop investing. Also noted: cnjmesh1 `wlan0` toggles promiscuous mode every ~3 s (unidentified, low priority).

**Journals.** Found cnjmesh1's journal was RAM-only: `Storage=volatile` from the OS-shipped `/usr/lib/systemd/journald.conf.d/40-rpi-volatile-storage.conf` (my first guess was right, a wrong retraction in between came from an empty `/var/log/journal` directory). Capped at ~37 MB (~3 h history), lost at reboot; this is why the Oct 23 2:07 PM alert log line and the Oct 21 forecast logs could not be found. Applied `50-persistent.conf` on cnjmesh1 (19:22, verified bot still logging) and cnjmesh3 (21:10). cnjmesh3's old chore result: `iata = "EWR"`.

**Weather alerts (cnjmesh1 meshcore-bot).** Oct 23 6:24 PM screenshot: a real Frost Advisory for Middlesex by NWS Mount Holly arrived at 2:07 PM and again at 5:37 PM: filter confirmed working (no tests, no other offices); doubled name fix still holding; 7:05 AM forecast sent Today and Tonight (Oct 21's missing Tonight looks like a one-off). Log only had the 17:37 line (older ones lost to the volatile journal); log said "until Oct 24 9:00AM" but Discord said "til 7AM" (likely the bot taking a CAP `expires` value over the title's "until"; unverified). **"by NWS MOUN" root cause [V live code]:** `_format_alert_compact` used only `office_parts[1]` ("Mount") cut to 4 letters. **Fix:** `cnjmesh1/meshcore-bot-custom/patch_office_full_name.py` (commit 61382fa; tested on a synthetic copy; applied 20:07, backup `weather_service.py.bak-officename-20261023-200714`; bot restarted 20:13, active, receiving RF). Next real alert should read "by NWS Mount Holly". The Oct 16 chunking patch had expected "no MOUN" and did not deliver it.

**Backups: audit, fixes, runs.** Charlie asked whether running databases are captured safely. Audit from live commands (not the repo) found: main `cnjmesh1-backup.sh` is safe for Malla/CoreScope (SQLite online backup), Postgres (`pg_dumpall`), MySQL (`--single-transaction`); **Graywolf is WAL mode** (`graywolf.db-wal` present) but copied with plain `cp` (recent changes lost); shim DB plain-copied; **not covered at all:** MeshCore Hub DB (`/var/lib/docker/volumes/meshcore-hub_data/_data/collector/meshcore.db`, 422 MB), Meshview `packets.db`, `/opt/meshcore-bot`, `/etc/meshcore-bot/config.ini`, CoreScope config, systemd units, journald drop-in, crontabs. Wrote `scripts/cnjmesh1-extra-backup.sh` (SQLite online backup + `quick_check` for every live DB, bot/Meshview/CoreScope config/Hub volumes/units; tested on a live WAL DB including WAL-only rows; archive mode 600, chowned to somog). cnjmesh3 audit found the bridge's bind mount `~/meshcore-bridge-data` and `~/meshcore-mqtt-tilly` (Tilly's fork) were never backed up (an old script comment wrongly said no bind mount); both added to `cnjmesh-backup.sh` (Tilly with a 300 MB guard). **Runs Oct 23 [V]:** main `cnjmesh1-backup-2026-10-23_2029` 180M verified (10 components); extra `cnjmesh1-extra-2026-10-23_2043` 123M, 14 components, every DB passed quick_check; `cnjmesh3-backup-2026-10-23_2110` 620K (was 230K in July, config-only). All three pulled to OneDrive with the laptop script (`pull-cnjmesh1-backup.ps1`, now also pulling the extra archive and using the real Documents folder; Charlie answered Y to the Execution Policy prompt in his shortcut). New: `docs/backup-guide.md` (full guide), `scripts/verify-archive-sqlite.sh` (light test restore, written and tested on a synthetic archive, NOT yet run on the real ones), version lines in all backup scripts, backup-runbook pointer. cnjmesh2 intentionally has no archive (Jul 26 overload); config-only backup still to do. The Sep 2 SD image `cnjmesh1-sdcard-20260902.img.gz` (2.4 GB) exists in OneDrive, unverified.

**Spare SD cards (plan only).** Charlie wants a new microSD per Pi, each imaged from the live card, so a card swap replaces weeks of rebuild. Recommended: high-endurance cards (Samsung PRO Endurance or SanDisk MAX Endurance), buy new from the manufacturer or sold-and-shipped-by Amazon, test with f3/h2testw, spare at least as large as the source (cnjmesh2's is 59.6 GiB, 16.8% used; cnjmesh1/cnjmesh3 sizes not read yet), image with the Pi shut down, refresh quarterly. Prices not checked. Waiting on card sizes and whether he owns a USB microSD reader.

**Other.** Wrong-host mix-up (a cnjmesh2 command run on cnjmesh1) caused no change. `restart` approvals: Charlie clarified he runs every command himself; no need to ask permission before giving one. Pending test-restore plan, cnjmesh2 power swap, inventory refresh, and the items in `todos.md`.

**Commits tonight (newest last):** f60030e, 11e41bc, 0087661, 0b0e370, eebfce8, 3c06d45, ecba72e, 1b54516, 61382fa, 1fcd70a, 4786317, eae3654, fca143e, 8fcd463, 3ca2070, ab79fcb, 4d32773, 9b44018, 5c6461c, 7bd1faf, 4b41117, c59eb5b, b114836 (plus this one).

**Handoff (Oct 23 21:45 ET):** chat ran long, so Charlie moved to a new chat. Full handoff written to `docs/new-chat-handoff-2026-10-23.md` (commits 2cf7bd0, 36acb17) and linked from `CLAUDE_CONTEXT.md`. Repo verified in sync with GitHub after the final push.

## 2026-10-23 (late) — new main chat; KPC2 swollen battery
New chat started from `docs/new-chat-handoff-2026-10-23.md`. Before any backup work, Charlie found KPC2 (T-Deck Plus companion) with a swollen battery. He removed the cell and put it outside. Photos showed a Tewaycell 405070 2000 mAh (2025-08-02) with PCM and pressure dents; board undamaged. Socket measured 4.44 mm body = 1.25 mm MX1.25. Replacement criteria and disposal plan recorded in `todos.md`. Backup verify, cnjmesh2 check and SD questions deferred to the next session.

## 2026-10-23 (late, cont.) — KPC1 hang + recovery; KPN2/KPC2 naming resolved
While checking KPC1's 500 kHz cutover status (routine, unrelated to the KPC2 battery issue earlier tonight), Charlie noticed KPC1's screen was blank and it wasn't showing in a MeshCore app scan. Diagnosed live over SSH: `meshcore-cli infos` on `/dev/kpc1` got "No response" (both companion and repeater modes); `lsusb -t` showed the CP210x chip still enumerated fine; `screen /dev/kpc1 115200` was completely silent for ~15s (no boot banner). Bot's own prior log (from when it was stopped to free the port) showed `WARNING - Radio health probe timed out` right before its clean shutdown — it had caught the same hang independently. A USB-only unplug/replug did not reset it, because the board was also running on its battery; disconnecting both USB and battery for ~10s and reconnecting both did reset it — screen came back with a normal boot, and `meshcore-cli infos` confirmed "CNJWeatherBot" with unchanged radio settings and pubkey. `meshcore-bot.service` restarted and is active. No reflash needed; treated as a one-off MCU hang, not hardware failure. Logged as a reusable lesson in `todos.md` for the next time a companion board goes unresponsive.

Also: Charlie confirmed the long-flagged KPN2/KPC2 ambiguity (`cnjmesh1-operations.md` conflict note since Oct 13) — it's one T-Deck Plus; KPN2 was its Meshtastic-era name, KPC2 is its MeshCore-era name. Noted as resolved in `cnjmesh1-operations.md` and `todos.md`.

## 2026-10-23 (late, cont. 2) — KPC3 (Heltec T096) flashed and brought online; KPC2 battery replacement plan in progress
Same session as the KPC2 battery and KPC1 hang items above. With KPC2 (T-Deck) apart for its battery swap, Charlie decided to bring up a spare, never-configured Heltec T096 as a temporary personal companion, named KPC3. Flashed MeshCore Companion Bluetooth v1.18.0 via flasher.meshcore.io (one failed attempt with a DFU read-timeout, resolved via the flasher's "Enter DFU mode" button). Paired over BLE, radio set to CNJ's 910.525/500/SF10/CR5 (from factory default 62.5/SF7), TX power raised to 22 dBm to match KPC1, position set to the house QTH. Confirmed working end-to-end: the Observer (cnjmesh3) heard KPC3's advert and it relayed to `#cnj-new-node-relay` on Discord. Reused KPC2's antenna for it. Channel key setup (CentralNJ-MC) still needs confirming next session before relying on KPC3 for actual channel messaging. Full detail on tonight: KPC2 swollen battery (commit ee845c6), KPC1 unresponsive/recovered (commit 65e2cd1), KPC3 brought online (this commit).

## 2026-10-24 (early AM) — KPC3 confirmed acked across the mesh; office-name fix confirmed on a real alert
Overnight: SACN01 acked KPC3 at 9 hops, Tck1 at 1 hop, in #CentralNJ-MC — real multi-station RF confirmation, not just locally heard. The 6:24 AM Frost Advisory for Middlesex read "by NWS Mount Holly" (full name), confirming the Oct 23 20:07 `patch_office_full_name.py` fix holds on a real alert. Marked confirmed in `todos.md` and `known-issues.md`.

## 2026-10-25 (afternoon) — CentralNJ → Discord MeshBridge relay oddities documented (Meshtastic)
Charlie sent screenshots of #mesh-relay (MeshBridge bot, labelled "SJMesh"), the CentralNJ channel in his app, and the cnjmesh.me MQTT box, saying something felt off and that MQTT topics confuse him. Compared message by message (2:07-2:53 PM): "Unknown" sender names for nodes the app knows, a 2:13 PM message posted blank (the app shows a `�`), Rak Roof Bot KD2QED replies that arrived over MQTT never posted to Discord, everything (even CJG1's NWS Freeze Warning, 3 hops) labelled SJMesh, and reactions mirrored on both sides. Repo check: `sjmesh-relay` is one-way SJMesh → cnjmesh1, so our gateways' traffic is not pushed to SJMesh's broker; MeshBridge likely only sees CNJ traffic that SJMesh gateways hear over RF. Wrote `docs/centralnj-discord-relay-investigation.md` (findings tagged seen/said/inferred, a plain topic and three-broker primer, and a 5-step plan). Open question logged: SJMesh operator is Badwolf (Charlie) vs Compy/KD2QED (ops file). Screenshots not committed (other people's messages, public repo). Investigation deferred at Charlie's request (late Sunday); added a todo.

## 2026-10-25 (evening) — CJG2's wrong CentralNJ channel key found and fixed (big win)
While investigating the MeshBridge relay, Charlie's node screenshots showed CJG2's CentralNJ key (`kpKQLD...`) differed from KPN6's, the website's and Malla's (`f+WQoP...`). Three attempts to change it in the app (the first two never reached the node; the third worked with Save, then **Send**, then reboot). After the fix, tests from CJG2 (4:31 PM) and KPN6 (4:37 PM) both appeared in #mesh-relay and got bot replies. Malla evidence: CJG2 uplinked nothing for KPN6's 3:02 packet but uplinked the 4:37 one directly at -71 dBm. Wording agreed with Charlie: the key belongs to the channel; nodes need the channel name and key. Discord arrivals still go through RF (SJMesh-side gateway), not through a broker link, so Charlie added a todo to troubleshoot connectivity to SJMesh. Write-up: `docs/centralnj-channel-key-mismatch-2026-10-25.md`. Other open points: KPN6 MQTT is on (repo said off), Malla showed one CJG2 row as `UNKNOWN_APP`, live `relay.py` lacks the `!db51bb30` block.

## 2026-10-26 (evening) — SJMesh outbound path restored (relay.py)
Charlie pushed back on being sent to contact people ("most people can reach MQTT servers without talking to the owner"). Checked the history: nothing from the SJMesh operator ever asked us to stop; the "ask first" line in `docs/mqtt-topology-and-landmines.md` §5 was my caution, now corrected. Wrote an opt-in outbound direction in `cnjmesh1/sjmesh-relay/relay.py` (our gateways CJG2/KPN6/CJG1 only, never retained, 120/min cap, inbound drops our own gateways' echoes, 10-minute stats line) with an offline loop test (`test_relay_logic.py`). Charlie installed it with outbound off at 20:30, enabled it at 20:31, and at 20:33 the log showed the first outbound packet and SJMesh's echo (publish accepted). Commits 0f6a07d, 92afd95. Also done today: website rename/News-link deploy confirmed live; Malla maps update and gateway-count check still pending.

## 2026-10-28 (evening) - K2GIA-1 outage fixed, health watchdog built, KISSLink documented
- K2GIA-1 (Graywolf, UV-5R M, Digirig on cnjmesh1) had been deaf and mute since about 9:50 AM: `ptt_key ... EIO` after every beacon, no packets on aprs.fi for 2 days. After a Digirig replug the audio chip (C-Media 0d8c:0012, port 2 of the Digirig's internal hub) would not enumerate (`error -32`, `unable to enumerate USB device`); it came back after the radio was powered off with its cable unplugged and the USB cable moved to another Pi port (which step mattered is unknown). TX confirmed (aprs.fi beacon 18:34:10 heard by KB2EAR-13, red TX light at 19:04:09); RX confirmed with the TD-H9 (K2GIA-7) test messages. Details and lessons: `todos.md` Oct 28 entry.
- Built `watchdogs/graywolf-health-watchdog/` (alert once per incident, rate-limited soft USB reset and single Graywolf restart, 15 offline tests). **Not yet installed** at the time of writing; install steps in its README.
- Documented KISSLink v0.5.3 with screenshots: `docs/kisslink-screens-and-loopback-test-2026-10-28.md`. Key finding: the app's identity fields (Settings callsign/SSID/path and the IS tab callsign/passcode) were back at defaults (`NOCALL`), so messages went out as NOCALL until fixed.
- Other Oct 27-28 items: cloudflared 2026.10.2+ upgrade todo (Cloudflare eMudhra advisory), remove the Cloudflare Google login from malla.cnjmesh.me (decided Oct 26), MQTT Explorer session still to do.

## Oct 28 2026 (late evening): cloudflared upgraded, malla made public
- [V] cloudflared upgraded to 2026.10.5 on cnjmesh2 (dpkg package, .deb from GitHub releases) and cnjmesh1 (manual binary at /usr/local/bin, swapped); both registered 4 tunnel connections. Backups: `/root/cloudflared.bak-2026.2.0` (cnjmesh2), `/usr/local/bin/cloudflared.bak-2026.1.2` (cnjmesh1). cnjmesh3 not yet checked.
- [V] Cloudflare account that owns cnjmesh.me is a non-Google email login (a Google sign-in opens a different, empty account).
- [V] Deleted the Zero Trust Access application "CNJ Mesh Malla Dashboard"; malla.cnjmesh.me loads without a login (tested by Charlie on his phone); graywolf.cnjmesh.me still asks for the email code. The login was Access email one-time-code, not Google.
- Still open: MQTT Explorer session; install graywolf-health-watchdog on cnjmesh1; About-page note on what Malla collects.

## 2026-10-30 (morning) — Meshtastic 2.8 research and upgrade plan
Charlie checked that his gateways are not on 2.8 and was wary of the Long Turbo default. Verified from the 2.8.1 release notes, NoDak Mesh and the Android PR: Long Turbo is the default only for a brand-new US node set up from its own screen (Android app 2.8.3 does the same for factory-fresh nodes); nodes upgraded from 2.7 keep their preset. The bigger issue is that 2.8 derives node numbers from the public key, so each upgraded node gets a new ID (not reversible by downgrading), which breaks the `sjmesh-relay` outbound allowlist (`!9ea3e8d4,!69841fe0,!0aca423c`), splits history in Malla/Meshview and ages out old entries. JSON uplink is removed from firmware builds. Position and telemetry are off after upgrade; 2.8.1 is still Alpha, 2.8.0 was revoked. Wrote `docs/meshtastic-2.8-upgrade-plan.md` after a repo pass (gateways CJG1 Heltec V4, CJG2 Heltec V3, KPN6; tools Malla x2, Meshview 3.0.5, meshing-around via CJG1 TCP, MeshMonitor status unknown). Nothing upgraded or changed on any node, broker or Pi. Malla and Meshview GitHub release pages were not readable from the session, so their 2.8 status is unverified.

## 2026-10-30 (evening) — CJG2 updated to 2.7.26
Charlie flashed CJG2 (Heltec V3) from 2.7.24.472b14c to 2.7.26.54e0d8d with the Meshtastic Web Flasher over USB. [V app Connection screenshot 6:58 PM: Long Range - Fast, United States, 10.0.0.234, 100% 4.19 V.] Pressing the board's reset button while it was still on the laptop's USB left a blank screen; unplugging from the laptop brought it back. Not yet re-checked: MQTT settings and Test connection, CentralNJ key, channel uplink/downlink, noise floor. CJG1 not touched yet (version and settings still unread).

## 2026-10-30 (late evening) — Graywolf health watchdog fired
At 11:05 PM the graywolf-health-watchdog posted to #cnj-infrastructure-alerts: K2GIA-1 problem found (PTT serial error, ptt_key EIO, radio likely not keying); automatic fix: restarted graywolf (ok); sound card and Graywolf looked healthy; PTT to be confirmed at the next beacon. [V, Charlie's Discord screenshot] Earlier the same evening Charlie had unplugged KPN6's USB cable from cnjmesh1 (about 9:05 PM) and moved around the garage; whether any physical change near cnjmesh1's USB devices coincided with 11:05 PM was not established. This was the first live alert from the Oct 29 watchdog.
Follow-up 11:08 PM [V, --check on cnjmesh1]: card_present=True ptt_eio=0 audio_fail_recent=0 last_beacon_age=118s problems=none, so a beacon went out about 11:06 PM, after the 11:05 PM graywolf restart. The fix held.

## 2026-10-31 (afternoon) — K2GIA-1 Digirig dropouts (flapping), under investigation
[V, Discord screenshots] 1:07 PM red alert: Digirig sound card and serial chip missing, watchdog could not find the Digirig's USB hub so no soft reset, needs a human. 1:12 PM green "healthy again" (Charlie had left the house about 1:10 PM, so it came back by itself or from a replug as he left; not confirmed which). 1:37 PM red alert again: PTT serial error (ptt_key EIO), problem returned after an automatic fix. Context [S, Charlie]: he had been bench-testing K2GIA-1, removed the UV-5R M battery to try an old UV-5R M; the old radio works with the K2GIA-1 battery. Earlier EIO alert was Oct 30 11:05 PM (fixed by a Graywolf restart, held until today).
Hypotheses, NOT verified: (a) loose or marginal USB cable/connector or a failing powered hub (precedent: Jul 24 2026 the Digirig fell off the bus behind a powered USB 3.0 hub and moving it to a direct Pi port fixed it, see the Jul 24 entry); (b) RF getting into the USB/Digirig cable while the radio transmits (the 1:07 and 1:37 alerts are 30 min apart, which may line up with beacons). To decide: `lsusb -t` (is the Digirig behind the hub or direct), `dmesg -T` USB disconnect/reset times, and Graywolf journal times of beacons versus the drops.

## 2026-10-31 (evening) — K2GIA-1 Digirig dropouts: kernel and Graywolf logs [V, Charlie pasted journalctl output 9:42 PM]
Findings (what the logs say):
- 20:29:29 Graywolf beacon, `ptt_key: TIOCMGET: EIO` (Digirig still enumerated as ttyUSB1 at that time). 20:30:56 the health watchdog restarted graywolf (this is the 8:31 PM yellow alert). 20:30:57 new instance, "PTT configured for channel 1 (serial_rts)".
- 20:31:27 first beacon of the new instance (30 s after start). In the same second the kernel logged ~16x `usb 1-1.3: clear tt 1 error -71` (protocol errors on the Digirig's internal 0424:2412 hub), then USB disconnects of the Digirig hub (1-1.3, its CP2102N serial 1-1.3.1 and C-Media audio 1-1.3.2) AND of the other CP2102 (1-1.4, serial 0001, KPC1) on the same powered hub 1-1. Graywolf logged cpal/ALSA POLLERR flood, then `ptt_unkey: EIO` at 20:31:28.
- Devices came back 20:33:27/28 (exactly 2 minutes later, reason unexplained). The Digirig serial (beb31e2f...) re-attached as ttyUSB2 (it was ttyUSB1; Graywolf still held the old node open so the number was skipped); KPC1 back on ttyUSB0.
- Every beacon since (21:01:27, 21:31:27) logs `ptt_key: EIO`, so PTT is failing until Graywolf's configured serial path matches the Digirig's new node. As of 9:42 PM K2GIA-1 is probably not keying.
Inference (not proven): the -71 errors at the exact transmit moment, plus KPC1 on the same hub dropping with it, point to a transmit-triggered USB glitch at the hub level (RF into USB cabling or hub/power), intermittent (beacon at 19:59:29 appeared fine). CORRECTION 9:43 PM [V, ptt_configs query]: the PTT device was ALREADY pinned to `/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_beb31e2f33c6ef1186b171527a5e3baa-if00-port0` (row id 1, serial_rts, channel 1), so the earlier 'wrong ttyUSB path' idea was wrong. Real software weakness: the Graywolf modem opens the serial port once at start and keeps that handle; after a USB drop the handle is dead (EIO on every ptt_key) until Graywolf is restarted. The watchdog restarted Graywolf at 20:30:56, BEFORE the 20:31:27 drop, and does not restart again, so the dead handle lasted from 20:31 on.
Plan: (1) restart Graywolf to clear the dead handle (each restart's first beacon comes 30 s later, a quick transmit test), and make the watchdog restart Graywolf again whenever the Digirig has reconnected since Graywolf started or EIO persists, with a limit per hour, instead of one restart then silence; (2) then test the transmit trigger one change at a time (radio low power, antenna connector, ferrite on USB cable, cable routing, Digirig direct on a Pi port instead of the hub). Side effect to check: KPC1's serial link also dropped at 20:31:27 (meshcore-bot).
- **SAFETY EVENT 21:45-21:47 PM Oct 31 [V, Charlie]: the radio stayed keyed (red TX light, non-stop).** After the restart at 21:44:45 the beacon went out at 21:45:15 and `ptt_unkey: TIOCMGET: EPROTO: Protocol error` followed at 21:45:17 (same -71 USB error class as 20:31). The unkey step starts with a TIOCMGET read that failed, so the RTS release probably never reached the Digirig and the radio kept transmitting until Charlie powered it off and ran `systemctl stop graywolf` (21:47). Both are now off. Plan: (a) radio time-out timer (TOT) set to the shortest option and verified, (b) watchdog treats a failed `ptt_unkey` as a stuck-TX emergency: stop graywolf at once and alert loudly, (c) find the transmit-triggered USB error (dummy load or low power test, antenna connector, ferrite, cable routing, Digirig direct on a Pi port). Before turning the radio back on, unplug the Digirig USB so RTS drops.
- **TOT was 120 s [V, photo of the radio's TOT menu 9:52 PM Oct 31, Baofeng with colour display, VFO 144.390, H = high power]. This explains the unexplained two minutes:** the USB devices dropped at 20:31:27 and came back at 20:33:27, exactly 120 s later, which is the radio's time-out timer cutting the stuck transmission. Most likely order: beacon keys the radio, its RF disrupts the Digirig/hub USB link, the unkey command fails (EPROTO), the radio stays keyed until TOT stops it, and the USB link recovers once the RF stops. So the root cause is the radio's transmitted RF getting into the USB side, every time it transmits right now. TOT to be set to 30 s; radio power (H) to be tried at low for the test.

## 2026-11-03 (evening) — K2GIA-1 stability check; guard now pauses the older timers
[V, Charlie's terminal, 8:26-8:30 PM, plus the aprs.fi raw-packets page he attached] K2GIA-1 is healthy: `--check` clean, one Graywolf process (PID 315431) running since Oct 31 22:07:56 with NRestarts=0 (about 70 h, no guard stop, no watchdog restart), 18 clean `beacon sent` lines Nov 3 11:38-20:08, aprs.fi heard 48 of 55 half-hour beacons over 27 h (87%), nearly all via KB2EAR-13. Seven slots missed, two of them (14:08, 18:08) logged by Graywolf as sent. The journal only holds Graywolf lines from Nov 3 11:38 and dmesg only from 20:24, so no log shows whether USB glitches continued quietly. Cause of the earlier fault still unproven: radio power setting and bench changes since Oct 31 not yet reported. Details in todo 17.
Repo change: `watchdogs/graywolf-health-watchdog/watchdog.py` emergency stop now stops graywolf, then pauses `graywolf-watchdog.timer` and `graywolf-discord-watchdog.timer` (override with PAUSE_TIMERS), then resets the Digirig hub, and the alert gives one resume command (`sudo systemctl start graywolf.service graywolf-discord.service graywolf-watchdog.timer graywolf-discord-watchdog.timer`). 7 new tests (35 total, all pass offline) and a README section; `--guard-selftest` dry run printed the new alert. NOT yet installed on cnjmesh1: needs `cp watchdog.py` and `systemctl restart graywolf-ptt-guard.service` with Charlie's OK. Uptime shows no reboot since Aug 6, so the two older timers Charlie stopped by hand on Oct 31 should still be stopped (not checked).

## 2026-11-03 (evening, later) — new PTT guard installed; Graywolf inventory on cnjmesh1
[V, Charlie's terminal] The updated guard (emergency stop also pauses `graywolf-watchdog.timer` and `graywolf-discord-watchdog.timer`, one resume command in the alert) was installed at 8:34 PM: `git pull`, `--guard-selftest` (found the Digirig hub 1-1.3 and printed the new alert), copied to /opt/graywolf-health-watchdog/, `graywolf-ptt-guard.service` restarted and watching. The two older timers are still stopped from Oct 31 22:13:45.
Inventory of everything mentioning Graywolf on cnjmesh1 (full list in todo 14): one unknown found, `/usr/local/bin/graywolf-alsa-watchdog.sh` (Jul 4, not in the repo), which restarts graywolf on POLLERR. Nothing in /etc, /var/spool/cron or /home/somog calls it; /root, /opt and /usr/lib/systemd not yet searched. A second repo clone exists at /opt/cnjmesh-scripts. Nothing changed on the Pi beyond the guard install.

## 2026-11-03 (night) — older Graywolf watchdogs deployed to the private channel
[V, Charlie's terminal and a Discord screenshot] Deployed on cnjmesh1: rewritten `graywolf-watchdog.sh` (alert once per outage, flag set only after Discord answers 2xx) and the discord `watchdog.sh` (does nothing while graywolf is down), private-channel webhook drop-ins for both services, `graywolf-alsa-watchdog.sh` made non-executable (nothing calls it). Rehearsal TEST posts from both reached `#cnj-infrastructure-alerts` at 8:59 PM and nothing went to the public APRS channel. Both timers started about 9:01 PM after being stopped since Oct 31 22:13. Docs fixed: `cnjmesh1-operations.md` (the Oct 13 contradiction resolved, watchdog list now ten with where alerts go), `docs/PREVENTION-AND-INCIDENT-RUNBOOK.md`, `docs/aprs-2m-graywolf-reference.md`. Charlie recalls the old POLLERR monitor was dropped because POLLERR was always in the log; the repo has no record of that reason (Sep 2 note only rejects the dead-air check). Graywolf's journal shows no POLLERR from Nov 3 11:38 to 20:08.

## 2026-11-03 (late night) — Meshtastic 2.8 / Long Turbo research, KPN9
Charlie flashed a new Heltec V3 (named **KPN9**) with a 2.8 build and asked for everything on 2.8 and the Turbo default. Wrote `docs/meshtastic-2.8-explained.md` from meshtastic.org, the firmware release page, NoDak, MeshMonitor and GitHub issues, with verified vs unverified marked. Findings: 2.8.x still Alpha (newest readable tag v2.8.2.4c89b69, Nov 2); fresh US nodes set up from the device screen (or Android 2.8.3) default to Long Turbo (500 kHz, 908.750 MHz), which cannot hear CNJ's Long Fast; node number is crc32 of the public key, not the MAC (exact mapping to the `!hex` ID unconfirmed). Added a draft "Setting up on Meshtastic 2.8" section to `website/cnjmesh-me/getting-started.html` (repo only, held for the weekend deploy). Gateways stay on 2.7.x per the Oct 30 plan. Asked Charlie which 2.8 tag KPN9 has.

## 2026-11-03 (9:44 PM) — KPN9 set up on Long Turbo, 48-hour listen
Corrected the 2.8 docs: Long Fast is the normal default; Long Turbo only when the US region is first set on the device screen (official docs). (Correction at 9:44 PM: KPN9 is on Long Turbo, not Long Fast; I had misread Charlie.) Fixed position set at Kendall Park town level, Wi-Fi access on, left to listen 48 hours. Explainer and the draft website section updated to match (website still held, not live).

## 2026-11-04 (2:31 PM) — "Play list" started
Charlie shared an APRSThursday post asking who maintains WLNK-1 (the Winlink APRS gateway), said to be down about 2 weeks, and asked for it to be logged as something to look into and play with. He also said he spends his days fixing infrastructure and wants to play with the hobby: learn APRS and how MQTT works. Added a "PLAY LIST" section at the top of `todos.md` (WLNK-1, APRS learning, MQTT learning, KPN9 Turbo listen, Tab5). Facts on WLNK-1 are from winlink.org/APRSLink; its operator is not named there and the outage is unverified (one Facebook post).

## 2026-11-04 (4:55 PM) — MeshCore regions vs scopes (Discord thread)
Charlie shared screenshots from the MeshCore public-map Discord. Explained that MeshMapper regions (map areas on meshmapper.net) are unrelated to MeshCore scopes (region tags on flood packets that repeaters on v1.10.0+ enforce). Logged as play-list item 6 in `todos.md`. No action taken; nothing on any node changed.

## 2026-11-04 (8:55 PM) — decision: keep the health watchdog's one automatic Graywolf restart
Charlie decided to keep it. Reasons recorded: it self-heals a Digirig that drops off USB (Oct 28 was deaf and mute for 9+ hours); the risk (a restart beacons about 30 s later and keys the radio) is covered by the PTT guard and the radio's 30 s TOT. Nothing changed on the Pi.

## 2026-11-25 (1:30 PM) — Part 3 handoff written; Nov 13-25 summarized
Wrote `docs/handoff-part3-2026-11-25.md` for a fresh chat: how to read, update and review this repo (raw URLs, add_repo, pull before editing, commit trailers, what to say if a push fails), working agreement, stable network facts, Nov 13-25 chronology (the log had stopped at Nov 4), threads in flight with the next step for each, decisions waiting on Charlie, an index of every `todos.md` section, a docs map and the traps from this chat. Added a pointer to it in `CLAUDE_CONTEXT.md`. Also added the 2 m mobile reception test (K2GIA-1 and the TD-H9) to `todos.md`. Nothing changed on any Pi, broker or node.

## 2026-11-26 (7:42 PM) — K2GIA-1 antenna confirmed
Charlie: the Baofeng (K2GIA-1) has an NA-771 whip; it is not the thing on the roof. Updated the 2 m start file, the Graywolf reference and the 2 m lines in `todos.md`. Left for the mesh operations chat: the APRS section of `cnjmesh1-operations.md` still says roof dual-band antenna. Nothing changed on a Pi.

## 2026-11-26 (7:43 PM) — 2 m review of station notes
Charlie asked for a review of the repo notes on the stations in the 2 m start file. Added to that file: the undeployed Nov 8 Discord bridge fix, and K2GIA-7's last recorded beacon interval and last aprs.fi path. Nothing changed on a Pi or radio.

## 2026-11-26 (7:47 PM) — 2 m start file: mesh ops review notes applied
Charlie relayed the mesh operations chat's check. In the 2 m start file: removed the neighbor iGate callsign from the K2GIA-7 line, and the USB check now looks at how far back the kernel log reaches. That chat corrected the antenna line in `cnjmesh1-operations.md`. Nothing changed on a Pi or radio.


## 2026-11-27: Observer clock, source check

MeshOMatic repeated the clock email (1 day 2 hours ahead). Checked MeshCore `companion-v1.16.0` source: contact `lastmod` uses the Observer's own clock, boot sets the clock from it, and the CLI Rescue console can remove the contacts file. Runbook written in `cnjmesh1-operations.md`. Nothing changed on any device.


## 2026-11-27 evening: cnjmesh2/3 login trouble

See the Nov 27 entry in `known-issues.md`. Assistant errors this evening: estimated an outage start from a Discord alert that the relay log disproved; suggested the peer-check journal although it was retired Sep 2 and never on cnjmesh1; treated no answer at 10.0.0.186 as "down" although data had arrived after the failed ping, and Charlie power cycled the Pi.

## 2026-11-27 8:31 PM ET - cnjmesh3 back on 10.0.0.186
- cnjmesh3 was reachable at .187. Static .186 set on the Pi itself, rebooted; 4/4 pings from cnjmesh1. Container health, router list and root cause not yet checked.

## 2026-11-28 7:33 AM ET - Confirmed: #aprs-rf-nj shows other stations' RF messages
- [V, Charlie's Discord screenshot] Nov 28 6:09 AM ET (11:09 UTC): an RF message between two other stations (NK1N to NU3E), Via KB2EAR-13* WIDE2-1, posted in #aprs-rf-nj. Neither station is ours. Earlier posts on Nov 20 and Nov 22 (From KE2BSB-1) are also in the screenshot.
- Charlie confirmed it works and asked for this to be logged.

## 2026-11-28 5:38 PM ET - Looked at the "APRS & Packet" app (OK1SIM)
- [V, source at 44b10c6] Bluetooth LE only for the standard KISS service UUID, so it will not connect to the TD-H9 directly (AF00 profile). Noted in todos.md as a later try for K2GIA-9 / T-Deck Plus. Nothing installed. An earlier chat reply suggesting its BLE matched the TD-H9 apps was wrong.

## 2026-11-29 — LoRa APRS: Charlie wants K2GIA-10 to be an iGate again

- Stated by Charlie: he does not want to intermingle LoRa APRS and 2 m APRS operations, so each technology should have its own iGate (K2GIA-1 for 2 m, K2GIA-10 for LoRa).
- This differs from the Aug 28 record in `docs/lora-aprs-reference.md`, which turned K2GIA-10's APRS-IS off.
- Not yet applied or checked on the board. Planned in its web UI: Enable APRS-IS connection, Gate APRS-IS Messages to RF, Send beacon via APRS-IS, and remove `RFONLY,NOGATE` from Beacon Path.
- K2GIA-9: the old to-do to add `RFONLY,NOGATE` would stop K2GIA-10 from gating it (confirmed in iGate firmware V3.2.4 source, `src/aprs_is_utils.cpp`). Reflash discussed, not done; on hold until Charlie confirms what he wants for K2GIA-9.

## 2026-11-29 — cnjmesh3 address settled at 10.0.0.186

- Verified: SSH login works; connection is `manual`, `10.0.0.186/24`; router shows Reserved IP `10.0.0.186`; both MeshCore containers `Up 44 hours (healthy)`.
- Charlie wants to set up the LoRa APRS dashboard next; the address no longer blocks it.

## 2026-11-29 — LoRa APRS website page built (not yet uploaded)

- Rewrote the LoRa APRS start guide for the public site and built `lora-aprs.html` with a menu link on all pages. Only mention of Charlie's stations is the K2GIA-9 test note at the bottom (his request).
- Test note relies on tracker V2.4.3.2 source (`src/msg_utils.cpp`: acks messages to its callsign, answers `ping` with `pong, 73!`). Not tested on air.
- Checked in firmware source: iGate defaults are SF12 / CR 4/5 in V3.2.4 and V4.0.4, so the earlier "V4 defaults to SF9 / CR 4/7" claim was left out.

## 2026-11-29 (late) — LoRa APRS page deployed

- Charlie uploaded the new site folder to Netlify (reported 11:25 PM). Checked live right after: all five pages load, each header shows "LoRa APRS", and the new page has all nine parts, the LoRa APRS Discord link and the test-node note.
- Still to do: his own look on phone/computer; on-air `ping` test of the test node; status checker (todo 15) planned next.

## 2026-12-03 (6:25 PM) — KPN9 checked from its screen (Charlie's photos)

- KPN9 is still on **Long Turbo** (home screen "LTurbo"), name "Tst Node So Bruns", fixed GPS, 0 nodes online, channel use 0%. Firmware **2.8.2 (d5f1619)**, the Nov 3 Alpha re-release. Battery 100% at 4.24 V (on USB). Uptime only 2 to 3 minutes at the time, so it had just been powered on or restarted.
- Wi-Fi: connected to the home 2.4 GHz network, RSSI -62, IP **10.0.0.27**, `meshtastic.local`. "No App Connected". Router reservation for .27 not yet confirmed. `!ID` not read.

## 2026-12-03 (evening) — SGA wants to feed Meshview/Malla as a gateway

- SGA (local, direct to KPN6) wants his node to show as a gateway in Meshview "Seen By" (hops + signal).
- Corrections made: Liam Cottle's broker is uplink-only (our inbound `liamcottle` bridge probably delivers nothing; unverified), so it is not a route for SGA. `mqtt.meshtastic.org` is outbound-only on cnjmesh1; it only feeds Malla2 on cnjmesh2. `mqtt.cnjmesh.me` is tunnel-only (WSS 443), not open to the internet, so nodes can't log in to it directly (ops table fixed, commit 16e22a6).
- Only route found in the repo: SGA uplinks CentralNJ to `mqtt.sjmesh.net:1883`; `sjmesh-relay` on cnjmesh1 pulls it in. Not yet confirmed that Meshview reads the local topic the relay writes.
- Next: Charlie runs `grep -n -i "server\|topic" ~/meshview/config.ini` on cnjmesh1; find out which Malla shows "Gateway Diversity 7" and which gateways those are; re-read SGA's MQTT Config screenshot (what his node is set to today); then send SGA the settings. Also fix Getting Started page wording (public broker feeds Malla2, not Meshview) once verified.

## 2026-12-04 (10:05 PM) — 2 m relay for the APRS New Jersey Discord: code written, not deployed
Charlie wants the 2 m relay (`#aprs-rf-nj` and `#aprs-internet-nj` pattern) in his new APRS New Jersey Discord. The Graywolf bridge already mirrors to a second server through optional webhooks; added a third optional pair (`DISCORD_WEBHOOK_RF_NJAPRS`, `DISCORD_WEBHOOK_INTERNET_NJAPRS`), made the mirrors a list, added 3 routing tests (9 pass) and `cnjmesh1/graywolf-discord/README.md`. Deploy steps are in `docs/aprs-2m-start-here.md` section 6. Nothing changed on a Pi or in Discord.

## 2026-12-07 (8:56 PM) — KPN9 router reservation
- [V, Charlie's screenshot of the Xfinity gateway Edit Device page] KPN9 (host name `esp32s3-C412AC`, Wi-Fi 2.4 GHz) is set to **Reserved IP 10.0.0.27**, comment "kpn9". That is the address it showed on its own screen Dec 3. Not yet confirmed: that the change was saved and the Devices list shows it as reserved.
- Reconciled the 2.8 explainer: KPN9 on Long Turbo is deliberate (Nov 3); the Nov 6 "Turbo never seen" line was a separate fresh-flash test.
- Still open for KPN9: read `!ID`, short and long name (screen showed "Tst Node So Bruns"), firmware, uptime and node count from the new screen photos; confirm MQTT is off; optional firmware update (2.8.3.65961e2 Alpha, Nov 30).

## 2026-12-07 (8:57 PM) — KPN6 is on DHCP in the router; pattern of vanishing reservations
- [V, Charlie's screenshot of the Xfinity Edit Device page] KPN6 (`esp32s3-841FE0`, comment "kpn6", Wi-Fi 2.4 GHz) shows **DHCP**, not Reserved IP. The repo already said KPN6 was never reserved (known-issues, Nov), and the 10.0.0.202 reservation was a carried-over todo, so it is unknown whether Charlie ever saved one. Charlie believes it was reserved.
- Pattern in the repo: Jul 13 CJG1 and CJG2 reservations found missing though Charlie was sure they were set; Nov cnjmesh3's reservation gone and the router kept changing it back to .187; the same Nov list had CJG2 and K2GIA-10 on DHCP. Cause unknown.
- One unverified possibility from Xfinity forum posts: the gateway UI accepts a reservation but does not keep it once a device-count limit is passed (one user reported it around 128 devices on an XB7). Charlie's device count is not known.
- Next: Charlie sends a screenshot of the full Connected Devices list (and the device count); compare against the expected table (cnjmesh1 .181, cnjmesh2 .91, cnjmesh3 .186, CJG1 .18 [todos.md says .19, to settle], CJG2 .234, K2GIA-10 .74, KPN2 .140, KPN6 .202, KPN9 .27) and re-check after the next gateway reboot or power cut.

## 2026-12-07 (9:05 PM) — Turbo listen result; KPN9 to be repurposed
- [S, Charlie] KPN9 has found **no Long Turbo nodes** in all the time it has listened (Nov 3 to Dec 7). The repo has no saved final node list from the 48-hour window; the Dec 3 screen read 0 nodes online but was taken 2 to 3 minutes after a restart, so Charlie's own report is the better evidence.
- Charlie wants to repurpose KPN9 (Heltec V3, 2.8.2 d5f1619 Alpha, last seen at 10.0.0.27, router reservation confirmed). New role not decided. Ideas offered: Long Fast on 2.8 as an extra bench or listener node (KPN8 already does the Long Fast bench job), test node for Meshtastic STATIC IP mode, APRStastic gateway node (parked), MeshCore flash.

## 2026-12-12 — Green TD-H9 (K2GIA-7) added to APRS Connect (from the LoRa APRS chat)

Charlie added his first, green, TD-H9 as a Bluetooth LE TNC channel in APRS Connect Pro: connected, 4 received, 1 sent at 18:28; the LoRa K2GIA-9 channel is switched off (one BLE link at a time). A test message to K2GIA-1 showed Delivered and reached Graywolf over APRS-IS (#2m-aprs-internet-relay); 2 m RF delivery not yet proven. He changed the app's Station identity to K2GIA-7 so the radio goes out as -7. Updated `docs/aprs-2m-start-here.md`, `docs/td-h9-app-field-reference.md`, `known-issues.md`; the full APRS Connect reference and next steps are in `lora-aprs-dashboard/APRS-CONNECT.md`.

## 2026-12-13 — CoreScope upgraded v3.14.0 to v3.21.0, repeater planner enabled (cnjmesh1)

Charlie wanted a MeshCore planner for the NJ MeshCore Discord. Research: Lehigh Valley Mesh runs MeshRF and HopReach (HopReach: AGPL-3.0 plus Commons Clause); no public repo or license found for the planner Charlie saw shared in a Discord. CoreScope already runs on cnjmesh1 and gained a repeater planner (`#/tools/planner`: Chain, Relay, Area, Coverage tabs) in v3.18.0, off by default.

- Container `corescope` was created Oct 18 and ran v3.14.0 (image `ghcr.io/kpa-clawbot/corescope:latest`; run flags `-p 3001:80 -p 1884:1883 -v /home/somog/meshcore-data:/app/data --restart=unless-stopped`).
- Backups before the swap: `/home/somog/meshcore-data-backup-20261213` (taken while running) and `/home/somog/meshcore-data-backup-20261213-stopped` (the good one). Old image ID `sha256:dcfbea03...2736` for rollback.
- New container is v3.21.0. First start migrated the DB (observers rebuilt with explicit idx, all rows kept) and the server restarted a few times while the ingestor migrated. Startup pruned 1,714 transmissions older than 30 days; auto-prune of packets older than 30 days is now on.
- Enabled `planner.enabled` and `los.enabled` in `/home/somog/meshcore-data/config.json`, restarted, planner page loads with the repeater map.
- Memory on cnjmesh1 is tight (1.8 GiB total); after the upgrade 640 MiB available, swap 1.8 of 3.0 GiB. Recheck after the planner sees real use.
- Open: set `webSocket.trustedProxies` if per-client limits misbehave behind Cloudflare; confirm Coverage tab results look sane; decide how to present the planner in the NJ MeshCore Discord. Old backups can be deleted once things look stable.


## 2026-12-14 — Found the planner Charlie saw (Sagittarie's MeshCore RF Planner)

- URL: https://meshcore-planner.tailbd6073.ts.net/ (posted by Discord user Sagittarie, Dec 9 2026 10:35 PM, "totally free", asks for improvement ideas). Hosted on a Tailscale Funnel address, so likely his own machine.
- Covers LVMesh, BucksMesh, Del-Val Mesh and PhillyMesh (PA, NJ, northern DE), updated nightly. The page names only Lehigh Valley, Bucks and Montco; central NJ / Middlesex coverage not confirmed.
- Models 910.525 MHz, 500 kHz, SF10, -15 dB decode floor: the same radio settings as CNJ Mesh. PhillyMesh layer at 919.5 MHz.
- Features: 15 m USGS terrain + canopy + buildings, summer/winter foliage, SNR / link margin / 2+ repeater overlap views, repeater simulator, A to B relay finder, 25 recommended sites, what-if toggles, Share links, "Copy Spec Correction" JSON for data/node_overrides.json.
- Still no public source or license, so it cannot be self-hosted or forked as is. CNJ Mesh already has CoreScope's planner running on cnjmesh1 (entry above).

## 2026-12-14 (8:23 PM) — malla2 502 fixed: `malla-web` on cnjmesh2 had no published port

- Symptom: malla2.cnjmesh.me returned 502 for 48+ hours (Cloudflare tunnel up, origin refusing). Discord/Fing alerts kept firing.
- [V, pasted output] cnjmesh2 itself was healthy: `uptime -p` 4 days 8 h, one boot in the journal (Dec 11 on; older lines trimmed by the 50 MB cap), `malla-web`, `malla-capture` and `mosquitto` all "Up 4 days", RAM 206 MiB available, swap 146 MiB. So this was NOT the Pi Zero 2 W Wi-Fi/SDIO hang from October. A Dec 13 "power cycle" did not reset uptime, so it was either another Pi or did not take.
- [V] `curl localhost:8080` was refused and `sudo docker port malla-web` printed nothing: the container was running with **no published port**. The compose file (`~/meshtastic-mqtt/docker-compose.yml`) correctly says `ports: "8080:5008"` for `malla-web`, matching `install-map-cnjmesh2.md`, so something created the container without the mapping. Malla's log shows starts on Dec 8 23:58 and Dec 10 16:39; what recreated it is NOT known.
- Fix, run by Charlie 20:23: `cd ~/meshtastic-mqtt && sudo docker compose up -d --no-deps malla-web` (recreated in 28 s, data untouched in `./malla`). Then `docker port malla-web` = `5008/tcp -> 0.0.0.0:8080` and `curl localhost:8080` = 200.
- `docker-compose.override.yml` on the Pi only configures `oktomqtt` (stopped), so it is not the cause. The main compose file is not in the repo (only `cnjmesh2/config/docker-compose.override.yml` and `mosquitto.conf`).
- Mistake by Claude: suggested testing `localhost:5008` on cnjmesh2, the exact trap warned about in `docs/ports-quick-reference.md` (5008 is cnjmesh1's host port and cnjmesh2's container port). Caught by the refused 8080 test, not by the port.
- Two Malla instances: cnjmesh1 `mqtt-malla-web-1` (host 5008, malla.cnjmesh.me) and cnjmesh2 `malla-web` (host 8080 -> container 5008, malla2.cnjmesh.me).
- Open: confirm malla2.cnjmesh.me loads on Charlie's phone; find out what recreated the container without ports (`docker inspect malla-web` labels/created, before the fix this was not captured); consider a watchdog check that the published port still answers (a container "Up" does not prove it is reachable); copy the main compose file into `cnjmesh2/config/`.

## 2026-12-17 (8:03 AM) — Why Xfinity reservations keep vanishing (forum summary Charlie pasted)

- [S, Charlie pasted a search summary citing Xfinity forum threads and a whizz-tech article; not independently verified by Claude] Xfinity gateways treat "Reserved IP" as a DHCP reservation, not a hard lock. A firmware push, reboot, lease glitch or MAC change (OS update, randomized Wi-Fi MAC) can drop a device back to plain DHCP. Suggested fixes: compare the local admin page (10.0.0.1) with the xFi portal and reboot the gateway if stale leases hold addresses; narrow/move the DHCP pool so reservations have room; put a static IP ON headless devices, outside the DHCP pool, with MAC randomization off; or bridge the gateway and use your own router.
- This fits the repo's pattern (CJG1/CJG2 lost Jul 13, cnjmesh3 Nov 11 and Nov 27, K2GIA-10/KPN6/CJG2 on DHCP Dec 7) and supersedes the Dec 7 "device-count limit" guess as the leading explanation. Still [I]: not proven for any single event.
- Already static ON the device: cnjmesh1 (.181) and cnjmesh3 (.186, set Nov 27). Not recorded as static: cnjmesh2 (.91), CJG1, CJG2, KPN6, KPN9, K2GIA-10.
- Not recorded anywhere yet (needed before changing anything): the gateway model (XB7/XB8/other), its DHCP pool range, and whether each Wi-Fi Pi has MAC randomization off.
- Plan, in order: (1) record gateway model and DHCP pool range; (2) cnjmesh2: check `ipv4.method` and `cloned-mac-address` on its Wi-Fi profile; (3) if the pool covers the reserved addresses, move the pool or choose static addresses outside it; (4) Meshtastic STATIC mode on KPN9 first, then CJG1/CJG2 (from the Dec 7 router audit); (5) bridge mode only if the rest fails.
