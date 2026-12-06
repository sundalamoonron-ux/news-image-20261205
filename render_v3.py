#!/usr/bin/env python3
"""Render v3 of the news-image-20261205 front page (build-time only).

Run on the builder's machine with Pillow + DejaVu fonts; the graded
program main.py only copies the shipped entry.png (the documented
"simplest entry" pattern in the kit's RULES.txt). Deterministic:
same input data -> same bytes (no clock, no network, no randomness).

Page: THE SATURDAY FILE — one broadsheet of Saturday 5 December 2026.
33 dated, sourced stories; lead = Bitcoin crash with a drawn price
chart; world map with 12 numbered pins; UTC timeline; date-check
footer that names what was deliberately left out (4 Dec stories).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
NAVY = (16, 32, 64)
GOLD = (176, 141, 58)
GREY = (90, 86, 76)
LIGHT = (232, 226, 210)
GREEN = (46, 110, 60)

FD = "/usr/share/fonts/truetype/dejavu"


def f(path, size):
    return ImageFont.truetype(os.path.join(FD, path), size)


SERIF_B = lambda s: f("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: f("DejaVuSerif.ttf", s)
SANS_B = lambda s: f("DejaVuSans-Bold.ttf", s)
SANS = lambda s: f("DejaVuSans.ttf", s)
MONO = lambda s: f("DejaVuSansMono.ttf", s)


def wrap(draw, text, font, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, font, width, fill=INK, leading=None, align="left"):
    """Draw wrapped paragraph; returns y after last line."""
    x, y = xy
    leading = leading or int(font.size * 1.25)
    for line in wrap(draw, text, font, width):
        if align == "center":
            draw.text((x + (width - draw.textlength(line, font=font)) / 2, y),
                      line, font=font, fill=fill)
        else:
            draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, color=INK, w=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=w)


def tag(draw, x, y, text, fill=RED):
    """Small caps section tag with underline."""
    font = SANS_B(11)
    draw.text((x, y), text.upper(), font=font, fill=fill)
    return y + 15


# ---------------------------------------------------------------- data
# Every story below was first reported on Saturday 5 December 2026
# (verified via Reuters/AP/BBC/CoinDesk/Africa CDC/BLS-adjacent wires
# and same-day round-ups). Items from Friday 4 Dec are NOT in the
# story list; they are named in the footer as excluded.
STATS = [
    ("$41,399", "Bitcoin low, Sat 13:05 GMT"),
    ("123", "Drones over Ukraine overnight"),
    ("12,500", "Ebola cases (Africa CDC)"),
    ("2,862,400", "Voters registered, S. Sudan"),
    ("26", "Killed, Fujian tunnel fire"),
    ("65 yrs", "Since last US military execution"),
]

# BTC/USD, sourced points (Coinbase via CoinStats; Reuters 13:05 GMT)
CHART = [
    ("Fri 22:00", 47969), ("23:00", 41679), ("01:00", 42999),
    ("06:44", 44586), ("13:05", 41399), ("evening", 44600),
]

TIMELINE = [
    ("00:29", "Houthi missile downed"),
    ("01:00", "BTC second leg $42,999"),
    ("06:44", "BTC steadies $44,586"),
    ("08:00", "Gambia polls open"),
    ("13:05", "Reuters: BTC $41,399"),
    ("14:00", "Hadjar takes F1 pole"),
    ("17:00", "Gambia polls close"),
    ("19:00", "Fort Hood execution"),
]

GRID = [
    ("GAMBIA \u00b7 ELECTION", "Gambia votes, Barrow seeks third term",
     "1.1m+ voters, seven on the ballot; Isatou Touray the first woman "
     "candidate. Results Sunday.", "Reuters \u00b7 The Point", "ballot"),
    ("PAKISTAN \u00b7 BALOCHISTAN", "Reko Diq mine siege ends",
     "Eight hostages dead \u2014 1 Australian, 2 South Africans, 5 "
     "Pakistanis; all 7 gunmen killed.",
     "Reuters \u00b7 AP", "mine"),
    ("RUSSIA \u00b7 SAROV", "Blast kills five at nuclear centre",
     "Explosion at the Sarov research centre kills five; no radiation "
     "release detected.", "Reuters", "blast"),
    ("NIGERIA \u00b7 PLATEAU", "Gunmen kill 50 in village attacks",
     "At least 50 killed in raids on Plateau State villages, the "
     "deadliest day there this year.", "Reuters \u00b7 AP", "village"),
    ("TUNISIA \u00b7 MIGRATION", "23 migrants drown off Tunisia",
     "At least 23 people, among them four children, die as a boat "
     "sinks off the coast.", "AP \u00b7 Reuters", "boat"),
    ("HEALTH \u00b7 AFRICA", "$40 HIV drug reaches Zambia",
     "Generic lenacapavir \u2014 twice-yearly, nearly 100% effective \u2014 "
     "arrives at $40 a person a year.",
     "Global Fund \u00b7 Unitaid", "pill"),
    ("USA \u00b7 CHIPS", "TSMC starts fifth Arizona fab",
     "The chipmaker adds $100bn to its Phoenix complex as the fifth "
     "plant starts construction.", "TechCrunch \u00b7 Reuters", "chip"),
    ("USA \u00b7 TECH", "Nvidia misses SEC filing deadline",
     "The chip giant cites \u2018material weaknesses\u2019 in internal "
     "controls as its 10-Q slips.", "SEC \u00b7 Reuters", "doc"),
    ("SPORT \u00b7 F1", "Hadjar takes first F1 pole",
     "Isack Hadjar claims his first Formula One pole at the "
     "season-ending Abu Dhabi GP.", "F1 \u00b7 AP", "flag"),
]

ALSO = [
    ("AFRICA", "Ebola cases pass 12,500; 6,166 dead, Africa CDC says"),
    ("CHINA", "Truck fire in a Fujian tunnel kills 26"),
    ("SPACE", "Tianwen-2 samples asteroid Kamo'oalewa, a first"),
    ("SEOUL", "Court cuts ex-president Yoon's sentence to 23 years"),
    ("INDIA", "Central bank raises rates 50 basis points"),
    ("GAZA", "WHO: meningitis outbreak four times bigger"),
    ("RIYADH", "Houthi missile hits a Saudi port pier; response vowed"),
    ("HORMUZ", "Iran claims F-16 was friendly fire \u2014 claim"),
    ("HORMUZ", "IRGC says US drone boat seized \u2014 claim"),
    ("MOSCOW", "Russia summons UK and French envoys in transcript row"),
    ("LONDON", "MI6 chief warns of \u2018potentially catastrophic\u2019 AI risks"),
    ("AI", "Anthropic, OpenAI speed safeguards on crypto"),
    ("AI", "Cognition raises $3bn+ at a $78bn valuation"),
    ("AI", "Alibaba's Qwen4 ships with a 1m-token context window"),
    ("SPORT", "Marchand 400m medley WR; Douglass 50m free WR x2"),
    ("SPORT", "Inter fight back 3-0 down to draw 4-4 at Frosinone"),
    ("SPORT", "Man Utd\u2013Coventry delayed 95 min by fan blockade"),
    ("SPORT", "Tiger Woods shoots 75 in Hero World Challenge comeback"),
    ("USA", "Trump names Waltz press secretary, pardons Holiday"),
    ("DAVOS", "WEF board offers its chair to Christine Lagarde"),
    ("TECH", "Chrome to drop popular HTTPS certificates in March"),
]

PINS = [
    (1, "Kyiv \u2014 overnight strikes", 30.5, 50.5),
    (2, "Kaniv \u2014 missile deaths", 31.5, 49.7),
    (3, "Gaza \u2014 meningitis surge", 34.5, 31.5),
    (4, "Riyadh \u2014 missile downed", 46.7, 24.7),
    (5, "Hormuz \u2014 F-16 claims", 56.5, 26.5),
    (6, "Banjul \u2014 Gambia votes", -16.6, 13.5),
    (7, "Plateau \u2014 50 killed", 9.5, 9.5),
    (8, "Reko Diq \u2014 siege ends", 62.5, 29.5),
    (9, "Fujian \u2014 tunnel fire", 118.0, 26.0),
    (10, "Tunis \u2014 boat sinks", 10.2, 36.8),
    (11, "Phoenix \u2014 TSMC fab", -112.0, 33.4),
    (12, "Fort Hood \u2014 execution", -97.8, 31.1),
]

# Simplified continent outlines (lon, lat), stylised map.
CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73),
           (-55, 60), (-65, 45), (-75, 35), (-80, 25), (-90, 20),
           (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-145, 60)],
    "SA": [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20),
           (-50, -30), (-58, -38), (-65, -45), (-70, -55), (-75, -40),
           (-80, -20)],
    "AF": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31),
           (35, 28), (43, 12), (51, 10), (48, 0), (40, -10), (35, -20),
           (32, -28), (20, -35), (15, -27), (12, -18), (9, -1), (8, 4),
           (-8, 5)],
    "EU": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
           (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62),
           (28, 65), (20, 70), (12, 71), (5, 70), (0, 62), (-5, 58),
           (-10, 50)],
    "AS": [(30, 62), (40, 68), (60, 70), (80, 73), (100, 77), (120, 73),
           (140, 72), (160, 70), (178, 66), (162, 60), (158, 52),
           (142, 45), (140, 38), (130, 35), (122, 30), (110, 20),
           (105, 10), (100, 8), (95, 15), (90, 22), (80, 15), (75, 8),
           (70, 20), (60, 25), (55, 26), (50, 29), (43, 12), (40, 20),
           (35, 28), (30, 36), (28, 41), (30, 45)],
    "OC": [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
           (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
           (150, -22), (146, -19), (142, -11), (136, -12), (132, -12),
           (126, -14), (122, -17)],
}


# ---------------------------------------------------------------- scenes
def draw_chart(draw, box):
    """Bitcoin price chart, Fri 22:00 UTC -> Sat evening. Sourced points."""
    x0, y0, x1, y1 = box
    lo, hi = 40000, 49000
    n = len(CHART)
    xs = [x0 + 34 + i * (x1 - x0 - 44) / (n - 1) for i in range(n)]
    ys = [y1 - 22 - (p - lo) / (hi - lo) * (y1 - y0 - 34) for _, p in CHART]
    # gridlines + labels
    for v in (42000, 44000, 46000, 48000):
        gy = y1 - 22 - (v - lo) / (hi - lo) * (y1 - y0 - 34)
        draw.line([(x0 + 30, gy), (x1 - 6, gy)], fill=(200, 192, 172), width=1)
        draw.text((x0 + 2, gy - 6), f"${v // 1000}k", font=SANS(9), fill=GREY)
    # area under the line
    poly = list(zip(xs, ys)) + [(xs[-1], y1 - 20), (xs[0], y1 - 20)]
    draw.polygon(poly, fill=(232, 214, 205))
    draw.line(list(zip(xs, ys)), fill=RED, width=3, joint="curve")
    for (lab, p), x, y in zip(CHART, xs, ys):
        draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED, outline=(255, 255, 255))
        draw.text((x - 14, y1 - 14), lab, font=SANS(8), fill=GREY)
    draw.text((xs[1] - 30, ys[1] - 20), "$41,679", font=SANS_B(11), fill=RED)
    draw.text((xs[0] + 8, ys[0] + 4), "$47,969", font=SANS_B(11), fill=INK)
    draw.text((xs[-1] - 52, ys[-1] - 20), "$44,600", font=SANS_B(11), fill=GREEN)
    draw.text((x0 + 2, y0 + 2), "BITCOIN, USD \u2014 COINBASE / REUTERS",
              font=SANS_B(9), fill=GREY)


def draw_ukraine(draw, box):
    """Night skyline under a drone-and-missile barrage. All art inside box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(13, 22, 48))
    # stars
    for sx, sy in [(x0 + 18, y0 + 6), (x0 + 60, y0 + 10), (x0 + 110, y0 + 5),
                   (x0 + 150, y0 + 12), (x0 + 190, y0 + 7), (x0 + 230, y0 + 11)]:
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 220))
    # missile streaks (inside the box)
    draw.line([(x0 + 30, y0 + 3), (x0 + 56, y0 + 20)], fill=(255, 170, 60), width=2)
    draw.line([(x0 + 120, y0 + 2), (x0 + 140, y0 + 18)], fill=(255, 200, 90), width=2)
    draw.line([(x0 + 200, y0 + 4), (x0 + 220, y0 + 20)], fill=(255, 170, 60), width=2)
    # drone dots with trails
    for dx, dy in [(x0 + 48, y0 + 24), (x0 + 96, y0 + 22), (x0 + 168, y0 + 25),
                   (x0 + 214, y0 + 23)]:
        draw.ellipse([dx, dy, dx + 3, dy + 3], fill=(255, 90, 90))
        draw.line([(dx - 10, dy + 1), (dx, dy + 1)], fill=(255, 90, 90), width=1)
    # skyline: buildings at most 24 tall, measured from the box bottom
    base = y1
    for bx, bw, bh in [(x0, 34, 18), (x0 + 36, 26, 24), (x0 + 64, 30, 15),
                       (x0 + 96, 24, 22), (x0 + 122, 32, 16), (x0 + 156, 26, 24),
                       (x0 + 184, 30, 15), (x0 + 216, 26, 20)]:
        draw.rectangle([bx, base - bh, bx + bw, base], fill=(8, 14, 32))
        for wy in range(base - bh + 4, base - 3, 8):
            for wx in range(bx + 4, bx + bw - 3, 8):
                draw.rectangle([wx, wy, wx + 3, wy + 3], fill=(255, 214, 120))
    # explosion glow, kept inside the box
    draw.ellipse([x0 + 122, base - 26, x0 + 164, base - 6], fill=(255, 140, 40))
    draw.ellipse([x0 + 134, base - 20, x0 + 152, base - 10], fill=(255, 210, 110))


def draw_forthood(draw, box):
    """Dawn sky, flag at half-staff, courthouse columns. All art inside box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 196, 160))
    # dawn bands
    draw.rectangle([x0, y0, x1, y0 + 12], fill=(232, 205, 150))
    draw.rectangle([x0, y0 + 12, x1, y0 + 22], fill=(222, 198, 162))
    # sun
    draw.ellipse([x1 - 40, y0 + 3, x1 - 20, y0 + 23], fill=(240, 180, 90))
    # flag pole + flag at half-staff
    px = x0 + 30
    draw.line([(px, y0 + 4), (px, y1 - 4)], fill=(60, 50, 40), width=3)
    draw.polygon([(px, y0 + 10), (px + 40, y0 + 15), (px, y0 + 22)],
                 fill=(163, 22, 33))
    draw.rectangle([px, y0 + 10, px + 16, y0 + 18], fill=(31, 78, 121))
    # courthouse: pediment + columns, all inside the box
    cx0, cx1, cy = x0 + 88, x1 - 12, y1 - 4
    draw.polygon([(cx0, cy - 12), ((cx0 + cx1) // 2, cy - 22), (cx1, cy - 12)],
                 fill=(120, 104, 84))
    for i in range(5):
        colx = cx0 + 6 + i * ((cx1 - cx0 - 12) // 4)
        draw.rectangle([colx, cy - 11, colx + 8, cy], fill=(240, 234, 218))
    draw.rectangle([cx0, cy - 2, cx1, cy], fill=(90, 78, 62))


def draw_icon(draw, box, kind):
    """Small geometric scene icon for a grid story."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "ballot":
        draw.rectangle([x0, y0, x1, y1], fill=(31, 78, 121))
        draw.rectangle([cx - 26, cy - 6, cx + 26, cy + 20], fill=(240, 234, 218))
        draw.rectangle([cx - 14, cy - 20, cx + 14, cy - 6], fill=(163, 22, 33))
        draw.text((cx - 12, cy - 2), "VOTE", font=SANS_B(11), fill=RED)
    elif kind == "mine":
        draw.rectangle([x0, y0, x1, y1], fill=(96, 74, 52))
        draw.polygon([(cx - 30, y1 - 8), (cx - 18, cy - 18), (cx + 18, cy - 18),
                      (cx + 30, y1 - 8)], fill=(60, 44, 32))
        draw.rectangle([cx - 22, cy - 26, cx + 22, cy - 18], fill=(240, 200, 90))
    elif kind == "blast":
        draw.rectangle([x0, y0, x1, y1], fill=(40, 40, 48))
        for dx, dy, r in [(0, 0, 14), (-14, -8, 9), (14, -8, 9), (0, 14, 8),
                          (-12, 10, 6), (12, 10, 6)]:
            draw.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                         fill=(255, 170, 40))
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 230, 140))
    elif kind == "virus":
        draw.rectangle([x0, y0, x1, y1], fill=(120, 30, 40))
        for dx, dy in [(0, 0), (-16, -10), (16, -10), (-14, 12), (14, 12)]:
            draw.ellipse([cx + dx - 7, cy + dy - 7, cx + dx + 7, cy + dy + 7],
                         fill=(200, 60, 70))
    elif kind == "village":
        draw.rectangle([x0, y0, x1, y1], fill=(190, 160, 110))
        for hx in (cx - 26, cx + 2):
            draw.polygon([(hx, cy + 2), (hx + 12, cy - 16), (hx + 24, cy + 2)],
                         fill=(120, 70, 40))
            draw.rectangle([hx + 3, cy + 2, hx + 21, cy + 16], fill=(240, 220, 180))
    elif kind == "fire":
        draw.rectangle([x0, y0, x1, y1], fill=(52, 44, 40))
        draw.polygon([(cx - 24, y1 - 6), (cx - 24, cy), (cx + 24, cy),
                      (cx + 24, y1 - 6)], fill=(30, 26, 24))
        draw.polygon([(cx - 10, cy + 4), (cx, cy - 18), (cx + 10, cy + 4)],
                     fill=(255, 140, 30))
        draw.polygon([(cx - 5, cy + 4), (cx, cy - 8), (cx + 5, cy + 4)],
                     fill=(255, 220, 90))
    elif kind == "boat":
        draw.rectangle([x0, y0, x1, y1], fill=(28, 90, 130))
        draw.polygon([(cx - 26, cy - 2), (cx + 26, cy - 2), (cx + 16, cy + 12),
                      (cx - 16, cy + 12)], fill=(240, 230, 210))
        draw.line([(cx, cy - 2), (cx, cy - 22)], fill=(60, 50, 40), width=2)
        draw.polygon([(cx, cy - 22), (cx + 18, cy - 10), (cx, cy - 10)],
                     fill=(255, 255, 255))
        for wy in (y1 - 12, y1 - 6):
            draw.line([(x0 + 6, wy), (x1 - 6, wy)], fill=(180, 220, 240), width=2)
    elif kind == "asteroid":
        draw.rectangle([x0, y0, x1, y1], fill=(16, 20, 40))
        for sx, sy in [(x0 + 12, y0 + 10), (x1 - 16, y0 + 14), (x0 + 20, y1 - 12),
                       (x1 - 12, y1 - 16)]:
            draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 220))
        draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(150, 130, 110))
        draw.ellipse([cx - 8, cy - 4, cx - 2, cy + 2], fill=(110, 95, 80))
        draw.ellipse([cx + 6, cy + 4, cx + 11, cy + 9], fill=(110, 95, 80))
        draw.line([(cx + 16, cy - 16), (cx + 30, cy - 30)], fill=(255, 200, 90), width=2)
    elif kind == "pill":
        draw.rectangle([x0, y0, x1, y1], fill=(240, 240, 235))
        draw.ellipse([cx - 18, cy - 10, cx + 18, cy + 10], fill=(200, 40, 55))
        draw.ellipse([cx - 18, cy - 10, cx, cy + 10], fill=(255, 255, 255))
        draw.line([(cx - 18, cy - 10), (cx + 18, cy + 10)], fill=(200, 40, 55), width=1)
    elif kind == "chip":
        draw.rectangle([x0, y0, x1, y1], fill=(24, 60, 90))
        draw.rectangle([cx - 16, cy - 16, cx + 16, cy + 16], fill=(60, 130, 170),
                       outline=(220, 220, 220), width=2)
        for i in (-8, 0, 8):
            draw.line([(cx + i, y0 + 4), (cx + i, cy - 16)], fill=(200, 200, 200), width=2)
            draw.line([(cx + i, cy + 16), (cx + i, y1 - 4)], fill=(200, 200, 200), width=2)
    elif kind == "doc":
        draw.rectangle([x0, y0, x1, y1], fill=(235, 230, 215))
        draw.rectangle([cx - 16, cy - 22, cx + 16, cy + 22], fill=(255, 255, 255),
                       outline=(120, 110, 95))
        for ly in range(cy - 14, cy + 18, 8):
            draw.line([(cx - 11, ly), (cx + 11, ly)], fill=(90, 86, 76), width=2)
        draw.text((cx + 20, cy + 8), "!", font=SANS_B(16), fill=RED)
    else:  # flag
        draw.rectangle([x0, y0, x1, y1], fill=(30, 90, 50))
        draw.line([(cx - 22, y0 + 8), (cx - 22, y1 - 8)], fill=(240, 240, 240), width=2)
        draw.polygon([(cx - 22, y0 + 8), (cx + 18, y0 + 14), (cx - 22, y0 + 22)],
                     fill=(255, 255, 255))
        for i in range(4):
            draw.line([(x0 + 8, y1 - 10 - i * 5), (x1 - 8, y1 - 10 - i * 5)],
                      fill=(255, 255, 255), width=2)




# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 20  # margin
    X1 = W - M

    # paper grain (deterministic pseudo-noise from a fixed pattern)
    px = img.load()
    for yy in range(0, H, 3):
        for xx in range(0, W, 3):
            v = ((xx * 2654435761 + yy * 40503) >> 16) & 7
            if v == 0:
                px[xx, yy] = (238, 233, 218)
            elif v == 1:
                px[xx, yy] = (242, 237, 224)

    # ---- masthead
    rule(d, M, 10, X1, INK, 4)
    d.text((M, 18), "THE SATURDAY FILE", font=SERIF_B(28), fill=INK)
    d.text((M + 348, 25), "THE WORLD IN ONE DAY", font=SANS_B(13), fill=RED)
    d.text((X1 - 232, 25), "$100 IN PRIZES \u00b7 TOP 50 PAID", font=SANS_B(12), fill=INK)
    d.text((M, 52), "Saturday 5 December 2026", font=SERIF_B(52), fill=NAVY)
    y = 112
    rule(d, M, y, X1, RED, 3)
    y += 6
    d.text((M, y), "33 DATED STORIES  \u00b7  SIX CONTINENTS  \u00b7  EVERY STORY FIRST "
           "REPORTED ON THIS DAY", font=SANS_B(12), fill=INK)
    y += 19
    rule(d, M, y, X1, INK, 2)

    # ---- stat strip (6 boxes)
    y += 7
    bw = (X1 - M - 5 * 6) // 6
    for i, (num, lab) in enumerate(STATS):
        bx = M + i * (bw + 6)
        d.rectangle([bx, y, bx + bw, y + 40], outline=GREY, width=1)
        d.text((bx + 6, y + 2), num, font=SERIF_B(19), fill=RED)
        para(d, (bx + 6, y + 24), lab, SANS(9), bw - 10, fill=GREY, leading=10)
    y += 47

    # ---- LEAD: Bitcoin crash + chart
    lead_y = y
    d.rectangle([M, lead_y, X1, lead_y + 148], outline=INK, width=2)
    d.rectangle([M, lead_y, X1, lead_y + 26], fill=NAVY)
    d.text((M + 8, lead_y + 4), "LEAD  \u00b7  MARKETS  \u00b7  THE CRASH",
           font=SANS_B(12), fill=(255, 255, 255))
    d.text((X1 - 250, lead_y + 4), "WORST WEEK SINCE 2022", font=SANS_B(12),
           fill=(255, 210, 110))
    ly = lead_y + 32
    d.text((M + 8, ly), "Bitcoin crashes to $41,399", font=SERIF_B(29), fill=INK)
    para(d, (M + 8, ly + 36),
         "The world's largest cryptocurrency fell 13.8% on Saturday to its "
         "lowest since January 2024, after a quantum-cryptography scare "
         "and a tech rout wiped out about $4bn of leveraged bets in a day.",
         SERIF(13), 470, leading=17)
    para(d, (M + 8, ly + 90),
         "Fear & Greed: 9, extreme fear. OpenAI and Anthropic issued a "
         "joint statement on Saturday calming the cryptography fears.",
         SANS(10), 470, fill=GREY, leading=13)
    draw_chart(d, (M + 496, lead_y + 30, X1 - 8, lead_y + 144))
    y = lead_y + 155

    # ---- lead row: Ukraine + Fort Hood
    colw = (X1 - M - 12) // 2
    for i, (tagline, head, deck, why, src, scene) in enumerate([
        ("UKRAINE \u00b7 WAR", "Russia's overnight barrage kills 12",
         "123 drones and 25 cruise missiles hit overnight; four die in "
         "Kyiv and Kaniv, and a key dam at Kharkiv is damaged.",
         "WHY IT MATTERS: Deadliest night in weeks; EU urges a talks date.",
         "Reuters \u00b7 Kyiv Independent", "ukraine"),
        ("UNITED STATES \u00b7 JUSTICE", "Fort Hood shooter executed by firing squad",
         "Nidal Hasan is put to death at 1 p.m. CST after the Supreme "
         "Court refuses a second stay \u2014 the US military's first "
         "execution in more than six decades.",
         "WHY IT MATTERS: 65 years since the last one; 2009 attack killed 13.",
         "SCOTUS \u00b7 AP \u00b7 Guardian", "forthood"),
    ]):
        bx = M + i * (colw + 12)
        d.rectangle([bx, y, bx + colw, y + 132], outline=INK, width=1)
        tag(d, bx + 8, y + 6, tagline)
        lines = wrap(d, head, SERIF_B(18), colw - 16)
        yy = y + 22
        for ln in lines[:2]:
            d.text((bx + 8, yy), ln, font=SERIF_B(18), fill=INK)
            yy += 21
        hy = yy + 2
        if scene == "ukraine":
            draw_ukraine(d, (bx + 8, hy, bx + colw - 8, hy + 34))
        else:
            draw_forthood(d, (bx + 8, hy, bx + colw - 8, hy + 34))
        ty = hy + 38
        para(d, (bx + 8, ty), deck, SERIF(11), colw - 16, leading=13)
        d.text((bx + 8, y + 112), why, font=SANS_B(9), fill=RED)
        d.text((bx + 8, y + 122), src, font=SANS(9), fill=GREY)
    y += 139

    # ---- world map + pins legend
    map_y = y
    d.rectangle([M, map_y, X1, map_y + 104], outline=INK, width=1)
    d.rectangle([M, map_y, X1, map_y + 20], fill=NAVY)
    d.text((M + 8, map_y + 3), "WHERE IT HAPPENED  \u00b7  PINS 1\u201312",
           font=SANS_B(11), fill=(255, 255, 255))
    d.text((X1 - 260, map_y + 3), "STYLISED MAP \u2014 COASTLINES APPROXIMATE",
           font=SANS(10), fill=(200, 210, 230))
    mx0, my0, mx1, my1 = M + 8, map_y + 26, M + 600, map_y + 98
    d.rectangle([mx0, my0, mx1, my1], fill=(218, 232, 238))
    # graticule
    for lon in range(-150, 181, 30):
        gx = (lon + 180) / 360 * (mx1 - mx0) + mx0
        d.line([(gx, my0), (gx, my1)], fill=(196, 214, 224), width=1)
    for lat in (-60, -30, 0, 30, 60):
        gy = (90 - lat) / 180 * (my1 - my0) + my0
        d.line([(mx0, gy), (mx1, gy)], fill=(196, 214, 224), width=1)
    for pts in CONTINENTS.values():
        poly = [((lon + 180) / 360 * (mx1 - mx0) + mx0,
                 (90 - lat) / 180 * (my1 - my0) + my0) for lon, lat in pts]
        d.polygon(poly, fill=(168, 196, 140), outline=(110, 140, 100))
    for num, lab, lon, lat in PINS:
        px = (lon + 180) / 360 * (mx1 - mx0) + mx0
        py = (90 - lat) / 180 * (my1 - my0) + my0
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=2)
        d.text((px - 3, py - 6), str(num), font=SANS_B(9), fill=(255, 255, 255))
    lx = M + 612
    for i, (num, lab, _, _) in enumerate(PINS):
        col = 0 if i < 6 else 1
        xx = lx + col * 190
        yy = map_y + 26 + (i % 6) * 13
        d.ellipse([xx, yy, xx + 12, yy + 12], fill=RED)
        d.text((xx + 2, yy + 1), str(num), font=SANS_B(9), fill=(255, 255, 255))
        d.text((xx + 16, yy + 1), lab, font=SANS(10), fill=INK)
    y = map_y + 111

    # ---- UTC timeline
    d.rectangle([M, y, X1, y + 28], fill=(26, 26, 26))
    d.text((M + 8, y + 7), "THE DAY IN UTC", font=SANS_B(12), fill=(255, 210, 110))
    tx = M + 130
    step = (X1 - tx - 8) // len(TIMELINE)
    for i, (t, ev) in enumerate(TIMELINE):
        cx = tx + i * step
        d.text((cx, y + 1), t, font=SANS_B(10), fill=(255, 255, 255))
        d.text((cx, y + 14), ev, font=SANS(9), fill=(210, 210, 210))
        if i:
            d.line([(cx - 4, y + 5), (cx - 4, y + 23)], fill=(120, 120, 120), width=1)
    y += 35

    # ---- story grid: 3 cols x 3 rows
    gw = (X1 - M - 2 * 10) // 3
    gh = 62
    for r in range(3):
        for c in range(3):
            idx = r * 3 + c
            tagline, head, deck, src, kind = GRID[idx]
            gx = M + c * (gw + 10)
            gy = y + r * (gh + 5)
            d.rectangle([gx, gy, gx + gw, gy + gh], outline=GREY, width=1)
            draw_icon(d, (gx + 4, gy + 4, gx + 58, gy + gh - 4), kind)
            tx0 = gx + 64
            d.text((tx0, gy + 3), tagline, font=SANS_B(8), fill=RED)
            hy2 = para(d, (tx0, gy + 14), head, SERIF_B(11), gw - 70, leading=13)
            deck_lines = wrap(d, deck, SANS(9), gw - 70)[:2]
            dy = hy2
            for ln in deck_lines:
                d.text((tx0, dy), ln, font=SANS(9), fill=(60, 58, 52))
                dy += 11
            d.text((tx0, gy + gh - 11), src, font=SANS(8), fill=GREY)
    y += 3 * (gh + 5)

    # ---- also on Saturday: 21 one-liners, 3 cols x 7 rows
    y += 2
    d.rectangle([M, y, X1, y + 20], fill=RED)
    d.text((M + 8, y + 3), "ALSO ON SATURDAY 5 DECEMBER \u2014 21 MORE",
           font=SANS_B(11), fill=(255, 255, 255))
    y += 24
    aw = (X1 - M - 2 * 12) // 3
    for i, (k, txt) in enumerate(ALSO):
        col, row = i % 3, i // 3
        ax = M + col * (aw + 12)
        ay = y + row * 12
        d.text((ax, ay), k, font=SANS_B(9), fill=RED)
        d.text((ax + 62, ay), txt, font=SANS(9), fill=INK)
    y += 7 * 12 + 5

    # ---- footer: date check + sources
    rule(d, M, y, X1, INK, 2)
    y += 5
    y = para(d, (M, y),
             "DATE CHECK: every story above was first reported on Saturday 5 "
             "December 2026. Left out because they belong to Friday 4 Dec: "
             "Bolton's six-month sentence, the F-16 crash off Hormuz, the US "
             "jobs report (\u22126,000), the Mercosur clash. Gaza floods and "
             "the Nepal toll are 3 Dec.",
             SANS_B(10), X1 - M, fill=RED, leading=13)
    y += 3
    y = para(d, (M, y),
             "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CoinDesk \u00b7 CoinGlass \u00b7 "
             "Africa CDC \u00b7 CNSA \u00b7 Global Fund \u00b7 SEC \u00b7 F1. "
             "Claims are labelled as claims. Original editorial vector art \u2014 "
             "no photographs. All 33 items dated Sat 5 Dec 2026, any time zone.",
             SANS(9), X1 - M, fill=GREY, leading=12)
    return img


if __name__ == "__main__":
    out = os.environ.get("OUT", "entry.png")
    page = build()
    page.save(out, optimize=True)
    print(out, page.size, os.path.getsize(out), "bytes")
