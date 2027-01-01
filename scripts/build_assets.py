#!/usr/bin/env python3
"""Build all static Tactical Engineering Terminal SVG schematics and
2x Retina composited screenshot exhibit plates for manvenpratap/manvenpratap.

Design system: industrial-brutalist-ui
  - Dark substrate (CRT):  #0A0A0A bg, #111111 panel, #EAEAEA ink, #FF2A2A hazard red, #4AF626 live beacon
  - Light substrate (Print): #F4F4F0 bg, #EAE8E3 panel, #0B0B0B ink, #E61919 hazard red, #128020 live beacon
  - Strict 90-degree corners, 1px grid rules, crosshairs (+), ASCII framing, zero rounded cards.
"""

from __future__ import annotations

import hashlib
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

MONO_SVG = "'JetBrains Mono','SF Mono','Menlo','DejaVu Sans Mono',monospace"
SANS_SVG = "'Inter','Helvetica Neue',Arial,sans-serif"

FONT_SANS_BOLD = "/System/Library/Fonts/HelveticaNeue.ttc"
FONT_MONO = "/System/Library/Fonts/SFNSMono.ttf"
FONT_MENLO = "/System/Library/Fonts/Menlo.ttc"

THEMES = {
    "dark": {
        "bg": "#0A0A0A",
        "panel": "#111111",
        "panel2": "#151515",
        "fg": "#EAEAEA",
        "muted": "#9A9A9A",
        "dim": "#8C8C8C",        # WCAG AA 5.62:1 on #111111 (was #4B4B4B = 2.16:1)
        "rule": "#2A2A2A",
        "rule_hi": "#484848",
        "accent": "#FF2A2A",     # Decorative lines, dots, large display
        "accent_text": "#FF5252", # Small accent text >= 5.5:1 on #111111
        "badge_bg": "#C81414",   # White text on badge = 5.63:1 WCAG AA
        "green": "#4AF626",
    },
    "light": {
        "bg": "#F4F4F0",
        "panel": "#EAE8E3",
        "panel2": "#EFECE6",
        "fg": "#0B0B0B",
        "muted": "#4B4B46",
        "dim": "#5A5A54",        # WCAG AA 5.4:1 on #EAE8E3 (was #8E8E88 = 2.69:1)
        "rule": "#C8C8C0",
        "rule_hi": "#96968D",
        "accent": "#C81414",     # WCAG AA 5.05:1 on #EAE8E3, 5.6:1 on #F4F4F0
        "accent_text": "#B81010", # WCAG AA >= 5.7:1 on #EAE8E3
        "badge_bg": "#C81414",   # White text on badge = 5.63:1 WCAG AA
        "green": "#127A1E",
    },
}


def cross(x: float, y: float, color: str, s: float = 5) -> str:
    return (
        f'<path d="M{x-s},{y} H{x+s} M{x},{y-s} V{y+s}" '
        f'stroke="{color}" stroke-width="1"/>'
    )


def barcode_svg(seed: str, x: float, y: float, h: float, color: str, max_w: float = 160) -> str:
    digest = hashlib.sha256(seed.encode()).digest()
    bits = "".join(f"{b:08b}" for b in digest)
    parts = []
    cx = x
    for i, ch in enumerate(bits):
        if cx >= x + max_w:
            break
        bw = 2 if (i % 3 == 0) else 1
        if ch == "1":
            parts.append(f'<rect x="{cx:.1f}" y="{y}" width="{bw}" height="{h}" fill="{color}"/>')
        cx += bw + (2 if i % 5 == 0 else 1.5)
    return "".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# 1. HERO MASTHEAD SVG (1200 x 360)
# ─────────────────────────────────────────────────────────────────────────────
def build_hero(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 360

    # Background schematic grid
    grid = []
    for gx in range(0, w, 60):
        grid.append(f'<line x1="{gx}" y1="42" x2="{gx}" y2="{h-34}" stroke="{p["rule"]}" stroke-width="0.6" opacity="0.55"/>')
    for gy in range(42, h - 34, 48):
        grid.append(f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}" stroke="{p["rule"]}" stroke-width="0.6" opacity="0.55"/>')

    # Right-side radar reticle (pure tactical geometry + rotating sweep line)
    rcx, rcy = 1040, 184
    radar = [
        f'<circle cx="{rcx}" cy="{rcy}" r="110" fill="none" stroke="{p["rule_hi"]}" stroke-width="1"/>',
        f'<circle cx="{rcx}" cy="{rcy}" r="76" fill="none" stroke="{p["rule"]}" stroke-width="1" stroke-dasharray="4 4"/>',
        f'<circle cx="{rcx}" cy="{rcy}" r="42" fill="none" stroke="{p["rule_hi"]}" stroke-width="1"/>',
        f'<line x1="{rcx-124}" y1="{rcy}" x2="{rcx+124}" y2="{rcy}" stroke="{p["rule"]}" stroke-width="1"/>',
        f'<line x1="{rcx}" y1="{rcy-124}" x2="{rcx}" y2="{rcy+124}" stroke="{p["rule"]}" stroke-width="1"/>',
        # Degree ticks
    ]
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        r1 = 103 if deg % 45 == 0 else 107
        r2 = 115 if deg % 45 == 0 else 112
        radar.append(
            f'<line x1="{rcx+r1*math.cos(rad):.1f}" y1="{rcy+r1*math.sin(rad):.1f}" '
            f'x2="{rcx+r2*math.cos(rad):.1f}" y2="{rcy+r2*math.sin(rad):.1f}" '
            f'stroke="{p["accent"] if deg % 90 == 0 else p["rule_hi"]}" stroke-width="1"/>'
        )
    # 3 onsite delivery blips + Gurugram HQ (28.4595° N, 77.0266° E)
    blips = [(rcx + 18, rcy - 12, "GGN"), (rcx - 58, rcy - 38, "BRN"), (rcx - 24, rcy - 18, "JRS"), (rcx + 52, rcy + 16, "YGN")]
    blip_svg = []
    for bx, by, lbl in blips:
        col = p["accent"] if lbl == "GGN" else p["fg"]
        blip_svg.append(f'<rect x="{bx-2.5}" y="{by-2.5}" width="5" height="5" fill="{col}"/>')
        blip_svg.append(f'<text x="{bx+7}" y="{by+3.5}" font-family="{MONO_SVG}" font-size="10" font-weight="700" fill="{p["muted"]}" letter-spacing="0.06em">{lbl}</text>')

    # Oscilloscope waveform inside bottom-left strip
    pts = []
    for i in range(0, 420, 6):
        t = i / 420.0
        amp = math.exp(-((t - 0.35) ** 2) / 0.0012) * -18 + math.exp(-((t - 0.39) ** 2) / 0.0005) * 14 + math.sin(t * 28) * 2
        pts.append(f"{28 + i},{295 + amp:.1f}")
    wave_path = "M " + " L ".join(pts)

    scan_def = ""
    scan_rect = ""
    if mode == "dark":
        scan_def = (
            '<pattern id="crt-hero" width="4" height="4" patternUnits="userSpaceOnUse">'
            '<rect y="0" width="4" height="1" fill="#000000" fill-opacity="0.22"/>'
            '</pattern>'
        )
        # Render subtle scanlines behind foreground display type so letters remain razor-sharp
        scan_rect = f'<rect width="{w}" height="{h}" fill="url(#crt-hero)" pointer-events="none"/>'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Manvendra Pratap Singh — Tactical Engineering Terminal">
  <defs>
    {scan_def}
    <style>
      .tnum {{ font-variant-numeric: tabular-nums; }}
      .sweep {{ transform-origin: {rcx}px {rcy}px; animation: spin 7s linear infinite; }}
      .blink {{ animation: blink 1.8s steps(2, start) infinite; }}
      .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
      @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes blink {{ 0%,49% {{ opacity: 1; }} 50%,100% {{ opacity: 0.15; }} }}
      @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .sweep, .blink, .pulse {{ animation: none !important; opacity: 1 !important; }}
      }}
    </style>
  </defs>

  <!-- Base substrate -->
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  {''.join(grid)}
  {scan_rect}
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>

  <!-- Top Classification Bar -->
  <rect x="0" y="0" width="{w}" height="42" fill="{p['panel']}"/>
  <line x1="0" y1="42" x2="{w}" y2="42" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="12" height="42" fill="{p['accent']}"/>
  <text x="26" y="25" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.14em">[ DOSSIER // MANVENPRATAP ]</text>
  <text x="310" y="25" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.1em">CLASS: PUBLIC ENGINEERING ARCHIVE</text>
  <text class="tnum" x="650" y="25" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.1em">28.4595° N · 77.0266° E · IST</text>
  <rect class="pulse" x="980" y="17" width="8" height="8" fill="{p['green']}"/>
  <text x="996" y="25" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['fg']}" letter-spacing="0.12em">SYS ONLINE</text>
  <text class="tnum" x="1108" y="25" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.1em">REV 27.1</text>

  <!-- Left Accent Bar + Macro Wordmark -->
  <rect x="28" y="72" width="46" height="4" fill="{p['accent']}"/>
  <text x="86" y="78" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.13em">SYSTEMS ARCHITECT  ·  14YRS SECURITIES &amp; FINTECH  ·  AI-ACCELERATED BUILDER</text>

  <text x="26" y="156" font-family="{SANS_SVG}" font-weight="900" font-size="78" fill="{p['fg']}" letter-spacing="-0.04em">MANVENDRA</text>
  <text x="26" y="226" font-family="{SANS_SVG}" font-weight="900" font-size="78" fill="{p['fg']}" letter-spacing="-0.04em">PRATAP SINGH<tspan fill="{p['accent']}">_</tspan></text>

  <!-- Tactical Subline -->
  <text x="28" y="260" font-family="{MONO_SVG}" font-size="12" fill="{p['fg']}" letter-spacing="0.08em">&gt;&gt;&gt; PRODUCTION SYSTEMS THAT HANDLE MONEY, DATA &amp; SCALE — NOT DEMO APPS<tspan class="blink" fill="{p['accent']}"> █</tspan></text>

  <!-- Oscilloscope Signal -->
  <line x1="28" y1="295" x2="448" y2="295" stroke="{p['rule_hi']}" stroke-width="1"/>
  <path d="{wave_path}" fill="none" stroke="{p['accent']}" stroke-width="1.6"/>
  <text x="462" y="299" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.08em">SIGNAL // DAILY GRAPHQL SYNC · 365D</text>

  <!-- Barcode stamp -->
  {barcode_svg("manvenpratap-2027-dossier", 718, 281, 24, p['fg'], 165)}

  <!-- Right Radar Assembly -->
  <line x1="896" y1="42" x2="896" y2="326" stroke="{p['rule']}" stroke-width="1"/>
  {''.join(radar)}
  <g class="sweep">
    <path d="M{rcx},{rcy} L{rcx+108},{rcy-18} A110,110 0 0,0 {rcx+84},{rcy-70} Z" fill="{p['accent']}" opacity="0.18"/>
    <line x1="{rcx}" y1="{rcy}" x2="{rcx+109}" y2="{rcy-10}" stroke="{p['accent']}" stroke-width="1.5"/>
  </g>
  <circle cx="{rcx}" cy="{rcy}" r="3" fill="{p['accent']}"/>
  {''.join(blip_svg)}
  <text x="920" y="316" font-family="{MONO_SVG}" font-size="10" fill="{p['muted']}" letter-spacing="0.08em">OPS THEATER: CH / IL / MM / IN</text>

  <!-- Bottom Rail -->
  <line x1="0" y1="326" x2="{w}" y2="326" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="326" width="{w}" height="34" fill="{p['panel']}"/>
  <text x="28" y="347" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.09em">TRACK 01: JAVA AST &amp; INTELLIGENCE</text>
  <text x="342" y="347" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.09em">TRACK 02: MULTI-BROKER FINTECH</text>
  <text x="642" y="347" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.09em">TRACK 03: REAL-TIME SAAS &amp; TELEMETRY</text>
  <text x="954" y="347" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.09em">[ 10 PUBLIC · 2 PRIVATE ]</text>

  {cross(896, 42, p['accent'])}
  {cross(896, 326, p['accent'])}
  {cross(12, 326, p['rule_hi'])}
  {cross(w - 12, 326, p['rule_hi'])}
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 2. 5-STAGE BUILD PROTOCOL SCHEMATIC SVG (1200 x 216)
# ─────────────────────────────────────────────────────────────────────────────
def build_protocol(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 216

    stages = [
        ("01", "CONCEIVE", "HUMAN // BA + DOMAIN", "Problem, money flows, edge cases"),
        ("02", "DESIGN", "HUMAN // 14YRS ARCH", "Data model, invariants, API spec"),
        ("03", "BUILD [AI]", "AI ACCELERATED", "Scaffolding, code, tests, speed"),
        ("04", "VERIFY", "HUMAN // SENIOR GATE", "Reconciliation, audit, E2E check"),
        ("05", "SHIP", "PRODUCTION HANDOVER", "Deployed, documented, zero slop"),
    ]

    nodes = []
    bw, gap = 212, 20
    x0 = 28
    for i, (num, title, owner, detail) in enumerate(stages):
        x = x0 + i * (bw + gap)
        is_ai = num == "03"
        head_bg = p["badge_bg"] if is_ai else p["fg"]
        head_fg = "#FFFFFF" if is_ai else p["bg"]
        nodes.append(
            f'<rect x="{x}" y="68" width="{bw}" height="108" fill="{p["panel"]}" stroke="{p["accent"] if is_ai else p["rule_hi"]}" stroke-width="1"/>'
            f'<rect x="{x}" y="68" width="{bw}" height="26" fill="{head_bg}"/>'
            f'<text x="{x+10}" y="85" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{head_fg}" letter-spacing="0.1em">{num} // {title}</text>'
            f'<text x="{x+10}" y="114" font-family="{MONO_SVG}" font-size="10" font-weight="700" fill="{p["accent_text"] if is_ai else p["fg"]}" letter-spacing="0.06em">{owner}</text>'
            f'<line x1="{x+10}" y1="124" x2="{x+bw-10}" y2="124" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<text x="{x+10}" y="144" font-family="{MONO_SVG}" font-size="10" fill="{p["muted"]}" letter-spacing="0.01em">{detail}</text>'
            f'<text x="{x+10}" y="164" font-family="{MONO_SVG}" font-size="9.5" fill="{p["dim"]}" letter-spacing="0.06em">GATE: {"SPEED" if is_ai else "AUTHORITY"}</text>'
        )
        if i < 4:
            ax1, ax2 = x + bw, x + bw + gap
            nodes.append(
                f'<line x1="{ax1}" y1="122" x2="{ax2}" y2="122" stroke="{p["rule_hi"]}" stroke-width="1.5"/>'
                f'<polygon points="{ax2-6},118 {ax2},122 {ax2-6},126" fill="{p["accent"]}"/>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="5-Stage AI-Accelerated Engineering Protocol">
  <defs>
    <style>
      .bus-pulse {{ animation: travel 4.5s linear infinite; }}
      @keyframes travel {{
        0% {{ transform: translateX(0px); opacity: 0; }}
        8% {{ opacity: 1; }}
        92% {{ opacity: 1; }}
        100% {{ transform: translateX(1136px); opacity: 0; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .bus-pulse {{ animation: none !important; opacity: 0 !important; }}
      }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="38" fill="{p['panel']}"/>
  <line x1="0" y1="38" x2="{w}" y2="38" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="0" width="6" height="38" fill="{p['accent']}"/>
  <text x="20" y="23" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.12em">PROTOCOL // EXECUTION PIPELINE: AI = ACCELERATOR  ·  HUMAN = ARCHITECT</text>
  <text x="984" y="23" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.1em">UNIT / PRC-05</text>

  <!-- Animated signal bus above cards -->
  <line x1="28" y1="53" x2="1172" y2="53" stroke="{p['rule']}" stroke-width="1" stroke-dasharray="3 4"/>
  <rect class="bus-pulse" x="28" y="50" width="22" height="6" fill="{p['accent']}"/>

  {''.join(nodes)}

  <line x1="0" y1="190" x2="{w}" y2="190" stroke="{p['rule']}" stroke-width="1"/>
  <text x="28" y="207" font-family="{MONO_SVG}" font-size="10" fill="{p['muted']}" letter-spacing="0.06em">AI OWNS: SCAFFOLDING · BOILERPLATE · TEST GENERATION · ITERATION</text>
  <text x="614" y="207" font-family="{MONO_SVG}" font-size="10" fill="{p['fg']}" letter-spacing="0.06em">HUMAN OWNS: ARCHITECTURE · DOMAIN RULES · MONEY CORRECTNESS · FINAL GATE</text>
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 3. ONSITE DELIVERY THEATER MAP SVG (1200 x 192)
# ─────────────────────────────────────────────────────────────────────────────
def build_ops_map(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 192
    sites = [
        (160, 108, "BERNE, CH", "46.9480° N · 7.4474° E", "ONSITE DELIVERY // EUROPE"),
        (450, 108, "JERUSALEM, IL", "31.7683° N · 35.2137° E", "ONSITE DELIVERY // EMEA"),
        (740, 108, "GURUGRAM, IN", "28.4595° N · 77.0266° E", "HQ // TCS BaNCS SECURITIES"),
        (1030, 108, "YANGON, MM", "16.8409° N · 96.1735° E", "ONSITE DELIVERY // APAC"),
    ]
    arcs = []
    # Great-circle schematic arcs anchored from Gurugram HQ
    arcs.append(f'<path d="M740,108 Q450,30 160,108" fill="none" stroke="{p["accent"]}" stroke-width="1.2" stroke-dasharray="5 5"/>')
    arcs.append(f'<path d="M740,108 Q595,54 450,108" fill="none" stroke="{p["rule_hi"]}" stroke-width="1.2" stroke-dasharray="4 4"/>')
    arcs.append(f'<path d="M740,108 Q885,54 1030,108" fill="none" stroke="{p["rule_hi"]}" stroke-width="1.2" stroke-dasharray="4 4"/>')

    markers = []
    for sx, sy, city, coord, role in sites:
        is_hq = "HQ" in role
        c = p["accent"] if is_hq else p["fg"]
        ring = f'<rect class="ping" x="{sx-10}" y="{sy-10}" width="20" height="20" fill="none" stroke="{p["accent"]}" stroke-width="1"/>' if is_hq else ""
        markers.append(
            f'{ring}'
            f'<rect x="{sx-4}" y="{sy-4}" width="8" height="8" fill="{c}"/>'
            f'<text x="{sx}" y="{sy+26}" text-anchor="middle" font-family="{MONO_SVG}" font-size="12" font-weight="700" fill="{p["fg"]}" letter-spacing="0.1em">{city}</text>'
            f'<text x="{sx}" y="{sy+43}" text-anchor="middle" font-family="{MONO_SVG}" font-size="10" fill="{p["muted"]}" letter-spacing="0.04em" font-variant-numeric="tabular-nums">{coord}</text>'
            f'<text x="{sx}" y="{sy+60}" text-anchor="middle" font-family="{MONO_SVG}" font-size="10" font-weight="{"700" if is_hq else "400"}" fill="{p["accent_text"] if is_hq else p["dim"]}" letter-spacing="0.07em">{role}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Global Onsite Delivery Theater">
  <defs>
    <style>
      .ping {{ animation: ping 2.4s ease-out infinite; transform-origin: 740px 108px; }}
      @keyframes ping {{ 0% {{ opacity: 0.9; transform: scale(0.8); }} 100% {{ opacity: 0; transform: scale(2.0); }} }}
      @media (prefers-reduced-motion: reduce) {{
        .ping {{ animation: none !important; opacity: 0.7 !important; }}
      }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="34" fill="{p['panel']}"/>
  <line x1="0" y1="34" x2="{w}" y2="34" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="0" width="6" height="34" fill="{p['accent']}"/>
  <text x="20" y="21" font-family="{MONO_SVG}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.12em">GLOBAL DELIVERY THEATER // 14+ YRS TCS BaNCS SECURITIES PROCESSING</text>
  <text x="958" y="21" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.08em">SIT BE 2012 · CGPA 9.03</text>

  <line x1="28" y1="108" x2="1172" y2="108" stroke="{p['rule']}" stroke-width="1"/>
  {''.join(arcs)}
  {''.join(markers)}
  {cross(12, 108, p['rule_hi'])}
  {cross(w - 12, 108, p['rule_hi'])}
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 4. DISPATCH / SIGNATURE FOOTER SVG (1200 x 148)
# ─────────────────────────────────────────────────────────────────────────────
def build_dispatch(mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 148
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="End of Dossier — Manvendra Pratap Singh">
  <rect width="{w}" height="{h}" fill="{p['panel']}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="6" fill="{p['accent']}"/>
  <text x="28" y="42" font-family="{MONO_SVG}" font-size="10.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.12em">[ ENGAGEMENT TIERS // IST HOURS · INDIA &amp; GLOBAL ]</text>
  <text x="28" y="70" font-family="{MONO_SVG}" font-size="12.5" font-weight="700" fill="{p['fg']}" letter-spacing="0.05em" font-variant-numeric="tabular-nums">AUDIT 3–5D: $800–$1,500   ·   SPRINT 1–2W: $1,500–$3,000   ·   MVP 4–6W: $6,000–$12,000   ·   HOURLY: $60–$90</text>
  <text x="28" y="96" font-family="{MONO_SVG}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.06em">OPEN TO SENIOR FULL-TIME ROLES (BA / DEV LEAD — SECURITIES, FINTECH, JAVA) &amp; FREELANCE FROM JULY 2027 (90D NOTICE · FLEXIBLE)</text>
  <line x1="28" y1="112" x2="1172" y2="112" stroke="{p['rule']}" stroke-width="1"/>
  <text x="28" y="133" font-family="{MONO_SVG}" font-size="10" fill="{p['muted']}" letter-spacing="0.1em">// END OF DOSSIER  ·  GITHUB.COM/MANVENPRATAP  ·  LINKEDIN.COM/IN/MANVENPRATAPSINGH</text>
  {barcode_svg("end-of-dossier-mps-2027", 980, 118, 20, p['fg'], 190)}
</svg>
'''


# ─────────────────────────────────────────────────────────────────────────────
# 5. COMPOSITED 2X RETINA TACTICAL EXHIBIT PLATES (Pillow)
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


def apply_crt_scanlines(img: Image.Image, alpha: int = 12) -> Image.Image:
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    w, h = img.size
    for y in range(0, h, 4):
        d.line([(0, y), (w, y)], fill=(0, 0, 0, alpha), width=1)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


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


def draw_crosshair(draw: ImageDraw.ImageDraw, x: int, y: int, color: tuple, s: int = 7) -> None:
    draw.line([(x - s, y), (x + s, y)], fill=color, width=1)
    draw.line([(x, y - s), (x, y + s)], fill=color, width=1)


def draw_barcode(draw: ImageDraw.ImageDraw, seed: str, x: int, y: int, h: int, color: tuple, max_w: int = 120) -> None:
    bits = "".join(f"{b:08b}" for b in hashlib.sha256(seed.encode()).digest())
    cx = x
    for i, ch in enumerate(bits):
        if cx >= x + max_w:
            break
        bw = 2 if i % 3 == 0 else 1
        if ch == "1":
            draw.rectangle([cx, y, cx + bw - 1, y + h], fill=color)
        cx += bw + (3 if i % 5 == 0 else 2)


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
) -> None:
    """Create a razor-sharp 90-degree Tactical Telemetry Exhibit Plate."""
    W, H = size
    BG = (10, 10, 10)
    PANEL = (17, 17, 17)
    FG = (234, 234, 234)
    MUTED = (140, 140, 140)
    RULE = (42, 42, 42)
    RULE_HI = (72, 72, 72)
    RED = (255, 42, 42)
    BADGE_RED = (200, 20, 20)  # White text = 5.63:1 WCAG AA
    GREEN = (74, 246, 38)

    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)

    f_mono_xs = load_font(FONT_MENLO, 13)
    f_mono_sm = load_font(FONT_MENLO, 15)
    f_mono_md = load_font(FONT_MENLO, 17)
    f_title = load_font(FONT_SANS_BOLD, 34 if W >= 1400 else 28, index=1)  # Bold/Black HelveticaNeue

    top_h = 54
    bot_h = 104
    pad = 16

    # Top chassis header
    draw.rectangle([0, 0, W, top_h], fill=PANEL)
    draw.line([(0, top_h), (W, top_h)], fill=RULE_HI, width=1)
    # Hazard accent block (generous padding so [ SPEC-08 ] never hugs right edge)
    badge_w = 164
    draw.rectangle([0, 0, badge_w, top_h], fill=BADGE_RED)
    bw_txt = draw.textlength(f"[ {spec_id} ]", font=f_mono_md)
    draw.text(((badge_w - bw_txt) // 2, 17), f"[ {spec_id} ]", font=f_mono_md, fill=(255, 255, 255))

    status_col = RED if is_private else GREEN
    draw.rectangle([badge_w + 18, 22, badge_w + 27, 31], fill=status_col)
    draw.text((badge_w + 36, 18), status_label, font=f_mono_sm, fill=FG)

    # Right-side metrics
    tw = draw.textlength(metrics, font=f_mono_sm)
    draw.text((W - tw - 18, 18), metrics, font=f_mono_sm, fill=MUTED)

    # Viewport area (reserve dedicated 8px hazard stripe below viewport for private builds)
    hazard_h = 8 if is_private else 0
    vx0, vy0, vx1, vy1 = pad, top_h + pad, W - pad, H - bot_h - hazard_h - pad
    vw, vh = vx1 - vx0, vy1 - vy0
    draw.rectangle([vx0 - 1, vy0 - 1, vx1 + 1, vy1 + 1], outline=RULE_HI, width=1)

    if len(image_specs) == 1:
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
        framed = apply_crt_scanlines(framed, alpha=6)
        canvas.paste(framed, (vx0, vy0))
    else:
        # Split dual-pane exhibit (hero composite)
        left_w = int(vw * 0.58)
        gap = 8
        right_w = vw - left_w - gap
        for idx, (px, pw) in enumerate(((vx0, left_w), (vx0 + left_w + gap, right_w))):
            sp = image_specs[idx]
            src = Image.open(sp["path"]).convert("RGB")
            if "crop" in sp:
                l, t, r, b = sp["crop"]
                sw, sh = src.size
                src = src.crop((int(sw * l), int(sh * t), int(sw * r), int(sh * b)))
            framed = cover_crop(src, pw, vh, sp.get("fx", 0.5), sp.get("fy", 0.5))
            framed = apply_crt_scanlines(framed, alpha=6)
            canvas.paste(framed, (px, vy0))
            draw.rectangle([px - 1, vy0 - 1, px + pw + 1, vy1 + 1], outline=RULE_HI, width=1)
            if sp.get("tag"):
                # Place view tag in bottom-left safe zone so top app navigation bar is unobstructed
                tag = f" {sp['tag']} "
                tag_w = int(draw.textlength(tag, font=f_mono_xs)) + 12
                ty1 = vy1 - 12
                ty0 = ty1 - 24
                draw.rectangle([px + 10, ty0, px + 10 + tag_w, ty1], fill=(10, 10, 10), outline=RED if idx == 0 else RULE_HI)
                draw.text((px + 16, ty0 + 4), tag, font=f_mono_xs, fill=FG)

    # Dedicated diagonal hazard stripe BELOW viewport on private builds (zero content overlap!)
    if is_private:
        draw_hazard_stripe(draw, 0, H - bot_h - hazard_h, W, H - bot_h, RED, step=22)

    # Bottom caption strip
    draw.rectangle([0, H - bot_h, W, H], fill=PANEL)
    draw.line([(0, H - bot_h), (W, H - bot_h)], fill=RULE_HI, width=1)
    draw.rectangle([0, H - bot_h, 6, H], fill=RED)

    draw.text((22, H - bot_h + 14), title.upper(), font=f_title, fill=FG)
    draw.text((22, H - bot_h + 56), f"/// {caption}", font=f_mono_sm, fill=MUTED)
    draw.text((22, H - bot_h + 78), f"STACK: {stack}", font=f_mono_xs, fill=RED)

    draw_barcode(draw, spec_id + title, W - 180, H - bot_h + 52, 34, FG, max_w=160)

    # Corner mechanical crosshairs + outer 1px border
    draw.rectangle([0, 0, W - 1, H - 1], outline=RULE_HI, width=1)
    draw_crosshair(draw, 16, top_h, RED, 6)
    draw_crosshair(draw, W - 16, top_h, RED, 6)
    draw_crosshair(draw, 16, H - bot_h, FG, 6)
    draw_crosshair(draw, W - 16, H - bot_h, FG, 6)

    canvas.save(out_path, optimize=True)
    print(f"Wrote {out_path} ({out_path.stat().st_size // 1024} KB)")


def main() -> None:
    # 1. Dual-theme SVGs
    for mode in ("dark", "light"):
        (ASSETS / f"hero-{mode}.svg").write_text(build_hero(mode), encoding="utf-8")
        (ASSETS / f"protocol-{mode}.svg").write_text(build_protocol(mode), encoding="utf-8")
        (ASSETS / f"ops-map-{mode}.svg").write_text(build_ops_map(mode), encoding="utf-8")
        (ASSETS / f"dispatch-{mode}.svg").write_text(build_dispatch(mode), encoding="utf-8")
        print(f"Wrote hero/protocol/ops-map/dispatch SVGs ({mode})")

    # 2. Custom 2x-sharp composited Exhibit Plates (real verified dark-mode captures)
    M = Path("/Volumes/Study/Projects/LinkedIn/media")

    # HERO CENTERPIECE: CodeLens (dual-pane: 3D Software City + Cyber-Dark Call Hierarchy)
    make_exhibit_plate(
        ASSETS / "exhibit-01-codelens.png",
        spec_id="SPEC-01",
        status_label="PUBLIC // ENTERPRISE JAVA",
        title="CodeLens — Offline AST Intelligence",
        stack="JAVA 17+  ·  COMPILER TREE API  ·  THREE.JS  ·  H2  ·  LUCENE  ·  JAVALIN",
        metrics="312 COMMITS  |  100% OFFLINE  |  608-CLASS CITY",
        caption="3D Software City + force-directed call graphs + blast-radius Sankey + zero cloud IP exposure",
        image_specs=[
            {"path": M / "01_codelens/02_3d_software_city_macro.png", "tag": "VIEW A // 3D SOFTWARE CITY", "fx": 0.48, "fy": 0.50},
            {"path": M / "01_codelens/10_cyber_dark_cockpit_full.png", "tag": "VIEW B // CALL HIERARCHY", "fx": 0.50, "fy": 0.48},
        ],
        size=(1600, 760),
    )

    # Row 1: Vaultra + CricOS
    make_exhibit_plate(
        ASSETS / "exhibit-02-vaultra.png",
        spec_id="SPEC-02",
        status_label="PUBLIC // FINTECH",
        title="Vaultra — Trading & Tax Desk",
        stack="TYPESCRIPT · PYTHON · FASTAPI · NEXT.JS · WS",
        metrics="921 COMMITS  |  ZERODHA + UPSTOX",
        caption="Multi-broker margin matrix, 12-algo dial, Markov regime graph & 112A tax hub",
        image_specs=[
            {"path": Path("/Volumes/Study/Projects/MultiTrader/tests/screenshots/yield_hub_spectrum_dusk.png"), "fit": "contain", "bg": (16, 19, 35)},
        ],
        size=(1100, 740),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-03-cricos.png",
        spec_id="SPEC-03",
        status_label="PUBLIC // REAL-TIME",
        title="CricOS — Cricket Operating System",
        stack="TYPESCRIPT · FASTIFY · POSTGRES · SSE",
        metrics="183 COMMITS  |  42 MCC LAWS FSM",
        caption="3D Hawkeye wagon wheel, live SSE scoring & double-entry ledger",
        image_specs=[
            # Clean high-contrast 3D stadium trajectory view (crop left sidebar + bottom toast)
            {"path": Path("/Volumes/Study/Projects/CricOS/tests/screenshots/3d_stadium_night.png"), "crop": (0.19, 0.08, 0.99, 0.80), "fit": "contain", "bg": (6, 10, 18)},
        ],
        size=(1100, 740),
    )

    # Row 2: ProjectPulse + LogLens
    make_exhibit_plate(
        ASSETS / "exhibit-04-projectpulse.png",
        spec_id="SPEC-04",
        status_label="PUBLIC // LOCAL-FIRST",
        title="ProjectPulse — PM Workstation",
        stack="VANILLA JS / REACT 19 · SHEETJS · INDEXEDDB",
        metrics="606+226 COMMITS  |  1★  |  OFFLINE",
        caption="Executive steering cockpit, PHI/SPI/CPI gauges, Gantt & Excel sync",
        image_specs=[
            {"path": M / "09_projectpulse/01_overview_dashboard.png", "fit": "contain", "bg": (5, 5, 5)},
        ],
        size=(1100, 740),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-05-loglens.png",
        spec_id="SPEC-05",
        status_label="PUBLIC // TELEMETRY",
        title="LogLens — Browser Log Analyzer",
        stack="HTML5 · WEB WORKERS · STREAMS API",
        metrics="296 COMMITS  |  ZERO UPLOAD",
        caption="Split trace waterfall + execution call tree with SLA breach detection",
        image_specs=[
            {"path": M / "08_loglens/04_split_view.png", "fit": "contain", "bg": (3, 6, 9)},
        ],
        size=(1100, 740),
    )

    # Row 3: Synodix + TallyPitch
    make_exhibit_plate(
        ASSETS / "exhibit-06-synodix.png",
        spec_id="SPEC-06",
        status_label="PUBLIC // SCIENTIFIC",
        title="Synodix — Astrometric Observatory",
        stack="PYTHON · FASTAPI · REACT 19 · JPL DE421",
        metrics="154 COMMITS  |  9 TRADITIONS",
        caption="Dual-engine SwissEph + JPL DE421 Kundali & 9-civilization deck",
        image_specs=[
            {"path": M / "05_synodix/02_traditions_matrix_9_systems.png", "fit": "contain", "bg": (18, 16, 14)},
        ],
        size=(1100, 740),
    )

    make_exhibit_plate(
        ASSETS / "exhibit-07-tallypitch.png",
        spec_id="SPEC-07",
        status_label="PUBLIC // PWA",
        title="TallyPitch — Match Scoring PWA",
        stack="HTML · TYPESCRIPT · DLS · OBS OVERLAYS",
        metrics="89 COMMITS  |  0MS ROLLBACK",
        caption="Ad-free live scoring console, DLS, win predictor & OBS stream strips",
        image_specs=[
            {"path": M / "03_tallypitch/01_ball_by_ball_scoring_console.png", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
        ],
        size=(1100, 740),
    )

    # FULL-WIDTH SEALED EXHIBIT: The Tata Story (PRIVATE repo)
    make_exhibit_plate(
        ASSETS / "exhibit-08-tata-story.png",
        spec_id="SPEC-08",
        status_label="PRIVATE BUILD // VISUAL PROOF ONLY",
        title="The Tata Story — 159-Year Cash Flow Atlas (1868–2026)",
        stack="THREE.JS  ·  WEBGL  ·  GLSL SHADERS  ·  CAPITAL-FLOW TOPOLOGY  ·  ARCHIFY",
        metrics="PRIVATE REPO  |  32 ENTITIES  |  18 MODULES",
        caption="Interactive 1868–2026 historical atlas & sovereign research terminal modeling 66% trusts ownership & TCS cash pump",
        image_specs=[
            # Dual-crop or clean full-width Odyssey hero stopping cleanly beneath the 5-card KPI row
            {"path": Path("/Volumes/Study/Projects/TheTataStory/.impeccable/review/redesign_odyssey_hero_dark.png"), "crop": (0.0, 0.0, 1.0, 0.89), "fit": "contain", "bg": (3, 7, 15)},
        ],
        size=(1600, 960),
        is_private=True,
    )


if __name__ == "__main__":
    main()
