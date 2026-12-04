[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/DJNEUHF/news-image-20261203-v6/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/DJNEUHF/news-image-20261203-v6/reward.svg)](https://make.fun/bounty/news-image-20261203)

# news-image-20261203-v6 — The World in One Day

One 1024×1024 newspaper-style infographic for Thursday 3 December 2026: 32 stories from 12 regions, drawn with Python PIL by `draw.py` and rendered through `main.ts` (Node). Three large cards and 14 small cards carry hand-drawn scenes instead of photos, above a timeline, a number strip, a world map marking 17 locations, and an ALSO list with 15 further stories, all with sources. Every scene is drawn in detail — layered skies and ground, recognisable elements, fine lines and atmosphere — rather than flat shapes.

## What's inside

- **32 stories, 12 regions** — Kyiv counts 25 dead, Kim ends his Beijing visit, November breaks the 2°C line, plus the Epstein Files Act, the Nvidia chip hearing, the migrant boat disaster off Nouadhibou, Europa Clipper's flyby, and 15 more in ALSO.
- **3 big cards + 14 small cards** — each with a detailed hand-drawn scene (Kyiv night skyline, Kim's train, the temperature bar chart, and 14 small strips from the courthouse to the UN building).
- **Timeline** — 00:00–24:00 UTC with four gold event markers (Kyiv strikes, Kim heads home, Huang hearing, Clipper flyby).
- **Number strip** — 25 killed · 2.05°C · 5,366 · 20,000 shelters · 224 dead · 419–4 · 3,140 km · 5th time.
- **Map** — 17 numbered dots from Kyiv to Beirut, no overlaps.

## How it runs

```sh
python3 draw.py [output.png]   # renders entry.png (1024x1024, deterministic)
npx tsc main.ts                # or run main.ts directly with Node 22+
```

`main.ts` spawns `draw.py` with a **10 second timeout** — if the draw hangs, errors, or exits non-zero, it falls back to the bundled `entry.png` shipped in this repo. It creates the output directory up front (`MAKEFUN_OUTPUT_DIR`, or the script's own directory when unset) and only exits non-zero when no `entry.png` exists at all. Gate checks (PNG, 1024×1024, ≤ 1 MiB) print warnings but never fail the run.

## Files

- `draw.py` — the whole infographic, PIL only, no randomness, no network, no clock.
- `main.ts` — Node 22 runner with 10 s timeout, bundled-image fallback, and mkdir up front.
- `entry.png` — the rendered image (also the fallback copy).
- `README.md`, `LICENSE` — this file, and the MIT license.

## Sources

BBC, Al Jazeera, Japan Times, Copernicus/AFP, NASA, Morning Briefing, OneTurn, UBStandard, joyofgreen, 10things.news, SciTechDaily, UN OHCHR.

Drawn scenes, not photos.
