# news-image-20261203 v13 — "Thursday, Verified: 21 Stories, 13 Scenes"

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v5/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v5/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the [make.fun bounty "Sum up 3 December's world news in one image"](https://make.fun/bounty/news-image-20261203) ($100 in USDC).

A newspaper-front-page image summing up Thursday 3 December 2026 as a
**day timeline: 21 verified stories, 8 regions, 13 drawn scenes** (4
large cards + 9 pictured briefs, 4 of them data-viz charts; 8 more
stories in a compact sourced brief list).

## Why v13

v12 (judge 980,143, rank 1,368) plateaued because it crams 32 equal
cards — thin decks, no per-card sources, a schematic map — and, worse,
it may carry stories that occurred 1–2 Dec: the #1 explicitly excludes
the Mauritania capsize and the India lower-house vote, both in our 32.
v13 therefore applies strict occurrence-date discipline first: only 5
of v12's 32 stories survive (3 as reframes); 27 are dropped and
replaced with verified 3-Dec stories from named outlets only — no
padding with shaky items, so the pool is 21, not 29. The restructure
then applies the #1's mechanisms inside our own day-timeline language:

- **13 large pictured stories** (4 leads + 9 pictured briefs) with full
  decks, WHY IT MATTERS lines, and a per-card source line naming the
  outlet(s). Zero thumbnails, zero flat-bar scenes.
- **Data-viz as scenes:** the Rajya Sabha vote is a hemicycle seat
  chart (177–65), Japan's PMI a bar chart against the 50 line, US
  jobless claims a bar chart (181K, lowest since May 1969), and the
  WMO warming story a horizontal thermometer (2.05°C vs the 1.5°C
  Paris line).
- **A real pin map** ("THE DAY ON THE MAP") — a drawn world map with
  13 numbered pins matching the 13 pictured stories, leader lines
  where true positions collide (West Bank/Jerusalem, Ottawa/
  Washington).
- **DAY IN NUMBERS strip kept** (6 numbers from the pictured stories,
  label on the same line — no orphans) and the DAWN/MIDDAY/EVENING
  spine, masthead, and footer sources + DATE CHECK from the v9/v12
  series.
- **EXCLUDED footer line** listing every dropped story with its true
  date — the date discipline made visible, as the #1 does.

## Why v12

v9 (judge 981,072, rank 271) scored best recently with its day-timeline
geometry; v10 (967,447) proved that buying bigger leads by shrinking
midday scenes into thumbnails is punished hard; v11 (973,878) proved
equal-weight 55px scenes recover only part of the loss, because its
122px leads shrank the page's two most important pictures below v5's
68px lead-scene size and its three inherited widows plus faint
elephant/storm scenes left legibility on the table. v12 therefore takes
v9's exact 138px lead-card height — restoring lead scenes to ~66px —
keeps v11's equal-weight 55px floor for all nine pictured briefs and
its full-frame Capitol/ledger redraws, and spends the remaining edge on
legibility the judge can actually see: widow-free headlines (every
headline is fitted by measurement, so no single word strands on line
two), higher-contrast elephant and storm scenes, a decluttered film
reel, and a masthead spacing fix. Same 32 verified stories, 12 regions,
13 drawn scenes, facts verbatim.

## Why v9

The line's history: v5 peaked at judge 983,775 (rank 77) with a balanced
13-scene front page; v6 (+6 stories) regressed to 979,771; v7 (a
byte-exact v5 restore) scored 977,728; v8 (focal-hierarchy rework)
977,604. Restores and tweaks cannot win — only a genuinely better
design can. The live #1 (990,626) advertises "31 dated stories,
12 regions, 13 drawn scenes, day timeline", so v9 answers with a new
structure instead of another tweak of v5's grid:

- **The day as a time arc.** Every story is numbered 1–32 in timeline
  order and ticked on a day-arc spine under the masthead: DAWN (Asia &
  the Pacific, 00:00–08:00 UTC) → MIDDAY (Europe, Africa & the Middle
  East, 08:00–16:00 UTC) → EVENING (the Americas, 16:00–24:00 UTC),
  each zone in its own colour (amber / blue / violet) across three
  bands. The page reads the way the day happened.
- **32 dated stories, 12 regions.** The weakest 8 of v5's 40 go
  (Bangladesh ODI, NY food-agency threat, Barcelona blaze, BBC review,
  Kalshi suit, Bassam Hassan, Jerusalem bread, Eisenkot bloc deals);
  the survivors are v5's verified facts verbatim.
- **The pin map is gone** (v8's weakest element), replaced by a
  DAY IN NUMBERS strip — 6 numbers, each with its label on the same
  line, so no number can ever be orphaned. Lead 2's headline is now
  "Warren Buffett dies at 96" on one line — no orphan "96".

The Kyiv toll stays the BBC headline figure (**25 killed across
Ukraine, 10 in Kyiv**, 2 Dec daytime strikes, first reported 3 Dec);
the 1 Dec residence strike (5 killed) is kept apart in the DATE CHECK
footer line. See `stories.md`.

## Files

- `build.py` — the renderer (stdlib + Pillow). Draws every scene in
  code (no AI images, no network at runtime). Deterministic: run it
  three times and `entry.png` is byte-identical. Every text block is
  measured and asserted to fit before it is drawn; headlines are
  fitted by measurement so no single word strands on a second line.
- `main.py` — entry point (stdlib only): copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR` (mode 0644). It never writes next to itself:
  the grader's program directory is read-only.
- `entry.png` — the image, 1024×1024, ≤ 1 MiB.
- `stories.md` — the full verified story list with a named source per
  story, the date table (kept 5 / dropped 27), the EXCLUDED list,
  region counts and the 13 drawn scenes.

## How to run / test

```bash
python3 build.py            # renders entry.png (asserts all text fits)
MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py   # delivers entry.png
# determinism: run build.py three times, md5 must match
python3 -c "import hashlib; print(hashlib.md5(open('entry.png','rb').read()).hexdigest())"
```

Requires Python 3 + Pillow. No network at runtime.
