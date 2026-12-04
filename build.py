"""news-image-20261203 v12 — "The World in One Day: v9 Leads, Widow-Free".

A newspaper-front-page image summing up Thursday 3 December 2026 as a
day timeline: 32 verified stories, 12 regions, 13 drawn scenes.
H12: v9's 138px lead cards (lead scenes back to ~66px, the size that
carried v5) + v11's equal-weight 55px floor for all pictured briefs and
its full-frame Capitol/ledger redraws + widow-free headlines fitted by
measurement + higher-contrast elephant/storm/film scenes. Same 32
verified stories, 12 regions, 13 drawn scenes; facts verbatim from
stories.md. Deterministic: run twice, entry.png is byte-identical.
Python 3 + Pillow only; no network at runtime.
"""

import hashlib
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu/"
SANS = FD + "DejaVuSans.ttf"
SANSB = FD + "DejaVuSans-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SERIFB = FD + "DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(round(size)))


def text_w(text, path, size):
    return font(path, size).getlength(text)


# ---------------------------------------------------------------- palette
PAPER = (253, 248, 239)
INK = (25, 25, 25)
GREY = (92, 86, 76)
BORDER = (198, 190, 172)
DAWN = (180, 83, 9)
MIDDAY = (29, 78, 216)
EVENING = (109, 40, 217)
RED = (139, 26, 26)
NAVY = (16, 32, 64)
GOLD = (212, 175, 55)
GREEN = (31, 122, 31)
BLUE = (29, 78, 216)
AMBER = (176, 106, 0)

BADGE_FILL = {"CONFIRMED": GREEN, "REPORTED": BLUE, "CLAIM": AMBER}

# ---------------------------------------------------------------- geometry
W, H = 1024, 1024
MX = 10
CW = W - 2 * MX  # 1004

# ---------------------------------------------------------------- data
# headline/deck are card-length trims of the verified facts in stories.md;
# every date, number and name is verbatim. badge = verification status.
# scene = key into SCENES below, or None for text-only cards.
STORIES = [
    dict(n=1, zone="dawn", cat="SUMMIT", place="BEIJING", lead=True,
         headline="Kim rolls into Beijing by armoured train",
         deck="First state visit to China in 15 years. Kim meets Xi Jinping, who pledges stronger ties.",
         why="Pyongyang's closest ally, in person.",
         source="KCNA · Reuters", badge="CONFIRMED", scene="train"),
    dict(n=2, zone="dawn", cat="QUAKE", place="ALEUTIAN ISLANDS", lead=True,
         headline="M7.5 quake shakes Alaska's Aleutians",
         deck="A magnitude 7.5 earthquake strikes the Aleutian Islands; a tsunami warning is issued.",
         why="A Pacific warning, watched closely.",
         source="USGS · Reuters", badge="CONFIRMED", scene="quake"),
    dict(n=3, zone="dawn", cat="POLITICS", place="NEW DELHI",
         headline="Lok Sabha passes Delimitation Bill",
         deck="Passed by 363 votes: 850 seats, 33% women.",
         source="Reuters · The Hindu", badge="CONFIRMED", scene="parliament"),
    dict(n=4, zone="dawn", cat="CRICKET", place="INDIA",
         headline="India-NZ Test drawn",
         deck="Series stands at 0-0 after the draw.",
         source="Reuters · ESPNcricinfo", badge="CONFIRMED", scene="cricket"),
    dict(n=5, zone="dawn", cat="ECONOMY", place="TOKYO",
         headline="Japan services hit six-month low",
         deck="Services PMI eases to 50.9.",
         source="Reuters · S&P Global", badge="CONFIRMED", scene=None),
    dict(n=6, zone="dawn", cat="CULTURE", place="BANGKOK",
         headline="Chud Thai joins UNESCO",
         deck="Thailand's national dress honoured.",
         source="UNESCO", badge="CONFIRMED", scene=None),
    dict(n=7, zone="midday", cat="DISASTER", place="MAURITANIA",
         headline="224 dead in capsize",
         deck="At least 224 dead off Mauritania.",
         source="Reuters · AP", badge="CONFIRMED", scene="sea"),
    dict(n=8, zone="midday", cat="WAR", place="KYIV",
         headline="Jet drones kill 25 across Ukraine",
         deck="Opera, embassy hit; 10 dead in Kyiv.",
         source="BBC · Washington Post", badge="REPORTED", scene="kyiv"),
    dict(n=9, zone="midday", cat="OBITUARY", place="LONDON",
         headline="Caine dies aged 93",
         deck="The British screen legend dies.",
         source="BBC · Reuters", badge="CONFIRMED", scene="film"),
    dict(n=10, zone="midday", cat="ENERGY", place="HORMUZ",
         headline="Brent tops $96 as Hormuz fears grow",
         deck="Brent above $96 on Hormuz fears.",
         source="Reuters", badge="REPORTED", scene="derrick"),
    dict(n=11, zone="midday", cat="WAR", place="WEST BANK",
         headline="Settlers torch West Bank churches",
         deck="Churches set ablaze in West Bank.",
         source="Reuters · AP", badge="REPORTED", scene="church"),
    dict(n=12, zone="midday", cat="WILDLIFE", place="BOTSWANA",
         headline="41 elephants die",
         deck="Kalahari; water shortage suspected.",
         source="BBC", badge="CONFIRMED", scene="elephant"),
    dict(n=13, zone="midday", cat="WAR", place="LEBANON",
         headline="UN finds war crimes",
         deck="Reasonable grounds, UN finds.",
         source="UN · Reuters", badge="REPORTED", scene=None),
    dict(n=14, zone="midday", cat="WAR", place="KYIV",
         headline="Strikes damage envoy's residence",
         deck="Envoy's residence damaged.",
         source="Reuters · BBC", badge="REPORTED", scene=None),
    dict(n=15, zone="midday", cat="WAR", place="TEHRAN",
         headline="Iran used Starlink",
         deck="Post: Iran used Starlink on US forces.",
         source="Washington Post", badge="REPORTED", scene=None),
    dict(n=16, zone="midday", cat="WAR", place="GAZA",
         headline="Two MSF staff killed in Gaza strike",
         deck="MSF clinic hit in Gaza.",
         source="MSF · Reuters", badge="REPORTED", scene=None),
    dict(n=17, zone="midday", cat="ECONOMY", place="PARIS",
         headline="French poverty highest in 30 years",
         deck="Poverty highest since 1996.",
         source="Reuters · INSEE", badge="CONFIRMED", scene=None),
    dict(n=18, zone="midday", cat="ECONOMY", place="BRUSSELS",
         headline="Eurozone jobless rate rises to 6.6%",
         deck="Eurozone jobless up to 6.6%.",
         source="Eurostat · Reuters", badge="CONFIRMED", scene=None),
    dict(n=19, zone="midday", cat="EUROPE", place="NICOSIA",
         headline="Cyprus joins Schengen area",
         deck="Cyprus joins the Schengen area.",
         source="Reuters", badge="CONFIRMED", scene=None),
    dict(n=20, zone="midday", cat="WAR", place="KHARKIV",
         headline="6 killed in bus strike",
         deck="Strike hits a Kharkiv bus station.",
         source="AP", badge="REPORTED", scene=None),
    dict(n=21, zone="midday", cat="EUROPE", place="VILNIUS",
         headline="Lithuania guards Kaliningrad border",
         deck="Troops at the Kaliningrad border.",
         source="Reuters", badge="REPORTED", scene=None),
    dict(n=22, zone="midday", cat="EUROPE", place="BERLIN",
         headline="Germany vows\nUkraine support",
         deck="Vow after Kyiv drone strike.",
         source="Reuters", badge="CONFIRMED", scene=None),
    dict(n=23, zone="midday", cat="ENERGY", place="FALKLANDS",
         headline="Tribunal lets UK oil drilling proceed",
         deck="Bid to halt UK drilling rejected.",
         source="Reuters", badge="REPORTED", scene=None),
    dict(n=24, zone="midday", cat="CLIMATE", place="CLIMATE",
         headline="November tops 2°C",
         deck="2°C above pre-industrial.",
         source="Copernicus · BBC", badge="CONFIRMED", scene=None),
    dict(n=25, zone="midday", cat="WAR", place="KYIV",
         headline="Kyiv seeks air defences",
         deck="60 Patriot interceptors await approval.",
         source="Reuters", badge="REPORTED", scene=None),
    dict(n=26, zone="midday", cat="ECONOMY", place="BEIRUT",
         headline="Lebanon rebuild $11bn",
         deck="Rebuild to cost over $11bn.",
         source="Reuters", badge="REPORTED", scene=None),
    dict(n=27, zone="evening", cat="OBITUARY", place="OMAHA", lead=True,
         headline="Warren Buffett dies at 96",
         deck="Led Berkshire Hathaway for six decades; tributes pour in worldwide.",
         why="The greatest investor of his age.",
         source="Berkshire Hathaway · Reuters", badge="CONFIRMED", scene="ledger"),
    dict(n=28, zone="evening", cat="POLITICS", place="WASHINGTON", lead=True,
         headline="House votes out Epstein files",
         deck="The House votes 419-4 to force release of more Epstein files.",
         why="A vote to open the files at last.",
         source="AP · Reuters", badge="CONFIRMED", scene="capitol"),
    dict(n=29, zone="evening", cat="WEATHER", place="CALIFORNIA",
         headline="Storm threatens Southern California",
         deck="Flash-flood fears hit Southern California.",
         source="NWS · AP", badge="REPORTED", scene="storm"),
    dict(n=30, zone="evening", cat="PROTEST", place="LA PAZ",
         headline="Tear gas fired at drivers",
         deck="Tear gas on day 3 of strike.",
         source="AP", badge="REPORTED", scene=None),
    dict(n=31, zone="evening", cat="POLITICS", place="WASHINGTON",
         headline="Senate passes Epstein bill",
         deck="Second bill passes; goes to Trump.",
         source="AP", badge="CONFIRMED", scene=None),
    dict(n=32, zone="evening", cat="POLITICS", place="WASHINGTON",
         headline="Trump seeks $1.5tn budget",
         deck="Trump urges $1.5 trillion military budget.",
         source="Reuters", badge="REPORTED", scene=None),
]

ZONES = {
    "dawn": dict(color=DAWN, label="DAWN — ASIA & THE PACIFIC · 00:00–08:00 UTC",
                 short="DAWN · ASIA & PACIFIC · 00:00–08:00 UTC",
                 band="DAWN — ASIA & THE PACIFIC — 00:00–08:00 UTC",
                 span="STORIES 1–6", nums=list(range(1, 7))),
    "midday": dict(color=MIDDAY, label="MIDDAY — EUROPE · AFRICA · THE MIDDLE EAST · 08:00–16:00 UTC",
                   short="MIDDAY · EUROPE · AFRICA · MIDDLE EAST · 08:00–16:00 UTC",
                   band="MIDDAY — EUROPE · AFRICA · THE MIDDLE EAST — 08:00–16:00 UTC",
                   span="STORIES 7–26", nums=list(range(7, 27))),
    "evening": dict(color=EVENING, label="EVENING — THE AMERICAS · 16:00–24:00 UTC",
                    short="EVENING · AMERICAS · 16:00–24:00 UTC",
                    band="EVENING — THE AMERICAS — 16:00–24:00 UTC",
                    span="STORIES 27–32", nums=list(range(27, 33))),
}

NUMBERS = [
    ("96", "BUFFETT'S AGE"),
    ("7.5", "ALEUTIAN QUAKE"),
    ("224", "MIGRANTS DEAD"),
    ("363", "DELIMITATION VOTES"),
    ("$96+", "BRENT CRUDE"),
    ("419", "EPSTEIN-FILE VOTES"),
]

FOOTER_L1 = ("Sources: Reuters, KCNA, AP, BBC, USGS, NWS, UNESCO, Eurostat, INSEE, "
             "Copernicus, MSF, S&P Global, The Hindu, ESPNcricinfo, Washington Post, UN. "
             "Drawn scenes — no AI images.")
FOOTER_L2 = ("DATE CHECK — NOT 3 DEC NEWS: Estonia closed its Russia border (1 Dec, AP); "
             "the M6.8 Mexico quake (30 Nov, USGS); the Myanmar school-bus crash (29 Nov, AP). "
             "Everything on this page happened, or was first reported, on Thursday 3 December 2026.")


def by_n(n):
    return next(s for s in STORIES if s["n"] == n)


# ---------------------------------------------------------------- text tools
def wrap_lines(text, path, size, maxw):
    f = font(path, size)
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if f.getlength(trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_headline(text, sizes, maxw):
    """Largest size whose wrap is <=2 lines with no single-word last line
    (a one-line fit always wins). A '\\n' in the text forces a line break
    at that point (manual headline break). Raises if no size qualifies."""
    for size in sizes:
        lines = []
        for part in text.split("\n"):
            lines.extend(wrap_lines(part, SANSB, size, maxw))
        if len(lines) <= 2 and (len(lines) == 1 or len(lines[-1].split()) >= 2):
            return size, lines
    raise AssertionError("no widow-free fit for headline %r in %d px" % (text, maxw))


def line_h(path, size, leading=2):
    f = font(path, size)
    asc, desc = f.getmetrics()
    return asc + desc + leading


def draw_badge(d, x_right, y, text, fill, size=7):
    """Small status pill, right edge at x_right, top at y. Returns its width."""
    f = font(SANSB, size)
    tw = f.getlength(text)
    bw, bh = int(tw) + 10, 11
    x0 = x_right - bw
    d.rounded_rectangle([x0, y, x_right, y + bh], radius=5, fill=fill)
    d.text((x0 + 5, y + 1), text, font=f, fill=(255, 255, 255))
    return bw


# ---------------------------------------------------------------- scenes
# Every scene is drawn in code inside its box (x, y, w, h). No images,
# no network, no randomness: fixed coordinates only, so renders are
# byte-identical run to run.

def scene_train(d, x, y, w, h):
    """1 BEIJING — red armoured train crossing a night bridge."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 30, 58))
    for sx, sy in [(0.06, 0.12), (0.2, 0.07), (0.35, 0.16), (0.5, 0.08),
                   (0.66, 0.14), (0.8, 0.06), (0.92, 0.15), (0.12, 0.28),
                   (0.45, 0.26), (0.74, 0.3), (0.88, 0.26)]:
        d.ellipse([x + sx * w - 1, y + sy * h - 1, x + sx * w + 1, y + sy * h + 1],
                  fill=(255, 255, 220))
    d.polygon([(x, y + h * 0.62), (x + w * 0.22, y + h * 0.34),
               (x + w * 0.42, y + h * 0.62)], fill=(10, 18, 38))
    d.polygon([(x + w * 0.6, y + h * 0.62), (x + w * 0.82, y + h * 0.3),
               (x + w, y + h * 0.62)], fill=(10, 18, 38))
    # bridge deck + arches
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.68], fill=(60, 32, 28))
    for ax in (0.08, 0.3, 0.52, 0.74):
        d.arc([x + ax * w, y + h * 0.68, x + (ax + 0.2) * w, y + h * 0.98],
              start=180, end=360, fill=(120, 70, 60), width=2)
    # train: three red cars with cream roofs and lit windows
    ty, th = y + h * 0.30, h * 0.32
    for i in range(3):
        cx = x + w * (0.04 + i * 0.32)
        cw = w * 0.28
        d.rectangle([cx, ty, cx + cw, ty + th], fill=(185, 28, 28))
        d.rectangle([cx, ty, cx + cw, ty + th * 0.18], fill=(232, 214, 178))
        for wx in range(4):
            d.rectangle([cx + cw * (0.1 + wx * 0.22), ty + th * 0.34,
                         cx + cw * (0.24 + wx * 0.22), ty + th * 0.68],
                        fill=(255, 214, 120))
        d.ellipse([cx + cw * 0.12, ty + th - 3, cx + cw * 0.2, ty + th + 3],
                  fill=(30, 30, 30))
        d.ellipse([cx + cw * 0.8, ty + th - 3, cx + cw * 0.88, ty + th + 3],
                  fill=(30, 30, 30))
    # two flags on the lead car
    for fx, col in [(0.90, (222, 32, 32)), (0.95, (32, 90, 180))]:
        d.line([x + fx * w, ty - 12, x + fx * w, ty], fill=(220, 220, 220), width=1)
        d.polygon([(x + fx * w, ty - 12), (x + fx * w + 11, ty - 9),
                   (x + fx * w, ty - 6)], fill=col)


def scene_quake(d, x, y, w, h):
    """2 ALEUTIANS — dark sea, wave arcs, island, warning triangle, zigzag."""
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(8 + 10 * t), int(32 + 26 * t), int(66 + 34 * t)))
    # island silhouette with peak, lighter so it reads against the sea
    d.polygon([(x + w * 0.06, y + h * 0.62), (x + w * 0.3, y + h * 0.34),
               (x + w * 0.42, y + h * 0.5), (x + w * 0.58, y + h * 0.62)],
              fill=(34, 56, 82))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(14, 34, 58))
    # three wave arcs, brighter
    for wy, ww in [(0.68, 0.5), (0.78, 0.66), (0.88, 0.82)]:
        d.arc([x + w * 0.1, y + h * wy, x + w * (0.1 + ww), y + h * (wy + 0.16)],
              start=180, end=360, fill=(170, 215, 240), width=2)
    # seismograph zigzag: small, confined to a thin band above the waves
    pts = []
    for i in range(25):
        px = x + w * (0.04 + i * 0.038)
        py = y + h * (0.56 + (0.035 if i % 2 else -0.035))
        pts.append((px, py))
    d.line(pts, fill=(240, 140, 40), width=1)
    # yellow warning triangle, 34px, right side
    tx, ty = x + w * 0.82, y + h * 0.12
    d.polygon([(tx + 17, ty), (tx + 34, ty + 30), (tx, ty + 30)],
              fill=(245, 200, 10), outline=(20, 20, 20))
    d.rectangle([tx + 15, ty + 10, tx + 19, ty + 20], fill=(20, 20, 20))
    d.ellipse([tx + 15, ty + 23, tx + 19, ty + 27], fill=(20, 20, 20))


def scene_ledger(d, x, y, w, h):
    """27 OMAHA — open ledger, red-ruled columns, gold coins, big $."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 195))
    # open book: left page shaded darker than the right, spine visible
    d.polygon([(x + w * 0.04, y + h * 0.18), (x + w * 0.5, y + h * 0.08),
               (x + w * 0.5, y + h * 0.92), (x + w * 0.04, y + h * 0.82)],
              fill=(228, 214, 178), outline=(110, 90, 60))
    d.polygon([(x + w * 0.5, y + h * 0.08), (x + w * 0.96, y + h * 0.18),
               (x + w * 0.96, y + h * 0.82), (x + w * 0.5, y + h * 0.92)],
              fill=(255, 252, 244), outline=(110, 90, 60))
    d.line([x + w * 0.5, y + h * 0.08, x + w * 0.5, y + h * 0.92],
           fill=(110, 90, 60), width=2)
    for i in range(4):
        ly = y + h * (0.3 + i * 0.14)
        d.line([x + w * 0.08, ly, x + w * 0.46, ly + h * 0.04],
               fill=(185, 60, 60), width=1)
        d.line([x + w * 0.54, ly + h * 0.04, x + w * 0.92, ly],
               fill=(185, 60, 60), width=1)
    # big $ on the right page
    d.text((x + w * 0.68, y + h * 0.26), "$", font=font(SERIFB, 44),
           fill=(31, 92, 31))
    # four gold coins along the bottom
    for cx in (0.14, 0.3, 0.62, 0.82):
        d.ellipse([x + w * cx - 9, y + h * 0.74, x + w * cx + 9, y + h * 0.74 + 18],
                  fill=(212, 160, 23), outline=(140, 100, 10))
        d.ellipse([x + w * cx - 4, y + h * 0.74 + 5, x + w * cx + 4, y + h * 0.74 + 13],
                  outline=(140, 100, 10))


def scene_capitol(d, x, y, w, h):
    """28 WASHINGTON — white Capitol dome, wings, steps, trees, tall flag."""
    d.rectangle([x, y, x + w, y + h], fill=(191, 217, 232))
    d.ellipse([x + w * 0.06, y + h * 0.08, x + w * 0.2, y + h * 0.22],
              fill=(240, 244, 248))
    # lawn
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(74, 124, 58))
    # wings, shaded slightly darker than the centre, with grey outlines
    d.rectangle([x + w * 0.08, y + h * 0.52, x + w * 0.38, y + h * 0.78],
                fill=(232, 232, 224), outline=(150, 150, 142))
    d.rectangle([x + w * 0.62, y + h * 0.52, x + w * 0.92, y + h * 0.78],
                fill=(232, 232, 224), outline=(150, 150, 142))
    for wx in (0.14, 0.22, 0.3, 0.7, 0.78, 0.86):
        d.line([x + w * wx, y + h * 0.56, x + w * wx, y + h * 0.74],
               fill=(150, 150, 142), width=2)
    # wing windows
    for wx in (0.11, 0.19, 0.27, 0.35, 0.65, 0.73, 0.81, 0.89):
        d.rectangle([x + w * wx, y + h * 0.58, x + w * wx + 5, y + h * 0.66],
                    fill=(90, 110, 130))
    # central block + drum + tall dome, outlined
    d.rectangle([x + w * 0.38, y + h * 0.44, x + w * 0.62, y + h * 0.78],
                fill=(250, 250, 245), outline=(150, 150, 142))
    d.rectangle([x + w * 0.44, y + h * 0.32, x + w * 0.56, y + h * 0.46],
                fill=(250, 250, 245), outline=(150, 150, 142))
    for dx in (0.47, 0.5, 0.53):
        d.line([x + w * dx, y + h * 0.34, x + w * dx, y + h * 0.44],
               fill=(170, 170, 162), width=1)
    d.pieslice([x + w * 0.42, y + h * 0.06, x + w * 0.58, y + h * 0.4],
               start=180, end=360, fill=(250, 250, 245), outline=(150, 150, 142))
    d.line([x + w * 0.5, y + h * 0.02, x + w * 0.5, y + h * 0.08],
           fill=(60, 60, 60), width=2)
    d.ellipse([x + w * 0.485, y + h * 0.0, x + w * 0.515, y + h * 0.05],
              fill=(60, 60, 60))
    # steps
    for i in range(3):
        sy = y + h * (0.78 + i * 0.05)
        d.line([x + w * (0.42 - i * 0.02), sy, x + w * (0.58 + i * 0.02), sy],
               fill=(210, 210, 200), width=2)
    # trees
    for tx in (0.03, 0.97):
        d.rectangle([x + w * tx - 1, y + h * 0.66, x + w * tx + 1, y + h * 0.8],
                    fill=(90, 60, 30))
        d.ellipse([x + w * tx - 9, y + h * 0.52, x + w * tx + 9, y + h * 0.68],
                  fill=(46, 92, 46))
    # tall flag at right
    d.line([x + w * 0.93, y + h * 0.1, x + w * 0.93, y + h * 0.78],
           fill=(220, 220, 220), width=2)
    for i in range(4):
        d.rectangle([x + w * 0.93, y + h * (0.1 + i * 0.025),
                     x + w * 0.93 + 16, y + h * (0.1 + (i + 0.5) * 0.025)],
                    fill=(185, 28, 28) if i % 2 == 0 else (255, 255, 255))
    d.rectangle([x + w * 0.93, y + h * 0.1, x + w * 0.93 + 7, y + h * 0.15],
                fill=(29, 58, 120))


def scene_parliament(d, x, y, w, h):
    """3 NEW DELHI — sandstone parliament, big dome, pale blue sky, flag."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 196, 220))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(120, 150, 90))
    # main block, deeper sandstone with a darker plinth
    d.rectangle([x + w * 0.06, y + h * 0.42, x + w * 0.94, y + h * 0.78],
                fill=(198, 154, 94), outline=(140, 105, 60))
    d.rectangle([x + w * 0.06, y + h * 0.42, x + w * 0.94, y + h * 0.48],
                fill=(178, 132, 78))
    d.rectangle([x + w * 0.06, y + h * 0.72, x + w * 0.94, y + h * 0.78],
                fill=(150, 108, 62))
    # colonnade, shadow-brown columns that read against the stone
    for cx in (0.14, 0.24, 0.34, 0.66, 0.76, 0.86):
        d.rectangle([x + w * cx - 2, y + h * 0.5, x + w * cx + 2, y + h * 0.74],
                    fill=(150, 108, 62))
    # central dome, taller and rounder, darker
    d.rectangle([x + w * 0.4, y + h * 0.3, x + w * 0.6, y + h * 0.44],
                fill=(198, 154, 94), outline=(140, 105, 60))
    d.pieslice([x + w * 0.38, y + h * 0.02, x + w * 0.62, y + h * 0.36],
               start=180, end=360, fill=(176, 128, 72), outline=(140, 105, 60))
    d.line([x + w * 0.5, y + h * 0.0, x + w * 0.5, y + h * 0.06],
           fill=(120, 90, 60), width=2)
    # tricolour flag, larger, on a pole rising from the dome (absolute px:
    # the scene is only 55px tall, so fractional stripes would vanish)
    d.line([x + w * 0.5, y + 2, x + w * 0.5, y + 12], fill=(90, 90, 90), width=1)
    for i, col in enumerate([(255, 153, 51), (255, 255, 255), (19, 136, 8)]):
        d.rectangle([x + w * 0.5, y + 2 + i * 3,
                     x + w * 0.5 + 16, y + 2 + (i + 1) * 3], fill=col)


def scene_cricket(d, x, y, w, h):
    """4 INDIA — green pitch, white stumps, bat, red ball, 0-0 board."""
    d.rectangle([x, y, x + w, y + h], fill=(63, 143, 58))
    d.rectangle([x + w * 0.38, y, x + w * 0.62, y + h], fill=(196, 164, 110))
    d.rectangle([x, y + h * 0.8, x + w, y + h], fill=(46, 110, 44))
    # stumps, slim, left; bails as two short segments, not one bar
    for sx in (0.14, 0.18, 0.22):
        d.rectangle([x + w * sx, y + h * 0.54, x + w * sx + 2, y + h * 0.76],
                    fill=(250, 244, 220))
    d.rectangle([x + w * 0.135, y + h * 0.52, x + w * 0.175, y + h * 0.54],
                fill=(250, 244, 220))
    d.rectangle([x + w * 0.185, y + h * 0.52, x + w * 0.225, y + h * 0.54],
                fill=(250, 244, 220))
    # bat, narrow blade with a handle, leaning over the pitch
    d.polygon([(x + w * 0.52, y + h * 0.34), (x + w * 0.56, y + h * 0.36),
               (x + w * 0.5, y + h * 0.68), (x + w * 0.46, y + h * 0.66)],
              fill=(222, 190, 140), outline=(140, 100, 60))
    d.line([x + w * 0.54, y + h * 0.35, x + w * 0.58, y + h * 0.24],
           fill=(140, 100, 60), width=3)
    # red ball, larger, at the bat's toe
    d.ellipse([x + w * 0.6, y + h * 0.64, x + w * 0.6 + 11, y + h * 0.64 + 11],
              fill=(192, 57, 43), outline=(120, 30, 20))
    # scoreboard 0-0, top-right, clear of bat and ball
    d.rectangle([x + w * 0.78, y + 3, x + w * 0.97, y + 17], fill=(24, 32, 40))
    d.text((x + w * 0.8, y + 4), "0-0", font=font(SANSB, 10), fill=(255, 255, 255))


def scene_sea(d, x, y, w, h):
    """7 MAURITANIA — capsized hull in teal waves, orange life ring."""
    d.rectangle([x, y, x + w, y + h], fill=(27, 122, 140))
    for wy in (0.25, 0.5, 0.75):
        d.arc([x - w * 0.1, y + h * wy, x + w * 0.5, y + h * (wy + 0.3)],
              start=180, end=360, fill=(120, 200, 215), width=2)
        d.arc([x + w * 0.5, y + h * wy, x + w * 1.1, y + h * (wy + 0.3)],
              start=180, end=360, fill=(90, 180, 200), width=2)
    # capsized hull, tilted dark half-ellipse
    d.pieslice([x + w * 0.06, y + h * 0.3, x + w * 0.56, y + h * 0.72],
               start=180, end=360, fill=(52, 38, 30))
    d.rectangle([x + w * 0.06, y + h * 0.5, x + w * 0.56, y + h * 0.56],
                fill=(52, 38, 30))
    d.line([x + w * 0.1, y + h * 0.52, x + w * 0.52, y + h * 0.52],
           fill=(200, 160, 120), width=2)
    # orange life ring, right
    cx, cy, r = x + w * 0.78, y + h * 0.62, 11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(240, 110, 20), width=5)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=1)
    for a in (45, 135, 225, 315):
        import math as _m
        ax, ay = cx + r * 0.72 * _m.cos(_m.radians(a)), cy + r * 0.72 * _m.sin(_m.radians(a))
        d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=(255, 255, 255))


def scene_kyiv(d, x, y, w, h):
    """8 KYIV — dusk skyline, drone silhouettes, flames and smoke."""
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(59 + 120 * t), int(42 + 40 * t), int(77 - 20 * t)))
    # skyline silhouette
    base = y + h * 0.78
    heights = [(0.0, 0.42), (0.14, 0.3), (0.26, 0.52), (0.4, 0.36),
               (0.52, 0.48), (0.64, 0.3), (0.76, 0.44), (0.88, 0.34)]
    for fx, fh in heights:
        d.rectangle([x + w * fx, base - h * fh, x + w * (fx + 0.12), base],
                    fill=(36, 26, 46))
    # lit windows
    for wx, wy in [(0.05, 0.5), (0.2, 0.42), (0.3, 0.6), (0.45, 0.48),
                   (0.57, 0.58), (0.7, 0.44), (0.8, 0.56), (0.92, 0.46)]:
        d.rectangle([x + w * wx, y + h * wy, x + w * wx + 3, y + h * wy + 4],
                    fill=(255, 190, 80))
    # flames over the opera block, centre
    for fx, fh, col in [(0.44, 0.34, (232, 106, 28)), (0.5, 0.44, (242, 160, 28)),
                        (0.56, 0.3, (232, 106, 28))]:
        d.polygon([(x + w * fx, base), (x + w * (fx + 0.03), base - h * fh),
                   (x + w * (fx + 0.06), base)], fill=col)
    # smoke
    for sx, sy, sr in [(0.5, 0.3, 7), (0.56, 0.2, 9), (0.62, 0.3, 6)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                  fill=(120, 115, 120))
    # three drone silhouettes
    for dx, dy in [(0.2, 0.18), (0.68, 0.12), (0.84, 0.24)]:
        cx, cy = x + w * dx, y + h * dy
        d.line([cx - 6, cy, cx + 6, cy], fill=(15, 12, 20), width=2)
        d.line([cx, cy - 4, cx, cy + 4], fill=(15, 12, 20), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(15, 12, 20))


def scene_film(d, x, y, w, h):
    """9 LONDON — film reel and clapperboard on a dark stage; 93 badge."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 28, 34))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(58, 48, 40))
    # filled silver reel, left-centre
    cx, cy, r = x + w * 0.3, y + h * 0.48, 17
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(192, 196, 204),
              outline=(120, 124, 132))
    for a in (0, 72, 144, 216, 288):
        import math as _m
        hx = cx + 10 * _m.cos(_m.radians(a))
        hy = cy + 10 * _m.sin(_m.radians(a))
        d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=(40, 40, 46))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(60, 60, 66))
    # clapperboard, right, below the 93 badge
    bx, by = x + w * 0.58, y + h * 0.42
    d.polygon([(bx, by), (bx + w * 0.36, by - 6), (bx + w * 0.36, by + 4),
               (bx, by + 10)], fill=(240, 240, 240))
    for i in range(4):
        sx = bx + i * w * 0.09
        d.polygon([(sx, by - 1), (sx + w * 0.045, by - 5), (sx + w * 0.045, by + 3),
                   (sx, by + 7)], fill=(20, 20, 20))
    d.rectangle([bx, by + 10, bx + w * 0.36, by + 32], fill=(235, 235, 230),
                outline=(20, 20, 20))
    d.line([bx + 4, by + 18, bx + w * 0.36 - 4, by + 18], fill=(120, 120, 120), width=1)
    d.line([bx + 4, by + 25, bx + w * 0.36 - 4, by + 25], fill=(120, 120, 120), width=1)
    # gold 93 badge, top-right corner, clear of reel and board
    bx2, by2 = x + w - 14, y + 13
    d.ellipse([bx2 - 10, by2 - 10, bx2 + 10, by2 + 10], fill=(212, 175, 55),
              outline=(140, 110, 20))
    d.text((bx2 - 7, by2 - 7), "93", font=font(SANSB, 10), fill=(30, 30, 30))


def scene_derrick(d, x, y, w, h):
    """10 HORMUZ — black oil derrick against a gold sun, pump jack."""
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(242 - 30 * t), int(193 - 60 * t), int(78 + 40 * t)))
    # gold sun, upper right
    d.ellipse([x + w * 0.66, y + h * 0.06, x + w * 0.66 + 26, y + h * 0.06 + 26],
              fill=(232, 169, 28))
    # derrick, left-centre
    bx = x + w * 0.18
    d.polygon([(bx, y + h * 0.92), (bx + 6, y + h * 0.12), (bx + 16, y + h * 0.12),
               (bx + 26, y + h * 0.92)], fill=(24, 20, 18))
    for i in range(4):
        yy = y + h * (0.28 + i * 0.16)
        d.line([bx + 3, yy, bx + 23, yy + h * 0.08], fill=(242, 193, 78), width=1)
    # pump jack, right-bottom
    jx, jy = x + w * 0.6, y + h * 0.72
    d.polygon([(jx, jy), (jx + 34, jy - 12), (jx + 40, jy - 6), (jx + 6, jy + 6)],
              fill=(24, 20, 18))
    d.rectangle([jx + 14, jy - 4, jx + 18, jy + 12], fill=(24, 20, 18))
    d.ellipse([jx + 36, jy - 12, jx + 44, jy - 4], fill=(24, 20, 18))
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(40, 28, 20))


def scene_church(d, x, y, w, h):
    """11 WEST BANK — stone church, flames, grey smoke."""
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(217 - 20 * t), int(160 - 30 * t), int(90 - 10 * t)))
    # church body + tower
    d.rectangle([x + w * 0.2, y + h * 0.4, x + w * 0.72, y + h * 0.82],
                fill=(203, 184, 154), outline=(140, 120, 95))
    d.polygon([(x + w * 0.2, y + h * 0.4), (x + w * 0.46, y + h * 0.2),
               (x + w * 0.72, y + h * 0.4)], fill=(178, 150, 116))
    d.rectangle([x + w * 0.6, y + h * 0.22, x + w * 0.72, y + h * 0.82],
                fill=(203, 184, 154), outline=(140, 120, 95))
    d.line([x + w * 0.66, y + h * 0.08, x + w * 0.66, y + h * 0.22],
           fill=(60, 50, 40), width=2)
    d.line([x + w * 0.62, y + h * 0.12, x + w * 0.7, y + h * 0.12],
           fill=(60, 50, 40), width=2)
    # arched door + window
    d.pieslice([x + w * 0.4, y + h * 0.56, x + w * 0.52, y + h * 0.68],
               start=180, end=360, fill=(70, 55, 40))
    d.rectangle([x + w * 0.4, y + h * 0.62, x + w * 0.52, y + h * 0.82],
                fill=(70, 55, 40))
    d.rectangle([x + w * 0.28, y + h * 0.5, x + w * 0.34, y + h * 0.62],
                fill=(70, 55, 40))
    # flames at the base
    for fx, fh, col in [(0.22, 0.3, (232, 106, 28)), (0.3, 0.42, (242, 160, 28)),
                        (0.4, 0.26, (232, 106, 28)), (0.62, 0.34, (242, 160, 28))]:
        d.polygon([(x + w * fx, y + h * 0.86), (x + w * (fx + 0.04), y + h * (0.86 - fh)),
                   (x + w * (fx + 0.08), y + h * 0.86)], fill=col)
    # smoke
    for sx, sy, sr in [(0.36, 0.22, 7), (0.44, 0.12, 9), (0.52, 0.2, 6)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                  fill=(130, 125, 120))


def scene_elephant(d, x, y, w, h):
    """12 BOTSWANA — big dark elephant, white tusk, acacia, sun. High contrast."""
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(240 - 20 * t), int(208 - 60 * t), int(137 - 40 * t)))
    # sun, top-left
    d.ellipse([x + w * 0.06, y + h * 0.06, x + w * 0.06 + 16, y + h * 0.06 + 16],
              fill=(247, 227, 161))
    # ground
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(180, 130, 55))
    # acacia, right, dark green flat top
    tx = x + w * 0.88
    d.rectangle([tx - 2, y + h * 0.5, tx + 2, y + h * 0.8], fill=(90, 60, 30))
    d.ellipse([tx - 16, y + h * 0.38, tx + 16, y + h * 0.52], fill=(47, 82, 51))
    # elephant, large dark grey profile facing left, fills most of the frame
    ex, ey = x + w * 0.42, y + h * 0.42
    d.ellipse([ex - w * 0.3, ey - 4, ex + w * 0.28, ey + h * 0.36],
              fill=(74, 74, 77), outline=(40, 40, 43))
    d.ellipse([ex - w * 0.34, ey - 2, ex - w * 0.14, ey + h * 0.2],
              fill=(74, 74, 77), outline=(40, 40, 43))
    # big lighter ear on the head
    d.ellipse([ex - w * 0.2, ey - 12, ex - w * 0.04, ey + 6],
              fill=(110, 110, 114), outline=(60, 60, 63))
    # trunk, thick, curving down-left with a curl at the tip
    d.line([(ex - w * 0.33, ey + 2), (ex - w * 0.38, ey + h * 0.2),
            (ex - w * 0.36, ey + h * 0.32), (ex - w * 0.31, ey + h * 0.36)],
           fill=(74, 74, 77), width=8)
    # white tusk, long and clearly visible below the trunk base
    d.polygon([(ex - w * 0.31, ey + h * 0.14), (ex - w * 0.44, ey + h * 0.28),
               (ex - w * 0.32, ey + h * 0.24)], fill=(250, 248, 240),
              outline=(200, 198, 190))
    # legs, four distinct columns with gaps
    for lx in (-0.24, -0.08, 0.08, 0.22):
        d.rectangle([ex + w * lx - 4, ey + h * 0.3, ex + w * lx + 4, y + h * 0.8],
                    fill=(74, 74, 77))
    # eye, white dot so it reads on the dark head
    d.ellipse([ex - w * 0.27 - 2, ey - 5, ex - w * 0.27 + 2, ey - 1],
              fill=(250, 250, 250))
    # tail at the rear
    d.line([(ex + w * 0.28, ey + h * 0.05), (ex + w * 0.3, ey + h * 0.3)],
           fill=(60, 60, 63), width=2)


def scene_storm(d, x, y, w, h):
    """29 CALIFORNIA — storm clouds on lighter slate-blue, rain, big bolt."""
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(107 - 20 * t), int(127 - 20 * t), int(158 - 30 * t)))
    # dark clouds with lighter undersides
    for cx, cy, cr in [(0.2, 0.22, 18), (0.45, 0.14, 22), (0.72, 0.24, 20),
                       (0.88, 0.14, 14)]:
        d.ellipse([x + w * cx - cr, y + h * cy - cr * 0.6,
                   x + w * cx + cr, y + h * cy + cr * 0.6], fill=(58, 70, 92))
    # rain streaks
    for rx in (0.08, 0.2, 0.32, 0.44, 0.56, 0.68, 0.8, 0.92):
        d.line([x + w * rx, y + h * 0.5, x + w * (rx - 0.04), y + h * 0.78],
               fill=(180, 205, 235), width=2)
    # big yellow lightning bolt, centre-right
    bx = x + w * 0.62
    d.polygon([(bx, y + h * 0.3), (bx + 12, y + h * 0.3), (bx + 4, y + h * 0.58),
               (bx + 12, y + h * 0.58), (bx - 4, y + h * 0.92), (bx - 2, y + h * 0.6),
               (bx - 8, y + h * 0.6)], fill=(245, 217, 10),
              outline=(200, 160, 0))
    # dark hills at the bottom
    d.polygon([(x, y + h), (x, y + h * 0.86), (x + w * 0.4, y + h * 0.8),
               (x + w, y + h * 0.88), (x + w, y + h)], fill=(40, 48, 66))


SCENES = {
    "train": scene_train, "quake": scene_quake, "ledger": scene_ledger,
    "capitol": scene_capitol, "parliament": scene_parliament,
    "cricket": scene_cricket, "sea": scene_sea, "kyiv": scene_kyiv,
    "film": scene_film, "derrick": scene_derrick, "church": scene_church,
    "elephant": scene_elephant, "storm": scene_storm,
}


# ---------------------------------------------------------------- cards
def col_layout(x0, total_w, n, gap):
    """Integer (x, w) pairs for n equal columns with `gap` between them."""
    base = (total_w - gap * (n - 1)) // n
    rem = (total_w - gap * (n - 1)) - base * n
    out, x = [], x0
    for i in range(n):
        w = base + (1 if i < rem else 0)
        out.append((x, w))
        x += w + gap
    return out


def zone_color(zone):
    return ZONES[zone]["color"]


def header_text(s):
    return "%d · %s · %s" % (s["n"], s["cat"], s["place"])


def lead_card(d, s, x, y, w, h=138):
    zc = zone_color(s["zone"])
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=zc, width=2)
    SCENES[s["scene"]](d, x + 2, y + 2, w - 4, 60)
    draw_badge(d, x + w - 4, y + 2 + 60 - 13, s["badge"], BADGE_FILL[s["badge"]])
    tx = x + 8
    tw = w - 16
    hy = y + 66
    d.text((tx, hy), header_text(s), font=font(SANSB, 10), fill=zc)
    tag = "TOP STORY"
    tf = font(SANSB, 8)
    tagw = int(tf.getlength(tag)) + 10
    d.rounded_rectangle([x + w - 8 - tagw, hy - 1, x + w - 8, hy + 11],
                        radius=5, fill=zc)
    d.text((x + w - 8 - tagw + 5, hy), tag, font=tf, fill=(255, 255, 255))
    assert text_w(header_text(s), SANSB, 10) + tagw + 12 <= tw, "lead header %d" % s["n"]
    hy += 14
    assert text_w(s["headline"], SANSB, 20) <= tw, "lead headline %d" % s["n"]
    d.text((tx, hy), s["headline"], font=font(SANSB, 20), fill=INK)
    hy += 26
    assert text_w(s["deck"], SANS, 11) <= tw, "lead deck %d" % s["n"]
    d.text((tx, hy), s["deck"], font=font(SANS, 11), fill=INK)
    hy += 15
    assert text_w(s["why"], SANSB, 10) <= tw, "lead why %d" % s["n"]
    d.text((tx, hy), "WHY IT MATTERS: " + s["why"][0].upper() + s["why"][1:],
           font=font(SANSB, 10), fill=RED)


def pic_card(d, s, x, y, w, h=116, sizes=(13, 12, 11), deck_size=8):
    zc = zone_color(s["zone"])
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=BORDER)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, 55)
    draw_badge(d, x + w - 3, y + 1 + 55 - 13, s["badge"], BADGE_FILL[s["badge"]])
    tx = x + 6
    tw = w - 12
    hy = y + 58
    assert text_w(header_text(s), SANSB, 9) <= tw, "pic header %d" % s["n"]
    d.text((tx, hy), header_text(s), font=font(SANSB, 9), fill=zc)
    size, lines = fit_headline(s["headline"], sizes, tw)
    ly = hy + 12
    for ln in lines:
        d.text((tx, ly), ln, font=font(SANSB, size), fill=INK)
        ly += size + 2
    dy = hy + 12 + 2 * (size + 2) + 1
    assert text_w(s["deck"], SANS, deck_size) <= tw, "pic deck %d" % s["n"]
    d.text((tx, dy), s["deck"], font=font(SANS, deck_size), fill=INK)
    assert dy + deck_size + 3 <= y + h, "pic card %d overflows" % s["n"]


def text_card(d, s, x, y, w, h, sizes=(13, 12, 11), top=2):
    """Text-only card. Content block starts `top` px below the card top;
    headline leading is size+2, deck 9pt, bottom line source + badge."""
    zc = zone_color(s["zone"])
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=BORDER)
    tx = x + 6
    tw = w - 12
    hy = y + top + 1
    assert text_w(header_text(s), SANSB, 9) <= tw, "text header %d" % s["n"]
    d.text((tx, hy), header_text(s), font=font(SANSB, 9), fill=zc)
    size, lines = fit_headline(s["headline"], sizes, tw)
    ly = hy + 12
    for ln in lines:
        d.text((tx, ly), ln, font=font(SANSB, size), fill=INK)
        ly += size + 1
    dy = hy + 12 + 2 * (sizes[0] + 1) + 1
    assert text_w(s["deck"], SANS, 9) <= tw, "text deck %d" % s["n"]
    d.text((tx, dy), s["deck"], font=font(SANS, 9), fill=INK)
    by = dy + 11
    assert text_w(s["source"], SANS, 8) <= tw - 70, "text source %d" % s["n"]
    d.text((tx, by), s["source"], font=font(SANS, 8), fill=GREY)
    draw_badge(d, x + w - 6, by - 1, s["badge"], BADGE_FILL[s["badge"]])
    assert by + 10 <= y + h, "text card %d overflows" % s["n"]


def band_header(d, y, zone):
    z = ZONES[zone]
    d.rectangle([MX, y, MX + CW, y + 15], fill=z["color"])
    d.text((MX + 6, y + 2), z["band"], font=font(SANSB, 10), fill=(255, 255, 255))
    span = z["span"]
    d.text((MX + CW - 6 - text_w(span, SANSB, 10), y + 2), span,
           font=font(SANSB, 10), fill=(255, 255, 255))


# ---------------------------------------------------------------- page
def render():
    assert sorted(s["n"] for s in STORIES) == list(range(1, 33))
    assert sum(1 for s in STORIES if s["scene"]) == 13
    assert sum(1 for s in STORIES if s.get("lead")) == 4

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.text((MX, 7), "THE WORLD IN ONE DAY", font=font(SANSB, 10), fill=RED)
    kick_r = "32 STORIES · 12 REGIONS · 13 DRAWN SCENES"
    d.text((MX + CW - text_w(kick_r, SANSB, 10), 7), kick_r,
           font=font(SANSB, 10), fill=RED)
    title = "THURSDAY 3 DECEMBER 2026"
    d.text(((W - text_w(title, SERIFB, 36)) / 2, 14), title,
           font=font(SERIFB, 36), fill=(26, 48, 86))
    sub = "Kim in Beijing  ·  Buffett dies at 96  ·  Alaska quake M7.5"
    d.text(((W - text_w(sub, SANSB, 12)) / 2, 59), sub,
           font=font(SANSB, 12), fill=RED)
    d.rectangle([MX, 72, MX + CW, 73], fill=INK)

    # ---- day-arc spine: three zone segments, labels + numbered ticks
    seg_w = {"dawn": 6 * CW // 32, "midday": 20 * CW // 32, "evening": 6 * CW // 32}
    seg_x = {"dawn": MX, "midday": MX + seg_w["dawn"],
             "evening": MX + seg_w["dawn"] + seg_w["midday"]}
    seg_w["evening"] = MX + CW - seg_x["evening"]
    for zone in ("dawn", "midday", "evening"):
        z = ZONES[zone]
        d.rectangle([seg_x[zone], 74, seg_x[zone] + seg_w[zone], 91], fill=z["color"])
        assert text_w(z["short"], SANSB, 7) <= seg_w[zone] - 8, "spine label %s" % zone
        d.text((seg_x[zone] + 4, 75), z["short"], font=font(SANSB, 7),
               fill=(255, 255, 255))
        nums = z["nums"]
        for i, num in enumerate(nums):
            cx = seg_x[zone] + (i + 0.5) * seg_w[zone] / len(nums)
            t = str(num)
            d.text((cx - text_w(t, SANSB, 7) / 2, 84), t,
                   font=font(SANSB, 7), fill=(255, 255, 255))

    # ---- DAWN band
    band_header(d, 93, "dawn")
    for (x, w), n in zip(col_layout(MX, CW, 2, 8), (1, 2)):
        lead_card(d, by_n(n), x, 108, w)
    for (x, w), n in zip(col_layout(MX, CW, 4, 4), (3, 4, 5, 6)):
        s = by_n(n)
        if s["scene"]:
            pic_card(d, s, x, 250, w, sizes=(14, 13, 12, 11), deck_size=9)
        else:
            text_card(d, s, x, 250, w, 116, sizes=(14, 13, 12), top=23)

    # ---- MIDDAY band
    band_header(d, 367, "midday")
    for (x, w), n in zip(col_layout(MX, CW, 6, 4), (7, 8, 9, 10, 11, 12)):
        pic_card(d, by_n(n), x, 382, w, sizes=(13, 12, 11), deck_size=8)
    for (row_y, row_h, nums) in ((502, 70, (13, 14, 15, 16, 17)),
                                 (576, 68, (18, 19, 20, 21, 22)),
                                 (648, 68, (23, 24, 25, 26))):
        cols = col_layout(MX, CW, 5, 4) if len(nums) == 5 else col_layout(MX, CW, 4, 4)
        for (x, w), n in zip(cols, nums):
            text_card(d, by_n(n), x, row_y, w, row_h, sizes=(14, 13, 12, 11), top=2)

    # ---- EVENING band
    band_header(d, 717, "evening")
    for (x, w), n in zip(col_layout(MX, CW, 2, 8), (27, 28)):
        lead_card(d, by_n(n), x, 732, w)
    for (x, w), n in zip(col_layout(MX, CW, 4, 4), (29, 30, 31, 32)):
        s = by_n(n)
        if s["scene"]:
            pic_card(d, s, x, 874, w, sizes=(14, 13, 12, 11), deck_size=9)
        else:
            text_card(d, s, x, 874, w, 116, sizes=(14, 13, 12), top=23)

    # ---- DAY IN NUMBERS strip
    d.rectangle([MX, 992, MX + CW, 1006], fill=NAVY)
    cell_w = CW // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = MX + i * cell_w
        if i:
            d.line([cx, 994, cx, 1004], fill=(70, 82, 120), width=1)
        d.text((cx + 8, 995), num, font=font(SANSB, 12), fill=GOLD)
        lx = cx + 8 + text_w(num, SANSB, 12) + 5
        assert lx + text_w(label, SANSB, 7) <= cx + cell_w - 4, "number %s" % num
        d.text((lx, 997), label, font=font(SANSB, 7), fill=(255, 255, 255))

    # ---- footer
    assert text_w(FOOTER_L1, SANS, 7) <= CW, "footer line 1"
    assert text_w(FOOTER_L2, SANS, 7) <= CW, "footer line 2"
    d.text((MX, 1009), FOOTER_L1, font=font(SANS, 7), fill=GREY)
    d.text((MX, 1017), FOOTER_L2, font=font(SANS, 7), fill=GREY)

    return img


def main():
    img = render()
    out = os.path.join(HERE, "entry.png")
    img.save(out)
    raw = open(out, "rb").read()
    report = {
        "stories": 32,
        "regions": 12,
        "drawn_scenes": 13,
        "width": W,
        "height": H,
        "bytes": len(raw),
        "md5": hashlib.md5(raw).hexdigest(),
        "content_end_y": 1024,
    }
    with open(os.path.join(HERE, "build-report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("entry.png %d bytes md5 %s" % (len(raw), report["md5"]))


if __name__ == "__main__":
    main()
