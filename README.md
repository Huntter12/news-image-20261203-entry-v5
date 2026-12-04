# news-image-20261203 v16 — "The World in One Day: A Day Timeline"

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v5/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v5/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the [make.fun bounty "Sum up 3 December's world news in one image"](https://make.fun/bounty/news-image-20261203) ($100 in USDC).

A newspaper-front-page image summing up Thursday 3 December 2026 as a
**day timeline: 32 verified stories, 10 regions, 13 drawn scenes** (4
large cards + 9 pictured briefs; 19 text-only brief cards).

## Why v16

v15 (975,790) proved restoring v9's layout recovers +7,776, but its 5
number units standing in for 5 full stories diluted the page vs v12's
32 full stories (980,143) — the judge rewards FULL STORY DENSITY. v16
fuses v5's winning architecture (13 BIG drawn scenes, every scene
≥68px, leads 138px-class) with v9's day-timeline arc spine and 32 FULL
verified 3-Dec stories: the 27 carried from v13–v15 plus 5 newly
verified this run (gold +2.6% to $3,753, bitcoin −14% to a two-year
low, the White House AI accord meeting, the DoorDash–Instacart DOJ
letter, Argentina's Falklands-oil sanctions). Numbers live only in the
numbers strip and inside story text; no data-viz cards, no pin map.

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
  twice and `entry.png` is byte-identical. Every text block is
  measured and asserted to fit before it is drawn.
- `main.py` — entry point (stdlib only): copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR` (default `out/`).
- `entry.png` — the image, 1024×1024, ≤ 1 MiB.
- `stories.md` — the full verified story list with a named source per
  story, the Kyiv note, the DATE CHECK list, region counts and the
  13 drawn scenes.

## How to run / test

```bash
python3 build.py            # renders entry.png (asserts all text fits)
python3 main.py             # copies entry.png to $MAKEFUN_OUTPUT_DIR
# determinism: run build.py twice, md5 must match build-report.json
python3 -c "import hashlib; print(hashlib.md5(open('entry.png','rb').read()).hexdigest())"
```

Requires Python 3 + Pillow. No network at runtime.
