# 3 December 2026 — The World in One Page

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/6czjrpycfp-prog/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/6czjrpycfp-prog/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image summing up the world's news of Thursday 3 December 2026, for the
make.fun bounty [news-image-20261203](https://make.fun/bounty/news-image-20261203).

## The image

A newspaper front page drawn in code (`render.py`, Python + Pillow, DejaVu
fonts — no network, no AI image model, so every word is exactly as written),
with a hand-drawn schematic map of the Strait of Hormuz as its visual anchor
and a bar chart of the Knesset seats after Israel's 27 October vote:

- **Lead:** an oil tanker exploded and caught fire after hitting a sea mine
  while leaving the Strait of Hormuz, Iran's Revolutionary Guard navy said.
- **Also:** Nepal declares 3,915 people missing since August's floods legally
  dead; six Bennett MPs break away to back Eisenkot's coalition talks; a
  Russian strike hits a Kyiv shopping centre, killing at least four; the US
  Senate grills Nvidia chief Jensen Huang over China; Houthi missile debris
  hits a Riyadh office tower, injuring four; the Nobel Peace Prize committee
  chief is removed; India votes to expand its parliament.

Every fact was checked against news reported on 3 December 2026 (Reuters,
Just Security, Jerusalem Post, Al Jazeera, SCMP, Business Standard).

## The program

`main.ts` (Node 22, standard library only) copies the image the repository
holds to `/output/entry.png`. The image is a whole PNG, 1024×1024, 159,909
bytes — inside the gate's limits (≤1 MiB, ≤1024×1024). Running it twice
writes the same bytes.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Re-render the image from source: `python3 render.py` (writes `entry.png`).
