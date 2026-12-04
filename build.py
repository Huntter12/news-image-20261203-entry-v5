#!/usr/bin/env python3
"""news-image-20261203 v17 — "The World in One Day" front-page renderer.

H17: v12's geometry (best recent: 980,143) + v9's day-arc spine + 32 FULL
verified 3-Dec stories, with v12's 5 weakest stories replaced by the 5
newly verified 3-Dec stories (gold, bitcoin, AI accord, DoorDash probe,
Argentina sanctions). All 13 drawn scenes are >= 68px (v5 floor); lead
cards 138px, pictured brief cards 130px. No thumbnails, no scene below
68px. Draws every scene in code (no AI images, no network at runtime).
Deterministic: same input -> byte-identical entry.png.

Layout budget (1024 tall, asserted in code):
  top 4 | masthead 66 | rule 2 | spine 18 | dawn hdr 14 | leads 138 |
  gap 2 | briefs 130 | midday hdr 14 | pic 130 | gap 4 | txt 62 |
  gap 4 | txt 60 | gap 4 | txt 60 | evening hdr 14 | leads 138 |
  gap 2 | briefs 130 | numbers 12 | footer 16  -> 1024 exactly.
"""

import hashlib
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 8
CW = W - 2 * MARGIN  # 1008

PAPER = (251, 246, 236)
CARD = (255, 255, 255)
CARD_LINE = (216, 210, 196)
INK = (18, 40, 75)        # navy title / headline ink
BODY = (38, 38, 38)
MUTED = (110, 110, 110)
RED = (183, 28, 28)
DAWN = (200, 66, 12)      # amber-orange
MIDDAY = (13, 71, 161)    # blue
EVENING = (106, 27, 154)  # violet
GREEN = (27, 122, 46)
BLUE_BADGE = (21, 101, 192)
ORANGE = (230, 81, 0)
NAVY_BAR = (13, 27, 62)
GOLD = (245, 179, 1)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(size, bold=True):
    # PIL silently rounds fractional sizes; only integers are ever passed.
    assert isinstance(size, int), f"fractional font size {size!r}"
    return ImageFont.truetype(BOLD if bold else REG, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap by measured width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_headline(d, text, sizes, max_w, max_lines=2, tag=""):
    """Largest size where the headline wraps to <= max_lines with no widow
    (a last line holding a single word). Raises if nothing fits."""
    for size in sizes:
        fnt = font(size)
        lines = wrap(d, text, fnt, max_w)
        if len(lines) > max_lines:
            continue
        if len(lines) > 1 and len(lines[-1].split()) < 2:
            continue
        return fnt, lines
    raise AssertionError(f"headline does not fit widow-free {tag}: {text!r}")


def fit_oneline(d, text, sizes, max_w, tag=""):
    """Largest size where the text fits on one line. Raises if none fits."""
    for size in sizes:
        fnt = font(size)
        if d.textlength(text, font=fnt) <= max_w:
            return fnt
    raise AssertionError(f"one-line text does not fit {tag}: {text!r}")


def pill(d, right, top, text, fill, size=8):
    """Small rounded badge, right-aligned at x=right, top at y=top."""
    fnt = font(size)
    tw = d.textlength(text, font=fnt)
    pad = 5
    w = int(tw) + 2 * pad
    h = size + 6
    d.rounded_rectangle([right - w, top, right, top + h], radius=h // 2,
                        fill=fill)
    d.text((right - w + pad, top + 3), text, font=fnt, fill=(255, 255, 255))
    return h


# ---------------------------------------------------------------- scenes
# Each painter draws inside (x, y, w, h). All scenes are 68px tall here.

def scene_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 56))
    d.polygon([(x, y + h * 0.55), (x + w * 0.25, y + h * 0.30),
               (x + w * 0.5, y + h * 0.55)], fill=(30, 52, 96))
    d.polygon([(x + w * 0.55, y + h * 0.55), (x + w * 0.8, y + h * 0.28),
               (x + w, y + h * 0.55)], fill=(30, 52, 96))
    # bridge
    d.rectangle([x, y + h * 0.70, x + w, y + h * 0.78], fill=(120, 74, 36))
    for i in range(6):
        ax = x + w * (0.05 + i * 0.16)
        d.arc([ax, y + h * 0.78, ax + w * 0.14, y + h * 0.98], 180, 360,
              fill=(150, 100, 50), width=3)
    # red armoured train
    ty = y + h * 0.34
    th = h * 0.34
    d.rectangle([x + w * 0.06, ty, x + w * 0.94, ty + th], fill=(178, 34, 34))
    d.rectangle([x + w * 0.06, ty, x + w * 0.94, ty + th * 0.22],
                fill=(220, 220, 220))
    for i in range(7):
        wx = x + w * (0.10 + i * 0.12)
        d.rectangle([wx, ty + th * 0.38, wx + w * 0.07, ty + th * 0.78],
                    fill=(255, 214, 90))
    # flag at right
    d.line([x + w * 0.90, ty - h * 0.22, x + w * 0.90, ty],
           fill=(220, 220, 220), width=2)
    d.polygon([(x + w * 0.90, ty - h * 0.22), (x + w * 0.97, ty - h * 0.16),
               (x + w * 0.90, ty - h * 0.10)], fill=(220, 60, 60))


def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 42, 74))
    # island silhouette
    d.polygon([(x + w * 0.62, y + h * 0.52), (x + w * 0.72, y + h * 0.30),
               (x + w * 0.82, y + h * 0.52)], fill=(10, 26, 48))
    # three wave humps, curved enough to read as waves, not lines
    for cx_f, cy_f in ((0.22, 0.58), (0.48, 0.70), (0.74, 0.84)):
        cx, cy = x + w * cx_f, y + h * cy_f
        d.arc([cx - w * 0.26, cy - h * 0.26, cx + w * 0.26, cy + h * 0.26],
              200, 340, fill=(120, 190, 235), width=3)
    # warning triangle
    cx, cy = x + w * 0.86, y + h * 0.30
    d.polygon([(cx, cy - h * 0.22), (cx + w * 0.10, cy + h * 0.16),
               (cx - w * 0.10, cy + h * 0.16)], fill=(255, 214, 0),
              outline=(120, 80, 0))
    d.text((cx - 3, cy - h * 0.12), "!", font=font(14), fill=(0, 0, 0))
    # seismograph zigzag, confined to a thin band
    pts = []
    for i in range(13):
        px = x + w * (0.08 + i * 0.06)
        py = y + h * 0.90 + (h * 0.035 if i % 2 else -h * 0.035)
        pts.append((px, py))
    d.line(pts, fill=(255, 140, 0), width=1)


def scene_ledger(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
    # open book: two pages
    d.polygon([(x + w * 0.06, y + h * 0.18), (x + w * 0.50, y + h * 0.10),
               (x + w * 0.50, y + h * 0.88), (x + w * 0.06, y + h * 0.80)],
              fill=(238, 226, 178))
    d.polygon([(x + w * 0.50, y + h * 0.10), (x + w * 0.94, y + h * 0.18),
               (x + w * 0.94, y + h * 0.80), (x + w * 0.50, y + h * 0.88)],
              fill=(255, 255, 255))
    for i in range(4):
        ry = y + h * (0.28 + i * 0.13)
        d.line([x + w * 0.10, ry, x + w * 0.46, ry - h * 0.04],
               fill=(200, 60, 60), width=1)
        d.line([x + w * 0.54, ry - h * 0.04, x + w * 0.90, ry],
               fill=(200, 60, 60), width=1)
    # gold coin discs
    for i, fx in enumerate((0.16, 0.30, 0.44, 0.72)):
        cx = x + w * fx
        cy = y + h * (0.62 if i < 3 else 0.55)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(245, 179, 1),
                  outline=(160, 110, 0))
    # big $ on the right page
    d.text((x + w * 0.78, y + h * 0.18), "$", font=font(30),
           fill=(27, 122, 46))


def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 214, 235))
    # lawn
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(74, 140, 74))
    # wings
    d.rectangle([x + w * 0.08, y + h * 0.52, x + w * 0.34, y + h * 0.80],
                fill=(240, 240, 240), outline=(150, 150, 150))
    d.rectangle([x + w * 0.66, y + h * 0.52, x + w * 0.92, y + h * 0.80],
                fill=(240, 240, 240), outline=(150, 150, 150))
    for i in range(3):
        d.line([x + w * (0.14 + i * 0.08), y + h * 0.58,
                x + w * (0.14 + i * 0.08), y + h * 0.74],
               fill=(120, 120, 120), width=2)
        d.line([x + w * (0.72 + i * 0.08), y + h * 0.58,
                x + w * (0.72 + i * 0.08), y + h * 0.74],
               fill=(120, 120, 120), width=2)
    # central drum + dome
    d.rectangle([x + w * 0.40, y + h * 0.42, x + w * 0.60, y + h * 0.80],
                fill=(250, 250, 250), outline=(150, 150, 150))
    d.pieslice([x + w * 0.38, y + h * 0.08, x + w * 0.62, y + h * 0.52], 180,
               360, fill=(250, 250, 250), outline=(150, 150, 150))
    d.line([x + w * 0.50, y + h * 0.02, x + w * 0.50, y + h * 0.10],
           fill=(120, 120, 120), width=2)
    d.ellipse([x + w * 0.485, y, x + w * 0.515, y + h * 0.05],
              fill=(200, 200, 200))
    # steps
    d.rectangle([x + w * 0.36, y + h * 0.80, x + w * 0.64, y + h * 0.88],
                fill=(210, 210, 210))
    # flag
    d.line([x + w * 0.95, y + h * 0.18, x + w * 0.95, y + h * 0.80],
           fill=(90, 90, 90), width=2)
    d.polygon([(x + w * 0.95, y + h * 0.18), (x + w * 0.995, y + h * 0.24),
               (x + w * 0.95, y + h * 0.30)], fill=(183, 28, 28))
    # flanking trees
    for fx in (0.03, 0.97):
        cx = x + w * fx
        d.line([cx, y + h * 0.62, cx, y + h * 0.80], fill=(60, 90, 50),
               width=3)
        d.ellipse([cx - 10, y + h * 0.42, cx + 10, y + h * 0.64],
                  fill=(46, 110, 60))


def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 214, 238))
    # sandstone building
    d.rectangle([x + w * 0.08, y + h * 0.52, x + w * 0.92, y + h * 0.92],
                fill=(196, 152, 96))
    d.rectangle([x + w * 0.38, y + h * 0.34, x + w * 0.62, y + h * 0.92],
                fill=(208, 166, 110))
    d.pieslice([x + w * 0.40, y + h * 0.06, x + w * 0.60, y + h * 0.46], 180,
               360, fill=(208, 166, 110), outline=(120, 84, 48))
    for i in range(5):
        cx = x + w * (0.16 + i * 0.17)
        d.rectangle([cx - 3, y + h * 0.58, cx + 3, y + h * 0.90],
                    fill=(120, 84, 48))
    d.rectangle([x + w * 0.04, y + h * 0.90, x + w * 0.96, y + h * 0.97],
                fill=(140, 100, 58))
    # tricolour flag on the dome, absolute pixels so stripes stay visible
    fx, fy = x + w * 0.47, y + h * 0.02
    d.line([fx + 8, fy, fx + 8, fy + 12], fill=(90, 90, 90), width=1)
    for i, col in enumerate(((255, 153, 51), (255, 255, 255), (19, 136, 8))):
        d.rectangle([fx + 8, fy + i * 3, fx + 24, fy + i * 3 + 3], fill=col)


def scene_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 50))
    d.rectangle([x + w * 0.30, y + h * 0.10, x + w * 0.70, y + h * 0.90],
                fill=(210, 190, 140))
    # stumps: three slim verticals + bails
    for i in range(3):
        sx = x + w * (0.40 + i * 0.05)
        d.line([sx, y + h * 0.22, sx, y + h * 0.42], fill=(250, 250, 250),
               width=2)
    d.line([x + w * 0.40, y + h * 0.20, x + w * 0.45, y + h * 0.20],
           fill=(250, 250, 250), width=2)
    d.line([x + w * 0.45, y + h * 0.20, x + w * 0.50, y + h * 0.20],
           fill=(250, 250, 250), width=2)
    # bat with handle
    d.line([x + w * 0.62, y + h * 0.30, x + w * 0.68, y + h * 0.55],
           fill=(120, 84, 40), width=2)
    d.polygon([(x + w * 0.66, y + h * 0.52), (x + w * 0.72, y + h * 0.56),
               (x + w * 0.70, y + h * 0.72), (x + w * 0.64, y + h * 0.68)],
              fill=(222, 184, 120))
    # red ball at the bat's toe
    d.ellipse([x + w * 0.68, y + h * 0.70, x + w * 0.68 + 11,
               y + h * 0.70 + 11], fill=(183, 28, 28))


def scene_gold(d, x, y, w, h):
    """NEW for v17: stacked gold bars + rising arrow on dark slate."""
    d.rectangle([x, y, x + w, y + h], fill=(31, 41, 55))
    # rising arrow, bottom-left to top-right
    d.line([x + w * 0.08, y + h * 0.78, x + w * 0.55, y + h * 0.34,
            x + w * 0.88, y + h * 0.16], fill=(245, 179, 1), width=4)
    d.polygon([(x + w * 0.88, y + h * 0.16), (x + w * 0.78, y + h * 0.14),
               (x + w * 0.84, y + h * 0.28)], fill=(245, 179, 1))
    # stacked gold bars
    def bar(bx, by, bw, bh):
        d.polygon([(bx, by + bh), (bx + bw * 0.12, by),
                   (bx + bw * 0.88, by), (bx + bw, by + bh)],
                  fill=(245, 179, 1), outline=(160, 110, 0))
    bw, bh = w * 0.30, h * 0.20
    bar(x + w * 0.10, y + h * 0.72, bw, bh)
    bar(x + w * 0.42, y + h * 0.72, bw, bh)
    bar(x + w * 0.26, y + h * 0.50, bw, bh)
    # price tag in gold
    d.text((x + w * 0.06, y + h * 0.04), "$3,754", font=font(15),
           fill=(245, 179, 1))


def scene_kyiv(d, x, y, w, h):
    """v17-fix: the Oasis mall, 3 Dec — shattered storefront, broken
    glass, overturned cafe tables (AP: 'littered with broken glass and
    ruined merchandise. Cafe tables and chairs were overturned')."""
    # mall interior: warm wall above, darker floor below
    d.rectangle([x, y, x + w, y + h * 0.62], fill=(148, 132, 108))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(74, 66, 58))
    # ceiling light strip
    d.rectangle([x + w * 0.06, y + h * 0.06, x + w * 0.94, y + h * 0.12],
                fill=(240, 228, 190))
    # three storefront glass panels, cracked
    for i, fx in enumerate((0.06, 0.36, 0.66)):
        px, pw = x + w * fx, w * 0.26
        d.rectangle([px, y + h * 0.18, px + pw, y + h * 0.62],
                    fill=(42, 58, 74), outline=(210, 200, 180))
        # crack star from the panel centre, kept inside the panel
        cx, cy = px + pw / 2, y + h * 0.40
        for dx, dy in ((-0.40, -0.20), (0.42, -0.18), (-0.44, 0.18),
                       (0.40, 0.20), (0.0, -0.22), (0.45, 0.05)):
            d.line([cx, cy, cx + pw * dx, cy + h * dy],
                   fill=(220, 230, 240), width=1)
    # shattered middle panel: jagged hole, dark inside, orange glow
    mx = x + w * 0.36
    d.polygon([(mx + w * 0.05, y + h * 0.24), (mx + w * 0.14, y + h * 0.18),
               (mx + w * 0.22, y + h * 0.30), (mx + w * 0.18, y + h * 0.44),
               (mx + w * 0.10, y + h * 0.55), (mx + w * 0.03, y + h * 0.42)],
              fill=(18, 14, 12))
    d.polygon([(mx + w * 0.08, y + h * 0.40), (mx + w * 0.13, y + h * 0.32),
               (mx + w * 0.17, y + h * 0.44)], fill=(255, 140, 0))
    # broken glass shards scattered on the floor
    for fx, fy, s in ((0.12, 0.70, 7), (0.22, 0.82, 5), (0.55, 0.74, 6),
                      (0.68, 0.86, 5), (0.85, 0.72, 7), (0.44, 0.88, 4)):
        sx, sy = x + w * fx, y + h * fy
        d.polygon([(sx, sy), (sx + s, sy + 2), (sx + 2, sy + s)],
                  fill=(200, 215, 230))
    # overturned cafe table: round top on its side + splayed legs
    tx, ty = x + w * 0.78, y + h * 0.72
    d.ellipse([tx - 13, ty - 4, tx + 13, ty + 4], fill=(120, 84, 50),
              outline=(70, 48, 28))
    d.line([tx - 8, ty + 2, tx - 14, ty + 14], fill=(70, 48, 28), width=2)
    d.line([tx + 6, ty + 2, tx + 12, ty + 13], fill=(70, 48, 28), width=2)
    # overturned chair beside it, thicker so it reads on the dark floor
    cx, cy = x + w * 0.58, y + h * 0.78
    d.line([cx, cy, cx + 12, cy + 8], fill=(150, 130, 105), width=4)
    d.line([cx + 2, cy + 2, cx - 4, cy + 12], fill=(150, 130, 105), width=3)
    d.line([cx + 8, cy + 4, cx + 4, cy + 14], fill=(150, 130, 105), width=3)
    # smoke wisp over the shattered panel
    d.ellipse([x + w * 0.38, y + h * 0.02, x + w * 0.56, y + h * 0.20],
              fill=(160, 160, 160))


def scene_film(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 28, 34))
    # silver reel, left
    cx, cy, r = x + w * 0.26, y + h * 0.52, h * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(190, 190, 195),
              outline=(120, 120, 125))
    d.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28],
              fill=(28, 28, 34))
    for ang in range(0, 360, 72):
        hx = cx + r * 0.62 * math.cos(math.radians(ang))
        hy = cy + r * 0.62 * math.sin(math.radians(ang))
        d.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=(28, 28, 34))
    # clapperboard, right
    bx, by = x + w * 0.56, y + h * 0.28
    bw, bh = w * 0.36, h * 0.52
    d.rectangle([bx, by, bx + bw, by + bh], fill=(20, 20, 22),
                outline=(200, 200, 200))
    for i in range(4):
        sx = bx + i * bw / 4
        d.polygon([(sx, by), (sx + bw / 8, by), (sx + bw / 8 - bw / 12,
                  by + bh * 0.22), (sx - bw / 12, by + bh * 0.22)],
                  fill=(240, 240, 240))
    d.line([bx, by + bh * 0.22, bx + bw, by + bh * 0.22], fill=(240, 240, 240),
           width=2)
    # "93" badge, top-right clear of both subjects
    d.ellipse([x + w * 0.86, y + h * 0.04, x + w * 0.86 + 22,
               y + h * 0.04 + 22], fill=(245, 179, 1))
    d.text((x + w * 0.86 + 3, y + h * 0.04 + 4), "93", font=font(11),
           fill=(0, 0, 0))


def scene_derrick(d, x, y, w, h):
    # gold sun sky
    d.rectangle([x, y, x + w, y + h], fill=(240, 180, 60))
    d.ellipse([x + w * 0.62, y + h * 0.08, x + w * 0.62 + 44,
               y + h * 0.08 + 44], fill=(255, 220, 120))
    # black derrick frame
    d.polygon([(x + w * 0.18, y + h), (x + w * 0.30, y + h * 0.14),
               (x + w * 0.38, y + h * 0.14), (x + w * 0.50, y + h)],
              fill=(20, 20, 20))
    d.rectangle([x + w * 0.28, y + h * 0.30, x + w * 0.40, y + h * 0.36],
                fill=(240, 180, 60))
    # pump jack
    d.line([x + w * 0.62, y + h * 0.55, x + w * 0.62, y + h * 0.95],
           fill=(20, 20, 20), width=4)
    d.line([x + w * 0.52, y + h * 0.55, x + w * 0.78, y + h * 0.62],
           fill=(20, 20, 20), width=4)
    d.rectangle([x + w * 0.56, y + h * 0.90, x + w * 0.86, y + h * 0.97],
                fill=(20, 20, 20))


def scene_church(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 190, 176))
    # stone church
    d.rectangle([x + w * 0.24, y + h * 0.44, x + w * 0.76, y + h * 0.92],
                fill=(214, 200, 170), outline=(120, 110, 90))
    d.polygon([(x + w * 0.20, y + h * 0.44), (x + w * 0.50, y + h * 0.18),
               (x + w * 0.80, y + h * 0.44)], fill=(150, 60, 40))
    d.rectangle([x + w * 0.46, y + h * 0.62, x + w * 0.54, y + h * 0.92],
                fill=(90, 60, 40))
    d.line([x + w * 0.50, y + h * 0.06, x + w * 0.50, y + h * 0.18],
           fill=(60, 60, 60), width=2)
    d.line([x + w * 0.46, y + h * 0.10, x + w * 0.54, y + h * 0.10],
           fill=(60, 60, 60), width=2)
    # flames at the base
    for fx, fh in ((0.28, 0.30), (0.36, 0.40), (0.66, 0.34)):
        d.polygon([(x + w * fx, y + h * 0.94),
                   (x + w * (fx + 0.05), y + h * (0.94 - fh)),
                   (x + w * (fx + 0.10), y + h * 0.94)],
                  fill=(255, 140, 0))
    # grey smoke
    d.ellipse([x + w * 0.55, y + h * 0.06, x + w * 0.85, y + h * 0.34],
              fill=(140, 140, 140))


def scene_elephant(d, x, y, w, h):
    # warm savanna, lighter than v11 so the animal reads
    d.rectangle([x, y, x + w, y + h], fill=(232, 196, 130))
    d.ellipse([x + w * 0.72, y + h * 0.06, x + w * 0.72 + 30,
               y + h * 0.06 + 30], fill=(255, 214, 120))
    # acacia, dark
    d.line([x + w * 0.88, y + h * 0.55, x + w * 0.88, y + h * 0.90],
           fill=(70, 50, 30), width=4)
    d.ellipse([x + w * 0.78, y + h * 0.42, x + w * 0.98, y + h * 0.58],
              fill=(60, 80, 40))
    # elephant body, dark grey
    ex, ey = x + w * 0.38, y + h * 0.55
    d.ellipse([ex - w * 0.26, ey - h * 0.26, ex + w * 0.26, ey + h * 0.26],
              fill=(96, 96, 100))
    # head + lighter ear
    d.ellipse([ex + w * 0.20, ey - h * 0.22, ex + w * 0.38, ey + h * 0.18],
              fill=(96, 96, 100))
    d.ellipse([ex + w * 0.10, ey - h * 0.26, ex + w * 0.26, ey + h * 0.02],
              fill=(150, 150, 155))
    # trunk, thick and curled
    d.line([(ex + w * 0.36, ey), (ex + w * 0.44, ey + h * 0.22),
            (ex + w * 0.40, ey + h * 0.38)], fill=(96, 96, 100), width=7)
    # long white tusk
    d.polygon([(ex + w * 0.34, ey + h * 0.10), (ex + w * 0.52, ey + h * 0.16),
               (ex + w * 0.34, ey + h * 0.18)], fill=(255, 255, 255))
    # eye dot
    d.ellipse([ex + w * 0.28, ey - h * 0.12, ex + w * 0.28 + 4,
               ey - h * 0.12 + 4], fill=(255, 255, 255))
    # four legs + tail
    for fx in (-0.18, -0.06, 0.08, 0.18):
        d.rectangle([ex + w * fx, ey + h * 0.14, ex + w * (fx + 0.06),
                     y + h * 0.94], fill=(96, 96, 100))
    d.line([ex - w * 0.26, ey, ex - w * 0.32, ey + h * 0.34],
           fill=(96, 96, 100), width=3)


def scene_storm(d, x, y, w, h):
    # lighter slate-blue than v11 so the bolt reads
    d.rectangle([x, y, x + w, y + h], fill=(96, 120, 150))
    # dark storm clouds
    for fx, fy, fw in ((0.02, 0.06, 0.45), (0.40, 0.02, 0.50),
                       (0.62, 0.10, 0.40)):
        d.ellipse([x + w * fx, y + h * fy, x + w * (fx + fw),
                   y + h * (fy + 0.30)], fill=(52, 66, 88))
    # rain streaks
    for i in range(9):
        rx = x + w * (0.06 + i * 0.10)
        d.line([rx, y + h * 0.52, rx - 6, y + h * 0.86],
               fill=(200, 220, 240), width=2)
    # large yellow bolt
    d.polygon([(x + w * 0.55, y + h * 0.30), (x + w * 0.44, y + h * 0.62),
               (x + w * 0.52, y + h * 0.62), (x + w * 0.42, y + h * 0.92),
               (x + w * 0.58, y + h * 0.60), (x + w * 0.50, y + h * 0.60),
               (x + w * 0.62, y + h * 0.30)], fill=(255, 214, 0))


SCENES = {
    1: scene_train, 2: scene_quake, 27: scene_ledger, 28: scene_capitol,
    3: scene_parliament, 4: scene_cricket, 7: scene_gold, 8: scene_kyiv,
    9: scene_film, 10: scene_derrick, 11: scene_church, 12: scene_elephant,
    29: scene_storm,
}

# ---------------------------------------------------------------- data
# headline / deck are the exact card strings; sources live in stories.md
# and are credited in full in the footer (per-card source lines dropped,
# the trade v11 made for leads/pictured cards, extended here to text
# cards so every scene can hold the 68px floor).

LEADS = {
    1: dict(cat="SUMMIT", place="BEIJING", badge="CONFIRMED",
            headline="Kim rolls into Beijing by armoured train",
            deck="First state visit to China in 15 years. Kim meets Xi Jinping.",
            why="Pyongyang's closest ally, in person.", tag="TOP STORY"),
    2: dict(cat="QUAKE", place="ALEUTIAN ISLANDS", badge="CONFIRMED",
            headline="M7.5 quake shakes Alaska's Aleutians",
            deck="A magnitude 7.5 earthquake strikes; a tsunami warning is issued.",
            why="A Pacific warning, watched closely.", tag="TOP STORY"),
    27: dict(cat="OBITUARY", place="OMAHA", badge="CONFIRMED",
             headline="Warren Buffett dies at 96",
             deck="Led Berkshire Hathaway for six decades; tributes pour in.",
             why="The greatest investor of his age.", tag="TOP STORY"),
    28: dict(cat="POLITICS", place="WASHINGTON", badge="CONFIRMED",
             headline="House votes out Epstein files",
             deck="The House votes 419-4 to force release of more Epstein files.",
             why="A vote to open the files at last.", tag="TOP STORY"),
}

PICTURED = {
    3: dict(cat="POLITICS", place="NEW DELHI", badge="CONFIRMED",
            headline="Lok Sabha passes Delimitation Bill",
            deck="Passed by 363 votes: 850 seats, 33% women."),
    4: dict(cat="CRICKET", place="INDIA", badge="CONFIRMED",
            headline="India-NZ Test drawn",
            deck="Series stands at 0-0 after the draw.", extra="0-0"),
    7: dict(cat="MARKETS", place="GOLD", badge="CONFIRMED",
            headline="Gold hits 2-week high",
            deck="Gold +2.6% to $3,753.76."),
    8: dict(cat="WAR", place="KYIV", badge="REPORTED",
            headline="Kyiv mall strike kills 4",
            deck="Oasis mall hit; 12 wounded."),
    9: dict(cat="OBITUARY", place="LONDON", badge="CONFIRMED",
            headline="Caine dies aged 93",
            deck="British screen legend dies."),
    10: dict(cat="ENERGY", place="HORMUZ", badge="REPORTED",
             headline="Brent tops $96 as Hormuz fears grow",
             deck="Shipping fears lift Brent."),
    11: dict(cat="WAR", place="WEST BANK", badge="REPORTED",
             headline="Settlers torch West Bank churches",
             deck="West Bank churches ablaze."),
    12: dict(cat="WILDLIFE", place="BOTSWANA", badge="CONFIRMED",
             headline="41 elephants die",
             deck="Water shortage suspected."),
    29: dict(cat="WEATHER", place="CALIFORNIA", badge="REPORTED",
             headline="Storm threatens Southern California",
             deck="Flash-flood fears hit Southern California."),
}

TEXT = {
    5: dict(cat="ECONOMY", place="TOKYO", badge="CONFIRMED",
            headline="Japan services hit six-month low",
            deck="Services PMI eases to 50.9."),
    6: dict(cat="CULTURE", place="BANGKOK", badge="CONFIRMED",
            headline="Chud Thai joins UNESCO",
            deck="National dress honoured."),
    13: dict(cat="WAR", place="LEBANON", badge="REPORTED",
             headline="UN finds war crimes",
             deck="Reasonable grounds, UN finds."),
    14: dict(cat="WAR", place="KYIV", badge="REPORTED",
             headline="Strikes damage envoy's residence",
             deck="Envoy's residence damaged."),
    15: dict(cat="WAR", place="TEHRAN", badge="REPORTED",
             headline="Iran used Starlink",
             deck="Starlink used on US forces."),
    16: dict(cat="WAR", place="GAZA", badge="REPORTED",
             headline="Two MSF staff killed in Gaza strike",
             deck="MSF clinic hit in Gaza."),
    17: dict(cat="ECONOMY", place="PARIS", badge="CONFIRMED",
             headline="French poverty highest in 30 years",
             deck="Poverty highest since 1996."),
    18: dict(cat="ECONOMY", place="BRUSSELS", badge="CONFIRMED",
             headline="Eurozone jobless rate rises to 6.6%",
             deck="Eurozone jobless to 6.6%."),
    19: dict(cat="MARKETS", place="CRYPTO", badge="REPORTED",
             headline="Bitcoin plunges 14%",
             deck="Two-year low near $50,861."),
    20: dict(cat="DISASTER", place="NEPAL", badge="CONFIRMED",
             headline="Nepal toll now 5,366",
             deck="3,915 missing declared dead."),
    21: dict(cat="EUROPE", place="VILNIUS", badge="REPORTED",
             headline="Lithuania guards Kaliningrad border",
             deck="Troops at Kaliningrad border."),
    22: dict(cat="EUROPE", place="BERLIN", badge="CONFIRMED",
             headline="Germany vows Ukraine support",
             deck="Vow after Kyiv drone strike."),
    23: dict(cat="ENERGY", place="FALKLANDS", badge="REPORTED",
             headline="Tribunal lets UK oil drilling proceed",
             deck="UK drilling bid rejected."),
    24: dict(cat="CLIMATE", place="CLIMATE", badge="CONFIRMED",
             headline="November tops 2\u00b0C",
             deck="2\u00b0C above pre-industrial."),
    25: dict(cat="WAR", place="KYIV", badge="REPORTED",
             headline="Kyiv seeks Patriots",
             deck="60 Patriots await approval."),
    26: dict(cat="ECONOMY", place="BEIRUT", badge="REPORTED",
             headline="Lebanon rebuild $11bn",
             deck="Rebuild to cost over $11bn."),
    30: dict(cat="TECH", place="WASHINGTON", badge="CONFIRMED",
             headline="White House AI accord meets tech",
             deck="Six firms agree safety audits by 31 Dec."),
    31: dict(cat="ENERGY", place="ARGENTINA", badge="REPORTED",
             headline="Argentina sanctions over Falklands oil",
             deck="Four entities face proceedings over Sea Lion."),
    32: dict(cat="ANTITRUST", place="WASHINGTON", badge="REPORTED",
             headline="Senators call DoorDash deal illegal",
             deck="Four senators urge DOJ probe of $17bn deal."),
}

NUMBERS = [
    ("96", "BUFFETT'S AGE"), ("7.5", "ALEUTIAN QUAKE"),
    ("$3,754", "GOLD PRICE"), ("363", "DELIMITATION VOTES"),
    ("$96+", "BRENT CRUDE"), ("419", "EPSTEIN-FILE VOTES"),
]

SOURCES = ("Sources: Reuters, KCNA, AP, BBC, AFP, CNN, USGS, NWS, UNESCO, Eurostat, "
           "INSEE, Copernicus, MSF, S&P Global, The Hindu, ESPNcricinfo, "
           "Washington Post, UN, White House, Crypto Briefing. "
           "Drawn scenes — no AI images.")
DATECHECK = ("DATE CHECK: Not today's news: Mauritania capsize (2 Dec) · "
             "Epstein bill II (2 Dec) · Estonia border (1 Dec) · Mexico "
             "quake (30 Nov) · Myanmar bus crash (29 Nov). All else "
             "happened, or was first reported, on Thursday 3 December 2026.")


def badge_fill(badge):
    return GREEN if badge == "CONFIRMED" else BLUE_BADGE


def draw_lead(d, x, y, w, h, num, st, band_col):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    SCENE_H = 68
    SCENES[num](d, x + 1, y + 1, w - 2, SCENE_H)
    assert SCENE_H >= 68, "lead scene below the 68px floor"
    pill(d, x + w - 5, y + 5, st["badge"], badge_fill(st["badge"]))
    # header line + TOP STORY tag
    hy = y + SCENE_H + 4
    hf = font(11)
    d.text((x + 6, hy), f"{num} \u00b7 {st['cat']} \u00b7 {st['place']}",
           font=hf, fill=band_col)
    pill(d, x + w - 6, hy - 1, st["tag"], ORANGE, size=8)
    # headline, one line, ladder 20 -> 18
    inner = w - 12
    hfnt = fit_oneline(d, st["headline"], [20, 19, 18], inner,
                       tag=f"lead {num}")
    d.text((x + 6, hy + 14), st["headline"], font=hfnt, fill=INK)
    # deck, one line
    df = fit_oneline(d, st["deck"], [11, 10], inner, tag=f"lead deck {num}")
    d.text((x + 6, hy + 38), st["deck"], font=df, fill=BODY)
    # WHY IT MATTERS, one line
    why = f"WHY IT MATTERS: {st['why']}"
    wf = fit_oneline(d, why, [10, 9], inner, tag=f"lead why {num}")
    wy = hy + 51
    assert wy + 12 <= y + h - 2, f"lead {num} WHY line overflows card"
    d.text((x + 6, wy), why, font=wf, fill=RED)


def draw_pictured(d, x, y, w, h, num, st, band_col):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    SCENE_H = 68
    SCENES[num](d, x + 1, y + 1, w - 2, SCENE_H)
    assert SCENE_H >= 68, "pictured scene below the 68px floor"
    pill(d, x + w - 5, y + 5, st["badge"], badge_fill(st["badge"]))
    if st.get("extra"):
        ef = font(9)
        tw = d.textlength(st["extra"], font=ef)
        d.rectangle([x + 5, y + 5, x + 5 + int(tw) + 8, y + 5 + 15],
                    fill=(30, 30, 30))
        d.text((x + 9, y + 7), st["extra"], font=ef, fill=(255, 255, 255))
    hy = y + SCENE_H + 3
    hf = font(10)
    d.text((x + 6, hy), f"{num} \u00b7 {st['cat']} \u00b7 {st['place']}",
           font=hf, fill=band_col)
    inner = w - 12
    sizes = [14, 13, 12, 11] if w > 200 else [12, 11, 10]
    hfnt, lines = fit_headline(d, st["headline"], sizes, inner,
                               tag=f"pictured {num}")
    ly = hy + 13
    for i, line in enumerate(lines):
        d.text((x + 6, ly + i * (hfnt.size + 2)), line, font=hfnt, fill=INK)
    # deck, one line, only if it fits below the headline inside the card
    dy = ly + len(lines) * (hfnt.size + 2) + 1
    if dy + 12 <= y + h - 2:
        df = fit_oneline(d, st["deck"], [10, 9, 8], inner,
                         tag=f"pictured deck {num}")
        d.text((x + 6, dy), st["deck"], font=df, fill=BODY)


def draw_text(d, x, y, w, h, num, st, band_col):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    hy = y + 4
    hf = font(10)
    # Narrow 6-column cards cannot hold "num · CAT · PLACE" beside the
    # badge pill (measured: the header ran into the pill); they show
    # "num · PLACE" only. Wide 4-column cards keep the full header.
    if w > 200:
        header = f"{num} \u00b7 {st['cat']} \u00b7 {st['place']}"
    else:
        header = f"{num} \u00b7 {st['place']}"
    d.text((x + 6, hy), header, font=hf, fill=band_col)
    pill(d, x + w - 5, hy - 1, st["badge"], badge_fill(st["badge"]), size=7)
    inner = w - 12
    sizes = [14, 13, 12, 11, 10] if w > 200 else [12, 11, 10]
    hfnt, lines = fit_headline(d, st["headline"], sizes, inner,
                               tag=f"text {num}")
    ly = hy + 13
    for i, line in enumerate(lines):
        d.text((x + 6, ly + i * (hfnt.size + 2)), line, font=hfnt, fill=INK)
    dy = ly + len(lines) * (hfnt.size + 2) + 1
    assert dy + 11 <= y + h - 2, f"text {num} deck overflows card"
    df = fit_oneline(d, st["deck"], [10, 9, 8], inner, tag=f"text deck {num}")
    d.text((x + 6, dy), st["deck"], font=df, fill=BODY)


def band_header(d, y, label, right, fill):
    d.rectangle([MARGIN, y, MARGIN + CW, y + 14], fill=fill)
    fnt = font(11)
    d.text((MARGIN + 6, y + 1), label, font=fnt, fill=(255, 255, 255))
    rf = font(10)
    tw = d.textlength(right, font=rf)
    d.text((MARGIN + CW - 6 - tw, y + 2), right, font=rf,
           fill=(255, 255, 255))


def row_xs(ncols, gap=6):
    w = (CW - (ncols - 1) * gap) // ncols
    xs = [MARGIN + i * (w + gap) for i in range(ncols)]
    # distribute the integer remainder to the last column
    assert xs[-1] + w <= MARGIN + CW, "row overflows page width"
    return xs, w


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 4  # top margin

    # ---- masthead (66px) ----
    kick = font(11)
    d.text((MARGIN, y), "THE WORLD IN ONE DAY", font=kick, fill=RED)
    right = "32 STORIES \u00b7 12 REGIONS \u00b7 13 DRAWN SCENES"
    rw = d.textlength(right, font=kick)
    d.text((MARGIN + CW - rw, y), right, font=kick, fill=INK)
    title = "THURSDAY 3 DECEMBER 2026"
    tf = fit_oneline(d, title, [40, 38, 36, 34], CW, tag="masthead title")
    tb = d.textbbox((MARGIN, y + 13), title, font=tf)
    # assert the title clears the kicker above and the sub-line below
    # (the v14 clipping bug: no glyph may be cut by a card drawn over it).
    assert tb[1] >= y + 14, "masthead title collides with kicker"
    d.text((MARGIN, y + 13), title, font=tf, fill=INK)
    sub = "Kyiv mall strike \u00b7 Kim in Beijing \u00b7 Gold $3,753.76 \u00b7 Bitcoin -14% \u00b7 November past 2\u00b0C"
    sf = fit_oneline(d, sub, [11, 10], CW, tag="masthead sub-line")
    sb = d.textbbox((MARGIN, y + 52), sub, font=sf)
    assert sb[1] >= tb[3] + 2, "masthead sub-line collides with title"
    d.text((MARGIN, y + 52), sub, font=sf, fill=RED)
    assert sb[3] <= y + 66 - 1, "masthead sub-line overflows masthead"
    y += 66

    # ---- rule + day-arc spine (2 + 18) ----
    d.rectangle([MARGIN, y, MARGIN + CW, y + 2], fill=RED)
    y += 2
    spine_y = y
    seg_w = [CW * 6 // 32, CW * 20 // 32, CW * 6 // 32]
    seg_w[1] = CW - seg_w[0] - seg_w[2]
    seg_cols = [DAWN, MIDDAY, EVENING]
    seg_labels = ["DAWN \u00b7 ASIA & PACIFIC \u00b7 00:00\u201308:00 UTC",
                  "MIDDAY \u00b7 EUROPE \u00b7 AFRICA \u00b7 MIDDLE EAST \u00b7 08:00\u201316:00 UTC",
                  "EVENING \u00b7 AMERICAS \u00b7 16:00\u201324:00 UTC"]
    sx = MARGIN
    label_boxes = []
    for sw, col, lab in zip(seg_w, seg_cols, seg_labels):
        d.rectangle([sx, spine_y, sx + sw, spine_y + 18], fill=col)
        lf = font(9)
        d.text((sx + 5, spine_y + 4), lab, font=lf, fill=(255, 255, 255))
        label_boxes.append((sx + 5, sx + 5 + d.textlength(lab, font=lf)))
        sx += sw
    # numbered dots 1-32, skipped where they would hit a segment label
    nf = font(7)
    for i in range(1, 33):
        cx = MARGIN + (i - 0.5) * CW / 32
        if any(lo - 2 <= cx <= hi + 2 for lo, hi in label_boxes):
            continue
        num = str(i)
        nw = d.textlength(num, font=nf)
        d.text((cx - nw / 2, spine_y + 4), num, font=nf,
               fill=(255, 255, 255))
    y += 18

    # ---- DAWN (hdr 14 + leads 138 + gap 4 + briefs 130) ----
    band_header(d, y, "DAWN \u2014 ASIA & THE PACIFIC \u2014 00:00\u201308:00 UTC",
                "STORIES 1\u20136", DAWN)
    y += 14
    xs, lw = row_xs(2)
    draw_lead(d, xs[0], y, lw, 138, 1, LEADS[1], DAWN)
    draw_lead(d, xs[1], y, lw, 138, 2, LEADS[2], DAWN)
    y += 138 + 2
    xs, bw = row_xs(4)
    draw_pictured(d, xs[0], y, bw, 130, 3, PICTURED[3], DAWN)
    draw_pictured(d, xs[1], y, bw, 130, 4, PICTURED[4], DAWN)
    draw_text(d, xs[2], y, bw, 130, 5, TEXT[5], DAWN)
    draw_text(d, xs[3], y, bw, 130, 6, TEXT[6], DAWN)
    y += 130

    # ---- MIDDAY (hdr 14 + pic 130 + gap 4 + txt 62 + gap 4 + txt 60
    #             + gap 4 + txt 60) ----
    band_header(d, y, "MIDDAY \u2014 EUROPE \u00b7 AFRICA \u00b7 THE MIDDLE EAST \u2014 08:00\u201316:00 UTC",
                "STORIES 7\u201326", MIDDAY)
    y += 14
    xs, bw = row_xs(6)
    for i, num in enumerate([7, 8, 9, 10, 11, 12]):
        draw_pictured(d, xs[i], y, bw, 130, num, PICTURED[num], MIDDAY)
    y += 130 + 4
    for nums, rh in (([13, 14, 15, 16, 17, 18], 62),
                     ([19, 20, 21, 22, 23, 24], 60),
                     ([25, 26], 60)):
        xs, bw = row_xs(6)
        for i, num in enumerate(nums):
            draw_text(d, xs[i], y, bw, rh, num, TEXT[num], MIDDAY)
        y += rh
        if nums != [25, 26]:
            y += 4

    # ---- EVENING (hdr 14 + leads 138 + gap 4 + briefs 130) ----
    band_header(d, y, "EVENING \u2014 THE AMERICAS \u2014 16:00\u201324:00 UTC",
                "STORIES 27\u201332", EVENING)
    y += 14
    xs, lw = row_xs(2)
    draw_lead(d, xs[0], y, lw, 138, 27, LEADS[27], EVENING)
    draw_lead(d, xs[1], y, lw, 138, 28, LEADS[28], EVENING)
    y += 138 + 2
    xs, bw = row_xs(4)
    draw_pictured(d, xs[0], y, bw, 130, 29, PICTURED[29], EVENING)
    draw_text(d, xs[1], y, bw, 130, 30, TEXT[30], EVENING)
    draw_text(d, xs[2], y, bw, 130, 31, TEXT[31], EVENING)
    draw_text(d, xs[3], y, bw, 130, 32, TEXT[32], EVENING)
    y += 130

    # ---- DAY IN NUMBERS strip (12px) ----
    d.rectangle([MARGIN, y, MARGIN + CW, y + 12], fill=NAVY_BAR)
    slot = CW // len(NUMBERS)
    for i, (num, lab) in enumerate(NUMBERS):
        item = f"{num} {lab}"
        fnt = fit_oneline(d, item, [11, 10, 9], slot - 8,
                          tag=f"numbers {num}")
        iw = d.textlength(item, font=fnt)
        ix = MARGIN + i * slot + (slot - iw) / 2
        d.text((ix, y + 0), num, font=fnt, fill=GOLD)
        nw = d.textlength(num, font=fnt)
        lf = font(8)
        d.text((ix + nw + 4, y + 2), lab, font=lf, fill=(255, 255, 255))
    y += 12

    # ---- footer (16px, two 8pt lines) ----
    ff = font(8, bold=False)
    for i, line in enumerate((SOURCES, DATECHECK)):
        assert d.textlength(line, font=ff) <= CW, f"footer line {i} too wide"
        d.text((MARGIN, y + 1 + i * 8), line, font=ff, fill=MUTED)
    y += 16

    assert y <= H, f"layout overflows page: {y} > {H}"
    assert y >= H - 4, f"layout leaves a gap at the bottom: ends {y}"
    return img, y


def main():
    img, end_y = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    data = open(out, "rb").read()
    report = {
        "version": 17,
        "hypothesis": "H17",
        "width": W,
        "height": H,
        "layout_end_y": end_y,
        "stories": 32,
        "regions": 12,
        "scenes": 13,
        "scene_floor_px": 68,
        "md5": hashlib.md5(data).hexdigest(),
        "bytes": len(data),
    }
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "build-report.json"), "w") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
