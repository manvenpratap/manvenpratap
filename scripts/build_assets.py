#!/usr/bin/env python3
"""Build all static Swiss-industrial SVG schematics and 2x Retina composited
screenshot exhibit plates for manvenpratap/manvenpratap.

Design system:
  - Dark substrate:  #0A0A0A bg, #111111 panel, #EAEAEA ink, #FF2A2A red, #4AF626 live dot
  - Light substrate: #F4F4F0 bg, #EAE8E3 panel, #0B0B0B ink, #C81414 red, #127A1E live dot
  - Strict 90-degree corners, 1px hairline rules, WCAG 2.1 AA contrast (>=5.3:1),
    zero decorative slashes, zero fake barcodes, zero scanlines over text/screenshots.
"""

from __future__ import annotations

import html
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

MONO_SVG = "'JetBrains Mono','SF Mono','Menlo','DejaVu Sans Mono',monospace"
SANS_SVG = "'Inter','Helvetica Neue',Arial,sans-serif"

FONT_SANS_BOLD = "/System/Library/Fonts/HelveticaNeue.ttc"
FONT_MENLO = "/System/Library/Fonts/Menlo.ttc"

THEMES = {
    "dark": {
        "bg": "#0A0A0A",
        "panel": "#111111",
        "panel2": "#151515",
        "fg": "#EAEAEA",
        "muted": "#9A9A9A",
        "dim": "#8C8C8C",         # WCAG AA 5.62:1 on #111111
        "rule": "#262626",
        "rule_hi": "#444444",
        "accent": "#FF2A2A",      # Decorative lines, dots, large display
        "accent_text": "#FF5252", # Small accent text >= 5.92:1 on #111111
        "badge_bg": "#C81414",    # White text on badge = 5.89:1 WCAG AA
        "green": "#4AF626",
    },
    "light": {
        "bg": "#F4F4F0",
        "panel": "#EAE8E3",
        "panel2": "#EFECE6",
        "fg": "#0B0B0B",
        "muted": "#4B4B46",
        "dim": "#5A5A54",         # WCAG AA 5.67:1 on #EAE8E3
        "rule": "#C8C8C0",
        "rule_hi": "#96968D",
        "accent": "#C81414",      # WCAG AA 5.34:1 on #F4F4F0
        "accent_text": "#B81010", # WCAG AA 5.50:1 on #EAE8E3
        "badge_bg": "#C81414",    # White text on badge = 5.89:1 WCAG AA
        "green": "#127A1E",
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# 1. HERO MASTHEAD SVG (1200 x 350)
# ─────────────────────────────────────────────────────────────────────────────
def build_hero(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 350

    # Subtle architectural drafting grid
    grid = []
    for gx in range(0, w, 60):
        grid.append(f'<line x1="{gx}" y1="42" x2="{gx}" y2="{h-36}" stroke="{p["rule"]}" stroke-width="0.6" opacity="0.5"/>')
    for gy in range(42, h - 36, 48):
        grid.append(f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}" stroke="{p["rule"]}" stroke-width="0.6" opacity="0.5"/>')

    # Right-side clean geographic reticle (static, calm, grounded in the 4 delivery cities)
    rcx, rcy = 1044, 178
    radar = [
        f'<circle cx="{rcx}" cy="{rcy}" r="104" fill="none" stroke="{p["rule_hi"]}" stroke-width="1"/>',
        f'<circle cx="{rcx}" cy="{rcy}" r="70" fill="none" stroke="{p["rule"]}" stroke-width="1" stroke-dasharray="4 4"/>',
        f'<circle cx="{rcx}" cy="{rcy}" r="38" fill="none" stroke="{p["rule_hi"]}" stroke-width="1"/>',
        f'<line x1="{rcx-116}" y1="{rcy}" x2="{rcx+116}" y2="{rcy}" stroke="{p["rule"]}" stroke-width="1"/>',
        f'<line x1="{rcx}" y1="{rcy-116}" x2="{rcx}" y2="{rcy+116}" stroke="{p["rule"]}" stroke-width="1"/>',
    ]
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        r1 = 98
        r2 = 110
        radar.append(
            f'<line x1="{rcx+r1*math.cos(rad):.1f}" y1="{rcy+r1*math.sin(rad):.1f}" '
            f'x2="{rcx+r2*math.cos(rad):.1f}" y2="{rcy+r2*math.sin(rad):.1f}" '
            f'stroke="{p["accent"] if deg % 90 == 0 else p["rule_hi"]}" stroke-width="1"/>'
        )
    # 3 onsite delivery cities + Gurugram HQ (28.4595° N, 77.0266° E)
    blips = [
        (rcx + 18, rcy - 12, "GGN"),
        (rcx - 56, rcy - 36, "BRN"),
        (rcx - 22, rcy - 18, "JRS"),
        (rcx + 52, rcy + 16, "YGN"),
    ]
    blip_svg = []
    for bx, by, lbl in blips:
        col = p["accent"] if lbl == "GGN" else p["fg"]
        blip_svg.append(f'<rect x="{bx-3}" y="{by-3}" width="6" height="6" fill="{col}"/>')
        blip_svg.append(f'<text x="{bx+8}" y="{by+3.5}" font-family="{MONO_SVG}" font-size="10" font-weight="700" fill="{p["muted"]}" letter-spacing="0.05em">{lbl}</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Manvendra Pratap Singh — Systems Architect &amp; Builder">
  <defs>
    <style>
      .tnum {{ font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  <!-- Base substrate -->
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  {''.join(grid)}
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>

  <!-- Top header rail -->
  <rect x="0" y="0" width="{w}" height="42" fill="{p['panel']}"/>
  <line x1="0" y1="42" x2="{w}" y2="42" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="8" height="42" fill="{p['accent']}"/>
  <text x="26" y="25" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.12em">MANVENPRATAP</text>
  <text x="200" y="25" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.08em">ENGINEERING PORTFOLIO</text>
  <text class="tnum" x="598" y="25" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.07em">28.4595° N · 77.0266° E · IST</text>
  <rect x="962" y="17" width="8" height="8" fill="{p['green']}"/>
  <text x="978" y="25" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['fg']}" letter-spacing="0.08em">OPEN TO WORK</text>
  <text class="tnum" x="1126" y="25" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.08em">2027</text>

  <!-- Descriptor & Macro Wordmark -->
  <rect x="28" y="76" width="40" height="3" fill="{p['accent']}"/>
  <text x="80" y="81" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.1em">SYSTEMS ARCHITECT · 14+ YRS SECURITIES &amp; FINTECH · GURUGRAM, INDIA</text>

  <text x="26" y="162" font-family="{SANS_SVG}" font-weight="900" font-size="78" fill="{p['fg']}" letter-spacing="-0.04em">MANVENDRA</text>
  <text x="26" y="232" font-family="{SANS_SVG}" font-weight="900" font-size="78" fill="{p['fg']}" letter-spacing="-0.04em">PRATAP SINGH</text>

  <!-- Direct value statement -->
  <text x="28" y="276" font-family="{SANS_SVG}" font-weight="500" font-size="19" fill="{p['fg']}" letter-spacing="-0.01em">Production tools that handle money, data, and scale.</text>

  <!-- Right geographic reticle -->
  <line x1="896" y1="42" x2="896" y2="{h-36}" stroke="{p['rule']}" stroke-width="1"/>
  {''.join(radar)}
  <path d="M{rcx},{rcy} L{rcx+102},{rcy-18} A104,104 0 0,0 {rcx+80},{rcy-66} Z" fill="{p['accent']}" opacity="0.12"/>
  <circle cx="{rcx}" cy="{rcy}" r="3" fill="{p['accent']}"/>
  {''.join(blip_svg)}
  <text x="1044" y="302" text-anchor="middle" font-family="{MONO_SVG}" font-size="10" fill="{p['muted']}" letter-spacing="0.06em">BERNE · JERUSALEM · GURUGRAM · YANGON</text>

  <!-- Bottom Rail -->
  <line x1="0" y1="{h-36}" x2="{w}" y2="{h-36}" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="{h-36}" width="{w}" height="36" fill="{p['panel']}"/>
  <text x="28" y="{h-14}" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.06em">JAVA AST &amp; INTELLIGENCE</text>
  <text x="290" y="{h-14}" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.06em">MULTI-BROKER FINTECH</text>
  <text x="560" y="{h-14}" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.06em">REAL-TIME SAAS &amp; TELEMETRY</text>
  <text class="tnum" x="960" y="{h-14}" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.07em">10 PUBLIC · 2 PRIVATE</text>
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 2. 5-STAGE BUILD WORKFLOW SVG (1200 x 216)
# ─────────────────────────────────────────────────────────────────────────────
def build_protocol(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 216

    stages = [
        ("01", "CONCEIVE", "Human · BA &amp; Domain", "Problem, money flows, edge cases", "Owner: Human"),
        ("02", "DESIGN", "Human · Architecture", "Data model, invariants, API spec", "Owner: Human"),
        ("03", "BUILD", "AI-Accelerated", "Scaffolding, code, tests, speed", "Focus: Speed"),
        ("04", "VERIFY", "Human · Senior Gate", "Reconciliation, audit, E2E checks", "Owner: Human"),
        ("05", "SHIP", "Production Handover", "Deployed, documented, maintained", "Owner: Human"),
    ]

    nodes = []
    bw, gap = 212, 20
    x0 = 28
    for i, (num, title, owner, detail, gate) in enumerate(stages):
        x = x0 + i * (bw + gap)
        is_ai = num == "03"
        head_bg = p["badge_bg"] if is_ai else p["fg"]
        head_fg = "#FFFFFF" if is_ai else p["bg"]
        nodes.append(
            f'<rect x="{x}" y="62" width="{bw}" height="114" fill="{p["panel"]}" stroke="{p["accent"] if is_ai else p["rule_hi"]}" stroke-width="1"/>'
            f'<rect x="{x}" y="62" width="{bw}" height="28" fill="{head_bg}"/>'
            f'<text class="tnum" x="{x+12}" y="80" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{head_fg}" letter-spacing="0.09em">{num} · {title}</text>'
            f'<text x="{x+12}" y="112" font-family="{SANS_SVG}" font-size="11.5" font-weight="700" fill="{p["accent_text"] if is_ai else p["fg"]}">{owner}</text>'
            f'<line x1="{x+12}" y1="124" x2="{x+bw-12}" y2="124" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<text x="{x+12}" y="144" font-family="{SANS_SVG}" font-size="11" fill="{p["muted"]}">{detail}</text>'
            f'<text x="{x+12}" y="164" font-family="{MONO_SVG}" font-size="9.5" fill="{p["dim"]}" letter-spacing="0.05em">{gate}</text>'
        )
        if i < 4:
            ax1, ax2 = x + bw, x + bw + gap
            nodes.append(
                f'<line x1="{ax1}" y1="119" x2="{ax2}" y2="119" stroke="{p["rule_hi"]}" stroke-width="1.5"/>'
                f'<polygon points="{ax2-6},115 {ax2},119 {ax2-6},123" fill="{p["accent"]}"/>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="5-Stage AI-Accelerated Engineering Workflow">
  <defs>
    <style>
      .tnum {{ font-variant-numeric: tabular-nums; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="40" fill="{p['panel']}"/>
  <line x1="0" y1="40" x2="{w}" y2="40" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="0" width="6" height="40" fill="{p['accent']}"/>
  <text x="20" y="24" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.1em">AI-ACCELERATED BUILD WORKFLOW</text>
  <text x="1084" y="24" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.08em">5 STAGES</text>

  {''.join(nodes)}

  <line x1="0" y1="190" x2="{w}" y2="190" stroke="{p['rule']}" stroke-width="1"/>
  <text x="28" y="207" font-family="{SANS_SVG}" font-size="11" fill="{p['muted']}">AI handles scaffolding, boilerplate, test generation, and iteration.</text>
  <text x="640" y="207" font-family="{SANS_SVG}" font-size="11" font-weight="600" fill="{p['fg']}">I own architecture, domain rules, correctness, and final sign-off.</text>
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 3. GLOBAL ONSITE DELIVERY MAP SVG (1200 x 186)
# ─────────────────────────────────────────────────────────────────────────────
def build_ops_map(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 186
    sites = [
        (160, 102, "BERNE, CH", "46.9480° N · 7.4474° E", "Onsite Delivery · Europe"),
        (450, 102, "JERUSALEM, IL", "31.7683° N · 35.2137° E", "Onsite Delivery · EMEA"),
        (740, 102, "GURUGRAM, IN", "28.4595° N · 77.0266° E", "Base · TCS BaNCS Securities"),
        (1030, 102, "YANGON, MM", "16.8409° N · 96.1735° E", "Onsite Delivery · APAC"),
    ]
    arcs = [
        f'<path d="M740,102 Q450,28 160,102" fill="none" stroke="{p["accent"]}" stroke-width="1.2" stroke-dasharray="5 5"/>',
        f'<path d="M740,102 Q595,52 450,102" fill="none" stroke="{p["rule_hi"]}" stroke-width="1.2" stroke-dasharray="4 4"/>',
        f'<path d="M740,102 Q885,52 1030,102" fill="none" stroke="{p["rule_hi"]}" stroke-width="1.2" stroke-dasharray="4 4"/>',
    ]

    markers = []
    for sx, sy, city, coord, role in sites:
        is_hq = role.startswith("Base")
        c = p["accent"] if is_hq else p["fg"]
        ring = f'<rect x="{sx-10}" y="{sy-10}" width="20" height="20" fill="none" stroke="{p["accent"]}" stroke-width="1"/>' if is_hq else ""
        markers.append(
            f'{ring}'
            f'<rect x="{sx-4}" y="{sy-4}" width="8" height="8" fill="{c}"/>'
            f'<text x="{sx}" y="{sy+26}" text-anchor="middle" font-family="{MONO_SVG}" font-size="12" font-weight="700" fill="{p["fg"]}" letter-spacing="0.09em">{city}</text>'
            f'<text x="{sx}" y="{sy+44}" text-anchor="middle" font-family="{MONO_SVG}" font-size="10" fill="{p["muted"]}" letter-spacing="0.04em" font-variant-numeric="tabular-nums">{coord}</text>'
            f'<text x="{sx}" y="{sy+62}" text-anchor="middle" font-family="{SANS_SVG}" font-size="11" font-weight="{"700" if is_hq else "400"}" fill="{p["accent_text"] if is_hq else p["dim"]}">{role}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Global Onsite Delivery — Berne, Jerusalem, Gurugram, Yangon">
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="38" fill="{p['panel']}"/>
  <line x1="0" y1="38" x2="{w}" y2="38" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="0" width="6" height="38" fill="{p['accent']}"/>
  <text x="20" y="23" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.1em">GLOBAL ONSITE DELIVERY · 14+ YRS TCS BaNCS SECURITIES</text>
  <text x="958" y="23" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.06em">SIT BE 2012 · CGPA 9.03</text>

  <line x1="28" y1="102" x2="1172" y2="102" stroke="{p['rule']}" stroke-width="1"/>
  {''.join(arcs)}
  {''.join(markers)}
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 4. AVAILABILITY & SIGN-OFF FOOTER SVG (1200 x 136)
# ─────────────────────────────────────────────────────────────────────────────
def build_dispatch(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 136
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Availability and contact — Manvendra Pratap Singh">
  <rect width="{w}" height="{h}" fill="{p['panel']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="4" fill="{p['accent']}"/>
  <text x="28" y="38" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.1em">AVAILABILITY</text>
  <text x="28" y="66" font-family="{SANS_SVG}" font-size="17" font-weight="700" fill="{p['fg']}" letter-spacing="-0.01em">Open to senior full-time roles (BA or Dev Lead: securities, fintech, Java)</text>
  <text x="28" y="90" font-family="{SANS_SVG}" font-size="12.5" fill="{p['muted']}">Freelance sprints from July 2027 · 90-day notice period (flexible for the right role) · IST hours</text>
  <line x1="28" y1="104" x2="1172" y2="104" stroke="{p['rule']}" stroke-width="1"/>
  <text x="28" y="123" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.06em">github.com/manvenpratap · linkedin.com/in/manvenpratapsingh</text>
  <text x="1032" y="123" font-family="{MONO_SVG}" font-size="10.5" fill="{p['dim']}" letter-spacing="0.06em">GURUGRAM, IN</text>
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 4b. REPOSITORY INDEX (1200px dual-theme clickable Swiss-industrial strips)
# ─────────────────────────────────────────────────────────────────────────────
REPO_INDEX = [
    ("01", "codelens", "https://github.com/manvenpratap/codelens", "Public", 0, "Java 17+ · Three.js · H2 · Lucene", 312, "Offline AST, 3D City, call graphs & blast-radius Sankey"),
    ("02", "JavaLens", "https://github.com/manvenpratap/JavaLens", "Public", 1, "Java 17+ · Compiler Tree API", 90, "Zero-dependency AST static analysis, semantic diff & merge"),
    ("03", "Vaultra", "https://github.com/manvenpratap/Vaultra", "Public", 0, "TS · Python · FastAPI · Next.js", 921, "Multi-broker family desk, ITR 112A & 111A, AIS, F&O audit"),
    ("04", "CricOS", "https://github.com/manvenpratap/CricOS", "Public", 0, "TS · Fastify · Postgres · SSE", 183, "MCC 42-Law FSM, live SSE broadcasts, double-entry GST ledger"),
    ("05", "TallyPitch", "https://github.com/manvenpratap/TallyPitch", "Public", 0, "HTML · TypeScript · PWA", 89, "Ad-free cricket scoring, 0ms rollback, DLS, NRR, OBS overlays"),
    ("06", "ProjectPulse", "https://github.com/manvenpratap/ProjectPulse", "Public", 0, "React 19 · TypeScript · SheetJS", 226, "Local-first PM cockpit, Gantt, RAID & Excel sync workstation"),
    ("07", "ProjectPulse-Html", "https://github.com/manvenpratap/ProjectPulse-Html", "Public", 1, "HTML5 · JS · CSS · IndexedDB", 606, "Zero-server ~80k LOC PM monolith with Archify diagrams"),
    ("08", "loglens", "https://github.com/manvenpratap/loglens", "Public", 0, "HTML5 · Web Workers · Streams", 296, "Browser-local trace waterfalls, call trees & query workbench"),
    ("09", "Synodix", "https://github.com/manvenpratap/Synodix", "Public", 0, "TS · Python · SwissEph · DE421", 154, "Dual-engine ephemeris cross-validating 9 world traditions"),
    ("10", "DataForge", "https://github.com/manvenpratap/DataForge", "Public", 0, "HTML · Python · JavaScript", 4, "Single-file spreadsheet explorer & live browser dashboard"),
    ("11", "TheTataStory", None, "Private", 0, "Three.js · WebGL · GLSL", None, "159-year cash-flow & trusts research terminal (1868–2026)"),
    ("12", "SkyDex", None, "Private", 0, "Three.js · R3F · ADS-B · Gemini", None, "Live-aircraft celestial intercept globe & telemetry HUD"),
]


def build_repo_index_header(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 74
    total_commits = sum(r[6] for r in REPO_INDEX if r[6] is not None)
    pub_count = sum(1 for r in REPO_INDEX if r[3] == "Public")
    priv_count = len(REPO_INDEX) - pub_count
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Repository Index — {pub_count} Public, {priv_count} Private, {total_commits:,} Commits">
  <defs><style>.tnum {{ font-variant-numeric: tabular-nums; }}</style></defs>
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="40" fill="{p['panel']}"/>
  <line x1="0" y1="40" x2="{w}" y2="40" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="0" width="6" height="40" fill="{p['accent']}"/>
  <text x="20" y="24" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.1em">REPOSITORY INDEX</text>
  <text class="tnum" x="1174" y="24" text-anchor="end" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.08em">{pub_count} PUBLIC · {priv_count} PRIVATE · {total_commits:,} COMMITS</text>
  <text x="28" y="62" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p['dim']}" letter-spacing="0.09em">#</text>
  <text x="68" y="62" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p['dim']}" letter-spacing="0.09em">REPOSITORY</text>
  <text x="268" y="62" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p['dim']}" letter-spacing="0.09em">ACCESS</text>
  <text x="364" y="62" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p['dim']}" letter-spacing="0.09em">PRIMARY STACK</text>
  <text x="672" y="62" text-anchor="end" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p['dim']}" letter-spacing="0.09em">COMMITS</text>
  <text x="758" y="62" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p['dim']}" letter-spacing="0.09em">CORE CAPABILITY</text>
  <text x="1174" y="62" text-anchor="end" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p['dim']}" letter-spacing="0.09em">OPEN</text>
</svg>
'''


def build_repo_row(row: tuple, idx: int, mode: str) -> str:
    num, name, url, access, stars, stack, commits, desc = row
    p = THEMES[mode]
    w, h = 1200, 48
    max_commits = max(r[6] for r in REPO_INDEX if r[6] is not None)
    bg = p["panel"] if idx % 2 == 0 else p["panel2"]
    is_priv = access == "Private"
    rail = p["accent"] if is_priv else p["rule_hi"]

    name_x = 68
    star_svg = ""
    if stars > 0:
        # Place crisp star pill right after estimated bold name width
        sx = name_x + int(len(name) * 7.8) + 12
        star_svg = (
            f'<rect x="{sx}" y="15" width="32" height="18" fill="{p["bg"]}" stroke="{p["rule_hi"]}" stroke-width="1"/>'
            f'<text class="tnum" x="{sx+16}" y="27.5" text-anchor="middle" font-family="{MONO_SVG}" font-size="9.5" font-weight="700" fill="{p["fg"]}">★{stars}</text>'
        )

    pill_border = p["accent"] if is_priv else p["rule_hi"]
    pill_dot = p["accent"] if is_priv else p["green"]
    pill_txt = p["accent_text"] if is_priv else p["muted"]
    pill_label = "PRIVATE" if is_priv else "PUBLIC"

    if commits is None:
        comm_svg = (
            f'<text x="672" y="28" text-anchor="end" font-family="{MONO_SVG}" font-size="11" fill="{p["dim"]}">—</text>'
            f'<rect x="684" y="22" width="52" height="4" fill="{p["rule"]}"/>'
        )
    else:
        bar_w = max(2, round(52 * commits / max_commits))
        bar_fill = p["accent"] if commits >= 600 else p["fg"]
        comm_svg = (
            f'<text class="tnum" x="672" y="28" text-anchor="end" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p["fg"]}">{commits}</text>'
            f'<rect x="684" y="22" width="52" height="4" fill="{p["rule"]}"/>'
            f'<rect x="684" y="22" width="{bar_w}" height="4" fill="{bar_fill}"/>'
        )

    cue_svg = (
        f'<text x="1174" y="28" text-anchor="end" font-family="{MONO_SVG}" font-size="11" fill="{p["dim"]}">—</text>'
        if is_priv
        else f'<text x="1174" y="29" text-anchor="end" font-family="{MONO_SVG}" font-size="13" font-weight="700" fill="{p["accent_text"]}">↗</text>'
    )

    label = html.escape(f"{num} {name} ({access}) — {desc}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
  <defs><style>.tnum {{ font-variant-numeric: tabular-nums; }}</style></defs>
  <rect width="{w}" height="{h}" fill="{bg}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="0" width="4" height="{h}" fill="{rail}"/>
  <text class="tnum" x="28" y="28" font-family="{MONO_SVG}" font-size="10.5" fill="{p['dim']}" letter-spacing="0.06em">{num}</text>
  <text x="{name_x}" y="28.5" font-family="{SANS_SVG}" font-size="13.5" font-weight="700" fill="{p['fg']}" letter-spacing="-0.01em">{html.escape(name)}</text>
  {star_svg}
  <rect x="268" y="14" width="68" height="20" fill="{p['bg']}" stroke="{pill_border}" stroke-width="1"/>
  <rect x="276" y="22" width="4" height="4" fill="{pill_dot}"/>
  <text x="286" y="27.5" font-family="{MONO_SVG}" font-size="8.8" font-weight="700" fill="{pill_txt}" letter-spacing="0.07em">{pill_label}</text>
  <text x="364" y="28" font-family="{MONO_SVG}" font-size="10" fill="{p['muted']}">{html.escape(stack)}</text>
  {comm_svg}
  <text x="758" y="28" font-family="{SANS_SVG}" font-size="11.5" fill="{p['muted']}">{html.escape(desc)}</text>
  {cue_svg}
</svg>
'''


def build_repo_index_footer(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 34
    max_commits = max(r[6] for r in REPO_INDEX if r[6] is not None)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Repository Index Footer">
  <defs><style>.tnum {{ font-variant-numeric: tabular-nums; }}</style></defs>
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <text x="20" y="21" font-family="{SANS_SVG}" font-size="10.5" fill="{p['muted']}">Click any public row to open its repository · Private builds are showcased in Selected Work above.</text>
  <text class="tnum" x="1174" y="21" text-anchor="end" font-family="{MONO_SVG}" font-size="9.5" fill="{p['dim']}" letter-spacing="0.06em">BAR SCALE: {max_commits} MAX (VAULTRA) · RED BAR ≥ 600</text>
</svg>
'''


def write_repo_index_assets() -> None:
    for mode in ("dark", "light"):
        (ASSETS / f"repo-index-header-{mode}.svg").write_text(build_repo_index_header(mode))
        (ASSETS / f"repo-index-footer-{mode}.svg").write_text(build_repo_index_footer(mode))
        for idx, row in enumerate(REPO_INDEX):
            slug = f"repo-{row[0]}-{row[1].lower()}-{mode}.svg"
            (ASSETS / slug).write_text(build_repo_row(row, idx, mode))
    print(f"Wrote {2 * (len(REPO_INDEX) + 2)} repo-index SVGs.")


# ─────────────────────────────────────────────────────────────────────────────
# 5. COMPOSITED 2X RETINA EXHIBIT PLATES (Pillow)
# ─────────────────────────────────────────────────────────────────────────────
def load_font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.load_default()


def cover_crop(img: Image.Image, tw: int, th: int, focus_x: float = 0.5, focus_y: float = 0.5) -> Image.Image:
    sw, sh = img.size
    sr = sw / sh
    tr = tw / th
    if sr > tr:
        nw = int(sh * tr)
        x0 = int((sw - nw) * focus_x)
        img = img.crop((max(0, x0), 0, min(sw, x0 + nw), sh))
    else:
        nh = int(sw / tr)
        y0 = int((sh - nh) * focus_y)
        img = img.crop((0, max(0, y0), sw, min(sh, y0 + nh)))
    return img.resize((tw, th), Image.Resampling.LANCZOS)


def contain_fit(img: Image.Image, tw: int, th: int, bg: tuple = (10, 10, 10)) -> Image.Image:
    """Scale screenshot to fit completely inside (tw, th) with zero clipped headers or buttons."""
    sw, sh = img.size
    scale = min(tw / sw, th / sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (tw, th), bg)
    canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2))
    return canvas


def draw_hazard_stripe(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, color: tuple, step: int = 16) -> None:
    h = y1 - y0
    tmp = Image.new("RGB", (x1 - x0, h), (17, 17, 17))
    td = ImageDraw.Draw(tmp)
    for sx in range(-h, (x1 - x0) + h, step):
        td.polygon([(sx, h), (sx + step // 2, h), (sx + h + step // 2, 0), (sx + h, 0)], fill=color)
    draw._image.paste(tmp, (x0, y0))


def anonymize_vaultra_margin_matrix(img: Image.Image) -> Image.Image:
    """Replace real family member names in Vault Margin Matrix with generic demo labels."""
    out = img.copy().convert("RGB")
    d = ImageDraw.Draw(out)
    font = load_font(FONT_SANS_BOLD, 12, index=0)
    rows = [
        (231, (25, 34, 54), "Vault A"),
        (257, (25, 34, 54), "Vault B"),
        (284, (25, 34, 54), "Vault C"),
        (310, (25, 35, 55), "Vault D"),
    ]
    for cy, bg, label in rows:
        # Paint cleanly over name glyphs only (preserve colored dot <=309 and bars >=385)
        d.rectangle([311, cy - 10, 383, cy + 10], fill=bg)
        d.text((316, cy - 7), label, font=font, fill=(222, 229, 240))
    return out


def make_exhibit_plate(
    out_path: Path,
    spec_id: str,
    status_label: str,
    title: str,
    stack: str,
    metrics: str,
    caption: str,
    image_specs: list[dict],
    size: tuple[int, int] = (1200, 760),
    is_private: bool = False,
    layout: str = "auto",
) -> None:
    """Create a razor-sharp 90-degree Swiss-industrial Exhibit Plate."""
    W, H = size
    BG = (10, 10, 10)
    PANEL = (17, 17, 17)
    FG = (234, 234, 234)
    MUTED = (154, 154, 154)
    RULE_HI = (68, 68, 68)
    RED = (255, 42, 42)
    ACCENT_TEXT = (255, 82, 82)   # >= 5.9:1 on PANEL
    BADGE_RED = (200, 20, 20)     # White text = 5.89:1 WCAG AA
    GREEN = (74, 246, 38)

    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)

    f_mono_xs = load_font(FONT_MENLO, 13)
    f_mono_sm = load_font(FONT_MENLO, 14)
    f_mono_md = load_font(FONT_MENLO, 16)
    f_title = load_font(FONT_SANS_BOLD, 34 if W >= 1400 else 28, index=1)

    top_h = 52
    bot_h = 104
    pad = 16

    # Top header strip
    draw.rectangle([0, 0, W, top_h], fill=PANEL)
    draw.line([(0, top_h), (W, top_h)], fill=RULE_HI, width=1)
    badge_w = 132
    draw.rectangle([0, 0, badge_w, top_h], fill=BADGE_RED)
    bw_txt = draw.textlength(spec_id, font=f_mono_md)
    draw.text(((badge_w - bw_txt) // 2, 16), spec_id, font=f_mono_md, fill=(255, 255, 255))

    status_col = RED if is_private else GREEN
    draw.rectangle([badge_w + 18, 22, badge_w + 26, 30], fill=status_col)
    draw.text((badge_w + 35, 18), status_label, font=f_mono_sm, fill=FG)

    tw = draw.textlength(metrics, font=f_mono_sm)
    draw.text((W - tw - 18, 18), metrics, font=f_mono_sm, fill=MUTED)

    # Viewport area (reserve 8px hazard stripe below viewport for private builds)
    hazard_h = 8 if is_private else 0
    vx0, vy0, vx1, vy1 = pad, top_h + pad, W - pad, H - bot_h - hazard_h - pad
    vw, vh = vx1 - vx0, vy1 - vy0
    draw.rectangle([vx0 - 1, vy0 - 1, vx1 + 1, vy1 + 1], outline=RULE_HI, width=1)

    if layout == "mobile_strip":
        # Sleek row of portrait mobile device frames with dedicated bottom label bar
        n = len(image_specs)
        bar_h = 24
        bezel = 6
        phone_h = vh - bar_h - 14
        phone_w = int(round(phone_h * 0.49))
        card_w = phone_w + bezel * 2
        gap = min(44, max(16, (vw - n * card_w) // max(1, n + 1)))
        total_w = n * card_w + (n - 1) * gap
        start_x = vx0 + (vw - total_w) // 2
        top_y = vy0 + 7
        # Subtle dark stage backdrop
        draw.rectangle([vx0, vy0, vx1, vy1], fill=(8, 12, 18))
        for idx, sp in enumerate(image_specs):
            cx = start_x + idx * (card_w + gap)
            src = Image.open(sp["path"]).convert("RGB")
            if sp.get("transform") == "vaultra_anon":
                src = anonymize_vaultra_margin_matrix(src)
            if "crop" in sp:
                l, t, r, b = sp["crop"]
                sw, sh = src.size
                src = src.crop((int(sw * l), int(sh * t), int(sw * r), int(sh * b)))
            if sp.get("fit") == "contain":
                framed = contain_fit(src, phone_w, phone_h - 2, bg=sp.get("bg", (10, 14, 22)))
            else:
                framed = cover_crop(src, phone_w, phone_h - 2, sp.get("fx", 0.5), sp.get("fy", 0.0))
            # Outer hairline chassis + bezel
            draw.rectangle([cx, top_y, cx + card_w, top_y + phone_h + bezel], fill=(16, 20, 26), outline=RED if idx == 0 else RULE_HI, width=1)
            canvas.paste(framed, (cx + bezel, top_y + bezel))
            # Label strip flush below device frame
            if sp.get("tag"):
                by0 = top_y + phone_h + bezel + 8
                draw.rectangle([cx, by0, cx + card_w, by0 + bar_h], fill=PANEL, outline=RULE_HI, width=1)
                dot_col = RED if idx == 0 else MUTED
                draw.rectangle([cx + 10, by0 + 9, cx + 15, by0 + 14], fill=dot_col)
                draw.text((cx + 22, by0 + 4), sp["tag"], font=f_mono_xs, fill=FG if idx == 0 else MUTED)
    elif len(image_specs) == 1:
        sp = image_specs[0]
        src = Image.open(sp["path"]).convert("RGB")
        if "crop" in sp:
            l, t, r, b = sp["crop"]
            sw, sh = src.size
            src = src.crop((int(sw * l), int(sh * t), int(sw * r), int(sh * b)))
        if sp.get("fit") == "contain":
            framed = contain_fit(src, vw, vh, bg=sp.get("bg", BG))
        else:
            framed = cover_crop(src, vw, vh, sp.get("fx", 0.5), sp.get("fy", 0.5))
        canvas.paste(framed, (vx0, vy0))
    elif len(image_specs) == 3:
        # Asymmetric 3-panel editorial collage: exact ~16:9 hero left + 2 stacked feature panels right
        gap = 8
        left_w = int((vw - gap) * 0.64)
        right_w = vw - left_w - gap
        top_h_r = (vh - gap) // 2
        bot_h_r = vh - top_h_r - gap
        slots = [
            (vx0, vy0, left_w, vh),
            (vx0 + left_w + gap, vy0, right_w, top_h_r),
            (vx0 + left_w + gap, vy0 + top_h_r + gap, right_w, bot_h_r),
        ]
        for idx, ((px, py, pw, ph), sp) in enumerate(zip(slots, image_specs)):
            # Reserve a dedicated 24px label bar below each image so zero app pixels are ever covered
            bar_h = 24 if sp.get("tag") else 0
            img_h = ph - bar_h
            src = Image.open(sp["path"]).convert("RGB")
            if sp.get("transform") == "vaultra_anon":
                src = anonymize_vaultra_margin_matrix(src)
            if "crop" in sp:
                l, t, r, b = sp["crop"]
                sw, sh = src.size
                src = src.crop((int(sw * l), int(sh * t), int(sw * r), int(sh * b)))
            if sp.get("fit") == "contain":
                framed = contain_fit(src, pw, img_h, bg=sp.get("bg", BG))
            else:
                framed = cover_crop(src, pw, img_h, sp.get("fx", 0.5), sp.get("fy", 0.5))
            canvas.paste(framed, (px, py))
            if bar_h:
                by0 = py + img_h
                draw.rectangle([px, by0, px + pw, py + ph], fill=PANEL)
                draw.line([(px, by0), (px + pw, by0)], fill=RULE_HI, width=1)
                dot_col = RED if idx == 0 else MUTED
                draw.rectangle([px + 10, by0 + 9, px + 15, by0 + 14], fill=dot_col)
                draw.text((px + 22, by0 + 4), sp["tag"], font=f_mono_xs, fill=FG if idx == 0 else MUTED)
            draw.rectangle([px - 1, py - 1, px + pw + 1, py + ph + 1], outline=RULE_HI, width=1)
    else:
        left_w = int(vw * 0.58)
        gap = 8
        right_w = vw - left_w - gap
        for idx, (px, pw) in enumerate(((vx0, left_w), (vx0 + left_w + gap, right_w))):
            sp = image_specs[idx]
            src = Image.open(sp["path"]).convert("RGB")
            if sp.get("transform") == "vaultra_anon":
                src = anonymize_vaultra_margin_matrix(src)
            if "crop" in sp:
                l, t, r, b = sp["crop"]
                sw, sh = src.size
                src = src.crop((int(sw * l), int(sh * t), int(sw * r), int(sh * b)))
            framed = cover_crop(src, pw, vh, sp.get("fx", 0.5), sp.get("fy", 0.5))
            canvas.paste(framed, (px, vy0))
            draw.rectangle([px - 1, vy0 - 1, px + pw + 1, vy1 + 1], outline=RULE_HI, width=1)
            if sp.get("tag"):
                tag = f" {sp['tag']} "
                tag_w = int(draw.textlength(tag, font=f_mono_xs)) + 12
                ty1 = vy1 - 12
                ty0 = ty1 - 24
                draw.rectangle([px + 10, ty0, px + 10 + tag_w, ty1], fill=(10, 10, 10), outline=RED if idx == 0 else RULE_HI)
                draw.text((px + 16, ty0 + 4), tag, font=f_mono_xs, fill=FG)

    if is_private:
        draw_hazard_stripe(draw, 0, H - bot_h - hazard_h, W, H - bot_h, RED, step=22)

    # Bottom caption strip
    draw.rectangle([0, H - bot_h, W, H], fill=PANEL)
    draw.line([(0, H - bot_h), (W, H - bot_h)], fill=RULE_HI, width=1)
    draw.rectangle([0, H - bot_h, 6, H], fill=RED)

    draw.text((22, H - bot_h + 14), title.upper(), font=f_title, fill=FG)
    draw.text((22, H - bot_h + 56), caption, font=f_mono_sm, fill=MUTED)
    draw.text((22, H - bot_h + 79), stack, font=f_mono_xs, fill=ACCENT_TEXT)

    draw.rectangle([0, 0, W - 1, H - 1], outline=RULE_HI, width=1)
    canvas.save(out_path, optimize=True)
    print(f"Wrote {out_path} ({out_path.stat().st_size // 1024} KB)")


def main() -> None:
    for mode in ("dark", "light"):
        (ASSETS / f"hero-{mode}.svg").write_text(build_hero(mode), encoding="utf-8")
        (ASSETS / f"protocol-{mode}.svg").write_text(build_protocol(mode), encoding="utf-8")
        (ASSETS / f"ops-map-{mode}.svg").write_text(build_ops_map(mode), encoding="utf-8")
        (ASSETS / f"dispatch-{mode}.svg").write_text(build_dispatch(mode), encoding="utf-8")
        print(f"Wrote hero, protocol, ops-map, dispatch SVGs ({mode})")

    M = Path("/Volumes/Study/Projects/LinkedIn/media")
    MT = Path("/Volumes/Study/Projects/MultiTrader/tests/screenshots")
    CR = Path("/Volumes/Study/Projects/CricOS/tests/screenshots")
    TS = Path("/Volumes/Study/Projects/TheTataStory/.impeccable/review")

    make_exhibit_plate(
        ASSETS / "exhibit-01-codelens.png",
        spec_id="SPEC-01",
        status_label="PUBLIC · ENTERPRISE JAVA",
        title="CodeLens: Offline AST Intelligence",
        stack="JAVA 17+ · COMPILER TREE API · THREE.JS · H2 · LUCENE · JAVALIN",
        metrics="312 COMMITS · 100% OFFLINE · 608-CLASS CITY",
        caption="3D Software City, force-directed call graphs, and blast-radius Sankey with zero cloud IP exposure",
        image_specs=[
            {"path": M / "01_codelens/02_3d_software_city_macro.png", "tag": "3D SOFTWARE CITY", "fx": 0.48, "fy": 0.50},
            {"path": M / "01_codelens/10_cyber_dark_cockpit_full.png", "tag": "CALL HIERARCHY", "fx": 0.50, "fy": 0.48},
            {"path": M / "01_codelens/04_blast_radius_sankey_flow.png", "tag": "BLAST-RADIUS SANKEY", "fx": 0.46, "fy": 0.45},
        ],
        size=(1600, 748),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-02-vaultra.png",
        spec_id="SPEC-02",
        status_label="PUBLIC · FINTECH",
        title="Vaultra: Trading & Tax Desk",
        stack="TYPESCRIPT · PYTHON · FASTAPI · NEXT.JS · WEBSOCKETS",
        metrics="921 COMMITS · ZERODHA + UPSTOX · LINEAR THEME",
        caption="Multi-broker margin matrix, 12-algo dial, stat-arb pair basket, and wealth overview",
        image_specs=[
            {"path": MT / "yield_hub_spectrum_dusk.png", "tag": "MARGIN, ALGOS & TAX", "transform": "vaultra_anon", "fit": "contain", "bg": (16, 19, 35)},
            {"path": MT / "pair_modal_desktop_dusk.png", "tag": "STAT-ARB PAIR BASKET", "fit": "contain", "bg": (21, 24, 45)},
            {"path": MT / "p1_spectrum_dusk.png", "tag": "WEALTH & OPPORTUNITY HUB", "crop": (0.185, 0.145, 1.0, 0.99), "fit": "contain", "bg": (16, 19, 35)},
        ],
        size=(1600, 748),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-03-cricos.png",
        spec_id="SPEC-03",
        status_label="PUBLIC · MOBILE & REAL-TIME",
        title="CricOS: Cricket Operating System",
        stack="TYPESCRIPT · FASTIFY · POSTGRES · SSE · MOBILE-FIRST PWA",
        metrics="183 COMMITS · 42 MCC LAWS FSM · DARK STADIUM UI",
        caption="Mobile-first dark scoring studio, 8-zone wagon wheel, shot picker sheet, and player profile",
        image_specs=[
            {"path": CR / "mobile_theme_stadium.png", "tag": "LIVE MATCH", "fy": 0.0},
            {"path": CR / "mobile_scoring_studio.png", "tag": "SCORER PAD", "fy": 0.0},
            {"path": CR / "mobile_wagon_wheel.png", "tag": "WAGON WHEEL", "fy": 0.0},
            {"path": CR / "mobile_wagon_picker_sheet.png", "tag": "SHOT PICKER", "crop": (0.0, 0.13, 1.0, 1.0), "fit": "contain", "bg": (10, 14, 22)},
            {"path": CR / "test_59_mobile_contrast_stadium.png", "tag": "PLAYER PROFILE", "crop": (0.0, 0.145, 1.0, 1.0), "fit": "contain", "bg": (10, 14, 20)},
        ],
        size=(1600, 748),
        layout="mobile_strip",
    )

    make_exhibit_plate(
        ASSETS / "exhibit-04-projectpulse.png",
        spec_id="SPEC-04",
        status_label="PUBLIC · LOCAL-FIRST",
        title="ProjectPulse: PM Workstation",
        stack="VANILLA JS · REACT 19 · SHEETJS · INDEXEDDB",
        metrics="606+226 COMMITS · 1★ · OFFLINE",
        caption="Executive steering cockpit with PHI/SPI/CPI gauges, Gantt scheduler, and resource heatmap",
        image_specs=[
            {"path": M / "09_projectpulse/01_overview_dashboard.png", "tag": "EXECUTIVE COCKPIT", "fit": "contain", "bg": (5, 5, 5)},
            {"path": M / "09_projectpulse/02_gantt_scheduler.png", "tag": "GANTT SCHEDULER", "fx": 0.42, "fy": 0.30},
            {"path": M / "09_projectpulse/06_weekly_scheduler.png", "tag": "RESOURCE HEATMAP", "fx": 0.50, "fy": 0.38},
        ],
        size=(1600, 748),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-05-loglens.png",
        spec_id="SPEC-05",
        status_label="PUBLIC · TELEMETRY",
        title="LogLens: Browser Log Analyzer",
        stack="HTML5 · WEB WORKERS · STREAMS API",
        metrics="296 COMMITS · ZERO UPLOAD",
        caption="Split trace waterfall and execution call tree, topology graph, and SLA latency analytics",
        image_specs=[
            {"path": M / "08_loglens/04_split_view.png", "tag": "WATERFALL & CALL TREE", "fit": "contain", "bg": (3, 6, 9)},
            {"path": M / "08_loglens/07_graph_topology.png", "tag": "TRACE TOPOLOGY", "fx": 0.50, "fy": 0.36},
            {"path": M / "08_loglens/06_statistics_dashboard.png", "tag": "SLA & LATENCY STATS", "fx": 0.50, "fy": 0.30},
        ],
        size=(1600, 748),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-06-synodix.png",
        spec_id="SPEC-06",
        status_label="PUBLIC · SCIENTIFIC",
        title="Synodix: Astrometric Observatory",
        stack="PYTHON · FASTAPI · REACT 19 · JPL DE421",
        metrics="154 COMMITS · 9 TRADITIONS",
        caption="Dual-engine SwissEph and JPL DE421 Kundali, consensus radar matrix, and corroboration dossier",
        image_specs=[
            {"path": M / "05_synodix/02_traditions_matrix_9_systems.png", "tag": "9-TRADITION KUNDALI", "fit": "contain", "bg": (18, 16, 14)},
            {"path": M / "05_synodix/05_harmonic_aspect_radars.png", "tag": "CONSENSUS RADAR", "crop": (0.18, 0.14, 0.96, 0.86), "fit": "contain", "bg": (18, 16, 14)},
            {"path": M / "05_synodix/07_executive_reading_dossier.png", "tag": "CORROBORATION DOSSIER", "crop": (0.18, 0.14, 0.96, 0.86), "fx": 0.50, "fy": 0.35},
        ],
        size=(1600, 748),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-07-tallypitch.png",
        spec_id="SPEC-07",
        status_label="PUBLIC · PWA",
        title="TallyPitch: Match Scoring PWA",
        stack="HTML · TYPESCRIPT · DLS · OBS OVERLAYS",
        metrics="89 COMMITS · 0MS ROLLBACK",
        caption="Live ball-by-ball console, tournament ICC NRR standings, and full digital scorecard",
        image_specs=[
            {"path": M / "03_tallypitch/01_ball_by_ball_scoring_console.png", "tag": "LIVE SCORING CONSOLE", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
            {"path": M / "03_tallypitch/05_tournament_standings_nrr.png", "tag": "TOURNAMENTS & NRR", "crop": (0.24, 0.09, 0.76, 0.92), "fx": 0.50, "fy": 0.86},
            {"path": M / "03_tallypitch/03_digital_scorecard_breakdown.png", "tag": "SCORECARD & CHARTS", "crop": (0.24, 0.09, 0.76, 0.88), "fx": 0.50, "fy": 0.35},
        ],
        size=(1600, 748),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-08-tata-story.png",
        spec_id="SPEC-08",
        status_label="PRIVATE BUILD · VISUAL PROOF ONLY",
        title="The Tata Story: 159-Year Cash Flow Atlas (1868–2026)",
        stack="THREE.JS · WEBGL · GLSL SHADERS · CAPITAL-FLOW TOPOLOGY · ARCHIFY",
        metrics="PRIVATE REPO · 32 ENTITIES · 18 MODULES",
        caption="Interactive 1868–2026 historical atlas, HoldCo cash pump topology, and 25-year capital engine",
        image_specs=[
            {"path": TS / "redesign_odyssey_hero_dark.png", "tag": "159-YEAR ATLAS (1868–2026)", "crop": (0.0, 0.0, 1.0, 0.89), "fit": "contain", "bg": (3, 7, 15)},
            {"path": M / "04_the_tata_story/01_hero_institutional_terminal.png", "tag": "TCS CASH PUMP & HOLDCO", "crop": (0.12, 0.04, 0.99, 0.96), "fit": "contain", "bg": (11, 15, 23)},
            {"path": M / "04_the_tata_story/02_capital_allocation_engine.png", "tag": "25-YR CAPITAL ENGINE", "crop": (0.12, 0.05, 0.99, 0.95), "fx": 0.50, "fy": 0.48},
        ],
        size=(1600, 756),
        is_private=True,
    )


if __name__ == "__main__":
    if "--repo-index" in sys.argv:
        write_repo_index_assets()
    else:
        main()
