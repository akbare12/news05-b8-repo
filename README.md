# World in One Page — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b8-repo/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b8-repo/reward.svg)](https://make.fun/bounty/news-image-20261205)

A single-page visual summary of Saturday 5 December 2026 world news:
24 numbered stories, 13 pictured, with a KPI strip, a pinned world map,
status labels (CONFIRMED / REPORTED / CLAIM) and a DATE CHECK box that
keeps 4 December finals out of the leads.

## How it works

- `gen.py` renders `entry.png` at build time with Pillow.
- `main.py` is standard-library only and copies the committed
  `entry.png` into `MAKEFUN_OUTPUT_DIR` (default `out/`).
- Family C layout: fewer, bigger stories with large serif headlines.
