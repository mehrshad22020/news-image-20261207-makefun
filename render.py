#!/usr/bin/env python3
"""Render the Monday 7 December 2026 front page as a single 1024x1024 PNG.

The page is a newspaper front page: masthead, a red date-check box, a navy
lead-story panel, a schematic world map with story dots, a 5x4 grid of
twenty story cards, and an "Also today" strip along the bottom.

Everything is deterministic: the same script and the same Liberation fonts
always produce the same bytes. Before any pixel is drawn, every headline
and body line is measured against its box; if anything would overflow its
line budget the script stops with an error instead of drawing a broken page.

Run:  python3 render.py            (writes entry.png next to this file)
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 24
CONTENT_W = PAGE_W - 2 * MARGIN
MAX_BYTES = 1_048_576

FONT_DIR = "/usr/share/fonts/truetype/liberation"
SERIF = os.path.join(FONT_DIR, "LiberationSerif-Regular.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "LiberationSerif-Bold.ttf")
SERIF_ITALIC = os.path.join(FONT_DIR, "LiberationSerif-Italic.ttf")
SANS = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")
SANS_ITALIC = os.path.join(FONT_DIR, "LiberationSans-Italic.ttf")

INK = (17, 17, 17)
PAPER = (255, 255, 255)
NAVY = (16, 36, 62)
GOLD = (212, 160, 23)
GOLD_LIGHT = (232, 196, 82)
RED = (178, 34, 34)
CRIMSON = (192, 57, 43)
MAP_BG = (234, 240, 245)
LAND = (198, 210, 192)
LAND_EDGE = (107, 124, 107)
CARD_EDGE = (200, 200, 200)
MUTED = (90, 90, 90)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_words(text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if fnt.getlength(trial) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def fit_or_die(text, fnt, max_width, max_lines, label):
    """Wrap text and abort if it needs more lines than the box allows."""
    lines = wrap_words(text, fnt, max_width)
    if len(lines) > max_lines:
        sys.stderr.write(
            "FIT ERROR: %s needs %d lines (max %d): %r\n"
            % (label, len(lines), max_lines, text)
        )
        sys.exit(2)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------------------
# Small flat glyphs, one per grid story. Each is drawn inside a square of
# side 2*half centred on (cx, cy) with its own accent colour.
# ---------------------------------------------------------------------------

def glyph_tower(d, cx, cy, h, c):
    d.rectangle([cx - 7, cy - h + 4, cx + 7, cy + h], fill=c)
    d.polygon([(cx - 9, cy - h + 4), (cx, cy - h - 6), (cx + 9, cy - h + 4)], fill=c)
    d.rectangle([cx - 11, cy + h - 3, cx + 11, cy + h], fill=c)
    for wy in (cy - 6, cy + 2, cy + 10):
        d.rectangle([cx - 3, wy, cx + 3, wy + 3], fill=(255, 255, 255))


def glyph_burst(d, cx, cy, h, c):
    import math
    points = []
    for i in range(16):
        ang = math.pi * i / 8.0
        r = h if i % 2 == 0 else h * 0.45
        points.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(points, fill=c)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255))


def glyph_flame(d, cx, cy, h, c):
    d.polygon([
        (cx, cy - h - 2), (cx + 7, cy - h + 8), (cx + 11, cy - 2),
        (cx + 6, cy + h), (cx - 6, cy + h), (cx - 11, cy - 2),
        (cx - 7, cy - h + 8),
    ], fill=c)
    d.polygon([
        (cx, cy - 2), (cx + 4, cy + 4), (cx + 3, cy + h - 2),
        (cx - 3, cy + h - 2), (cx - 4, cy + 4),
    ], fill=(255, 214, 90))


def glyph_missile(d, cx, cy, h, c):
    d.polygon([(cx + 2, cy - h), (cx + 12, cy - h + 8), (cx + 12, cy + h - 6),
               (cx + 2, cy + h)], fill=c)
    d.polygon([(cx + 2, cy - h), (cx - 8, cy - h + 6), (cx + 2, cy - h + 10)], fill=(120, 120, 120))
    d.polygon([(cx + 12, cy + h - 6), (cx + 18, cy + h + 2), (cx + 8, cy + h)], fill=(120, 120, 120))
    d.polygon([(cx + 12, cy - h + 8), (cx + 18, cy - h + 12), (cx + 12, cy - h + 14)], fill=(120, 120, 120))
    d.polygon([(cx + 16, cy + h + 2), (cx + 20, cy + h + 6), (cx + 14, cy + h + 6)], fill=(255, 170, 60))


def glyph_bolt(d, cx, cy, h, c):
    d.polygon([
        (cx + 3, cy - h - 2), (cx - 8, cy + 2), (cx - 1, cy + 2),
        (cx - 4, cy + h + 2), (cx + 8, cy - 2), (cx + 1, cy - 2),
    ], fill=c)


def glyph_dome(d, cx, cy, h, c):
    d.pieslice([cx - h, cy - h, cx + h, cy + h - 4], start=180, end=360, fill=c)
    d.rectangle([cx - h - 2, cy - 2, cx + h + 2, cy + 2], fill=c)
    d.rectangle([cx - h + 2, cy + 2, cx + h - 2, cy + h], fill=c)
    for col_x in (cx - 9, cx - 3, cx + 3, cx + 9):
        d.line([col_x, cy + 4, col_x, cy + h - 2], fill=(255, 255, 255), width=2)
    d.rectangle([cx - 2, cy - h - 6, cx + 2, cy - h - 2], fill=c)


def glyph_chip(d, cx, cy, h, c):
    d.rectangle([cx - h + 3, cy - h + 3, cx + h - 3, cy + h - 3], fill=c)
    d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], outline=(255, 255, 255), width=2)
    for k in (-8, 0, 8):
        d.line([cx + k, cy - h - 1, cx + k, cy - h + 3], fill=c, width=2)
        d.line([cx + k, cy + h - 3, cx + k, cy + h + 1], fill=c, width=2)
        d.line([cx - h - 1, cy + k, cx - h + 3, cy + k], fill=c, width=2)
        d.line([cx + h - 3, cy + k, cx + h + 1, cy + k], fill=c, width=2)


def glyph_clock(d, cx, cy, h, c):
    d.ellipse([cx - h, cy - h, cx + h, cy + h], outline=c, width=3, fill=(255, 255, 255))
    d.line([cx, cy, cx, cy - h + 5], fill=c, width=2)
    d.line([cx, cy, cx + h - 6, cy + 3], fill=c, width=2)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=c)


def glyph_jet(d, cx, cy, h, c):
    d.polygon([(cx - h, cy + 2), (cx + h - 4, cy - 6), (cx + h, cy - 2),
               (cx + h - 6, cy + 4), (cx - h + 8, cy + 6)], fill=c)
    d.polygon([(cx - 2, cy - 2), (cx + 2, cy - h + 2), (cx + 6, cy - 2)], fill=c)
    d.polygon([(cx - 6, cy + 4), (cx - 2, cy + h - 2), (cx + 2, cy + 4)], fill=c)


def glyph_podium(d, cx, cy, h, c):
    d.polygon([(cx - h + 2, cy + h), (cx - h + 6, cy - 2),
               (cx + h - 6, cy - 2), (cx + h - 2, cy + h)], fill=c)
    d.rectangle([cx - h - 1, cy - 6, cx + h + 1, cy - 2], fill=(90, 60, 30))
    d.line([cx + 4, cy - 6, cx + 10, cy - h], fill=(60, 60, 60), width=2)
    d.ellipse([cx + 8, cy - h - 3, cx + 13, cy - h + 2], fill=(60, 60, 60))


def glyph_ballot(d, cx, cy, h, c):
    d.rectangle([cx - h, cy - 4, cx + h, cy + h], fill=c)
    d.rectangle([cx - h, cy - h + 2, cx + h, cy - 4], fill=(90, 60, 10))
    d.line([cx - 5, cy - h + 4, cx + 5, cy - h + 4], fill=(30, 30, 30), width=2)
    d.line([cx - 5, cy + 3, cx - 1, cy + 8], fill=(255, 255, 255), width=2)
    d.line([cx - 1, cy + 8, cx + 8, cy - 3], fill=(255, 255, 255), width=2)


def glyph_satellite(d, cx, cy, h, c):
    d.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], fill=c)
    d.rectangle([cx - h - 2, cy - 4, cx - 7, cy + 4], fill=(70, 110, 160))
    d.rectangle([cx + 7, cy - 4, cx + h + 2, cy + 4], fill=(70, 110, 160))
    d.line([cx, cy - 5, cx + 6, cy - h], fill=c, width=2)
    d.ellipse([cx + 4, cy - h - 3, cx + 8, cy - h + 1], fill=(200, 60, 60))


def glyph_rock(d, cx, cy, h, c):
    d.polygon([(cx - h, cy + 4), (cx - h + 5, cy - h + 4), (cx + 2, cy - h),
               (cx + h, cy - h + 6), (cx + h - 2, cy + h - 2),
               (cx - h + 6, cy + h)], fill=c)
    d.ellipse([cx - 4, cy - 6, cx + 2, cy + 0], fill=(120, 110, 100))
    d.ellipse([cx + 2, cy + 2, cx + 8, cy + 8], fill=(120, 110, 100))


def glyph_warning(d, cx, cy, h, c):
    d.polygon([(cx, cy - h), (cx + h, cy + h - 2), (cx - h, cy + h - 2)], fill=c)
    d.polygon([(cx, cy - h + 5), (cx + h - 5, cy + h - 6), (cx - h + 5, cy + h - 6)],
              outline=(17, 17, 17))
    d.line([cx, cy - 4, cx, cy + 6], fill=(17, 17, 17), width=3)
    d.ellipse([cx - 2, cy + 9, cx + 2, cy + 13], fill=(17, 17, 17))


def glyph_gavel(d, cx, cy, h, c):
    d.rectangle([cx - h, cy - h + 4, cx - 2, cy - 2], fill=c)
    d.line([cx - 4, cy - 2, cx + h - 2, cy + h - 4], fill=(90, 60, 30), width=4)
    d.rectangle([cx - h - 2, cy + 4, cx + 4, cy + 10], fill=(90, 60, 30))


def glyph_ship(d, cx, cy, h, c):
    d.polygon([(cx - h, cy + 2), (cx + h, cy + 2), (cx + h - 5, cy + h),
               (cx - h + 5, cy + h)], fill=c)
    d.rectangle([cx - 6, cy - h + 2, cx + 6, cy + 2], fill=(150, 60, 60))
    d.line([cx, cy - h + 2, cx, cy - h - 4], fill=(60, 60, 60), width=2)
    d.polygon([(cx, cy - h - 4), (cx + 8, cy - h + 2), (cx, cy - h + 2)], fill=(200, 60, 60))


def glyph_shield(d, cx, cy, h, c):
    d.polygon([(cx - h + 2, cy - h), (cx + h - 2, cy - h), (cx + h - 2, cy + 1),
               (cx, cy + h + 1), (cx - h + 2, cy + 1)], fill=c)
    d.line([cx - 6, cy, cx - 1, cy + 5], fill=(255, 255, 255), width=2)
    d.line([cx - 1, cy + 5, cx + 7, cy - 6], fill=(255, 255, 255), width=2)


def glyph_star(d, cx, cy, h, c):
    import math
    points = []
    for i in range(10):
        ang = -math.pi / 2 + math.pi * i / 5.0
        r = h if i % 2 == 0 else h * 0.45
        points.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(points, fill=c)


def glyph_wheat(d, cx, cy, h, c):
    d.line([cx, cy - h, cx, cy + h], fill=(140, 110, 40), width=2)
    for k, yy in enumerate((cy - h + 3, cy - h + 10, cy - h + 17)):
        d.ellipse([cx - 8, yy, cx - 2, yy + 6], fill=c)
        d.ellipse([cx + 2, yy, cx + 8, yy + 6], fill=c)
    d.ellipse([cx - 3, cy - h - 1, cx + 3, cy + h - 12], fill=c)


def glyph_bomb(d, cx, cy, h, c):
    d.ellipse([cx - h + 2, cy - 2, cx + h - 2, cy + h], fill=c)
    d.line([cx + 3, cy - 2, cx + 9, cy - h + 2], fill=(60, 60, 60), width=2)
    d.polygon([(cx + 12, cy - h - 2), (cx + 14, cy - h + 3), (cx + 17, cy - h - 1),
               (cx + 15, cy - h + 4), (cx + 18, cy - h + 2), (cx + 14, cy - h + 6),
               (cx + 10, cy - h + 4)], fill=(255, 170, 60))


GLYPHS = {
    "tower": glyph_tower, "burst": glyph_burst, "flame": glyph_flame,
    "missile": glyph_missile, "bolt": glyph_bolt, "dome": glyph_dome,
    "chip": glyph_chip, "clock": glyph_clock, "jet": glyph_jet,
    "podium": glyph_podium, "ballot": glyph_ballot, "satellite": glyph_satellite,
    "rock": glyph_rock, "warning": glyph_warning, "gavel": glyph_gavel,
    "ship": glyph_ship, "shield": glyph_shield, "star": glyph_star,
    "wheat": glyph_wheat, "bomb": glyph_bomb,
}

# ---------------------------------------------------------------------------
# The twenty grid stories, in grid order.
# ---------------------------------------------------------------------------

STORIES = [
    ("SAUDI ARABIA", "HOUTHI DRONE HITS RIYADH TOWER",
     "Faisaliah Tower struck; limited damage, no injuries — AP", "tower", (46, 125, 80)),
    ("GAZA", "ISRAEL KILLS HAMAS MILITARY CHIEF",
     "Nafiz Sobaih dies in a Gaza City strike with three commanders — IDF, AP", "burst", (178, 34, 34)),
    ("NIGERIA", "AT LEAST 80 KILLED IN PLATEAU RAIDS",
     "Gunmen torch 1,000+ homes; Tinubu sends in troops — Reuters, AP", "flame", (214, 110, 30)),
    ("UKRAINE", "5 KILLED IN ZAPORIZHZHIA STRIKES",
     "40 wounded, six of them children; Zelenskyy visits London — Moscow Times", "missile", (40, 90, 160)),
    ("USA", "TESLA-SPACEX MERGER TALKS COLLAPSE",
     "Valuation deadlock ends the deal; Tesla shares sink 10% — Reuters", "bolt", (20, 50, 110)),
    ("USA", "SCHUMER TO QUIT SENATE IN 2028",
     "Senate leader ends a half-century in public service — NYT, AP", "dome", (90, 90, 140)),
    ("TECH", "NVIDIA: 'MATERIAL WEAKNESSES' FOUND",
     "Chip giant cannot file its quarterly report on time — CNBC", "chip", (110, 60, 160)),
    ("MARKETS", "WALL ST STARTS 23-HOUR TRADING",
     "US stocks trade almost round the clock from Monday — Frequent Business Traveler", "clock", (20, 130, 130)),
    ("IRAN", "F-16 WAS FRIENDLY FIRE, CENTCOM SAYS",
     "US jet wrongly targeted near Hormuz; pilot safe — CENTCOM, AP", "jet", (150, 40, 40)),
    ("IRAN", "TRUMP: WAR A 'SMALL PRICE TO PAY'",
     "He defends the Iran war after midterm losses — NYT", "podium", (120, 40, 90)),
    ("GAMBIA", "BARROW WINS THIRD TERM",
     "39% to Darboe's 34% in Saturday's vote — Electoral Commission", "ballot", (150, 130, 30)),
    ("CHINA", "CHINA TESTS SPACE WEAPON, US SAYS",
     "First space-weapon use; intercept outcome unknown — NYT", "satellite", (170, 40, 40)),
    ("CHINA", "TIANWEN-2 BRINGS ASTEROID SAMPLE",
     "China becomes the third nation to collect one — Xinhua", "rock", (120, 100, 90)),
    ("INDONESIA", "PAPUA UNREST LEAVES 62 DEAD",
     "11,000 displaced as violence spreads — News wires", "warning", (200, 160, 30)),
    ("PHILIPPINES", "DUTERTE ON TRIAL AT THE ICC",
     "Ex-president faces the court in The Hague — News wires", "gavel", (40, 90, 140)),
    ("GULF", "US DISABLES TANKER IN GULF OF OMAN",
     "M/T Fogas hit for breaching the Iran blockade — CENTCOM", "ship", (30, 110, 160)),
    ("UK", "STORM SHADOWS FOR UKRAINE IN JANUARY",
     "PM Burnham pledges a new long-range missile package — AP", "shield", (30, 60, 120)),
    ("USA", "NAVAJO CODE TALKER BEGAY DIES AT 101",
     "One of the last two Code Talkers; he kept WWII secrets in Navajo — American Legion", "star", (150, 120, 40)),
    ("GAZA / SUDAN", "TWO FAMINES IN ONE YEAR",
     "French minister: never in 20 years have two hit at once — French Foreign Ministry", "wheat", (170, 140, 40)),
    ("ITALY", "HANDMADE BOMBS ROCK ROME",
     "Waves of blasts; no one has claimed them — NYT", "bomb", (40, 40, 40)),
]

LEAD_KICKER = "ISRAEL, JERUSALEM, THE LEAD STORY"
LEAD_HEADLINE = "EISENKOT SEEKS VOTES TO OUST NETANYAHU"
LEAD_BODY = (
    "A day after telling President Herzog he has formed Israel's 38th "
    "government, ex-army chief Gadi Eisenkot spent Monday hunting for votes. "
    "His 47-seat bloc faces a Knesset confidence vote that could end "
    "Netanyahu's record-long run."
)
LEAD_SOURCES = "Sources: Reuters, AP — announced 6 Dec; vote due within a week."

ALSO_TODAY = (
    "Doha Forum voices frustration over the Iran war; Ukraine combat deaths "
    "down 25%, army chief says; Apple eyes an App Store for AI agents; US: "
    "the Moon could be a $300B business; Le Pen meets Meloni in Rome."
)

# (longitude, latitude) of the places the news happened.
MAP_DOTS = [
    (35.2, 31.8), (46.7, 24.7), (34.5, 31.5), (8.9, 9.9), (35.2, 47.8),
    (-77.0, 38.9), (-74.0, 40.7), (-0.1, 51.5), (-16.6, 13.5),
    (116.4, 39.9), (140.5, -4.0), (4.3, 52.1), (58.5, 24.5),
    (12.5, 41.9), (-106.6, 35.1),
]

# Coarse continent outlines, as (longitude, latitude) rings of my own design.
CONTINENTS = {
    "NORTH AMERICA": [
        (-168, 66), (-150, 70), (-130, 71), (-115, 69), (-100, 69), (-90, 68),
        (-82, 66), (-78, 62), (-70, 58), (-65, 50), (-70, 44), (-76, 36),
        (-80, 30), (-84, 30), (-90, 21), (-97, 26), (-105, 22), (-110, 24),
        (-115, 30), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-168, 66),
    ],
    "SOUTH AMERICA": [
        (-78, 8), (-70, 11), (-62, 9), (-52, 5), (-44, -3), (-35, -8),
        (-38, -15), (-41, -23), (-48, -28), (-52, -33), (-58, -38),
        (-65, -45), (-68, -52), (-71, -54), (-74, -44), (-73, -30),
        (-71, -18), (-77, -12), (-81, -4), (-80, 2), (-78, 8),
    ],
    "EUROPE": [
        (-10, 36), (-9, 43), (-2, 48), (0, 50), (4, 53), (8, 57), (5, 60),
        (10, 62), (18, 69), (28, 71), (31, 68), (31, 60), (30, 55),
        (26, 50), (24, 45), (28, 44), (23, 40), (19, 42), (12, 44),
        (8, 44), (3, 42), (-1, 37), (-6, 36), (-10, 36),
    ],
    "AFRICA": [
        (-17, 15), (-16, 21), (-10, 31), (-5, 35), (10, 37), (20, 33),
        (30, 32), (34, 28), (37, 22), (43, 12), (51, 11), (48, 4),
        (41, -2), (40, -12), (36, -22), (33, -29), (27, -34), (19, -35),
        (16, -29), (13, -18), (12, -8), (9, 0), (4, 6), (-8, 5),
        (-13, 8), (-17, 15),
    ],
    "ASIA": [
        (31, 68), (45, 68), (60, 69), (75, 73), (90, 75), (105, 77),
        (120, 73), (135, 72), (150, 70), (162, 66), (178, 65), (170, 60),
        (162, 56), (156, 51), (142, 50), (140, 42), (130, 42), (127, 35),
        (122, 31), (118, 25), (110, 20), (105, 10), (100, 8), (98, 14),
        (92, 21), (88, 22), (80, 15), (76, 8), (73, 16), (68, 23),
        (61, 25), (57, 27), (52, 28), (48, 30), (43, 29), (38, 31),
        (34, 36), (31, 41), (31, 45), (31, 55), (31, 68),
    ],
    "OCEANIA": [
        (113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
        (137, -35), (142, -38), (147, -39), (150, -37), (153, -27),
        (150, -22), (146, -19), (142, -11), (136, -12), (130, -13),
        (124, -15), (117, -20), (113, -22),
    ],
}

REGION_LABELS = [
    ("NORTH AMERICA", -100, 52), ("SOUTH AMERICA", -55, -14),
    ("EUROPE", 20, 57), ("AFRICA", 18, 6),
    ("ASIA", 98, 56), ("OCEANIA", 138, -28),
]


def main():
    # ---- measure everything first; stop if anything overflows its box ----
    top_f = font(SANS_BOLD, 13)
    mast_f = font(SERIF_BOLD, 46)
    sub_f = font(SERIF_ITALIC, 16)
    date_f = font(SANS_BOLD, 14)
    date2_f = font(SANS, 12)
    kick_f = font(SANS_BOLD, 12)
    lead_head_f = font(SERIF_BOLD, 29)
    lead_body_f = font(SANS, 13)
    lead_src_f = font(SANS_ITALIC, 11)
    map_title_f = font(SANS_BOLD, 15)
    map_note_f = font(SERIF_ITALIC, 12)
    tag_f = font(SANS_BOLD, 10)
    head_f = font(SANS_BOLD, 11)
    why_f = font(SANS, 9)
    also_f = font(SANS, 11)
    also_b_f = font(SANS_BOLD, 12)
    label_f = font(SANS_BOLD, 8)

    lead_text_w = 770
    lead_head_lines = fit_or_die(LEAD_HEADLINE, lead_head_f, lead_text_w, 2, "lead headline")
    lead_body_lines = fit_or_die(LEAD_BODY, lead_body_f, lead_text_w, 3, "lead body")

    card_w = 188
    text_w = card_w - 16
    measured = []
    for region, headline, why, glyph, colour in STORIES:
        h_lines = fit_or_die(headline, head_f, text_w, 3, "headline %r" % headline)
        w_lines = fit_or_die(why, why_f, text_w, 3, "why-line %r" % why)
        measured.append((region, h_lines, w_lines, glyph, colour))

    also_lines = fit_or_die(ALSO_TODAY, also_f, CONTENT_W - 110, 2, "also-today strip")

    # ---- blank page ----
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top line ----
    y = 14
    d.text((MARGIN, y), "THE WORLD IN ONE PAGE", font=top_f, fill=INK)
    right = "WORLD NEWS, ONE DAY, ONE IMAGE"
    d.text((PAGE_W - MARGIN - top_f.getlength(right), y), right, font=top_f, fill=INK)
    d.line([MARGIN, 36, PAGE_W - MARGIN, 36], fill=INK, width=2)

    # ---- masthead ----
    mast = "MONDAY, 7 DECEMBER 2026"
    d.text(((PAGE_W - mast_f.getlength(mast)) / 2, 44), mast, font=mast_f, fill=INK)
    sub = "The day's world news in one image — 21 stories"
    d.text(((PAGE_W - sub_f.getlength(sub)) / 2, 100), sub, font=sub_f, fill=MUTED)

    # ---- red date-check box ----
    box_y0, box_y1 = 122, 156
    d.rectangle([MARGIN, box_y0, PAGE_W - MARGIN, box_y1], fill=(253, 236, 236),
                outline=RED, width=2)
    d.rectangle([MARGIN + 10, box_y0 + 8, MARGIN + 34, box_y1 - 8], fill=RED)
    d.line([MARGIN + 14, box_y0 + 18, MARGIN + 19, box_y0 + 24], fill=PAPER, width=3)
    d.line([MARGIN + 19, box_y0 + 24, MARGIN + 29, box_y0 + 12], fill=PAPER, width=3)
    tx = MARGIN + 44
    d.text((tx, box_y0 + 4), "DATE CHECKED — MONDAY, 7 DECEMBER 2026",
           font=date_f, fill=RED)
    d.text((tx, box_y0 + 20), "Day 341 of 2026, checked against the calendar",
           font=date2_f, fill=INK)

    # ---- lead story panel ----
    lead_y0, lead_y1 = 164, 296
    d.rectangle([MARGIN, lead_y0, PAGE_W - MARGIN, lead_y1], fill=NAVY)
    lx = MARGIN + 18
    ly = lead_y0 + 12
    d.text((lx, ly), LEAD_KICKER, font=kick_f, fill=GOLD_LIGHT)
    ly += 22
    ly = draw_lines(d, lead_head_lines, lx, ly, lead_head_f, PAPER, 34)
    ly += 4
    ly = draw_lines(d, lead_body_lines, lx, ly, lead_body_f, (225, 232, 240), 17)
    d.text((lx, lead_y1 - 24), LEAD_SOURCES, font=lead_src_f, fill=GOLD_LIGHT)

    # gold ballot box with a check mark, right side of the lead panel
    bx0, by0, bx1, by1 = 856, 188, 968, 272
    d.rectangle([bx0, by0, bx1, by1], fill=GOLD, outline=(120, 85, 10), width=2)
    d.rectangle([bx0, by0, bx1, by0 + 16], fill=(146, 104, 12))
    d.rectangle([bx0 + 34, by0 + 6, bx1 - 34, by0 + 10], fill=(30, 30, 30))
    d.line([bx0 + 22, by1 - 34, bx0 + 44, by1 - 12], fill=(255, 255, 255), width=6)
    d.line([bx0 + 44, by1 - 12, bx0 + 88, by1 - 58], fill=(255, 255, 255), width=6)

    # ---- map band ----
    map_title_y = 306
    d.text((MARGIN, map_title_y), "THE DAY ON THE MAP — 21 STORIES, SIX CONTINENTS",
           font=map_title_f, fill=INK)
    note = "where the news happened"
    d.text((PAGE_W - MARGIN - map_note_f.getlength(note), map_title_y + 2),
           note, font=map_note_f, fill=MUTED)
    map_x0, map_y0, map_x1, map_y1 = MARGIN, 326, PAGE_W - MARGIN, 440
    d.rectangle([map_x0, map_y0, map_x1, map_y1], fill=MAP_BG, outline=CARD_EDGE)

    def project(lon, lat):
        px = map_x0 + (lon + 180.0) / 360.0 * (map_x1 - map_x0)
        py = map_y0 + (78.0 - lat) / 136.0 * (map_y1 - map_y0)
        return px, py

    for name, ring in CONTINENTS.items():
        pts = [project(lon, lat) for lon, lat in ring]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for name, lon, lat in REGION_LABELS:
        px, py = project(lon, lat)
        d.text((px - label_f.getlength(name) / 2, py - 5), name,
               font=label_f, fill=(70, 80, 70))
    for lon, lat in MAP_DOTS:
        px, py = project(lon, lat)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=CRIMSON, outline=PAPER, width=2)

    # ---- grid of twenty story cards ----
    grid_y0 = 448
    gap = 8
    card_h = 119
    for idx, (region, h_lines, w_lines, glyph_name, colour) in enumerate(measured):
        row, col = divmod(idx, 5)
        cx0 = MARGIN + 2 + col * (card_w + gap)
        cy0 = grid_y0 + row * (card_h + gap)
        cx1, cy1 = cx0 + card_w, cy0 + card_h
        d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER, outline=CARD_EDGE)
        # coloured region tag
        d.rectangle([cx0, cy0, cx1, cy0 + 20], fill=colour)
        tag = region
        while tag_f.getlength(tag) > text_w + 8 and len(tag) > 4:
            tag = tag[:-1]
        d.text((cx0 + 6, cy0 + 4), tag, font=tag_f, fill=(255, 255, 255))
        # glyph, centred in its strip
        gx, gy = (cx0 + cx1) / 2, cy0 + 38
        GLYPHS[glyph_name](d, gx, gy, 13, colour)
        # headline, then why-line
        ty = cy0 + 56
        ty = draw_lines(d, h_lines, cx0 + 8, ty, head_f, INK, 12)
        draw_lines(d, w_lines, cx0 + 8, ty + 2, why_f, (60, 60, 60), 10)

    # ---- also-today strip ----
    strip_y0, strip_y1 = 956, 1012
    d.rectangle([MARGIN, strip_y0, PAGE_W - MARGIN, strip_y1], fill=NAVY)
    label = "ALSO TODAY:"
    d.text((MARGIN + 12, strip_y0 + 8), label, font=also_b_f, fill=GOLD_LIGHT)
    ax = MARGIN + 12 + also_b_f.getlength(label) + 10
    draw_lines(d, also_lines, ax, strip_y0 + 8, also_f, PAPER, 15)
    d.line([MARGIN, strip_y1 + 4, PAGE_W - MARGIN, strip_y1 + 4], fill=INK, width=2)

    img.save(OUT_PATH, format="PNG")
    size = os.path.getsize(OUT_PATH)
    print("wrote %s (%d bytes)" % (OUT_PATH, size))
    if size > MAX_BYTES:
        sys.stderr.write("WARNING: entry.png is %d bytes, over the 1 MiB limit\n" % size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
