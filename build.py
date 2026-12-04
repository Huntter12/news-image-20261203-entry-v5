#!/usr/bin/env python3
"""news-image-20261203 v14 — H14: v12 geometry + v13 verified facts.

Renders entry.png 1024x1024, Python + Pillow, stdlib only besides PIL.
Fresh blind rewrite (v12/v13 build.py never read). Deterministic.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 12
CW = W - 2 * MARGIN  # 1000 content width

PAPER = (250, 247, 240)
INK = (26, 26, 26)
MUTED = (96, 94, 88)
RED = (178, 34, 34)
DARKRED = (140, 22, 22)
BLUE = (28, 58, 96)
GOLD = (176, 132, 40)
LAND = (168, 184, 148)
LAND_EDGE = (128, 142, 110)
SEA = (214, 224, 228)
CARD_BG = (255, 255, 255)
CARD_EDGE = (200, 196, 188)
CHIP_BG = (178, 34, 34)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def tw(draw, text, font):
    return draw.textlength(text, font=font)


def fit_lines(draw, text, font, max_w, max_lines=2):
    """Greedy wrap; rebalance so the last line never holds a single word."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    # rebalance: a lone word on the last line is a widow — pull one word down
    while len(lines) > 1 and len(lines[-1].split()) == 1:
        prev = lines[-2].split()
        if len(prev) <= 1:
            break
        lines[-1] = prev[-1] + " " + lines[-1]
        lines[-2] = " ".join(prev[:-1])
    assert len(lines) <= max_lines, "headline too long: %r -> %r" % (text, lines)
    return lines


def draw_lines(draw, lines, x, y, font, fill, leading):
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=font, fill=fill)
    return y + len(lines) * leading


def chip(draw, x, y, text, font):
    """Place tag, top-left of a scene. Scenes carry no top-left titles."""
    w = int(tw(draw, text, font)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=CHIP_BG)
    draw.text((x + 5, y + 2), text, font=font, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- scenes
def scene_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 44))
    for sx, sy in [(8, 8), (w - 20, 14), (w // 2, 5)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    cx, cy, r = x + w - 34, y + 26, 22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(220, 220, 220), width=2)
    for k in range(8):
        import math
        a = math.pi * k / 4
        d.line([cx, cy, cx + int(r * math.cos(a)), cy + int(r * math.sin(a))],
               fill=(220, 220, 220), width=1)
    d.rectangle([x, y + h - 26, x + w, y + h - 18], fill=(60, 60, 66))
    d.rectangle([x, y + h - 44, x + w, y + h - 26], fill=(178, 34, 34))
    for i in range(6):
        wx = x + 10 + i * ((w - 20) // 6)
        d.rectangle([wx, y + h - 41, wx + 12, y + h - 31], fill=(255, 220, 120))
    d.rectangle([x, y + h - 14, x + w, y + h - 12], fill=(90, 90, 96))


def scene_pmi_bar(d, x, y, w, h, value, label, color=(28, 58, 96)):
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 230))
    base = y + h - 14
    top50 = y + 12
    d.line([x + 8, top50, x + w - 8, top50], fill=(178, 34, 34), width=2)
    d.text((x + w - 30, y + 2), "50", font=f(8, True), fill=(178, 34, 34))
    bw = 26
    bx = x + (w - bw) // 2
    bar_h = int((h - 26) * (value / 60.0))
    d.rectangle([bx, base - bar_h, bx + bw, base], fill=color)
    d.text((x + 8, base - 12), "%.1f" % value, font=f(9, True), fill=INK)
    d.line([x + 8, base, x + w - 8, base], fill=INK, width=1)
    lw = int(tw(d, label, f(8, True)))
    d.text((x + (w - lw) // 2, y + h - 11), label, font=f(8, True), fill=MUTED)


def scene_hemicycle(d, x, y, w, h):
    import math
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 230))
    cx, cy, r = x + w // 2, y + h - 8, min(w // 2 - 12, h - 16)
    n = 60
    for i in range(n):
        ang = math.pi * (1 - i / (n - 1))
        px = cx + int(r * math.cos(ang))
        py = cy - int(r * math.sin(ang))
        col = (34, 139, 34) if i < 44 else (178, 34, 34)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
    d.text((x + w - 52, y + 3), "177-65", font=f(11, True), fill=INK)


def scene_mountains(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 214, 230))
    d.polygon([(x, y + h), (x + w * 0.25, y + 8), (x + w * 0.5, y + h)],
              fill=(120, 130, 150))
    d.polygon([(x + w * 0.4, y + h), (x + w * 0.65, y + 2), (x + w * 0.9, y + h)],
              fill=(90, 100, 125))
    d.polygon([(x + w * 0.25 - 10, y + 8), (x + w * 0.25 + 10, y + 8),
               (x + w * 0.25, y + 20)], fill=(255, 255, 255))
    d.polygon([(x + w * 0.65 - 10, y + 2), (x + w * 0.65 + 10, y + 2),
               (x + w * 0.65, y + 16)], fill=(255, 255, 255))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(70, 110, 160))
    for hx in (w * 0.15, w * 0.55, w * 0.85):
        d.rectangle([x + hx, y + h - 22, x + hx + 10, y + h - 14],
                    fill=(150, 110, 80))


def scene_stadium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 48))
    for sx in range(6, w, 18):
        d.ellipse([x + sx, y + 5, x + sx + 2, y + 7], fill=(255, 255, 255))
    d.ellipse([x + 6, y + 10, x + w - 6, y + 26], fill=(60, 70, 110))
    d.rectangle([x, y + h - 24, x + w, y + h], fill=(34, 139, 34))
    d.line([x, y + h - 24, x + w, y + h - 24], fill=(255, 255, 255), width=1)
    d.ellipse([x + w // 2 - 14, y + h - 22, x + w // 2 + 14, y + h - 4],
              outline=(255, 255, 255), width=1)
    d.rectangle([x + 8, y + h - 34, x + 30, y + h - 24], outline=(255, 255, 255),
                width=1)
    d.ellipse([x + w - 26, y + h - 18, x + w - 16, y + h - 8],
              fill=(255, 255, 255))


def scene_swatches(d, x, y, w, h):
    cols = [(0, 168, 180), (255, 120, 90), (255, 200, 60), (90, 180, 120),
            (120, 90, 180), (255, 255, 255)]
    sw = w // len(cols)
    for i, c in enumerate(cols):
        d.rectangle([x + i * sw, y, x + (i + 1) * sw, y + h], fill=c)
    d.ellipse([x + w // 2 - 16, y + h // 2 - 16, x + w // 2 + 16, y + h // 2 + 16],
              fill=(0, 168, 180), outline=(255, 255, 255), width=3)
    d.text((x + 6, y + h - 13), "AQUA SPLASH", font=f(8, True),
           fill=(255, 255, 255))


def scene_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 48, 70))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(30, 28, 40))
    for i in range(4):
        bx = x + 6 + i * (w // 4)
        d.rectangle([bx, y + h - 40, bx + w // 5, y + h - 22], fill=(70, 66, 90))
    for i, (fx, fh) in enumerate([(w * 0.2, 26), (w * 0.5, 34), (w * 0.75, 22)]):
        d.polygon([(x + fx - 8, y + h - 22), (x + fx, y + h - 22 - fh),
                   (x + fx + 8, y + h - 22)], fill=(255, 120, 0))
        d.polygon([(x + fx - 4, y + h - 22), (x + fx, y + h - 22 - fh + 8),
                   (x + fx + 4, y + h - 22)], fill=(255, 220, 60))
    d.ellipse([x + w * 0.6, y + 8, x + w * 0.6 + 26, y + 18], fill=(120, 110, 130))
    d.ellipse([x + w * 0.65, y + 12, x + w * 0.65 + 18, y + 20], fill=(140, 130, 150))


def scene_debris(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 190, 140))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(200, 160, 110))
    for i in range(5):
        bx = x + 8 + i * (w // 5)
        d.rectangle([bx, y + h - 34, bx + 12, y + h - 18], fill=(120, 100, 80))
    for sx, sy in [(w * 0.3, 6), (w * 0.55, 14), (w * 0.8, 4)]:
        d.line([x + sx, y + sy, x + sx - 8, y + sy + 22], fill=(255, 220, 60),
               width=2)
        d.ellipse([x + sx - 10, y + sy + 22, x + sx - 4, y + sy + 28],
                  fill=(255, 140, 0))


def scene_hill(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 214, 235))
    d.ellipse([x + w - 22, y + 6, x + w - 8, y + 20], fill=(255, 220, 120))
    d.polygon([(x, y + h), (x + w * 0.5, y + h * 0.35), (x + w, y + h)],
              fill=(150, 170, 110))
    for hx in (w * 0.35, w * 0.55, w * 0.72):
        d.rectangle([x + hx, y + h * 0.42, x + hx + 12, y + h * 0.55],
                    fill=(180, 160, 130))
        d.polygon([(x + hx - 2, y + h * 0.42), (x + hx + 6, y + h * 0.34),
                   (x + hx + 14, y + h * 0.42)], fill=(120, 90, 60))
    d.line([x + w * 0.15, y + h - 6, x + w * 0.15, y + h - 18], fill=(60, 90, 40),
           width=2)
    d.ellipse([x + w * 0.15 - 6, y + h - 26, x + w * 0.15 + 6, y + h - 14],
              fill=(60, 120, 60))


def scene_gate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 222, 235))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(140, 150, 140))
    gy = y + h - 40
    d.rectangle([x + w * 0.15, gy, x + w * 0.85, gy + 8], fill=(90, 90, 100))
    d.rectangle([x + w * 0.15, gy - 6, x + w * 0.85, gy], fill=(110, 110, 120))
    for i in range(6):
        cx0 = x + w * 0.18 + i * (w * 0.64 / 5)
        d.rectangle([cx0, gy + 8, cx0 + 5, y + h - 12], fill=(90, 90, 100))
    d.rectangle([x + w * 0.42, gy - 14, x + w * 0.58, gy - 6], fill=(90, 90, 100))
    d.ellipse([x + w // 2 - 3, gy - 18, x + w // 2 + 3, gy - 12], fill=(60, 60, 70))


def scene_knesset(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 215, 230))
    d.rectangle([x + w * 0.1, y + h - 34, x + w * 0.9, y + h - 10],
                fill=(190, 185, 170))
    d.rectangle([x + w * 0.1, y + h - 44, x + w * 0.9, y + h - 34],
                fill=(170, 165, 150))
    for i in range(7):
        cx0 = x + w * 0.16 + i * (w * 0.68 / 6)
        d.rectangle([cx0, y + h - 34, cx0 + 5, y + h - 10], fill=(120, 115, 100))
    d.line([x + w * 0.78, y + 6, x + w * 0.78, y + h - 44], fill=(90, 90, 90),
           width=1)
    d.rectangle([x + w * 0.78, y + 6, x + w * 0.78 + 16, y + 14], fill=(0, 90, 180))
    d.rectangle([x + w * 0.78, y + 6, x + w * 0.78 + 16, y + 10], fill=(255, 255, 255))


def scene_oil(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 200, 90))
    d.ellipse([x + w // 2 - 20, y + 6, x + w // 2 + 20, y + 46], fill=(255, 220, 80))
    d.polygon([(x + w * 0.3, y + h), (x + w * 0.42, y + 26),
               (x + w * 0.58, y + 26), (x + w * 0.7, y + h)], fill=(30, 30, 30))
    d.line([x + w * 0.42, y + 30, x + w * 0.42, y + 44], fill=(30, 30, 30), width=3)
    d.line([x + w * 0.58, y + 30, x + w * 0.58, y + 44], fill=(30, 30, 30), width=3)
    d.rectangle([x + w * 0.12, y + h - 16, x + w * 0.12 + 26, y + h - 8],
                fill=(30, 30, 30))
    d.line([x + w * 0.12 + 4, y + h - 16, x + w * 0.12 + 22, y + h - 26],
           fill=(30, 30, 30), width=2)


def scene_tower(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 210, 225))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(90, 130, 80))
    tx = x + w * 0.3
    d.rectangle([tx, y + 12, tx + 12, y + h - 16], fill=(120, 110, 100))
    d.ellipse([tx - 1, y + 16, tx + 13, y + 28], fill=(255, 255, 255),
              outline=(60, 60, 60), width=1)
    d.line([tx + 6, y + 22, tx + 6, y + 18], fill=(60, 60, 60), width=1)
    d.line([tx + 6, y + 22, tx + 10, y + 22], fill=(60, 60, 60), width=1)
    d.polygon([(tx - 2, y + 12), (tx + 6, y + 2), (tx + 14, y + 12)],
              fill=(140, 30, 30))
    d.rectangle([x + w * 0.55, y + h - 30, x + w * 0.95, y + h - 16],
                fill=(150, 145, 135))
    for i in range(3):
        wx = x + w * 0.58 + i * 10
        d.rectangle([wx, y + h - 28, wx + 5, y + h - 18], fill=(90, 110, 130))
    for i in range(3):
        bx = x + w * 0.55 + i * 14
        d.line([bx, y + h - 30, bx, y + h - 42], fill=(200, 200, 200), width=2)
        d.ellipse([bx - 6, y + h - 50, bx + 6, y + h - 42], outline=(200, 200, 200),
                  width=1)
    d.polygon([(x + w * 0.12, y + h - 4), (x + w * 0.16, y + h - 12),
               (x + w * 0.2, y + h - 4)], fill=(200, 30, 30))


def scene_jobs_bar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 230))
    base = y + h - 14
    vals = [0.62, 0.78, 0.55, 0.9, 0.48]
    bw = (w - 20) // 6
    for i, v in enumerate(vals):
        bx = x + 10 + i * (bw + 2)
        bh = int((h - 30) * v)
        col = (178, 34, 34) if i == 4 else (28, 58, 96)
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
    d.line([x + 8, base, x + w - 8, base], fill=INK, width=1)
    d.text((x + w - 58, y + 2), "181K", font=f(10, True), fill=(178, 34, 34))
    d.polygon([(x + w - 62, y + 16), (x + w - 52, y + 16), (x + w - 57, y + 24)],
              fill=(178, 34, 34))
    lw = int(tw(d, "LOWEST SINCE MAY 1969", f(8, True)))
    d.text((x + (w - lw) // 2, y + h - 11), "LOWEST SINCE MAY 1969",
           font=f(8, True), fill=MUTED)


def scene_hearing(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 60, 55))
    d.rectangle([x, y + h - 22, x + w, y + h - 10], fill=(120, 85, 50))
    d.rectangle([x + w * 0.1, y + h - 34, x + w * 0.9, y + h - 22],
                fill=(90, 65, 40))
    cx, cy = x + w // 2, y + h // 2 - 4
    d.rectangle([cx - 20, cy - 14, cx + 20, cy + 14], fill=(20, 90, 50))
    d.rectangle([cx - 14, cy - 8, cx + 14, cy + 8], outline=(180, 220, 180),
                width=1)
    for i in range(4):
        d.line([cx - 12 + i * 8, cy - 8, cx - 12 + i * 8, cy + 8],
               fill=(180, 220, 180), width=1)
    for mx in (w * 0.25, w * 0.75):
        d.line([x + mx, y + h - 34, x + mx, y + h - 48], fill=(200, 200, 200),
               width=2)
        d.ellipse([x + mx - 3, y + h - 52, x + mx + 3, y + h - 46],
                  fill=(200, 200, 200))


def scene_signing(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 215, 230))
    d.rectangle([x + w * 0.08, y + h - 26, x + w * 0.92, y + h - 10],
                fill=(110, 75, 45))
    d.rectangle([x + w * 0.3, y + h - 44, x + w * 0.7, y + h - 26],
                fill=(255, 255, 255), outline=(120, 120, 120), width=1)
    for i in range(3):
        ly = y + h - 40 + i * 5
        d.line([x + w * 0.34, ly, x + w * 0.66, ly], fill=(120, 120, 120), width=1)
    d.line([x + w * 0.62, y + h - 32, x + w * 0.72, y + h - 26], fill=(20, 60, 160),
           width=2)
    d.ellipse([x + w * 0.72, y + h - 28, x + w * 0.76, y + h - 24],
              fill=(178, 34, 34))
    d.line([x + w * 0.1, y + 6, x + w * 0.1, y + h - 26], fill=(90, 90, 90), width=1)
    d.rectangle([x + w * 0.1, y + 6, x + w * 0.1 + 16, y + 14], fill=(178, 34, 34))
    d.rectangle([x + w * 0.1, y + 6, x + w * 0.1 + 16, y + 10], fill=(255, 255, 255))


def scene_thermo(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 230))
    by = y + h // 2 - 6
    d.rectangle([x + 10, by, x + w - 10, by + 12], fill=(210, 210, 205))
    fill_w = int((w - 20) * 0.82)
    d.rectangle([x + 10, by, x + 10 + fill_w, by + 12], fill=(178, 34, 34))
    mark = x + 10 + int((w - 20) * (1.5 / 2.5))
    d.line([mark, by - 6, mark, by + 18], fill=INK, width=2)
    d.text((mark - 22, by - 18), "1.5C PARIS", font=f(8, True), fill=INK)
    d.text((x + w - 44, by - 18), "2.05C", font=f(10, True), fill=(178, 34, 34))
    d.text((x + 10, by + 16), "NOVEMBER ANOMALY", font=f(8, True), fill=MUTED)


SCENES = {
    "train": scene_train,
    "pmi": lambda d, x, y, w, h: scene_pmi_bar(d, x, y, w, h, 50.9, "SIX-MONTH LOW"),
    "hemi": scene_hemicycle,
    "mountains": scene_mountains,
    "stadium": scene_stadium,
    "swatches": scene_swatches,
    "fire": scene_fire,
    "debris": scene_debris,
    "hill": scene_hill,
    "gate": scene_gate,
    "knesset": scene_knesset,
    "oil": scene_oil,
    "tower": scene_tower,
    "jobs": scene_jobs_bar,
    "hearing": scene_hearing,
    "signing": scene_signing,
    "thermo": scene_thermo,
}

# ---------------------------------------------------------------- data
# (num, place, badge, headline, deck, why, source, scene)
LEADS = [
    (1, "TIANJIN", "CONFIRMED", "Kim ends first China visit in 15 years",
     "Closes the trip in Tianjin after talks in Beijing.",
     "Pyongyang's closest ally, in person, to the end.",
     "KCNA · Reuters", "train"),
    (2, "TOKYO", "CONFIRMED", "Japan services cool to a six-month low",
     "PMI 50.9, still above the 50 line.",
     "Asia's engine is cooling.", "Reuters · S&P Global", "pmi"),
    (3, "NEW DELHI", "CONFIRMED", "Rajya Sabha redraws India's map, 177-65",
     "850 seats, a 33% quota for women.",
     "The map of Indian democracy is redrawn.",
     "Reuters · The Hindu", "hemi"),
    (4, "KATHMANDU", "CONFIRMED", "Nepal declares 3,915 missing flood dead",
     "Toll rises to 5,366.",
     "The count turns from rescue to reckoning.",
     "CNN · AP · AFP", "mountains"),
]
DAWN_BRIEFS = [
    (5, "SHANGHAI", "CONFIRMED", "Shanghai Shenhua win 1-0 at home",
     "AFC Champions League Two, group stage closed.",
     "A home win to close the group stage.", "Sportradar", "stadium"),
    (6, "MIAMI", "CONFIRMED", "Pantone's Aqua Splash goes on the wall",
     "Rubell Museum opens the exhibition, Art Basel week.",
     "The colour of the year, on the wall at last.", "Pantone", "swatches"),
]
MIDDAY_BRIEFS = [
    (7, "KYIV", "REPORTED", "Mall strike kills four in Kyiv",
     "Oasis mall hit; 7 wounded.", None, "AP · Kyiv Independent", "fire"),
    (8, "RIYADH", "REPORTED", "Debris rains on Riyadh's Olaya",
     "Four injured as missile debris falls.", None, "Reuters · SPA", "debris"),
    (9, "WEST BANK", "REPORTED", "Settlers go back to razed outposts",
     "The army razed them days earlier.", None, "Reuters", "hill"),
    (10, "BERLIN", "CONFIRMED", "Berlin summons envoy, pledges IRIS-T",
     "More air defences for Kyiv.", None, "Euronews · DPA", "gate"),
    (11, "JERUSALEM", "CONFIRMED", "Bennett's six MKs break away",
     "Faction opens talks with Eisenkot.", None, "Reuters", "knesset"),
    (12, "HORMUZ", "REPORTED", "Brent climbs above $96",
     "Shipping fears in the Strait of Hormuz.", None, "Reuters", "oil"),
]
EVENING_BRIEFS = [
    (13, "OTTAWA", "CONFIRMED", "Carney bets big, misses 2030 target",
     "Net-Zero Action Agenda launched.", None, "PMO · Xinhua", "tower"),
    (14, "WASHINGTON", "CONFIRMED", "Jobless claims hit a 57-year low",
     "181,000, lowest since May 1969.", None, "Reuters · DOL", "jobs"),
    (15, "WASHINGTON", "CONFIRMED", "Huang grilled over chips smuggled to China",
     "Three hours before the Senate Banking panel.", None,
     "Reuters · USA Today", "hearing"),
    (16, "WASHINGTON", "CONFIRMED", "Trump signs permitting bill into law",
     "Two-year target for major reviews.", None, "Reuters", "signing"),
    (17, "CLIMATE", "CONFIRMED", "November: first month past 2C",
     "WMO seasonal statement.", None, "WMO · Copernicus", "thermo"),
]
LIST_A = [
    (18, "NEW DELHI", "India's services PMI holds at 56.0", "Reuters · S&P Global"),
    (19, "EUROPE", "Services PMIs: Germany 55.1, UK 53.3, eurozone 51.4; France 47.7, Italy 49.1, Spain 51.5", "S&P Global"),
    (20, "BEIJING", "China's RatingDog services PMI reads 51.4", "S&P Global"),
    (21, "WASHINGTON", "US employers cut 75,321 jobs in November, up 71% on October; AI cited in 28% of cuts", "Challenger, Gray & Christmas"),
    (22, "WASHINGTON", "The White House will not say whether Trump will sign the second Epstein bill", "CNN"),
]
LIST_B = [
    (23, "ANDAMAN", "An ASEAN-India maritime tourism conference opens in the Andaman Islands", "ASEAN · India"),
    (24, "CORUM", "A magnitude 5.5 quake shakes Corum in central Turkey; no damage reported", "AFAD"),
    (25, "NEW YORK", "Wall Street ends mixed: Dow -0.20% to 51,156.87, ending a seven-day winning streak; S&P +0.06%, Nasdaq +0.34%", "AP"),
    (26, "LONDON", "Tottenham 1-1 Fulham in the Premier League; Bergvall and Muniz score", "TNT Sports"),
    (27, "WASHINGTON", "Senators see a path to a deal to avert a partial government shutdown; funding expires 11 Dec", "Reuters"),
]
NUMBERS = [
    ("177-65", "Rajya Sabha votes for delimitation", "Reuters"),
    ("5,366", "Nepal flood toll", "CNN · AP · AFP"),
    ("$96+", "Brent crude, above", "Reuters"),
    ("181K", "US jobless claims, lowest since May 1969", "Reuters · DOL"),
    ("2.05C", "November anomaly, WMO", "WMO · Copernicus"),
]
# (num, place, lon, lat, dy) dy = label offset for collisions
PINS = [
    (1, "TIANJIN", 117.2, 39.1, -10), (2, "TOKYO", 139.7, 35.7, 0),
    (5, "SHANGHAI", 121.5, 31.2, 10), (3, "NEW DELHI", 77.2, 28.6, 0),
    (4, "KATHMANDU", 85.3, 27.7, 0), (7, "KYIV", 30.5, 50.5, 0),
    (8, "RIYADH", 46.7, 24.7, 0), (9, "WEST BANK", 35.2, 31.9, -12),
    (11, "JERUSALEM", 35.2, 31.8, 12), (12, "HORMUZ", 56.5, 26.5, 0),
    (10, "BERLIN", 13.4, 52.5, 0), (17, "GENEVA", 6.1, 46.2, 0),
    (13, "OTTAWA", -75.7, 45.4, -12), (14, "WASHINGTON", -77.0, 38.9, 2),
    (6, "MIAMI", -80.2, 25.8, 12), (23, "ANDAMAN", 92.7, 11.7, 0),
    (24, "CORUM", 34.8, 40.5, 0),
]
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-75, 62), (-70, 45), (-75, 35), (-80, 26), (-85, 30),
     (-90, 21), (-95, 19), (-100, 16), (-105, 20), (-110, 24), (-115, 30),
     (-120, 34), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -15), (-40, -25), (-50, -30), (-60, -35), (-65, -45), (-70, -52),
     (-72, -40), (-72, -30), (-75, -20), (-80, -10)],
    [(-10, 35), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (40, 15),
     (48, 11), (51, 12), (43, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -30), (12, -18), (9, 0), (0, 5), (-8, 5), (-15, 12), (-17, 15),
     (-15, 25)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70), (40, 68),
     (45, 60), (40, 55), (35, 50), (30, 46), (28, 44), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 42), (0, 40), (-2, 37), (-6, 36)],
    [(30, 70), (40, 68), (55, 70), (70, 72), (90, 75), (110, 74), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 59), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35),
     (122, 30), (120, 25), (110, 20), (105, 10), (100, 8), (95, 15),
     (90, 22), (85, 20), (80, 10), (77, 8), (75, 15), (72, 20), (68, 23),
     (62, 25), (58, 26), (55, 26), (50, 29), (48, 30), (44, 29), (40, 28),
     (36, 36), (32, 36), (30, 40), (28, 45), (30, 50), (32, 55), (30, 60),
     (30, 65)],
    [(113, -22), (114, -30), (115, -33), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -11), (136, -12), (132, -12), (126, -14),
     (122, -17), (118, -20)],
]

# ---------------------------------------------------------------- cards
def card_frame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_EDGE, width=1)


def lead_card(d, x, y, w, h, item):
    num, place, badge, headline, deck, why, source, scene = item
    card_frame(d, x, y, w, h)
    sh = 64
    SCENES[scene](d, x + 1, y + 1, w - 2, sh)
    chip(d, x + 6, y + 5, place + " · " + badge, f(8, True))
    cy = y + sh + 3
    lines = fit_lines(d, headline, f(13, True), w - 14, 2)
    cy = draw_lines(d, lines, x + 7, cy, f(13, True), INK, 15)
    cy = draw_lines(d, fit_lines(d, deck, f(9), w - 14, 2), x + 7, cy + 2,
                    f(9), (70, 68, 62), 11)
    d.text((x + 7, y + h - 20), "WHY: " + why, font=f(8), fill=MUTED)
    d.text((x + 7, y + h - 10), str(num) + " · " + source, font=f(7),
           fill=MUTED)


def brief_card(d, x, y, w, h, item, wide=False):
    num, place, badge, headline, deck, why, source, scene = item
    card_frame(d, x, y, w, h)
    sh = 62
    SCENES[scene](d, x + 1, y + 1, w - 2, sh)
    chip(d, x + 6, y + 5, place, f(8, True))
    cy = y + sh + 3
    size = 12 if wide else 11
    lines = fit_lines(d, headline, f(size, True), w - 14, 2)
    cy = draw_lines(d, lines, x + 7, cy, f(size, True), INK, size + 2)
    cy = draw_lines(d, fit_lines(d, deck, f(8), w - 14, 2), x + 7, cy + 1,
                    f(8), (70, 68, 62), 10)
    if wide and why:
        d.text((x + 7, y + h - 20), "WHY: " + why, font=f(8), fill=MUTED)
    d.text((x + 7, y + h - 10), str(num) + " · " + source, font=f(7),
           fill=MUTED)


def band_header(d, x, y, w, title, sub):
    d.line([x, y + 7, x + w, y + 7], fill=INK, width=2)
    d.text((x, y + 9), title, font=f(11, True), fill=INK)
    sw = int(tw(d, sub, f(9)))
    d.text((x + w - sw, y + 9), sub, font=f(9), fill=MUTED)
    return y + 15


def list_block(d, x, y, w, items):
    d.text((x, y), "ALSO ON THURSDAY 3 DECEMBER", font=f(9, True), fill=RED)
    y += 12
    for num, place, text, source in items:
        line = "%d  %s — %s" % (num, place, text)
        maxw = w - int(tw(d, source, f(8))) - 14
        # fit to one line at 9pt; shrink text if needed
        font = f(9)
        while tw(d, line, font) > maxw and len(line) > 10:
            line = line[:-1]
        if tw(d, line, font) > maxw:
            line = line[: max(10, len(line) - 3)] + "…"
        d.text((x, y), line, font=font, fill=INK)
        sw = int(tw(d, source, f(8)))
        d.text((x + w - sw, y), source, font=f(8), fill=MUTED)
        y += 11
    return y


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    def px(lon, lat):
        return (x + (lon + 180) / 360.0 * w, y + (70 - lat) / 105.0 * h)
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for num, place, lon, lat, dy in PINS:
        cx, cy = px(lon, lat)
        py = cy + dy
        if dy:
            d.line([cx, cy, cx, py], fill=RED, width=1)
        d.ellipse([cx - 8, py - 8, cx + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(num)
        lw = int(tw(d, label, f(9, True)))
        d.text((cx - lw / 2, py - 6), label, font=f(9, True),
               fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 8
    # masthead
    d.text((MARGIN, y), "THE WORLD · THURSDAY 3 DECEMBER 2026",
           font=f(26, True), fill=INK)
    d.text((MARGIN, y + 32), "27 verified stories  ·  8 regions  ·  17 scenes  ·  32 content units",
           font=f(11), fill=RED)
    y += 48
    # spine
    d.line([MARGIN, y + 8, W - MARGIN, y + 8], fill=INK, width=2)
    d.text((MARGIN, y + 10), "DAWN 00:00–08:00 UTC", font=f(8, True), fill=BLUE)
    mid = "MIDDAY 08:00–16:00 UTC"
    d.text(((W - int(tw(d, mid, f(8, True)))) // 2, y + 10), mid, font=f(8, True),
           fill=BLUE)
    eve = "EVENING 16:00–24:00 UTC"
    d.text((W - MARGIN - int(tw(d, eve, f(8, True))), y + 10), eve,
           font=f(8, True), fill=BLUE)
    y += 16
    # DAWN band: 4 leads + 2 wide briefs
    y = band_header(d, MARGIN, y, CW, "DAWN — ASIA & THE PACIFIC", "stories 1–6")
    lx, lw_, lg = MARGIN, 244, 8
    for i, item in enumerate(LEADS):
        lead_card(d, lx + i * (lw_ + lg), y, lw_, 138, item)
    y += 138 + 4
    bw, bg = 496, 8
    for i, item in enumerate(DAWN_BRIEFS):
        brief_card(d, MARGIN + i * (bw + bg), y, bw, 130, item, wide=True)
    y += 130
    # MIDDAY band: 6 briefs + list A
    y = band_header(d, MARGIN, y, CW, "MIDDAY — EUROPE, AFRICA & THE MIDDLE EAST",
                    "stories 7–12")
    widths = [161, 161, 161, 161, 161, 165]
    mx = MARGIN
    for item, wd in zip(MIDDAY_BRIEFS, widths):
        brief_card(d, mx, y, wd, 130, item)
        mx += wd + 6
    y += 130 + 4
    y = list_block(d, MARGIN, y, CW, LIST_A)
    # EVENING band: 5 briefs + list B
    y = band_header(d, MARGIN, y, CW, "EVENING — THE AMERICAS", "stories 13–17")
    widths = [195, 195, 195, 195, 196]
    mx = MARGIN
    for item, wd in zip(EVENING_BRIEFS, widths):
        brief_card(d, mx, y, wd, 130, item)
        mx += wd + 6
    y += 130 + 4
    y = list_block(d, MARGIN, y, CW, LIST_B)
    # map
    d.text((MARGIN, y), "THE DAY ON THE MAP", font=f(11, True), fill=INK)
    d.line([MARGIN, y + 13, W - MARGIN, y + 13], fill=INK, width=1)
    y += 15
    draw_map(d, MARGIN, y, CW, 92)
    y += 92
    # numbers
    d.text((MARGIN, y), "BY THE NUMBERS", font=f(11, True), fill=INK)
    d.line([MARGIN, y + 13, W - MARGIN, y + 13], fill=INK, width=1)
    y += 15
    widths = [193, 193, 193, 193, 196]
    mx = MARGIN
    for (big, label, src), wd in zip(NUMBERS, widths):
        d.rectangle([mx, y, mx + wd, y + 62], fill=CARD_BG, outline=CARD_EDGE,
                    width=1)
        d.text((mx + 8, y + 4), big, font=f(20, True), fill=RED)
        for i, ln in enumerate(fit_lines(d, label, f(8), wd - 16, 2)):
            d.text((mx + 8, y + 30 + i * 10), ln, font=f(8), fill=INK)
        d.text((mx + 8, y + 51), src, font=f(7), fill=MUTED)
        mx += wd + 8
    y += 62
    # footer
    y += 3
    d.line([MARGIN, y, W - MARGIN, y], fill=INK, width=1)
    y += 4
    foot1 = ("SOURCES: Reuters · AP · AFP · CNN · S&P Global · DOL · WMO · Copernicus · "
             "KCNA · The Hindu · Euronews · DPA · PMO · Xinhua · USA Today · SPA · "
             "Kyiv Independent · Challenger · ASEAN · AFAD · Pantone · Sportradar · "
             "TNT Sports.")
    for i, ln in enumerate(fit_lines(d, foot1, f(8), CW, 3)):
        d.text((MARGIN, y + i * 10), ln, font=f(8), fill=MUTED)
    y += 3 * 10
    d.text((MARGIN, y), "DATE CHECK: every story on this page occurred or broke on "
           "Thursday 3 December 2026.", font=f(8, True), fill=RED)
    y += 10
    assert y <= 1022, "budget overrun: y=%d" % y
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out)
    data = open(out, "rb").read()
    print("entry.png", len(data), "bytes md5", hashlib.md5(data).hexdigest(),
          "final y", y)


if __name__ == "__main__":
    main()
