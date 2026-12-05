# Build note — THE SATURDAY GLOBE (news-image-20261205)

Built Sat 5 Dec 2026 ~12:05–12:20 WIB. Repo to create: **tulankganteng/news-image-20261205**.
Deadline: Mon 7 Dec 2026 07:00 WIB (2026-12-07 00:00 UTC). $100, top 50 paid.

## Contents
- **51 dated stories** across **8 regions** (5 each = 40) + lead + 2 half-leads + 6-item
  timeline strip + 2 Funny But True. 13 pins on the world map. 8 By-the-Numbers items.
- Lead: Kyiv hit again on day four (Fri-evening ballistic missiles, 2 killed, 12 hurt).
- Half leads: Hormuz mine claim (IRGC, unverified) + F-16 downed; Papua riots kill 62.
- Funny But True (real, 5 Dec): Pingelly's 1,400 gingerbread houses; Ohio deer in Christmas lights.
- All stories first reported 4–5 Dec 2026 (Reuters, AP, BBC, Guardian, Al Jazeera,
  Kyiv Independent, BLS, OilPrice, Parade, MyKhel, Le Monde, MEE, ICC).
- Live top-1 at build time: @voryxis, "Saturday 5 December 2026 — The World in One Day
  (27 Dated Stories)", ~99.1% win rate. This entry is denser: 51 stories vs 27.

## Files
- `entry.png` — 1024×1024 PNG, **264,891 bytes** (under the 1 MiB limit)
  - SHA-256: `f89f95d952471232941d5dda59c8597c96a4c926d7439f4cfdfb88be90faba95`
- `render.py` — FRESH REWRITE 5 Dec ~12:30 WIB (never read the 1204/1205 renderers): Pillow + DejaVu renderer written from scratch in 4 chunks; re-rendered clean on the final pass (no warnings). Re-running it reproduces the new image.
- `main.py` — stdlib-only entrypoint (hashlib/os/shutil/sys); copies entry.png to
  `/output/entry.png` or `$MAKEFUN_OUTPUT_DIR/entry.png`, byte-for-byte verified.
  Written in 2 steps (v1, then a real revision honouring MAKEFUN_OUTPUT_DIR),
  tested after each: two runs produce identical bytes (sha256 above).
- `README.md` — 3 make.fun badge lines + bounty link.
- `LICENSE` — MIT.
- `kit-check.txt` — full kit check output (fresh kit downloaded 5 Dec, bundle
  9dbdad3ee0893d2f7f38d72e7ffa9cb7950262d20ecadc8e00098494d1f854cc).

## Kit check (fresh 20261205 kit, --worktree)
- **4 passed:** competition_open, snapshot (6 files, 260,494 bytes), license_osi (MIT),
  entrypoint (main.py, python3.13).
- **1 failed (expected pre-submission):** transcripts_present — no transcripts uploaded yet.
- 14 skipped, 5 checked at submission (repo_public, repo_owner, repo_created_after_open,
  commit_in_repo, duplicate_snapshot — all wait on Ismat creating the repo).

## Still needed from Ismat
1. Create public repo **tulankganteng/news-image-20261205** (after the 5 Dec 00:00 UTC opening — already past).
2. Push these files and submit in a live turn (transcripts + GitHub approval card needed then).
3. No claim code exists yet — none included anywhere.
