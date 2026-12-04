#!/usr/bin/env python3
"""news-image-20261203 v13 — render entry.png (1024x1024).

H13: strict occurrence-date discipline (21 verified 3-Dec stories),
13 large pictured cards (4 leads + 9 pictured briefs, 4 data-viz
scenes), a compact sourced brief list, a real pin map, DAY IN NUMBERS
strip, and an EXCLUDED footer. Day-timeline language kept from the
v9/v12 series: masthead + red sub-line, DAWN/MIDDAY/EVENING spine.

Run: python3 build.py   -> writes entry.png next to this file.
Deterministic: same input, same bytes (no clock, no randomness).
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MX = 8                      # side margin
CW = W - 2 * MX             # content width = 1008

# ---- palette ---------------------------------------------------------
PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (90, 86, 78)
RULE = (216, 210, 196)
RED = (179, 38, 30)
NAVY = (31, 42, 68)
CARD = (255, 255, 255)
CHIP = (31, 42, 68)
GREEN = (30, 122, 52)
AMBER = (154, 107, 0)
SEA = (214, 230, 238)
LAND = (168, 184, 148)
GRID = (200, 210, 218)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_cache = {}


def font(size, bold=False):
    """Integer point sizes only: PIL rounds fractional sizes silently."""
    assert isinstance(size, int) and size >= 7
    key = (size, bold)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(BOLD if bold else REG, size)
    return _cache[key]


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that all fit max_w."""
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for word in words[1:]:
        trial = cur + " " + word
        if text_w(draw, trial, fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def fit_headline(draw, text, max_w, sizes, max_lines=2):
    """Largest size where the headline wraps to <= max_lines and the
    last line holds >= 2 words (widow-free by construction). A literal
    newline in the text forces a manual break instead."""
    parts = text.split("\n")
    for size in sizes:
        fnt = font(size, bold=True)
        lines = []
        for part in parts:
            lines.extend(wrap(draw, part, fnt, max_w))
        if len(lines) <= max_lines:
            last = lines[-1].split()
            if len(lines) == 1 or len(last) >= 2:
                return fnt, lines
    # Fallback: smallest size, whatever it wraps to (caller asserts).
    fnt = font(sizes[-1], bold=True)
    lines = []
    for part in parts:
        lines.extend(wrap(draw, part, fnt, max_w))
    return fnt, lines


def fit_one_line(draw, text, fnt, max_w):
    """True if the text fits on one line at this font."""
    return text_w(draw, text, fnt) <= max_w


# ---- story data ------------------------------------------------------
# (place, badge, headline, deck, why, source, scene)
LEADS_DAWN = [
    ("TIANJIN", "CONFIRMED",
     "Kim ends China visit in Tianjin",
     "After Beijing talks, Kim closes his first state visit to China in 15 years.",
     "Pyongyang's closest ally, in person, to the end.",
     "KCNA · Reuters", "train"),
    ("NEW DELHI", "CONFIRMED",
     "Rajya Sabha passes delimitation 177–65",
     "850 seats, a 33% quota for women.",
     "The map of Indian democracy is redrawn.",
     "Reuters · The Hindu", "hemicycle"),
]

BRIEFS_DAWN = [
    ("TOKYO", "CONFIRMED",
     "Japan services PMI hits six-month low",
     "Services growth slows; PMI 50.9.",
     "Asia's engine is cooling.",
     "Reuters · S&P Global", "pmi_bar"),
    ("KATHMANDU", "CONFIRMED",
     "Nepal flood toll reaches 5,366",
     "3,915 people missing are declared dead.",
     "The count turns from rescue to reckoning.",
     "CNN · AP · AFP", "flood"),
]

BRIEFS_MIDDAY = [
    ("KYIV", "REPORTED",
     "Strike hits Kyiv's Oasis mall",
     "4 killed, 7 wounded.",
     "Third straight day of strikes.",
     "AP · Kyiv Independent", "kyiv"),
    ("RIYADH", "REPORTED",
     "Debris injures four",
     "Missile debris falls on Olaya district.",
     "War debris in the capital.",
     "Reuters · SPA", "riyadh"),
    ("WEST BANK", "REPORTED",
     "Settlers return to razed outposts",
     "Back to outposts the army razed.",
     "They keep coming back.",
     "Reuters", "outpost"),
    ("BERLIN", "CONFIRMED",
     "Berlin summons Russian envoy",
     "More IRIS-T defences pledged.",
     "Diplomacy plus hardware.",
     "Euronews · DPA", "gate"),
    ("JERUSALEM", "CONFIRMED",
     "Bennett's six MKs break away",
     "Six MKs open talks with Eisenkot.",
     "Bennett is left alone.",
     "Reuters", "knesset"),
    ("HORMUZ", "REPORTED",
     "Brent climbs above $96",
     "Shipping fears lift oil.",
     "A war premium again.",
     "Reuters", "oil"),
]

LEADS_EVENING = [
    ("OTTAWA", "CONFIRMED",
     "Carney launches net-zero agenda",
     "Double the power, double the electrification — and a missed 2030 target.",
     "Ottawa trades a missed deadline for a bigger build.",
     "PMO · Xinhua", "ottawa"),
    ("WASHINGTON", "CONFIRMED",
     "Jobless claims hit 181,000",
     "The lowest since May 1969.",
     "The labour market refuses to crack.",
     "Reuters · DOL", "jobs_bar"),
]

BRIEF_WMO = ("CLIMATE", "CONFIRMED",
              "November first month 2°C over pre-industrial",
              "The WMO seasonal statement puts November at 2.05°C above pre-industrial.",
              "A month over 2°C was unthinkable a decade ago.",
              "WMO · Copernicus", "thermo")

# (number, place, text, source) — compact brief list
BRIEF_LIST = [
    ("14", "NEW DELHI", "India's services PMI holds at 56.0.",
     "Reuters · S&P Global"),
    ("15", "EUROPE",
     "Services PMIs: Germany 55.1, UK 53.3, eurozone 51.4; France 47.7, Italy 49.1, Spain 51.5.",
     "S&P Global"),
    ("16", "BEIJING", "China's RatingDog services PMI reads 51.4.",
     "S&P Global"),
    ("17", "WASHINGTON",
     "US employers cut 75,321 jobs in November, up 71% on October; AI cited in 28% of cuts.",
     "Challenger, Gray & Christmas"),
    ("18", "WASHINGTON",
     "The White House will not say whether Trump will sign the second Epstein bill.",
     "CNN"),
    ("19", "ANDAMAN",
     "An ASEAN–India maritime tourism conference opens in the Andaman Islands.",
     "ASEAN · India"),
    ("20", "MIAMI", "Pantone opens its Aqua Splash exhibition at the Rubell Museum.",
     "Pantone"),
    ("21", "ÇORUM",
     "A magnitude 5.5 quake shakes Çorum in central Turkey; no damage reported.",
     "AFAD"),
]

NUMBERS = [
    ("177", "Rajya Sabha votes"),
    ("5,366", "Nepal flood toll"),
    ("$96+", "Brent crude"),
    ("181K", "jobless claims"),
    ("2.05°C", "November anomaly"),
    ("6", "Bennett MKs break away"),
]

SOURCES_LINE = ("SOURCES: KCNA · Reuters · S&P Global · The Hindu · AP · "
                "Kyiv Independent · CNN · AFP · SPA · Euronews · DPA · WMO · "
                "Copernicus · PMO · Xinhua · Challenger, Gray & Christmas · "
                "DOL · AFAD · Pantone · ASEAN–India")
DATE_LINE = ("DATE CHECK — All 21 stories occurred or broke on "
             "Thursday 3 December 2026.")
EXCLUDED = ("EXCLUDED · NOT 3 DEC — Mauritania boat capsize (2 Dec); "
            "India lower-house vote (1 Dec); Kyiv 1 Dec barrage (1 Dec); "
            "Kyiv 25-killed strikes (2 Dec); Kharkiv bus station (2 Dec); "
            "Ocean County shootings (2 Dec); Kenya oil (2 Dec); Germany "
            "fuel cap (2 Dec); Papua arson (2 Dec); Bannu IED (2 Dec); "
            "Spanish election (29 Nov); Artemis II (Apr 2026); Pantone "
            "Aqua Splash announcement (1 Dec); Oxford “Slopaganda” "
            "(30 Nov); Spotify Wrapped (2 Dec); Ontario AG ads report "
            "(1 Dec); Copa Libertadores final (28 Nov).")

# (lon, lat) of each pictured story, in pictured order 1–13
PINS = [
    (117.2, 39.1),    # 1 Tianjin
    (139.7, 35.7),    # 2 Tokyo
    (77.2, 28.6),     # 3 New Delhi
    (85.3, 27.7),     # 4 Kathmandu
    (30.5, 50.5),     # 5 Kyiv
    (46.7, 24.7),     # 6 Riyadh
    (35.2, 32.0),     # 7 West Bank
    (13.4, 52.5),     # 8 Berlin
    (35.2, 31.8),     # 9 Jerusalem
    (56.0, 26.5),     # 10 Hormuz
    (-75.7, 45.4),    # 11 Ottawa
    (-77.0, 38.9),    # 12 Washington
    (6.1, 46.2),      # 13 Geneva (WMO)
]
# Pin nudges (dx, dy in px) where true positions collide
PIN_NUDGE = {6: (-16, -7), 8: (16, 7), 10: (-11, -7), 11: (11, 7)}


# ---- scenes ----------------------------------------------------------
# Each painter draws inside the box (x, y, w, h) and nothing outside it.

def _sky(draw, x, y, w, h, top, bottom):
    """Vertical two-stop sky gradient, drawn as 1px bands."""
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x, y + i), (x + w - 1, y + i)], fill=c)


def scene_train(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (16, 22, 48), (58, 74, 110))
    for sx, sy in [(0.08, 0.12), (0.22, 0.06), (0.45, 0.15), (0.62, 0.07),
                   (0.78, 0.14), (0.92, 0.06)]:
        draw.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                     fill=(230, 230, 220))
    # Tianjin Eye ferris wheel, right side
    cx, cy, r = x + w * 0.78, y + h * 0.42, h * 0.36
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(200, 210, 230),
                 width=2)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        draw.line([(cx, cy), (cx + r * math.cos(rad), cy + r * math.sin(rad))],
                  fill=(170, 180, 200), width=1)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(230, 230, 220))
    draw.line([(cx, cy + r), (cx, y + h)], fill=(170, 180, 200), width=2)
    # Bridge deck + piers
    by = y + h * 0.78
    draw.rectangle([x, by, x + w - 1, by + 3], fill=(30, 30, 34))
    for px in (0.15, 0.45, 0.72):
        draw.rectangle([x + w * px, by + 3, x + w * px + 4, y + h - 1],
                       fill=(30, 30, 34))
    # Red armoured train crossing the bridge
    ty = by - h * 0.22
    draw.rectangle([x + w * 0.06, ty, x + w * 0.58, ty + h * 0.20],
                   fill=(178, 34, 28))
    draw.rectangle([x + w * 0.06, ty, x + w * 0.58, ty + 3], fill=(120, 20, 16))
    for i in range(6):
        wx = x + w * (0.09 + i * 0.075)
        draw.rectangle([wx, ty + 5, wx + w * 0.045, ty + h * 0.13],
                       fill=(255, 236, 180))


def scene_pmi_bar(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(255, 255, 255))
    base = y + h - 12
    top = y + 14
    # value scale 45..60 maps to the bar area
    def vy(v):
        return base - (v - 45.0) / 15.0 * (base - top)
    draw.line([(x + 8, base), (x + w - 8, base)], fill=INK, width=1)
    # dashed 50 expansion line
    ly = vy(50.0)
    for dx in range(x + 8, x + w - 8, 8):
        draw.line([(dx, ly), (min(dx + 5, x + w - 8), ly)], fill=RED, width=1)
    draw.text((x + w - 26, ly - 11), "50", font=font(8, bold=True), fill=RED)
    bx0, bx1 = x + int(w * 0.30), x + int(w * 0.62)
    draw.rectangle([bx0, vy(50.9), bx1, base], fill=(43, 108, 196))
    draw.rectangle([bx0, vy(50.9), bx1, base], outline=(20, 60, 120), width=1)
    draw.text((bx0 - 2, vy(50.9) - 13), "50.9", font=font(11, bold=True),
              fill=(20, 60, 120))


def scene_hemicycle(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(250, 247, 240))
    title = "177–65"
    fnt = font(12, bold=True)
    draw.text((x + w - 8 - text_w(draw, title, fnt), y + 2), title,
              font=fnt, fill=INK)
    cx, cy = x + w // 2, y + h - 8
    dots, green = 60, 44
    rings = [(0.34, 20), (0.62, 20), (0.90, 20)]
    idx = 0
    for frac, count in rings:
        r = h * frac
        for i in range(count):
            ang = math.pi * (1.0 - (i + 0.5) / count)
            px = cx + r * math.cos(ang)
            py = cy - r * math.sin(ang) * 0.82
            col = (30, 122, 52) if idx < green else (178, 34, 28)
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
            idx += 1
    draw.rectangle([x + 8, y + h - 12, x + 16, y + h - 6], fill=(30, 122, 52))
    draw.text((x + 19, y + h - 13), "FOR 177", font=font(7, bold=True),
              fill=INK)
    draw.rectangle([x + w - 62, y + h - 12, x + w - 54, y + h - 6],
                   fill=(178, 34, 28))
    draw.text((x + w - 51, y + h - 13), "AGAINST 65",
              font=font(7, bold=True), fill=INK)


def scene_flood(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (168, 205, 228), (226, 238, 244))
    # Himalayan peaks
    draw.polygon([(x, y + h * 0.55), (x + w * 0.22, y + h * 0.10),
                  (x + w * 0.44, y + h * 0.55)], fill=(120, 128, 140))
    draw.polygon([(x + w * 0.18, y + h * 0.18), (x + w * 0.22, y + h * 0.10),
                  (x + w * 0.27, y + h * 0.20)], fill=(245, 245, 245))
    draw.polygon([(x + w * 0.38, y + h * 0.55), (x + w * 0.60, y + h * 0.16),
                  (x + w * 0.82, y + h * 0.55)], fill=(96, 104, 116))
    draw.polygon([(x + w * 0.56, y + h * 0.24), (x + w * 0.60, y + h * 0.16),
                  (x + w * 0.65, y + h * 0.26)], fill=(245, 245, 245))
    # Valley slopes
    draw.polygon([(x, y + h * 0.55), (x + w * 0.30, y + h * 0.62),
                  (x + w * 0.55, y + h * 0.58), (x, y + h * 0.72)],
                 fill=(96, 138, 82))
    draw.polygon([(x + w, y + h * 0.55), (x + w * 0.72, y + h * 0.62),
                  (x + w * 0.50, y + h * 0.58), (x + w, y + h * 0.72)],
                 fill=(82, 122, 72))
    # Flood water
    wy = y + h * 0.72
    draw.rectangle([x, wy, x + w - 1, y + h - 1], fill=(38, 102, 158))
    for i in range(5):
        wx = x + w * (0.06 + i * 0.19)
        draw.arc([wx, wy + 4, wx + w * 0.12, wy + 12], 200, 340,
                 fill=(200, 225, 240), width=1)
    # Half-submerged houses
    for hx, hw in [(0.12, 0.10), (0.68, 0.12)]:
        hx0 = x + w * hx
        draw.rectangle([hx0, wy - 8, hx0 + w * hw, wy + 2], fill=(232, 222, 200))
        draw.polygon([(hx0 - 2, wy - 8), (hx0 + w * hw / 2, wy - 16),
                      (hx0 + w * hw + 2, wy - 8)], fill=(150, 60, 44))


def scene_kyiv(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (52, 44, 78), (214, 122, 62))
    # Skyline silhouettes
    for bx, bw, bh in [(0.02, 0.12, 0.34), (0.16, 0.09, 0.46),
                       (0.27, 0.13, 0.30), (0.62, 0.11, 0.40),
                       (0.76, 0.10, 0.30), (0.88, 0.11, 0.36)]:
        draw.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw),
                        y + h * 0.82], fill=(38, 34, 52))
        for wy in (0.62, 0.70):
            draw.rectangle([x + w * (bx + 0.02), y + h * wy,
                            x + w * (bx + 0.05), y + h * wy + 3],
                           fill=(255, 214, 130))
    # Mall block with flames
    mx0, mx1 = x + w * 0.42, x + w * 0.60
    draw.rectangle([mx0, y + h * 0.52, mx1, y + h * 0.82], fill=(58, 52, 66))
    draw.rectangle([mx0, y + h * 0.52, mx1, y + h * 0.58], fill=(200, 190, 170))
    for fx, fh in [(0.44, 0.30), (0.50, 0.42), (0.56, 0.28)]:
        draw.polygon([(x + w * fx, y + h * 0.52),
                      (x + w * (fx + 0.02), y + h * (0.52 - fh)),
                      (x + w * (fx + 0.045), y + h * 0.52)],
                     fill=(232, 120, 30))
        draw.polygon([(x + w * (fx + 0.012), y + h * 0.52),
                      (x + w * (fx + 0.022), y + h * (0.52 - fh * 0.55)),
                      (x + w * (fx + 0.034), y + h * 0.52)],
                     fill=(250, 200, 60))
    # Smoke
    for sx, sy, sr in [(0.50, 0.16, 0.05), (0.55, 0.10, 0.04),
                       (0.47, 0.08, 0.035)]:
        draw.ellipse([x + w * sx - w * sr, y + h * sy - h * sr,
                      x + w * sx + w * sr, y + h * sy + h * sr],
                     fill=(120, 112, 118))


def scene_riyadh(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (232, 178, 120), (248, 226, 190))
    gy = y + h * 0.80
    # Desert-city towers
    for bx, bw, bh in [(0.04, 0.10, 0.42), (0.17, 0.08, 0.55),
                       (0.28, 0.12, 0.36), (0.55, 0.09, 0.48),
                       (0.67, 0.11, 0.34), (0.82, 0.12, 0.44)]:
        draw.rectangle([x + w * bx, gy - h * bh, x + w * (bx + bw), gy],
                       fill=(120, 96, 70))
    # Pointed tower
    draw.polygon([(x + w * 0.44, gy - h * 0.62), (x + w * 0.47, gy - h * 0.78),
                  (x + w * 0.50, gy - h * 0.62)], fill=(120, 96, 70))
    draw.rectangle([x + w * 0.44, gy - h * 0.62, x + w * 0.50, gy],
                   fill=(120, 96, 70))
    draw.rectangle([x, gy, x + w - 1, y + h - 1], fill=(206, 178, 128))
    # Falling debris streaks
    for dx, dy, ln in [(0.30, 0.10, 0.16), (0.58, 0.06, 0.20),
                       (0.78, 0.14, 0.12)]:
        x0, y0 = x + w * dx, y + h * dy
        draw.line([(x0, y0), (x0 - w * ln * 0.4, y0 + h * ln)],
                  fill=(60, 50, 40), width=2)
        draw.ellipse([x0 - 2, y0 - 2, x0 + 2, y0 + 2], fill=(60, 50, 40))
    # Impact flash
    ix, iy = x + w * 0.24, gy - 2
    draw.ellipse([ix - 6, iy - 6, ix + 6, iy + 6], fill=(250, 170, 40))
    draw.ellipse([ix - 3, iy - 3, ix + 3, iy + 3], fill=(255, 230, 120))


def scene_outpost(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (190, 214, 232), (240, 236, 220))
    hy = y + h * 0.62
    draw.polygon([(x, y + h), (x, hy), (x + w * 0.35, hy - h * 0.18),
                  (x + w * 0.70, hy - h * 0.10), (x + w, hy + h * 0.06),
                  (x + w, y + h)], fill=(150, 138, 92))
    # Small structures on the hilltop
    for sx, sy in [(0.30, 0.40), (0.46, 0.36), (0.60, 0.42)]:
        sx0 = x + w * sx
        draw.rectangle([sx0, y + h * sy, sx0 + w * 0.09, y + h * (sy + 0.12)],
                       fill=(238, 234, 222))
        draw.rectangle([sx0 - 1, y + h * sy, sx0 + w * 0.09 + 1,
                        y + h * (sy + 0.02)], fill=(120, 90, 70))
    # Olive trees
    for tx, ty in [(0.12, 0.66), (0.82, 0.70), (0.90, 0.62)]:
        tx0, ty0 = x + w * tx, y + h * ty
        draw.line([(tx0, ty0), (tx0, ty0 - h * 0.10)], fill=(90, 70, 50),
                  width=2)
        draw.ellipse([tx0 - 5, ty0 - h * 0.16, tx0 + 5, ty0 - h * 0.06],
                     fill=(110, 138, 88))


def scene_gate(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (168, 200, 224), (232, 238, 242))
    gx0, gx1 = x + w * 0.14, x + w * 0.86
    top = y + h * 0.30
    # Entablature + attic
    draw.rectangle([gx0, top, gx1, top + h * 0.10], fill=(196, 184, 160))
    draw.rectangle([gx0 + 4, top - h * 0.08, gx1 - 4, top], fill=(178, 166, 142))
    # Quadriga silhouette
    qx, qy = x + w * 0.50, top - h * 0.08
    draw.ellipse([qx - 10, qy - 8, qx + 10, qy + 2], fill=(70, 64, 56))
    draw.polygon([(qx - 12, qy + 2), (qx, qy - 10), (qx + 12, qy + 2)],
                 fill=(70, 64, 56))
    # Six columns
    for i in range(6):
        cx0 = gx0 + 6 + i * ((gx1 - gx0 - 12) / 6)
        draw.rectangle([cx0, top + h * 0.10, cx0 + 5, y + h * 0.86],
                       fill=(214, 204, 182))
        draw.rectangle([cx0 - 1, top + h * 0.10, cx0 + 6, top + h * 0.13],
                       fill=(178, 166, 142))
    draw.rectangle([x, y + h * 0.86, x + w - 1, y + h - 1], fill=(120, 118, 110))
    draw.line([(x, y + h * 0.86), (x + w - 1, y + h * 0.86)], fill=(90, 88, 82),
              width=1)


def scene_knesset(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (176, 206, 230), (238, 240, 238))
    by = y + h * 0.78
    # Modernist block
    draw.rectangle([x + w * 0.10, y + h * 0.34, x + w * 0.90, by],
                   fill=(226, 220, 204))
    draw.rectangle([x + w * 0.10, y + h * 0.34, x + w * 0.90, y + h * 0.40],
                   fill=(200, 192, 172))
    # Column slits
    for i in range(7):
        cx0 = x + w * (0.16 + i * 0.105)
        draw.rectangle([cx0, y + h * 0.44, cx0 + 4, by - 4], fill=(90, 84, 70))
    # Flag pole + flag
    fx = x + w * 0.86
    draw.line([(fx, y + h * 0.18), (fx, y + h * 0.34)], fill=(60, 60, 60),
              width=1)
    draw.rectangle([fx, y + h * 0.18, fx + 14, y + h * 0.26],
                   fill=(255, 255, 255))
    draw.line([(fx, y + h * 0.205), (fx + 14, y + h * 0.205)],
              fill=(30, 80, 180), width=1)
    draw.line([(fx, y + h * 0.235), (fx + 14, y + h * 0.235)],
              fill=(30, 80, 180), width=1)
    draw.rectangle([x, by, x + w - 1, y + h - 1], fill=(140, 150, 120))


def scene_oil(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (250, 196, 90), (240, 150, 60))
    # Gold sun
    sx, sy, sr = x + w * 0.72, y + h * 0.30, h * 0.26
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 226, 120))
    # Sea
    draw.rectangle([x, y + h * 0.80, x + w - 1, y + h - 1], fill=(40, 48, 60))
    # Derrick lattice
    dx0 = x + w * 0.14
    base = y + h * 0.80
    apex = (dx0 + w * 0.10, y + h * 0.12)
    draw.polygon([(dx0, base), (apex[0] - 4, apex[1]),
                  (apex[0] + 4, apex[1]), (dx0 + w * 0.20, base)],
                 outline=(20, 16, 12), width=2)
    for i in range(1, 5):
        t = i / 5
        lx = dx0 + (apex[0] - dx0) * t
        rx = dx0 + w * 0.20 - (dx0 + w * 0.20 - apex[0]) * t
        yy = base - (base - apex[1]) * t
        draw.line([(lx, yy), (rx, yy)], fill=(20, 16, 12), width=1)
    # Pump jack
    jx = x + w * 0.62
    draw.line([(jx, base), (jx, base - h * 0.30)], fill=(20, 16, 12), width=3)
    draw.line([(jx - w * 0.08, base - h * 0.34), (jx + w * 0.10,
              base - h * 0.42)], fill=(20, 16, 12), width=3)
    draw.line([(jx + w * 0.10, base - h * 0.42), (jx + w * 0.10, base - h * 0.28)],
              fill=(20, 16, 12), width=2)
    # Tanker on the sea
    draw.rectangle([x + w * 0.68, y + h * 0.84, x + w * 0.94, y + h * 0.92],
                   fill=(180, 60, 40))
    draw.rectangle([x + w * 0.88, y + h * 0.80, x + w * 0.92, y + h * 0.84],
                   fill=(200, 200, 200))


def scene_ottawa(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (170, 204, 230), (236, 240, 242))
    by = y + h * 0.82
    # Parliament block with window slits
    draw.rectangle([x + w * 0.06, y + h * 0.52, x + w * 0.62, by],
                   fill=(150, 138, 116))
    for i in range(6):
        wx0 = x + w * (0.10 + i * 0.085)
        draw.rectangle([wx0, y + h * 0.58, wx0 + 4, y + h * 0.76],
                       fill=(90, 82, 68))
    # Peace Tower: slim shaft, pointed roof, white clock face with hands
    tx0, tx1 = x + w * 0.30, x + w * 0.365
    draw.rectangle([tx0, y + h * 0.30, tx1, by], fill=(140, 128, 106))
    draw.polygon([(tx0 - 2, y + h * 0.30), ((tx0 + tx1) / 2, y + h * 0.10),
                  (tx1 + 2, y + h * 0.30)], fill=(110, 100, 84))
    # Flag on the roof apex
    apex = ((tx0 + tx1) / 2, y + h * 0.10)
    draw.line([apex, (apex[0], apex[1] - 8)], fill=(60, 60, 60), width=1)
    draw.rectangle([apex[0], apex[1] - 8, apex[0] + 11, apex[1] - 2],
                   fill=(200, 40, 30))
    # Clock: white face, dark rim, two hands
    cx, cy = (tx0 + tx1) / 2, y + h * 0.44
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(250, 246, 236),
                 outline=(40, 40, 40), width=1)
    draw.line([(cx, cy), (cx, cy - 6)], fill=(40, 40, 40), width=1)
    draw.line([(cx, cy), (cx + 4, cy + 2)], fill=(40, 40, 40), width=1)
    # Wind turbines
    for wx in (0.72, 0.86):
        px = x + w * wx
        draw.line([(px, by), (px, y + h * 0.34)], fill=(240, 240, 240), width=2)
        hub = (px, y + h * 0.34)
        for a in (90, 210, 330):
            rad = math.radians(a)
            draw.line([hub, (hub[0] + 10 * math.cos(rad),
                             hub[1] + 10 * math.sin(rad))],
                      fill=(240, 240, 240), width=2)
    # Ground + a small maple leaf resting on the lawn
    draw.rectangle([x, by, x + w - 1, y + h - 1], fill=(120, 140, 100))
    lx, ly = x + w * 0.68, by + 6
    draw.polygon([(lx, ly - 6), (lx + 3, ly - 2), (lx + 7, ly - 3),
                  (lx + 4, ly + 1), (lx + 7, ly + 4), (lx + 2, ly + 3),
                  (lx, ly + 7), (lx - 2, ly + 3), (lx - 7, ly + 4),
                  (lx - 4, ly + 1), (lx - 7, ly - 3), (lx - 3, ly - 2)],
                 fill=(200, 40, 30))


def scene_jobs_bar(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(255, 255, 255))
    base = y + h - 12
    top = y + 14
    # value scale 150K..300K maps to the bar area
    def vy(v):
        return base - (v - 150.0) / 150.0 * (base - top)
    draw.line([(x + 8, base), (x + w - 8, base)], fill=INK, width=1)
    bx0, bx1 = x + int(w * 0.30), x + int(w * 0.62)
    draw.rectangle([bx0, vy(181.0), bx1, base], fill=(30, 122, 52))
    draw.rectangle([bx0, vy(181.0), bx1, base], outline=(16, 70, 30), width=1)
    draw.text((bx0 - 2, vy(181.0) - 13), "181K", font=font(11, bold=True),
              fill=(16, 70, 30))
    # Down arrow beside the bar
    ax = x + int(w * 0.74)
    draw.line([(ax, y + 16), (ax, y + h - 22)], fill=RED, width=2)
    draw.polygon([(ax - 5, y + h - 26), (ax + 5, y + h - 26), (ax, y + h - 16)],
                 fill=RED)


def scene_thermo(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(255, 255, 255))
    # Horizontal thermometer: 0 .. 2.5 C
    tx0, tx1 = x + 10, x + w - 70
    ty = y + h // 2 + 2
    def tx(v):
        return tx0 + (v / 2.5) * (tx1 - tx0)
    draw.rectangle([tx0, ty - 7, tx1, ty + 7], fill=(228, 228, 228))
    draw.rectangle([tx0, ty - 7, tx(2.05), ty + 7], fill=(200, 40, 30))
    draw.rectangle([tx0, ty - 7, tx1, ty + 7], outline=INK, width=1)
    # 1.5 C Paris marker
    draw.line([(tx(1.5), ty - 12), (tx(1.5), ty + 12)], fill=INK, width=2)
    draw.text((tx(1.5) - 14, ty - 26), "1.5°C", font=font(8, bold=True),
              fill=INK)
    draw.text((tx(1.5) + 2, ty + 14), "PARIS LINE", font=font(7, bold=True),
              fill=MUTED)
    draw.text((tx(2.05) + 4, ty - 12), "2.05°C", font=font(11, bold=True),
              fill=(200, 40, 30))


SCENES = {
    "train": scene_train, "pmi_bar": scene_pmi_bar,
    "hemicycle": scene_hemicycle, "flood": scene_flood,
    "kyiv": scene_kyiv, "riyadh": scene_riyadh,
    "outpost": scene_outpost, "gate": scene_gate,
    "knesset": scene_knesset, "oil": scene_oil,
    "ottawa": scene_ottawa, "jobs_bar": scene_jobs_bar,
    "thermo": scene_thermo,
}


# ---- cards -----------------------------------------------------------

BADGE_FILL = {"CONFIRMED": (30, 122, 52), "REPORTED": (154, 107, 0),
              "OFFICIAL": (30, 80, 160), "CLAIM": (110, 70, 140),
              "ONGOING": (178, 34, 28)}


def draw_chip(draw, sx, sy, place, badge):
    label = place + " · " + badge
    fnt = font(7, bold=True)
    tw = text_w(draw, label, fnt)
    draw.rectangle([sx, sy, sx + tw + 8, sy + 13],
                   fill=BADGE_FILL.get(badge, CHIP))
    draw.text((sx + 4, sy + 2), label, font=fnt, fill=(255, 255, 255))


def draw_lead(draw, x, y, w, h, story):
    place, badge, headline, deck, why, source, scene = story
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=RULE)
    sx, sy, sw, sh = x + 5, y + 5, w - 10, 66
    SCENES[scene](draw, sx, sy, sw, sh)
    draw_chip(draw, sx + 4, sy + 4, place, badge)
    inner = w - 12
    fnt, lines = fit_headline(draw, headline, inner, [18, 17, 16, 15])
    assert len(lines) <= 1, "lead headline must fit one line: %s" % headline
    draw.text((x + 6, y + 75), lines[0], font=fnt, fill=INK)
    fnt = font(11)
    assert fit_one_line(draw, deck, fnt, inner), "lead deck too long: %s" % deck
    draw.text((x + 6, y + 99), deck, font=fnt, fill=INK)
    fnt = font(10)
    assert fit_one_line(draw, "Why: " + why, fnt, inner), "lead why too long"
    draw.text((x + 6, y + 113), "Why: ", font=font(10, bold=True), fill=INK)
    draw.text((x + 6 + text_w(draw, "Why: ", font(10, bold=True)), y + 113),
              why, font=fnt, fill=MUTED)
    fnt = font(8)
    assert fit_one_line(draw, "Source: " + source, fnt, inner)
    draw.text((x + 6, y + 126), "Source: " + source, font=fnt, fill=MUTED)


def draw_brief(draw, x, y, w, h, story, wide=False):
    place, badge, headline, deck, why, source, scene = story
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=RULE)
    sx, sy, sw, sh = x + 5, y + 5, w - 10, 48
    SCENES[scene](draw, sx, sy, sw, sh)
    draw_chip(draw, sx + 4, sy + 4, place, badge)
    inner = w - 12
    if wide:
        fnt, lines = fit_headline(draw, headline, inner, [14, 13, 12])
        assert len(lines) <= 1, "wide headline must fit one line: %s" % headline
        draw.text((x + 6, y + 56), lines[0], font=fnt, fill=INK)
        fnt = font(10)
        assert fit_one_line(draw, deck, fnt, inner), "wide deck too long"
        draw.text((x + 6, y + 75), deck, font=fnt, fill=INK)
        fnt = font(9)
        assert fit_one_line(draw, "Why: " + why, fnt, inner), "wide why too long"
        draw.text((x + 6, y + 88), "Why: ", font=font(9, bold=True), fill=INK)
        draw.text((x + 6 + text_w(draw, "Why: ", font(9, bold=True)), y + 88),
                  why, font=fnt, fill=MUTED)
        draw.text((x + 6, y + 101), "Source: " + source, font=font(8),
                  fill=MUTED)
    else:
        fnt, lines = fit_headline(draw, headline, inner, [12, 11, 10])
        assert len(lines) <= 2, "brief headline too long: %s" % headline
        assert len(lines[-1].split()) >= 2, "widow in headline: %s" % headline
        hy = y + 56
        for line in lines:
            draw.text((x + 6, hy), line, font=fnt, fill=INK)
            hy += 13
        fnt = font(8)
        assert fit_one_line(draw, deck, fnt, inner), "brief deck too long: %s" % deck
        draw.text((x + 6, y + 84), deck, font=fnt, fill=INK)
        assert fit_one_line(draw, "Why: " + why, fnt, inner), "brief why too long"
        draw.text((x + 6, y + 95), "Why: ", font=font(8, bold=True), fill=INK)
        draw.text((x + 6 + text_w(draw, "Why: ", font(8, bold=True)), y + 95),
                  why, font=fnt, fill=MUTED)
        draw.text((x + 6, y + 105), "Source: " + source, font=font(7),
                  fill=MUTED)


def band_header(draw, y, label, right):
    draw.rectangle([MX, y, MX + CW - 1, y + 14], fill=NAVY)
    draw.text((MX + 6, y + 2), label, font=font(10, bold=True),
              fill=(255, 255, 255))
    fnt = font(9, bold=True)
    draw.text((MX + CW - 6 - text_w(draw, right, fnt), y + 3), right,
              font=fnt, fill=(200, 208, 224))


# ---- brief list ------------------------------------------------------

def draw_brief_list(draw, y):
    draw.text((MX, y), "ALSO ON THURSDAY 3 DECEMBER",
              font=font(10, bold=True), fill=INK)
    draw.line([(MX, y + 12), (MX + CW - 1, y + 12)], fill=RULE, width=1)
    fnt = font(8)
    src_fnt = font(8, bold=True)
    for i, (num, place, text, source) in enumerate(BRIEF_LIST):
        ly = y + 14 + i * 10
        left = "%s · %s — %s" % (num, place, text)
        assert fit_one_line(draw, left, fnt, CW - 160), \
            "brief-list line too long: %s" % left
        draw.text((MX, ly), left, font=fnt, fill=INK)
        draw.text((MX + CW - text_w(draw, source, src_fnt), ly), source,
                  font=src_fnt, fill=MUTED)


# ---- pin map ---------------------------------------------------------

NA_POLY = [(-168, 65), (-155, 71), (-135, 70), (-125, 72), (-110, 73),
           (-95, 80), (-85, 80), (-80, 73), (-75, 72), (-70, 62),
           (-65, 60), (-60, 55), (-55, 52), (-60, 47), (-65, 45),
           (-70, 42), (-75, 39), (-80, 32), (-81, 26), (-85, 20),
           (-90, 15), (-95, 16), (-100, 18), (-105, 20), (-110, 23),
           (-115, 28), (-120, 34), (-125, 40), (-130, 48), (-140, 58),
           (-150, 60), (-160, 58)]
SA_POLY = [(-80, 10), (-75, 11), (-70, 12), (-60, 8), (-52, 5), (-50, 0),
           (-45, -3), (-40, -5), (-35, -8), (-38, -15), (-40, -22),
           (-48, -27), (-55, -35), (-65, -40), (-68, -50), (-70, -54),
           (-73, -50), (-73, -40), (-73, -30), (-72, -20), (-75, -15),
           (-80, -8), (-81, -3), (-80, 2)]
AF_POLY = [(-17, 15), (-15, 25), (-10, 30), (-5, 35), (0, 36), (10, 37),
           (15, 32), (20, 32), (30, 31), (32, 28), (35, 28), (38, 22),
           (40, 15), (43, 11), (48, 11), (51, 10), (45, 5), (42, 0),
           (40, -5), (40, -10), (35, -18), (32, -26), (28, -33), (20, -35),
           (17, -32), (15, -27), (12, -18), (12, -10), (9, -1), (9, 4),
           (-8, 5), (-13, 8)]
EU_POLY = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
           (-2, 50), (0, 51), (3, 53), (8, 55), (8, 57), (10, 58),
           (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 65),
           (35, 66), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73),
           (90, 75), (100, 76), (110, 74), (120, 73), (130, 72), (140, 72),
           (150, 70), (160, 70), (170, 67), (178, 65), (170, 62), (162, 60),
           (158, 55), (155, 50), (150, 45), (142, 42), (140, 38), (135, 35),
           (130, 33), (127, 35), (122, 38), (120, 32), (118, 28), (112, 22),
           (108, 18), (105, 10), (103, 7), (100, 8), (98, 12), (95, 16),
           (92, 20), (88, 22), (86, 20), (80, 15), (77, 8), (75, 12),
           (72, 20), (68, 23), (65, 25), (62, 25), (58, 26), (55, 26),
           (52, 28), (50, 30), (48, 30), (44, 29), (40, 32), (36, 36),
           (32, 36), (28, 37), (26, 38), (23, 36), (22, 37), (19, 40),
           (16, 38), (12, 42), (10, 44), (8, 44), (3, 43), (0, 40),
           (-2, 37), (-6, 36), (-9, 37)]
AU_POLY = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
           (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
           (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
           (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
           (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
UK_POLY = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
           (-1, 51)]
JP_POLY = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 35),
           (140, 37), (141, 39), (141, 42), (143, 44), (145, 44),
           (142, 42), (140, 39), (139, 36), (136, 34), (133, 34),
           (131, 32)]
LAND_POLYS = [NA_POLY, SA_POLY, AF_POLY, EU_POLY, AU_POLY, UK_POLY, JP_POLY]


def draw_map(draw, y, h):
    draw.rectangle([MX, y, MX + CW - 1, y + h - 1], fill=SEA)
    def px(lon):
        return MX + (lon + 170.0) / 360.0 * CW
    def py(lat):
        return y + (75.0 - lat) / 130.0 * h
    for lon in range(-150, 181, 30):
        draw.line([(px(lon), y), (px(lon), y + h - 1)], fill=GRID, width=1)
    for poly in LAND_POLYS:
        pts = [(px(lon), py(lat)) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=(128, 142, 110))
    for i, (lon, lat) in enumerate(PINS):
        tx, ty = px(lon), py(lat)
        dx, dy = PIN_NUDGE.get(i, (0, 0))
        cx, cy = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            draw.line([(tx, ty), (cx, cy)], fill=MUTED, width=1)
            draw.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                     outline=(255, 255, 255), width=1)
        num = str(i + 1)
        fnt = font(9, bold=True)
        draw.text((cx - text_w(draw, num, fnt) / 2, cy - 6), num, font=fnt,
                  fill=(255, 255, 255))


# ---- numbers strip + footer ------------------------------------------

def draw_numbers(draw, y):
    label = "THURSDAY IN NUMBERS"
    fnt = font(10, bold=True)
    draw.text((MX, y + 2), label, font=fnt, fill=INK)
    lx = MX + text_w(draw, label, fnt) + 18
    items = []
    total = 0
    for num, word in NUMBERS:
        nw = text_w(draw, num, font(13, bold=True))
        ww = text_w(draw, word, font(9))
        items.append((num, word, nw + 4 + ww))
        total += nw + 4 + ww
    gap = (MX + CW - lx - total) / max(1, len(items))
    cx = lx
    for num, word, iw in items:
        draw.text((cx, y), num, font=font(13, bold=True), fill=RED)
        draw.text((cx + text_w(draw, num, font(13, bold=True)) + 4, y + 3),
                  word, font=font(9), fill=INK)
        cx += iw + gap


def draw_footer(draw, y):
    fnt = font(8)
    assert fit_one_line(draw, SOURCES_LINE, fnt, CW), "sources line too long"
    draw.text((MX, y), SOURCES_LINE, font=fnt, fill=MUTED)
    assert fit_one_line(draw, DATE_LINE, fnt, CW), "date line too long"
    draw.text((MX, y + 11), DATE_LINE, font=fnt, fill=MUTED)
    lines = wrap(draw, EXCLUDED, font(7), CW)
    assert len(lines) <= 2, "excluded footer wraps to %d lines" % len(lines)
    for i, line in enumerate(lines):
        draw.text((MX, y + 22 + i * 11), line, font=font(7), fill=MUTED)


# ---- page assembly ---------------------------------------------------

def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead: 8–56
    title = "THURSDAY 3 DECEMBER 2026"
    fnt = font(28, bold=True)
    draw.text((MX, 6), title, font=fnt, fill=INK)
    tag = "21 STORIES · 13 SCENES · 8 REGIONS"
    fnt = font(11, bold=True)
    draw.text((MX + CW - text_w(draw, tag, fnt), 12), tag, font=fnt,
              fill=MUTED)
    sub = ("ONE DAY, ONE PICTURE — EVERY STORY OCCURRED OR BROKE ON "
           "THURSDAY 3 DECEMBER 2026")
    fnt = font(11)
    assert fit_one_line(draw, sub, fnt, CW), "masthead sub-line too long"
    draw.text((MX, 41), sub, font=fnt, fill=RED)
    draw.rectangle([MX, 54, MX + CW - 1, 55], fill=RED)

    # Spine: 56–72
    draw.line([(MX, 64), (MX + CW - 1, 64)], fill=RULE, width=1)
    for label, cx in (("DAWN", 170), ("MIDDAY", 512), ("EVENING", 854)):
        fnt = font(10, bold=True)
        tw = text_w(draw, label, fnt)
        draw.rectangle([cx - tw / 2 - 6, 57, cx + tw / 2 + 6, 71],
                       fill=PAPER)
        draw.text((cx - tw / 2, 58), label, font=fnt, fill=NAVY)

    y = 72
    # DAWN: header 15 + leads 138 + gap 4 + briefs 114 = 271
    band_header(draw, y, "DAWN — ASIA & THE PACIFIC", "STORIES 1–4")
    y += 15
    lead_w = (CW - 8) // 2
    for i, story in enumerate(LEADS_DAWN):
        draw_lead(draw, MX + i * (lead_w + 8), y, lead_w, 138, story)
    y += 138 + 4
    brief_w = (CW - 8) // 2
    for i, story in enumerate(BRIEFS_DAWN):
        draw_brief(draw, MX + i * (brief_w + 8), y, brief_w, 114, story,
                   wide=True)
    y += 114
    assert y == 343, "dawn band ends at %d, expected 343" % y

    # MIDDAY: header 15 + pictured 114 + gap 4 + list 98 = 231
    band_header(draw, y, "MIDDAY — EUROPE, AFRICA & THE MIDDLE EAST",
                "STORIES 5–10")
    y += 15
    col_w = (CW - 5 * 8) // 6
    for i, story in enumerate(BRIEFS_MIDDAY):
        draw_brief(draw, MX + i * (col_w + 8), y, col_w, 114, story)
    y += 114 + 4
    draw_brief_list(draw, y)
    y += 98
    assert y == 574, "midday band ends at %d, expected 574" % y

    # EVENING: header 15 + leads 138 + gap 4 + briefs 114 = 271
    band_header(draw, y, "EVENING — THE AMERICAS", "STORIES 11–13")
    y += 15
    for i, story in enumerate(LEADS_EVENING):
        draw_lead(draw, MX + i * (lead_w + 8), y, lead_w, 138, story)
    y += 138 + 4
    draw_brief(draw, MX, y, CW, 114, BRIEF_WMO, wide=True)
    y += 114
    assert y == 845, "evening band ends at %d, expected 845" % y

    # MAP: header 12 + map 98 = 110
    draw.text((MX, y), "THE DAY ON THE MAP — 13 NUMBERED PINS MATCH THE "
              "13 PICTURED STORIES", font=font(10, bold=True), fill=INK)
    y += 12
    draw_map(draw, y, 98)
    y += 98
    assert y == 955, "map block ends at %d, expected 955" % y

    # NUMBERS: 16
    draw_numbers(draw, y)
    y += 16
    assert y == 971, "numbers strip ends at %d, expected 971" % y

    # FOOTER: 51 (4 lines)
    draw_footer(draw, y)
    y += 51
    assert y == 1022, "content ends at %d, expected 1022" % y

    img.save(OUT, format="PNG")
    print("wrote %s (%dx%d)" % (OUT, W, H))


if __name__ == "__main__":
    render()
