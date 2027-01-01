#!/usr/bin/env python3
"""Build crisp, calm, <4 MB looping animated GIF exhibits for manvenpratap/manvenpratap.

Keeps the Swiss-industrial 90-degree chassis and secondary panels 100% static so
ffmpeg's diff_mode=rectangle produces tiny, sharp GIFs well under GitHub Camo's 5 MB cap.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_assets as ba

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
M = Path("/Volumes/Study/Projects/LinkedIn/media")
MT = Path("/Volumes/Study/Projects/MultiTrader/tests/screenshots")
CR = Path("/Volumes/Study/Projects/CricOS/tests/screenshots")
TS = Path("/Volumes/Study/Projects/TheTataStory/.impeccable/review")
TATA_FRAMES = Path("/Users/manvenpratapsingh/.gemini/antigravity/brain/784463b4-76b9-4e12-9bde-87b726daef41/scratch/tata_live/frames")

BG = (10, 10, 10)
PANEL = (17, 17, 17)
FG = (234, 234, 234)
MUTED = (154, 154, 154)
RULE_HI = (68, 68, 68)
RED = (255, 42, 42)
ACCENT_TEXT = (255, 82, 82)
BADGE_RED = (200, 20, 20)
GREEN = (74, 246, 38)


def load_spec_image(sp: dict) -> Image.Image:
    src = Image.open(sp["path"]).convert("RGB")
    if sp.get("transform") == "vaultra_anon":
        src = ba.anonymize_vaultra_margin_matrix(src)
    if "crop" in sp:
        l, t, r, b = sp["crop"]
        sw, sh = src.size
        src = src.crop((int(sw * l), int(sh * t), int(sw * r), int(sh * b)))
    return src


def fit_spec(sp: dict, tw: int, th: int) -> Image.Image:
    src = load_spec_image(sp)
    if sp.get("fit") == "contain":
        return ba.contain_fit(src, tw, th, bg=sp.get("bg", BG))
    return ba.cover_crop(src, tw, th, sp.get("fx", 0.5), sp.get("fy", 0.5))


def encode_gif(frame_dir: Path, out_gif: Path, fps: float, max_colors: int = 256, durations: list[int] | None = None) -> None:
    """Encode PNG sequence to true-color looping GIF using ffmpeg palettegen/paletteuse."""
    palette = frame_dir / "pal.png"
    if durations is not None:
        frames = sorted(frame_dir.glob("g_*.png"))
        lst = frame_dir / "list.txt"
        lines = []
        for f, ms in zip(frames, durations):
            lines.append(f"file '{f.resolve()}'\nduration {ms / 1000.0:.4f}")
        # ffmpeg concat demuxer repeats last file without final duration
        lines.append(f"file '{frames[-1].resolve()}'")
        lst.write_text("\n".join(lines) + "\n")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
             "-vf", f"palettegen=max_colors={max_colors}:stats_mode=full", str(palette)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(palette),
             "-lavfi", "paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", "-loop", "0", str(out_gif)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.run(
            ["ffmpeg", "-y", "-framerate", str(fps), "-i", str(frame_dir / "g_%03d.png"),
             "-vf", f"palettegen=max_colors={max_colors}:stats_mode=diff", str(palette)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-framerate", str(fps), "-i", str(frame_dir / "g_%03d.png"), "-i", str(palette),
             "-lavfi", "paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", "-loop", "0", str(out_gif)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    mb = out_gif.stat().st_size / (1024 * 1024)
    print(f"Wrote {out_gif.name:30s} {mb:.2f} MB")
    assert mb < 4.5, f"{out_gif.name} exceeds GitHub Camo safe cap ({mb:.2f} MB)"


def draw_chassis(spec_id: str, status_label: str, title: str, stack: str, metrics: str, caption: str, is_private: bool = False):
    W, H = 1600, (756 if is_private else 748)
    top_h, bot_h, pad = 52, 104, 16
    hazard_h = 8 if is_private else 0
    vx0, vy0, vx1, vy1 = pad, top_h + pad, W - pad, H - bot_h - hazard_h - pad
    base = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(base)
    f_xs = ba.load_font(ba.FONT_MENLO, 13)
    f_sm = ba.load_font(ba.FONT_MENLO, 14)
    f_md = ba.load_font(ba.FONT_MENLO, 16)
    f_t = ba.load_font(ba.FONT_SANS_BOLD, 34, index=1)

    d.rectangle([0, 0, W, top_h], fill=PANEL)
    d.line([(0, top_h), (W, top_h)], fill=RULE_HI, width=1)
    d.rectangle([0, 0, 132, top_h], fill=BADGE_RED)
    bw = d.textlength(spec_id, font=f_md)
    d.text(((132 - bw) // 2, 16), spec_id, font=f_md, fill=(255, 255, 255))
    d.rectangle([150, 22, 158, 30], fill=RED if is_private else GREEN)
    d.text((167, 18), status_label, font=f_sm, fill=FG)
    d.text((W - d.textlength(metrics, font=f_sm) - 18, 18), metrics, font=f_sm, fill=MUTED)

    if is_private:
        ba.draw_hazard_stripe(d, 0, H - bot_h - hazard_h, W, H - bot_h, RED, step=22)

    d.rectangle([0, H - bot_h, W, H], fill=PANEL)
    d.line([(0, H - bot_h), (W, H - bot_h)], fill=RULE_HI, width=1)
    d.rectangle([0, H - bot_h, 6, H], fill=RED)
    d.text((22, H - bot_h + 14), title.upper(), font=f_t, fill=FG)
    d.text((22, H - bot_h + 56), caption, font=f_sm, fill=MUTED)
    d.text((22, H - bot_h + 79), stack, font=f_xs, fill=ACCENT_TEXT)
    d.rectangle([0, 0, W - 1, H - 1], outline=RULE_HI, width=1)
    return base, (vx0, vy0, vx1, vy1), (f_xs, f_sm)


def build_cycling_collage(
    out_gif: Path,
    spec_id: str,
    status_label: str,
    title: str,
    stack: str,
    metrics: str,
    caption: str,
    hero_specs: list[dict],
    right_specs: list[dict],
    out_size: tuple[int, int] = (1200, 561),
    hold_ms: int = 2300,
    fade_steps: int = 2,
    max_colors: int = 256,
) -> None:
    """Static right 2 panels + smoothly crossfading multi-view left hero reel."""
    base, (vx0, vy0, vx1, vy1), (f_xs, _) = draw_chassis(spec_id, status_label, title, stack, metrics, caption, is_private=False)
    d = ImageDraw.Draw(base)
    vw, vh = vx1 - vx0, vy1 - vy0
    gap, bar_h = 8, 24
    left_w = int((vw - gap) * 0.64)
    right_w = vw - left_w - gap
    top_h_r = (vh - gap) // 2
    bot_h_r = vh - top_h_r - gap

    # Static right 2 panels
    r_slots = [(vx0 + left_w + gap, vy0, right_w, top_h_r), (vx0 + left_w + gap, vy0 + top_h_r + gap, right_w, bot_h_r)]
    for (px, py, pw, ph), sp in zip(r_slots, right_specs):
        base.paste(fit_spec(sp, pw, ph - bar_h), (px, py))
        by = py + ph - bar_h
        d.rectangle([px, by, px + pw, py + ph], fill=PANEL)
        d.line([(px, by), (px + pw, by)], fill=RULE_HI, width=1)
        d.rectangle([px + 10, by + 9, px + 15, by + 14], fill=MUTED)
        d.text((px + 22, by + 4), sp["tag"], font=f_xs, fill=MUTED)
        d.rectangle([px - 1, py - 1, px + pw + 1, py + ph + 1], outline=RULE_HI, width=1)

    d.rectangle([vx0 - 1, vy0 - 1, vx0 + left_w + 1, vy0 + vh + 1], outline=RULE_HI, width=1)

    rendered = [fit_spec(sp, left_w, vh - bar_h) for sp in hero_specs]
    lby = vy0 + vh - bar_h
    n = len(hero_specs)

    work = Path(tempfile.mkdtemp(prefix=f"{spec_id}_"))
    durations: list[int] = []
    idx = 0
    for i in range(n):
        # Hold sharp view i
        fr = base.copy()
        fr.paste(rendered[i], (vx0, vy0))
        fd = ImageDraw.Draw(fr)
        fd.rectangle([vx0, lby, vx0 + left_w, vy0 + vh], fill=PANEL)
        fd.line([(vx0, lby), (vx0 + left_w, lby)], fill=RULE_HI, width=1)
        # Subtle step indicator pips on right of hero label bar
        for k in range(n):
            px_pip = vx0 + left_w - 14 - (n - 1 - k) * 16
            fd.rectangle([px_pip - 6, lby + 10, px_pip + 2, lby + 14], fill=RED if k == i else RULE_HI)
        fd.rectangle([vx0 + 10, lby + 9, vx0 + 15, lby + 14], fill=RED)
        fd.text((vx0 + 22, lby + 4), hero_specs[i]["tag"], font=f_xs, fill=FG)
        # Red segment showing active view progress
        seg_w = int(left_w * ((i + 1) / n))
        fd.rectangle([vx0, lby, vx0 + seg_w, lby + 2], fill=RED)
        fr.resize(out_size, Image.Resampling.LANCZOS).save(work / f"g_{idx:03d}.png")
        durations.append(hold_ms)
        idx += 1

        # Crisp short crossfade to view i+1
        nxt = (i + 1) % n
        for step in range(1, fade_steps + 1):
            alpha = step / (fade_steps + 1)
            blended = Image.blend(rendered[i], rendered[nxt], alpha)
            fr = base.copy()
            fr.paste(blended, (vx0, vy0))
            fd = ImageDraw.Draw(fr)
            fd.rectangle([vx0, lby, vx0 + left_w, vy0 + vh], fill=PANEL)
            fd.line([(vx0, lby), (vx0 + left_w, lby)], fill=RULE_HI, width=1)
            for k in range(n):
                px_pip = vx0 + left_w - 14 - (n - 1 - k) * 16
                fd.rectangle([px_pip - 6, lby + 10, px_pip + 2, lby + 14], fill=RED if k == nxt else RULE_HI)
            fd.rectangle([vx0 + 10, lby + 9, vx0 + 15, lby + 14], fill=RED)
            fd.text((vx0 + 22, lby + 4), hero_specs[nxt]["tag"], font=f_xs, fill=FG)
            seg_w = int(left_w * ((i + 1 + alpha) / n)) if nxt != 0 else left_w
            fd.rectangle([vx0, lby, vx0 + min(left_w, seg_w), lby + 2], fill=RED)
            fr.resize(out_size, Image.Resampling.LANCZOS).save(work / f"g_{idx:03d}.png")
            durations.append(95)
            idx += 1

    encode_gif(work, out_gif, fps=8, max_colors=max_colors, durations=durations)
    shutil.rmtree(work)


def build_cricos_mobile_gif() -> None:
    """5-phone dark-mode mobile showcase with gliding active-screen focus frame."""
    specs = [
        {"path": CR / "mobile_theme_stadium.png", "tag": "LIVE MATCH", "fy": 0.0},
        {"path": CR / "mobile_scoring_studio.png", "tag": "SCORER PAD", "fy": 0.0},
        {"path": CR / "mobile_wagon_wheel.png", "tag": "WAGON WHEEL", "fy": 0.0},
        {"path": CR / "mobile_wagon_picker_sheet.png", "tag": "SHOT PICKER", "crop": (0.0, 0.13, 1.0, 1.0), "fit": "contain", "bg": (10, 14, 22)},
        {"path": CR / "test_59_mobile_contrast_stadium.png", "tag": "PLAYER PROFILE", "crop": (0.0, 0.145, 1.0, 1.0), "fit": "contain", "bg": (10, 14, 20)},
    ]
    base, (vx0, vy0, vx1, vy1), (f_xs, _) = draw_chassis(
        "SPEC-03",
        "PUBLIC · MOBILE & REAL-TIME",
        "CricOS: Cricket Operating System",
        "TYPESCRIPT · FASTIFY · POSTGRES · SSE · MOBILE-FIRST PWA",
        "183 COMMITS · 42 MCC LAWS FSM · DARK STADIUM UI",
        "Mobile-first dark scoring studio, 8-zone wagon wheel, shot picker sheet, and player profile",
        is_private=False,
    )
    d = ImageDraw.Draw(base)
    vw, vh = vx1 - vx0, vy1 - vy0
    n, bar_h, bezel = len(specs), 24, 6
    phone_h = vh - bar_h - 14
    phone_w = int(round(phone_h * 0.49))
    card_w = phone_w + bezel * 2
    gap = min(44, max(16, (vw - n * card_w) // max(1, n + 1)))
    total_w = n * card_w + (n - 1) * gap
    start_x = vx0 + (vw - total_w) // 2
    top_y = vy0 + 7
    d.rectangle([vx0, vy0, vx1, vy1], fill=(8, 12, 18))

    # Draw static phone contents once
    coords = []
    for idx, sp in enumerate(specs):
        cx = start_x + idx * (card_w + gap)
        framed = fit_spec(sp, phone_w, phone_h - 2)
        d.rectangle([cx, top_y, cx + card_w, top_y + phone_h + bezel], fill=(16, 20, 26), outline=RULE_HI, width=1)
        base.paste(framed, (cx + bezel, top_y + bezel))
        by0 = top_y + phone_h + bezel + 8
        d.rectangle([cx, by0, cx + card_w, by0 + bar_h], fill=PANEL, outline=RULE_HI, width=1)
        coords.append((cx, by0, sp["tag"]))

    work = Path(tempfile.mkdtemp(prefix="SPEC03_"))
    durations = []
    for active in range(n):
        fr = base.copy()
        fd = ImageDraw.Draw(fr)
        for idx, (cx, by0, tag) in enumerate(coords):
            is_act = idx == active
            fd.rectangle([cx, top_y, cx + card_w, top_y + phone_h + bezel], outline=RED if is_act else RULE_HI, width=2 if is_act else 1)
            fd.rectangle([cx, by0, cx + card_w, by0 + bar_h], fill=PANEL, outline=RED if is_act else RULE_HI, width=1)
            fd.rectangle([cx + 10, by0 + 9, cx + 15, by0 + 14], fill=RED if is_act else MUTED)
            fd.text((cx + 22, by0 + 4), tag, font=f_xs, fill=FG if is_act else MUTED)
        fr.resize((1200, 561), Image.Resampling.LANCZOS).save(work / f"g_{active:03d}.png")
        durations.append(1600)

    encode_gif(work, ASSETS / "exhibit-03-cricos.gif", fps=1, max_colors=192, durations=durations)
    shutil.rmtree(work)


def build_tata_live_gif() -> None:
    """REAL live orbiting 3D Gravitational Capital Fleet + unclipped Atlas & Dynasty matrix."""
    base, (vx0, vy0, vx1, vy1), (f_xs, _) = draw_chassis(
        "SPEC-08",
        "PRIVATE BUILD · VISUAL PROOF ONLY · LIVE 3D",
        "The Tata Story: 159-Year Cash Flow Atlas (1868–2026)",
        "THREE.JS · WEBGL · GLSL SHADERS · CAPITAL-FLOW TOPOLOGY · ARCHIFY",
        "PRIVATE REPO · 32 ENTITIES · 18 MODULES",
        "Live orbiting 3D capital fleet, heritage empire atlas, and 5-generation ownership matrix",
        is_private=True,
    )
    d = ImageDraw.Draw(base)
    vw, vh = vx1 - vx0, vy1 - vy0
    gap, bar_h = 8, 24
    left_w = int((vw - gap) * 0.64)
    right_w = vw - left_w - gap
    top_h_r = (vh - gap) // 2
    bot_h_r = vh - top_h_r - gap

    # Top-right: Heritage Atlas hero with Bombay House & Taj Palace photos
    r1x, r1y = vx0 + left_w + gap, vy0
    im_r1 = Image.open(TS / "full_odyssey_hero.png").convert("RGB")
    sw, sh = im_r1.size
    im_r1 = im_r1.crop((int(sw * 0.04), int(sh * 0.03), int(sw * 0.96), int(sh * 0.97)))
    base.paste(ba.contain_fit(im_r1, right_w, top_h_r - bar_h, bg=(4, 8, 16)), (r1x, r1y))
    by = r1y + top_h_r - bar_h
    d.rectangle([r1x, by, r1x + right_w, r1y + top_h_r], fill=PANEL)
    d.line([(r1x, by), (r1x + right_w, by)], fill=RULE_HI, width=1)
    d.rectangle([r1x + 10, by + 9, r1x + 15, by + 14], fill=MUTED)
    d.text((r1x + 22, by + 4), "HERITAGE ATLAS (1868–2026)", font=f_xs, fill=MUTED)
    d.rectangle([r1x - 1, r1y - 1, r1x + right_w + 1, r1y + top_h_r + 1], outline=RULE_HI, width=1)

    # Bottom-right: Unclipped House of Tata & Shapoorji Mistry 3-row portrait matrix
    r2x, r2y = vx0 + left_w + gap, vy0 + top_h_r + gap
    im_r2 = Image.open(TS / "updated_dynasty_section.png").convert("RGB")
    sw2, sh2 = im_r2.size
    im_r2 = im_r2.crop((int(sw2 * 0.04), int(sh2 * 0.14), int(sw2 * 0.96), int(sh2 * 0.87)))
    base.paste(ba.contain_fit(im_r2, right_w, bot_h_r - bar_h, bg=(10, 14, 22)), (r2x, r2y))
    by = r2y + bot_h_r - bar_h
    d.rectangle([r2x, by, r2x + right_w, r2y + bot_h_r], fill=PANEL)
    d.line([(r2x, by), (r2x + right_w, by)], fill=RULE_HI, width=1)
    d.rectangle([r2x + 10, by + 9, r2x + 15, by + 14], fill=MUTED)
    d.text((r2x + 22, by + 4), "HOUSE OF TATA & MISTRY MATRIX", font=f_xs, fill=MUTED)
    d.rectangle([r2x - 1, r2y - 1, r2x + right_w + 1, r2y + bot_h_r + 1], outline=RULE_HI, width=1)

    # Left hero static bar base
    lby = vy0 + vh - bar_h
    d.rectangle([vx0, lby, vx0 + left_w, vy0 + vh], fill=PANEL)
    d.line([(vx0, lby), (vx0 + left_w, lby)], fill=RULE_HI, width=1)
    d.rectangle([vx0 + 10, lby + 9, vx0 + 15, lby + 14], fill=RED)
    d.text((vx0 + 22, lby + 4), "LIVE 3D CAPITAL COSMOS · TATA SONS HOLDCO & TCS DIVIDEND STREAM", font=f_xs, fill=FG)
    d.rectangle([vx0 - 1, vy0 - 1, vx0 + left_w + 1, vy0 + vh + 1], outline=RULE_HI, width=1)

    raw_frames = sorted(TATA_FRAMES.glob("f_*.png"))
    seq = (raw_frames + list(reversed(raw_frames[1:-1])))[::2]
    work = Path(tempfile.mkdtemp(prefix="SPEC08_"))
    for i, fp in enumerate(seq):
        fr = base.copy()
        im_l = Image.open(fp).convert("RGB")
        im_l = im_l.crop((0, 62, im_l.width, im_l.height - 48))
        fr.paste(ba.cover_crop(im_l, left_w, vh - bar_h, focus_x=0.5, focus_y=0.45), (vx0, vy0))
        prog_w = int(left_w * ((i + 1) / len(seq)))
        ImageDraw.Draw(fr).rectangle([vx0, lby, vx0 + prog_w, lby + 2], fill=RED)
        fr.resize((1280, 605), Image.Resampling.LANCZOS).save(work / f"g_{i:03d}.png")

    encode_gif(work, ASSETS / "exhibit-08-tata-story.gif", fps=8, max_colors=256)
    # Save crisp verification still
    Image.open(work / "g_000.png").save("/Users/manvenpratapsingh/.gemini/antigravity/brain/784463b4-76b9-4e12-9bde-87b726daef41/scratch/tata_live/spec08_final.png")
    shutil.rmtree(work)


def main() -> None:
    build_cycling_collage(
        ASSETS / "exhibit-01-codelens.gif",
        "SPEC-01", "PUBLIC · ENTERPRISE JAVA",
        "CodeLens: Offline AST Intelligence",
        "JAVA 17+ · COMPILER TREE API · THREE.JS · H2 · LUCENE · JAVALIN",
        "312 COMMITS · 100% OFFLINE · 608-CLASS CITY",
        "3D Software City, force-directed call graphs, and blast-radius Sankey with zero cloud IP exposure",
        hero_specs=[
            {"path": M / "01_codelens/02_3d_software_city_macro.png", "tag": "3D SOFTWARE CITY", "fx": 0.48, "fy": 0.50},
            {"path": M / "01_codelens/10_cyber_dark_cockpit_full.png", "tag": "CALL HIERARCHY", "fx": 0.50, "fy": 0.48},
            {"path": M / "01_codelens/04_blast_radius_sankey_flow.png", "tag": "BLAST-RADIUS SANKEY", "fx": 0.46, "fy": 0.45},
        ],
        right_specs=[
            {"path": M / "01_codelens/10_cyber_dark_cockpit_full.png", "tag": "CALL HIERARCHY", "fx": 0.50, "fy": 0.48},
            {"path": M / "01_codelens/04_blast_radius_sankey_flow.png", "tag": "BLAST-RADIUS SANKEY", "fx": 0.46, "fy": 0.45},
        ],
    )

    build_cycling_collage(
        ASSETS / "exhibit-02-vaultra.gif",
        "SPEC-02", "PUBLIC · FINTECH",
        "Vaultra: Trading & Tax Desk",
        "TYPESCRIPT · PYTHON · FASTAPI · NEXT.JS · WEBSOCKETS",
        "921 COMMITS · ZERODHA + UPSTOX · LINEAR THEME",
        "Multi-broker margin matrix, 12-algo dial, stat-arb pair basket, and wealth overview",
        hero_specs=[
            {"path": MT / "yield_hub_spectrum_dusk.png", "tag": "MARGIN, ALGOS & TAX", "transform": "vaultra_anon", "fit": "contain", "bg": (16, 19, 35)},
            {"path": MT / "pair_modal_desktop_dusk.png", "tag": "STAT-ARB PAIR BASKET", "fit": "contain", "bg": (21, 24, 45)},
            {"path": MT / "p1_spectrum_dusk.png", "tag": "WEALTH & OPPORTUNITY HUB", "crop": (0.185, 0.145, 1.0, 0.99), "fit": "contain", "bg": (16, 19, 35)},
        ],
        right_specs=[
            {"path": MT / "pair_modal_desktop_dusk.png", "tag": "STAT-ARB PAIR BASKET", "fit": "contain", "bg": (21, 24, 45)},
            {"path": MT / "p1_spectrum_dusk.png", "tag": "WEALTH & OPPORTUNITY HUB", "crop": (0.185, 0.145, 1.0, 0.99), "fit": "contain", "bg": (16, 19, 35)},
        ],
    )

    build_cricos_mobile_gif()

    build_cycling_collage(
        ASSETS / "exhibit-04-projectpulse.gif",
        "SPEC-04", "PUBLIC · LOCAL-FIRST",
        "ProjectPulse: PM Workstation",
        "VANILLA JS · REACT 19 · SHEETJS · INDEXEDDB",
        "606+226 COMMITS · 1★ · OFFLINE",
        "Executive steering cockpit with PHI/SPI/CPI gauges, Gantt scheduler, and resource heatmap",
        hero_specs=[
            {"path": M / "09_projectpulse/01_overview_dashboard.png", "tag": "EXECUTIVE COCKPIT", "fit": "contain", "bg": (5, 5, 5)},
            {"path": M / "09_projectpulse/02_gantt_scheduler.png", "tag": "GANTT SCHEDULER", "fx": 0.42, "fy": 0.30},
            {"path": M / "09_projectpulse/06_weekly_scheduler.png", "tag": "RESOURCE HEATMAP", "fx": 0.50, "fy": 0.38},
        ],
        right_specs=[
            {"path": M / "09_projectpulse/02_gantt_scheduler.png", "tag": "GANTT SCHEDULER", "fx": 0.42, "fy": 0.30},
            {"path": M / "09_projectpulse/06_weekly_scheduler.png", "tag": "RESOURCE HEATMAP", "fx": 0.50, "fy": 0.38},
        ],
    )

    build_cycling_collage(
        ASSETS / "exhibit-05-loglens.gif",
        "SPEC-05", "PUBLIC · TELEMETRY",
        "LogLens: Browser Log Analyzer",
        "HTML5 · WEB WORKERS · STREAMS API",
        "296 COMMITS · ZERO UPLOAD",
        "Split trace waterfall and execution call tree, topology graph, and SLA latency analytics",
        hero_specs=[
            {"path": M / "08_loglens/04_split_view.png", "tag": "WATERFALL & CALL TREE", "fit": "contain", "bg": (3, 6, 9)},
            {"path": M / "08_loglens/07_graph_topology.png", "tag": "TRACE TOPOLOGY", "fx": 0.50, "fy": 0.36},
            {"path": M / "08_loglens/06_statistics_dashboard.png", "tag": "SLA & LATENCY STATS", "fx": 0.50, "fy": 0.30},
        ],
        right_specs=[
            {"path": M / "08_loglens/07_graph_topology.png", "tag": "TRACE TOPOLOGY", "fx": 0.50, "fy": 0.36},
            {"path": M / "08_loglens/06_statistics_dashboard.png", "tag": "SLA & LATENCY STATS", "fx": 0.50, "fy": 0.30},
        ],
    )

    build_cycling_collage(
        ASSETS / "exhibit-06-synodix.gif",
        "SPEC-06", "PUBLIC · SCIENTIFIC",
        "Synodix: Astrometric Observatory",
        "PYTHON · FASTAPI · REACT 19 · JPL DE421",
        "154 COMMITS · 9 TRADITIONS",
        "Dual-engine SwissEph and JPL DE421 Kundali, consensus radar matrix, and corroboration dossier",
        hero_specs=[
            {"path": M / "05_synodix/02_traditions_matrix_9_systems.png", "tag": "9-TRADITION KUNDALI", "fit": "contain", "bg": (18, 16, 14)},
            {"path": M / "05_synodix/05_harmonic_aspect_radars.png", "tag": "CONSENSUS RADAR", "crop": (0.18, 0.14, 0.96, 0.86), "fit": "contain", "bg": (18, 16, 14)},
            {"path": M / "05_synodix/07_executive_reading_dossier.png", "tag": "CORROBORATION DOSSIER", "crop": (0.18, 0.14, 0.96, 0.86), "fx": 0.50, "fy": 0.35},
        ],
        right_specs=[
            {"path": M / "05_synodix/05_harmonic_aspect_radars.png", "tag": "CONSENSUS RADAR", "crop": (0.18, 0.14, 0.96, 0.86), "fit": "contain", "bg": (18, 16, 14)},
            {"path": M / "05_synodix/07_executive_reading_dossier.png", "tag": "CORROBORATION DOSSIER", "crop": (0.18, 0.14, 0.96, 0.86), "fx": 0.50, "fy": 0.35},
        ],
    )

    build_cycling_collage(
        ASSETS / "exhibit-07-tallypitch.gif",
        "SPEC-07", "PUBLIC · PWA",
        "TallyPitch: Match Scoring PWA",
        "HTML · TYPESCRIPT · DLS · OBS OVERLAYS",
        "89 COMMITS · 0MS ROLLBACK",
        "Live ball-by-ball console, tournament ICC NRR standings, and full digital scorecard",
        hero_specs=[
            {"path": M / "03_tallypitch/01_ball_by_ball_scoring_console.png", "tag": "LIVE SCORING CONSOLE", "crop": (0.14, 0.0, 0.86, 1.0), "fit": "contain", "bg": (9, 14, 26)},
            {"path": M / "03_tallypitch/05_tournament_standings_nrr.png", "tag": "TOURNAMENTS & NRR", "crop": (0.24, 0.09, 0.76, 0.92), "fx": 0.50, "fy": 0.86},
            {"path": M / "03_tallypitch/03_digital_scorecard_breakdown.png", "tag": "SCORECARD & CHARTS", "crop": (0.24, 0.09, 0.76, 0.88), "fx": 0.50, "fy": 0.35},
        ],
        right_specs=[
            {"path": M / "03_tallypitch/05_tournament_standings_nrr.png", "tag": "TOURNAMENTS & NRR", "crop": (0.24, 0.09, 0.76, 0.92), "fx": 0.50, "fy": 0.86},
            {"path": M / "03_tallypitch/03_digital_scorecard_breakdown.png", "tag": "SCORECARD & CHARTS", "crop": (0.24, 0.09, 0.76, 0.88), "fx": 0.50, "fy": 0.35},
        ],
    )

    build_tata_live_gif()


if __name__ == "__main__":
    main()
