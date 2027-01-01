#!/usr/bin/env python3
"""Generate live Tactical Telemetry SVGs (dark CRT + light Swiss print) from GitHub GraphQL API.

Zero external dependencies (Python stdlib only). Intended to run both locally
and inside .github/workflows/telemetry.yml on a daily cron schedule.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GH_USER", "manvenpratap")
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": {
        "bg": "#0A0A0A",
        "panel": "#111111",
        "panel2": "#141414",
        "fg": "#EAEAEA",
        "muted": "#9A9A9A",
        "dim": "#8C8C8C",        # WCAG AA 5.62:1 on #111111
        "rule": "#2A2A2A",
        "rule_hi": "#484848",
        "accent": "#FF2A2A",
        "accent_text": "#FF5252", # Small accent text >= 5.5:1 on #111111
        "green": "#4AF626",
        "cell_0": "#171717",
        "cell_1": "#333333",
        "cell_2": "#6B6B6B",
        "cell_3": "#C4C4C4",
        "cell_4": "#FF2A2A",
        "lang_colors": ["#EAEAEA", "#FF2A2A", "#9E9E9E", "#6E6E6E", "#4A4A4A", "#2C2C2C"],
    },
    "light": {
        "bg": "#F4F4F0",
        "panel": "#EAE8E3",
        "panel2": "#EFECE6",
        "fg": "#0B0B0B",
        "muted": "#4B4B46",
        "dim": "#5A5A54",
        "rule": "#C8C8C0",
        "rule_hi": "#96968D",
        "accent": "#C81414",     # WCAG AA 5.05:1 on #EAE8E3, 5.6:1 on #F4F4F0
        "accent_text": "#B81010",
        "green": "#127A1E",
        "cell_0": "#DFDDD6",
        "cell_1": "#B9B7B0",
        "cell_2": "#787670",
        "cell_3": "#1A1A1A",
        "cell_4": "#C81414",
        "lang_colors": ["#111111", "#C81414", "#555550", "#7D7D76", "#A4A49D", "#C8C8C0"],
    },
}


def fetch_data() -> dict:
    cache_path = os.environ.get("TELEMETRY_JSON")
    if cache_path and Path(cache_path).exists():
        return json.loads(Path(cache_path).read_text())["data"]["user"]

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("Missing GH_TOKEN/GITHUB_TOKEN (or TELEMETRY_JSON for offline render)")

    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "manvenpratap-telemetry/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode())
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def compute_metrics(user: dict) -> dict:
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    days = [d for w in weeks for d in w["contributionDays"]]

    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    peak_day = max(days, key=lambda d: d["contributionCount"]) if days else {"date": "-", "contributionCount": 0}

    # Longest streak & current streak over the last year
    longest = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    trailing = 0
    for d in reversed(days):
        if d["contributionCount"] > 0:
            trailing += 1
        elif trailing > 0:
            break

    repos = user["repositories"]["nodes"]
    total_stars = sum(r["stargazerCount"] for r in repos)
    lang_bytes: dict[str, int] = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:5]
    top_langs_pct = [(n, round(sz * 100.0 / total_bytes, 1)) for n, sz in top_langs]
    other_bytes = total_bytes - sum(sz for _, sz in top_langs)
    other_pct = round(other_bytes * 100.0 / total_bytes, 1)
    if other_pct >= 0.5:
        top_langs_pct.append(("Other", other_pct))

    return {
        "total_contribs": cal["totalContributions"],
        "public_commits": cc["totalCommitContributions"],
        "repos": len(repos),
        "stars": total_stars,
        "active_days": active_days,
        "peak_count": peak_day["contributionCount"],
        "peak_date": peak_day["date"],
        "longest_streak": longest,
        "trailing_streak": trailing,
        "weeks": weeks,
        "langs": top_langs_pct,
        "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


def cell_color(count: int, p: dict) -> str:
    if count <= 0:
        return p["cell_0"]
    if count <= 3:
        return p["cell_1"]
    if count <= 10:
        return p["cell_2"]
    if count <= 24:
        return p["cell_3"]
    return p["cell_4"]


def cross(x: float, y: float, color: str, s: float = 5) -> str:
    return (
        f'<path d="M{x-s},{y} H{x+s} M{x},{y-s} V{y+s}" '
        f'stroke="{color}" stroke-width="1" opacity="0.9"/>'
    )


def render_svg(m: dict, mode: str) -> str:
    p = THEMES[mode]
    w, h = 1200, 392
    mono = "'JetBrains Mono','SF Mono','Menlo','DejaVu Sans Mono',monospace"
    sans = "'Inter','Helvetica Neue',Arial,sans-serif"

    # Heatmap geometry (52 cols x 7 rows inside x=32..1068, y=170..308)
    cw, ch, gap = 16, 14, 3
    hx0, hy0 = 32, 178
    cells = []
    for wi, week in enumerate(m["weeks"]):
        x = hx0 + wi * (cw + gap)
        for di, day in enumerate(week["contributionDays"][:7]):
            y = hy0 + di * (ch + gap)
            c = cell_color(day["contributionCount"], p)
            cnt = day["contributionCount"]
            unit = "contribution" if cnt == 1 else "contributions"
            title = html.escape(f"{day['date']}: {cnt} {unit}")
            cells.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="{c}"><title>{title}</title></rect>')

    # Month labels aligned above weeks
    months = []
    prev_m = None
    for wi, week in enumerate(m["weeks"]):
        if not week["contributionDays"]:
            continue
        dt_str = week["contributionDays"][0]["date"]
        mon = dt_str[5:7]
        if mon != prev_m:
            prev_m = mon
            label = dt.datetime.strptime(mon, "%m").strftime("%b").upper()
            x = hx0 + wi * (cw + gap)
            months.append(f'<text x="{x}" y="{hy0 - 6}" font-family="{mono}" font-size="9.5" fill="{p["muted"]}" letter-spacing="0.06em">{label}</text>')

    # Right-side spark histogram (last 12 weeks weekly totals)
    weekly = [sum(d["contributionCount"] for d in wk["contributionDays"]) for wk in m["weeks"][-12:]]
    wmax = max(weekly) if weekly else 1
    bars = []
    bx0, by_base, bmax_h = 1044, 286, 86
    for i, val in enumerate(weekly):
        bh = max(3, int(round((val / max(1, wmax)) * bmax_h)))
        bx = bx0 + i * 10
        color = p["accent"] if val == wmax else p["fg"]
        bars.append(f'<rect x="{bx}" y="{by_base - bh}" width="6" height="{bh}" fill="{color}"><title>Week {i-11 if i < 11 else "now"}: {val} contributions</title></rect>')

    # Language bar (proportional stacked strip summing honestly to 100%)
    lb_x, lb_y, lb_w, lb_h = 32, 326, 720, 12
    lang_rects = []
    lang_legend = []
    cx = lb_x
    lx = lb_x
    total_pct = sum(pct for _, pct in m["langs"]) or 1.0
    col_step = lb_w / max(1, len(m["langs"]))
    for i, (name, pct) in enumerate(m["langs"]):
        seg_w = max(2, round(lb_w * (pct / total_pct)))
        if i == len(m["langs"]) - 1:
            seg_w = max(2, (lb_x + lb_w) - cx)
        col = p["lang_colors"][i % len(p["lang_colors"])]
        lang_rects.append(f'<rect x="{cx}" y="{lb_y}" width="{seg_w}" height="{lb_h}" fill="{col}"/>')
        cx += seg_w
        lang_legend.append(
            f'<rect x="{lx:.0f}" y="{lb_y + 20}" width="8" height="8" fill="{col}"/>'
            f'<text class="tnum" x="{lx + 12:.0f}" y="{lb_y + 28}" font-family="{mono}" font-size="9.5" fill="{p["fg"]}" letter-spacing="0.03em">{html.escape(name.upper())} {pct:.1f}%</text>'
        )
        lx += col_step

    # KPI boxes (4 across)
    apps_count = max(0, m["repos"] - 1)
    kpis = [
        ("CONTRIBUTIONS // 365D", f"{m['total_contribs']:,}", f"PEAK {m['peak_count']} ON {m['peak_date']}", True),
        ("PUBLIC REPOSITORIES", f"{m['repos']:02d}", f"{m['stars']:02d} STARS · {apps_count} APPS + PROFILE", False),
        ("ACTIVE BUILD DAYS", f"{m['active_days']}", f"OUT OF 365 ({round(m['active_days']*100/365)}%)", False),
        ("LONGEST STREAK", f"{m['longest_streak']}D", f"CURRENT PULSE: {m['trailing_streak']}D", False),
    ]
    kpi_svg = []
    kw = 284
    for i, (label, big, sub, hi) in enumerate(kpis):
        x = 32 + i * kw
        border_right = f'<line x1="{x + kw}" y1="44" x2="{x + kw}" y2="142" stroke="{p["rule"]}" stroke-width="1"/>' if i < 3 else ""
        val_col = p["accent"] if hi else p["fg"]
        kpi_svg.append(
            f'{border_right}'
            f'<text x="{x + 16}" y="66" font-family="{mono}" font-size="10" fill="{p["muted"]}" letter-spacing="0.09em">[ {label} ]</text>'
            f'<text class="tnum" x="{x + 16}" y="114" font-family="{sans}" font-weight="900" font-size="44" fill="{val_col}" letter-spacing="-0.035em">{big}</text>'
            f'<text class="tnum" x="{x + 16}" y="132" font-family="{mono}" font-size="9.5" fill="{p["muted"]}" letter-spacing="0.05em">{sub}</text>'
        )

    # Scanline overlay pattern for CRT dark mode only (placed behind foreground text)
    scan_def = ""
    scan_rect = ""
    if mode == "dark":
        scan_def = (
            '<pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse">'
            '<rect y="0" width="4" height="1" fill="#000000" fill-opacity="0.20"/>'
            '</pattern>'
        )
        scan_rect = f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#crt)" pointer-events="none"/>'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Live Telemetry for {USERNAME}">
  <defs>
    {scan_def}
    <style>
      .tnum {{ font-variant-numeric: tabular-nums; }}
      .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
      @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .pulse {{ animation: none !important; opacity: 1 !important; }}
      }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" fill="{p['bg']}"/>
  {scan_rect}
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{p['rule_hi']}" stroke-width="1"/>

  <!-- Top Telemetry Header -->
  <rect x="0" y="0" width="{w}" height="44" fill="{p['panel']}"/>
  <line x1="0" y1="44" x2="{w}" y2="44" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="0" width="6" height="44" fill="{p['accent']}"/>
  <text x="20" y="26" font-family="{mono}" font-size="11" font-weight="700" fill="{p['fg']}" letter-spacing="0.14em">SYS.TELEMETRY // {USERNAME.upper()}</text>
  <text x="360" y="26" font-family="{mono}" font-size="10.5" fill="{p['muted']}" letter-spacing="0.09em">SOURCE: GITHUB GRAPHQL API [LIVE]</text>
  <rect class="pulse" x="980" y="18" width="8" height="8" fill="{p['green']}"/>
  <text x="996" y="26" font-family="{mono}" font-size="10.5" fill="{p['fg']}" letter-spacing="0.09em">AUTO-SYNC: DAILY UTC</text>

  <!-- KPI Strip -->
  {''.join(kpi_svg)}
  <line x1="0" y1="142" x2="{w}" y2="142" stroke="{p['rule']}" stroke-width="1"/>

  <!-- Section Tag: Contribution Matrix -->
  <text x="32" y="158" font-family="{mono}" font-size="10" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.1em">/// 52-WEEK PHOSPHOR CONTRIBUTION MATRIX</text>
  <text x="1032" y="158" font-family="{mono}" font-size="10" fill="{p['muted']}" letter-spacing="0.08em">12WK VELOCITY</text>
  {''.join(months)}
  {''.join(cells)}

  <!-- Right-side 12-week bar chart -->
  <rect x="1032" y="170" width="138" height="132" fill="{p['panel2']}" stroke="{p['rule']}" stroke-width="1"/>
  <line x1="1040" y1="286" x2="1164" y2="286" stroke="{p['rule_hi']}" stroke-width="1"/>
  {''.join(bars)}
  <text class="tnum" x="1042" y="187" font-family="{mono}" font-size="9.5" fill="{p['muted']}" letter-spacing="0.05em">MAX/WK: {wmax}</text>
  <text class="tnum" x="1042" y="297" font-family="{mono}" font-size="8.5" fill="{p['dim']}" letter-spacing="0.04em">-12W</text>
  <text class="tnum" x="1141" y="297" font-family="{mono}" font-size="8.5" fill="{p['dim']}" letter-spacing="0.04em">NOW</text>

  <!-- Bottom rule & language breakdown -->
  <line x1="0" y1="312" x2="{w}" y2="312" stroke="{p['rule']}" stroke-width="1"/>
  {''.join(lang_rects)}
  {''.join(lang_legend)}

  <!-- Timestamp & Legend -->
  <text x="790" y="336" font-family="{mono}" font-size="9.5" fill="{p['muted']}" letter-spacing="0.07em">LESS</text>
  <rect x="824" y="327" width="10" height="10" fill="{p['cell_0']}"/>
  <rect x="838" y="327" width="10" height="10" fill="{p['cell_1']}"/>
  <rect x="852" y="327" width="10" height="10" fill="{p['cell_2']}"/>
  <rect x="866" y="327" width="10" height="10" fill="{p['cell_3']}"/>
  <rect x="880" y="327" width="10" height="10" fill="{p['cell_4']}"/>
  <text x="896" y="336" font-family="{mono}" font-size="9.5" fill="{p['muted']}" letter-spacing="0.07em">PEAK</text>
  <text class="tnum" x="790" y="354" font-family="{mono}" font-size="10" fill="{p['muted']}" letter-spacing="0.06em">SYNCED: {m['updated_utc']}</text>

  <!-- Footer micro-rail -->
  <line x1="0" y1="366" x2="{w}" y2="366" stroke="{p['rule']}" stroke-width="1"/>
  <rect x="0" y="366" width="{w}" height="26" fill="{p['panel']}"/>
  <text x="32" y="383" font-family="{mono}" font-size="9.5" fill="{p['muted']}" letter-spacing="0.1em">UNIT / TLM-02  ·  NO THIRD-PARTY BADGE PROXIES  ·  ZERO-FLAKE SELF-HOSTED SVG</text>
  <text class="tnum" x="1032" y="383" font-family="{mono}" font-size="9.5" font-weight="700" fill="{p['accent_text']}" letter-spacing="0.1em">REV 2027.01</text>

  <!-- Mechanical Crosshairs -->
  {cross(12, 56, p['rule_hi'])}
  {cross(w - 12, 56, p['rule_hi'])}
  {cross(12, 142, p['accent'])}
  {cross(w - 12, 142, p['accent'])}
  {cross(12, 312, p['rule_hi'])}
  {cross(w - 12, 312, p['rule_hi'])}
</svg>
'''


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    user = fetch_data()
    metrics = compute_metrics(user)
    for mode in ("dark", "light"):
        out = ASSETS / f"telemetry-{mode}.svg"
        out.write_text(render_svg(metrics, mode), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
