#!/usr/bin/env python3
"""THE SATURDAY GLOBE - front page for Saturday 5 December 2026.

Draws a dense one-day newspaper front page (1024x1024 PNG) from the
stories researched for the news-image-20261205 bounty. Written fresh
for this bounty; run `python3 render.py` to write entry.png next to it.
Requires Pillow and the DejaVu fonts. The graded entrypoint (main.py)
only copies the pre-rendered entry.png, stdlib only.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (18, 18, 18)
NAVY = (13, 32, 61)
RED = (178, 24, 24)
GOLD = (232, 178, 8)
CREAM = (252, 248, 238)
GREY = (90, 90, 90)
RULE = (150, 140, 120)
MAP_BG = (206, 228, 238)
LAND = (198, 206, 158)
SEA_LINE = (140, 180, 200)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def story_block(draw, x, y, w, head, body):
    """One compact story: 1-line bold headline + up to 2-line body."""
    hb = font(SANS_B, 11)
    pb = font(SANS, 10)
    hl = wrap(draw, head, hb, w)
    if len(hl) > 1:
        print("WARN headline wraps: %r" % head)
    bl = wrap(draw, body, pb, w)[:2]
    if len(wrap(draw, body, pb, w)) > 2:
        print("WARN body overflows: %r" % body)
    y = draw_lines(draw, hl[:1], x, y, hb, INK, 12)
    y = draw_lines(draw, bl, x, y + 1, pb, (60, 60, 60), 11)
    return y


def region_box(draw, x, y, w, h, title, accent, stories):
    draw.rectangle([x, y, x + w, y + h], fill=CREAM, outline=RULE, width=1)
    draw.rectangle([x, y, x + w, y + 21], fill=accent)
    draw.text((x + 6, y + 4), title, font=font(SANS_B, 12), fill=(255, 255, 255))
    cy = y + 27
    for i, (head, body) in enumerate(stories):
        if i:
            draw.line([x + 6, cy - 3, x + w - 6, cy - 3], fill=(210, 200, 180))
        cy = story_block(draw, x + 6, cy, w - 12, head, body)
        cy += 4
    if cy > y + h:
        print("WARN region box %s overflows by %d px" % (title, cy - (y + h)))
    return y + h


# ------------------------------------------------------------------ data

TIMELINE = [
    ("00:17", "Mauritania jails 3 Christians"),
    ("01:33", "Missiles hit Kyiv: 2 killed"),
    ("13:30", "US jobs: -6,000 payrolls"),
    ("15:12", "IRGC: 3 tankers hit mines"),
    ("FRI EVE", "F-16 downed near Hormuz"),
    ("FRI NIGHT", "Fujian fire kills 26"),
]

LEAD_HEAD = "KYIV HIT AGAIN ON DAY FOUR AS MISSILES FALL AFTER DARK"
LEAD_BODY = (
    "Russia's ballistic missiles strike Kyiv on Friday evening - 2 killed, "
    "12 hurt, two of them 16-year-old boys - on the fourth day of attacks on "
    "the capital. Friday was a day of mourning after the Oasis mall strike; "
    "Kyiv spent nearly 140 hours under air-raid alerts in November and the "
    "grid has been hit 40+ times in winter's first 3 days. The EU frees "
    "\u20ac1.79bn for SAMP/T air defence. (Reuters - Kyiv Independent)"
)

HALF_A_HEAD = "THREE TANKERS 'HIT MINES' IN HORMUZ"
HALF_A_BODY = (
    "Iran's Revolutionary Guards say 3 tankers struck naval mines overnight "
    "and 2 more turned back - no ships named, Reuters could not verify it. "
    "A US F-16 went down near the strait Friday and its pilot was rescued "
    "by a drone boat; US forces hit an Iranian sea drone 'laying mines'. "
    "CENTCOM says it turned back 160+ vessels. (Reuters - OilPrice)"
)

HALF_B_HEAD = "PAPUA RIOTS KILL 62 AS TOLL CLIMBS"
HALF_B_BODY = (
    "At least 62 killed and 69 hurt in riots across Indonesia's Papua "
    "region, police say, with 11,000+ displaced; 39 died in the highland "
    "town of Wamena. Violence flared after a Papuan student dormitory was "
    "attacked in Kendari. (Reuters - Guardian)"
)

MARKETS = (
    "MARKETS  |  Bitcoin $52,497 -11.3%  |  Gold $3,756 +2.6%  |  Brent $93.13  |  "
    "S&P 7,346 -0.92%  |  Dollar 105.24  |  10-yr 5.07%  |  US jobs -6,000  |  Jobless 4.0%"
)

REGIONS = [
    ("EUROPE", RED, [
        ("EU frees \u20ac1.79bn for Kyiv defence",
         "Money for SAMP/T missiles after Kyiv's three days of strikes. (Kyiv Independent)"),
        ("Blast at Russia's Sarov centre kills 5",
         "Explosion at the main nuclear weapons research site east of Moscow. (Reuters)"),
        ("Klitschko: Kyiv 'will not be broken'",
         "Mayor vows the capital will stand as Russia targets its grid in freezing cold. (Reuters)"),
        ("Gukesh draws Game 9 of chess final",
         "Sindarov leads 5\u00bd-3\u00bd with 5 games left in Geneva; Game 10 on Sunday. (Reports)"),
        ("Liverpool chases 10,000-Santa mark",
         "Santa Dash aims to take the world title from Las Vegas; 8,500 ran last year. (BBC)"),
    ]),
    ("MIDDLE EAST", (150, 90, 20), [
        ("IRGC: 3 tankers hit mines in Hormuz",
         "Claim covers Thu night; no ships named, monitors have not verified it. (Reuters)"),
        ("US F-16 downed near Hormuz",
         "Jet went down Friday; a US drone boat rescued the pilot. (Reports)"),
        ("US hits Iranian mine-laying drone",
         "US military says it struck the drone in the strait on Thursday. (Reports)"),
        ("150 vessel attacks in 2026 - IMO",
         "UN chief cites the toll as Hormuz fighting hits its highest since summer. (Al Jazeera)"),
        ("Qatar emir phones Trump",
         "Sheikh Tamim discusses regional developments with the US president. (QNA)"),
    ]),
    ("ASIA-PACIFIC", (20, 90, 140), [
        ("Fujian tunnel truck fire kills 26",
         "Semi-trailer blaze in a highway tunnel late Friday night, CCTV reports. (Reuters)"),
        ("N. Korea nuclear sub 'nearly done'",
         "Seoul says the North's first nuclear-powered submarine is in final construction. (Reuters)"),
        ("China to show stealth jets, robots",
         "Beijing's biggest air show opens with unmanned systems on display. (Reuters)"),
        ("Singapore-Malaysia airlines pact",
         "New fare deal plus 900 MW and 1.3 GW of low-carbon power for Singapore. (Reuters)"),
        ("3 guilty of murdering Abby Choi",
         "Hong Kong jury convicts three over the influencer's 2023 murder. (Reports)"),
    ]),
    ("AFRICA", (30, 120, 60), [
        ("Mauritania jails 3 Christians 12 yrs",
         "Court hands down hard-labour sentences in a case watched abroad. (ICC)"),
        ("UAE 'armed Sudan's RSF via Berbera'",
         "Report: hundreds of military vehicles shipped via Somaliland port. (MEE)"),
        ("DRC fighting nears Uvira",
         "M23-linked rebels threaten South Kivu's provisional capital. (Le Monde)"),
        ("122 bodies found in Cape Town case",
         "South Africa investigates a funeral parlour fraud case. (Reports)"),
        ("41 elephants die in Botswana crisis",
         "Water crisis kills dozens of elephants in a wildlife reserve. (Reports)"),
    ]),
    ("AMERICAS", (110, 40, 120), [
        ("US jobs shock: -6,000 in November",
         "Payrolls fall vs +90k expected; jobless 4.0%, claims at a 57-year low. (BLS)"),
        ("Trump names Waltz press secretary",
         "UN ambassador takes the podium from 1 Jan 2027, Trump announces. (Reuters)"),
        ("Trump seeks $1.5tn defence budget",
         "Largest ever in dollars, pitched at the Reagan National Defense Forum. (Reuters)"),
        ("ICE agent shoots man in San Antonio",
         "Man hospitalised in the latest shooting amid the deportation drive. (Reuters)"),
        ("Trump renames forest for Wayne",
         "San Bernardino forest and Santiago Peak get the actor's name by order. (Reuters)"),
    ]),
    ("TECH & MARKETS", (20, 100, 100), [
        ("Bitcoin sinks to $52,497, -11.3%",
         "Post-quantum encryption warning wipes $2tn off crypto's value. (Reuters)"),
        ("Gold jumps to $3,756, +2.6%",
         "Bullion rallies as crypto falls; silver hits a two-week high too. (Reuters)"),
        ("Nvidia chief admits chip smuggling",
         "Huang's House testimony transcript released; senators eye a subpoena. (Reuters)"),
        ("TSMC: Arizona stays at $265bn",
         "No increase to the chip campus plan; 12 fabs and an R&D centre in all. (Reuters)"),
        ("Dollar hits a 20-month high, 105.24",
         "10-year yield 5.07% as a Dec Fed hike is fully priced in. (FXStreet)"),
    ]),
    ("SCIENCE & HEALTH", (0, 110, 130), [
        ("Astronaut to run a marathon in orbit",
         "NASA's Anil Menon will run the St Jude marathon on the ISS treadmill. (Reports)"),
        ("Cheetah gives birth to 4 cubs",
         "Kuno park litter takes India's cheetah population to 66, 47 born there. (Reports)"),
        ("India records six-way quakes first",
         "IIT Roorkee captures rotational ground motion with new seismometers. (Reports)"),
        ("Shipping talks end, no carbon price",
         "IMO committee closes in London without a global levy on shipping. (Reports)"),
        ("DRC Ebola death toll hits 6,025",
         "Outbreak toll climbs as vaccine-trial doses reach the field. (Reports)"),
    ]),
    ("SPORT & CULTURE", (160, 60, 20), [
        ("Pretorius, 20, makes cricket history",
         "Youngest to centuries in all 3 formats - 124 off 114 vs Bangladesh. (MyKhel)"),
        ("Jamaica stun USA 1-0, reach final",
         "USWNT lose the CONCACAF W semi; Jamaica face Canada today. (Reuters)"),
        ("Pallister's freestyle treble in Beijing",
         "Australian completes the 400m, 800m and 1,500m short-course sweep. (Reports)"),
        ("Ehioghae, 15, breaks U20 200m",
         "Australian sprinter clocks 22.53 at the All-Schools Championships. (Reports)"),
        ("Rangers score 10, first in 30 yrs",
         "10-3 rout of San Jose; Avalanche next as they chase a 7th straight win. (Reuters)"),
    ]),
]

NUMBERS = [
    ("62", "killed in Indonesia's Papua riots"),
    ("26", "killed in the Fujian tunnel truck fire"),
    ("-6,000", "US November payrolls - vs +90k expected"),
    ("$52,497", "Bitcoin - a 2-year low, down 11.3%"),
    ("$3,756", "gold - up 2.6% as crypto falls"),
    ("150", "attacks on vessels in the Middle East in 2026"),
    ("1,400", "gingerbread houses for Pingelly's record"),
    ("160+", "vessels US CENTCOM says it turned back"),
]

FUNNY = [
    ("A town bakes 1,400 gingerbread houses",
     "Pingelly, Australia, builds a whole village today to beat the 1,251 record. (Parade)"),
    ("Deer wears Christmas lights as antlers",
     "An Ohio buck strolls around in a string of lights: 'like a fashion show'. (Parade - WJW)"),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-75, 62),
     (-60, 55), (-55, 47), (-70, 44), (-75, 35), (-80, 26), (-85, 15), (-90, 14),
     (-97, 16), (-105, 20), (-110, 23), (-117, 33), (-125, 40), (-125, 49),
     (-135, 58), (-155, 58), (-165, 60)],
    [(-80, 9), (-72, 12), (-60, 9), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50), (-73, -54),
     (-70, -45), (-72, -30), (-77, -15), (-80, -5), (-81, 2)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 60), (30, 60), (30, 70), (40, 68), (44, 68),
     (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (19, 42), (12, 44),
     (8, 44), (3, 43), (-2, 37)],
    [(-17, 15), (-10, 5), (-8, 4), (0, 6), (6, 4), (9, -1), (12, -6), (13, -12),
     (12, -18), (16, -28), (20, -35), (28, -33), (33, -26), (35, -20), (40, -15),
     (42, -10), (46, -1), (51, 2), (51, 11), (44, 11), (40, 15), (38, 18),
     (35, 22), (32, 31), (30, 32), (22, 33), (19, 32), (11, 34), (10, 37),
     (0, 36), (-6, 35), (-10, 31)],
    [(30, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 76), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
     (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59), (142, 54),
     (140, 46), (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (110, 20),
     (108, 12), (105, 9), (100, 7), (97, 10), (92, 16), (88, 22), (80, 15),
     (77, 8), (73, 16), (66, 25), (60, 25), (57, 26), (52, 28), (50, 30),
     (48, 30), (44, 29), (42, 20), (39, 21), (35, 28), (36, 36), (30, 36),
     (27, 41), (28, 45), (30, 50), (35, 55), (40, 60)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (140, -17), (136, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
]

PINS = [
    ("Kyiv", 30.5, 50.4), ("Sarov", 43.3, 54.9), ("London", -0.1, 51.5),
    ("Liverpool", -3.0, 53.4), ("Rome", 12.5, 41.9), ("Hormuz", 56.5, 26.5),
    ("Tunis", 10.2, 36.8), ("Fujian", 119.3, 26.1), ("Wamena", 138.9, -4.1),
    ("Delhi", 77.2, 28.6), ("Washington", -77.0, 38.9),
    ("Pingelly", 117.1, -32.5), ("Nouakchott", -16.0, 18.1),
]


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=MAP_BG, outline=RULE, width=1)
    draw.text((x + 6, y + 4), "WHERE IT HAPPENED", font=font(SANS_B, 11),
              fill=NAVY)
    mx, my, mw, mh = x + 4, y + 20, w - 8, h - 40
    lon0, lon1, lat0, lat1 = -170.0, 190.0, 78.0, -58.0

    def proj(lon, lat):
        px = mx + (lon - lon0) / (lon1 - lon0) * mw
        py = my + (lat0 - lat) / (lat0 - lat1) * mh
        return (px, py)

    for poly in CONTINENTS:
        draw.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                     outline=SEA_LINE)
    for name, lon, lat in PINS:
        px, py = proj(lon, lat)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED,
                     outline=(255, 255, 255))
    cap = "Pins: Kyiv - Sarov - Hormuz - Fujian - Wamena - Tunis - Washington"
    cf = font(SANS, 8)
    draw.text((x + 6, y + h - 24), cap, font=cf, fill=GREY)
    draw.text((x + 6, y + h - 13), "13 places where the day's news happened",
              font=cf, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 14
    CW = W - 2 * M

    # ---- masthead
    d.text((M, 8), "EST. 2026", font=font(SANS, 10), fill=GREY)
    title = "THE SATURDAY GLOBE"
    tf = font(SERIF_B, 54)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 6), title, font=tf, fill=NAVY)
    d.text((W - M - 78, 12), "PRICE: FREE", font=font(SANS_B, 10), fill=GREY)
    d.line([M, 74, W - M, 74], fill=INK, width=2)
    d.line([M, 78, W - M, 78], fill=INK, width=1)
    dateline = ("SATURDAY 5 DECEMBER 2026   -   THE WORLD IN ONE PAGE   -   "
                "51 STORIES   -   8 REGIONS")
    df = font(SANS_B, 12)
    d.text(((W - d.textlength(dateline, font=df)) / 2, 84), dateline,
           font=df, fill=INK)

    # ---- timeline strip (two lines of three, so nothing clips)
    ty = 100
    d.rectangle([M, ty, W - M, ty + 38], fill=NAVY)
    tf2 = font(SANS_B, 10)
    for row, items in enumerate([TIMELINE[:3], TIMELINE[3:]]):
        tline = "   |   ".join("%s  %s" % (t, s) for t, s in items)
        d.text(((W - d.textlength(tline, font=tf2)) / 2, ty + 5 + row * 17),
               tline, font=tf2, fill=(255, 255, 255))

    # ---- lead
    ly = 144
    d.rectangle([M, ly, W - M, ly + 108], fill=(255, 255, 255), outline=RULE, width=1)
    d.rectangle([M, ly, W - M, ly + 24], fill=RED)
    d.text((M + 8, ly + 5), "KYIV HIT AGAIN  -  LEAD STORY", font=font(SANS_B, 12),
           fill=(255, 255, 255))
    hf = font(SERIF_B, 25)
    y = draw_lines(d, wrap(d, LEAD_HEAD, hf, CW - 16), M + 8, ly + 30, hf,
                   INK, 29)
    y = draw_lines(d, wrap(d, LEAD_BODY, font(SANS, 12), CW - 16), M + 8, y + 4,
                   font(SANS, 12), (50, 50, 50), 15)

    # ---- two half leads
    hy = 260
    hw = (CW - 8) // 2
    for i, (head, body, accent) in enumerate([
            (HALF_A_HEAD, HALF_A_BODY, (150, 90, 20)),
            (HALF_B_HEAD, HALF_B_BODY, (20, 90, 140))]):
        x = M + i * (hw + 8)
        d.rectangle([x, hy, x + hw, hy + 88], fill=CREAM, outline=RULE, width=1)
        d.rectangle([x, hy, x + hw, hy + 20], fill=accent)
        d.text((x + 6, hy + 4), "MIDDLE EAST" if i == 0 else "ASIA-PACIFIC",
               font=font(SANS_B, 11), fill=(255, 255, 255))
        y2 = draw_lines(d, wrap(d, head, font(SERIF_B, 15), hw - 12), x + 6,
                        hy + 25, font(SERIF_B, 15), INK, 18)
        draw_lines(d, wrap(d, body, font(SANS, 10), hw - 12), x + 6, y2 + 2,
                   font(SANS, 10), (60, 60, 60), 12)

    # ---- markets strip (auto-fit so it never clips)
    my = 356
    d.rectangle([M, my, W - M, my + 26], fill=NAVY)
    msize = 11
    mf = font(SANS_B, msize)
    while d.textlength(MARKETS, font=mf) > CW - 8 and msize > 8:
        msize -= 1
        mf = font(SANS_B, msize)
    d.text(((W - d.textlength(MARKETS, font=mf)) / 2, my + 7), MARKETS,
           font=mf, fill=(255, 255, 255))

    # ---- region grid: 4 cols x 2 rows
    gy = 390
    bw = (CW - 3 * 8) // 4
    bh = 222
    for idx, (title, accent, stories) in enumerate(REGIONS):
        row, col = divmod(idx, 4)
        x = M + col * (bw + 8)
        y = gy + row * (bh + 8)
        region_box(d, x, y, bw, bh, title, accent, stories)

    # ---- bottom row: map / numbers / funny
    by = 850
    bh2 = 130
    bw2 = (CW - 2 * 9) // 3
    draw_map(d, M, by, bw2, bh2)

    nx = M + bw2 + 9
    d.rectangle([nx, by, nx + bw2, by + bh2], fill=(255, 255, 255),
                outline=RULE, width=1)
    d.text((nx + 6, by + 5), "BY THE NUMBERS", font=font(SANS_B, 12), fill=NAVY)
    ny = by + 25
    for num, label in NUMBERS:
        d.text((nx + 6, ny), num, font=font(SANS_B, 11), fill=RED)
        d.text((nx + 86, ny + 1), label, font=font(SANS, 10), fill=(60, 60, 60))
        ny += 13

    fx = M + 2 * (bw2 + 9)
    d.rectangle([fx, by, fx + bw2, by + bh2], fill=(255, 244, 200),
                outline=RULE, width=1)
    d.text((fx + 6, by + 5), "FUNNY BUT TRUE", font=font(SANS_B, 12), fill=NAVY)
    fy = by + 25
    for head, body in FUNNY:
        fy = draw_lines(d, wrap(d, head, font(SANS_B, 11), bw2 - 12), fx + 6,
                        fy, font(SANS_B, 11), INK, 13)
        fy = draw_lines(d, wrap(d, body, font(SANS, 10), bw2 - 12), fx + 6,
                        fy + 1, font(SANS, 10), (60, 60, 60), 12)
        fy += 6

    # ---- footer
    foot = ("Sources: Reuters - AP - BBC - Guardian - Al Jazeera - Kyiv Independent - BLS - "
            "OilPrice - Parade - MyKhel - Le Monde - MEE - ICC. All events first reported 4-5 Dec 2026.")
    ff = font(SANS, 9)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 988), foot, font=ff, fill=GREY)
    d.text(((W - d.textlength("THE SATURDAY GLOBE - 5 DECEMBER 2026", font=ff)) / 2, 1002),
           "THE SATURDAY GLOBE - 5 DECEMBER 2026", font=ff, fill=GREY)

    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    print("wrote %s (%d bytes, %s)" % (OUT, size, img.size))
    if size > 1048576:
        print("WARNING: over the 1 MiB limit")


if __name__ == "__main__":
    main()
