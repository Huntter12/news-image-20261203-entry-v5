#!/usr/bin/env python3
"""news-image-20261203 v18 — "The World in One Day" front-page renderer.

H19: surgical refinement of v18 (no redesign): daylight exterior for
the Kyiv mall lead, bigger bars + bolder 2C line + thicker thermometer
for the climate lead, daylight scene for the Kim train card. All other
cards, words, grid and story pool identical to v18.
29 stories = 13 pictured + 16 brief (3 weakest of the 32-pool dropped).
5 of the 13 pictured cards are honest data charts/diagrams built only
from verified numbers in stories.md. All 13 scenes drawn in code
(no AI images, no network at runtime). Deterministic: same input ->
byte-identical entry.png.

Layout budget (1024 tall, asserted in code):
  top 4 | masthead 104 | gap 4 | numbers 56 | gap 4 | leads 186 |
  gap 4 | medium row 1 172 | gap 4 | medium row 2 172 | gap 4 |
  map+briefs 228 | gap 4 | excluded 28 | gap 4 | footer 42 |
  bottom 4 -> 1024 exactly.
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
    """v19: daylight scene — the night version read as a dark smudge next
    to #1's bright cards. Light-blue sky, green hills, tan arched
    bridge, larger red armoured train with white roof + lit windows."""
    # daylight sky + clouds
    d.rectangle([x, y, x + w, y + h], fill=(165, 205, 235))
    d.ellipse([x + w * 0.06, y + h * 0.06, x + w * 0.22, y + h * 0.18],
              fill=(240, 248, 255))
    d.ellipse([x + w * 0.70, y + h * 0.02, x + w * 0.86, y + h * 0.14],
              fill=(240, 248, 255))
    # green hills behind the bridge
    d.polygon([(x, y + h * 0.55), (x + w * 0.25, y + h * 0.30),
               (x + w * 0.5, y + h * 0.55)], fill=(110, 170, 110))
    d.polygon([(x + w * 0.55, y + h * 0.55), (x + w * 0.8, y + h * 0.28),
               (x + w, y + h * 0.55)], fill=(90, 150, 95))
    # bridge deck + arches, lighter tan than v18
    d.rectangle([x, y + h * 0.70, x + w, y + h * 0.78], fill=(176, 128, 74))
    for i in range(6):
        ax = x + w * (0.05 + i * 0.16)
        d.arc([ax, y + h * 0.78, ax + w * 0.14, y + h * 0.98], 180, 360,
              fill=(140, 96, 52), width=3)
    # red armoured train, larger + brighter than v18
    ty = y + h * 0.30
    th = h * 0.38
    d.rectangle([x + w * 0.04, ty, x + w * 0.96, ty + th], fill=(196, 32, 32))
    d.rectangle([x + w * 0.04, ty, x + w * 0.96, ty + th * 0.22],
                fill=(245, 245, 245))
    for i in range(7):
        wx = x + w * (0.08 + i * 0.125)
        d.rectangle([wx, ty + th * 0.38, wx + w * 0.075, ty + th * 0.82],
                    fill=(255, 214, 90))
    # dark wheels under the body
    for i in range(5):
        wx = x + w * (0.12 + i * 0.18)
        d.ellipse([wx - 4, ty + th - 2, wx + 4, ty + th + 6],
                  fill=(30, 30, 30))
    # small red flag on a pole at the centre of the roof (clear of the
    # number circle top-left and the pill top-right)
    d.line([x + w * 0.50, ty - h * 0.20, x + w * 0.50, ty],
           fill=(240, 240, 240), width=2)
    d.polygon([(x + w * 0.50, ty - h * 0.20), (x + w * 0.58, ty - h * 0.14),
               (x + w * 0.50, ty - h * 0.08)], fill=(220, 60, 60))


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
    """v19: the Oasis mall as a daylight EXTERIOR — v18's dim interior
    (brown walls, dark floor) read muddy and flat at full-page size,
    while #1's lead 1 wins with bright sky, white building, big
    fireball and smoke. Same verified facts: three-storey Oasis mall,
    Obolon; 4 killed, 12 wounded. Editorial artwork, no words changed."""
    # pale-blue daylight sky + sun glare at right
    d.rectangle([x, y, x + w, y + h], fill=(178, 214, 235))
    d.ellipse([x + w * 0.86, y + h * 0.02, x + w * 0.86 + 26,
               y + h * 0.02 + 26], fill=(255, 236, 170))
    # white three-storey mall facade with a blue window grid
    d.rectangle([x + w * 0.06, y + h * 0.30, x + w * 0.94, y + h * 0.92],
                fill=(245, 245, 240), outline=(150, 150, 150))
    d.rectangle([x + w * 0.06, y + h * 0.30, x + w * 0.94, y + h * 0.38],
                fill=(210, 210, 205))
    for row in range(3):
        wy = y + h * (0.44 + row * 0.15)
        for i in range(8):
            wx = x + w * (0.10 + i * 0.105)
            d.rectangle([wx, wy, wx + w * 0.07, wy + h * 0.09],
                        fill=(90, 130, 170))
    # struck bay, centre-right: shattered dark opening + fireball
    bx0, bx1 = x + w * 0.56, x + w * 0.74
    d.rectangle([bx0, y + h * 0.44, bx1, y + h * 0.92], fill=(24, 18, 16))
    # fireball: layered orange/yellow discs bursting from the bay
    fx, fy = x + w * 0.65, y + h * 0.62
    d.ellipse([fx - 22, fy - 16, fx + 22, fy + 16], fill=(255, 110, 0))
    d.ellipse([fx - 14, fy - 11, fx + 14, fy + 11], fill=(255, 170, 40))
    d.ellipse([fx - 7, fy - 6, fx + 7, fy + 6], fill=(255, 226, 120))
    # flame tongues above the bay
    for dx, fh in ((-14, 0.16), (0, 0.24), (14, 0.14)):
        d.polygon([(fx + dx - 5, fy - 12), (fx + dx, fy - 12 - h * fh),
                   (fx + dx + 5, fy - 12)], fill=(255, 140, 0))
    # grey smoke plume rising from the roof, drifting right
    d.ellipse([x + w * 0.58, y + h * 0.02, x + w * 0.74, y + h * 0.20],
              fill=(120, 120, 125))
    d.ellipse([x + w * 0.68, y - h * 0.04, x + w * 0.84, y + h * 0.14],
              fill=(150, 150, 155))
    d.ellipse([x + w * 0.76, y + h * 0.08, x + w * 0.90, y + h * 0.24],
              fill=(120, 120, 125))
    # pavement + red fire engine, bottom-left (clear of the pill)
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(120, 118, 112))
    ex, ey = x + w * 0.10, y + h * 0.80
    d.rectangle([ex, ey, ex + w * 0.20, ey + h * 0.12], fill=(196, 32, 32))
    d.rectangle([ex + w * 0.14, ey - h * 0.06, ex + w * 0.20,
                 ey + h * 0.12], fill=(220, 60, 60))
    d.rectangle([ex + w * 0.155, ey - h * 0.03, ex + w * 0.185,
                 ey + h * 0.02], fill=(180, 220, 240))
    for wx in (0.03, 0.15):
        cx = ex + w * wx
        d.ellipse([cx - 4, ey + h * 0.10, cx + 4, ey + h * 0.10 + 8],
                  fill=(20, 20, 20))
    # debris shards on the pavement
    for fx2, fy2, s in ((0.42, 0.94, 5), (0.50, 0.96, 4), (0.84, 0.95, 5)):
        sx, sy = x + w * fx2, y + h * fy2
        d.polygon([(sx, sy), (sx + s, sy + 2), (sx + 2, sy + s)],
                  fill=(200, 205, 215))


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

# ---------------------------------------------------------------- v18 data
# H18: broadsheet rebuild in #1's SYSTEM (structure, not copy). No
# day-timeline spine. 29 stories = 13 pictured + 16 brief. All words
# ours, from the verified pool in stories.md (v18 date table verifies
# +2.05C and 550 -> 850). Numbers on the page match stories.md exactly.

SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF_REG = os.path.join(FONT_DIR, "DejaVuSerif.ttf")


def sfont(size, bold=True):
    assert isinstance(size, int), f"fractional font size {size!r}"
    return ImageFont.truetype(SERIF if bold else SERIF_REG, size)


def fit_headline_s(d, text, sizes, max_w, max_lines=2, tag=""):
    """Serif headline: largest size wrapping to <= max_lines, no widow."""
    for size in sizes:
        fnt = sfont(size)
        lines = wrap(d, text, fnt, max_w)
        if len(lines) > max_lines:
            continue
        if len(lines) > 1 and len(lines[-1].split()) < 2:
            continue
        return fnt, lines
    raise AssertionError(f"serif headline does not fit widow-free {tag}: "
                         f"{text!r}")


def badge_fill(badge):
    if badge == "CONFIRMED":
        return GREEN
    if badge == "OFFICIAL":
        return BLUE_BADGE
    return ORANGE  # REPORTED


def num_circle(d, cx, cy, num, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=INK, width=2)
    fnt = font(11)
    tw = d.textlength(str(num), font=fnt)
    d.text((cx - tw / 2, cy - 8), str(num), font=fnt, fill=INK)


# ---------------------------------------------------------------- v18 charts
# Honest diagrams only: every number plotted is a verified number from
# stories.md. No invented series, no unlabeled axes.

def chart_climate(d, x, y, w, h):
    """Lead 2: measured bars against the 1.5C and 2C threshold lines, plus
    a thermometer. Grey = previous monthly record, Dec 2023 (1.77C);
    red = November 2026 (2.05C). Both verified (Le Monde / Sci. Am.).
    v19: bars ~2x wider than v18, bigger labels, thicker thermometer
    with tick marks, and the 2C line drawn solid red — v18's thin bars
    floated in an empty navy field next to #1's full-panel chart."""
    d.rectangle([x, y, x + w, y + h], fill=(13, 27, 62))
    top, base = y + 10, y + h - 12
    scale = (base - top) / 2.6  # 0 .. 2.6C maps to the chart height
    # Paris 1.5C threshold, dashed grey
    ly = base - 1.5 * scale
    for sx in range(int(x + w * 0.06), int(x + w * 0.52), 7):
        d.line([sx, ly, min(sx + 4, x + w * 0.52), ly],
               fill=(150, 170, 200), width=1)
    d.text((x + w * 0.56, ly + 3), "PARIS 1.5\u00b0C", font=font(8),
           fill=(180, 195, 215))
    # 2C threshold, solid red — crossed for the first time
    ly2 = base - 2.0 * scale
    for sx in range(int(x + w * 0.06), int(x + w * 0.52), 7):
        d.line([sx, ly2, min(sx + 4, x + w * 0.52), ly2],
               fill=(255, 110, 90), width=2)
    d.text((x + w * 0.56, ly2 - 14), "2\u00b0C \u2014 CROSSED", font=font(9),
           fill=(255, 150, 130))
    # previous record bar (Dec 2023, 1.77C) — wider than v18
    gx0, gx1 = x + w * 0.12, x + w * 0.28
    gy = base - 1.77 * scale
    d.rectangle([gx0, gy, gx1, base], fill=(140, 155, 175))
    # value INSIDE the bar top, navy on light grey: v18-style label above
    # the bar was struck through by the red 2C line (audit fix)
    d.text((gx0 + 4, gy + 3), "1.77\u00b0C", font=font(10),
           fill=(13, 27, 62))
    d.text((gx0 - 4, base + 2), "DEC 2023", font=font(7),
           fill=(180, 195, 215))
    # November 2026 bar (2.05C) — wider than v18, bigger label
    bx0, bx1 = x + w * 0.38, x + w * 0.56
    by = base - 2.05 * scale
    d.rectangle([bx0, by, bx1, base], fill=(220, 60, 40))
    d.text((bx0 - 4, by - 16), "+2.05\u00b0C", font=font(13),
           fill=(255, 255, 255))
    d.text((bx0 - 2, base + 2), "NOV 2026", font=font(7),
           fill=(180, 195, 215))
    # thermometer, right — thicker tube + larger bulb than v18
    tx = x + w * 0.86
    d.rectangle([tx - 6, y + 12, tx + 6, base - 8], outline=(255, 255, 255),
                width=2)
    fill_top = base - 8 - (2.05 / 2.6) * (base - 8 - (y + 12))
    d.rectangle([tx - 4, fill_top, tx + 4, base - 8], fill=(220, 60, 40))
    d.ellipse([tx - 11, base - 14, tx + 11, base + 2], fill=(220, 60, 40),
              outline=(255, 255, 255), width=2)
    # tick marks at the two thresholds on the tube's left side
    for val in (1.5, 2.0):
        ty = base - 8 - (val / 2.6) * (base - 8 - (y + 12))
        d.line([tx - 10, ty, tx - 6, ty], fill=(255, 255, 255), width=2)
    d.text((tx + 13, y + 12), "\u00b0C", font=font(10), fill=(255, 255, 255))


def chart_hemicycle(d, x, y, w, h):
    """Lead 3: parliament building (left) + hemicycle dot diagram
    (right). 85 dots, each = 10 seats: 55 grey (old 550 cap) + 30 gold
    (new 300 seats to the 850 cap)."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
    scene_parliament(d, x + 2, y + 2, w * 0.40, h - 4)
    cx, cy = x + w * 0.70, y + h - 2
    counts = [27, 22, 17, 12, 7]  # 85 dots over 5 arcs, outer -> inner
    radii = [50, 41, 32, 23, 14]
    idx = 0
    for n, r in zip(counts, radii):
        for i in range(n):
            ang = math.radians(180 + (180 * i / (n - 1) if n > 1 else 90))
            px = cx + r * math.cos(ang)
            py = cy - r * math.sin(ang)
            col = (120, 120, 125) if idx < 55 else GOLD
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
            idx += 1
    # floor of the house under the arc
    d.line([cx - 54, cy + 3, cx + 54, cy + 3], fill=INK, width=2)
    assert idx == 85, f"hemicycle dot count {idx} != 85"
    d.text((cx - 48, y + 20), "EACH DOT = 10 SEATS", font=font(7),
           fill=MUTED)


def chart_gold(d, x, y, w, h):
    """Medium 8: two verified % moves as bars (length = % change)."""
    d.rectangle([x, y, x + w, y + h], fill=(31, 41, 55))
    d.text((x + 30, y + 6), "GOLD  $3,753.76", font=font(9),
           fill=(255, 255, 255))
    d.rectangle([x + 30, y + 20, x + 30 + (w - 92) * 2.6 / 3.7, y + 30],
                fill=GOLD)
    d.text((x + w - 52, y + 20), "+2.6%", font=font(9), fill=GOLD)
    d.text((x + 8, y + 38), "SILVER  $46.19", font=font(9),
           fill=(255, 255, 255))
    d.rectangle([x + 8, y + 52, x + 8 + (w - 70), y + 62],
                fill=(200, 200, 205))
    d.text((x + w - 52, y + 52), "+3.7%", font=font(9),
           fill=(200, 200, 205))


def chart_nepal(d, x, y, w, h):
    """Medium 9: two verified totals as bars (length = value)."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 236, 240))
    d.text((x + 30, y + 5), "DECLARED DEAD", font=font(9), fill=INK)
    d.rectangle([x + 30, y + 18, x + 30 + (w - 38) * 3915 / 5366, y + 28],
                fill=(183, 28, 28))
    d.text((x + 8, y + 34), "TOTAL TOLL  5,366", font=font(9), fill=INK)
    d.rectangle([x + 8, y + 47, x + w - 8, y + 57], fill=INK)
    d.text((x + 8, y + 60), "3,292 NEPALI \u00b7 623 FOREIGNERS",
           font=font(7), fill=MUTED)


def chart_bitcoin(d, x, y, w, h):
    """Medium 10: the day's drop as a schematic stepped line. Only
    verified numbers appear: -14% and the $50,861 low."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 24, 32))
    pts = []
    steps = [(0.16, 0.22), (0.30, 0.30), (0.42, 0.28), (0.54, 0.52),
             (0.66, 0.48), (0.80, 0.72), (0.92, 0.78)]
    for fx, fy in steps:
        pts.append((x + w * fx, y + h * fy))
    d.line(pts, fill=(220, 60, 40), width=3)
    ex, ey = pts[-1]
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(220, 60, 40))
    d.text((x + 30, y + h * 0.06), "\u221214%  IN A DAY",
           font=font(11), fill=(220, 60, 40))
    d.text((x + w * 0.52, y + h * 0.82), "$50,861 LOW", font=font(8),
           fill=(255, 255, 255))


V18_SCENES = {
    1: scene_kyiv, 2: chart_climate, 3: chart_hemicycle,
    4: scene_train, 5: scene_quake, 6: scene_ledger, 7: scene_capitol,
    8: chart_gold, 9: chart_nepal, 10: chart_bitcoin, 11: scene_film,
    12: scene_derrick, 13: scene_church,
}

# ---------------------------------------------------------------- v18 content
# Own words throughout; facts from stories.md only.

LEADS = {
    1: dict(cat="UKRAINE", place="WAR", badge="REPORTED", pill="4 KILLED",
            headline="Russian strike hits Kyiv shopping mall, killing four",
            deck="A morning strike hit the three-storey Oasis mall in "
                 "Obolon; 12 more were wounded at the mall.",
            why="A mall in daylight, in a district hit again and again.",
            source="AP \u00b7 Reuters"),
    2: dict(cat="GLOBAL", place="CLIMATE", badge="CONFIRMED",
            pill="+2.05\u00b0C",
            headline="November crosses 2\u00b0C heat mark for first time",
            deck="Preliminary Copernicus data puts November 2.05\u00b0C "
                 "above pre-industrial levels \u2014 a first for any month.",
            why="Not the Paris limit \u2014 but years early.",
            source="Copernicus \u00b7 AFP"),
    3: dict(cat="INDIA", place="PARLIAMENT", badge="CONFIRMED",
            pill="550 \u2192 850",
            headline="Upper house backs bill to enlarge parliament "
                     "to 850 seats",
            deck="Rajya Sabha votes 177\u201365; state legislatures must "
                 "still ratify before the house can grow.",
            why="Bigger house, more women's seats \u2014 if states agree.",
            source="Reuters \u00b7 The Hindu"),
}

MEDIUM = {
    4: dict(cat="SUMMIT", place="BEIJING", badge="CONFIRMED",
            pill="1ST IN 15 YRS",
            headline="Kim rolls into Beijing by armoured train",
            deck="First state visit to China in 15 years; Xi pledges "
                 "closer ties.",
            source="KCNA \u00b7 Reuters"),
    5: dict(cat="QUAKE", place="ALEUTIAN ISLANDS", badge="CONFIRMED",
            pill="M7.5",
            headline="M7.5 quake shakes Alaska's Aleutians",
            deck="Magnitude 7.5 earthquake strikes; a tsunami warning "
                 "is issued.",
            source="USGS \u00b7 Reuters"),
    6: dict(cat="OBITUARY", place="OMAHA", badge="CONFIRMED", pill="96",
            headline="Warren Buffett dies at 96",
            deck="Led Berkshire Hathaway for six decades; tributes "
                 "pour in.",
            source="Berkshire \u00b7 Reuters"),
    7: dict(cat="POLITICS", place="WASHINGTON", badge="CONFIRMED",
            pill="419\u20134",
            headline="House votes 419\u20134 to force Epstein files out",
            deck="Bipartisan vote orders release of more Epstein files.",
            source="AP \u00b7 Reuters"),
    8: dict(cat="MARKETS", place="GOLD", badge="CONFIRMED",
            pill="$3,753.76",
            headline="Gold jumps to a two-week high",
            deck="Spot gold +2.6% to $3,753.76; silver +3.7% to $46.19.",
            source="Reuters"),
    9: dict(cat="DISASTER", place="NEPAL", badge="CONFIRMED",
            pill="3,915 DEAD",
            headline="Nepal declares 3,915 flood missing dead",
            deck="Overall toll now 5,366 after the August glacial flood.",
            source="CNN \u00b7 AFP \u00b7 AP"),
    10: dict(cat="CRYPTO", place="MARKETS", badge="REPORTED", pill="\u221214%",
             headline="Bitcoin plunges 14% to a two-year low",
             deck="Briefly $50,861; the crypto market drops below "
                  "$2 trillion.",
             source="Reuters \u00b7 Crypto Briefing"),
    11: dict(cat="OBITUARY", place="LONDON", badge="CONFIRMED", pill="93",
             headline="Michael Caine dies aged 93",
             deck="British screen legend dies aged 93.",
             source="BBC \u00b7 Reuters"),
    12: dict(cat="ENERGY", place="HORMUZ", badge="REPORTED", pill="$96+",
             headline="Brent tops $96 as Hormuz fears grow",
             deck="Shipping concerns lift Brent crude above $96 a barrel.",
             source="Reuters"),
    13: dict(cat="WAR", place="WEST BANK", badge="REPORTED", pill="ARSON",
             headline="Settlers torch West Bank churches",
             deck="Churches set ablaze in the occupied West Bank.",
             source="Reuters \u00b7 AP"),
}

# 16 briefs, two columns of 8. (place, text, source); claim=True marks
# the [CLAIM] label.
BRIEFS = [
    ("TOKYO", "Japan services hit six-month low; PMI 50.9", "REUTERS", False),
    ("BOTSWANA", "41 elephants die in Kalahari reserve",
     "BBC", False),
    ("LEBANON", "UN finds grounds of war crimes", "UN \u00b7 REUTERS",
     False),
    ("TEHRAN", "Iran used Starlink on US forces", "WASH. POST",
     True),
    ("GAZA", "Two MSF staff killed in Gaza clinic strike",
     "MSF \u00b7 REUTERS", False),
    ("PARIS", "Poverty in France highest since 1996", "REUTERS \u00b7 INSEE",
     False),
    ("BRUSSELS", "Eurozone jobless rate rises to 6.6%", "EUROSTAT \u00b7 REUTERS",
     False),
    ("VILNIUS", "Lithuania guards Kaliningrad border", "REUTERS",
     False),
    ("BERLIN", "Germany vows Ukraine support",
     "REUTERS", False),
    ("FALKLANDS", "Tribunal lets UK oil drilling proceed", "REUTERS", False),
    ("KYIV", "Kyiv seeks Patriots; 60 await approval",
     "REUTERS", False),
    ("BEIRUT", "Rebuilding Lebanon to cost over $11bn", "REUTERS", False),
    ("CALIFORNIA", "Storm threatens Southern California",
     "NWS \u00b7 AP", False),
    ("WASHINGTON", "AI accord meets tech; audits by 31 Dec",
     "REUTERS", False),
    ("ARGENTINA", "Sanctions over Falklands oil",
     "REUTERS", False),
    ("WASHINGTON", "Senators call DoorDash deal illegal",
     "REUTERS", False),
]

NUMBERS = [
    ("4", "1", "KILLED IN KYIV MALL STRIKE"),
    ("+2.05\u00b0C", "2", "NOVEMBER HEAT ABOVE PRE-INDUSTRIAL"),
    ("550\u2192850", "3", "INDIA LOWER-HOUSE SEAT CAP"),
    ("419\u20134", "7", "HOUSE VOTE ON EPSTEIN FILES"),
    ("$3,753.76", "8", "SPOT GOLD, TWO-WEEK HIGH"),
    ("3,915", "9", "NEPAL MISSING DECLARED DEAD"),
]

SOURCES = ("Sources: Reuters, KCNA, AP, BBC, AFP, CNN, USGS, NWS, Eurostat, "
           "INSEE, Copernicus, MSF, S&P Global, The Hindu, Washington Post, "
           "UN, White House, Crypto Briefing, LawBeat, Drishti IAS. "
           "Drawn scenes \u2014 no AI images.")
EXCLUDED = ("2 Dec: Kyiv strikes \u00b7 Kharkiv bus station \u00b7 Mauritania "
            "capsize \u00b7 Epstein bill II \u00b7 1 Dec: Kyiv envoy residence "
            "\u00b7 Estonia border \u00b7 30 Nov: Mexico quake \u00b7 29 Nov: "
            "Myanmar bus crash")
FOOTNOTE = ("All 29 stories occurred or broke on Thursday 3 December 2026 "
            "(any time zone). Illustrations are drawn editorial artwork.")
LEGEND = ("CONFIRMED 2+ outlets \u00b7 OFFICIAL agency/data \u00b7 REPORTED "
          "aid/local tally \u00b7 CLAIM unverified")

# ---------------------------------------------------------------- map
# Stylised continents (normalised coords) + numbered pins 1-13.
# Pins 2 and 10 are global stories; the caption says so.

CONTINENTS = [
    [(0.04, 0.18), (0.10, 0.10), (0.20, 0.08), (0.28, 0.13),
     (0.30, 0.20), (0.28, 0.28), (0.29, 0.34), (0.24, 0.36),
     (0.20, 0.40), (0.17, 0.44), (0.13, 0.40), (0.08, 0.34),
     (0.04, 0.26)],  # North America
    [(0.31, 0.05), (0.36, 0.04), (0.37, 0.10), (0.32, 0.12)],  # Greenland
    [(0.23, 0.47), (0.29, 0.45), (0.34, 0.52), (0.36, 0.60),
     (0.32, 0.70), (0.28, 0.80), (0.25, 0.70), (0.22, 0.58)],
    # South America
    [(0.47, 0.36), (0.53, 0.34), (0.59, 0.38), (0.62, 0.46),
     (0.60, 0.55), (0.58, 0.68), (0.57, 0.80), (0.53, 0.78),
     (0.49, 0.66), (0.46, 0.54), (0.46, 0.44)],  # Africa
    [(0.47, 0.24), (0.48, 0.16), (0.55, 0.10), (0.65, 0.07),
     (0.78, 0.06), (0.90, 0.10), (0.96, 0.16), (0.94, 0.24),
     (0.88, 0.28), (0.84, 0.34), (0.80, 0.40), (0.76, 0.38),
     (0.72, 0.42), (0.70, 0.48), (0.67, 0.42), (0.64, 0.44),
     (0.60, 0.38), (0.56, 0.34), (0.52, 0.30), (0.47, 0.28)],
    # Eurasia (with the India peninsula)
    [(0.80, 0.40), (0.86, 0.40), (0.88, 0.46), (0.82, 0.48)],  # SE Asia
    [(0.83, 0.62), (0.91, 0.60), (0.95, 0.66), (0.93, 0.74),
     (0.86, 0.73)],  # Australia
    [(0.485, 0.20), (0.505, 0.20), (0.51, 0.26), (0.49, 0.27)],  # Britain
    [(0.925, 0.24), (0.94, 0.24), (0.945, 0.32), (0.93, 0.32)],  # Japan
]

# (x, y) normalised; nudge = (dx, dy) for a pin moved off its true point,
# drawn with a leader line back to it.
PINS = {
    1: (0.583, 0.241, None), 2: (0.42, 0.10, None),
    3: (0.705, 0.38, None), 4: (0.822, 0.31, None),
    5: (0.028, 0.228, None), 6: (0.233, 0.338, None),
    7: (0.28, 0.35, None), 8: (0.565, 0.78, None),
    9: (0.733, 0.393, (0.022, 0.027)), 10: (0.10, 0.62, None),
    11: (0.50, 0.234, None), 12: (0.656, 0.434, None),
    13: (0.597, 0.40, None),
}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 224, 238))
    for gx in range(1, 5):
        d.line([x + w * gx / 5, y, x + w * gx / 5, y + h],
               fill=(178, 208, 226), width=1)
    for gy in range(1, 4):
        d.line([x, y + h * gy / 4, x + w, y + h * gy / 4],
               fill=(178, 208, 226), width=1)
    for poly in CONTINENTS:
        pts = [(x + w * fx, y + h * fy) for fx, fy in poly]
        d.polygon(pts, fill=(233, 220, 190), outline=(200, 185, 150))
    for num, (fx, fy, nudge) in sorted(PINS.items()):
        tx, ty = x + w * fx, y + h * fy
        if nudge:
            px, py = tx + w * nudge[0], ty + h * nudge[1]
            d.line([tx, ty, px, py], fill=RED, width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        else:
            px, py = tx, ty
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        fnt = font(7)
        tw = d.textlength(str(num), font=fnt)
        d.text((px - tw / 2, py - 5), str(num), font=fnt,
               fill=(255, 255, 255))


# ---------------------------------------------------------------- cards

def draw_lead(d, x, y, w, h, num, st):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    V18_SCENES[num](d, x + 1, y + 1, w - 2, 78)
    num_circle(d, x + 15, y + 15, num)
    pill(d, x + w - 5, y + 5, st["pill"], RED, size=9)
    ky = y + 83
    d.text((x + 6, ky), f"{st['cat']} \u00b7 {st['place']}", font=font(10),
           fill=RED)
    hfnt, hlines = fit_headline_s(d, st["headline"], [17, 16, 15], w - 12,
                                  tag=f"lead {num}")
    hy = ky + 13
    for i, ln in enumerate(hlines):
        d.text((x + 6, hy + i * 18), ln, font=hfnt, fill=INK)
    dlines = wrap(d, st["deck"], font(10), w - 12)
    assert len(dlines) <= 2, f"lead {num} deck over 2 lines: {dlines}"
    dy = hy + len(hlines) * 18 + 2
    for i, ln in enumerate(dlines):
        d.text((x + 6, dy + i * 11), ln, font=font(10), fill=BODY)
    why = f"WHY IT MATTERS: {st['why']}"
    wf = fit_oneline(d, why, [9, 8, 7], w - 12, tag=f"lead why {num}")
    wy = dy + len(dlines) * 11 + 2
    d.text((x + 6, wy), why, font=wf, fill=(90, 30, 30))
    assert wy + 11 <= y + h - 16, f"lead {num} WHY line overflows card"
    d.text((x + 6, y + h - 13), st["source"], font=font(8), fill=MUTED)
    pill(d, x + w - 6, y + h - 16, st["badge"], badge_fill(st["badge"]),
         size=8)


def draw_medium(d, x, y, w, h, num, st):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    V18_SCENES[num](d, x + 1, y + 1, w - 2, 70)
    num_circle(d, x + 14, y + 14, num, r=10)
    pill(d, x + w - 5, y + 5, st["pill"], RED, size=8)
    ky = y + 76
    d.text((x + 6, ky), f"{st['cat']} \u00b7 {st['place']}", font=font(9),
           fill=RED)
    hfnt, hlines = fit_headline_s(d, st["headline"], [14, 13, 12], w - 12,
                                  tag=f"medium {num}")
    hy = ky + 13
    for i, ln in enumerate(hlines):
        d.text((x + 6, hy + i * 16), ln, font=hfnt, fill=INK)
    dlines = wrap(d, st["deck"], font(9), w - 12)
    assert len(dlines) <= 2, f"medium {num} deck over 2 lines: {dlines}"
    dy = hy + len(hlines) * 16 + 2
    for i, ln in enumerate(dlines):
        d.text((x + 6, dy + i * 11), ln, font=font(9), fill=BODY)
    assert dy + len(dlines) * 11 <= y + h - 16, \
        f"medium {num} deck overflows card"
    d.text((x + 6, y + h - 13), st["source"], font=font(8), fill=MUTED)
    pill(d, x + w - 6, y + h - 16, st["badge"], badge_fill(st["badge"]),
         size=8)


def col_xs(total, ncols, gap=6, x0=MARGIN):
    base = (total - (ncols - 1) * gap) // ncols
    rem = (total - (ncols - 1) * gap) % ncols
    xs, ws, x = [], [], x0
    for i in range(ncols):
        w = base + (1 if i < rem else 0)
        xs.append(x)
        ws.append(w)
        x += w + gap
    return xs, ws


# ---------------------------------------------------------------- build
# Layout budget (1024 tall, asserted): top 4 | masthead 104 | gap 4 |
# numbers 56 | gap 4 | leads 186 | gap 4 | medium row 1 172 | gap 4 |
# medium row 2 172 | gap 4 | map+briefs 228 | gap 4 | excluded 28 |
# gap 4 | footer 42 | bottom 4 -> 1024 exactly.

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead
    my, mh = 4, 104
    d.rectangle([MARGIN, my, MARGIN + CW, my + mh], fill=NAVY_BAR)
    d.text((MARGIN + 10, my + 8), "THE WORLD IN ONE DAY",
           font=font(11), fill=GOLD)
    rt = "29 SOURCED STORIES \u00b7 13 DRAWN SCENES \u00b7 16 IN BRIEF \u00b7 ALL TIMES UTC"
    rf = font(9)
    d.text((MARGIN + CW - d.textlength(rt, font=rf) - 10, my + 9), rt,
           font=rf, fill=(200, 210, 230))
    # serif headline: fit with the serif face
    hsize = 44
    while d.textlength("Thursday 3 December 2026",
                       font=sfont(hsize)) > CW - 20 and hsize > 30:
        hsize -= 1
    d.text((MARGIN + 10, my + 24), "Thursday 3 December 2026",
           font=sfont(hsize), fill=(255, 255, 255))
    sub = ("Kyiv mall strike kills 4 \u00b7 November breaches 2\u00b0C \u00b7 "
           "Buffett dies at 96 \u00b7 House votes 419\u20134 on Epstein files")
    sf = fit_oneline(d, sub, [13, 12, 11], CW - 20, tag="masthead sub-line")
    d.text((MARGIN + 10, my + 78), sub, font=sf, fill=(220, 228, 240))
    d.rectangle([MARGIN, my + mh - 3, MARGIN + CW, my + mh], fill=RED)
    y = my + mh + 4
    assert y == 112, y

    # --- numbers strip
    ny, nh = y, 56
    d.rectangle([MARGIN, ny, MARGIN + CW, ny + nh], fill=CARD,
                outline=CARD_LINE)
    d.text((MARGIN + 8, ny + 18), "THURSDAY\nIN NUMBERS", font=font(8),
           fill=RED)
    nxs, nws = col_xs(CW - 92, 6, gap=4, x0=MARGIN + 92)
    for (val, ref, cap), cx, cw in zip(NUMBERS, nxs, nws):
        vf = fit_oneline(d, val, [24, 22, 20, 18], cw - 16,
                         tag=f"number {val}")
        vw = d.textlength(val, font=vf)
        vx = cx + (cw - vw) // 2 - 6
        d.text((vx, ny + 6), val, font=vf, fill=INK)
        d.text((vx + vw + 2, ny + 2), ref, font=font(10), fill=RED)
        cap_lines = wrap(d, cap, font(8), cw - 8)
        assert len(cap_lines) <= 2, f"number caption over 2 lines: {cap}"
        for i, ln in enumerate(cap_lines):
            d.text((cx + 4, ny + 32 + i * 10), ln, font=font(8),
                   fill=MUTED)
        if cx > MARGIN + 92:
            d.line([cx - 2, ny + 6, cx - 2, ny + nh - 6],
                   fill=CARD_LINE, width=1)
    y = ny + nh + 4
    assert y == 172, y

    # --- 3 big leads
    ly, lh = y, 186
    lxs, lws = col_xs(CW, 3, gap=6)
    for num, lx, lw in zip((1, 2, 3), lxs, lws):
        draw_lead(d, lx, ly, lw, lh, num, LEADS[num])
    y = ly + lh + 4
    assert y == 362, y

    # --- 2 rows x 5 medium cards
    for row, nums in enumerate(((4, 5, 6, 7, 8), (9, 10, 11, 12, 13))):
        ry, rh = y, 172
        mxs, mws = col_xs(CW, 5, gap=6)
        for num, mx, mw in zip(nums, mxs, mws):
            draw_medium(d, mx, ry, mw, rh, num, MEDIUM[num])
        y = ry + rh + 4
    assert y == 714, y

    # --- map + briefs band
    by, bh = y, 228
    map_w = 330
    d.rectangle([MARGIN, by, MARGIN + map_w, by + bh], fill=CARD,
                outline=CARD_LINE)
    d.rectangle([MARGIN, by, MARGIN + map_w, by + 20], fill=NAVY_BAR)
    d.text((MARGIN + 8, by + 5), "THE DAY ON THE MAP", font=font(10),
           fill=(255, 255, 255))
    d.text((MARGIN + map_w - 62, by + 5), "PINS 1\u201313", font=font(10),
           fill=GOLD)
    draw_map(d, MARGIN + 1, by + 21, map_w - 2, bh - 38)
    d.text((MARGIN + 8, by + bh - 15),
           "Pins match stories 1\u201313. Pins 2 and 10 are global.",
           font=font(8), fill=MUTED)
    bx = MARGIN + map_w + 6
    bw = MARGIN + CW - bx
    d.rectangle([bx, by, bx + bw, by + bh], fill=CARD, outline=CARD_LINE)
    d.rectangle([bx, by, bx + bw, by + 20], fill=NAVY_BAR)
    d.text((bx + 8, by + 5), "ALSO ON THURSDAY 3 DECEMBER", font=font(10),
           fill=(255, 255, 255))
    rt2 = "16 MORE STORIES \u00b7 ALL SOURCED"
    d.text((bx + bw - d.textlength(rt2, font=font(8)) - 8, by + 6), rt2,
           font=font(8), fill=(200, 210, 230))
    # two columns x 8 briefs, one line each
    bcols = [BRIEFS[:8], BRIEFS[8:]]
    col_w = (bw - 24) // 2
    for ci, col in enumerate(bcols):
        cx = bx + 8 + ci * (col_w + 8)
        for ri, (place, text, src, claim) in enumerate(col):
            ry = by + 26 + ri * 24
            kf = font(9)
            kw = d.textlength(place + " ", font=kf)
            d.text((cx, ry), place, font=kf, fill=RED)
            tx = cx + kw + 2
            body = ("[CLAIM] " if claim else "") + text
            src_w = d.textlength(src, font=font(8))
            avail = cx + col_w - src_w - 8 - tx
            bf = fit_oneline(d, body, [9, 8], avail,
                             tag=f"brief {place} {text[:20]}")
            if claim:
                cw = d.textlength("[CLAIM] ", font=bf)
                d.text((tx, ry), "[CLAIM] ", font=bf, fill=RED)
                d.text((tx + cw, ry), text, font=bf, fill=BODY)
            else:
                d.text((tx, ry), body, font=bf, fill=BODY)
            d.text((cx + col_w - src_w, ry), src, font=font(8),
                   fill=MUTED)
            if ri < 7:
                d.line([cx, ry + 17, cx + col_w, ry + 17],
                       fill=(238, 232, 220), width=1)
    y = by + bh + 4
    assert y == 946, y

    # --- EXCLUDED strip
    ey, eh = y, 28
    d.rectangle([MARGIN, ey, MARGIN + CW, ey + eh], fill=(252, 228, 228),
                outline=RED)
    d.rectangle([MARGIN, ey, MARGIN + 6, ey + eh], fill=RED)
    lab = "EXCLUDED \u00b7 NOT 3 DEC"
    d.text((MARGIN + 12, ey + 8), lab, font=font(9), fill=RED)
    lx = MARGIN + 12 + d.textlength(lab, font=font(9)) + 10
    ef = fit_oneline(d, EXCLUDED, [9, 8], MARGIN + CW - lx - 8,
                     tag="excluded strip")
    d.text((lx, ey + 8), EXCLUDED, font=ef, fill=(90, 30, 30))
    y = ey + eh + 4
    assert y == 978, y

    # --- footer
    fy, fh = y, 42
    sf2 = fit_oneline(d, SOURCES, [8, 7], CW, tag="footer sources")
    d.text((MARGIN, fy + 2), SOURCES, font=sf2, fill=MUTED)
    d.text((MARGIN, fy + 15), FOOTNOTE, font=font(9), fill=BODY)
    d.text((MARGIN, fy + 28), LEGEND, font=font(9), fill=INK)
    y = fy + fh + 4
    assert y == 1024, y
    return img


def main():
    img = build()
    img.save("entry.png", optimize=True)
    with open("entry.png", "rb") as f:
        digest = hashlib.md5(f.read()).hexdigest()
    print(f"entry.png md5={digest} bytes={os.path.getsize('entry.png')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
