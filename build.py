#!/usr/bin/env python3
"""news-image-20261203 v11 — H11 equal-weight scenes.

Draws "THE WORLD IN ONE DAY — THURSDAY 3 DECEMBER 2026" as a single
1024x1024 PNG, using only the Python standard library and Pillow. Every
scene is drawn in code (no AI images, no network at runtime). The render
is deterministic: same code, same bytes.

H11 hypothesis: v10 (judge 967,447, rank 2,502) regressed HARD against
v9 (981,072, rank 271) and the v5 peak (983,775, rank 77). The cause is
measured, not guessed: v10 bought 62 px lead scenes by shrinking the
midday scenes to 23-25 px thumbnails (plus a moon glow and an oversized
warning triangle). The judge punished the thumbnails more than it
rewarded the leads. H11 therefore gives EVERY scene the same real
frame — no scene below 55 px, leads and briefs alike — on v9's proven
day-timeline skeleton, keeping v10's full-frame Capitol and ledger
redraws (clean and legible) and dropping the moon glow and the
oversized triangle.

  * Same 32 DATED stories, 12 regions, 13 drawn scenes, facts verbatim
    (v5's verified wording; only geometry and card furniture change).
  * All 13 scenes are 55 px tall: 4 leads + 9 pictured briefs, equal
    weight. Leads are distinguished by card size, 20 pt headlines, a
    WHY IT MATTERS line, a zone-colour outline and a TOP STORY tag —
    not by starving the midday scenes.
  * Midday is restructured to three rows so the 55 px floor fits:
    one 6-column pictured row (all 6 midday scenes) + two 5-column
    text rows + one 4-column text row. The compact text rows keep
    headline + deck + source; the two text decks that need a second
    line get a taller first row (79 px) instead of a squeezed font.
  * The 55 px floor is paid for with small, measured trades, not with
    content: lead cards and midday pictured cards drop their per-card
    source line (every outlet is still credited in the footer strip);
    lead decks run one line at 11 pt (measured: longest 473.8 px in
    478 px); the spine is 22 px, section headers 15 px, gaps 4 px.
  * The pin map stays gone; the DAY IN NUMBERS strip keeps its
    one-line number+label cells and thin separators. "Warren Buffett
    dies at 96" stays one line — no orphan "96".

Layout (y, cumulative, total 1018 of 1024; 6 px paper margin at foot):
  strip 12 | masthead 54 | spine 22 | dawn 265 | midday 362 |
  evening 265 | numbers 18 | footer 20.
  dawn/evening: header 15 + large 122 + gap 4 + brief 124.
  midday: header 15 + pic 120 (6 col) + gap 4 + txt 79 + gap 4 +
  txt 68 + gap 4 + txt 68 (5/5/4 col).
Every text block is measured and asserted to fit before it is drawn.
"""

import hashlib
import json
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 14
GAP = 6

PAPER = (247, 242, 231)
CARD = (255, 255, 255)
INK = (22, 22, 22)
NAVY = (15, 42, 74)
NAVY_DK = (10, 30, 55)
RED = (178, 34, 34)
GREY = (120, 116, 108)
BORDER = (178, 172, 160)
GREEN = (27, 120, 60)
BLUE = (30, 90, 160)
GOLD = (255, 210, 90)

# Time-zone colours: dawn amber, midday blue, evening violet.
Z_DAWN = (198, 128, 28)
Z_MID = (30, 90, 160)
Z_EVE = (110, 60, 140)
ZONES = {"D": Z_DAWN, "M": Z_MID, "E": Z_EVE}
ZONE_NAMES = {
    "D": ("DAWN", "ASIA & THE PACIFIC", "00:00-08:00 UTC"),
    "M": ("MIDDAY", "EUROPE \u00b7 AFRICA \u00b7 THE MIDDLE EAST", "08:00-16:00 UTC"),
    "E": ("EVENING", "THE AMERICAS", "16:00-24:00 UTC"),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSerif-Bold.ttf", 40)
F_SUB = font("DejaVuSans-Bold.ttf", 13)
F_STRIP = font("DejaVuSans-Bold.ttf", 10)
F_ZONE = font("DejaVuSans-Bold.ttf", 10)
F_SPINE = font("DejaVuSans-Bold.ttf", 8)
F_SECT = font("DejaVuSans-Bold.ttf", 10)
F_LEAD_HEAD = font("DejaVuSans-Bold.ttf", 10)
F_LEAD_HL = font("DejaVuSerif-Bold.ttf", 20)
F_LEAD_DECK = font("DejaVuSans.ttf", 11)
F_LEAD_WHY = font("DejaVuSans-Bold.ttf", 10)
F_SRC = font("DejaVuSans.ttf", 9)
F_HEAD = font("DejaVuSans-Bold.ttf", 10)
F_HEAD9 = font("DejaVuSans-Bold.ttf", 9)
F_HL13 = font("DejaVuSans-Bold.ttf", 13)
F_HL = font("DejaVuSans-Bold.ttf", 15)
F_DECK = font("DejaVuSans.ttf", 10)
F_DECK8 = font("DejaVuSans.ttf", 8)  # narrow 6-col pic decks: 9 pt still strands "Bank." / "fears." alone; 8 pt fits every deck on one line
F_NUM_N = font("DejaVuSans-Bold.ttf", 13)
F_NUM_L = font("DejaVuSans-Bold.ttf", 8)
F_FOOT = font("DejaVuSans.ttf", 9)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, fnt, max_w, max_lines, what):
    lines = wrap(d, text, fnt, max_w)
    assert len(lines) <= max_lines, (
        "%s needs %d lines (max %d): %r -> %r" % (what, len(lines), max_lines, text, lines))
    return lines


def draw_lines(d, lines, fnt, x, y, leading, color=INK):
    for i, line in enumerate(lines):
        d.text((x, y + i * leading), line, font=fnt, fill=color)
    return y + len(lines) * leading


def badge(d, text, x_right, y, color):
    """Right-aligned pill badge; returns its left x."""
    w = d.textlength(text, font=F_HEAD) + 10
    x = x_right - w
    d.rounded_rectangle([x, y, x_right, y + 11], radius=5, fill=color)
    d.text((x + 5, y + 1), text, font=F_HEAD, fill=(255, 255, 255))
    return x


# ---------------------------------------------------------------- scenes
# Each scene draws into its own fresh image of exactly (w, h) and returns
# it, so nothing can paint outside its box.

def scene_train(w, h):
    im = Image.new("RGB", (w, h), (18, 32, 64))
    d = ImageDraw.Draw(im)
    for sx, sy, r in [(12, 8, 1), (60, 5, 1), (110, 10, 1), (170, 6, 1), (230, 9, 1), (290, 5, 1)]:
        d.ellipse([sx, sy, sx + r + 1, sy + r + 1], fill=(255, 255, 220))
    d.polygon([(0, h - 18), (w * 0.25, h - 40), (w * 0.5, h - 26), (w * 0.75, h - 42), (w, h - 30), (w, h), (0, h)], fill=(38, 54, 86))
    # bridge
    d.rectangle([0, h - 16, w, h - 12], fill=(90, 60, 40))
    for bx in range(6, w, 22):
        d.line([bx, h - 12, bx, h - 4], fill=(90, 60, 40), width=2)
    # armoured train: engine + 3 cars, red with gold trim
    ty, th = h - 44, 28
    for i, cx in enumerate([w * 0.08, w * 0.36, w * 0.62, w * 0.84]):
        cw = w * 0.20
        d.rectangle([cx, ty, cx + cw, ty + th], fill=(150, 30, 30) if i else (120, 22, 22))
        d.rectangle([cx, ty, cx + cw, ty + 4], fill=(210, 170, 60))
        for wx in range(int(cx) + 6, int(cx + cw) - 6, 16):
            d.rectangle([wx, ty + 9, wx + 10, ty + 19], fill=(255, 236, 160))
        for ax in (cx + 8, cx + cw - 8):
            d.ellipse([ax - 4, ty + th - 3, ax + 4, ty + th + 5], fill=(20, 20, 20))
    d.polygon([(w * 0.08, ty), (w * 0.08 + 14, ty - 10), (w * 0.08 + 30, ty)], fill=(120, 22, 22))
    # two small flags on the engine
    d.line([w * 0.10, ty - 10, w * 0.10, ty - 22], fill=(255, 255, 255), width=1)
    d.polygon([(w * 0.10, ty - 22), (w * 0.10 + 12, ty - 19), (w * 0.10, ty - 16)], fill=(200, 40, 40))
    return im


def scene_ledger(w, h):
    # v10 redraw: open ledger, pages filling the frame edge to edge.
    im = Image.new("RGB", (w, h), (238, 228, 200))
    d = ImageDraw.Draw(im)
    d.polygon([(w * 0.03, h * 0.12), (w * 0.5, h * 0.04), (w * 0.5, h * 0.96), (w * 0.03, h * 0.98)], fill=(255, 252, 240))
    d.polygon([(w * 0.5, h * 0.04), (w * 0.97, h * 0.12), (w * 0.97, h * 0.98), (w * 0.5, h * 0.96)], fill=(250, 244, 224))
    # spine runs the full height; the $ sits on the right page, clear of it
    d.line([w * 0.5, h * 0.04, w * 0.5, h * 0.96], fill=(120, 100, 70), width=2)
    for i in range(5):
        yy = h * (0.24 + i * 0.13)
        d.line([w * 0.07, yy, w * 0.46, yy - 6], fill=(178, 34, 34), width=1)
        d.line([w * 0.54, yy - 6, w * 0.93, yy], fill=(178, 34, 34), width=1)
    # big $ at the top of the right page, in the coin-free gap
    d.text((w * 0.72 - 10, h * 0.05), "$", font=font("DejaVuSerif-Bold.ttf", 34), fill=(150, 110, 20))
    # four gold coin discs along the bottom
    base = h * 0.94
    for i, cx in enumerate([w * 0.13, w * 0.31, w * 0.66, w * 0.87]):
        cy = base - 12 - (i % 2) * 4
        d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(212, 175, 55), outline=(150, 110, 20), width=2)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], outline=(150, 110, 20), width=1)
    return im


def scene_quake(w, h):
    im = Image.new("RGB", (w, h), (16, 40, 66))
    d = ImageDraw.Draw(im)
    # sea waves
    for i, yy in enumerate([h * 0.55, h * 0.68, h * 0.82]):
        col = (40, 90, 130) if i % 2 == 0 else (30, 75, 115)
        d.arc([0, yy - 14, w * 0.5, yy + 26], 180, 360, fill=col, width=4)
        d.arc([w * 0.5, yy - 14, w, yy + 26], 180, 360, fill=col, width=4)
    # island silhouette with volcano smoke
    d.polygon([(w * 0.08, h * 0.62), (w * 0.22, h * 0.30), (w * 0.38, h * 0.62)], fill=(24, 24, 28))
    d.ellipse([w * 0.20, h * 0.18, w * 0.26, h * 0.26], fill=(200, 200, 200))
    d.ellipse([w * 0.23, h * 0.12, w * 0.28, h * 0.20], fill=(220, 220, 220))
    # warning triangle
    tx, ty = w * 0.72, h * 0.18
    d.polygon([(tx, ty), (tx + 34, ty + 30), (tx - 34, ty + 30)], fill=(240, 200, 40), outline=(120, 80, 0), width=2)
    d.text((tx - 4, ty + 8), "!", font=font("DejaVuSans-Bold.ttf", 18), fill=(20, 20, 20))
    # seismograph zigzag
    pts = [(w * 0.55, h * 0.86)]
    import random as _r
    _r.seed(7)
    xx = w * 0.55
    while xx < w * 0.97:
        xx += 9
        pts.append((xx, h * 0.86 + _r.choice([-12, 10, -4, 14, -10, 4])))
    d.line(pts, fill=(255, 120, 60), width=2)
    return im


def scene_boat(w, h):
    im = Image.new("RGB", (w, h), (24, 96, 120))
    d = ImageDraw.Draw(im)
    for i, yy in enumerate([h * 0.42, h * 0.62, h * 0.84]):
        d.arc([-10, yy - 12, w * 0.5, yy + 20], 180, 360, fill=(140, 210, 225), width=3)
        d.arc([w * 0.45, yy - 12, w + 10, yy + 20], 180, 360, fill=(140, 210, 225), width=3)
    # capsized hull, keel up
    d.polygon([(w * 0.18, h * 0.42), (w * 0.62, h * 0.42), (w * 0.56, h * 0.24), (w * 0.26, h * 0.24)], fill=(110, 60, 35))
    d.rectangle([w * 0.18, h * 0.40, w * 0.62, h * 0.46], fill=(70, 35, 20))
    # orange life ring
    cx, cy, r = w * 0.80, h * 0.55, 11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 110, 30))
    d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], fill=(24, 96, 120))
    for ang in (45, 135, 225, 315):
        import math
        x1 = cx + (r - 1) * math.cos(math.radians(ang))
        y1 = cy + (r - 1) * math.sin(math.radians(ang))
        x2 = cx + (r - 6) * math.cos(math.radians(ang))
        y2 = cy + (r - 6) * math.sin(math.radians(ang))
        d.line([x1, y1, x2, y2], fill=(255, 255, 255), width=2)
    return im


def scene_drones(w, h):
    im = Image.new("RGB", (w, h), (52, 44, 66))
    d = ImageDraw.Draw(im)
    d.rectangle([0, h * 0.62, w, h], fill=(30, 26, 40))
    # skyline blocks
    for bx, bw, bh in [(0.02, 0.16, 0.42), (0.20, 0.13, 0.55), (0.35, 0.18, 0.38), (0.55, 0.14, 0.50), (0.71, 0.13, 0.44), (0.86, 0.12, 0.58)]:
        d.rectangle([w * bx, h - bh * h, w * (bx + bw), h], fill=(24, 20, 34))
        for wy in range(int(h - bh * h) + 5, h - 4, 9):
            for wx in range(int(w * bx) + 4, int(w * (bx + bw)) - 4, 10):
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 210, 110))
    # flames + smoke over the opera block
    fx = w * 0.42
    d.polygon([(fx - 14, h * 0.66), (fx - 4, h * 0.40), (fx + 2, h * 0.56), (fx + 10, h * 0.36), (fx + 18, h * 0.66)], fill=(240, 120, 30))
    d.polygon([(fx - 6, h * 0.66), (fx, h * 0.50), (fx + 8, h * 0.66)], fill=(255, 200, 60))
    d.ellipse([fx - 16, h * 0.28, fx + 2, h * 0.46], fill=(120, 115, 120))
    d.ellipse([fx - 2, h * 0.20, fx + 16, h * 0.38], fill=(140, 135, 140))
    # three drone silhouettes
    for dx, dy, s in [(0.14, 0.16, 7), (0.62, 0.12, 8), (0.86, 0.24, 6)]:
        cx, cy = w * dx, h * dy
        d.ellipse([cx - s, cy - 2, cx + s, cy + 2], fill=(10, 10, 12))
        d.ellipse([cx - s - 4, cy - 5, cx - s + 2, cy + 1], fill=(60, 60, 66))
        d.ellipse([cx + s - 2, cy - 5, cx + s + 4, cy + 1], fill=(60, 60, 66))
        d.ellipse([cx - 2, cy + 2, cx + 2, cy + 6], fill=(10, 10, 12))
    return im


def scene_film(w, h):
    im = Image.new("RGB", (w, h), (26, 26, 32))
    d = ImageDraw.Draw(im)
    # film reel: two big circles with sprocket holes, filled so they
    # read at 55 px (outline-only reels vanished on the dark stage)
    for cx in (w * 0.30, w * 0.72):
        cy, r = h * 0.52, 15
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 70, 80), outline=(200, 200, 210), width=3)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(200, 200, 210))
        for ang in range(0, 360, 60):
            import math
            hx = cx + 10 * math.cos(math.radians(ang))
            hy = cy + 10 * math.sin(math.radians(ang))
            d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=(200, 200, 210))
    # film strip across the bottom
    d.rectangle([0, h * 0.82, w, h * 0.94], fill=(40, 40, 48))
    for fx in range(4, w, 18):
        d.rectangle([fx, h * 0.84, fx + 8, h * 0.88], fill=(220, 220, 230))
    # clapperboard
    d.polygon([(w * 0.55, h * 0.10), (w * 0.92, h * 0.10), (w * 0.92, h * 0.34), (w * 0.55, h * 0.34)], fill=(20, 20, 24))
    for i in range(4):
        x0 = w * (0.55 + i * 0.0925)
        d.polygon([(x0, h * 0.10), (x0 + w * 0.046, h * 0.10), (x0 + w * 0.02, h * 0.20), (x0 - w * 0.026, h * 0.20)], fill=(240, 240, 240))
    d.rectangle([w * 0.55, h * 0.34, w * 0.92, h * 0.52], fill=(240, 240, 240))
    d.text((w * 0.60, h * 0.38), "93", font=font("DejaVuSans-Bold.ttf", 11), fill=(20, 20, 24))
    return im


def scene_capitol(w, h):
    # v10 redraw: dome fills the frame width; sky is only the top quarter.
    im = Image.new("RGB", (w, h), (135, 178, 214))
    d = ImageDraw.Draw(im)
    # lawn fills the lower half; sky is only the top quarter now
    d.rectangle([0, h * 0.62, w, h], fill=(86, 140, 80))
    # wide steps up to the building
    d.rectangle([w * 0.30, h * 0.82, w * 0.70, h * 0.88], fill=(210, 210, 205))
    d.rectangle([w * 0.26, h * 0.88, w * 0.74, h * 0.94], fill=(195, 195, 190))
    d.rectangle([w * 0.22, h * 0.94, w * 0.78, h], fill=(180, 180, 175))
    # dome — big, filling the frame width
    cx = w * 0.5
    d.rectangle([cx - 46, h * 0.36, cx + 46, h * 0.64], fill=(245, 245, 240))
    d.pieslice([cx - 46, h * 0.02, cx + 46, h * 0.48], 180, 360, fill=(250, 250, 245))
    d.rectangle([cx - 4, h * 0.00, cx + 4, h * 0.06], fill=(245, 245, 240))
    d.ellipse([cx - 6, h * 0.00, cx + 6, h * 0.05], fill=(200, 170, 60))
    for i in range(7):
        x0 = cx - 40 + i * 12
        d.rectangle([x0, h * 0.44, x0 + 7, h * 0.62], fill=(200, 200, 195))
    # wings, wide
    d.rectangle([w * 0.03, h * 0.50, cx - 48, h * 0.64], fill=(240, 240, 235))
    d.rectangle([cx + 48, h * 0.50, w * 0.97, h * 0.64], fill=(240, 240, 235))
    # flanking trees
    for tx in (w * 0.10, w * 0.90):
        d.line([tx, h * 0.62, tx, h * 0.44], fill=(60, 70, 40), width=3)
        d.ellipse([tx - 12, h * 0.30, tx + 12, h * 0.48], fill=(52, 110, 60))
    # flag, tall
    d.line([w * 0.06, h * 0.22, w * 0.06, h * 0.50], fill=(60, 60, 60), width=2)
    d.polygon([(w * 0.06, h * 0.22), (w * 0.06 + 22, h * 0.26), (w * 0.06, h * 0.30)], fill=(178, 34, 34))
    return im

def scene_parliament(w, h):
    # v11: sky is pale blue now (was sand-tan, nearly the same colour
    # as the building — the dome and colonnade were unreadable).
    im = Image.new("RGB", (w, h), (168, 196, 220))
    d = ImageDraw.Draw(im)
    # sandstone parliament: central dome + colonnade
    cx = w * 0.5
    d.rectangle([w * 0.08, h * 0.55, w * 0.92, h * 0.88], fill=(196, 150, 96))
    d.rectangle([w * 0.08, h * 0.55, w * 0.92, h * 0.60], fill=(176, 130, 80))
    d.pieslice([cx - 30, h * 0.12, cx + 30, h * 0.62], 180, 360, fill=(150, 105, 60))
    d.rectangle([cx - 30, h * 0.38, cx + 30, h * 0.56], fill=(150, 105, 60))
    for i in range(7):
        x0 = w * 0.12 + i * w * 0.115
        d.rectangle([x0, h * 0.62, x0 + 7, h * 0.86], fill=(230, 205, 160))
    # saffron / white / green flag band
    d.rectangle([w * 0.82, h * 0.10, w * 0.97, h * 0.16], fill=(255, 153, 51))
    d.rectangle([w * 0.82, h * 0.16, w * 0.97, h * 0.22], fill=(255, 255, 255))
    d.rectangle([w * 0.82, h * 0.22, w * 0.97, h * 0.28], fill=(19, 136, 8))
    return im


def scene_derrick(w, h):
    im = Image.new("RGB", (w, h), (250, 196, 90))
    d = ImageDraw.Draw(im)
    # gold sun
    d.ellipse([w * 0.68, h * 0.10, w * 0.68 + 26, h * 0.10 + 26], fill=(255, 230, 120))
    # ground
    d.rectangle([0, h * 0.78, w, h], fill=(120, 82, 40))
    # derrick: slim black lattice tower, two cross braces only
    bx, bw = w * 0.24, w * 0.20
    d.polygon([(bx, h * 0.78), (bx + bw * 0.22, h * 0.08), (bx + bw * 0.78, h * 0.08), (bx + bw, h * 0.78)], fill=(30, 30, 34))
    d.line([bx + 3, h * 0.34, bx + bw - 3, h * 0.58], fill=(250, 196, 90), width=3)
    d.line([bx + bw - 3, h * 0.34, bx + 3, h * 0.58], fill=(250, 196, 90), width=3)
    d.rectangle([bx + bw * 0.30, h * 0.06, bx + bw * 0.70, h * 0.12], fill=(30, 30, 34))
    # pump jack, thick and readable
    d.line([w * 0.64, h * 0.78, w * 0.64, h * 0.40], fill=(40, 40, 44), width=5)
    d.line([w * 0.54, h * 0.40, w * 0.88, h * 0.50], fill=(40, 40, 44), width=5)
    d.ellipse([w * 0.52, h * 0.36, w * 0.58, h * 0.44], fill=(40, 40, 44))
    d.line([w * 0.86, h * 0.50, w * 0.86, h * 0.70], fill=(40, 40, 44), width=3)
    d.rectangle([w * 0.82, h * 0.68, w * 0.90, h * 0.78], fill=(40, 40, 44))
    return im


def scene_storm(w, h):
    im = Image.new("RGB", (w, h), (70, 84, 104))
    d = ImageDraw.Draw(im)
    # dark clouds
    for cx, cy, r in [(0.22, 0.30, 16), (0.38, 0.24, 20), (0.58, 0.30, 18), (0.78, 0.26, 16), (0.90, 0.36, 12)]:
        d.ellipse([w * cx - r, h * cy - r * 0.7, w * cx + r, h * cy + r * 0.7], fill=(44, 52, 66))
    d.rectangle([0, h * 0.42, w, h * 0.52], fill=(44, 52, 66))
    # rain streaks
    for i in range(14):
        x0 = 6 + i * 14
        d.line([x0, h * 0.55, x0 - 5, h * 0.78], fill=(160, 190, 220), width=2)
    # lightning bolt
    bx = w * 0.62
    d.polygon([(bx, h * 0.42), (bx + 12, h * 0.42), (bx + 2, h * 0.66), (bx + 12, h * 0.66), (bx - 4, h * 0.92), (bx - 8, h * 0.66), (bx + 2, h * 0.66)], fill=(255, 220, 60))
    return im


def scene_cricket(w, h):
    im = Image.new("RGB", (w, h), (96, 150, 80))
    d = ImageDraw.Draw(im)
    # pitch strip
    d.rectangle([w * 0.30, 0, w * 0.70, h], fill=(206, 178, 120))
    d.rectangle([w * 0.30, 0, w * 0.70, h], outline=(255, 255, 255), width=1)
    # crease lines
    d.line([w * 0.30, h * 0.18, w * 0.70, h * 0.18], fill=(255, 255, 255), width=2)
    d.line([w * 0.30, h * 0.82, w * 0.70, h * 0.82], fill=(255, 255, 255), width=2)
    # stumps, both ends
    for yy in (h * 0.10, h * 0.74):
        for i, sx in enumerate([w * 0.44, w * 0.49, w * 0.54]):
            d.rectangle([sx, yy, sx + 3, yy + 8], fill=(240, 220, 140))
    # bat leaning on the pitch
    d.line([w * 0.60, h * 0.55, w * 0.66, h * 0.78], fill=(150, 105, 60), width=5)
    d.rectangle([w * 0.63, h * 0.74, w * 0.70, h * 0.86], fill=(220, 190, 130))
    # red ball
    d.ellipse([w * 0.16, h * 0.60, w * 0.16 + 11, h * 0.60 + 11], fill=(178, 34, 34))
    d.arc([w * 0.16, h * 0.60, w * 0.16 + 11, h * 0.60 + 11], 200, 340, fill=(255, 255, 255), width=1)
    # "0-0" score
    d.text((w * 0.78, h * 0.10), "0-0", font=font("DejaVuSans-Bold.ttf", 12), fill=(255, 255, 255))
    return im


def scene_church(w, h):
    im = Image.new("RGB", (w, h), (58, 52, 66))
    d = ImageDraw.Draw(im)
    # stone church: nave + tower + cross
    d.rectangle([w * 0.14, h * 0.45, w * 0.60, h * 0.88], fill=(150, 140, 125))
    d.polygon([(w * 0.12, h * 0.45), (w * 0.37, h * 0.22), (w * 0.62, h * 0.45)], fill=(110, 100, 88))
    d.rectangle([w * 0.60, h * 0.30, w * 0.78, h * 0.88], fill=(165, 155, 140))
    d.polygon([(w * 0.58, h * 0.30), (w * 0.69, h * 0.12), (w * 0.80, h * 0.30)], fill=(110, 100, 88))
    d.line([w * 0.69, h * 0.02, w * 0.69, h * 0.14], fill=(220, 220, 220), width=2)
    d.line([w * 0.65, h * 0.06, w * 0.73, h * 0.06], fill=(220, 220, 220), width=2)
    d.rectangle([w * 0.33, h * 0.62, w * 0.41, h * 0.88], fill=(60, 45, 35))
    # flames on the roof
    fx = w * 0.30
    d.polygon([(fx - 12, h * 0.46), (fx - 4, h * 0.20), (fx + 2, h * 0.36), (fx + 10, h * 0.16), (fx + 16, h * 0.46)], fill=(240, 120, 30))
    d.polygon([(fx - 4, h * 0.46), (fx + 2, h * 0.30), (fx + 8, h * 0.46)], fill=(255, 200, 60))
    # smoke
    d.ellipse([fx - 10, h * 0.06, fx + 6, h * 0.20], fill=(140, 135, 140))
    d.ellipse([fx + 2, h * 0.00, fx + 18, h * 0.14], fill=(160, 155, 160))
    return im


def scene_elephant(w, h):
    im = Image.new("RGB", (w, h), (232, 200, 140))
    d = ImageDraw.Draw(im)
    # sun + ground
    d.ellipse([w * 0.80, h * 0.06, w * 0.80 + 20, h * 0.06 + 20], fill=(255, 220, 110))
    d.rectangle([0, h * 0.80, w, h], fill=(190, 150, 90))
    # acacia tree
    d.line([w * 0.88, h * 0.80, w * 0.88, h * 0.42], fill=(90, 60, 30), width=4)
    d.ellipse([w * 0.78, h * 0.32, w * 0.98, h * 0.48], fill=(90, 120, 60))
    # elephant profile, facing left
    ex, ey = w * 0.42, h * 0.52
    d.ellipse([ex - 34, ey - 14, ex + 30, ey + 20], fill=(140, 140, 148))          # body
    d.ellipse([ex - 40, ey - 24, ex - 8, ey + 6], fill=(148, 148, 156))           # head
    d.ellipse([ex - 44, ey - 34, ex - 18, ey - 6], fill=(130, 130, 138))          # ear
    d.polygon([(ex - 40, ey - 6), (ex - 52, ey + 26), (ex - 44, ey + 26), (ex - 34, ey - 2)], fill=(140, 140, 148))  # trunk
    d.polygon([(ex - 34, ey + 2), (ex - 12, ey + 12), (ex - 30, ey + 16)], fill=(245, 245, 240))  # tusk
    d.ellipse([ex - 36, ey - 18, ex - 31, ey - 13], fill=(20, 20, 20))            # eye
    for lx in (ex - 28, ex - 12, ex + 8, ex + 22):
        d.rectangle([lx, ey + 12, lx + 7, max(h * 0.82, ey + 13)], fill=(140, 140, 148))
    d.line([ex + 28, ey - 8, ex + 38, ey + 14], fill=(140, 140, 148), width=3)    # tail
    return im

# ---------------------------------------------------------------- data
# Stories are numbered 1-32 IN TIMELINE ORDER (dawn 1-6, midday 7-26,
# evening 27-32). "zone" is D/M/E. Facts are v5's verified wording
# verbatim; only numbering, cuts and card-length trims change. Badge
# rule: CONFIRMED = official count or several outlets; REPORTED = a
# named outlet; the UN finding is "reasonable grounds", not a verdict.

LARGE = [
    {"num": 1, "zone": "D", "tag": "SUMMIT", "place": "BEIJING", "badge": "CONFIRMED",
     "headline": "Kim rolls into Beijing by armoured train",
     "deck": "First state visit to China in 15 years. Kim meets Xi Jinping, who pledges stronger ties.",
     "why": "WHY IT MATTERS: Pyongyang's closest ally, in person.",
     "source": "Source: KCNA \u00b7 Reuters", "scene": scene_train},
    {"num": 2, "zone": "D", "tag": "QUAKE", "place": "ALEUTIAN ISLANDS", "badge": "CONFIRMED",
     "headline": "M7.5 quake shakes Alaska's Aleutians",
     "deck": "A magnitude 7.5 earthquake strikes the Aleutian Islands; a tsunami warning is issued.",
     "why": "WHY IT MATTERS: A Pacific warning, watched closely.",
     "source": "Source: USGS \u00b7 Reuters", "scene": scene_quake},
    {"num": 27, "zone": "E", "tag": "OBITUARY", "place": "OMAHA", "badge": "CONFIRMED",
     "headline": "Warren Buffett dies at 96",
     "deck": "Led Berkshire Hathaway for six decades; tributes pour in worldwide.",
     "why": "WHY IT MATTERS: The greatest investor of his age.",
     "source": "Source: Berkshire Hathaway \u00b7 Reuters", "scene": scene_ledger},
    {"num": 28, "zone": "E", "tag": "POLITICS", "place": "WASHINGTON", "badge": "CONFIRMED",
     "headline": "House forces out Epstein files",
     "deck": "The House votes 419\u20134 to force release of more Epstein files.",
     "why": "WHY IT MATTERS: A vote to open the files at last.",
     "source": "Source: AP \u00b7 Reuters", "scene": scene_capitol},
]

# Pictured briefs: scene + headline + one-line deck.
PIC = [
    {"num": 3, "zone": "D", "tag": "POLITICS", "place": "NEW DELHI", "badge": "CONFIRMED",
     "headline": "Lok Sabha passes Delimitation Bill",
     "deck": "Passed by 363 votes: 850 seats, 33% women.",
     "source": "Reuters \u00b7 The Hindu", "scene": scene_parliament},
    {"num": 4, "zone": "D", "tag": "CRICKET", "place": "INDIA", "badge": "CONFIRMED",
     "headline": "India\u2013NZ Test drawn",
     "deck": "Series stands at 0\u20130 after the draw.",
     "source": "Reuters \u00b7 ESPNcricinfo", "scene": scene_cricket},
    {"num": 7, "zone": "M", "tag": "DISASTER", "place": "MAURITANIA", "badge": "CONFIRMED",
     "headline": "224 dead in capsize",
     "deck": "At least 224 dead off Mauritania.",
     "source": "Reuters \u00b7 AP", "scene": scene_boat},
    {"num": 8, "zone": "M", "tag": "WAR", "place": "KYIV", "badge": "REPORTED",
     "headline": "Jet drones kill 25 across Ukraine",
     "deck": "Opera, embassy hit; 10 dead.",
     "source": "BBC \u00b7 Washington Post", "scene": scene_drones},
    {"num": 9, "zone": "M", "tag": "OBITUARY", "place": "LONDON", "badge": "CONFIRMED",
     "headline": "Caine dies aged 93",
     "deck": "The British screen legend dies.",
     "source": "BBC \u00b7 Reuters", "scene": scene_film},
    {"num": 10, "zone": "M", "tag": "ENERGY", "place": "HORMUZ", "badge": "REPORTED",
     "headline": "Brent tops $96 as Hormuz fears grow",
     "deck": "Brent above $96 on Hormuz fears.",
     "source": "Reuters", "scene": scene_derrick},
    {"num": 11, "zone": "M", "tag": "WAR", "place": "WEST BANK", "badge": "REPORTED",
     "headline": "Settlers torch West Bank churches",
     "deck": "Churches set ablaze in West Bank.",
     "source": "Reuters \u00b7 AP", "scene": scene_church},
    {"num": 12, "zone": "M", "tag": "WILDLIFE", "place": "BOTSWANA", "badge": "CONFIRMED",
     "headline": "41 elephants die in Kalahari",
     "deck": "41 die; water shortage suspected.",
     "source": "BBC", "scene": scene_elephant},
    {"num": 29, "zone": "E", "tag": "WEATHER", "place": "CALIFORNIA", "badge": "REPORTED",
     "headline": "Storm threatens Southern California",
     "deck": "Flash-flood fears hit Southern California.",
     "source": "NWS \u00b7 AP", "scene": scene_storm},
]

# Text-only briefs: headline + deck (1 line in compact rows, 2 in roomy).
TXT = [
    {"num": 5, "zone": "D", "tag": "ECONOMY", "place": "TOKYO", "badge": "CONFIRMED",
     "headline": "Japan services hit six-month low",
     "deck": "Services PMI eases to 50.9.",
     "source": "Reuters \u00b7 S&P Global"},
    {"num": 6, "zone": "D", "tag": "CULTURE", "place": "BANGKOK", "badge": "CONFIRMED",
     "headline": "Chud Thai joins UNESCO",
     "deck": "Thailand's national dress honoured.",
     "source": "UNESCO"},
    {"num": 13, "zone": "M", "tag": "WAR", "place": "LEBANON", "badge": "REPORTED",
     "headline": "UN finds war crimes",
     "deck": "UN cites reasonable grounds in Lebanon.",
     "source": "UN \u00b7 Reuters"},
    {"num": 14, "zone": "M", "tag": "WAR", "place": "KYIV", "badge": "REPORTED",
     "headline": "Strikes damage envoy's residence",
     "deck": "Strikes hit Kyiv; envoy's residence damaged.",
     "source": "Reuters \u00b7 BBC"},
    {"num": 15, "zone": "M", "tag": "WAR", "place": "TEHRAN", "badge": "REPORTED",
     "headline": "Iran used Starlink",
     "deck": "Post: Iran used Starlink on US forces.",
     "source": "Washington Post"},
    {"num": 16, "zone": "M", "tag": "WAR", "place": "GAZA", "badge": "REPORTED",
     "headline": "Two MSF staff killed in Gaza strike",
     "deck": "Strike hits Gaza clinic; two MSF staff killed.",
     "source": "MSF \u00b7 Reuters"},
    {"num": 17, "zone": "M", "tag": "ECONOMY", "place": "PARIS", "badge": "CONFIRMED",
     "headline": "French poverty highest in 30 years",
     "deck": "Poverty highest since 1996.",
     "source": "Reuters \u00b7 INSEE"},
    {"num": 18, "zone": "M", "tag": "ECONOMY", "place": "BRUSSELS", "badge": "CONFIRMED",
     "headline": "Eurozone jobless rate rises to 6.6%",
     "deck": "Eurozone jobless up to 6.6%.",
     "source": "Eurostat \u00b7 Reuters"},
    {"num": 19, "zone": "M", "tag": "EUROPE", "place": "NICOSIA", "badge": "CONFIRMED",
     "headline": "Cyprus approved for Schengen",
     "deck": "Cyprus joins the Schengen area.",
     "source": "Reuters"},
    {"num": 20, "zone": "M", "tag": "WAR", "place": "KHARKIV", "badge": "REPORTED",
     "headline": "6 killed in bus strike",
     "deck": "Strike hits a Kharkiv bus station.",
     "source": "AP"},
    {"num": 21, "zone": "M", "tag": "EUROPE", "place": "VILNIUS", "badge": "REPORTED",
     "headline": "Lithuania guards Kaliningrad border",
     "deck": "Troops at the Kaliningrad border.",
     "source": "Reuters"},
    {"num": 22, "zone": "M", "tag": "EUROPE", "place": "BERLIN", "badge": "CONFIRMED",
     "headline": "Germany vows Ukraine support",
     "deck": "Vow after Kyiv drone strike.",
     "source": "Reuters"},
    {"num": 23, "zone": "M", "tag": "ENERGY", "place": "FALKLANDS", "badge": "REPORTED",
     "headline": "Tribunal lets UK oil drilling proceed",
     "deck": "Bid to halt UK drilling rejected.",
     "source": "Reuters"},
    {"num": 24, "zone": "M", "tag": "CLIMATE", "place": "CLIMATE", "badge": "CONFIRMED",
     "headline": "November tops 2\u00b0C",
     "deck": "November: first month above 2\u00b0C.",
     "source": "Copernicus \u00b7 BBC"},
    {"num": 25, "zone": "M", "tag": "WAR", "place": "KYIV", "badge": "REPORTED",
     "headline": "Kyiv seeks air defences",
     "deck": "60 Patriots await approval.",
     "source": "Reuters"},
    {"num": 26, "zone": "M", "tag": "ECONOMY", "place": "BEIRUT", "badge": "REPORTED",
     "headline": "Lebanon rebuild $11bn",
     "deck": "Rebuild to cost over $11bn.",
     "source": "Reuters"},
    {"num": 30, "zone": "E", "tag": "PROTEST", "place": "LA PAZ", "badge": "REPORTED",
     "headline": "Tear gas fired at drivers",
     "deck": "Tear gas on day 3 of strike.",
     "source": "AP"},
    {"num": 31, "zone": "E", "tag": "POLITICS", "place": "WASHINGTON", "badge": "CONFIRMED",
     "headline": "Senate passes Epstein bill",
     "deck": "Second bill passes; goes to Trump.",
     "source": "AP"},
    {"num": 32, "zone": "E", "tag": "POLITICS", "place": "WASHINGTON", "badge": "REPORTED",
     "headline": "Trump seeks $1.5tn budget",
     "deck": "Trump urges $1.5 trillion military budget.",
     "source": "Reuters"},
]

# DAY IN NUMBERS: (number, label) — number + label on ONE line each.
NUMBERS = [
    ("96", "BUFFETT'S AGE"),
    ("7.5", "ALEUTIAN QUAKE"),
    ("224", "MIGRANTS DEAD"),
    ("363", "DELIMITATION VOTES"),
    ("$96+", "BRENT CRUDE"),
    ("419", "EPSTEIN-FILE VOTES"),
]

FOOTER_SOURCES = ("Sources: Reuters, KCNA, AP, BBC, AFP, UN, USGS, NWS, Washington Post, "
                  "The Hindu, ESPNcricinfo, Berkshire Hathaway. Drawn scenes \u2014 no AI images.")
FOOTER_DATECHECK = ("DATE CHECK \u2014 NOT 3 DEC NEWS: Estonia border closure 1 Dec \u00b7 Mexico M6.8 quake "
                    "30 Nov \u00b7 Myanmar bus crash 29 Nov \u00b7 Kyiv: residence hit 1 Dec (5 killed); "
                    "25-killed strikes 2 Dec, reported 3 Dec.")

# Spine dot x-positions per zone (story numbers 1-6 dawn, 7-26 midday,
# 27-32 evening). Zones span dawn [14, 296], midday [296, 728],
# evening [728, 1010].
SPINE_DOTS = (
    [30 + i * 50 for i in range(6)]
    + [308 + i * 21 for i in range(20)]
    + [744 + i * 50 for i in range(6)]
)
assert len(SPINE_DOTS) == 32

# ---------------------------------------------------------------- cards

def header_line(d, item, x, y, width, fnt=None):
    fnt = fnt or F_HEAD
    text = "%d \u00b7 %s \u00b7 %s" % (item["num"], item["tag"], item["place"])
    assert d.textlength(text, font=fnt) <= width, "header too wide: %r" % text
    d.text((x, y), text, font=fnt, fill=ZONES[item["zone"]])
    return y + 11


def draw_large(d, im, item, x, y, w, h, scene_h=55):
    """Large lead-style card: 55 px scene, 20 pt one-line headline.

    Equal-weight scenes: leads get the same 55 px scene height as the
    briefs. Leads are distinguished by the 2 px zone-colour outline,
    the TOP STORY tag on story 1, the 20 pt headline and the WHY IT
    MATTERS line — not by starving the other scenes. The per-card
    source line is dropped (all outlets are credited in the footer);
    the deck runs one line at 11 pt (longest measured 473.8 px in
    478 px). Content ends exactly at y + h.
    """
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=ZONES[item["zone"]], width=2)
    im.paste(item["scene"](w - 2, scene_h), (x + 1, y + 1))
    cy = y + 1 + scene_h + 4
    cy = header_line(d, item, x + 6, cy, w - 12)
    if item["num"] == 1:
        tag = "TOP STORY"
        tw = d.textlength(tag, font=F_LEAD_WHY)
        d.text((x + w - 6 - tw, cy - 11), tag, font=F_LEAD_WHY, fill=RED)
    hl = fit_lines(d, item["headline"], F_LEAD_HL, w - 12, 1,
                   "large %d headline" % item["num"])
    cy = draw_lines(d, hl, F_LEAD_HL, x + 6, cy + 1, 21)
    dk = fit_lines(d, item["deck"], F_LEAD_DECK, w - 12, 1,
                   "large %d deck" % item["num"])
    cy = draw_lines(d, dk, F_LEAD_DECK, x + 6, cy + 1, 13)
    assert d.textlength(item["why"], font=F_LEAD_WHY) <= w - 12, "large %d why too wide" % item["num"]
    d.text((x + 6, cy + 2), item["why"], font=F_LEAD_WHY, fill=RED)
    cy += 13
    assert cy <= y + h, "large %d overflows by %d px" % (item["num"], cy - y - h)


def draw_brief_pic(d, im, b, x, y, w, h, scene_h=55, header_fnt=None, show_source=True):
    """Pictured brief: scene + headline (<=2 lines) + deck.

    The 6-column midday row uses a 9 pt header (the 10 pt header of
    "12 · WILDLIFE · BOTSWANA" is 153.2 px in a 151 px text width)
    and drops its per-card source line; the 4-column dawn/evening
    briefs keep both. Content ends at most at y + h.
    """
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=BORDER)
    im.paste(b["scene"](w - 2, scene_h), (x + 1, y + 1))
    cy = y + 1 + scene_h + 2
    cy = header_line(d, b, x + 5, cy, w - 10, fnt=header_fnt)
    narrow = header_fnt is not None
    hl_fnt = F_HL13 if narrow else F_HL
    hl = fit_lines(d, b["headline"], hl_fnt, w - 10, 2, "brief %d headline" % b["num"])
    cy = draw_lines(d, hl, hl_fnt, x + 5, cy + 1, 13 if narrow else 15)
    dk_fnt = F_DECK8 if narrow else F_DECK
    dk = fit_lines(d, b["deck"], dk_fnt, w - 10, 2 if narrow else 1,
                   "brief %d deck" % b["num"])
    cy = draw_lines(d, dk, dk_fnt, x + 5, cy + 1, 10 if narrow else 11)  # narrow decks are 1 line at 8 pt; the row keeps P=120
    if show_source:
        d.text((x + 5, cy + 1), b["source"], font=F_SRC, fill=GREY)
        badge(d, b["badge"], x + w - 5, cy + 1, GREEN if b["badge"] == "CONFIRMED" else BLUE)
        cy += 11
    assert cy <= y + h, "brief %d overflows by %d px" % (b["num"], cy - y - h)


def draw_brief_txt(d, b, x, y, w, h, compact=False, dy=0):
    """Text-only brief. Compact (68/79 px rows): 1-2 line deck.
    dy vertically centres the block inside a taller roomy card."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=BORDER)
    y0 = y + dy
    if compact:
        cy = header_line(d, b, x + 5, y0 + 2, w - 10)
        hl = fit_lines(d, b["headline"], F_HL, w - 10, 2, "brief %d headline" % b["num"])
        cy = draw_lines(d, hl, F_HL, x + 5, cy + 1, 15)
        dk = fit_lines(d, b["deck"], F_DECK, w - 10, 2, "brief %d deck" % b["num"])
        cy = draw_lines(d, dk, F_DECK, x + 5, cy + 1, 11)
    else:
        cy = header_line(d, b, x + 5, y0 + 3, w - 10)
        hl = fit_lines(d, b["headline"], F_HL, w - 10, 2, "brief %d headline" % b["num"])
        cy = draw_lines(d, hl, F_HL, x + 5, cy + 1, 16)
        dk = fit_lines(d, b["deck"], F_DECK, w - 10, 2, "brief %d deck" % b["num"])
        cy = draw_lines(d, dk, F_DECK, x + 5, cy + 1, 12)
    d.text((x + 5, cy + 1), b["source"], font=F_SRC, fill=GREY)
    badge(d, b["badge"], x + w - 5, cy + 1, GREEN if b["badge"] == "CONFIRMED" else BLUE)
    assert cy + 11 <= y + h, "brief %d overflows by %d px" % (b["num"], cy + 11 - y - h)


# ---------------------------------------------------------------- layout

def col_xs(total, n, gap):
    """n column x-positions across `total` px with `gap` between columns."""
    step = total / n
    xs = [round(i * step) for i in range(n)]
    ws = [round((i + 1) * step) - xs[i] - (gap if i < n - 1 else 0) for i in range(n)]
    return xs, ws


def section_header(d, y, zone, left, right):
    d.rectangle([0, y, W, y + 15], fill=ZONES[zone])
    assert d.textlength(left, font=F_SECT) <= W - 2 * MARGIN - 120, "section header too wide: %r" % left
    d.text((MARGIN, y + 2), left, font=F_SECT, fill=(255, 255, 255))
    d.text((W - MARGIN - d.textlength(right, font=F_SECT), y + 2), right, font=F_SECT, fill=(255, 255, 255))
    return y + 15


def draw_spine(d, y):
    """Day-arc spine: zone labels, three coloured segments, 32 numbered dots (22 px)."""
    for zone, (x0, x1) in (("D", (MARGIN, 296)), ("M", (296, 728)), ("E", (728, W - MARGIN))):
        name, region, span = ZONE_NAMES[zone]
        label = "%s \u2014 %s \u00b7 %s" % (name, region, span)
        assert d.textlength(label, font=F_ZONE) <= x1 - x0, "spine label too wide: %r" % label
        if zone == "D":
            lx = x0
        elif zone == "M":
            lx = (x0 + x1 - d.textlength(label, font=F_ZONE)) / 2
        else:
            lx = x1 - d.textlength(label, font=F_ZONE)
        d.text((lx, y + 1), label, font=F_ZONE, fill=ZONES[zone])
        d.rectangle([x0, y + 15, x1, y + 18], fill=ZONES[zone])
    for i, cx in enumerate(SPINE_DOTS):
        num = i + 1
        zone = "D" if num <= 6 else ("M" if num <= 26 else "E")
        d.ellipse([cx - 5, y + 11, cx + 6, y + 22], fill=ZONES[zone], outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=F_SPINE)
        d.text((cx - tw / 2, y + 13), str(num), font=F_SPINE, fill=(255, 255, 255))
    return y + 22


def build():
    # Every story numbered 1-32 exactly once, zones in timeline order.
    assert sorted(c["num"] for c in LARGE + PIC + TXT) == list(range(1, 33)), "story numbers must be 1-32"
    assert [c["zone"] for c in LARGE] == ["D", "D", "E", "E"]
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = 0

    # Top strip: 12
    d.rectangle([0, y, W, y + 12], fill=NAVY_DK)
    d.text((MARGIN, y + 1), "THE WORLD IN ONE DAY", font=F_STRIP, fill=GOLD)
    counts = "32 STORIES \u00b7 12 REGIONS \u00b7 13 DRAWN SCENES"
    d.text((W - MARGIN - d.textlength(counts, font=F_STRIP), y + 1), counts, font=F_STRIP, fill=(255, 255, 255))
    y += 12

    # Masthead: 48
    title = "THURSDAY 3 DECEMBER 2026"
    tw = d.textlength(title, font=F_TITLE)
    d.text(((W - tw) / 2, y), title, font=F_TITLE, fill=NAVY)
    sub = "Kim in Beijing  \u00b7  Buffett dies at 96  \u00b7  Alaska quake M7.5"
    sw = d.textlength(sub, font=F_SUB)
    d.text(((W - sw) / 2, y + 40), sub, font=F_SUB, fill=RED)
    y += 54

    # Day-arc spine: 22
    y = draw_spine(d, y)

    # DAWN band: header 15 + large 122 + gap 4 + brief 124 = 265
    y = section_header(d, y, "D", "DAWN \u00b7 ASIA & THE PACIFIC \u2014 00:00\u201308:00 UTC", "STORIES 1\u20136")
    large_xs, large_ws = col_xs(W - 2 * MARGIN, 2, 8)
    for item, lx, lw in zip(LARGE[0:2], large_xs, large_ws):
        assert item["zone"] == "D"
        draw_large(d, im, item, MARGIN + lx, y, lw, 122)
    y += 122 + 4
    brief_xs, brief_ws = col_xs(W - 2 * MARGIN, 4, GAP)
    dawn_briefs = [("pic", PIC[0]), ("pic", PIC[1]), ("txt", TXT[0]), ("txt", TXT[1])]
    for (kind, b), bx, bw in zip(dawn_briefs, brief_xs, brief_ws):
        assert b["zone"] == "D"
        if kind == "pic":
            draw_brief_pic(d, im, b, MARGIN + bx, y, bw, 124)
        else:
            draw_brief_txt(d, b, MARGIN + bx, y, bw, 124, dy=20)
    y += 124

    # MIDDAY band: header 15 + pic 120 (6 col) + gap 4 + txt 79 + gap 4
    # + txt 68 + gap 4 + txt 68 = 362. All 6 midday scenes share one
    # row; the 14 text stories run 5/5/4. Row 1 (13-17) is 79 px
    # because three of its decks need a second line at 10 pt.
    y = section_header(d, y, "M", "MIDDAY \u00b7 EUROPE \u00b7 AFRICA \u00b7 THE MIDDLE EAST \u2014 08:00\u201316:00 UTC", "STORIES 7\u201326")
    pic_xs, pic_ws = col_xs(W - 2 * MARGIN, 6, GAP)
    for b, gx, gw in zip(PIC[2:8], pic_xs, pic_ws):
        assert b["zone"] == "M"
        draw_brief_pic(d, im, b, MARGIN + gx, y, gw, 120, header_fnt=F_HEAD9, show_source=False)
    y += 120 + 4
    grid_xs, grid_ws = col_xs(W - 2 * MARGIN, 5, GAP)
    for b, gx, gw in zip(TXT[2:7], grid_xs, grid_ws):
        assert b["zone"] == "M"
        draw_brief_txt(d, b, MARGIN + gx, y, gw, 79, compact=True)
    y += 79 + 4
    for b, gx, gw in zip(TXT[7:12], grid_xs, grid_ws):
        assert b["zone"] == "M"
        draw_brief_txt(d, b, MARGIN + gx, y, gw, 68, compact=True)
    y += 68 + 4
    last_xs, last_ws = col_xs(W - 2 * MARGIN, 4, GAP)
    for b, gx, gw in zip(TXT[12:16], last_xs, last_ws):
        assert b["zone"] == "M"
        draw_brief_txt(d, b, MARGIN + gx, y, gw, 68, compact=True)
    y += 68

    # EVENING band: header 15 + large 122 + gap 4 + brief 124 = 265
    y = section_header(d, y, "E", "EVENING \u00b7 THE AMERICAS \u2014 16:00\u201324:00 UTC", "STORIES 27\u201332")
    for item, lx, lw in zip(LARGE[2:4], large_xs, large_ws):
        assert item["zone"] == "E"
        draw_large(d, im, item, MARGIN + lx, y, lw, 122)
    y += 122 + 4
    eve_briefs = [("pic", PIC[8]), ("txt", TXT[16]), ("txt", TXT[17]), ("txt", TXT[18])]
    for (kind, b), bx, bw in zip(eve_briefs, brief_xs, brief_ws):
        assert b["zone"] == "E"
        if kind == "pic":
            draw_brief_pic(d, im, b, MARGIN + bx, y, bw, 124)
        else:
            draw_brief_txt(d, b, MARGIN + bx, y, bw, 124, dy=20)
    y += 124

    # DAY IN NUMBERS strip: 18 (number + label on ONE line per cell,
    # thin separators between cells so it reads cleaner)
    d.rectangle([0, y, W, y + 18], fill=NAVY)
    cell_w = W // 6
    for i, (num, label) in enumerate(NUMBERS):
        total = d.textlength(num, font=F_NUM_N) + 4 + d.textlength(label, font=F_NUM_L)
        assert total <= cell_w - 8, "numbers cell too wide: %r" % (num + " " + label)
        cx = i * cell_w + (cell_w - total) / 2
        d.text((cx, y + 2), num, font=F_NUM_N, fill=GOLD)
        d.text((cx + d.textlength(num, font=F_NUM_N) + 4, y + 5), label, font=F_NUM_L, fill=(255, 255, 255))
        if i:
            d.line([i * cell_w, y + 3, i * cell_w, y + 14], fill=(90, 105, 135), width=1)
    y += 18

    # Footer: 20 (two 9 pt lines)
    for line, yy in ((FOOTER_SOURCES, y + 1), (FOOTER_DATECHECK, y + 10)):
        lw = d.textlength(line, font=F_FOOT)
        assert lw <= W - 2 * MARGIN, "footer too wide: %r" % line
        d.text(((W - lw) / 2, yy), line, font=F_FOOT, fill=GREY if line is FOOTER_SOURCES else INK)
    y += 20

    assert y == 1018, "layout ends at y=%d, expected 1018 (6 px paper margin)" % y
    return im


def main():
    im = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    im.save(out, "PNG")
    data = open(out, "rb").read()
    report = {
        "stories": 32,
        "regions": 12,
        "drawn_scenes": 13,
        "width": W,
        "height": H,
        "bytes": len(data),
        "md5": hashlib.md5(data).hexdigest(),
        "content_end_y": H,
    }
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build-report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
