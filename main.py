"""THE WORLD IN ONE DAY - Sunday 29 November 2026.

Complete redesign from zero: premium international newspaper
infographic, square 1024x1024. Pure Python 3 standard library.
All type is set from DejaVu glyph bitmaps in glyphs.py; all
illustrations are original procedural drawings in scenes_new.py.
Output is byte-identical across runs.
"""
import base64
import os
import struct
import zlib

import glyphs
from scenes_new import SCENES, THUMBS, draw_world_map

SS = 2                      # supersample factor
W = H = 1024
CW = CH = W * SS

IVORY = (245, 239, 226)
PAPER = (250, 246, 236)
INK = (26, 30, 46)
NAVY = (18, 24, 48)
NAVY2 = (30, 40, 74)
CRIMSON = (179, 32, 44)
GOLD = (176, 141, 38)
MUTED = (96, 100, 114)
FAINT = (214, 206, 188)
CARD = (255, 253, 247)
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
     "REUTERS", "CONFIRMED", "spain", -3.7, 40.4),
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
    (12, "add", "MID-EAST", "SPORT",
     "ANTONELLI WINS QATAR GP",
     "Tenth win of the season at Lusail.",
     "REUTERS", "CONFIRMED", "f1", 51.5, 25.4),
    (13, "add", "EUROPE", "SPORT",
     "FRANCE BEAT BOKS 40-34",
     "Last-play try wins the final.",
     "REUTERS", "CONFIRMED", "rugby", -0.3, 51.5),
    (14, "add", "EUROPE", "SPORT",
     "ITALY WIN DAVIS CUP AGAIN",
     "Fourth straight; Spain beaten 2-1.",
     "ATP TOUR", "CONFIRMED", "tennis", 11.3, 44.5),
    (15, "add", "EUROPE", "SPORT",
     "ARSENAL 2-2 MAN CITY",
     "Timber header denies City late.",
     "REUTERS", "CONFIRMED", "football", -0.1, 51.6),
    (16, "add", "SE ASIA", "WEATHER",
     "BMKG HEAVY RAIN ALERT",
     "15 provinces on Siaga alert.",
     "ANTARA", "OFFICIAL", "rain", 106.8, -6.2),
    (17, "add", "SE ASIA", "POLITICS",
     "PRABOWO ALLEGES PLOT",
     "Says ex-chief plotted to kill him.",
     "REUTERS", "CLAIM", "golkar", 106.8, -6.6),
    (18, "add", "SE ASIA", "DISASTER",
     "KOH SAMUI FLOODS",
     "Flash floods submerge roads, homes.",
     "KHAOSOD", "CONFIRMED", "flood", 100.0, 9.5),
    (19, "add", "S. ASIA", "CONFLICT",
     "GUNMEN KILL 11 MINERS",
     "Ambush on coal trucks in Kohlu.",
     "REUTERS", "CONFIRMED", "miners", 69.0, 29.9),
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
    ("N. AMERICA", 1), ("S. AMERICA", 1), ("EUROPE", 6),
    ("MID-EAST", 3), ("AFRICA", 1), ("S. ASIA", 1),
    ("SE ASIA", 3), ("E. ASIA", 1), ("OCEANIA", 1), ("SPACE", 1),
]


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


def draw_masthead(cv):
    cv.rect(0, 0, CW, D(112), NAVY)
    cv.rect(0, D(106), CW, D(6), CRIMSON)
    draw_text(cv, 20, 12, "THE WORLD", "SERIF", 36, PAPER, 1.0)
    draw_text(cv, 20, 52, "IN ONE DAY", "SERIF", 36, GOLD, 1.0)
    draw_centered(cv, 585, 10, "SUNDAY", "SANSB", 16, GOLD, 6.0)
    draw_centered(cv, 585, 30, "29 NOVEMBER 2026", "SERIF", 46, PAPER)
    draw_centered(cv, 585, 82, "Spain turns right · Beijing answers "
                  "Taipei · Russia claims a Kharkiv strike",
                  "SERIFR", 14.5, GOLD)
    draw_text(cv, 896, 14, "19 STORIES", "SANSB", 16, PAPER)
    draw_text(cv, 896, 34, "10 REGIONS", "SANSB", 16, PAPER)
    draw_text(cv, 896, 54, "8 FIELDS", "SANSB", 16, PAPER)
    draw_text(cv, 896, 78, "ONE DAY", "SANSB", 16, GOLD)
    cv.rect(D(880), D(12), D(1.6), D(84), (84, 96, 140))
    cv.rect(D(246), D(12), D(1.6), D(84), (84, 96, 140))


def draw_stats(cv):
    y = 112
    cv.rect(0, D(y), CW, D(58), PAPER)
    cv.rect(0, D(y + 56), CW, D(2), INK)
    col_w = 1024 / 6
    for i, (num, label, sub) in enumerate(STATS):
        x = i * col_w
        if i:
            cv.rect(D(x), D(y + 8), D(1.2), D(42), FAINT)
        draw_centered(cv, x + col_w / 2, y + 3, num, "SERIF", 28,
                      CRIMSON if i == 0 else INK)
        draw_centered(cv, x + col_w / 2, y + 34, label, "SANSB", 10.5,
                      INK)
        draw_centered(cv, x + col_w / 2, y + 47, sub, "SANS", 8.5,
                      MUTED)


def draw_timeline(cv):
    y = 196
    cv.rect(0, D(y), CW, D(20), (52, 58, 82))
    draw_text(cv, 12, y + 4, "SUNDAY IN UTC", "SANSB", 11, GOLD, 0.8)
    items = [("08:00", "Spain polls open"),
             ("15:47", "Cygnus liftoff"),
             ("16:00", "Qatar GP lights out"),
             ("19:00", "Spain polls close")]
    x = 150
    for t, label in items:
        x = draw_text(cv, x, y + 4, t, "SANSB", 11.5, PAPER) + 6
        x = draw_text(cv, x, y + 4, label, "SANS", 11.5,
                      (210, 216, 232)) + 18
        cv.circle(D(x - 9), D(y + 10), D(2), GOLD)


WHY = {
    1: "Right returns after eight years.",
    2: "Beijing's line after DPP gains.",
    3: "Civilian toll, claimed strike.",
}


def draw_region_bar(cv):
    y = 172
    cv.rect(0, D(y), CW, D(22), INK)
    total = sum(c for _, c in REGION_ORDER)
    base = 80
    extra = (1024 - 16 - base * len(REGION_ORDER)) / total
    x = 8
    for name, count in REGION_ORDER:
        w = base + extra * count
        draw_centered(cv, x + w / 2, y + 5, "%s %d" % (name, count),
                      "SANSB", 10, PAPER)
        if x > 8:
            cv.rect(D(x), D(y + 4), D(1), D(14), (90, 96, 118))
        x += w


def draw_hero(cv, story, x, y, w, h):
    n, _, region, field, head, summ, src, status, scene, _, _ = story
    card_shell(cv, x, y, w, h)
    img_h = 58
    SCENES[scene](cv, D(x + 2), D(y + 2), D(w - 4), D(img_h))
    cv.frame(D(x + 2), D(y + 2), D(w - 4), D(img_h), INK, D(1.2))
    num_badge(cv, x + 8, y + 8, n)
    ty = y + img_h + 9
    draw_text(cv, x + 12, ty, "%s · %s" % (region, field), "SANSB",
              11.5, CRIMSON, 0.8)
    ty += 17
    ty = draw_wrapped(cv, x + 12, ty, head, "SERIF", 19, INK, w - 24,
                      22, max_lines=2)
    ty += 2
    ty = draw_wrapped(cv, x + 12, ty, summ, "SANS", 13.5, (52, 56, 70),
                      w - 24, 17, max_lines=2)
    ty += 3
    wx = draw_text(cv, x + 12, ty, "WHY IT MATTERS ", "SANSB", 11,
                   CRIMSON)
    draw_text(cv, wx, ty, WHY[n], "SANS", 12, INK)
    fy = y + h - 26
    cv.rect(D(x + 12), D(fy - 6), D(w - 24), D(1), FAINT)
    draw_text(cv, x + 12, fy, src, "SANSB", 11.5, MUTED)
    status_chip(cv, x + w - 12 - text_width(status, "SANSB", 11.5) - 14,
                fy - 2, status)


def draw_main_card(cv, story, x, y, w, h):
    n, _, region, field, head, summ, src, status, scene, _, _ = story
    card_shell(cv, x, y, w, h)
    img_w = 76
    SCENES[scene](cv, D(x + 2), D(y + 2), D(img_w), D(h - 4))
    cv.frame(D(x + 2), D(y + 2), D(img_w), D(h - 4), INK, D(1.2))
    num_badge(cv, x + 6, y + 6, n, r=11)
    tx = x + img_w + 10
    tw = w - img_w - 20
    ty = y + 8
    draw_text(cv, tx, ty, "%s · %s" % (region, field), "SANSB", 9.5,
              CRIMSON, 0.4)
    ty += 14
    ty = draw_wrapped(cv, tx, ty, head, "SERIF", 15.5, INK, tw, 18,
                      max_lines=3)
    ty += 1
    ty = draw_wrapped(cv, tx, ty, summ, "SANS", 11.5, (52, 56, 70), tw,
                      14.5, max_lines=3)
    fy = y + h - 22
    cv.rect(D(tx), D(fy - 5), D(tw), D(1), FAINT)
    draw_text(cv, tx, fy, src, "SANSB", 9.5, MUTED)
    status_chip(cv, tx + text_width(src, "SANSB", 9.5) + 6, fy - 2,
                status, size=9)


def draw_additional(cv, stories, x, y, w, h):
    cv.rect(D(x), D(y), D(w), D(h), PAPER)
    cv.frame(D(x), D(y), D(w), D(h), INK, D(1.4))
    cv.rect(D(x), D(y), D(w), D(28), NAVY)
    draw_text(cv, x + 12, y + 6, "MORE FROM THE DAY", "SANSB", 14.5,
              PAPER, 1.0)
    draw_text(cv, x + w - 130, y + 7, "8 STORIES", "SANSB", 12, GOLD)
    col_w = (w - 24) / 2
    row_h = (h - 40) / 4
    for i, story in enumerate(stories):
        n, _, region, field, head, summ, src, status, scene, _, _ = story
        cx = x + 8 + (i % 2) * col_w
        cy = y + 36 + (i // 2) * row_h
        if i % 2 == 1:
            cv.rect(D(cx - 6), D(cy + 2), D(1), D(row_h - 10), FAINT)
        THUMBS[scene](cv, D(cx), D(cy + 2), D(38), D(40))
        cv.frame(D(cx), D(cy + 2), D(38), D(40), INK, D(1))
        num_badge(cv, cx - 4, cy - 4, n, r=9)
        tx = cx + 46
        tw = col_w - 56
        ty = draw_wrapped(cv, tx, cy, head, "SERIF", 12, INK, tw,
                          14.5, max_lines=1)
        ty = draw_wrapped(cv, tx, ty + 1, summ, "SANS", 11, (52, 56, 70),
                          tw, 13, max_lines=1)
        draw_text(cv, tx, cy + row_h - 15, src, "SANSB", 9.5, MUTED)
        status_chip(cv, tx + text_width(src, "SANSB", 9.5) + 8,
                    cy + row_h - 17, status, size=9)
        if i // 2 < 3:
            cv.rect(D(x + 10), D(cy + row_h - 4), D(w - 20), D(0.8),
                    FAINT)


def draw_map_panel(cv, stories, x, y, w, h):
    cv.rect(D(x), D(y), D(w), D(h), PAPER)
    cv.frame(D(x), D(y), D(w), D(h), INK, D(1.4))
    cv.rect(D(x), D(y), D(w), D(28), NAVY)
    draw_text(cv, x + 12, y + 6, "WHERE IT HAPPENED", "SANSB", 14.5,
              PAPER, 1.0)
    draw_text(cv, x + w - 104, y + 7, "19 PINS", "SANSB", 12, GOLD)
    mx, my = x + 8, y + 36
    mw, mh = w - 16, h - 46
    cv.vgrad(D(mx), D(my), D(mw), D(mh), (168, 196, 222),
             (206, 222, 238))
    pins = [(s[0], s[9], s[10]) for s in stories]
    draw_world_map(cv, D(mx), D(my), D(mw), D(mh), pins)
    cv.frame(D(mx), D(my), D(mw), D(mh), INK, D(1.2))


def draw_footer(cv):
    y = 954
    cv.rect(0, D(y), CW, D(70), NAVY)
    cv.rect(0, D(y), CW, D(3), CRIMSON)
    draw_text(cv, 16, y + 8, "VERIFICATION", "SANSB", 11, GOLD, 1.0)
    lx = 16
    for status, meaning in (("CONFIRMED", "event verified"),
                            ("OFFICIAL", "official statement"),
                            ("REPORTED", "credible reporting"),
                            ("CLAIM", "attributed, unverified")):
        w = status_chip(cv, lx, y + 24, status, size=10)
        draw_text(cv, lx + w + 5, y + 26, meaning, "SANS", 10.5,
                  (210, 216, 232))
        lx += w + 5 + text_width(meaning, "SANS", 10.5) + 16
    draw_text(cv, 16, y + 48,
              "DATE CHECK: all stories dated Sunday 29 Nov 2026; "
              "Saturday items (Kunar, Myanmar, LA quake) removed.",
              "SANS", 10.5, (196, 202, 222))
    draw_text(cv, 700, y + 48, "SOURCES: REUTERS · AP · AFP · EFE · "
              "ANTARA · NASA", "SANSB", 10.5, PAPER)


def main():
    cv = Canvas(CW, CH, IVORY)
    cv.rect(0, 0, CW, CH, IVORY)
    draw_masthead(cv)
    draw_stats(cv)
    draw_region_bar(cv)
    draw_timeline(cv)

    heroes = [s for s in STORIES if s[1] == "hero"]
    mains = [s for s in STORIES if s[1] == "main"]
    adds = [s for s in STORIES if s[1] == "add"]
    assert len(heroes) == 3 and len(mains) == 8 and len(adds) == 8
    assert [s[0] for s in STORIES] == list(range(1, 20))

    margin, gap = 14, 10
    hero_y, hero_h = 222, 206
    hero_w = (1024 - 2 * margin - 2 * gap) / 3
    for i, s in enumerate(heroes):
        draw_hero(cv, s, margin + i * (hero_w + gap), hero_y, hero_w,
                  hero_h)

    main_y, main_h = 434, 138
    main_w = (1024 - 2 * margin - 3 * gap) / 4
    for i, s in enumerate(mains):
        r, c = divmod(i, 4)
        draw_main_card(cv, s, margin + c * (main_w + gap),
                       main_y + r * (main_h + 8), main_w, main_h)

    bot_y, bot_h = 724, 226
    draw_additional(cv, adds, margin, bot_y, 560, bot_h)
    draw_map_panel(cv, STORIES, margin + 570, bot_y,
                   1024 - 2 * margin - 570, bot_h)
    for lx, ly, n in getattr(cv, "pin_labels", []):
        s = str(n)
        tw = text_width(s, "SANSB", 11)
        draw_text(cv, lx / SS - tw / 2, ly / SS - 5.5, s, "SANSB", 11,
                  PAPER)

    draw_footer(cv)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    small = cv.downsample()
    size = write_png(small, os.path.join(out_dir, "entry.png"))
    print("wrote entry.png", size, "bytes")


if __name__ == "__main__":
    main()
