#!/usr/bin/env python3
"""Draw the 3 Dec 2026 world-news front page as a 1024x1024 PNG.

Every word is drawn from the strings below (Pillow + DejaVu fonts); no
image model and no network are involved, so the text is exactly as written.
Run: python3 render.py  ->  writes entry.png in this directory.
"""
from PIL import Image, ImageDraw, ImageFont
import math

SIDE = 1024
MARGIN = 38
CX = SIDE // 2

PAPER = (247, 243, 235)
INK = (24, 24, 24)
GREY = (74, 74, 74)
RED = (146, 32, 32)
NAVY = (34, 62, 98)
SEA = (178, 205, 218)
SAND = (224, 210, 182)
FAINT_RULE = (190, 183, 166)
WATER_DARK = (96, 140, 170)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def wrap(draw, text, fnt, width):
    """Split text into lines that fit width, breaking only between words."""
    words = text.split()
    lines = []
    line = ""
    for word in words:
        cand = word if not line else line + " " + word
        if draw.textlength(cand, font=fnt) <= width:
            line = cand
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def para(draw, x, y, text, fnt, width, colour, leading):
    """Draw wrapped text starting at (x, y); return the y below it."""
    rows = wrap(draw, text, fnt, width)
    for n, row in enumerate(rows):
        draw.text((x, y + n * leading), row, font=fnt, fill=colour)
    return y + len(rows) * leading


def rule(draw, y, weight=2, colour=None):
    draw.line([(MARGIN, y), (SIDE - MARGIN, y)],
              fill=colour if colour is not None else INK, width=weight)


def tracked(draw, cx, y, text, fnt, colour, gap=5):
    """Draw text centred on cx with extra space between letters."""
    char_w = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(char_w) + gap * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, char_w):
        draw.text((x, y), ch, font=fnt, fill=colour)
        x += w + gap


def kicker_tag(draw, x, y, text):
    """Red tag with white bold text; returns the tag's right edge."""
    fnt = font(SANS_BOLD, 13)
    w = draw.textlength(text, font=fnt) + 20
    draw.rectangle([x, y, x + w, y + 26], fill=RED)
    draw.text((x + 10, y + 5), text, font=fnt, fill=(255, 255, 255))
    return x + w


page = Image.new("RGB", (SIDE, SIDE), PAPER)
d = ImageDraw.Draw(page)

# ---------- masthead ----------
y = 20
tracked(d, CX, y, "THE WORLD IN ONE PAGE", font(SANS_BOLD, 14), RED)
y += 24
d.text((CX, y), "WORLD NEWS", font=font(SERIF_BOLD, 74), fill=INK, anchor="ma")
y += 80
d.text((CX, y), "THURSDAY  3 DECEMBER 2026", font=font(SERIF, 21),
       fill=INK, anchor="ma")
y += 30
rule(d, y, 2)
rule(d, y + 5, 1)
y += 15

# ---------- lead story ----------
kicker_tag(d, MARGIN, y, "LEAD STORY  ·  STRAIT OF HORMUZ")
headline = ("Oil tanker explodes on a sea mine "
            "in the Strait of Hormuz")
hy = y + 36
for i, line in enumerate(wrap(d, headline, font(SERIF_BOLD, 37),
                              SIDE - 2 * MARGIN)):
    d.text((MARGIN, hy + i * 44), line, font=font(SERIF_BOLD, 37), fill=INK)
MAP_X, MAP_Y, MAP_W, MAP_H = MARGIN, hy + 2 * 44 + 12, 372, 140

# --- schematic map of the Strait of Hormuz (hand-drawn anchor) ---
d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=SEA,
            outline=INK, width=2)
# Iran, the northern shore (top landmass, jagged coast)
d.polygon([(MAP_X, MAP_Y), (MAP_X + MAP_W, MAP_Y),
           (MAP_X + MAP_W, MAP_Y + 34), (MAP_X + 330, MAP_Y + 44),
           (MAP_X + 288, MAP_Y + 30), (MAP_X + 238, MAP_Y + 48),
           (MAP_X + 190, MAP_Y + 36), (MAP_X + 138, MAP_Y + 52),
           (MAP_X + 92, MAP_Y + 38), (MAP_X + 44, MAP_Y + 50),
           (MAP_X, MAP_Y + 40)], fill=SAND, outline=INK)
# Oman / UAE, the southern shore (bottom landmass)
d.polygon([(MAP_X, MAP_Y + MAP_H), (MAP_X + MAP_W, MAP_Y + MAP_H),
           (MAP_X + MAP_W, MAP_Y + 96), (MAP_X + 322, MAP_Y + 88),
           (MAP_X + 286, MAP_Y + 104), (MAP_X + 236, MAP_Y + 90),
           (MAP_X + 188, MAP_Y + 106), (MAP_X + 140, MAP_Y + 92),
           (MAP_X + 96, MAP_Y + 104), (MAP_X + 48, MAP_Y + 90),
           (MAP_X, MAP_Y + 100)], fill=SAND, outline=INK)
d.text((MAP_X + 14, MAP_Y + 8), "IRAN", font=font(SANS_BOLD, 12), fill=INK)
d.text((MAP_X + MAP_W - 52, MAP_Y + MAP_H - 22), "OMAN",
       font=font(SANS_BOLD, 12), fill=INK)
d.text((MAP_X + 128, MAP_Y + 62), "STRAIT OF", font=font(SANS_BOLD, 11),
       fill=(255, 255, 255))
d.text((MAP_X + 128, MAP_Y + 75), "HORMUZ", font=font(SANS_BOLD, 11),
       fill=(255, 255, 255))
# tanker (small hull) and the mine, mid-strait
tx, ty = MAP_X + 226, MAP_Y + 66
d.rectangle([tx - 16, ty - 4, tx + 16, ty + 4], fill=INK)
d.rectangle([tx - 10, ty - 9, tx + 2, ty - 4], fill=INK)
mx, my = MAP_X + 262, MAP_Y + 72
d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=RED,
          outline=(255, 255, 255), width=1)
d.line([(mx - 8, my), (mx + 8, my)], fill=RED, width=1)
d.line([(mx, my - 8), (mx, my + 8)], fill=RED, width=1)
# burst star over the tanker
for ang in range(0, 360, 45):
    x1 = tx + 4 * math.cos(math.radians(ang))
    y1 = ty + 4 * math.sin(math.radians(ang))
    x2 = tx + 13 * math.cos(math.radians(ang))
    y2 = ty + 13 * math.sin(math.radians(ang))
    d.line([(x1, y1), (x2, y2)], fill=RED, width=2)
d.text((MAP_X + 196, MAP_Y + 108), "TANKER HIT A MINE",
       font=font(SANS_BOLD, 10), fill=INK)
d.text((MAP_X, MAP_Y + MAP_H + 6),
       "Schematic map — the strait between Iran and Oman. Not to scale.",
       font=font(SERIF, 12), fill=GREY)

lead_text = ("Iran's Revolutionary Guard navy said an oil tanker exploded "
             "and caught fire after hitting a sea mine while trying to "
             "leave the strait by what Tehran calls the unauthorised "
             "southern route, as the US-Israeli war with Iran grinds on.")
lx = MAP_X + MAP_W + 22
para(d, lx, MAP_Y + 2, lead_text, font(SERIF, 18),
     SIDE - MARGIN - lx, GREY, 26)
d.text((lx, MAP_Y + 114), "TEHRAN  ·  DUBAI  ·  WASHINGTON",
       font=font(SANS_BOLD, 12), fill=RED)
y = MAP_Y + MAP_H + 18
rule(d, y, 2)
y += 12

# ---------- Nepal toll band ----------
d.text((MARGIN, y + 4), "NEPAL", font=font(SANS_BOLD, 12), fill=RED)
fig = "3,915"
fig_w = d.textlength(fig, font=font(SERIF_BOLD, 54))
d.text((MARGIN + 82, y - 6), fig, font=font(SERIF_BOLD, 54), fill=RED)
nx = MARGIN + 82 + fig_w + 12
d.text((nx, y + 2), "declared dead", font=font(SANS_BOLD, 13), fill=INK)
d.text((nx, y + 22), "after Aug floods", font=font(SANS_BOLD, 13), fill=INK)
nepal = ("Nepal declared the 3,915 people missing since August's floods "
         "legally dead — 3,292 Nepalis and 623 foreigners — clearing the "
         "way for death certificates and compensation.")
para(d, nx + 158, y - 2, nepal, font(SERIF, 16),
     SIDE - MARGIN - (nx + 158), GREY, 23)
y += 62
rule(d, y, 1, FAINT_RULE)
y += 12


def story_cell(x0, y0, w, place, head, summ):
    """One grid cell: red dateline, bold headline, two-line summary."""
    d.text((x0, y0), place, font=font(SANS_BOLD, 11), fill=RED)
    rows = wrap(d, head, font(SERIF_BOLD, 21), w)[:2]
    for i, row in enumerate(rows):
        d.text((x0, y0 + 19 + i * 25), row, font=font(SERIF_BOLD, 21),
               fill=INK)
    srows = wrap(d, summ, font(SERIF, 13), w)[:2]
    for i, row in enumerate(srows):
        d.text((x0, y0 + 72 + i * 18), row, font=font(SERIF, 13), fill=GREY)


# ---------- story grid: 3 columns x 2 rows ----------
stories = [
    ("JERUSALEM  ·  ISRAEL",
     "Six Bennett MPs break away to back Eisenkot",
     "All six of Bennett's B'Yachad MPs defied his veto and opened talks "
     "with Eisenkot."),
    ("KYIV  ·  UKRAINE",
     "Russian strike hits Kyiv shopping centre",
     "At least four were killed when a strike hit a shopping centre in "
     "Obolon."),
    ("WASHINGTON  ·  UNITED STATES",
     "Senate grills Nvidia chief over China",
     "Jensen Huang faced senators over Nvidia's China ties and its chips' "
     "AI use."),
    ("RIYADH  ·  SAUDI ARABIA",
     "Houthi missile debris hits Riyadh tower",
     "Shrapnel from an intercepted Houthi missile hit an office tower; "
     "four hurt."),
    ("OSLO  ·  NORWAY",
     "Nobel Peace Prize chief removed",
     "Jorgen Watne Frydnes was removed as head of the Nobel Peace Prize "
     "committee."),
    ("NEW DELHI  ·  INDIA",
     "India votes to expand its parliament",
     "The upper house passed bills to enlarge the legislature, 177 votes "
     "to 65."),
]
col_w = (SIDE - 2 * MARGIN - 2 * 26) // 3
for idx, (place, head, summ) in enumerate(stories):
    col, row = idx % 3, idx // 3
    story_cell(MARGIN + col * (col_w + 26), y + row * 108, col_w,
               place, head, summ)
y = y + 2 * 108 + 2
rule(d, y, 1, FAINT_RULE)
y += 12

# ---------- by the numbers: Knesset seats after the 27 Oct vote ----------
d.text((MARGIN, y),
       "BY THE NUMBERS — THE KNESSET AFTER THE 27 OCTOBER VOTE, SEATS OF 120",
       font=font(SANS_BOLD, 13), fill=RED)
y += 20
seats = [("Eisenkot's Change Bloc", 48),
         ("Netanyahu's bloc", 46),
         ("Arab parties (Joint List + Ra'am)", 19),
         ("Ultra-Orthodox UTJ", 7)]
bar_x = MARGIN + 300
bar_room = SIDE - MARGIN - 44 - bar_x
for name, value in seats:
    d.text((MARGIN, y), name, font=font(SERIF, 15), fill=INK)
    bw = int(bar_room * value / 48)
    d.rectangle([bar_x, y + 1, bar_x + bw, y + 15], fill=NAVY)
    d.text((bar_x + bw + 8, y), str(value), font=font(SANS_BOLD, 14),
           fill=INK)
    y += 18
y += 4
rule(d, y, 2)
y += 10

# ---------- also strip + footer ----------
d.text((MARGIN, y), "ALSO ON 3 DECEMBER:", font=font(SANS_BOLD, 13), fill=RED)
also = ("Gaza force commander says up to 500 troops could deploy within 60 "
        "days  ·  WMO: the strongest El Nino on record will persist into "
        "2027  ·  Germany summons Russia's envoy over Kyiv embassy damage  ·  "
        "Ukraine says it hit the Taneco refinery in Tatarstan  ·  China "
        "unveils a light stealth fighter  ·  Venezuela's Edmundo Gonzalez "
        "to return from exile  ·  UK plans a ransom-payment ban for "
        "hospitals and schools.")
y = para(d, MARGIN, y + 20, also, font(SERIF, 15), SIDE - 2 * MARGIN, INK, 20)
y += 6
rule(d, y, 2)
rule(d, y + 5, 1)
d.text((MARGIN, y + 12), "All events reported on Thursday 3 December 2026",
       font=font(SERIF, 13), fill=GREY)
d.text((SIDE - MARGIN, y + 12), "One day · one image",
       font=font(SERIF, 13), fill=GREY, anchor="ra")

print("final y:", y + 30, "of", SIDE)
page.save("entry.png", optimize=True)
print("saved entry.png")
