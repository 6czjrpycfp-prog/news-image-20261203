#!/usr/bin/env python3
"""Draw the 3 Dec 2026 world-news front page as a 1024x1024 PNG.

Every word is drawn from the strings below (Pillow + DejaVu fonts); no
image model and no network are involved, so the text is exactly as written.
Run: python3 render.py  ->  writes entry.png in this directory.
"""
from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
BG = (247, 243, 235)      # newsprint
INK = (24, 24, 24)
FAINT = (74, 74, 74)
ACCENT = (146, 32, 32)    # deep red for kickers and rules
NAVY = (34, 62, 98)
SEA = (178, 205, 218)
LAND = (224, 210, 182)
RULE = (190, 183, 166)
MARGIN = 38

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(path, size):
    return ImageFont.truetype(path, size)


def fit_lines(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit in width px."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def block(draw, x, y, text, font, width, fill, leading):
    """Draw wrapped text; returns the y just below the last line."""
    lines = fit_lines(draw, text, font, width)
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=font, fill=fill)
    return y + len(lines) * leading


def spaced_centre(draw, cx, y, text, font, fill, gap=4):
    """Letter-spaced text centred on cx."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    x = cx - (sum(widths) + gap * (len(text) - 1)) / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + gap


def hrule(draw, y, weight=2, colour=INK):
    draw.line([(MARGIN, y), (SIDE - MARGIN, y)], fill=colour, width=weight)


page = Image.new("RGB", (SIDE, SIDE), BG)
d = ImageDraw.Draw(page)

# ---------- masthead ----------
y = 20
spaced_centre(d, SIDE // 2, y, "THE WORLD IN ONE PAGE", f(F_SANS_B, 14), ACCENT, gap=5)
y += 24
d.text((SIDE // 2, y), "WORLD NEWS", font=f(F_SERIF_B, 74), fill=INK, anchor="ma")
y += 80
d.text((SIDE // 2, y), "THURSDAY  3 DECEMBER 2026", font=f(F_SERIF, 21), fill=INK, anchor="ma")
y += 30
hrule(d, y, 2)
hrule(d, y + 5, 1)
y += 15

# ---------- lead story ----------
LEAD_TOP = y
kicker = "LEAD STORY  ·  STRAIT OF HORMUZ"
kf = f(F_SANS_B, 13)
kw = d.textlength(kicker, font=kf) + 20
d.rectangle([MARGIN, LEAD_TOP, MARGIN + kw, LEAD_TOP + 26], fill=ACCENT)
d.text((MARGIN + 10, LEAD_TOP + 5), kicker, font=kf, fill=(255, 255, 255))
headline = ("Oil tanker explodes on a sea mine "
            "in the Strait of Hormuz")
hy = LEAD_TOP + 36
for i, line in enumerate(fit_lines(d, headline, f(F_SERIF_B, 37), SIDE - 2 * MARGIN)):
    d.text((MARGIN, hy + i * 44), line, font=f(F_SERIF_B, 37), fill=INK)
MAP_TOP = hy + 2 * 44 + 12
MAP_W, MAP_H = 372, 140
MAP_X = MARGIN
MAP_Y = MAP_TOP

# --- schematic map of the Strait of Hormuz (hand-drawn anchor) ---
d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=SEA,
            outline=INK, width=2)
# Iran, the northern shore (top landmass, jagged coast)
d.polygon([(MAP_X, MAP_Y), (MAP_X + MAP_W, MAP_Y),
           (MAP_X + MAP_W, MAP_Y + 34), (MAP_X + 330, MAP_Y + 44),
           (MAP_X + 288, MAP_Y + 30), (MAP_X + 238, MAP_Y + 48),
           (MAP_X + 190, MAP_Y + 36), (MAP_X + 138, MAP_Y + 52),
           (MAP_X + 92, MAP_Y + 38), (MAP_X + 44, MAP_Y + 50),
           (MAP_X, MAP_Y + 40)], fill=LAND, outline=INK)
# Oman / UAE, the southern shore (bottom landmass)
d.polygon([(MAP_X, MAP_Y + MAP_H), (MAP_X + MAP_W, MAP_Y + MAP_H),
           (MAP_X + MAP_W, MAP_Y + 96), (MAP_X + 322, MAP_Y + 88),
           (MAP_X + 286, MAP_Y + 104), (MAP_X + 236, MAP_Y + 90),
           (MAP_X + 188, MAP_Y + 106), (MAP_X + 140, MAP_Y + 92),
           (MAP_X + 96, MAP_Y + 104), (MAP_X + 48, MAP_Y + 90),
           (MAP_X, MAP_Y + 100)], fill=LAND, outline=INK)
d.text((MAP_X + 14, MAP_Y + 8), "IRAN", font=f(F_SANS_B, 12), fill=INK)
d.text((MAP_X + MAP_W - 52, MAP_Y + MAP_H - 22), "OMAN",
       font=f(F_SANS_B, 12), fill=INK)
d.text((MAP_X + 128, MAP_Y + 62), "STRAIT OF", font=f(F_SANS_B, 11),
       fill=(255, 255, 255))
d.text((MAP_X + 128, MAP_Y + 75), "HORMUZ", font=f(F_SANS_B, 11),
       fill=(255, 255, 255))
# tanker (small hull) and the mine, mid-strait
tx, ty = MAP_X + 226, MAP_Y + 66
d.rectangle([tx - 16, ty - 4, tx + 16, ty + 4], fill=INK)
d.rectangle([tx - 10, ty - 9, tx + 2, ty - 4], fill=INK)
mx, my = MAP_X + 262, MAP_Y + 72
d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=ACCENT,
          outline=(255, 255, 255), width=1)
d.line([(mx - 8, my), (mx + 8, my)], fill=ACCENT, width=1)
d.line([(mx, my - 8), (mx, my + 8)], fill=ACCENT, width=1)
# burst star over the tanker
for ang in range(0, 360, 45):
    import math
    x1 = tx + 4 * math.cos(math.radians(ang))
    y1 = ty + 4 * math.sin(math.radians(ang))
    x2 = tx + 13 * math.cos(math.radians(ang))
    y2 = ty + 13 * math.sin(math.radians(ang))
    d.line([(x1, y1), (x2, y2)], fill=ACCENT, width=2)
d.text((MAP_X + 196, MAP_Y + 108), "TANKER HIT A MINE",
       font=f(F_SANS_B, 10), fill=INK)
d.text((MAP_X, MAP_Y + MAP_H + 6),
       "Schematic map — the strait between Iran and Oman. Not to scale.",
       font=f(F_SERIF, 12), fill=FAINT)

lead_text = ("Iran's Revolutionary Guard navy said an oil tanker exploded "
             "and caught fire after hitting a sea mine while trying to "
             "leave the strait by what Tehran calls the unauthorised "
             "southern route, as the US-Israeli war with Iran grinds on.")
tx = MAP_X + MAP_W + 22
tw = SIDE - MARGIN - tx
block(d, tx, MAP_Y + 2, lead_text, f(F_SERIF, 18), tw, FAINT, 26)
d.text((tx, MAP_Y + 114), "TEHRAN  ·  DUBAI  ·  WASHINGTON",
       font=f(F_SANS_B, 12), fill=ACCENT)
y = MAP_Y + MAP_H + 18
hrule(d, y, 2)
y += 12

# ---------- Nepal toll band ----------
d.text((MARGIN, y + 4), "NEPAL", font=f(F_SANS_B, 12), fill=ACCENT)
fig = "3,915"
fig_w = d.textlength(fig, font=f(F_SERIF_B, 54))
d.text((MARGIN + 82, y - 6), fig, font=f(F_SERIF_B, 54), fill=ACCENT)
lx = MARGIN + 82 + fig_w + 12
d.text((lx, y + 2), "declared dead", font=f(F_SANS_B, 13), fill=INK)
d.text((lx, y + 22), "after Aug floods", font=f(F_SANS_B, 13), fill=INK)
kx = lx + 158
nepal = ("Nepal declared the 3,915 people missing since August's floods "
         "legally dead — 3,292 Nepalis and 623 foreigners — clearing the "
         "way for death certificates and compensation.")
block(d, kx, y - 2, nepal, f(F_SERIF, 16), SIDE - MARGIN - kx, FAINT, 23)
y += 62
hrule(d, y, 1, RULE)
y += 12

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
row_h = 108
for idx, (place, head, summ) in enumerate(stories):
    col, row = idx % 3, idx // 3
    x0 = MARGIN + col * (col_w + 26)
    y0 = y + row * row_h
    d.text((x0, y0), place, font=f(F_SANS_B, 11), fill=ACCENT)
    hh = y0 + 19
    lines = fit_lines(d, head, f(F_SERIF_B, 21), col_w)
    for i, line in enumerate(lines[:2]):
        d.text((x0, hh + i * 25), line, font=f(F_SERIF_B, 21), fill=INK)
    sh = hh + 2 * 25 + 3
    for i, line in enumerate(fit_lines(d, summ, f(F_SERIF, 13), col_w)[:2]):
        d.text((x0, sh + i * 18), line, font=f(F_SERIF, 13), fill=FAINT)
y = y + 2 * row_h + 2
hrule(d, y, 1, RULE)
y += 12

# ---------- by the numbers: Knesset seats after the 27 Oct vote ----------
d.text((MARGIN, y), "BY THE NUMBERS — THE KNESSET AFTER THE 27 OCTOBER VOTE, SEATS OF 120",
       font=f(F_SANS_B, 13), fill=ACCENT)
y += 20
bars = [("Eisenkot's Change Bloc", 48),
        ("Netanyahu's bloc", 46),
        ("Arab parties (Joint List + Ra'am)", 19),
        ("Ultra-Orthodox UTJ", 7)]
bar_x0 = MARGIN + 300
bar_max = SIDE - MARGIN - 44 - bar_x0
for name, value in bars:
    d.text((MARGIN, y), name, font=f(F_SERIF, 15), fill=INK)
    bw = int(bar_max * value / 48)
    d.rectangle([bar_x0, y + 1, bar_x0 + bw, y + 15], fill=NAVY)
    d.text((bar_x0 + bw + 8, y), str(value), font=f(F_SANS_B, 14), fill=INK)
    y += 18
y += 4
hrule(d, y, 2)
y += 10

# ---------- also strip + footer ----------
d.text((MARGIN, y), "ALSO ON 3 DECEMBER:", font=f(F_SANS_B, 13), fill=ACCENT)
also = ("Gaza force commander says up to 500 troops could deploy within 60 "
        "days  ·  WMO: the strongest El Nino on record will persist into "
        "2027  ·  Germany summons Russia's envoy over Kyiv embassy damage  ·  "
        "Ukraine says it hit the Taneco refinery in Tatarstan  ·  China "
        "unveils a light stealth fighter  ·  Venezuela's Edmundo Gonzalez "
        "to return from exile  ·  UK plans a ransom-payment ban for "
        "hospitals and schools.")
y = block(d, MARGIN, y + 20, also, f(F_SERIF, 15), SIDE - 2 * MARGIN, INK, 20)
y += 6
hrule(d, y, 2)
hrule(d, y + 5, 1)
d.text((MARGIN, y + 12), "All events reported on Thursday 3 December 2026",
       font=f(F_SERIF, 13), fill=FAINT)
d.text((SIDE - MARGIN, y + 12), "One day · one image",
       font=f(F_SERIF, 13), fill=FAINT, anchor="ra")

print("final y:", y + 30, "of", SIDE)
page.save("entry.png", optimize=True)
print("saved entry.png")
