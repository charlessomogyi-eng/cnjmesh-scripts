# Xfinity router: connected devices and reservations (snapshot Dec 7 2026, about 9:01 PM ET)

Source: [V] Charlie pasted the Connected Devices page of the Xfinity gateway (10.0.0.1) and sent screenshots of the Edit Device pages for KPN9, KPN6 and CJG2. The pasted list has **no IP or MAC columns**, so every address below marked "repo" comes from earlier notes and was not re-read from the router today. This repo is public, so household phones and PCs are listed by type only, with no names or MACs.

**Totals:** 18 online + 10 offline = 28 devices. Reserved IP: 7 online + 1 offline = 8. Everything else is DHCP.

## Infrastructure and mesh devices (online)

| Device (router host name) | Router shows | Expected address | Notes |
|---|---|---|---|
| cnjmesh1 (Pi 4, shown by MAC only) | **DHCP** | 10.0.0.181 (repo) | The Pi holds .181 itself (static). The router could still hand .181 to something else, so re-reserve it. |
| cnjmesh2 (Pi Zero 2 W) | not identified | 10.0.0.91 (repo) | No host name in the list. One unidentified entry is Reserved (see below). |
| cnjmesh3 | Reserved IP | 10.0.0.186 (repo, checked Nov 29) | Pi also static (`manual`). |
| CJG1 `esp32s3-CA423C` | Reserved IP | 10.0.0.18 (ops notes; `todos.md` says .19, to settle) | Meshtastic gateway. |
| CJG2 `esp32s3-A3E8D4` | Reserved IP | **10.0.0.234** [V, Edit page tonight] | Saved tonight; was DHCP. |
| KPN6 `esp32s3-841FE0` | Reserved IP | **10.0.0.202** [V, Edit page tonight] | Saved tonight; was never reserved before. |
| KPN9 `esp32s3-C412AC` | Reserved IP | **10.0.0.27** [V, Edit page tonight] | Reserved by Nov 27; Edit page checked tonight. |
| iGATE-K2GIA-10 | Reserved IP | 10.0.0.74 (repo) | LoRa APRS iGate/digi. |
| unidentified, MAC starts `88:a2:9e` (2.4 GHz) | Reserved IP | unknown | Also Reserved on Nov 27. Could be cnjmesh2. |

## Not seen in the list
- **KPN2** (T-Deck Plus, repo 10.0.0.140): no matching entry online or offline. Its battery and board are reported dead, so it is probably gone for good.

## Household devices (online, all DHCP)
3 PCs, 2 phones, 1 Samsung device, 1 Amazon device, 3 unnamed Wi-Fi 5 GHz devices (one with a private MAC). Plus cnjmesh1 shown by MAC (see above).

## Offline entries (10)
9 on DHCP (phones, PCs, a game console, unnamed private-MAC devices) and 1 Reserved (private-MAC device, 5 GHz). Unknown what the Reserved one is.

## What changed tonight
KPN6, CJG2 and KPN9 were opened and set or confirmed as Reserved IP. After saving, the list shows both KPN6 and CJG2 as Reserved IP, so the saves held. See `known-issues.md`, "Router reservation audit", for the comparison with the Nov 27 list.

## Open items
1. Re-reserve cnjmesh1 at 10.0.0.181.
2. Identify the unidentified Reserved entry (`ping -c 2 10.0.0.91`, then `ip neigh show 10.0.0.91` on cnjmesh1 shows cnjmesh2's MAC).
3. Settle CJG1: .18 or .19.
4. Re-check this list tomorrow morning and after any outage or power flicker; note any entry that flips back to DHCP.
5. Try Meshtastic STATIC address mode on KPN9 first, before CJG1 and CJG2 (their DHCP pool range must be checked first).
