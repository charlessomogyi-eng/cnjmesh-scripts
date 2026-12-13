# Sites Claude couldn't reach

Started Dec 13 2026 at Charlie's request. A list of sites Claude's sessions could not reach, so he knows which ones to allow on claude.ai in a web browser, under Settings > Capabilities > allowed domains (depending on plan).

There are two kinds of block:
- **Shell**: the workspace's download allowlist. Adding the domain in Capabilities should fix these.
- **Reader**: the web-reading tool itself refused, or the site blocks robots. Adding the domain may not help.

Add a row whenever a session hits a new one.

| Domain | Kind | When | What we wanted |
|---|---|---|---|
| device.report | Shell | Dec 13 2026 | TD-H9 user manual PDF |
| www.tidradio.com | Shell | Dec 13 2026 | TD-H9 manual / firmware |
| aprs.forum (thread pages) | Reader (robots) | Dec 12 2026 | APRS Connect user threads |
| dev.h9toolbox.com | Reader / shell | Nov 2026 | H9 Toolbox firmware, KISS bridge code |
| jonadams.com | Reader | Nov 2026 | RXT LoRa digipeater view |
| cdme.sh | Reader | Nov 2026 | (noted in handoff-part3, page not recorded) |
| github.com (rendered pages, some) | Reader | Oct-Nov 2026 | Deadly447/H9-OPS, CA2RXU iGate page, Malla/Meshview/OrcSDR release pages. raw.githubusercontent.com works |
| facebook.com | Reader | Oct 2026 | Group posts (Charlie sends screenshots instead) |
| youtube.com | Reader | Oct 2026 | Video pages |
| api.weather.gov | Shell | Oct 2026 | NWS data |
