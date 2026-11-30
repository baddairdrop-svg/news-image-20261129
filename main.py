"""THE WORLD IN ONE DAY - Sunday 29 November 2026.

Championship rebuild from a blank canvas: dominant date headline,
large editorial type, big procedural illustrations, dense but
ordered layout. Square 1024x1024. Pure Python 3 standard library.
All type is set from DejaVu glyph bitmaps in glyphs.py; all
illustrations are original procedural drawings in scenes_champ.py.
Output is byte-identical across runs.
"""
import base64
import os
import struct
import zlib

import glyphs
from scenes_champ import SCENES, THUMBS, draw_world_map

SS = 2                      # supersample factor
W = H = 1024
CW = CH = W * SS

IVORY = (246, 241, 229)
PAPER = (252, 248, 240)
INK = (24, 26, 34)
NAVY = (16, 22, 42)
NAVY2 = (34, 46, 80)
CRIMSON = (178, 30, 42)
GOLD = (176, 141, 38)
MUTED = (92, 96, 110)
FAINT = (214, 206, 188)
CARD = (255, 253, 248)
GREEN = (38, 122, 74)
AMBER = (176, 116, 18)
BLUE = (36, 84, 150)
PURPLE = (104, 62, 140)

STATUS_COLOR = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "REPORTED": AMBER,
    "CLAIM": PURPLE,
}

REGION_COLOR = {
    "N. AMERICA": (52, 96, 164),
    "S. AMERICA": (36, 140, 96),
    "EUROPE": (58, 72, 160),
    "MID-EAST": (196, 124, 36),
    "AFRICA": (150, 84, 40),
    "S. ASIA": (190, 64, 80),
    "SE ASIA": (30, 150, 140),
    "E. ASIA": (170, 40, 60),
    "OCEANIA": (60, 130, 190),
    "SPACE": (90, 70, 160),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(rgb)

    def blend(self, x, y, rgb, a):
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            i = (y * self.w + x) * 3
            if a >= 255:
                self.px[i:i + 3] = bytes(rgb)
            else:
                ia = 255 - a
                self.px[i] = (rgb[0] * a + self.px[i] * ia) // 255
                self.px[i + 1] = (rgb[1] * a + self.px[i + 1] * ia) // 255
                self.px[i + 2] = (rgb[2] * a + self.px[i + 2] * ia) // 255

    def rect(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(rgb) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def vgrad(self, x, y, w, h, top, bottom):
        for j in range(h):
            t = j / max(1, h - 1)
            rgb = tuple(int(top[k] + (bottom[k] - top[k]) * t)
                        for k in range(3))
            self.rect(x, y + j, w, 1, rgb)

    def hgrad(self, x, y, w, h, left, right):
        for j in range(w):
            t = j / max(1, w - 1)
            rgb = tuple(int(left[k] + (right[k] - left[k]) * t)
                        for k in range(3))
            self.rect(x + j, y, 1, h, rgb)

    def line(self, x0, y0, x1, y1, rgb, thick=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            for oy in range(thick):
                for ox in range(thick):
                    self._set(x + ox, y + oy, rgb)

    def circle(self, cx, cy, r, rgb, alpha=255):
        for yy in range(cy - r, cy + r + 1):
            d = r * r - (yy - cy) ** 2
            if d < 0:
                continue
            half = int(d ** 0.5)
            for xx in range(cx - half, cx + half + 1):
                self.blend(xx, yy, rgb, alpha)

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=255):
        for yy in range(cy - ry, cy + ry + 1):
            t = (yy - cy) / max(1, ry)
            d = 1 - t * t
            if d < 0:
                continue
            half = int(rx * d ** 0.5)
            for xx in range(cx - half, cx + half + 1):
                self.blend(xx, yy, rgb, alpha)

    def poly(self, pts, rgb, alpha=255):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if min(y0, y1) <= yy < max(y0, y1):
                    xs.append(x0 + (yy - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for xx in range(xs[i], xs[i + 1] + 1):
                    self.blend(xx, yy, rgb, alpha)

    def frame(self, x, y, w, h, rgb, thick=2):
        self.rect(x, y, w, thick, rgb)
        self.rect(x, y + h - thick, w, thick, rgb)
        self.rect(x, y, thick, h, rgb)
        self.rect(x + w - thick, y, thick, h, rgb)

    def downsample(self):
        out = Canvas(W, H, IVORY)
        src = self.px
        for y in range(H):
            for x in range(W):
                r = g = b = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * self.w + x * SS) * 3
                    for dx in range(SS):
                        i = base + dx * 3
                        r += src[i]
                        g += src[i + 1]
                        b += src[i + 2]
                n = SS * SS
                o = (y * W + x) * 3
                out.px[o] = r // n
                out.px[o + 1] = g // n
                out.px[o + 2] = b // n
        return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------------- text engine (DejaVu glyph bitmaps) ----------------

_EM = {"SERIF": 96, "SERIFR": 96, "SANS": 48, "SANSB": 48}
_cache = {}


def _glyph(face_name, ch):
    key = (face_name, ch)
    if key in _cache:
        return _cache[key]
    face = getattr(glyphs, face_name)
    g = face[2].get(ch) or face[2].get("?")
    adv, ix, iy, w, h, code = g
    alpha = []
    if code and w and h:
        packed = zlib.decompress(base64.b85decode(code.encode("ascii")))
        for i in range(w * h):
            byte = packed[i // 2]
            alpha.append((byte >> 4) * 17 if i % 2 == 0
                         else (byte & 15) * 17)
    out = (adv, ix, iy, w, h, alpha)
    _cache[key] = out
    return out


def text_width(s, face_name, size):
    scale = size / _EM[face_name]
    return sum(_glyph(face_name, ch)[0] for ch in s) * scale


def draw_text(cv, x, y, s, face_name, size, rgb, tracking=0.0):
    """Draw text with top-left at (x, y) in design coords (1024-space).

    y is the ascender line. Returns the x just past the text.
    """
    scale = size * SS / _EM[face_name]
    pen = x * SS
    top = y * SS
    for ch in s:
        adv, ix, iy, w, h, alpha = _glyph(face_name, ch)
        if w and h:
            gx = int(pen + ix * scale)
            gy = int(top + iy * scale)
            gw = max(1, int(w * scale))
            gh = max(1, int(h * scale))
            for j in range(gh):
                sy = min(h - 1, int(j / scale))
                for i in range(gw):
                    sx = min(w - 1, int(i / scale))
                    a = alpha[sy * w + sx]
                    if a:
                        cv.blend(gx + i, gy + j, rgb, a)
        pen += adv * scale + tracking * SS
    return pen / SS


def wrap(s, face_name, size, max_w):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, face_name, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, s, face_name, size, rgb, max_w, leading,
                 max_lines=None, align="left"):
    lines = wrap(s, face_name, size, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        lx = x
        if align == "center":
            lx = x + (max_w - text_width(ln, face_name, size)) / 2
        draw_text(cv, lx, y + i * leading, ln, face_name, size, rgb)
    return y + len(lines) * leading


def draw_centered(cv, cx, y, s, face_name, size, rgb, tracking=0.0):
    w = text_width(s, face_name, size) + tracking * max(0, len(s) - 1)
    draw_text(cv, cx - w / 2, y, s, face_name, size, rgb, tracking)


# ---------------- editorial data (locked) ----------------
# (n, tier, region, field, headline, summary, source, status, scene,
#  lon, lat)

STORIES = [
    (1, "hero", "EUROPE", "POLITICS",
     "SPAIN TURNS RIGHT AFTER EIGHT YEARS",
     "132 seats provisional at 99.97% counted; Sanchez concedes.",
     "REUTERS", "CONFIRMED", "spainchart", -3.7, 40.4),
    (2, "hero", "E. ASIA", "POLITICS",
     "BEIJING: REUNIFICATION 'CANNOT BE STOPPED'",
     "Beijing answers Taiwan's Nov 28 vote; Taipei urges respect.",
     "REUTERS", "OFFICIAL", "taiwan", 116.4, 39.9),
    (3, "hero", "EUROPE", "CONFLICT",
     "RUSSIA CLAIMS KHARKIV FACTORY STRIKE",
     "Moscow says the plant made ammunition; 11 injured.",
     "REUTERS", "CLAIM", "kharkiv", 36.2, 50.0),
    (4, "main", "MID-EAST", "POLITICS",
     "ISRAEL UNITY TALKS COLLAPSE",
     "Netanyahu-Eisenkot meeting ends without a deal; due Dec 6.",
     "AL JAZEERA", "CONFIRMED", "israel", 34.8, 32.1),
    (5, "main", "MID-EAST", "DEFENCE",
     "PAKISTAN TROOPS TO SAUDI ARABIA",
     "First deployment under the Mecca pact; numbers undisclosed.",
     "REUTERS", "OFFICIAL", "saudi", 46.7, 24.6),
    (6, "main", "EUROPE", "MIGRATION",
     "CRETE MIGRANT INFLUX GROWS",
     "1,700 rescued over the weekend; 2,500 now on the island.",
     "REUTERS", "CONFIRMED", "crete", 25.2, 35.3),
    (7, "main", "S. AMERICA", "POLITICS",
     "ECUADOR LOCAL ELECTIONS",
     "13.8M eligible; Noboa-backed Viteri leads in Guayaquil.",
     "EFE", "CONFIRMED", "ecuador", -78.5, -0.2),
    (8, "main", "N. AMERICA", "POLITICS",
     "GOP PUSH BACK ON HUANG",
     "13 Republicans question his reinstatement as Nvidia CEO.",
     "NY POST / ABC", "REPORTED", "usa", -77.0, 38.9),
    (9, "main", "OCEANIA", "POLITICS",
     "LUXON TALKS COALITION",
     "Meets Opportunity's Wong, one seat short of a majority.",
     "REUTERS", "CONFIRMED", "nz", 174.8, -41.3),
    (10, "main", "AFRICA", "POLITICS",
     "SOUTH SUDAN VOTER SIGN-UP",
     "Registration to Dec 5; first election since 2011 in Feb.",
     "NEC", "OFFICIAL", "sudan", 31.6, 4.9),
    (11, "main", "SPACE", "SPACE",
     "CYGNUS XL LIFTS OFF FOR THE ISS",
     "Falcon 9 at 15:47 UTC with 11,000 lb of cargo for the ISS.",
     "NASA", "OFFICIAL", "cygnus", -80.6, 28.5),
    (12, "add", "N. AMERICA", "ECONOMY",
     "CANADA: $831M CLAWBACK IF STELLANTIS CUTS",
     "Ottawa warns over Brampton plant.",
     "GLOBE AND MAIL / CP", "OFFICIAL", "none", -75.7, 45.4),
    (13, "add", "EUROPE", "CONFLICT",
     "ZAPORIZHZHIA BOMBS: GIRL PULLED FROM RUBBLE",
     "Woman killed; daughter, 14, rescued.",
     "AP", "CONFIRMED", "none", 35.2, 47.8),
    (14, "add", "EUROPE", "DISASTER",
     "FIRE GUTS NAMUR CITY HALL",
     "Two of three wings destroyed.",
     "HLN", "CONFIRMED", "none", 4.9, 50.5),
    (15, "add", "EUROPE", "POLITICS",
     "NO 10 SHELVES MANDELSON PEERAGE PLAN",
     "No timetable given for the bill.",
     "BBC", "CONFIRMED", "none", -0.1, 51.5),
    (16, "add", "MID-EAST", "CONFLICT",
     "ISRAEL APPROVES GAZA FORCE PILOT",
     "Cabinet backs stabilization contingent.",
     "REUTERS", "OFFICIAL", "none", 34.5, 31.5),
    (17, "add", "MID-EAST", "ECONOMY",
     "IRAN RIAL CROSSES 3M PER DOLLAR",
     "Record low; inflation at 88.7%.",
     "REUTERS", "REPORTED", "none", 51.4, 35.7),
    (18, "add", "AFRICA", "ECONOMY",
     "NIGER SANCTIONS CNPC, TAKES BACK FIELDS",
     "Agadem licences withdrawn.",
     "AFP", "OFFICIAL", "none", 2.1, 13.5),
    (19, "add", "AFRICA", "HEALTH",
     "DR CONGO EBOLA DEATHS PASS 6,000",
     "Second-largest outbreak on record.",
     "WHO", "REPORTED", "none", 29.2, -1.7),
    (20, "add", "S. ASIA", "CONFLICT",
     "GUNMEN KILL 11 MINERS",
     "Ambush on coal trucks in Kohlu.",
     "REUTERS", "CONFIRMED", "none", 69.0, 29.9),
    (21, "add", "S. ASIA", "POLITICS",
     "TWO KILLED IN BANGLADESH CLASHES",
     "Fighting near Padma Bridge.",
     "AFP", "CONFIRMED", "none", 90.4, 23.2),
    (22, "add", "SE ASIA", "WEATHER",
     "BMKG HEAVY RAIN ALERT",
     "15 provinces on Siaga alert.",
     "ANTARA", "OFFICIAL", "none", 106.8, -6.2),
    (23, "add", "SE ASIA", "POLITICS",
     "PRABOWO ALLEGES PLOT",
     "Says ex-chief plotted to kill him.",
     "REUTERS", "CLAIM", "none", 106.8, -6.6),
    (24, "add", "SE ASIA", "DISASTER",
     "KOH SAMUI FLOODS",
     "Flash floods submerge roads, homes.",
     "KHAOSOD", "CONFIRMED", "none", 100.0, 9.5),
    (25, "add", "SE ASIA", "POLITICS",
     "PHILIPPINES PROTESTS CHINA EEZ SURVEY",
     "Research vessel off Ilocos Norte.",
     "REUTERS", "OFFICIAL", "none", 120.6, 18.5),
    (26, "add", "E. ASIA", "DEFENCE",
     "PLA PATROLS AROUND SCARBOROUGH SHOAL",
     "Combat-readiness patrols announced.",
     "REUTERS", "OFFICIAL", "none", 117.8, 15.2),
    (27, "add", "MID-EAST", "SPORT",
     "ANTONELLI WINS QATAR GP",
     "Tenth win of the season at Lusail.",
     "REUTERS", "CONFIRMED", "none", 51.5, 25.4),
    (28, "add", "EUROPE", "SPORT",
     "FRANCE BEAT BOKS 40-34",
     "Last-play try wins the final.",
     "REUTERS", "CONFIRMED", "none", -0.3, 51.5),
    (29, "add", "EUROPE", "SPORT",
     "ITALY WIN DAVIS CUP AGAIN",
     "Fourth straight; Spain beaten 2-1.",
     "ATP TOUR", "CONFIRMED", "none", 11.3, 44.5),
    (30, "add", "EUROPE", "SPORT",
     "ARSENAL 2-2 MAN CITY",
     "Timber header denies City late.",
     "REUTERS", "CONFIRMED", "none", -0.1, 51.6),
]

STATS = [
    ("132", "PP SEATS IN SPAIN", "provisional, 99.97% counted"),
    ("~79%", "SPANISH TURNOUT", "highest since 1982"),
    ("11", "INJURED IN KHARKIV", "incl. two children"),
    ("~2,500", "MIGRANTS ON CRETE", "after weekend rescues"),
    ("15", "PROVINCES ON RAIN ALERT", "BMKG, Nov 29 - Dec 1"),
    ("15:47", "UTC CYGNUS LIFTOFF", "Cape Canaveral, final"),
]

REGION_ORDER = [
    ("N. AMERICA", 2), ("S. AMERICA", 1), ("EUROPE", 9),
    ("MID-EAST", 5), ("AFRICA", 3), ("S. ASIA", 2),
    ("SE ASIA", 4), ("E. ASIA", 2), ("OCEANIA", 1), ("SPACE", 1),
]

WHY = {
    1: "Right returns after eight years.",
    2: "Beijing's line after DPP gains.",
    3: "Civilian toll, claimed strike.",
}

# Key-number tags drawn on pictured cards' images.
STAT_TAG = {
    3: "11 INJURED",
    4: "DUE DEC 6",
    6: "2,500 ASHORE",
    7: "13.8M VOTERS",
    8: "13 GOP REPS",
    9: "1 SEAT SHORT",
    10: "TO DEC 5",
    11: "15:47 UTC",
}

# Short display lines for the ALSO ON SUNDAY list.
LIST_HEAD = {
    12: "Canada: $831M clawback warning",
    13: "Zaporizhzhia: girl pulled from rubble",
    14: "Fire guts Namur city hall",
    15: "No 10 shelves Mandelson plan",
    16: "Israel approves Gaza force pilot",
    17: "Iran rial crosses 3M per dollar",
    18: "Niger sanctions CNPC",
    19: "DR Congo Ebola deaths pass 6,000",
    20: "Gunmen kill 11 miners",
    21: "Two killed in Bangladesh clashes",
    22: "BMKG heavy rain alert",
    23: "Prabowo alleges plot",
    24: "Koh Samui floods",
    25: "Philippines protests China survey",
    26: "PLA patrols Scarborough Shoal",
    27: "Antonelli wins Qatar GP",
    28: "France beat Boks 40-34",
    29: "Italy win Davis Cup again",
    30: "Arsenal 2-2 Man City",
}

LIST_SRC = {
    12: "GLOBE/CP", 13: "AP", 14: "HLN", 15: "BBC", 16: "REUTERS",
    17: "REUTERS", 18: "AFP", 19: "WHO", 20: "REUTERS", 21: "AFP",
    22: "ANTARA", 23: "REUTERS", 24: "KHAOSOD", 25: "REUTERS",
    26: "REUTERS", 27: "REUTERS", 28: "REUTERS", 29: "ATP",
    30: "REUTERS",
}

# Display headlines: the locked words, set in sentence case so the
# type can run large (same words, typographic case only).
DISPLAY_HEAD = {
    1: "Spain turns right after eight years",
    2: "Beijing: reunification 'cannot be stopped'",
    3: "Russia claims Kharkiv factory strike",
    4: "Israel unity talks collapse",
    5: "Pakistan troops to Saudi Arabia",
    6: "Crete migrant influx grows",
    7: "Ecuador local elections",
    8: "GOP push back on Huang",
    9: "Luxon talks coalition",
    10: "South Sudan voter sign-up",
    11: "Cygnus XL lifts off for the ISS",
    12: "Canada: $831M clawback if Stellantis cuts",
    13: "Zaporizhzhia bombs: girl pulled from rubble",
    14: "Fire guts Namur city hall",
    15: "No 10 shelves Mandelson peerage plan",
    16: "Israel approves Gaza force pilot",
    17: "Iran rial crosses 3M per dollar",
    18: "Niger sanctions CNPC, takes back fields",
    19: "DR Congo Ebola deaths pass 6,000",
    20: "Gunmen kill 11 miners",
    21: "Two killed in Bangladesh clashes",
    22: "BMKG heavy rain alert",
    23: "Prabowo alleges plot",
    24: "Koh Samui floods",
    25: "Philippines protests China EEZ survey",
    26: "PLA patrols around Scarborough Shoal",
    27: "Antonelli wins Qatar GP",
    28: "France beat Boks 40-34",
    29: "Italy win Davis Cup again",
    30: "Arsenal 2-2 Man City",
}


def D(v):
    """Design coord (1024-space) -> canvas px."""
    return int(round(v * SS))


def status_chip(cv, x, y, status, size=11.5):
    col = STATUS_COLOR[status]
    w = text_width(status, "SANSB", size) + 14
    cv.rect(D(x), D(y), D(w), D(size + 6), col)
    draw_text(cv, x + 7, y + 3, status, "SANSB", size, PAPER)
    return w


def num_badge(cv, x, y, n, r=13):
    cv.circle(D(x + r), D(y + r), D(r), CRIMSON)
    s = str(n)
    w = text_width(s, "SANSB", 15)
    draw_text(cv, x + r - w / 2, y + r - 7.5, s, "SANSB", 15, PAPER)


def card_shell(cv, x, y, w, h):
    cv.rect(D(x + 3), D(y + 4), D(w), D(h), (196, 186, 162))
    cv.rect(D(x), D(y), D(w), D(h), CARD)
    cv.frame(D(x), D(y), D(w), D(h), INK, D(1.4))


# ---------------- championship layout ----------------

MARGIN = 12
GAP = 10
CONTENT_W = 1024 - 2 * MARGIN


def draw_masthead(cv):
    cv.rect(0, 0, CW, D(44), INK)
    cv.rect(0, D(44), CW, D(3), CRIMSON)
    draw_text(cv, MARGIN + 2, 9, "THE WORLD IN ONE DAY", "SERIF", 27,
              PAPER, 1.2)
    draw_text(cv, 560, 8, "30 STORIES · 10 REGIONS · 10 FIELDS",
              "SANSB", 14.5, GOLD, 0.6)
    draw_text(cv, 560, 26, "EVERY STORY SOURCED AND DATE-CHECKED",
              "SANS", 10, (196, 202, 222), 0.6)


def draw_date_block(cv):
    y = 47
    draw_centered(cv, 512, y, "S U N D A Y", "SANSB", 15, CRIMSON, 2.0)
    draw_centered(cv, 512, y + 16, "29 NOVEMBER 2026", "SERIF", 54, INK)
    draw_centered(cv, 512, y + 72,
                  "Spain turns right · Beijing answers Taipei · "
                  "Russia claims a Kharkiv strike", "SERIFR", 15.5,
                  (60, 58, 66))
    cv.rect(D(MARGIN), D(y + 94), D(CONTENT_W), D(1.6), INK)


def draw_stats(cv):
    y = 141
    col_w = CONTENT_W / 6
    for i, (num, label, sub) in enumerate(STATS):
        x = MARGIN + i * col_w
        if i:
            cv.rect(D(x), D(y + 4), D(1.2), D(38), FAINT)
        draw_centered(cv, x + col_w / 2, y, num, "SERIF", 30,
                      CRIMSON if i == 0 else INK)
        draw_centered(cv, x + col_w / 2, y + 33, label, "SANSB", 10.5,
                      INK)
        draw_centered(cv, x + col_w / 2, y + 46, sub, "SANS", 9.5,
                      MUTED)
    cv.rect(D(MARGIN), D(y + 58), D(CONTENT_W), D(1.6), INK)


def draw_region_bar(cv):
    y = 201
    cv.rect(D(MARGIN), D(y), D(CONTENT_W), D(21), INK)
    total = sum(c for _, c in REGION_ORDER)
    base = 76
    extra = (CONTENT_W - base * len(REGION_ORDER)) / total
    x = MARGIN
    for name, count in REGION_ORDER:
        w = base + extra * count
        cv.rect(D(x), D(y), D(w), D(3.5), REGION_COLOR[name])
        draw_centered(cv, x + w / 2, y + 6, "%s %d" % (name, count),
                      "SANSB", 10, PAPER)
        x += w


def draw_timeline(cv):
    y = 224
    cv.rect(D(MARGIN), D(y), D(CONTENT_W), D(19), NAVY2)
    draw_text(cv, MARGIN + 8, y + 4, "SUNDAY IN UTC", "SANSB", 11,
              GOLD, 0.8)
    items = [("08:00", "Spain polls open"),
             ("15:47", "Cygnus liftoff"),
             ("16:00", "Qatar GP lights out"),
             ("19:00", "Spain polls close")]
    x = MARGIN + 140
    for t, label in items:
        x = draw_text(cv, x, y + 4, t, "SANSB", 11.5, PAPER) + 6
        x = draw_text(cv, x, y + 4, label, "SANS", 11.5,
                      (210, 216, 232)) + 18
        cv.circle(D(x - 9), D(y + 9.5), D(2), GOLD)


def stat_tag(cv, x, y, text, size=9.5):
    """Key-number label at an image's bottom-left corner."""
    w = text_width(text, "SANSB", size) + 12
    cv.rect(D(x), D(y), D(w), D(size + 6.5), INK)
    draw_text(cv, x + 6, y + 3, text, "SANSB", size, PAPER)


def draw_hero(cv, story, x, y, w, h):
    n, _, region, field, head, summ, src, status, scene, _, _ = story
    card_shell(cv, x, y, w, h)
    cv.rect(D(x), D(y), D(w), D(4), REGION_COLOR[region])
    img_h = 88
    SCENES[scene](cv, D(x + 2), D(y + 4), D(w - 4), D(img_h))
    cv.frame(D(x + 2), D(y + 4), D(w - 4), D(img_h), INK, D(1.2))
    num_badge(cv, x + 9, y + 11, n, r=14)
    if scene == "spainchart":
        draw_text(cv, x + 34, y + 8, "176 = MAJORITY", "SANSB", 10,
                  INK)
        draw_text(cv, x + w - 108, y + 8, "PP 132 · VOX 52",
                  "SANSB", 10, (36, 84, 170))
        draw_text(cv, x + w - 108, y + 21, "PSOE 116", "SANSB", 10,
                  (200, 40, 48))
    if n in STAT_TAG:
        stat_tag(cv, x + 8, y + 4 + img_h - 22, STAT_TAG[n])
    ty = y + img_h + 10
    draw_text(cv, x + 12, ty, "%s · %s" % (region, field), "SANSB",
              11.5, REGION_COLOR[region], 0.8)
    ty += 17
    ty = draw_wrapped(cv, x + 12, ty, DISPLAY_HEAD[n], "SERIF", 24,
                      INK, w - 24, 26, max_lines=2)
    ty += 2
    ty = draw_wrapped(cv, x + 12, ty, summ, "SANS", 13, (52, 56, 70),
                      w - 24, 16, max_lines=2)
    ty += 4
    wx = draw_text(cv, x + 12, ty, "WHY: ", "SANSB", 11, CRIMSON)
    draw_text(cv, wx, ty, WHY[n], "SERIFR", 12.5, INK)
    fy = y + h - 27
    cv.rect(D(x + 12), D(fy - 6), D(w - 24), D(1), FAINT)
    draw_text(cv, x + 12, fy, src, "SANSB", 11.5, MUTED)
    status_chip(cv, x + w - 12 - text_width(status, "SANSB", 11.5) - 14,
                fy - 2, status)


def draw_main_card(cv, story, x, y, w, h):
    n, _, region, field, head, summ, src, status, scene, _, _ = story
    card_shell(cv, x, y, w, h)
    cv.rect(D(x), D(y), D(4), D(h), REGION_COLOR[region])
    img_w = 76
    SCENES[scene](cv, D(x + 4), D(y + 2), D(img_w), D(h - 4))
    cv.frame(D(x + 4), D(y + 2), D(img_w), D(h - 4), INK, D(1.2))
    num_badge(cv, x + 9, y + 7, n, r=12)
    if n in STAT_TAG:
        stat_tag(cv, x + 8, y + h - 22, STAT_TAG[n], size=8)
    tx = x + img_w + 12
    tw = w - img_w - 22
    ty = y + 8
    draw_text(cv, tx, ty, "%s · %s" % (region, field), "SANSB", 9.5,
              REGION_COLOR[region], 0.4)
    ty += 14
    ty = draw_wrapped(cv, tx, ty, DISPLAY_HEAD[n], "SERIF", 16, INK,
                      tw, 18.5, max_lines=2)
    ty += 2
    ty = draw_wrapped(cv, tx, ty, summ, "SANS", 11, (52, 56, 70), tw,
                      13.5, max_lines=3)
    fy = y + h - 22
    draw_text(cv, tx, fy + 3, src, "SANSB", 9.5, MUTED)
    status_chip(cv, x + w - 10 - text_width(status, "SANSB", 9.5) - 14,
                fy, status, size=9.5)


def draw_additional(cv, stories, x, y, w, h):
    cv.rect(D(x), D(y), D(w), D(h), PAPER)
    cv.frame(D(x), D(y), D(w), D(h), INK, D(1.4))
    cv.rect(D(x), D(y), D(w), D(24), INK)
    draw_text(cv, x + 12, y + 5, "ALSO ON SUNDAY", "SANSB", 14.5,
              PAPER, 1.0)
    draw_text(cv, x + w - 132, y + 6, "19 MORE STORIES", "SANSB", 11,
              GOLD)
    cols, rows = 2, 10
    col_w = (w - 20) / cols
    row_h = (h - 30) / rows
    for i, s in enumerate(stories):
        n, _, region, field, head, summ, src, status, scene, _, _ = s
        c, r = divmod(i, rows)
        cx0 = x + 10 + c * col_w
        cy0 = y + 27 + r * row_h
        cv.rect(D(cx0), D(cy0 + 4), D(5), D(5), STATUS_COLOR[status])
        num_s = str(n)
        draw_text(cv, cx0 + 9, cy0 + 1, num_s, "SANSB", 11, CRIMSON)
        hx = cx0 + 9 + text_width(num_s, "SANSB", 11) + 6
        draw_text(cv, hx, cy0 + 1, LIST_HEAD[n], "SANSB", 11, INK)
        sw = text_width(LIST_SRC[n], "SANS", 9.5)
        draw_text(cv, cx0 + col_w - 8 - sw, cy0 + 2.5, LIST_SRC[n],
                  "SANS", 9.5, MUTED)
        if r < rows - 1:
            cv.rect(D(cx0), D(cy0 + row_h - 1.5), D(col_w - 10),
                    D(0.7), FAINT)


def draw_map_panel(cv, stories, x, y, w, h):
    cv.rect(D(x), D(y), D(w), D(h), PAPER)
    cv.frame(D(x), D(y), D(w), D(h), INK, D(1.4))
    cv.rect(D(x), D(y), D(w), D(24), INK)
    draw_text(cv, x + 12, y + 5, "WHERE IT HAPPENED", "SANSB", 14.5,
              PAPER, 1.0)
    draw_text(cv, x + w - 78, y + 6, "30 PINS", "SANSB", 11.5, GOLD)
    mx, my = x + 8, y + 32
    mw, mh = w - 16, h - 40
    cv.vgrad(D(mx), D(my), D(mw), D(mh), (168, 196, 222),
             (206, 222, 238))
    pins = [(s[0], s[9], s[10]) for s in stories]
    draw_world_map(cv, D(mx), D(my), D(mw), D(mh), pins)
    cv.frame(D(mx), D(my), D(mw), D(mh), INK, D(1.2))


def draw_footer(cv):
    y = 984
    cv.rect(0, D(y), CW, D(40), INK)
    cv.rect(0, D(y), CW, D(3), CRIMSON)
    lx = MARGIN
    draw_text(cv, lx, y + 7, "VERIFICATION", "SANSB", 10.5, GOLD, 0.8)
    lx += text_width("VERIFICATION", "SANSB", 10.5) + 14
    for status, meaning in (("CONFIRMED", "event verified"),
                            ("OFFICIAL", "official statement"),
                            ("REPORTED", "credible reporting"),
                            ("CLAIM", "attributed, unverified")):
        w = status_chip(cv, lx, y + 5, status, size=9.5)
        draw_text(cv, lx + w + 5, y + 7, meaning, "SANS", 10,
                  (210, 216, 232))
        lx += w + 5 + text_width(meaning, "SANS", 10) + 14
    draw_text(cv, MARGIN, y + 25,
              "DATE CHECK — IN: all 30 dated Sun 29 Nov 2026 · "
              "LEFT OUT: Saturday items (Kunar, Myanmar, LA quake)",
              "SANS", 10, (196, 202, 222))
    src = "SOURCES: REUTERS · AP · AFP · EFE · ANTARA · NASA"
    draw_text(cv, 1024 - MARGIN - text_width(src, "SANSB", 10), y + 25,
              src, "SANSB", 10, PAPER)


def main():
    cv = Canvas(CW, CH, IVORY)
    cv.rect(0, 0, CW, CH, IVORY)
    draw_masthead(cv)
    draw_date_block(cv)
    draw_stats(cv)
    draw_region_bar(cv)
    draw_timeline(cv)

    heroes = [s for s in STORIES if s[1] == "hero"]
    mains = [s for s in STORIES if s[1] == "main"]
    adds = [s for s in STORIES if s[1] == "add"]
    assert len(heroes) == 3 and len(mains) == 8 and len(adds) == 19
    assert [s[0] for s in STORIES] == list(range(1, 31))

    hero_y, hero_h = 249, 256
    hero_w = (CONTENT_W - 2 * GAP) / 3
    for i, s in enumerate(heroes):
        draw_hero(cv, s, MARGIN + i * (hero_w + GAP), hero_y, hero_w,
                  hero_h)

    main_y, main_h = 511, 136
    main_w = (CONTENT_W - 3 * GAP) / 4
    for i, s in enumerate(mains):
        r, c = divmod(i, 4)
        draw_main_card(cv, s, MARGIN + c * (main_w + GAP),
                       main_y + r * (main_h + 8), main_w, main_h)

    bot_y, bot_h = 797, 187
    draw_additional(cv, adds, MARGIN, bot_y, 632, bot_h)
    draw_map_panel(cv, STORIES, MARGIN + 640, bot_y,
                   CONTENT_W - 640, bot_h)
    for lx, ly, n in getattr(cv, "pin_labels", []):
        s = str(n)
        tw = text_width(s, "SANSB", 9.5)
        draw_text(cv, lx / SS - tw / 2, ly / SS - 4.75, s, "SANSB",
                  9.5, PAPER)

    draw_footer(cv)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    small = cv.downsample()
    size = write_png(small, os.path.join(out_dir, "entry.png"))
    print("wrote entry.png", size, "bytes")


if __name__ == "__main__":
    main()
