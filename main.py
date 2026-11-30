"""THE WORLD IN ONE DAY — Sunday 29 November 2026.

Draws one 1024x1024 newspaper front page summing up the world's
news of Sunday 29 November 2026, for the make.fun bounty
news-image-20261129, entered by @badd-airdrop2.

Pure Python 3 standard library: no network, no font files, no
clock, no randomness. Type comes from glyph bitmaps rasterised
from DejaVu (free licence) in glyphs.py; the page is painted on a
2x supersampled canvas and written to /output/entry.png with a
hand-written PNG encoder. Two runs produce identical bytes.

Every story happened or was first reported on Sunday 29 November
2026, as the named outlets reported it; items that only look like
Sunday news are listed in DATE CHECK with real dates. All times
are UTC. Heroes and grid cards lead with drawn scenes of the
actual events; numbers and badges stay secondary.
"""

import base64
import os
import struct
import zlib

import glyphs
from stories import (ALSO, DATE_CHECK, GRID, HEROES, KPIS, REGION_CHIPS,
                     TIMELINE)

SS = 2                      # supersample factor
W = H = 1024 * SS

# ---- palette: warm newsprint, ink navy, editorial red -------------
PAPER = (247, 243, 233)
PAPER2 = (240, 234, 220)
INK = (26, 32, 44)
INK2 = (58, 66, 82)
MUTED = (96, 100, 108)
RED = (178, 34, 34)
NAVY = (24, 42, 74)
GOLD = (176, 132, 46)
TEAL = (22, 110, 110)
GREEN = (46, 110, 62)
SKY = (168, 200, 224)
SEA = (46, 96, 140)
SAND = (226, 204, 160)
WHITE = (255, 255, 255)

TAG_COLORS = {
    "CONFIRMED": (30, 120, 60),
    "OFFICIAL": (24, 42, 74),
    "REPORTED": (196, 120, 24),
    "CLAIM": (178, 34, 34),
}

REGION_COLORS = {
    "EUROPE": (36, 84, 150), "MIDDLE EAST": (196, 120, 24),
    "OCEANIA": (22, 110, 110), "N. AMERICA": (120, 60, 140),
    "S. ASIA": (178, 34, 34), "SE ASIA": (46, 110, 62),
    "LATIN AM.": (196, 80, 40), "EAST ASIA": (140, 40, 90),
    "AFRICA": (150, 110, 30), "SPACE": (24, 42, 74),
}


# ---- canvas --------------------------------------------------------
class Canvas:
    def __init__(self, w, h, color):
        self.w, self.h = w, h
        self.px = bytearray(color * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def blend(self, x, y, color, a):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            p = self.px
            p[i] = int(p[i] + (color[0] - p[i]) * a)
            p[i + 1] = int(p[i + 1] + (color[1] - p[i + 1]) * a)
            p[i + 2] = int(p[i + 2] + (color[2] - p[i + 2]) * a)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(color) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def vgrad(self, x, y, w, h, top, bottom):
        for yy in range(h):
            t = yy / max(1, h - 1)
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                      for i in range(3))
            self.rect(x, y + yy, w, 1, c)

    def line(self, x0, y0, x1, y1, color, thick=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = int(x0 + (x1 - x0) * s / steps)
            y = int(y0 + (y1 - y0) * s / steps)
            self.rect(x - thick // 2, y - thick // 2, thick, thick, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5) if abs(dy) <= r else 0
            self.rect(cx - dx, yy, dx * 2 + 1, 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            t = (yy - cy) / max(1, ry)
            dx = int(rx * (1 - t * t) ** 0.5) if abs(t) <= 1 else 0
            self.rect(cx - dx, yy, dx * 2 + 1, 1, color)

    def poly(self, pts, color):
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
                    xs.append(int(x0 + (x1 - x0) * (yy - y0) / (y1 - y0)))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], yy, xs[i + 1] - xs[i] + 1, 1, color)


# ---- PNG writer ----------------------------------------------------
def write_png(path, cv, out_w, out_h):
    """Box-downscale the supersampled canvas and write a PNG."""
    f = cv.w // out_w
    raw = bytearray()
    src = cv.px
    for y in range(out_h):
        raw.append(0)
        for x in range(out_w):
            r = g = b = 0
            for dy in range(f):
                base = ((y * f + dy) * cv.w + x * f) * 3
                for dx in range(f):
                    i = base + dx * 3
                    r += src[i]
                    g += src[i + 1]
                    b += src[i + 2]
            n = f * f
            raw += bytes((r // n, g // n, b // n))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", out_w, out_h, 8, 2,
                                      0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---- type engine ---------------------------------------------------
_faces = {}


def face(name):
    if name not in _faces:
        asc, desc, table = getattr(glyphs, name)
        decoded = {}
        for ch, (adv, ix, iy, w, h, code) in table.items():
            alpha = []
            if code:
                packed = zlib.decompress(base64.b85decode(code))
                for byte in packed:
                    alpha.append(byte >> 4)
                    alpha.append(byte & 15)
            decoded[ch] = (adv, ix, iy, w, h, alpha)
        em = 96 if name.startswith("SERIF") else 48
        _faces[name] = (asc, desc, em, decoded)
    return _faces[name]


def text_width(s, name, size):
    asc, desc, em, table = face(name)
    total = 0
    for ch in s:
        g = table.get(ch) or table["?"]
        total += g[0]
    return total * size / em


def draw_text(cv, x, y, s, name, size, color, tracking=0):
    """Draw text with its ascender line at y; returns end x."""
    asc, desc, em, table = face(name)
    scale = size / em
    pen = float(x)
    for ch in s:
        g = table.get(ch) or table["?"]
        adv, ix, iy, w, h, alpha = g
        if w and h:
            gx = pen + ix * scale
            gy = y + iy * scale
            gw, gh = max(1, int(w * scale)), max(1, int(h * scale))
            for yy in range(gh):
                sy = min(h - 1, int(yy / scale))
                for xx in range(gw):
                    sx = min(w - 1, int(xx / scale))
                    a = alpha[sy * w + sx] / 15.0
                    if a > 0:
                        cv.blend(int(gx + xx), int(gy + yy), color, a)
        pen += adv * scale + tracking
    return pen


def wrap(s, name, size, max_w):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, name, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, s, name, size, color, max_w, leading,
                 max_lines=99):
    lines = wrap(s, name, size, max_w)[:max_lines]
    for ln in lines:
        draw_text(cv, x, y, ln, name, size, color)
        y += leading
    return y


def fit_size(s, name, size, max_w):
    while size > 8 and text_width(s, name, size) > max_w:
        size -= 1
    return size


# ---- drawn scenes (own procedural art, per-event direction) -------
def _sky(cv, x, y, w, h, top, bottom):
    cv.vgrad(x, y, w, h, top, bottom)


def _sun(cv, cx, cy, r, color=(250, 214, 120)):
    for rr, a in ((r * 2, 0.18), (int(r * 1.4), 0.3)):
        for yy in range(cy - rr, cy + rr + 1):
            dy = yy - cy
            if abs(dy) > rr:
                continue
            dx = int((rr * rr - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                cv.blend(xx, yy, color, a)
    cv.circle(cx, cy, r, color)


def _cloud(cv, cx, cy, s, color=(245, 246, 248)):
    cv.ellipse(cx, cy, s, s // 3, color)
    cv.ellipse(cx - s // 2, cy + s // 8, s // 2, s // 4, color)
    cv.ellipse(cx + s // 2, cy + s // 8, s // 2, s // 4, color)


def _building(cv, x, y, w, h, color, roof=(120, 70, 50)):
    cv.rect(x, y, w, h, color)
    cv.poly([(x - 3, y), (x + w // 2, y - h // 4), (x + w + 3, y)], roof)
    for wy in range(y + 6, y + h - 8, 12):
        for wx in range(x + 5, x + w - 6, 10):
            cv.rect(wx, wy, 5, 7, (250, 226, 150))


def scene_spain(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (120, 170, 220), (240, 220, 180))
    _sun(cv, x + w - 52, y + 34, 18)
    _cloud(cv, x + 70, y + 30, 38)
    _cloud(cv, x + w // 2, y + 20, 28)
    # parliament facade
    bx, by, bw, bh = x + 30, y + h - 78, w - 60, 66
    cv.rect(bx, by, bw, bh, (232, 222, 200))
    cv.poly([(bx - 8, by), (bx + bw // 2, by - 24), (bx + bw + 8, by)],
            (170, 60, 50))
    for i in range(9):
        cx = bx + 14 + i * (bw - 28) // 8
        cv.rect(cx, by + 10, 7, bh - 10, (210, 198, 172))
    cv.rect(bx + bw // 2 - 12, by + bh - 32, 24, 32, (90, 60, 40))
    # flag on the roof
    fx = bx + bw // 2
    cv.rect(fx, by - 44, 3, 22, INK)
    cv.rect(fx + 3, by - 44, 26, 6, (198, 40, 40))
    cv.rect(fx + 3, by - 38, 26, 6, (250, 200, 60))
    cv.rect(fx + 3, by - 32, 26, 6, (198, 40, 40))
    # ballot box in front
    qx, qy = x + w // 2 - 36, y + h - 46
    cv.rect(qx, qy, 72, 38, (36, 84, 150))
    cv.rect(qx + 10, qy + 7, 52, 6, INK)
    cv.poly([(qx + 24, qy - 20), (qx + 52, qy - 20), (qx + 48, qy + 5),
             (qx + 28, qy + 5)], WHITE)
    cv.line(qx + 32, qy - 10, qx + 37, qy - 4, RED, 3)
    cv.line(qx + 37, qy - 4, qx + 46, qy - 14, RED, 3)
    # voters queue
    for i in range(6):
        px = x + 34 + i * 22
        cv.circle(px, y + h - 26, 5, (240, 205, 170))
        cv.rect(px - 4, y + h - 21, 8, 13, (60, 70, 110) if i % 2
                else (150, 60, 60))
    cv.rect(x, y + h - 8, w, 8, (120, 110, 90))


def scene_hormuz(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (250, 190, 120), (250, 230, 190))
    _sun(cv, x + 44, y + 30, 15)
    sea_y = y + h - 34
    cv.vgrad(x, sea_y, w, h - (sea_y - y), (60, 120, 170), (30, 70, 120))
    for i in range(9):
        cv.line(x + 8 + i * 30, sea_y + 8 + (i % 3) * 7,
                x + 26 + i * 30, sea_y + 8 + (i % 3) * 7,
                (180, 215, 240), 2)
    # headland (Khasab)
    cv.poly([(x + w - 70, sea_y + 6), (x + w - 34, sea_y - 26),
             (x + w, sea_y - 8), (x + w, sea_y + 6)], (150, 120, 90))
    # tanker
    tx, ty = x + 30, sea_y - 22
    cv.poly([(tx, ty), (tx + 130, ty), (tx + 118, ty + 18),
             (tx + 12, ty + 18)], (40, 46, 58))
    cv.rect(tx + 8, ty - 12, 96, 12, (178, 60, 44))
    cv.rect(tx + 108, ty - 22, 16, 22, (230, 230, 228))
    cv.rect(tx + 112, ty - 18, 8, 6, (60, 90, 130))
    # mine + question of the claim
    mx, my = tx + 150, sea_y + 10
    cv.circle(mx, my, 9, (30, 32, 38))
    for a in range(8):
        import math
        cv.line(mx, my, mx + int(14 * math.cos(a * 0.785)),
                my + int(14 * math.sin(a * 0.785)), (30, 32, 38), 3)
    cv.line(mx, my, mx + 4, my + 20, (30, 32, 38), 2)


def scene_taiwan(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (140, 190, 225), (235, 240, 235))
    # strait
    cv.vgrad(x, y + h - 30, w, 30, (70, 140, 190), (40, 90, 150))
    # mainland silhouette left
    cv.poly([(x, y + 20), (x + 90, y + 34), (x + 96, y + h - 26),
             (x, y + h - 26)], (170, 120, 110))
    # island right
    cv.poly([(x + w - 92, y + 30), (x + w - 30, y + 44),
             (x + w - 22, y + h - 30), (x + w - 88, y + h - 26)],
            (90, 150, 90))
    cv.poly([(x + w - 78, y + 48), (x + w - 46, y + 58),
             (x + w - 60, y + 92)], (70, 120, 75))
    # dashed arrow across the strait
    for i in range(6):
        ax = x + 104 + i * 16
        cv.line(ax, y + 44 + i * 2, ax + 9, y + 44 + i * 2, RED, 3)
    cv.poly([(x + 196, y + 46), (x + 184, y + 40), (x + 186, y + 54)],
            RED)
    # ballot box on the island
    qx, qy = x + w - 74, y + h - 58
    cv.rect(qx, qy, 34, 22, (36, 84, 150))
    cv.rect(qx + 5, qy + 4, 24, 3, INK)
    cv.poly([(qx + 11, qy - 10), (qx + 24, qy - 10), (qx + 22, qy + 2),
             (qx + 13, qy + 2)], WHITE)


def scene_victoria(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (120, 175, 225), (235, 240, 230))
    bx, by, bw, bh = x + 18, y + h - 44, w - 36, 36
    cv.rect(bx, by, bw, bh, (226, 216, 192))
    cv.poly([(bx - 4, by), (bx + bw // 2, by - 12), (bx + bw + 4, by)],
            (100, 90, 80))
    for i in range(6):
        cv.rect(bx + 8 + i * (bw - 16) // 5, by + 6, 5, bh - 6,
                (205, 192, 165))
    # seat dots: 58 blue of 88
    for i in range(58):
        dx = x + 14 + (i % 29) * 8
        dy = y + 10 + (i // 29) * 9
        cv.circle(dx, dy, 3, (36, 84, 150))
    for i in range(30):
        dx = x + 14 + (i % 29) * 8
        dy = y + 30 + (i // 29) * 9
        cv.circle(dx, dy, 3, (190, 190, 185))
    cv.rect(x, y + h - 7, w, 7, (120, 150, 100))


def scene_israel(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (235, 225, 200), (250, 245, 230))
    _sun(cv, x + w - 40, y + 26, 13)
    _building(cv, x + 8, y + h - 64, 52, 56, (232, 224, 200),
              (150, 130, 110))
    _building(cv, x + w - 60, y + h - 64, 52, 56, (232, 224, 200),
              (150, 130, 110))
    # talks table with two chairs, empty middle
    ty = y + h - 30
    cv.rect(x + w // 2 - 60, ty, 120, 9, (120, 85, 55))
    cv.rect(x + w // 2 - 52, ty + 9, 7, 16, (100, 70, 45))
    cv.rect(x + w // 2 + 45, ty + 9, 7, 16, (100, 70, 45))
    cv.rect(x + w // 2 - 84, ty - 14, 14, 30, (60, 70, 90))
    cv.rect(x + w // 2 + 70, ty - 14, 14, 30, (60, 70, 90))
    # papers on the table
    cv.rect(x + w // 2 - 34, ty - 4, 22, 4, WHITE)
    cv.rect(x + w // 2 + 14, ty - 4, 22, 4, WHITE)
    # rotation arrows above
    import math
    cx, cy, r = x + w // 2, y + 30, 16
    for a in range(0, 360, 12):
        if 40 < a < 150 or 220 < a < 330:
            continue
        px = cx + int(r * math.cos(math.radians(a)))
        py = cy + int(r * math.sin(math.radians(a)) * 0.62)
        cv.circle(px, py, 2, NAVY)
    cv.poly([(cx + 18, cy - 4), (cx + 10, cy - 10), (cx + 10, cy + 2)],
            NAVY)
    cv.poly([(cx - 18, cy + 4), (cx - 10, cy + 10), (cx - 10, cy - 2)],
            NAVY)
    cv.rect(x, y + h - 7, w, 7, (200, 185, 150))


def scene_swiss(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (150, 195, 230), (240, 242, 240))
    # alps
    cv.poly([(x, y + h - 30), (x + 60, y + 18), (x + 110, y + h - 30)],
            (150, 165, 185))
    cv.poly([(x + 48, y + 30), (x + 60, y + 18), (x + 72, y + 30)],
            WHITE)
    cv.poly([(x + 80, y + h - 30), (x + 150, y + 26), (x + w, y + h - 30)],
            (165, 178, 198))
    cv.poly([(x + 140, y + 36), (x + 150, y + 26), (x + 160, y + 36)],
            WHITE)
    # four ballot papers
    labels = ["YES", "YES", "NO", "NO"]
    cols = [GREEN, GREEN, RED, RED]
    for i in range(4):
        px = x + 16 + i * (w - 32) // 4
        cv.rect(px, y + h - 44, 34, 38, WHITE)
        cv.rect(px, y + h - 44, 34, 38, (200, 200, 200))
        cv.rect(px + 1, y + h - 43, 32, 36, WHITE)
        draw_text(cv, px + 17 - int(text_width(labels[i], "SANSB", 11)) // 2,
                  y + h - 38, labels[i], "SANSB", 11, cols[i])
        if labels[i] == "YES":
            cv.line(px + 9, y + h - 20, px + 15, y + h - 14, GREEN, 3)
            cv.line(px + 15, y + h - 14, px + 26, y + h - 26, GREEN, 3)
        else:
            cv.line(px + 10, y + h - 26, px + 24, y + h - 14, RED, 3)
            cv.line(px + 24, y + h - 26, px + 10, y + h - 14, RED, 3)
    cv.rect(x, y + h - 6, w, 6, (190, 200, 205))


def scene_saudi(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (30, 40, 80), (90, 110, 160))
    for i in range(14):
        cv.circle(x + 12 + (i * 37) % (w - 24), y + 8 + (i * 23) % 40,
                  1, (230, 235, 250))
    # skyline
    for i, bh in enumerate((34, 48, 28, 56, 40, 30, 44)):
        bx = x + 10 + i * (w - 20) // 7
        cv.rect(bx, y + h - 14 - bh, 22, bh, (40, 50, 80))
        for wy in range(y + h - 14 - bh + 5, y + h - 18, 9):
            cv.rect(bx + 5, wy, 4, 4, (250, 226, 150))
            cv.rect(bx + 13, wy, 4, 4, (250, 226, 150))
    cv.rect(x, y + h - 14, w, 14, (60, 55, 70))
    # interceptor arcs + bursts
    for sx, ex in ((x + 30, x + 90), (x + w - 40, x + w - 110),
                   (x + w // 2, x + w // 2 + 30)):
        for t in range(21):
            px = int(sx + (ex - sx) * t / 20)
            py = int(y + h - 16 - 52 * (t / 20) * (2 - t / 20))
            cv.circle(px, py, 2, (250, 200, 110))
        bx, by = ex, y + h - 68
        cv.circle(bx, by, 7, (250, 180, 80))
        cv.circle(bx, by, 3, (255, 240, 200))
        for dx, dy in ((-12, 0), (12, 0), (0, -12), (0, 12),
                       (-8, -8), (8, 8), (-8, 8), (8, -8)):
            cv.line(bx, by, bx + dx, by + dy, (250, 180, 80), 2)


def scene_drones(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (16, 22, 48), (50, 60, 100))
    for i in range(20):
        cv.circle(x + 8 + (i * 43) % (w - 16), y + 6 + (i * 29) % 46,
                  1, (220, 228, 245))
    cv.circle(x + w - 34, y + 24, 10, (235, 238, 245))
    cv.circle(x + w - 40, y + 20, 9, (16, 22, 48))
    # drone silhouettes with lights
    for i, (dx, dy, s) in enumerate(((40, 30, 1), (95, 48, 1),
                                     (150, 26, 1), (190, 55, 1),
                                     (70, 66, 1))):
        cx, cy = x + dx, y + dy
        cv.rect(cx - 7, cy - 2, 14, 4, (10, 12, 20))
        cv.line(cx - 7, cy, cx - 13, cy - 5, (10, 12, 20), 2)
        cv.line(cx + 7, cy, cx + 13, cy - 5, (10, 12, 20), 2)
        cv.circle(cx, cy, 2, (250, 80, 60))
        cv.circle(cx - 6, cy, 1, (250, 200, 90))
        cv.circle(cx + 6, cy, 1, (250, 200, 90))
    # tracer fire from below
    for sx in (x + 30, x + w // 2, x + w - 36):
        for t in range(9):
            cv.circle(sx + t * 3, y + h - 12 - t * 8, 1, (250, 210, 120))
    cv.rect(x, y + h - 10, w, 10, (24, 28, 44))
    for i, bh in enumerate((16, 24, 12, 20, 14)):
        bx = x + 12 + i * (w - 24) // 5
        cv.rect(bx, y + h - 10 - bh, 18, bh, (24, 28, 44))


def scene_kharkiv(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (170, 175, 180), (225, 220, 205))
    # factory with chimney
    fx, fy = x + 30, y + h - 46
    cv.rect(fx, fy, 110, 38, (150, 120, 100))
    cv.rect(fx + 88, fy - 34, 14, 40, (130, 105, 90))
    cv.rect(fx + 88, fy - 34, 14, 6, (90, 70, 60))
    for i in range(8):
        cv.rect(fx + 8 + i * 13, fy + 8, 8, 10, (90, 100, 115))
    # smoke plume
    for i, (dx, dy, r) in enumerate(((95, -44, 8), (104, -56, 11),
                                     (116, -66, 14), (132, -74, 17))):
        cv.ellipse(fx + dx, fy + dy, r, r * 2 // 3, (105, 105, 110))
    # damaged corner + fire glow
    cv.poly([(fx + 96, fy + 38), (fx + 110, fy + 20), (fx + 110, fy + 38)],
            (80, 70, 60))
    cv.ellipse(fx + 104, fy + 30, 6, 4, (250, 140, 60))
    # apartment block
    _building(cv, x + w - 62, y + h - 58, 48, 50, (200, 185, 160),
              (140, 120, 100))
    cv.rect(x, y + h - 8, w, 8, (140, 135, 120))


def scene_crete(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (140, 195, 230), (245, 235, 200))
    _sun(cv, x + w - 40, y + 26, 13)
    sea_y = y + h - 36
    cv.vgrad(x, sea_y, w, 36, (60, 135, 185), (35, 85, 140))
    # island hills
    cv.poly([(x, sea_y), (x + 70, sea_y - 30), (x + 130, sea_y)],
            (170, 150, 110))
    cv.poly([(x + 100, sea_y), (x + 170, sea_y - 22), (x + w, sea_y)],
            (185, 165, 125))
    # rescue boat + dinghy
    bx, by = x + 60, sea_y + 8
    cv.poly([(bx, by), (bx + 52, by), (bx + 44, by + 10), (bx + 8, by + 10)],
            (230, 90, 40))
    cv.rect(bx + 16, by - 8, 20, 8, WHITE)
    cv.rect(bx + 24, by - 16, 3, 8, INK)
    dx, dy = x + 140, sea_y + 16
    cv.ellipse(dx, dy, 26, 6, (250, 150, 50))
    for i in range(5):
        cv.circle(dx - 16 + i * 8, dy - 6, 3, (60, 50, 45))
    for i in range(7):
        cv.line(x + 10 + i * 32, sea_y + 26, x + 26 + i * 32,
                sea_y + 26, (190, 222, 245), 2)


def scene_tirana(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (200, 190, 180), (235, 228, 215))
    _building(cv, x + 10, y + h - 62, 52, 54, (210, 195, 175),
              (150, 130, 110))
    _building(cv, x + w - 62, y + h - 62, 52, 54, (210, 195, 175),
              (150, 130, 110))
    # tear-gas clouds
    for cx, cy, r in ((x + 80, y + 44, 20), (x + 130, y + 36, 24),
                      (x + 180, y + 46, 18)):
        cv.ellipse(cx, cy, r, r * 2 // 3, (235, 235, 228))
    # crowd silhouettes with flags
    for i in range(9):
        cx = x + 30 + i * (w - 60) // 8
        cy = y + h - 22
        cv.circle(cx, cy - 12, 4, (40, 40, 48))
        cv.rect(cx - 3, cy - 8, 6, 12, (40, 40, 48))
        if i % 3 == 0:
            cv.line(cx + 3, cy - 10, cx + 3, cy - 30, (40, 40, 48), 2)
            cv.rect(cx + 3, cy - 30, 13, 8, RED)
    # police line
    for i in range(5):
        cx = x + w // 2 - 40 + i * 20
        cy = y + h - 34
        cv.rect(cx - 5, cy - 14, 10, 14, (30, 45, 80))
        cv.rect(cx - 6, cy - 18, 12, 5, (30, 45, 80))
    cv.rect(x, y + h - 8, w, 8, (150, 140, 125))


def scene_jharkhand(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (24, 30, 60), (70, 80, 115))
    for i in range(16):
        cv.circle(x + 8 + (i * 47) % (w - 16), y + 6 + (i * 31) % 40,
                  1, (225, 232, 248))
    cv.circle(x + w - 36, y + 22, 9, (235, 238, 245))
    cv.circle(x + w - 42, y + 18, 8, (24, 30, 60))
    # temple silhouette on hill
    tx, ty = x + 26, y + h - 66
    cv.poly([(tx, ty + 34), (tx + 16, ty), (tx + 32, ty + 34)],
            (200, 170, 130))
    cv.rect(tx + 12, ty + 20, 8, 14, (90, 70, 50))
    cv.circle(tx + 16, ty - 3, 3, (250, 200, 90))
    cv.poly([(x, y + h - 32), (x + 70, y + h - 52), (x + 140, y + h - 32)],
            (45, 60, 55))
    # highway with headlights
    hy = y + h - 26
    cv.poly([(x + 60, y + h), (x + 130, hy), (x + w, hy), (x + w, y + h)],
            (52, 56, 66))
    for i in range(5):
        cv.line(x + 96 + i * 26, hy + 10 + i * 3, x + 110 + i * 26,
                hy + 10 + i * 3, (250, 240, 200), 3)
    # vehicle with hazard lights
    vx, vy = x + 150, hy - 6
    cv.rect(vx, vy, 44, 14, (200, 205, 215))
    cv.rect(vx + 8, vy - 8, 26, 8, (170, 180, 195))
    cv.circle(vx + 10, vy + 15, 5, (20, 20, 24))
    cv.circle(vx + 34, vy + 15, 5, (20, 20, 24))
    cv.circle(vx + 2, vy + 6, 3, (250, 200, 80))
    cv.circle(vx + 42, vy + 6, 3, (250, 90, 60))
    cv.ellipse(vx + 22, vy - 16, 20, 5, (240, 240, 240))


def scene_okinawa(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (130, 190, 230), (240, 242, 235))
    _sun(cv, x + 40, y + 26, 12)
    _cloud(cv, x + 150, y + 24, 30)
    sea_y = y + h - 42
    cv.vgrad(x, sea_y, w, 42, (70, 150, 195), (40, 95, 155))
    # island
    cv.poly([(x + 96, sea_y + 6), (x + 142, sea_y - 24),
             (x + 196, sea_y + 6)], (110, 160, 105))
    cv.rect(x + 140, sea_y - 38, 5, 16, (90, 70, 50))
    cv.ellipse(x + 142, sea_y - 44, 16, 9, (80, 140, 85))
    cv.rect(x + 118, sea_y - 8, 18, 12, (240, 238, 230))
    cv.poly([(x + 116, sea_y - 8), (x + 127, sea_y - 15),
             (x + 138, sea_y - 8)], (170, 80, 60))
    # seismic waves under the sea
    import math
    cx, cy = x + 60, sea_y + 12
    for r in (8, 16, 24):
        for a in range(0, 360, 10):
            px = cx + int(r * math.cos(math.radians(a)))
            py = cy + int(r * math.sin(math.radians(a)) * 0.5)
            cv.circle(px, py, 1, (250, 220, 150))
    cv.circle(cx, cy, 3, (250, 200, 100))
    # seismograph line
    pts = []
    for i in range(26):
        amp = 2 if i < 8 or i > 19 else (10 if i % 2 else -10)
        pts.append((x + 150 + i * 4, y + 44 + amp))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                RED, 2)


def scene_tennis(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (120, 180, 225), (235, 240, 235))
    # crowd band
    cv.rect(x, y + 14, w, 18, (90, 100, 140))
    for i in range(28):
        cv.circle(x + 8 + i * (w - 16) // 27, y + 23, 2,
                  (250, 220, 180) if i % 2 else (200, 210, 235))
    # clay court
    cy = y + 40
    cv.poly([(x + 20, y + h - 6), (x + 60, cy), (x + w - 60, cy),
             (x + w - 20, y + h - 6)], (196, 120, 80))
    cv.line(x + 60, cy, x + 20, y + h - 6, WHITE, 2)
    cv.line(x + w - 60, cy, x + w - 20, y + h - 6, WHITE, 2)
    cv.line(x + w // 2, cy, x + w // 2, y + h - 6, WHITE, 2)
    # net
    ny = cy + (y + h - 6 - cy) // 2
    cv.rect(x + 34, ny - 6, w - 68, 7, (40, 44, 52))
    cv.rect(x + 34, ny - 6, w - 68, 2, WHITE)
    # players
    for px, py, col in ((x + 90, ny + 22, (240, 240, 240)),
                        (x + w - 100, ny - 22, (178, 34, 34))):
        cv.circle(px, py - 14, 4, (240, 205, 170))
        cv.rect(px - 3, py - 10, 6, 12, col)
        cv.line(px, py + 2, px - 6, py + 12, col, 3)
        cv.line(px, py + 2, px + 7, py + 11, col, 3)
        cv.ellipse(px + 12, py - 14, 6, 8, (60, 60, 66))
    cv.circle(x + w // 2 + 14, ny - 16, 3, (210, 235, 120))
    cv.line(x + w // 2 + 2, ny - 8, x + w // 2 + 12, ny - 14,
            (210, 235, 120), 1)


def scene_f1(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (250, 170, 110), (250, 225, 180))
    _sun(cv, x + w - 48, y + 28, 14)
    # floodlights
    for fx in (x + 24, x + w - 30):
        cv.rect(fx, y + 16, 4, 44, (70, 74, 84))
        cv.rect(fx - 8, y + 8, 20, 10, (60, 64, 74))
        for i in range(3):
            cv.circle(fx - 4 + i * 6, y + 13, 2, (255, 250, 220))
    # track
    ty = y + h - 30
    cv.rect(x, ty, w, 30, (64, 66, 74))
    for i in range(8):
        cv.rect(x + i * w // 8, ty, w // 16, 5,
                RED if i % 2 else WHITE)
    cv.line(x, ty + 18, x + w, ty + 18, WHITE, 2)
    # F1 car
    cx, cy = x + 60, ty - 12
    cv.poly([(cx, cy + 10), (cx + 26, cy + 2), (cx + 78, cy + 2),
             (cx + 108, cy + 10)], (30, 60, 140))
    cv.rect(cx + 44, cy - 6, 22, 9, (30, 60, 140))
    cv.circle(cx + 55, cy - 8, 5, (240, 240, 240))
    cv.rect(cx + 100, cy - 2, 16, 4, (20, 24, 34))
    cv.rect(cx - 8, cy + 6, 12, 4, (20, 24, 34))
    cv.circle(cx + 22, cy + 13, 8, (16, 16, 20))
    cv.circle(cx + 88, cy + 13, 8, (16, 16, 20))
    cv.circle(cx + 22, cy + 13, 3, (150, 150, 158))
    cv.circle(cx + 88, cy + 13, 3, (150, 150, 158))
    # speed lines
    for i in range(4):
        cv.line(cx - 34 - i * 6, cy + 2 + i * 4, cx - 8, cy + 2 + i * 4,
                (250, 250, 250), 2)


SCENES = {
    "spain": scene_spain, "hormuz": scene_hormuz, "taiwan": scene_taiwan,
    "victoria": scene_victoria, "israel": scene_israel,
    "swiss": scene_swiss, "saudi": scene_saudi, "drones": scene_drones,
    "kharkiv": scene_kharkiv, "crete": scene_crete,
    "tirana": scene_tirana, "jharkhand": scene_jharkhand,
    "okinawa": scene_okinawa, "tennis": scene_tennis, "f1": scene_f1,
}

# rough world-map pins for pictured stories 1..15 (lon/lat -> xy)
MAP_PINS = [
    (-3.7, 40.4), (56.5, 26.5), (121.0, 23.5), (145.0, -37.8),
    (35.2, 31.8), (8.2, 46.8), (46.7, 24.6), (37.6, 55.8),
    (36.2, 50.0), (24.9, 35.2), (19.8, 41.3), (85.5, 23.9),
    (127.8, 26.3), (11.3, 44.5), (51.5, 25.3),
]

# simplified continents as polygons in map-box fractions (x, y)
CONTINENTS = [
    [(0.02, 0.30), (0.10, 0.16), (0.20, 0.12), (0.28, 0.20), (0.30, 0.32),
     (0.26, 0.44), (0.20, 0.48), (0.12, 0.42), (0.05, 0.40)],          # NAm
    [(0.24, 0.52), (0.32, 0.50), (0.36, 0.60), (0.33, 0.78), (0.28, 0.88),
     (0.25, 0.72), (0.23, 0.60)],                                     # SAm
    [(0.46, 0.20), (0.52, 0.14), (0.58, 0.16), (0.57, 0.28), (0.50, 0.30),
     (0.45, 0.26)],                                                   # Europe
    [(0.47, 0.34), (0.56, 0.32), (0.62, 0.40), (0.60, 0.58), (0.54, 0.72),
     (0.49, 0.60), (0.46, 0.46)],                                     # Africa
    [(0.58, 0.14), (0.74, 0.10), (0.88, 0.16), (0.90, 0.30), (0.82, 0.42),
     (0.72, 0.44), (0.66, 0.36), (0.58, 0.30)],                       # Asia
    [(0.78, 0.48), (0.88, 0.50), (0.92, 0.58), (0.84, 0.62),
     (0.78, 0.56)],                                                   # SEAsia
    [(0.82, 0.66), (0.92, 0.64), (0.96, 0.72), (0.90, 0.80),
     (0.83, 0.76)],                                                   # Oceania
]


# ---- page furniture ------------------------------------------------
def tag_chip(cv, x, y, tag, size=11):
    col = TAG_COLORS[tag]
    tw = int(text_width(tag, "SANSB", size)) + 12
    cv.rect(x, y, tw, size + 8, col)
    draw_text(cv, x + 6, y + 3, tag, "SANSB", size, WHITE)
    return tw


def num_badge(cv, x, y, n, size=15):
    cv.circle(x, y, size, RED)
    s = str(n)
    tw = text_width(s, "SANSB", size)
    draw_text(cv, x - int(tw) // 2, y - size // 2 - 1, s, "SANSB",
              size, WHITE)


def card_frame(cv, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 2, INK)
    cv.rect(x, y + h - 2, w, 2, INK)
    cv.rect(x, y, 2, h, INK)
    cv.rect(x + w - 2, y, 2, h, INK)


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 228, 238))
    for poly in CONTINENTS:
        pts = [(x + int(fx * w), y + int(fy * h)) for fx, fy in poly]
        cv.poly(pts, (196, 180, 140))
    for i, (lon, lat) in enumerate(MAP_PINS, 1):
        px = x + int((lon + 180) / 360 * w)
        py = y + int((90 - lat) / 180 * h)
        px = max(x + 8, min(x + w - 8, px))
        py = max(y + 8, min(y + h - 8, py))
        cv.circle(px, py, 8, RED)
        s = str(i)
        tw = text_width(s, "SANSB", 10)
        draw_text(cv, px - int(tw) // 2, py - 6, s, "SANSB", 10, WHITE)


def hero_card(cv, x, y, w, h, n, story):
    (kicker, head, body, why, source, tag, scene, region, field) = story
    card_frame(cv, x, y, w, h)
    sh = 150
    SCENES[scene](cv, x + 2, y + 2, w - 4, sh)
    num_badge(cv, x + 24, y + 24, n, size=17)
    ty = y + sh + 12
    draw_text(cv, x + 12, ty, kicker, "SANSB", 12, RED)
    tag_chip(cv, x + w - 12 - int(text_width(tag, "SANSB", 12)) - 12,
             ty - 2, tag, size=12)
    ty += 21
    ty = draw_wrapped(cv, x + 12, ty, head, "SERIF", 25, INK, w - 24,
                      28, max_lines=3)
    ty += 3
    ty = draw_wrapped(cv, x + 12, ty, body, "SERIFR", 15, INK2, w - 24,
                      18, max_lines=6)
    ty += 3
    draw_wrapped(cv, x + 12, ty, why, "SANS", 12, (120, 60, 30), w - 24,
                 15, max_lines=3)
    draw_text(cv, x + 12, y + h - 20, source, "SANS", 11, MUTED)


def grid_card(cv, x, y, w, h, n, story):
    (kicker, head, body, source, tag, scene, region, field) = story
    card_frame(cv, x, y, w, h)
    sh = 96
    SCENES[scene](cv, x + 2, y + 2, w - 4, sh)
    num_badge(cv, x + 20, y + 20, n, size=15)
    ty = y + sh + 10
    draw_text(cv, x + 9, ty, kicker, "SANSB", 11, RED)
    tag_chip(cv, x + w - 9 - int(text_width(tag, "SANSB", 11)) - 12,
             ty - 2, tag, size=11)
    ty += 18
    ty = draw_wrapped(cv, x + 9, ty, head, "SERIF", 18, INK, w - 18,
                      20, max_lines=3)
    ty += 2
    draw_wrapped(cv, x + 9, ty, body, "SERIFR", 13, INK2, w - 18, 15,
                 max_lines=6)
    draw_text(cv, x + 9, y + h - 17, source, "SANS", 10, MUTED)


def build():
    cv = Canvas(W, H, PAPER)
    m = 28  # margin (supersampled coords = 2x final)
    iw = W - 2 * m

    total = len(HEROES) + len(GRID) + len(ALSO)
    regions = {s[7] for s in HEROES} | {s[6] for s in GRID} | \
        {s[3] for s in ALSO}
    fields = {s[8] for s in HEROES} | {s[7] for s in GRID} | \
        {s[4] for s in ALSO}

    # masthead
    y = 16
    draw_text(cv, m, y, "THE WORLD IN ONE DAY", "SANSB", 15, INK)
    right = "%d DATED STORIES · %d REGIONS · %d FIELDS · ALL FROM " \
            "SUNDAY 29 NOVEMBER 2026" % (total, len(regions), len(fields))
    rw = text_width(right, "SANSB", 12)
    draw_text(cv, m + iw - int(rw), y + 2, right, "SANSB", 12, INK)
    y += 22
    cv.rect(m, y, iw, 3, INK)
    y += 8
    date_s = "Sunday 29 November 2026"
    ds = fit_size(date_s, "SERIF", 64, iw)
    draw_text(cv, m, y, date_s, "SERIF", ds, INK)
    y += ds + 8
    sub = ("Spain's conservatives win · Iran claims tankers mined off "
           "Hormuz · Beijing answers Taiwan's vote")
    draw_text(cv, m, y, sub, "SERIFR", 17, RED)
    y += 26
    cv.rect(m, y, iw, 2, INK)
    y += 8

    # KPI strip
    kw = iw // len(KPIS)
    for i, (num, label) in enumerate(KPIS):
        kx = m + i * kw
        if i:
            cv.rect(kx - 1, y + 2, 2, 44, (200, 192, 172))
        nw = text_width(num, "SERIF", 26)
        draw_text(cv, kx + (kw - int(nw)) // 2, y, num, "SERIF", 26, INK)
        lw = wrap(label, "SANS", 10, kw - 12)
        ly = y + 30
        for ln in lw[:2]:
            tw = text_width(ln, "SANS", 10)
            draw_text(cv, kx + (kw - int(tw)) // 2, ly, ln, "SANS", 10,
                      MUTED)
            ly += 12
    y += 52
    cv.rect(m, y, iw, 2, INK)
    y += 8

    # region chips
    cx = m
    for name, count in REGION_CHIPS:
        label = "%s %d" % (name, count)
        tw = int(text_width(label, "SANSB", 11)) + 14
        col = REGION_COLORS.get(name, NAVY)
        cv.rect(cx, y, tw, 20, col)
        draw_text(cv, cx + 7, y + 4, label, "SANSB", 11, WHITE)
        cx += tw + 6
    y += 28

    # UTC timeline
    cv.rect(m, y, iw, 24, NAVY)
    draw_text(cv, m + 8, y + 5, "SUNDAY IN UTC", "SANSB", 12, WHITE)
    tx = m + 128
    for t, label in TIMELINE:
        s = "%s %s" % (t, label)
        draw_text(cv, tx, y + 6, t, "SANSB", 11, (250, 210, 120))
        tx += int(text_width(t, "SANSB", 11)) + 5
        draw_text(cv, tx, y + 6, label, "SANS", 11, WHITE)
        tx += int(text_width(label, "SANS", 11)) + 14
    y += 32

    # heroes: 3 across
    gap = 10
    hw = (iw - 2 * gap) // 3
    hh = 400
    for i, story in enumerate(HEROES):
        hero_card(cv, m + i * (hw + gap), y, hw, hh, i + 1, story)
    y += hh + gap

    # grid: 4 across x 3 rows
    gw = (iw - 3 * gap) // 4
    gh = 288
    for r in range(3):
        for c in range(4):
            idx = r * 4 + c
            grid_card(cv, m + c * (gw + gap), y + r * (gh + gap), gw, gh,
                      4 + idx, GRID[idx])
    y += 3 * gh + 2 * gap + gap

    # also list + map
    draw_text(cv, m, y, "ALSO ON SUNDAY 29 NOVEMBER — %d MORE DATED "
              "STORIES" % len(ALSO), "SERIF", 17, INK)
    note = "numbers %d–%d · every item names its source" % (
        len(HEROES) + len(GRID) + 1, total)
    nw = text_width(note, "SANS", 11)
    draw_text(cv, m + iw - int(nw), y + 4, note, "SANS", 11, MUTED)
    y += 24
    cv.rect(m, y, iw, 2, INK)
    y += 8
    map_w = 330
    list_w = iw - map_w - gap
    col_w = (list_w - 2 * gap) // 3
    per_col = (len(ALSO) + 2) // 3
    ly = y
    for i, (place, text, source, region, field) in enumerate(ALSO):
        col = i // per_col
        row = i % per_col
        x = m + col * (col_w + gap)
        yy = y + row * 40
        n = len(HEROES) + len(GRID) + 1 + i
        draw_text(cv, x, yy, str(n), "SANSB", 13, RED)
        body = "%s: %s (%s)" % (place, text, source.title())
        draw_wrapped(cv, x + 28, yy, body, "SERIFR", 12.5, INK2,
                     col_w - 28, 14, max_lines=2)
        ly = max(ly, yy + 36)
    mx = m + list_w + gap
    draw_text(cv, mx, y - 2, "WHERE IT HAPPENED", "SANSB", 13, INK)
    draw_map(cv, mx, y + 18, map_w, 210)
    draw_text(cv, mx, y + 232, "pins = pictured stories 1–15", "SANS",
              11, MUTED)
    y = ly + 8

    # date check footer
    fh = 104
    cv.rect(m, y, iw, fh, (250, 240, 235))
    cv.rect(m, y, iw, 2, RED)
    cv.rect(m, y + fh - 2, iw, 2, RED)
    cv.rect(m, y, 2, fh, RED)
    cv.rect(m + iw - 2, y, 2, fh, RED)
    cv.rect(m, y, 92, fh, RED)
    draw_text(cv, m + 10, y + 22, "DATE", "SANSB", 16, WHITE)
    draw_text(cv, m + 10, y + 44, "CHECK", "SANSB", 16, WHITE)
    draw_wrapped(cv, m + 104, y + 8, DATE_CHECK, "SANS", 11, INK2,
                 iw - 118, 13, max_lines=6)
    y += fh

    assert y <= H - 8, "layout overflow: y=%d H=%d" % (y, H)
    return cv


def main():
    cv = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, cv, 1024, 1024)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
