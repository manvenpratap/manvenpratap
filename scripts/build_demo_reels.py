#!/usr/bin/env python3
"""Render choreographed, non-duplicative screen-shifting demo GIFs for all 8 projects.

Uses deterministic Chromium frame-seeking (window.__seek) with HyperFrames-inspired
motion curves (expo.out arrivals, power3.in exits, subtle mid-flight motion blur),
real live captured 3D Cosmos frames for The Tata Story, and a 3D mobile carousel for
CricOS — encoded with ffmpeg 256-color palettes under GitHub Camo's 5 MB cap.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_assets as ba

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
M = Path("/Volumes/Study/Projects/LinkedIn/media")
MT = Path("/Volumes/Study/Projects/MultiTrader/tests/screenshots")
CR = Path("/Volumes/Study/Projects/CricOS/tests/screenshots")
TS = Path("/Volumes/Study/Projects/TheTataStory/.impeccable/review")
TATA_FRAMES = Path("/Users/manvenpratapsingh/.gemini/antigravity/brain/784463b4-76b9-4e12-9bde-87b726daef41/scratch/tata_live/frames")

STAGE_W, STAGE_H = 960, 540
TOP_H, BOT_H = 38, 42
VIEW_H = STAGE_H - TOP_H - BOT_H  # 460px


def prep_img(sp: dict, dest: Path, tw: int = STAGE_W, th: int = VIEW_H) -> str:
    src = Image.open(sp["path"]).convert("RGB")
    if sp.get("transform") == "vaultra_anon":
        src = ba.anonymize_vaultra_margin_matrix(src)
    if "crop" in sp:
        l, t, r, b = sp["crop"]
        sw, sh = src.size
        src = src.crop((int(sw * l), int(sh * t), int(sw * r), int(sh * b)))
    if sp.get("fit") == "contain":
        out = ba.contain_fit(src, tw, th, bg=sp.get("bg", (10, 12, 18)))
    else:
        out = ba.cover_crop(src, tw, th, sp.get("fx", 0.5), sp.get("fy", 0.5))
    out.save(dest, optimize=True)
    return dest.resolve().as_uri()


def encode_concat_gif(
    frame_dir: Path,
    durations_ms: list[int],
    out_gif: Path,
    max_colors: int = 256,
    scale_w: int | None = None,
    stats_mode: str = "full",
) -> None:
    frames = sorted(frame_dir.glob("f_*.png"))
    assert len(frames) == len(durations_ms), f"{len(frames)} vs {len(durations_ms)}"
    lst = frame_dir / "list.txt"
    lines = [f"file '{f.resolve()}'\nduration {ms / 1000.0:.4f}" for f, ms in zip(frames, durations_ms)]
    lines.append(f"file '{frames[-1].resolve()}'")
    lst.write_text("\n".join(lines) + "\n")
    pal = frame_dir / "pal.png"
    scale_prefix = f"scale={scale_w}:-1:flags=lanczos," if scale_w else ""
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-vf", f"{scale_prefix}palettegen=max_colors={max_colors}:stats_mode={stats_mode}", str(pal)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    lavfi = f"[0:v]{scale_prefix}paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" if scale_w else "paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(pal),
         "-lavfi", lavfi, "-loop", "0", str(out_gif)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    mb = out_gif.stat().st_size / (1024 * 1024)
    print(f"Wrote {out_gif.name:30s} {len(frames):3d}f  {mb:.2f} MB")
    assert mb < 4.5, f"{out_gif.name} too large: {mb:.2f} MB"


STAGE_HTML = r"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 960px; height: 540px; overflow: hidden; background: #0A0A0A; font-family: 'Inter','Helvetica Neue',Arial,sans-serif; }
  .shell { position: relative; width: 960px; height: 540px; border: 1px solid #3A3A3A; background: #0A0A0A; overflow: hidden; }
  .topbar { position: absolute; top: 0; left: 0; right: 0; height: 38px; background: #111111; border-bottom: 1px solid #3A3A3A; display: flex; align-items: center; padding-right: 14px; z-index: 20; }
  .badge { height: 38px; padding: 0 14px; background: #C81414; color: #FFFFFF; font-family: 'JetBrains Mono','Menlo',monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.08em; display: flex; align-items: center; }
  .status-dot { width: 6px; height: 6px; background: #4AF626; margin: 0 8px 0 14px; }
  .status-dot.priv { background: #FF2A2A; }
  .title-top { color: #EAEAEA; font-size: 13px; font-weight: 700; letter-spacing: 0.03em; }
  .metrics { margin-left: auto; color: #9A9A9A; font-family: 'JetBrains Mono','Menlo',monospace; font-size: 10px; letter-spacing: 0.06em; }
  .stage { position: absolute; top: 38px; left: 0; right: 0; height: 460px; overflow: hidden; background: #07090D; }
  .slide { position: absolute; inset: 0; width: 960px; height: 460px; will-change: transform, opacity, filter; overflow: hidden; }
  .slide img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .botbar { position: absolute; bottom: 0; left: 0; right: 0; height: 42px; background: #111111; border-top: 1px solid #3A3A3A; display: flex; align-items: center; padding: 0 14px; z-index: 20; }
  .prog { position: absolute; top: -1px; left: 0; height: 2px; background: #FF2A2A; width: 0%; }
  .chap { color: #EAEAEA; font-family: 'JetBrains Mono','Menlo',monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.07em; }
  .chap-num { color: #FF5252; margin-right: 8px; }
  .stack { margin-left: 14px; color: #8C8C8C; font-family: 'JetBrains Mono','Menlo',monospace; font-size: 10px; letter-spacing: 0.05em; }
  .pips { margin-left: auto; display: flex; gap: 5px; align-items: center; }
  .pip { width: 11px; height: 4px; background: #333333; }
  .pip.active { background: #FF2A2A; width: 20px; }
  /* Mobile carousel */
  .carousel-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, #111c26 0%, #070a0f 75%); }
  .phone { position: absolute; top: 18px; width: 206px; height: 424px; left: 377px; background: #10141c; border: 1px solid #444; box-shadow: 0 24px 60px rgba(0,0,0,0.65); padding: 5px; overflow: hidden; will-change: transform, opacity, filter; }
  .phone.active { border-color: #FF2A2A; border-width: 2px; }
  .phone img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .hazard { position: absolute; bottom: 42px; left: 0; right: 0; height: 4px; background: repeating-linear-gradient(-45deg, #FF2A2A, #FF2A2A 8px, #111111 8px, #111111 16px); z-index: 25; }
</style>
</head>
<body>
<div class="shell" id="shell">
  <div class="topbar">
    <div class="badge" id="badge">SPEC-01</div>
    <div class="status-dot" id="dot"></div>
    <div class="title-top" id="titleTop">PROJECT</div>
    <div class="metrics" id="metrics"></div>
  </div>
  <div class="stage" id="stage"></div>
  <div class="hazard" id="hazard" style="display:none;"></div>
  <div class="botbar">
    <div class="prog" id="prog"></div>
    <div class="chap"><span class="chap-num" id="chapNum">01 OF 05</span><span id="chapName"></span></div>
    <div class="stack" id="stack"></div>
    <div class="pips" id="pips"></div>
  </div>
</div>
<script>
  const easeOutExpo = x => x === 1 ? 1 : 1 - Math.pow(2, -10 * x);
  const easeInOutCubic = x => x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x + 2, 3) / 2;

  window.__init = cfg => {
    document.getElementById('badge').textContent = cfg.spec_id;
    document.getElementById('titleTop').textContent = cfg.title;
    document.getElementById('metrics').textContent = cfg.metrics;
    document.getElementById('stack').textContent = cfg.stack;
    if (cfg.is_private) {
      document.getElementById('dot').classList.add('priv');
      document.getElementById('hazard').style.display = 'block';
    }
    const stage = document.getElementById('stage');
    stage.innerHTML = '';
    const pips = document.getElementById('pips');
    pips.innerHTML = '';
    cfg.scenes.forEach((s, i) => {
      const pip = document.createElement('div');
      pip.className = 'pip' + (i === 0 ? ' active' : '');
      pip.id = 'pip_' + i;
      pips.appendChild(pip);
    });
    window.__cfg = cfg;
    if (cfg.mode === 'mobile_carousel') {
      const bg = document.createElement('div');
      bg.className = 'carousel-bg';
      stage.appendChild(bg);
      cfg.scenes.forEach((s, i) => {
        const ph = document.createElement('div');
        ph.className = 'phone';
        ph.id = 'sc_' + i;
        ph.innerHTML = `<img src="${s.uri}" alt="">`;
        stage.appendChild(ph);
      });
    } else {
      cfg.scenes.forEach((s, i) => {
        const el = document.createElement('div');
        el.className = 'slide';
        el.id = 'sc_' + i;
        el.innerHTML = `<img id="im_${i}" src="${s.uri}" alt="">`;
        stage.appendChild(el);
      });
    }
    window.__setMeta(0, 0);
  };

  window.__setMeta = (idx, progFrac) => {
    const cfg = window.__cfg;
    const n = cfg.scenes.length;
    document.getElementById('chapNum').textContent =
      `${String(idx+1).padStart(2,'0')} OF ${String(n).padStart(2,'0')}`;
    document.getElementById('chapName').textContent = cfg.scenes[idx].label;
    document.getElementById('prog').style.width = `${Math.max(0, Math.min(100, progFrac*100)).toFixed(2)}%`;
    for (let i = 0; i < n; i++) {
      document.getElementById('pip_' + i).className = 'pip' + (i === idx ? ' active' : '');
    }
  };

  // Standard directional transitions: 'whip_left' | 'deck_up' | 'card_depth' | 'modal_on_last'
  window.__setTransition = (fromIdx, toIdx, p, mode) => {
    const cfg = window.__cfg;
    const n = cfg.scenes.length;
    const e = easeInOutCubic(p);
    const ea = easeOutExpo(p);
    const blurAmt = Math.sin(p * Math.PI) * 7.5;

    for (let i = 0; i < n; i++) {
      const el = document.getElementById('sc_' + i);
      if (mode === 'mobile_carousel') {
        // Shortest circular offset relative to interpolated focus pos
        const pos = fromIdx + (toIdx - fromIdx) * e;
        let off = i - (pos % n);
        if (off > n / 2) off -= n;
        if (off < -n / 2) off += n;
        const abs = Math.abs(off);
        const tx = off * 246;
        const sc = Math.max(0.76, 1.0 - abs * 0.16);
        const op = Math.max(0.0, 1.0 - abs * 0.42);
        const zi = 100 - Math.round(abs * 20);
        const isAct = abs < 0.35;
        el.className = 'phone' + (isAct ? ' active' : '');
        el.style.zIndex = zi;
        el.style.transform = `translate3d(${tx.toFixed(1)}px, ${(abs*10).toFixed(1)}px, 0) scale(${sc.toFixed(3)})`;
        el.style.opacity = op.toFixed(3);
        el.style.filter = abs > 0.5 ? `brightness(${Math.max(0.35, 1 - abs*0.32).toFixed(2)})` : 'none';
        continue;
      }

      if (i !== fromIdx && i !== toIdx) {
        el.style.opacity = '0';
        el.style.zIndex = '0';
        el.style.filter = 'none';
        continue;
      }
      if (fromIdx === toIdx) {
        el.style.opacity = '1';
        el.style.zIndex = '5';
        el.style.transform = 'translate3d(0,0,0) scale(1)';
        el.style.filter = 'none';
        continue;
      }

      if (mode === 'modal_on_last' && toIdx === n - 1) {
        if (i === fromIdx) {
          el.style.zIndex = '2';
          el.style.opacity = '1';
          el.style.transform = `scale(${(1 - 0.03*e).toFixed(3)})`;
          el.style.filter = `brightness(${(1 - 0.52*e).toFixed(2)}) blur(${(3.5*e).toFixed(1)}px)`;
        } else {
          el.style.zIndex = '6';
          el.style.opacity = Math.min(1, ea * 1.25).toFixed(3);
          el.style.transform = `translate3d(0, ${((1 - ea) * 42).toFixed(1)}px, 0) scale(${(0.92 + 0.08*ea).toFixed(3)})`;
          el.style.filter = 'none';
        }
      } else if (mode === 'deck_up') {
        if (i === fromIdx) {
          el.style.zIndex = '2';
          el.style.opacity = (1 - 0.45*e).toFixed(3);
          el.style.transform = `translate3d(0, ${(-38*e).toFixed(1)}px, 0) scale(${(1 - 0.04*e).toFixed(3)})`;
          el.style.filter = `blur(${(blurAmt*0.4).toFixed(1)}px)`;
        } else {
          el.style.zIndex = '6';
          el.style.opacity = '1';
          el.style.transform = `translate3d(0, ${((1 - ea) * 460).toFixed(1)}px, 0)`;
          el.style.filter = `blur(${(blurAmt*0.35).toFixed(1)}px)`;
        }
      } else if (mode === 'card_depth') {
        if (i === fromIdx) {
          el.style.zIndex = '2';
          el.style.opacity = (1 - e).toFixed(3);
          el.style.transform = `translate3d(${(-120*e).toFixed(1)}px, 0, 0) scale(${(1 - 0.08*e).toFixed(3)})`;
          el.style.filter = `blur(${(blurAmt*0.6).toFixed(1)}px)`;
        } else {
          el.style.zIndex = '6';
          el.style.opacity = Math.min(1, ea*1.15).toFixed(3);
          el.style.transform = `translate3d(${((1 - ea) * 260).toFixed(1)}px, 0, 0) scale(${(0.96 + 0.04*ea).toFixed(3)})`;
          el.style.filter = `blur(${(blurAmt*0.3).toFixed(1)}px)`;
        }
      } else {
        // Default: crisp whip_left slide with directional motion blur
        if (i === fromIdx) {
          el.style.zIndex = '3';
          el.style.opacity = '1';
          el.style.transform = `translate3d(${(-960 * e).toFixed(1)}px, 0, 0)`;
          el.style.filter = `blur(${blurAmt.toFixed(1)}px)`;
        } else {
          el.style.zIndex = '5';
          el.style.opacity = '1';
          el.style.transform = `translate3d(${(960 * (1 - e)).toFixed(1)}px, 0, 0)`;
          el.style.filter = `blur(${blurAmt.toFixed(1)}px)`;
        }
      }
    }
    window.__setMeta((p < 0.5 ? fromIdx : toIdx) % n, ((fromIdx + p) % n) / n + (1/n)*(p));
  };

  window.__swapLiveImg = (idx, uri) => {
    const im = document.getElementById('im_' + idx);
    if (im) im.src = uri;
  };
</script>
</body>
</html>
"""


def render_demo_gif(browser, spec: dict, tmp_root: Path) -> None:
    work = tmp_root / spec["spec_id"]
    work.mkdir(parents=True, exist_ok=True)
    img_dir = work / "imgs"
    img_dir.mkdir(exist_ok=True)
    frame_dir = work / "frames"
    frame_dir.mkdir(exist_ok=True)

    is_mob = spec["mode"] == "mobile_carousel"
    scenes = []
    live_uris: dict[int, list[str]] = {}
    for i, sc in enumerate(spec["scenes"]):
        if sc.get("live_frames"):
            uris = []
            for j, fp in enumerate(sc["live_frames"]):
                u = prep_img({"path": fp, "crop": sc.get("crop"), "fit": "cover", "fx": 0.5, "fy": 0.45},
                             img_dir / f"s{i}_l{j:02d}.png", STAGE_W, VIEW_H)
                uris.append(u)
            live_uris[i] = uris
            scenes.append({"label": sc["label"], "uri": uris[0]})
        else:
            tw, th = (196, 414) if is_mob else (STAGE_W, VIEW_H)
            u = prep_img(sc, img_dir / f"s{i}.png", tw, th)
            scenes.append({"label": sc["label"], "uri": u})

    cfg = {
        "spec_id": spec["spec_id"],
        "title": spec["title"],
        "metrics": spec["metrics"],
        "stack": spec["stack"],
        "is_private": spec.get("is_private", False),
        "mode": spec["mode"],
        "scenes": scenes,
    }

    html_path = work / "stage.html"
    html_path.write_text(STAGE_HTML)
    pg = browser.new_page(viewport={"width": STAGE_W, "height": STAGE_H}, device_scale_factor=1)
    pg.goto(html_path.as_uri())
    pg.evaluate("cfg => window.__init(cfg)", cfg)
    pg.wait_for_timeout(120)

    n = len(scenes)
    durations: list[int] = []
    fidx = 0
    fade_steps = spec.get("fade_steps", 4)

    for i in range(n):
        if i in live_uris:
            # Play REAL live animated frames (e.g., orbiting 3D Capital Cosmos!)
            for j, u in enumerate(live_uris[i]):
                pg.evaluate("([idx, uri]) => window.__swapLiveImg(idx, uri)", [i, u])
                pg.evaluate("([i, p, m]) => window.__setTransition(i, i, 0, m)", [i, 0, spec["mode"]])
                frac = (i + (j + 1) / len(live_uris[i])) / n
                pg.evaluate("([idx, f]) => window.__setMeta(idx, f)", [i, frac])
                pg.screenshot(path=str(frame_dir / f"f_{fidx:03d}.png"))
                durations.append(120)
                fidx += 1
        else:
            # Hold sharp crisp scene
            pg.evaluate("([i, m]) => window.__setTransition(i, i, 0, m)", [i, spec["mode"]])
            pg.evaluate("([idx, f]) => window.__setMeta(idx, f)", [i, (i + 1) / n])
            pg.screenshot(path=str(frame_dir / f"f_{fidx:03d}.png"))
            durations.append(spec.get("hold_ms", 1950))
            fidx += 1

        # Choreographed transition into next scene
        nxt = (i + 1) % n
        # For circular carousel shift, pass linear target (n when wrapping) so it never snaps backwards!
        to_pos = n if (is_mob and i == n - 1) else nxt
        for s in range(1, fade_steps + 1):
            p = s / (fade_steps + 1)
            pg.evaluate("([a, b, p, m]) => window.__setTransition(a, b, p, m)", [i, to_pos if is_mob else nxt, p, spec["mode"]])
            pg.evaluate("([idx, f]) => window.__setMeta(idx, f)", [i if p < 0.5 else nxt, (i + 1 + p * 0.0) / n])
            pg.screenshot(path=str(frame_dir / f"f_{fidx:03d}.png"))
            durations.append(48)
            fidx += 1

    pg.close()
    encode_concat_gif(
        frame_dir,
        durations,
        ASSETS / spec["out"],
        max_colors=spec.get("max_colors", 256),
        scale_w=spec.get("scale_w"),
        stats_mode=spec.get("stats_mode", "full"),
    )


def main() -> None:
    CL_E2E = Path("/Volumes/Study/Projects/codelens/e2e-tests/screenshots")
    LL_SCR = Path("/Volumes/Study/Projects/loglens/scratch")
    AS_SS = Path("/Volumes/Study/Projects/Astrology/tests/screenshots")

    tata_seq = sorted(TATA_FRAMES.glob("f_*.png"))[::3]  # 10 smooth live frames
    tata_seq = tata_seq + list(reversed(tata_seq[1:-1]))  # seamless ping-pong

    specs = [
        {
            "spec_id": "SPEC-01",
            "out": "exhibit-01-codelens.gif",
            "title": "CodeLens: Offline AST Intelligence",
            "metrics": "312 COMMITS · 100% OFFLINE",
            "stack": "Java 17+ · Three.js · H2 · Lucene",
            "mode": "whip_left",
            "fade_steps": 2,
            "hold_ms": 1500,
            "max_colors": 192,
            "scenes": [
                {"path": M / "01_codelens/02_3d_software_city_macro.png", "label": "3D SOFTWARE CITY"},
                {"path": M / "01_codelens/10_cyber_dark_cockpit_full.png", "label": "CALL HIERARCHY GRAPH"},
                {"path": CL_E2E / "1440_viz_chord_arch.png", "label": "CHORD DEPENDENCY RING"},
                {"path": CL_E2E / "1440_viz_galaxy3d_arch.png", "label": "3D GALAXY TOPOLOGY"},
                {"path": M / "01_codelens/03_dsm_dependency_matrix.png", "label": "DSM DEPENDENCY MATRIX"},
                {"path": M / "01_codelens/04_blast_radius_sankey_flow.png", "label": "BLAST-RADIUS SANKEY"},
                {"path": M / "01_codelens/05_codestory_execution_storylines.png", "label": "CODESTORY STORYLINES"},
                {"path": M / "01_codelens/06_knowledge_base_catalog.png", "label": "KNOWLEDGE BASE CATALOG"},
                {"path": M / "01_codelens/07_change_risk_behavioral_hotspots.png", "label": "CHANGE-RISK HOTSPOTS"},
                {"path": M / "01_codelens/08_monaco_syntax_source_editor.png", "label": "MONACO AST SOURCE"},
            ],
        },
        {
            "spec_id": "SPEC-02",
            "out": "exhibit-02-vaultra.gif",
            "title": "Vaultra: Trading & Tax Desk",
            "metrics": "921 COMMITS · LINEAR THEME",
            "stack": "TypeScript · FastAPI · Next.js",
            "mode": "modal_on_last",
            "fade_steps": 3,
            "hold_ms": 1650,
            "scenes": [
                {"path": MT / "yield_hub_spectrum_dusk.png", "label": "MARGIN, ALGOS & TAX HUB", "transform": "vaultra_anon", "fit": "contain", "bg": (16, 19, 35)},
                {"path": MT / "p1_spectrum_dusk.png", "label": "WEALTH & OPPORTUNITY HUB", "crop": (0.185, 0.145, 1.0, 0.99), "fit": "contain", "bg": (16, 19, 35)},
                {"path": MT / "mb_ticker_autocomplete.png", "label": "80PT MULTIBAGGER SCREENER", "crop": (0.185, 0.145, 1.0, 0.99), "fit": "contain", "bg": (16, 19, 35)},
                {"path": MT / "rui_verify_rrg_mobile_dusk.png", "label": "SECTOR ROTATION RADAR", "crop": (0.0, 0.125, 1.0, 0.99), "fit": "contain", "bg": (16, 19, 35)},
                {"path": MT / "algo_controls_mobile.png", "label": "ALGO SIZING & RISK POSTURE", "crop": (0.0, 0.0, 1.0, 0.85), "fit": "contain", "bg": (16, 19, 35)},
                {"path": MT / "pair_modal_desktop_dusk.png", "label": "STAT-ARB PAIR BASKET", "fit": "contain", "bg": (21, 24, 45)},
            ],
        },
        {
            "spec_id": "SPEC-03",
            "out": "exhibit-03-cricos.gif",
            "title": "CricOS: Mobile Cricket OS",
            "metrics": "183 COMMITS · DARK STADIUM",
            "stack": "TypeScript · Fastify · Postgres · SSE",
            "mode": "mobile_carousel",
            "fade_steps": 2,
            "hold_ms": 1450,
            "max_colors": 160,
            "scale_w": 864,
            "stats_mode": "diff",
            "scenes": [
                {"path": CR / "mobile_theme_stadium.png", "label": "LIVE MATCH (142/3)"},
                {"path": CR / "mobile_scoring_studio.png", "label": "DARK SCORER PAD"},
                {"path": CR / "mobile_wagon_wheel.png", "label": "8-ZONE WAGON WHEEL"},
                {"path": CR / "mobile_wagon_picker_sheet.png", "label": "SHOT PICKER SHEET", "crop": (0.0, 0.13, 1.0, 1.0), "fit": "contain", "bg": (10, 14, 22)},
                {"path": CR / "mobile_extra_picker_noball.png", "label": "NO-BALL & FREE-HIT", "crop": (0.0, 0.13, 1.0, 1.0), "fit": "contain", "bg": (10, 14, 22)},
                {"path": CR / "08_mobile_native_view.png", "label": "LIVE OVER TIMELINE"},
                {"path": CR / "09_mobile_persona_sheet.png", "label": "8-PERSONA SWITCHER"},
                {"path": CR / "10_mobile_charts_active.png", "label": "SCORECARD & BATTING"},
                {"path": CR / "11_mobile_profile_athletic_card.png", "label": "PLAYER PROFILE (98.4)"},
                {"path": CR / "12_mobile_squad_player_selected.png", "label": "CAPTAIN & SQUAD HUB"},
            ],
        },
        {
            "spec_id": "SPEC-04",
            "out": "exhibit-04-projectpulse.gif",
            "title": "ProjectPulse: PM Workstation",
            "metrics": "606+226 COMMITS · 1★ · OFFLINE",
            "stack": "Vanilla JS · React 19 · SheetJS",
            "mode": "deck_up",
            "fade_steps": 2,
            "hold_ms": 1550,
            "max_colors": 224,
            "scenes": [
                {"path": M / "09_projectpulse/01_overview_dashboard.png", "label": "EXECUTIVE STEERING COCKPIT"},
                {"path": M / "09_projectpulse/02_gantt_scheduler.png", "label": "CRITICAL-PATH GANTT"},
                {"path": M / "09_projectpulse/03_software_deliveries.png", "label": "SOFTWARE DELIVERIES"},
                {"path": M / "09_projectpulse/06_weekly_scheduler.png", "label": "WEEKLY CAPACITY SCHEDULER"},
                {"path": M / "09_projectpulse/08_defect_tracker.png", "label": "DEFECT TRACKER"},
                {"path": M / "09_projectpulse/09_reports_boardpack.png", "label": "BOARDPACK REPORT"},
                {"path": M / "09_projectpulse/10_activity_audit_log.png", "label": "ACTIVITY AUDIT LOG"},
            ],
        },
        {
            "spec_id": "SPEC-05",
            "out": "exhibit-05-loglens.gif",
            "title": "LogLens: Browser Log Analyzer",
            "metrics": "296 COMMITS · ZERO UPLOAD",
            "stack": "HTML5 · Web Workers · Streams API",
            "mode": "whip_left",
            "fade_steps": 2,
            "hold_ms": 1500,
            "max_colors": 224,
            "scenes": [
                {"path": M / "08_loglens/01_landing_onboarding.png", "label": "ZERO-UPLOAD DROP ZONE"},
                {"path": M / "08_loglens/04_split_view.png", "label": "SPLIT WATERFALL & CALL TREE"},
                {"path": M / "08_loglens/05_trace_navigator.png", "label": "TRACE NAVIGATOR"},
                {"path": M / "08_loglens/06_statistics_dashboard.png", "label": "SLA & LATENCY STATS"},
                {"path": M / "08_loglens/07_graph_topology.png", "label": "TRACE TOPOLOGY GRAPH"},
                {"path": M / "08_loglens/08_query_workbench.png", "label": "QUERY WORKBENCH"},
                {"path": LL_SCR / "polish_11_config.png", "label": "RULES & PARSING STUDIO"},
                {"path": LL_SCR / "polish_12_theme_drawer.png", "label": "MULTI-THEME STUDIO"},
            ],
        },
        {
            "spec_id": "SPEC-06",
            "out": "exhibit-06-synodix.gif",
            "title": "Synodix: Astrometric Observatory",
            "metrics": "154 COMMITS · 9 TRADITIONS",
            "stack": "Python · FastAPI · JPL DE421",
            "mode": "card_depth",
            "fade_steps": 3,
            "hold_ms": 1750,
            "scenes": [
                {"path": M / "05_synodix/01_observatory_shell_entry.png", "label": "OBSERVATORY CALIBRATION"},
                {"path": AS_SS / "dark_mode_after.png", "label": "LIVE SKY ASTROLABE"},
                {"path": M / "05_synodix/02_traditions_matrix_9_systems.png", "label": "9-TRADITION KUNDALI DECK"},
                {"path": M / "05_synodix/04_3cluster_consensus_matrix.png", "label": "3-CLUSTER CONSENSUS RADAR"},
                {"path": M / "05_synodix/07_executive_reading_dossier.png", "label": "CORROBORATION DOSSIER"},
            ],
        },
        {
            "spec_id": "SPEC-07",
            "out": "exhibit-07-tallypitch.gif",
            "title": "TallyPitch: Match Scoring PWA",
            "metrics": "89 COMMITS · 0MS ROLLBACK",
            "stack": "HTML · TypeScript · DLS · OBS",
            "mode": "whip_left",
            "fade_steps": 2,
            "hold_ms": 1500,
            "max_colors": 224,
            "scenes": [
                {"path": M / "03_tallypitch/01_ball_by_ball_scoring_console.png", "label": "LIVE SCORING CONSOLE", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
                {"path": M / "03_tallypitch/03_digital_scorecard_breakdown.png", "label": "DIGITAL SCORECARD", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
                {"path": M / "03_tallypitch/05_tournament_standings_nrr.png", "label": "TOURNAMENTS & ICC NRR", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
                {"path": M / "03_tallypitch/06_team_rosters_player_profiles.png", "label": "ROSTERS & PLAYER PROFILES", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
                {"path": M / "03_tallypitch/07_match_setup_toss_wizard.png", "label": "MATCH SETUP WIZARD", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
                {"path": M / "03_tallypitch/08_playing_xi_team_sheets.png", "label": "VIRTUAL TOSS & PLAYING XI", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
                {"path": M / "03_tallypitch/09_innings_transition_breakdown.png", "label": "OPENERS & INNINGS START", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
                {"path": M / "03_tallypitch/10_community_match_center.png", "label": "COMMUNITY MATCHMAKING", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
            ],
        },
        {
            "spec_id": "SPEC-08",
            "out": "exhibit-08-tata-story.gif",
            "title": "The Tata Story: 159-Yr Atlas",
            "metrics": "PRIVATE · 33 ENTITIES · LIVE 3D",
            "stack": "Three.js · WebGL · GLSL · Archify",
            "mode": "card_depth",
            "is_private": True,
            "fade_steps": 2,
            "hold_ms": 1550,
            "max_colors": 192,
            "scenes": [
                {"path": TS / "full_odyssey_hero.png", "label": "HERITAGE ATLAS (1868–2026)", "crop": (0.0, 0.0, 1.0, 0.96), "fit": "contain", "bg": (4, 8, 16)},
                {"live_frames": tata_seq, "label": "LIVE 3D CAPITAL COSMOS", "crop": (0.0, 0.115, 1.0, 0.91)},
                {"path": TS / "updated_dynasty_section.png", "label": "HOUSE OF TATA & MISTRY MATRIX", "crop": (0.03, 0.13, 0.97, 0.87), "fit": "contain", "bg": (10, 14, 22)},
                {"path": TS / "full_terminal_view0.png", "label": "TCS CASH PUMP & HOLDCO", "crop": (0.0, 0.12, 1.0, 0.96), "fit": "contain", "bg": (9, 13, 21)},
                {"path": TS / "cash_pump_diagram.png", "label": "PHILANTHROPY & 17 HOSPITALS", "crop": (0.0, 0.05, 1.0, 0.97), "fit": "contain", "bg": (10, 14, 22)},
                {"path": TS / "full_odyssey_entities.png", "label": "33 OPERATING ENTITIES", "crop": (0.0, 0.05, 1.0, 0.97), "fit": "contain", "bg": (9, 13, 21)},
                {"path": TS / "timeline_alternating.png", "label": "159-YR EPOCHS CHRONICLE", "crop": (0.0, 0.04, 1.0, 0.96), "fit": "contain", "bg": (9, 13, 21)},
                {"path": M / "04_the_tata_story/02_capital_allocation_engine.png", "label": "25-YR CAPITAL ENGINE", "crop": (0.12, 0.04, 0.99, 0.96), "fit": "contain", "bg": (11, 15, 23)},
                {"path": M / "04_the_tata_story/03_operating_companies_matrix.png", "label": "CAPITAL DRAINS BREAKDOWN", "crop": (0.12, 0.04, 0.99, 0.96), "fit": "contain", "bg": (11, 15, 23)},
                {"path": M / "04_the_tata_story/09_modern_semiconductor_transformation.png", "label": "COMPANY ATLAS (27 ENTITIES)", "crop": (0.12, 0.04, 0.99, 0.96), "fit": "contain", "bg": (11, 15, 23)},
            ],
        },
    ]

    tmp_root = Path(tempfile.mkdtemp(prefix="demo_reels_"))
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            for sp in specs:
                render_demo_gif(b, sp, tmp_root)
            b.close()
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    main()
