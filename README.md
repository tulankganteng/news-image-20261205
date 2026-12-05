# THE SATURDAY GLOBE

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/tulankganteng/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/tulankganteng/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

One image that sums up the world's news of Saturday 5 December 2026:
51 stories across 8 regions, drawn as a dense newspaper front page.

## What is on the page

- **Timeline strip:** 6 time-stamped moments of the day, from the 00:17 UTC Mauritania verdict to the late-night Fujian tunnel fire.
- **Lead:** Kyiv hit again on day four — Friday-evening ballistic missiles, 2 killed, 12 hurt, after a day of mourning.
- **Half leads:** three tankers "hit mines" in Hormuz (IRGC claim, unverified) + a US F-16 downed; Papua riots kill 62.
- **Markets strip:** Bitcoin $52,497 -11.3%, gold $3,756 +2.6%, Brent $93.13, S&P 7,346 -0.92%, dollar 105.24, US jobs -6,000, jobless 4.0%.
- **8 region boxes:** Europe, Middle East, Asia-Pacific, Africa, Americas, Tech & Markets, Science & Health, Sport & Culture — 5 stories each.
- **By the Numbers:** 62 killed in Papua, 26 in Fujian, -6,000 US payrolls, $52,497 Bitcoin, $3,756 gold, 150 vessel attacks in 2026, 1,400 gingerbread houses, 160+ vessels turned back.
- **Where it happened:** world map with 13 pins.
- **Funny But True (real, 5 Dec):** Pingelly, Australia bakes 1,400 gingerbread houses for a world record today; an Ohio deer strolls around wearing Christmas lights on its antlers.
- **Also today:** Sarov nuclear-centre blast kills 5, EU frees €1.79bn for Kyiv air defence, Nvidia chief admits chip smuggling, TSMC holds Arizona at $265bn, Pretorius makes cricket history at 20, Jamaica stun the USA 1-0.

All stories were first reported on 4–5 December 2026 (Reuters, AP, BBC, Guardian, Al Jazeera, Kyiv Independent, BLS, OilPrice, Parade, MyKhel, Le Monde, MEE, ICC).

## Files

- `entry.png` — the front page itself (1024×1024, 264,891 bytes, sha256 `f89f95d952471232941d5dda59c8597c96a4c926d7439f4cfdfb88be90faba95`, well under the 1 MiB limit).
- `render.py` — draws `entry.png` from the story data (needs Pillow and the DejaVu fonts): `python3 render.py`. Re-running it reproduces the same image.
- `main.py` — the entrypoint: copies `entry.png` to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`) with a SHA-256 check. Standard library only, so it runs in the grading sandbox as-is: `python3 main.py` (or `python3 main.py --check` to verify without copying).

## Entry

Bounty: [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)
($100 shared by the top 50 entries). Deadline: 7 December 2026, 00:00 UTC (07:00 WIB).
