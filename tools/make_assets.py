#!/usr/bin/env python3
"""Builds the images of the profile README into assets/.

    python tools/make_assets.py                      charts and diagram (no dependencies)
    python tools/make_assets.py --cards              also the project cards and the demo GIF
                                                     (needs Pillow and a network connection)
    python tools/make_assets.py --refresh-languages  update tools/languages.json first (needs gh)

Every chart is written twice, for GitHub's light and dark themes. The numbers
are copied from the README of the repository each chart describes.
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CACHE = Path(__file__).resolve().parent / ".cache"
LANG_FILE = Path(__file__).resolve().parent / "languages.json"

USER = "Zhaor3"
# Row order of the language chart, and the order of the projects in the README.
REPOS = ["wheel-legged-sil-simulation", "tokenjar", "detr-driving-zero-shot", "portfolio"]

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
W = 720          # width of every chart, in px at 1:1
PAD = 28

THEMES = {
    "light": dict(
        fg="#1f2328", muted="#59636e", border="#d1d9e0", axis="#afb8c1", box="#f6f8fa",
        blue="#257de0", orange="#f47230", aqua="#00b894", base="#8b949e", other="#6e7781",
    ),
    "dark": dict(
        fg="#f0f6fc", muted="#9198a1", border="#3d444d", axis="#656c76", box="#151b23",
        blue="#338ced", orange="#e76624", aqua="#00a888", base="#6e7681", other="#6e7681",
    ),
}


# ---------------------------------------------------------------- SVG helpers

def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=13, fill="", weight=400, anchor="start", extra=""):
    w = f' font-weight="{weight}"' if weight != 400 else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}"{w}{a}{extra}>{s}</text>'


def tw(s: str, size: float, bold: bool = False) -> float:
    """Rough rendered width of a string. Only used to space legend items."""
    return len(s) * size * (0.57 if bold else 0.53)


def hbar(x, y, w, h, fill):
    """Horizontal bar: square at the baseline, rounded at the data end."""
    r = min(4, w / 2, h / 2)
    return (f'<path d="M{x:g},{y:g}H{x + w - r:g}Q{x + w:g},{y:g} {x + w:g},{y + r:g}'
            f'V{y + h - r:g}Q{x + w:g},{y + h:g} {x + w - r:g},{y + h:g}H{x:g}Z" fill="{fill}"/>')


def svg(h, title, desc, body, t):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
        f'font-family="{FONT}" role="img" aria-labelledby="t d">',
        f'<title id="t">{esc(title)}</title>',
        f'<desc id="d">{esc(desc)}</desc>',
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="8" fill="none" stroke="{t["border"]}"/>',
        *body,
        "</svg>", ""])


def heading(title, subtitle, t):
    return [text(PAD, 40, esc(title), 18, t["fg"], 600),
            text(PAD, 62, esc(subtitle), 13.5, t["muted"])]


def legend(items, y, t):
    out, x = [], PAD
    for label, color in items:
        out.append(f'<rect x="{x:g}" y="{y - 10:g}" width="11" height="11" rx="2" fill="{color}"/>')
        out.append(text(x + 17, y, esc(label), 13, t["fg"]))
        x += 17 + tw(label, 13) + 26
    return out


# --------------------------------------------------------------------- charts

def chart_wheel_legged(t):
    """Key results on turning, from the wheel-legged-sil-simulation README."""
    panels = [
        ("Largest pitch-estimate error in a turn", "degrees, over 63 simulated turns", 7.0, [
            ("Uncorrected filter", 6.4, "6.4°", t["base"]),
            ("With turn correction", 0.18, "0.18°", t["blue"]),
        ]),
        ("Peak load transfer between the wheels", "target 0.15 or less; at 1 a wheel lifts off", 0.5, [
            ("Default firmware", 0.426, "0.426", t["base"]),
            ("With anticipatory lean", 0.093, "0.093", t["blue"]),
        ]),
    ]
    bx, bw, bh, gap = 208, 400, 18, 8
    body = heading("Two fixes for turning, tested in simulation",
                   "Worst case over the simulated turns. Nominal parameters, not yet validated on the robot.", t)
    y = 98
    for head, unit, vmax, rows in panels:
        body.append(text(PAD, y, f'{esc(head)} <tspan fill="{t["muted"]}" font-weight="400">({esc(unit)})</tspan>',
                         13, t["fg"], 600))
        top = y + 14
        for i, (label, value, shown, color) in enumerate(rows):
            ry = top + i * (bh + gap)
            w = value / vmax * bw
            body.append(text(PAD, ry + bh / 2 + 4.5, esc(label), 13, t["fg"]))
            body.append(hbar(bx, ry, w, bh, color))
            body.append(text(bx + w + 8, ry + bh / 2 + 4.5, shown, 13, t["fg"], 600))
        bottom = top + len(rows) * (bh + gap) - gap
        body.append(f'<path d="M{bx - 0.5},{top - 5}V{bottom + 5}" stroke="{t["axis"]}"/>')
        y = bottom + 40
    return svg(y - 40 + 28, "Two fixes for turning, tested in simulation",
               "Largest pitch-estimate error in a turn: 6.4 degrees with the uncorrected filter, 0.18 degrees with "
               "the turn correction. Peak load transfer between the wheels: 0.426 with the default firmware, 0.093 "
               "with the anticipatory lean. Simulation with nominal parameters.", body, t)


def chart_detr(t):
    """Accuracy and time per image, from the detr-driving-zero-shot README."""
    panels = [
        ("Accuracy: AP (%)", "higher is better", 40.0, "{:.1f}",
         [("KITTI", 24.7, 27.8), ("BDD100K", 22.6, 34.7)]),
        ("Time per image (ms)", "lower is better", 110.0, "{:.0f}",
         [("KITTI", 40, 93), ("BDD100K", 48, 100)]),
    ]
    colw = (W - 2 * PAD - 40) / 2
    lab, bw, bh, pair_gap, group_gap = 76, 190, 14, 2, 14
    body = heading("Faster R-CNN is more accurate; DETR is about twice as fast",
                   "Zero-shot with COCO weights on KITTI and BDD100K. Timed on one RTX 5070 Ti, batch size 1.", t)
    body += legend([("DETR", t["blue"]), ("Faster R-CNN", t["base"])], 90, t)
    y0, bottom = 124, 0
    for p, (head, hint, vmax, fmt, groups) in enumerate(panels):
        x0 = PAD + p * (colw + 40)
        bx = x0 + lab
        body.append(text(x0, y0, f'{esc(head)} <tspan fill="{t["muted"]}" font-weight="400">{esc(hint)}</tspan>',
                         13, t["fg"], 600))
        top = y0 + 14
        for g, (name, detr, frcnn) in enumerate(groups):
            gy = top + g * (2 * bh + pair_gap + group_gap)
            body.append(text(x0, gy + bh + pair_gap / 2 + 4.5, name, 13, t["fg"]))
            for i, (value, color) in enumerate([(detr, t["blue"]), (frcnn, t["base"])]):
                ry = gy + i * (bh + pair_gap)
                w = value / vmax * bw
                body.append(hbar(bx, ry, w, bh, color))
                body.append(text(bx + w + 7, ry + bh / 2 + 4.5, fmt.format(value), 12.5, t["fg"], 600))
        bottom = top + len(groups) * (2 * bh + pair_gap + group_gap) - group_gap
        body.append(f'<path d="M{bx - 0.5:g},{top - 5}V{bottom + 5}" stroke="{t["axis"]}"/>')
    return svg(bottom + 28, "Faster R-CNN is more accurate; DETR is about twice as fast",
               "AP on KITTI: DETR 24.7, Faster R-CNN 27.8. AP on BDD100K: DETR 22.6, Faster R-CNN 34.7. Time per "
               "image on KITTI: DETR 40 ms, Faster R-CNN 93 ms. On BDD100K: DETR 48 ms, Faster R-CNN 100 ms.",
               body, t)


def chart_languages(t, data):
    """One segmented bar per public repository: its language mix by size."""
    named = [("Python", t["blue"]), ("C++", t["orange"]), ("TypeScript", t["aqua"])]
    colors = dict(named, Other=t["other"])
    stamp = date.fromisoformat(data["fetched"])
    body = heading("Languages in my public repositories",
                   f"Share of the code in each repository by size, as counted by GitHub on "
                   f"{stamp.day} {stamp:%b %Y}.", t)
    body += legend(named + [("Other", t["other"])], 90, t)
    bx, bh, row_gap, gap = 236, 28, 10, 2
    bw = W - PAD - bx
    y = 110
    summary = []
    for repo in REPOS:
        langs = data["repos"][repo]
        total = sum(langs.values())
        shares = {name: langs.get(name, 0) / total for name, _ in named}
        shares["Other"] = 1 - sum(shares.values())
        parts = [(n, s) for n, s in shares.items() if s > 0.004]
        body.append(text(PAD, y + bh / 2 + 4.5, repo, 13, t["fg"]))
        x = bx
        usable = bw - gap * (len(parts) - 1)
        for name, share in parts:
            w = share * usable
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bh}" rx="4" fill="{colors[name]}"/>')
            if w >= 46:
                body.append(text(x + 9, y + bh / 2 + 4.5, f"{share * 100:.0f}%", 12.5, "#ffffff", 600))
            x += w + gap
        summary.append(repo + ": " + ", ".join(f"{n} {s * 100:.0f}%" for n, s in parts))
        y += bh + row_gap
    return svg(y - row_gap + 28, "Languages in my public repositories", ". ".join(summary) + ".", body, t)


def diagram_tokenjar(t):
    """How the TokenJar firmware splits network requests from the display."""
    def box(x, y, w, h, title, sub):
        ty = y + (23 if h >= 56 else 20)
        return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{t["box"]}" stroke="{t["border"]}"/>',
                text(x + 14, ty, esc(title), 13.5, t["fg"], 600),
                text(x + 14, ty + 18, esc(sub), 12, t["muted"])]

    def arrow(d, label="", lx=0, ly=0, anchor="middle"):
        out = [f'<path d="{d}" fill="none" stroke="{t["blue"]}" stroke-width="2" marker-end="url(#a)"/>']
        if label:
            out.append(text(lx, ly, esc(label), 11.5, t["muted"], anchor=anchor))
        return out

    body = heading("TokenJar firmware: the display does not wait for the network",
                   "Two FreeRTOS tasks on the ESP32-S3 share the usage snapshots through a mutex.", t)
    body.append(f'<defs><marker id="a" markerWidth="8" markerHeight="8" refX="6.5" refY="4" orient="auto">'
                f'<path d="M1,1L7,4L1,7Z" fill="{t["blue"]}"/></marker></defs>')
    # the chip, with the three firmware parts stacked inside
    body.append(text(226, 96, "ESP32-S3 firmware", 12, t["muted"], 600))
    body.append(f'<rect x="226" y="104" width="308" height="240" rx="10" fill="none" stroke="{t["border"]}" '
                f'stroke-dasharray="4 4"/>')
    body += box(242, 120, 276, 56, "API task · core 0", "Fetches every 60 s, or on input")
    body += box(242, 200, 276, 48, "Usage snapshots", "Mutex-guarded, cached in flash")
    body += box(242, 272, 276, 56, "UI loop · core 1", "LVGL screens, encoder, backlight")
    # the outside world
    body += box(28, 120, 158, 56, "Provider APIs", "Anthropic, OpenAI")
    body += box(28, 272, 158, 56, "Rotary encoder", "Turn, press, hold")
    body += box(574, 272, 118, 56, "2-inch LCD", "240 × 320")
    body += arrow("M186,148H240", "HTTPS", 206, 140)
    body += arrow("M186,300H240")
    body += arrow("M518,300H572", "SPI", 546, 292)
    body += arrow("M380,176V198", "write", 392, 192, "start")
    body += arrow("M380,248V270", "read without blocking", 392, 264, "start")
    return svg(372, "TokenJar firmware: the display does not wait for the network",
               "The API task on core 0 fetches usage from the Anthropic and OpenAI APIs over HTTPS every 60 seconds "
               "or on input, and writes the usage snapshots, which are guarded by a mutex and cached in flash. The "
               "UI loop on core 1 reads the snapshots without blocking, handles the rotary encoder and drives the "
               "2-inch LCD over SPI.", body, t)


# ------------------------------------------------------- language data (gh CLI)

def refresh_languages():
    repos = {}
    for repo in REPOS:
        out = subprocess.run(["gh", "api", f"repos/{USER}/{repo}/languages"],
                             check=True, capture_output=True, text=True).stdout
        repos[repo] = json.loads(out)
    LANG_FILE.write_text(json.dumps({"fetched": date.today().isoformat(), "repos": repos}, indent=2) + "\n",
                         encoding="utf-8")
    print("wrote", LANG_FILE.relative_to(ROOT))


# -------------------------------------------------- project cards (needs Pillow)

RAW = "https://raw.githubusercontent.com/" + USER
CARD_W, CARD_H, FOOT = 960, 540, 112
# name, caption, source image (repository/commit/path), how to fit it to 16:9
CARDS = [
    ("wheel-legged", "Wheel-legged biped simulation", "The firmware controller, run in a MuJoCo model",
     "wheel-legged-sil-simulation/783406785e648393fc0a2172a865216cba9f1c9b/sim/media/m5_overlays.png", None),
    ("tokenjar", "TokenJar", "ESP32-S3 desk gadget that tracks AI API spending",
     "tokenjar/9042ffec7cb89f6675a8f8c6fc81fd18c68cc12c/docs/product_angle.png", ("crop", (0, 80, 1536, 944))),
    ("detr", "DETR on driving data", "Zero-shot detection on KITTI and BDD100K",
     "detr-driving-zero-shot/ed14a9253bfada901dc2ed7fd3b4016f0915cc03/poster_figures/poster_7_example_bdd100k.png",
     ("crop", (1439, 117, 2807, 887))),
    ("portfolio", "Portfolio site", "Robotics and mechanical design projects",
     "portfolio/5fd593a5c3082a540d7b286a487db4caf874369c/public/og.png", ("pad", (1200, 675))),
]
DEMO_GIF = "wheel-legged-sil-simulation/783406785e648393fc0a2172a865216cba9f1c9b/docs/figures/sim_demo.gif"


def fetch(path: str) -> bytes:
    cached = CACHE / path.replace("/", "__")
    if not cached.exists():
        CACHE.mkdir(exist_ok=True)
        print("downloading", path)
        with urllib.request.urlopen(f"{RAW}/{path}") as r:
            cached.write_bytes(r.read())
    return cached.read_bytes()


def load_font(names, size):
    from PIL import ImageFont
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def make_cards():
    from PIL import Image, ImageDraw
    bold = load_font(["seguisb.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"], 36)
    regular = load_font(["segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf"], 26)
    for key, name, caption, src, fit in CARDS:
        im = Image.open(io.BytesIO(fetch(src))).convert("RGB")
        if fit and fit[0] == "crop":
            im = im.crop(fit[1])
        elif fit and fit[0] == "pad":
            canvas = Image.new("RGB", fit[1], im.getpixel((2, 2)))
            canvas.paste(im, ((fit[1][0] - im.width) // 2, (fit[1][1] - im.height) // 2))
            im = canvas
        im = im.resize((CARD_W, CARD_H), Image.LANCZOS)
        card = Image.new("RGB", (CARD_W, CARD_H + FOOT), "#161b22")
        card.paste(im, (0, 0))
        d = ImageDraw.Draw(card)
        d.text((30, CARD_H + 16), name, font=bold, fill="#f0f6fc")
        d.text((30, CARD_H + 64), caption, font=regular, fill="#9da7b3")
        # rounded corners and a hairline edge, drawn at 4x and scaled down for smooth curves
        s, r = 4, 26
        mask = Image.new("L", (CARD_W * s, (CARD_H + FOOT) * s), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), r * s, fill=255)
        edge = Image.new("RGBA", mask.size, (0, 0, 0, 0))
        ImageDraw.Draw(edge).rounded_rectangle((s, s, mask.width - 1 - s, mask.height - 1 - s), (r - 1) * s,
                                               outline="#3d444d", width=2 * s)
        card = card.convert("RGBA")
        card.alpha_composite(edge.resize(card.size, Image.LANCZOS))
        card.putalpha(mask.resize(card.size, Image.LANCZOS))
        out = ASSETS / f"card-{key}.png"
        card.save(out, optimize=True)
        print("wrote", out.relative_to(ROOT), f"{out.stat().st_size // 1024} KB")
    gif = ASSETS / "wheel-legged-demo.gif"
    gif.write_bytes(fetch(DEMO_GIF))
    print("wrote", gif.relative_to(ROOT), f"{gif.stat().st_size // 1024} KB")


# ------------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cards", action="store_true", help="also build the project cards and the demo GIF")
    ap.add_argument("--refresh-languages", action="store_true", help="update tools/languages.json with gh")
    args = ap.parse_args()

    ASSETS.mkdir(exist_ok=True)
    if args.refresh_languages:
        refresh_languages()
    languages = json.loads(LANG_FILE.read_text(encoding="utf-8"))

    for theme, t in THEMES.items():
        for name, make in [("chart-wheel-legged", lambda: chart_wheel_legged(t)),
                           ("chart-detr", lambda: chart_detr(t)),
                           ("chart-languages", lambda: chart_languages(t, languages)),
                           ("diagram-tokenjar", lambda: diagram_tokenjar(t))]:
            out = ASSETS / f"{name}-{theme}.svg"
            out.write_text(make(), encoding="utf-8", newline="\n")
            print("wrote", out.relative_to(ROOT))
    if args.cards:
        make_cards()


if __name__ == "__main__":
    sys.exit(main())
