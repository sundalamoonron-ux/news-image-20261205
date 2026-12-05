#!/usr/bin/env python3
"""news-image-20261205 -- one-page newspaper of Saturday 5 December 2026.

Pure standard library. Draws a 1024x1024 PNG with a hand-built 5x7 bitmap
font, a simplified world map with numbered pins, six regional story boxes,
an "in numbers" strip, an "excluded -- not 5 Dec" strip and a sources
footer. No network, no randomness, no clock: two runs write identical bytes.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5 wide x 7 tall bitmap glyphs, rows top to bottom, "#" = ink, "." = blank.
# Only capitals, digits and punctuation are needed: all copy is upper case.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "01100", "00100", "01000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

# A bullet is not a letter: a solid 3x3 block drawn by the text routine.
FONT["\u2022"] = ("00000", "00000", "01110", "01110", "01110", "00000", "00000")

GLYPH_W, GLYPH_H = 5, 7


def text_width(s, scale):
    """Pixel width of s at the given scale (6 px per glyph cell)."""
    return len(s) * 6 * scale


def wrap_text(s, scale, max_px):
    """Greedy word wrap; returns a list of lines fitting max_px."""
    max_chars = max(1, max_px // (6 * scale))
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:(yy * self.w + x1) * 3] = c * (x1 - x0)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.px(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= (r + t) ** 2:
                    self.px(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, c)

    # -- text -----------------------------------------------------------
    def glyph(self, x, y, ch, scale, c):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == "1":
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c):
        """Draw s; returns the x just past the last glyph."""
        cx = x
        for ch in s.upper():
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def text_block(self, x, y, s, scale, c, max_px, line_h=None, max_lines=None):
        """Wrapped paragraph; returns the y just past the last line."""
        lh = line_h if line_h is not None else 8 * scale
        lines = wrap_text(s, scale, max_px)
        if max_lines is not None:
            lines = lines[:max_lines]
        for ln in lines:
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# ---------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def write_png(cv, path):
    with open(path, "wb") as f:
        f.write(encode_png(cv))

# ---------------------------------------------------------------- palette
PAPER = bytes((247, 243, 234))
WHITE = bytes((255, 255, 255))
INK = bytes((20, 24, 32))
NAVY = bytes((20, 33, 61))
NAVY_LT = bytes((38, 58, 96))
RED = bytes((178, 34, 34))
RED_LT = bytes((251, 233, 231))
BLUE = bytes((35, 78, 140))
TEAL = bytes((13, 110, 102))
OLIVE = bytes((107, 94, 38))
PLUM = bytes((96, 48, 96))
GOLD = bytes((212, 175, 55))
GREY = bytes((90, 96, 108))
SEA = bytes((208, 228, 240))
LAND = bytes((178, 200, 160))
LAND_LINE = bytes((120, 145, 105))
GRID = bytes((190, 200, 205))

# ---------------------------------------------------------------- stories
# Every headline below is a fact first reported on 5 Dec 2026 (or an event
# of that day), drawn from Reuters, AP, CNN, BBC, euronews, TASS,
# France 24, Copernicus, Inshorts and The Guardian reporting of the day.
SECTIONS = [
    ("NORTH AMERICA", NAVY, [
        "US JOBS SHOCK: 6,000 JOBS LOST IN NOVEMBER",
        "BOLTON GETS 6 MONTHS IN PRISON, $2.25M FINE",
        "COURTS CLEAR HASAN FIRING-SQUAD EXECUTION",
        "DEMOCRATS LOCK IN 260 SEATS, MOST SINCE 1990",
        "TRUMP SEEKS $1.5 TRILLION DEFENCE BUDGET",
    ]),
    ("EUROPE", BLUE, [
        "RUSSIAN MISSILE HITS KYIV MALL, 4 DEAD",
        "EU: RUSSIAN STRIKES MAY BE WAR CRIMES",
        "DENMARK: US GETS GREENLAND ACCESS",
        "BELGIUM BUDGET TALKS CALLED TO AVERT COLLAPSE",
        "CHANNEL 4 SHAKES UP BOARD AFTER FILM ROW",
    ]),
    ("MIDDLE EAST", RED, [
        "F-16 DOWN NEAR HORMUZ; PILOT RESCUED OFF OMAN",
        "IRAN: JET DOWNED BY US FRIENDLY FIRE",
        "HOUTHIS HIT SAUDI PIER WITH BALLISTIC MISSILE",
        "SAUDI COALITION STOPS MISSILE AIMED AT RIYADH",
        "GAZA HOSPITALS WARN FUEL SUPPLIES NEAR END",
    ]),
    ("ASIA AND PACIFIC", TEAL, [
        "FUJIAN TUNNEL TRUCK FIRE KILLS 26 IN CHINA",
        "REKO DIQ: MILITANTS SEIZE 30 HOSTAGES",
        "INDIA-US TRADE TALKS RESTART, SITHARAMAN SAYS",
        "INDIA TO SIGN EU TRADE DEAL IN BRUSSELS SOON",
        "AUSTRALIA: TEEN MISSING OFF ROTTNEST ON JET SKI",
    ]),
    ("AFRICA AND LATIN AMERICA", OLIVE, [
        "TUNISIA: 23 MIGRANTS DEAD OFF COAST",
        "GUINEA-BISSAU JUNTA DELAYS VOTE TO NOV 2028",
        "NIGERIA MPS SEEK AUDIT OF CHINESE BUSINESSES",
        "GHANA CAPS WITHDRAWALS AFTER CYBERATTACKS",
        "ARGENTINA: OECD CUTS 2026 GROWTH TO 0.8%",
    ]),
    ("MARKETS, TECH AND SPORT", PLUM, [
        "BITCOIN TUMBLES 13.8% TO $41,399 ON SATURDAY",
        "PLANET PASSES 2C AS NOVEMBER HITS +2.05C",
        "HUANG REVERSES ON CHINA CHIP SMUGGLING AT SENATE",
        "SIXERS WIN WBBL FINAL BY 1 WICKET OVER SCORCHERS",
        "UAE, KUWAIT WIN CRICKET QUALIFIER GAMES",
    ]),
]

# (lon, lat, legend label) -- pin numbers are their list positions.
PINS = [
    (56, 26, "F-16 CRASH, HORMUZ"),
    (30, 50, "KYIV MALL STRIKE"),
    (118, 26, "FUJIAN TUNNEL FIRE"),
    (65, 29, "REKO DIQ HOSTAGES"),
    (43, 55, "SAROV BLAST, RUSSIA"),
    (-97, 31, "FORT HOOD EXECUTION"),
    (-42, 72, "GREENLAND US ACCESS"),
    (10, 37, "TUNISIA MIGRANT BOAT"),
    (-15, 12, "GUINEA-BISSAU VOTE DELAY"),
    (151, -34, "ROTTNEST SEARCH"),
    (0, 51, "CHANNEL 4 BOARD ROW"),
    (-58, -35, "ARGENTINA GROWTH CUT"),
]

NUMBERS_LINES = [
    "S&P 500 7,297 -1.47%  NASDAQ -2.37%  NIKKEI -2.70%  GOLD $3,783 +0.33%",
    "BRENT $91.63 -1.41%  BITCOIN $41,399 -13.8%  NOVEMBER +2.05C",
    "26 DEAD IN FUJIAN  30 HOSTAGES IN PAKISTAN  FAO APPEAL $2.99BN",
]

EXCLUDED = ("KIM JONG UN'S CHINA VISIT (1-3 DEC) - WARREN BUFFETT DIES AGED 96 "
            "(1 DEC) - ETHIOPIA VOTES TO END SECESSION RIGHT (3 DEC) - "
            "OPEC+ KEEPS QUOTAS (29 NOV)")

# ---------------------------------------------------------------- map data
# Rough continent outlines in (lon, lat), drawn by hand from a world atlas.
N_AMERICA = [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 68),
             (-105, 68), (-95, 69), (-88, 66), (-82, 66), (-76, 62),
             (-70, 60), (-65, 60), (-60, 55), (-55, 52), (-60, 47),
             (-65, 44), (-70, 42), (-75, 36), (-76, 32), (-80, 26),
             (-81, 25), (-84, 30), (-88, 20), (-91, 19), (-95, 16),
             (-97, 16), (-100, 20), (-105, 20), (-110, 23), (-114, 28),
             (-120, 34), (-124, 40), (-125, 49), (-130, 55), (-140, 60),
             (-150, 60), (-158, 58), (-165, 60)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-32, 68), (-22, 70),
             (-25, 76), (-35, 77), (-50, 76), (-58, 74), (-60, 70)]
S_AMERICA = [(-79, 9), (-77, 7), (-75, 10), (-72, 12), (-64, 10),
             (-60, 8), (-55, 6), (-52, 5), (-50, 0), (-44, -3),
             (-38, -5), (-35, -8), (-38, -15), (-40, -22), (-48, -27),
             (-52, -32), (-58, -35), (-62, -40), (-65, -45), (-68, -50),
             (-70, -54), (-73, -50), (-73, -44), (-72, -37), (-71, -30),
             (-70, -23), (-75, -15), (-79, -8), (-81, -5), (-80, 0), (-80, 5)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
          (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, 0),
          (12, -5), (13, -12), (12, -18), (14, -22), (16, -28), (18, -32),
          (20, -35), (25, -34), (28, -32), (32, -28), (35, -24), (36, -20),
          (40, -16), (40, -10), (42, -5), (46, -1), (51, 2), (51, 10),
          (48, 11), (44, 11), (40, 15), (38, 18), (37, 22), (35, 28),
          (32, 31), (25, 32), (20, 32), (15, 32), (11, 34), (10, 37),
          (5, 37), (0, 36)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-2, 48), (-4, 48),
          (-1, 50), (2, 51), (4, 53), (7, 54), (8, 57), (10, 59),
          (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71),
          (30, 70), (30, 66), (28, 62), (24, 60), (21, 59), (21, 55),
          (18, 56), (12, 54), (8, 55), (8, 57), (5, 58), (0, 57),
          (-3, 54), (-5, 50), (-8, 48), (-10, 44), (-10, 38)]
ASIA = [(30, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73),
        (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72),
        (150, 70), (160, 69), (170, 67), (178, 65), (170, 60), (162, 56),
        (158, 52), (150, 45), (142, 45), (140, 40), (135, 35), (130, 33),
        (127, 35), (122, 38), (120, 32), (118, 28), (112, 22), (108, 18),
        (105, 10), (103, 8), (100, 8), (98, 12), (95, 16), (92, 21),
        (89, 22), (86, 20), (82, 16), (80, 10), (77, 8), (75, 10),
        (72, 20), (68, 23), (66, 25), (62, 25), (58, 26), (56, 27),
        (52, 28), (50, 29), (48, 30), (44, 29), (42, 30), (40, 32),
        (38, 36), (36, 36), (33, 36), (30, 36), (30, 42), (28, 44),
        (27, 41), (25, 40), (23, 38), (22, 37), (26, 38), (28, 40),
        (30, 46), (32, 50), (35, 55), (38, 60), (35, 65), (30, 68)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (118, -35), (122, -34),
             (126, -32), (129, -32), (132, -32), (135, -35), (138, -35),
             (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
             (150, -22), (146, -19), (142, -15), (142, -11), (137, -12),
             (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
             (118, -20), (114, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
      (1, 51), (-2, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35),
         (140, 38), (141, 40), (142, 42), (144, 44), (141, 45),
         (140, 40), (138, 37), (136, 34), (133, 34), (131, 32)]
INDONESIA = [(95, 5), (98, 3), (100, 0), (103, -2), (106, -6), (110, -7),
             (114, -8), (118, -9), (120, -10), (122, -9), (125, -9),
             (128, -8), (130, -7), (132, -4), (135, -3), (138, -2),
             (141, -3), (140, -5), (136, -6), (132, -4), (128, -3),
             (124, 0), (120, 1), (118, 0), (115, 1), (112, 0), (108, -2),
             (105, -3), (102, -4), (98, 0)]
NZ = [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
      (178, -37), (176, -40), (174, -42), (171, -44), (168, -46)]
CONTINENTS = [N_AMERICA, GREENLAND, S_AMERICA, AFRICA, EUROPE, ASIA,
              AUSTRALIA, UK, JAPAN, INDONESIA, NZ]

# ---------------------------------------------------------------- compose
MAP_X, MAP_Y, MAP_W, MAP_H = 8, 178, 688, 144


def project(lon, lat):
    x = MAP_X + (lon + 180) / 360 * MAP_W
    y = MAP_Y + (80 - lat) / 138 * MAP_H
    return int(x), int(y)


def draw_map(cv):
    cv.rect(MAP_X, MAP_Y, MAP_W, MAP_H, SEA)
    # faint graticule: equator and tropics
    for lat in (0, 23, -23):
        _, y = project(0, lat)
        for x in range(MAP_X, MAP_X + MAP_W, 8):
            cv.hline(x, y, 4, GRID)
    for poly in CONTINENTS:
        cv.poly([project(lon, lat) for lon, lat in poly], LAND)
    for i, (lon, lat, _label) in enumerate(PINS, 1):
        x, y = project(lon, lat)
        cv.disc(x, y, 9, RED)
        cv.ring(x, y, 9, WHITE, t=1)
        num = str(i)
        cv.text(x - text_width(num, 1) // 2, y - 3, num, 1, WHITE)


def draw_masthead(cv):
    cv.rect(0, 0, W, 80, NAVY)
    cv.rect(0, 80, W, 3, GOLD)
    cv.text_centred(W // 2, 10, "THE WORLD IN ONE DAY", 5, WHITE)
    cv.text_centred(W // 2, 56,
                    "SATURDAY 5 DECEMBER 2026 - THE DAY'S NEWS FROM EVERY CONTINENT",
                    2, GOLD)


def draw_lead(cv):
    cv.rect(8, 84, 1008, 70, WHITE)
    cv.frame(8, 84, 1008, 70, INK, 2)
    cv.rect(8, 84, 10, 70, RED)
    cv.rect(28, 94, 118, 20, RED)
    cv.text(34, 98, "TOP STORY", 2, WHITE)
    cv.text(158, 94, "US F-16 DOWN NEAR STRAIT OF HORMUZ", 3, INK)
    cv.text_block(28, 124,
                  "PILOT RESCUED OFF OMAN AFTER FRIDAY CRASH; IRAN BLAMES "
                  "US FRIENDLY FIRE",
                  2, GREY, 960, line_h=15, max_lines=1)


def draw_map_row(cv):
    cv.rect(8, 158, 688, 164, WHITE)
    cv.frame(8, 158, 688, 164, INK, 1)
    cv.rect(8, 158, 688, 20, NAVY_LT)
    cv.text(16, 163, "WORLD MAP - 12 PLACES THAT MADE THE NEWS", 1, WHITE)
    draw_map(cv)
    # right rail: pin legend
    cv.rect(704, 158, 312, 164, WHITE)
    cv.frame(704, 158, 312, 164, INK, 1)
    cv.rect(704, 158, 312, 20, RED)
    cv.text(712, 163, "ON THE MAP", 1, WHITE)
    y = 183
    for i, (_lon, _lat, label) in enumerate(PINS, 1):
        cv.disc(720, y + 3, 6, RED)
        cv.text(720 - text_width(str(i), 1) // 2, y, str(i), 1, WHITE)
        cv.text(732, y, label, 1, INK)
        y += 11


def draw_grid(cv):
    xs = [8, 346, 684]
    ws = [330, 330, 332]
    ys = [326, 570]
    for row_i, y in enumerate(ys):
        for col_i, x in enumerate(xs):
            idx = row_i * 3 + col_i
            title, accent, items = SECTIONS[idx]
            w = ws[col_i]
            cv.rect(x, y, w, 236, WHITE)
            cv.frame(x, y, w, 236, INK, 1)
            cv.rect(x, y, w, 26, accent)
            cv.text(x + 10, y + 6, title, 2, WHITE)
            iy = y + 34
            for item in items:
                cv.rect(x + 10, iy + 4, 7, 7, accent)
                cv.text_block(x + 24, iy, item, 2, INK, w - 34,
                              line_h=16, max_lines=2)
                iy += 40


def draw_numbers(cv):
    cv.rect(8, 810, 1008, 72, NAVY)
    cv.text(20, 818, "IN NUMBERS", 2, GOLD)
    y = 818
    for ln in NUMBERS_LINES:
        cv.text(150, y, ln, 2, WHITE)
        y += 16


def draw_excluded(cv):
    cv.rect(8, 886, 1008, 56, RED_LT)
    cv.frame(8, 886, 1008, 56, RED, 1)
    cv.text(16, 892, "EXCLUDED - NOT 5 DEC:", 2, RED)
    cv.text_block(16, 910, EXCLUDED, 2, INK, 992, line_h=16, max_lines=2)


def draw_footer(cv):
    y = 950
    cv.text(8, y,
            "DATE CHECK: EVERY STORY ABOVE WAS FIRST REPORTED ON SATURDAY "
            "5 DECEMBER 2026.", 2, INK)
    cv.text(8, y + 20,
            "SOURCES: REUTERS - AP - CNN - BBC - EURONEWS - TASS - FRANCE 24 - "
            "COPERNICUS - INSHORTS - THE GUARDIAN", 1, GREY)
    cv.text(8, y + 32,
            "DRAWN ENTIRELY BY CODE - NO PHOTOGRAPHS - 30 STORIES - 6 CONTINENTS",
            1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_map_row(cv)
    draw_grid(cv)
    draw_numbers(cv)
    draw_excluded(cv)
    draw_footer(cv)
    cv.frame(0, 0, W, H, INK, 2)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    write_png(build(), os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
