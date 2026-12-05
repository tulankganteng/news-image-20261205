#!/usr/bin/env python3
"""THE SATURDAY GLOBE -- fresh renderer for news-image-20261205.

Draws a dense 1024x1024 newspaper front page for Saturday 5 December
2026: masthead, timeline strip, lead story, two half-leads, a markets
strip, eight region boxes with five stories each, a world map with pins,
a By-the-Numbers box and a Funny-But-True box. 51 dated stories in all.

Written from scratch for this entry (no earlier renderer was consulted).
Requires Pillow and the DejaVu fonts; run `python3 render.py` to
regenerate entry.png next to this file.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996 usable width

# --- palette -------------------------------------------------------------
PAPER = (247, 243, 232)
INK = (22, 38, 77)
NAVY = (18, 32, 66)
RED = (176, 42, 42)
WHITE = (255, 255, 255)
GREY = (90, 90, 90)
OCEAN = (205, 226, 238)
LAND = (232, 223, 176)
LAND_EDGE = (138, 127, 85)
PIN = (200, 30, 30)

REGION_COLORS = {
    "EUROPE": (31, 56, 100),
    "MIDDLE EAST": (138, 90, 29),
    "ASIA-PACIFIC": (14, 107, 107),
    "AFRICA": (46, 125, 50),
    "AMERICAS": (106, 45, 143),
    "TECH & MARKETS": (22, 38, 77),
    "SCIENCE & HEALTH": (11, 85, 102),
    "SPORT & CULTURE": (122, 59, 18),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_FONT_CACHE = {}


def font(path, size):
    """Cached truetype font loader."""
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_lines(draw, x, y, lines, fnt, leading, fill):
    """Draw lines top-down; returns the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def clipped_lines(draw, text, fnt, max_width, max_lines):
    """Wrap text, keeping at most max_lines; ellipsize the last line."""
    lines = wrap(draw, text, fnt, max_width)
    if len(lines) <= max_lines:
        return lines, False
    lines = lines[:max_lines]
    last = lines[-1]
    while last and draw.textlength(last + "...", font=fnt) > max_width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    lines[-1] = last + "..."
    return lines, True


def hrule(draw, x, y, width, weight=1, fill=INK):
    draw.rectangle([x, y, x + width - 1, y + weight - 1], fill=fill)


def band(draw, x, y, width, height, fill, text, fnt, text_fill=WHITE):
    """Solid header band with vertically centred left-aligned text."""
    draw.rectangle([x, y, x + width - 1, y + height - 1], fill=fill)
    ty = y + (height - fnt.size) // 2 - 1
    draw.text((x + 8, ty), text, font=fnt, fill=text_fill)


def centred(draw, cx, y, text, fnt, fill):
    """Draw text centred on cx; returns its width."""
    width = draw.textlength(text, font=fnt)
    draw.text((cx - width / 2, y), text, font=fnt, fill=fill)
    return width


# --- story data: all first reported 4-5 Dec 2026 ------------------------
DATE_LINE = "SATURDAY 5 DECEMBER 2026  \u2022  THE WORLD IN ONE PAGE  \u2022  51 STORIES  \u2022  8 REGIONS"

TIMELINE = [
    ("00:17", "Mauritania jails 3 Christians"),
    ("01:33", "Missiles hit Kyiv: 2 killed"),
    ("13:30", "US jobs: -6,000 payrolls"),
    ("15:12", "IRGC: 3 tankers hit mines"),
    ("FRI EVE", "F-16 downed near Hormuz"),
    ("FRI NIGHT", "Fujian fire kills 26"),
]

LEAD_HEADLINE = "KYIV HIT AGAIN ON DAY FOUR AS MISSILES FALL AFTER DARK"
LEAD_DECK = (
    "Russia's ballistic missiles strike Kyiv on Friday evening - 2 killed, 12 hurt, "
    "two of them 16-year-old boys - on the fourth day of attacks on the capital. "
    "Friday was a day of mourning after the Oasis mall strike; Kyiv spent nearly "
    "140 hours under air-raid alerts in November and the grid has been hit 40+ times "
    "in winter's first 3 days. The EU frees \u20ac1.79bn for SAMP/T air defence. "
    "(Reuters - Kyiv Independent)"
)

HALF_LEADS = [
    ("MIDDLE EAST", "THREE TANKERS \u2018HIT MINES\u2019 IN HORMUZ",
     "Iran's Revolutionary Guards say 3 tankers struck naval mines overnight "
     "- no ships named, Reuters could not verify it. A US F-16 went down "
     "near the strait Friday; its pilot was rescued. (Reuters - OilPrice)"),
    ("ASIA-PACIFIC", "PAPUA RIOTS KILL 62 AS TOLL CLIMBS",
     "At least 62 killed and 69 hurt in riots across Indonesia's Papua region, "
     "police say, with 11,000+ displaced; 39 died in Wamena. Violence flared "
     "after a dormitory attack in Kendari. (Reuters - Guardian)"),
]

MARKETS_STRIP = (
    "MARKETS  |  Bitcoin $52,497 -11.3%  |  Gold $3,756 +2.6%  |  Brent $93.13  |  "
    "S&P 7,346 -0.92%  |  Dollar 105.24  |  US jobs -6,000  |  Jobless 4.0%"
)

# Each region: (title, [(headline, body), ...]) -- five stories each.
REGIONS = [
    ("EUROPE", [
        ("EU frees \u20ac1.79bn for Kyiv defence",
         "Money for SAMP/T missiles after Kyiv's three days of strikes. (Kyiv Independent)"),
        ("Blast at Russia's Sarov centre kills 5",
         "Explosion at the main nuclear weapons research site east of Moscow. (Reuters)"),
        ("Klitschko: Kyiv \u2018will not be broken\u2019",
         "Mayor vows the capital will stand as Russia targets its grid in freezing cold. (Reuters)"),
        ("Gukesh draws Game 9 of chess final",
         "World champion holds 5-5 with 5 games left in Geneva, Game 10 on Sunday. (Reports)"),
        ("Liverpool chases 10,000-Santa mark",
         "Santa Dash aims to take the world title from Las Vegas; 8,500 ran last year. (BBC)"),
    ]),
    ("MIDDLE EAST", [
        ("IRGC: 3 tankers hit mines in Hormuz",
         "Claim covers Thu night; no ships named, monitors have not verified it. (Reuters)"),
        ("US F-16 downed near Hormuz",
         "Jet went down Friday. A US drone boat rescued the pilot. (Reports)"),
        ("US hits Iranian mine-laying drone",
         "US military says it struck the drone in the strait on Thursday. (Reports)"),
        ("150 vessel attacks in 2026 - IMO",
         "Red Sea and Gulf mine and missile fighting hits its highest since summer. (Al Jazeera)"),
        ("Qatar emir phones Trump",
         "Sheikh Tamim discusses regional developments with the US president. (QNA)"),
    ]),
    ("ASIA-PACIFIC", [
        ("Fujian tunnel truck fire kills 26",
         "Semi-trailer blaze at a highway tunnel late Friday night, CCTV reports. (Reuters)"),
        ("N. Korea nuclear sub \u2018nearly done\u2019",
         "Seoul says the North's first nuclear-powered submarine is in final construction. (Reuters)"),
        ("China to show stealth jets, robots",
         "Beijing's biggest air show opens with unmanned systems on display. (Reports)"),
        ("Singapore-Malaysia airlines pact",
         "New fare deal plus 900 MW of low-carbon power for Singapore. (Reuters)"),
        ("3 guilty of murdering Abby Choi",
         "Hong Kong jury convicts three over the influencer's 2023 murder. (Reports)"),
    ]),
    ("AFRICA", [
        ("Mauritania jails 3 Christians",
         "Court hands down 12-year hard-labour sentences in a case watched abroad. (ICC)"),
        ("UAE \u2018armed Sudan's RSF\u2019",
         "Report: hundreds of military vehicles shipped to the RSF via Berbera port. (MEE)"),
        ("DRC fighting nears Uvira",
         "M23-linked rebels threaten South Kivu's provisional capital. (Le Monde)"),
        ("122 bodies in Cape Town case",
         "Police probe links deaths to a funeral parlour fraud case. (Reports)"),
        ("41 elephants die in Botswana",
         "Water crisis kills dozens of elephants in a wildlife reserve. (Reports)"),
    ]),
    ("AMERICAS", [
        ("US jobs shock: -6,000 in November",
         "Payrolls fall vs +90k expected; jobless 4.0%, claims at a 37-year low. (BLS)"),
        ("Trump names Waltz press secretary",
         "Ex-UN ambassador takes the podium from 1 Jan 2027, Trump announces. (Reuters)"),
        ("Trump seeks $1.5tn defence budget",
         "Largest ever in dollars, pitched at the Reagan National Defense Forum. (Reuters)"),
        ("ICE agent shoots man in San Antonio",
         "Man hospitalised in the latest shooting amid the deportation drive. (Reuters)"),
        ("Trump renames forest for Wayne",
         "San Bernardino forest and Santiago Peak get the actor's name by order. (Reports)"),
    ]),
    ("TECH & MARKETS", [
        ("Bitcoin sinks to $52,497, -11.3%",
         "Post-quantum encryption warning wipes $2tn off crypto value. (Reuters)"),
        ("Gold jumps to $3,756, +2.6%",
         "Bullion rallies as crypto falls; silver hits a two-week high too. (Reuters)"),
        ("Nvidia chief admits chip smuggling",
         "Huang's House testimony transcript released; senators eye a subpoena. (Reuters)"),
        ("TSMC: Arizona stays at $265bn",
         "No increase to the chip campus plan; 12 fabs and an R&D centre in all. (Reuters)"),
        ("Dollar hits a 20-month high, 105.24",
         "10-year yield 5.07% as a Dec Fed hike is fully priced in. (FXStreet)"),
    ]),
    ("SCIENCE & HEALTH", [
        ("Astronaut to run a marathon in orbit",
         "NASA's Anil Menon will run the St Jude marathon on the ISS treadmill. (Reports)"),
        ("Cheetah gives birth to 4 cubs",
         "New park litter plus India's cheetah population to 66, 47 born there. (Reports)"),
        ("India records six-way quakes first",
         "IIT Roorkee captures rotational ground motion with new seismometers. (Reports)"),
        ("Shipping talks end, no carbon price",
         "IMO committee closes in London without a global levy on shipping. (Reports)"),
        ("DRC Ebola death toll hits 6,025",
         "Outbreak toll climbs as vaccine-trial doses reach the field. (Reports)"),
    ]),
    ("SPORT & CULTURE", [
        ("Pretorius, 20, makes cricket history",
         "Youngest to two centuries in all 3 formats - 124 off 114 vs Bangladesh. (MyKhel)"),
        ("Jamaica stun USA 1-0, reach final",
         "Reggae Boyz top the USA 1-0 in semi; Jamaica face Canada today. (Reuters)"),
        ("Pallister's freestyle treble in Beijing",
         "Australian completes the 400m, 800m and 1,500m short-course sweep. (Reports)"),
        ("Ehioghae, 15, breaks U20 200m",
         "Australian sprinter clocks 22.53 at the All-Schools Championships. (Reports)"),
        ("Rangers score 10, first in 30 yrs",
         "10-3 rout of San Jose; Avalanche next as they chase a 7th straight win. (Reuters)"),
    ]),
]

BY_NUMBERS = [
    ("62", "killed in Indonesia's Papua riots"),
    ("26", "killed in the Fujian tunnel truck fire"),
    ("-6,000", "US November payrolls - vs +90k expected"),
    ("$52,497", "Bitcoin - a 2-year low, down 11.3%"),
    ("$3,756", "gold +2.6% as crypto falls"),
    ("150", "attacks on vessels in the Middle East in 2026"),
    ("1,400", "gingerbread houses for Pingelly's record"),
    ("160+", "vessels US CENTCOM says it turned back"),
]

FUNNY = [
    ("A town bakes 1,400 gingerbread houses",
     "Pingelly, Australia, builds a whole village today to beat the 1,251 record. (Parade)"),
    ("Deer wears Christmas lights as antlers",
     "An Ohio buck strolls around in a string of lights: \u2018like a fashion show\u2019. (Parade - WJW)"),
]

# (name, latitude, longitude) for the map pins.
PINS = [
    ("Kyiv", 50.45, 30.52),
    ("Sarov", 54.93, 43.32),
    ("Hormuz", 26.50, 56.50),
    ("Fujian", 26.08, 117.60),
    ("Wamena", -4.10, 138.95),
    ("Tunis", 36.80, 10.18),
    ("Washington", 38.90, -77.04),
    ("London", 51.50, -0.13),
    ("Beijing", 39.90, 116.40),
    ("Geneva", 46.20, 6.14),
    ("Cape Town", -33.90, 18.42),
    ("Kingston", 17.97, -76.79),
    ("Pingelly", -32.53, 117.08),
]

FOOTER_SOURCES = (
    "Sources: Reuters - AP - BBC - Guardian - Al Jazeera - Kyiv Independent - BLS - "
    "OilPrice - Parade - MyKhel - Le Monde - MEE - ICC. All events first reported 4-5 Dec 2026."
)

# --- world map: rough continent outlines in (lon, lat) -------------------
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-80, 73),
     (-75, 62), (-65, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-85, 20), (-90, 15), (-95, 17), (-105, 20), (-110, 25), (-120, 34),
     (-125, 42), (-130, 55), (-155, 58)],
    # Greenland
    [(-45, 60), (-30, 68), (-20, 70), (-30, 76), (-55, 76), (-58, 70)],
    # South America
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -2), (-40, -8),
     (-35, -15), (-40, -25), (-50, -30), (-60, -35), (-65, -45),
     (-70, -52), (-73, -40), (-75, -25), (-80, -15), (-82, -5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 12), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -28), (12, -18), (8, 4), (-8, 5)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 55), (10, 58), (18, 56),
     (21, 55), (24, 59), (30, 60), (25, 65), (35, 66), (45, 68), (55, 68),
     (65, 69), (75, 72), (90, 75), (110, 76), (130, 72), (150, 70),
     (170, 66), (178, 65), (170, 60), (160, 55), (158, 50), (142, 45),
     (140, 40), (135, 35), (127, 33), (120, 28), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (85, 20), (80, 10), (77, 8), (75, 15),
     (72, 20), (65, 25), (60, 25), (55, 26), (50, 29), (48, 30), (43, 28),
     (40, 30), (35, 36), (30, 36), (25, 35), (22, 37), (18, 40), (12, 44),
     (8, 44), (3, 43), (-2, 37), (-6, 36)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (-1, 51)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
    # Indonesia / New Guinea
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -8), (130, -5), (135, -3), (140, -5), (138, -8), (130, -10),
     (120, -10), (110, -8), (100, -2)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (142, 40), (140, 35), (136, 33), (132, 31)],
    # New Zealand
    [(167, -45), (170, -42), (174, -39), (177, -38), (174, -41), (170, -44)],
]


def project(lon, lat, box):
    """Equirectangular projection of lon/lat into the map box."""
    x0, y0, x1, y1 = box
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (90.0 - lat) / 180.0 * (y1 - y0)
    return x, y


def paint_map(draw, box, warnings):
    """Draw oceans, land masses and the story pins inside box."""
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=OCEAN)
    for poly in CONTINENTS:
        pts = [project(lon, lat, box) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for name, lat, lon in PINS:
        px, py = project(lon, lat, box)
        r = 4
        draw.ellipse([px - r, py - r, px + r, py + r], fill=PIN, outline=WHITE)
    caption = "Pins: Kyiv - Sarov - Hormuz - Fujian - Wamena - Tunis - Washington"
    fnt = font(SANS, 10)
    draw.text((x0 + 2, y1 - 24), caption, font=fnt, fill=INK)
    draw.text((x0 + 2, y1 - 12), "13 places where the day's news happened",
              font=fnt, fill=INK)


def paint_region(draw, x, y, width, height, title, stories, warnings):
    """One region box: coloured header, then five compact stories.

    Density adapts to the box: full bodies first (headline <= 2 lines,
    body <= 2 lines); if the five stories do not fit, bodies shrink to
    one line; only as a last resort do headlines drop to one line too.
    """
    draw.rectangle([x, y, x + width - 1, y + height - 1], outline=INK, width=1)
    band(draw, x + 1, y + 1, width - 2, 18, REGION_COLORS[title],
         title, font(SANS_B, 12))
    inner_w = width - 12
    head_fnt = font(SANS_B, 11)
    body_fnt = font(SERIF, 10)
    avail = height - 26  # header + top offset + bottom margin
    chosen = None
    for max_body in (2, 1, 0):
        plan = []
        total = 0
        for headline, body in stories:
            head_lines, _ = clipped_lines(draw, headline, head_fnt, inner_w, 2)
            if max_body:
                body_lines, _ = clipped_lines(draw, body, body_fnt,
                                              inner_w, max_body)
            else:
                body_lines = []
            plan.append((head_lines, body_lines))
            total += len(head_lines) * 12.5 + len(body_lines) * 11.5 + 3
        if total <= avail:
            chosen = (max_body, plan)
            break
    if chosen is None:
        # Even headlines alone overflow: fall back to one-line headlines.
        plan = []
        for headline, body in stories:
            head_lines, _ = clipped_lines(draw, headline, head_fnt, inner_w, 1)
            plan.append((head_lines, []))
        chosen = (0, plan)
        warnings.append("region %s: squeezed to headline-only" % title)
    max_body, plan = chosen
    if max_body < 2:
        warnings.append("region %s: bodies squeezed to %d line(s)"
                        % (title, max_body))
    cy = y + 22
    for (head_lines, body_lines) in plan:
        cy = draw_lines(draw, x + 6, cy, head_lines, head_fnt, 12.5, INK)
        if body_lines:
            cy = draw_lines(draw, x + 6, cy, body_lines, body_fnt, 11.5,
                            (40, 40, 40))
        cy += 3
    return y + height


def paint_masthead(draw, warnings):
    f_small = font(SANS_B, 12)
    draw.text((MARGIN, 8), "EST. 2026", font=f_small, fill=INK)
    right = "PRICE: FREE"
    draw.text((W - MARGIN - draw.textlength(right, font=f_small), 8),
              right, font=f_small, fill=INK)
    hrule(draw, MARGIN, 26, CW, 2)
    mast = font(SERIF_B, 54)
    centred(draw, W // 2, 30, "THE SATURDAY GLOBE", mast, INK)
    hrule(draw, MARGIN, 90, CW, 2)
    hrule(draw, MARGIN, 93, CW, 1)
    centred(draw, W // 2, 97, DATE_LINE, font(SANS_B, 13), INK)


def paint_timeline(draw):
    top = 116
    draw.rectangle([MARGIN, top, W - MARGIN - 1, top + 31], fill=NAVY)
    fnt = font(SANS, 13)
    rows = [TIMELINE[:3], TIMELINE[3:]]
    for i, row in enumerate(rows):
        text = "   |   ".join("%s  %s" % (when, what) for when, what in row)
        centred(draw, W // 2, top + 3 + i * 15, text, fnt, WHITE)


def paint_lead(draw, warnings):
    top = 152
    band(draw, MARGIN, top, CW, 19, RED, "KYIV HIT AGAIN \u2014 LEAD STORY",
         font(SANS_B, 12))
    head_fnt = font(SERIF_B, 26)
    lines = wrap(draw, LEAD_HEADLINE, head_fnt, CW)
    y = top + 23
    y = draw_lines(draw, MARGIN, y, lines, head_fnt, 29, INK)
    deck_fnt = font(SERIF, 14)
    deck, cut = clipped_lines(draw, LEAD_DECK, deck_fnt, CW, 3)
    y = draw_lines(draw, MARGIN, y + 3, deck, deck_fnt, 17, (40, 40, 40))
    if cut:
        warnings.append("lead deck clipped")
    return y


def paint_half_leads(draw, top, warnings):
    width = (CW - 20) // 2
    head_fnt = font(SERIF_B, 17)
    body_fnt = font(SERIF, 12.5)
    bottom = top
    for i, (region, headline, body) in enumerate(HALF_LEADS):
        x = MARGIN + i * (width + 20)
        band(draw, x, top, width, 19, REGION_COLORS[region], region,
             font(SANS_B, 12))
        y = top + 23
        lines = wrap(draw, headline, head_fnt, width)
        y = draw_lines(draw, x, y, lines, head_fnt, 20, INK)
        body_lines, cut = clipped_lines(draw, body, body_fnt, width, 3)
        y = draw_lines(draw, x, y + 2, body_lines, body_fnt, 15, (40, 40, 40))
        bottom = max(bottom, y)
        if cut:
            warnings.append("half-lead clipped: %s" % region)
    return bottom


def paint_markets(draw, top):
    draw.rectangle([MARGIN, top, W - MARGIN - 1, top + 21], fill=NAVY)
    for size in (13, 12, 11, 10):
        fnt = font(SANS_B, size)
        if draw.textlength(MARKETS_STRIP, font=fnt) <= CW - 16:
            break
    centred(draw, W // 2, top + (22 - size) // 2 - 1, MARKETS_STRIP, fnt, WHITE)


def paint_bottom(draw, top, height, warnings):
    """Map | By the Numbers | Funny But True."""
    gap = 8
    w_map = 330
    w_num = 330
    w_fun = CW - w_map - w_num - 2 * gap
    x_map = MARGIN
    x_num = x_map + w_map + gap
    x_fun = x_num + w_num + gap
    head_fnt = font(SANS_B, 12)

    # Map column.
    draw.rectangle([x_map, top, x_map + w_map - 1, top + height - 1],
                   outline=INK, width=1)
    band(draw, x_map + 1, top + 1, w_map - 2, 19, NAVY,
         "WHERE IT HAPPENED", head_fnt)
    paint_map(draw, (x_map + 4, top + 24, x_map + w_map - 5,
                     top + height - 5), warnings)

    # By the Numbers column.
    draw.rectangle([x_num, top, x_num + w_num - 1, top + height - 1],
                   outline=INK, width=1)
    band(draw, x_num + 1, top + 1, w_num - 2, 19, NAVY,
         "BY THE NUMBERS", head_fnt)
    num_fnt = font(SANS_B, 13)
    txt_fnt = font(SERIF, 11.5)
    y = top + 26
    for value, label in BY_NUMBERS:
        draw.text((x_num + 8, y), value, font=num_fnt, fill=RED)
        vw = draw.textlength(value, font=num_fnt)
        draw.text((x_num + 8 + vw + 8, y + 1), label, font=txt_fnt, fill=INK)
        y += 15

    # Funny But True column.
    draw.rectangle([x_fun, top, x_fun + w_fun - 1, top + height - 1],
                   outline=INK, width=1)
    band(draw, x_fun + 1, top + 1, w_fun - 2, 19, NAVY,
         "FUNNY BUT TRUE", head_fnt)
    y = top + 25
    f_head = font(SANS_B, 11.5)
    f_body = font(SERIF, 11)
    for headline, body in FUNNY:
        lines = wrap(draw, headline, f_head, w_fun - 12)
        y = draw_lines(draw, x_fun + 6, y, lines, f_head, 14, INK)
        body_lines, cut = clipped_lines(draw, body, f_body, w_fun - 12, 3)
        y = draw_lines(draw, x_fun + 6, y + 1, body_lines, f_body, 13,
                       (40, 40, 40))
        y += 8
        if cut:
            warnings.append("funny item clipped: %s" % headline)


def paint_footer(draw):
    fnt = font(SANS, 10)
    centred(draw, W // 2, 996, FOOTER_SOURCES, fnt, GREY)
    centred(draw, W // 2, 1008, "THE SATURDAY GLOBE - 5 DECEMBER 2026",
            font(SANS_B, 10), GREY)


def build():
    """Assemble the whole front page; returns (image, warnings).

    Sections flow top-down from measured heights, so nothing overlaps:
    masthead, timeline, lead, half-leads, markets, region grid, then a
    fixed-height bottom row (map / numbers / funny) and the footer.
    """
    warnings = []
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    paint_masthead(draw, warnings)
    paint_timeline(draw)
    lead_bottom = paint_lead(draw, warnings)

    half_bottom = paint_half_leads(draw, lead_bottom + 5, warnings)
    markets_top = half_bottom + 5
    paint_markets(draw, markets_top)

    grid_top = markets_top + 22
    bottom_top = 990 - 150
    row_h = (bottom_top - grid_top - 8) // 2
    if row_h < 190:
        warnings.append("region rows squeezed to %d px" % row_h)
    col_w = (CW - 3 * 8) // 4
    for row in range(2):
        for col in range(4):
            idx = row * 4 + col
            title, stories = REGIONS[idx]
            paint_region(draw, MARGIN + col * (col_w + 8),
                         grid_top + row * (row_h + 8),
                         col_w, row_h, title, stories, warnings)

    paint_bottom(draw, bottom_top, 150, warnings)
    paint_footer(draw)
    return img, warnings


def main():
    img, warnings = build()
    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    digest = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (OUT, size, digest))
    if size >= 1048576:
        print("WARNING: entry.png exceeds the 1 MiB limit")
    if warnings:
        for item in warnings:
            print("WARNING: " + item)
    else:
        print("no render warnings")


if __name__ == "__main__":
    main()

