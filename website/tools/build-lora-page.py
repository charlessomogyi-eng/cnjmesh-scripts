#!/usr/bin/env python3
"""Build website/cnjmesh-me/lora-aprs.html from website/lora-aprs-guide.md.

Usage (from the repo root):  python3 website/tools/build-lora-page.py
Needs the Python "markdown" package. The page head, styles, header and footer
are copied from getting-started.html so the site stays consistent.
"""
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "cnjmesh-me"
base = (SITE / "getting-started.html").read_text(encoding="utf-8")
source = (ROOT / "lora-aprs-guide.md").read_text(encoding="utf-8")

TITLE = "LoRa APRS — CNJ Mesh"
DESC = ("A step-by-step LoRa APRS start guide for New Jersey ham radio operators: "
        "what to buy, home station and tracker setup, APRSdroid, and testing.")

head = base[: base.index("<header>")]
head = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", head)
head = re.sub(r'(<meta name="description" content=")[^"]*', rf"\g<1>{DESC}", head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', rf"\g<1>{TITLE}", head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', rf"\g<1>{DESC}", head)
head = re.sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>https://cnjmesh.me/lora-aprs", head)

EXTRA_CSS = """/* lora-aprs page */
.table-scroll { overflow-x: auto; margin: 14px 0 20px; }
.table-scroll .settings { margin: 0; }
.table-scroll .settings td:first-child { white-space: normal; min-width: 8.5rem; }
.table-scroll .settings code { word-break: normal; overflow-wrap: anywhere; }
pre.config-block code { background: none; border: 0; padding: 0; word-break: normal; white-space: pre; font-size: inherit; }
blockquote { background: var(--panel); border: 1px solid var(--line); border-left: 3px solid var(--red); padding: 14px 18px; margin: 18px 0; }
blockquote p { margin: 0; }
section { padding: 52px 0; scroll-margin-top: 96px; }
section h3, section h4 { scroll-margin-top: 96px; }
"""
head = head.replace("</style>", EXTRA_CSS + "</style>", 1)

header = base[base.index("<header>"): base.index("</header>") + len("</header>")]
header = header.replace(' class="current"', "")
header = header.replace('<a href="lora-aprs.html">', '<a href="lora-aprs.html" class="current">')
footer = base[base.index("<footer>"): base.index("</footer>") + len("</footer>")]

parts = re.split(r"(?m)^# (.+?) \{#([a-z-]+)\}\s*$", source)[1:]
sections, jumps = [], []
for title, anchor, body in zip(parts[0::3], parts[1::3], parts[2::3]):
    html = markdown.markdown(body, extensions=["tables", "fenced_code", "attr_list", "sane_lists"])
    # heading levels: "##" in the guide is a sub-heading under the part title
    html = re.sub(r"<(/?)h3", r"<\1h4", html)
    html = re.sub(r"<(/?)h2", r"<\1h3", html)
    html = html.replace("<table>", '<div class="table-scroll"><table class="settings">')
    html = html.replace("</table>", "</table></div>")
    html = html.replace("<pre><code>", '<pre class="config-block"><code>')
    sections.append(f'<section id="{anchor}">\n  <div class="wrap prose wide">\n'
                    f"    <h2>{title}</h2>\n{html}\n  </div>\n</section>")
    jumps.append(f'      <a href="#{anchor}">{title.split(". ", 1)[-1]}</a>')
jumps.append('      <a href="#test-node">Test your node</a>')

pagehead = f"""<div class="pagehead">
  <div class="wrap">
    <span class="eyebrow">For licensed ham radio operators</span>
    <h1>LoRa APRS</h1>
    <p class="lede">Positions and short messages over low-power radio on 70 cm. This guide takes you from your first board to your first message. Get on, have fun and experiment.</p>
    <div class="jump">
{chr(10).join(jumps)}
    </div>
  </div>
</div>"""

page = (head + header + "\n\n" + pagehead + "\n\n" + "\n\n".join(sections)
        + "\n\n" + footer + "\n\n</body>\n</html>\n")
(SITE / "lora-aprs.html").write_text(page, encoding="utf-8")
print("wrote", SITE / "lora-aprs.html", len(page), "bytes")
