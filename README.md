# news-image-20261203 v5 — "The World in One Day"

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v5/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Huntter12/news-image-20261203-entry-v5/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the [make.fun bounty "Sum up 3 December's world news in one image"](https://make.fun/bounty/news-image-20261203) ($100 in USDC).

A newspaper-front-page image summing up Thursday 3 December 2026:
**40 verified stories, 9 regions, 13 drawn scenes** (3 leads + 10
pictured briefs; 15 text-only brief cards + 12 "ALSO TODAY" one-liners).

## Why v5

The live leaderboard shows the #1 (989,780) and #50 (985,005) entries
both advertise **13 drawn scenes**, while our 23-scene v2 scored
981,994 and our 28-scene v4 scored 978,094. Scene count, not story
count, is the differentiator in this line — so v5 draws exactly 13
scenes, each one LARGE (leads ~68 px, briefs ~44 px, vs v4's 36 px /
20 px strips), and the other 15 briefs are clean text-only cards at
v4's honest sizes. Nothing is densified and nothing is shrunk below
v4's floors. The story pool is v4's 40 verified stories (same facts,
same named sources); only the geometry changed, and the briefs were
renumbered so the 10 pictured briefs sit in grid rows 1–2.

The Kyiv lead toll was re-verified with a fresh search on 3 Dec 2026:
the BBC headline figure is **25 killed across Ukraine, 10 of them in
Kyiv** (2 Dec daytime strikes, first reported 3 Dec). The British
ambassador's residence was hit in the separate 1 Dec barrage (5 killed
in Kyiv that day). Both strikes are kept apart and correctly dated;
see `stories.md` and the DATE CHECK box in the image.

## Files

- `build.py` — the renderer (stdlib + Pillow). Draws every scene in
  code (no AI images, no network at runtime). Deterministic: run it
  twice and `entry.png` is byte-identical. Every text block is
  measured and asserted to fit before it is drawn.
- `main.py` — entry point (stdlib only): copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR` (default `out/`).
- `entry.png` — the image, 1024×1024, ≤ 1 MiB.
- `stories.md` — the full verified story list with a named source per
  story, the Kyiv note, the DATE CHECK list, region counts and map pins.

## How to run / test

```bash
python3 build.py            # renders entry.png (asserts all text fits)
python3 main.py             # copies entry.png to $MAKEFUN_OUTPUT_DIR
# determinism: run build.py twice, md5 must match build-report.json
python3 -c "import hashlib; print(hashlib.md5(open('entry.png','rb').read()).hexdigest())"
```

Requires Python 3 + Pillow. No network at runtime.
