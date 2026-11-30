"""THE WORLD IN ONE DAY — Sunday 29 November 2026 (square).

Draws one 1024x1024 newspaper front page summing up the world's
news of Sunday 29 November 2026, for the make.fun bounty
news-image-20261129, entered by @badd-airdrop2.

Content is exactly the 19 stories approved in Prompt 1 (Final
News Research), structured by the Prompt 2 Editorial Blueprint
REVISED: 3 hero cards, 8 main cards, 8 additional-news items,
10 regions, 19 world-map pins. Provisional figures stay labelled
provisional; claims stay attributed.

Pure Python 3 standard library: no network, no font files, no
clock, no randomness. Type comes from glyph bitmaps rasterised
from DejaVu (free licence) in glyphs.py; the page is painted on
a 2x supersampled canvas and written with a hand-written PNG
encoder. Two runs produce identical bytes.
"""

import base64
import os
import struct
import zlib

import glyphs
from stories import REGION_ORDER, STATS, STORIES

SS = 2                      # supersample factor
OUT_W, OUT_H = 1024, 1024   # square, like the 28 Nov winners
W, H = OUT_W * SS, OUT_H * SS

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
    "DISPUTED": (120, 60, 140),
}

REGION_COLORS = {
    "EUROPE": (36, 84, 150), "MIDDLE EAST": (196, 120, 24),
    "OCEANIA": (22, 110, 110), "N. AMERICA": (120, 60, 140),
    "S. AMERICA": (196, 80, 40), "S. ASIA": (178, 34, 34),
    "SE ASIA": (46, 110, 62), "EAST ASIA": (140, 40, 90),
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
    """Draw text with its ascender line at y; returns end x.

    Glyph alpha is bilinear-sampled so strokes stay intact and
    smooth at small sizes instead of breaking up.
    """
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
                fy = (yy + 0.5) / scale - 0.5
                y0 = int(fy)
                ty = fy - y0
                for xx in range(gw):
                    fx = (xx + 0.5) / scale - 0.5
                    x0 = int(fx)
                    tx = fx - x0
                    a = 0.0
                    for ddy in (0, 1):
                        sy = y0 + ddy
                        if 0 <= sy < h:
                            wy = (1 - ty) if ddy == 0 else ty
                            row = sy * w
                            for ddx in (0, 1):
                                sx = x0 + ddx
                                if 0 <= sx < w:
                                    wx = (1 - tx) if ddx == 0 else tx
                                    a += alpha[row + sx] * wx * wy
                    a /= 15.0
                    if a > 0.02:
                        cv.blend(int(gx + xx), int(gy + yy), color,
                                 min(1.0, a))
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


def draw_centered(cv, cx, y, s, name, size, color):
    tw = text_width(s, name, size)
    draw_text(cv, cx - int(tw) // 2, y, s, name, size, color)
    return tw


# ---- scene helpers -------------------------------------------------
def _sky(cv, x, y, w, h, top, bottom):
    cv.vgrad(x, y, w, h, top, bottom)


def _sun(cv, cx, cy, r, color=(250, 214, 120)):
    for rr, a in ((r * 2, 0.18), (int(r * 1.4), 0.3)):
        for yy in range(cy - rr, cy + rr + 1):
            dy = yy - cy
            if abs(dy) > rr:
                continue
            dx = int((rr * rr - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1, 3):
                cv.blend(xx, yy, color, a)
    cv.circle(cx, cy, r, color)


def _cloud(cv, cx, cy, s, color=(245, 246, 248)):
    cv.ellipse(cx, cy, s, s // 3, color)
    cv.ellipse(cx - s // 2, cy + s // 8, s * 2 // 3, s // 4, color)
    cv.ellipse(cx + s // 2, cy + s // 8, s * 2 // 3, s // 4, color)


def _building(cv, x, y, w, h, color, roof=(120, 70, 50)):
    cv.rect(x, y, w, h, color)
    cv.poly([(x - 2, y), (x + w // 2, y - h // 3), (x + w + 2, y)], roof)


def _person(cv, cx, cy, s, color):
    cv.circle(cx, cy - s, max(2, s // 3), (232, 190, 150))
    cv.rect(cx - s // 3, cy - s * 2 // 3, s * 2 // 3, s, color)
    cv.rect(cx - s // 3, cy + s // 3, s // 4, s * 2 // 3, INK2)
    cv.rect(cx + s // 8, cy + s // 3, s // 4, s * 2 // 3, INK2)


# ---- drawn scenes (own procedural art, per-event direction) -------
def scene_spain(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (250, 220, 170), (240, 190, 130))
    _sun(cv, x + w - 40, y + 26, 14)
    # parliament facade
    bx, bw, bh = x + w // 6, w * 2 // 3, h * 3 // 5
    by = y + h - bh - 6
    cv.rect(bx, by, bw, bh, (236, 224, 198))
    cv.poly([(bx - 6, by), (bx + bw // 2, by - 18), (bx + bw + 6, by)],
            (150, 60, 40))
    for i in range(6):
        cx = bx + 10 + i * (bw - 20) // 5
        cv.rect(cx, by + 8, 5, bh - 12, (210, 196, 168))
        cv.rect(cx - 2, by + 6, 9, 3, (190, 175, 145))
    # windows row + crowd silhouettes
    for i in range(7):
        cv.rect(bx + 8 + i * (bw - 16) // 6, by + 16, 7, 9,
                (120, 140, 170))
    for i in range(5):
        _person(cv, bx + 16 + i * (bw - 32) // 4, by + bh - 4, 7,
                (60, 60, 75) if i % 2 else (140, 50, 45))
    cv.rect(bx + bw // 2 - 9, by + bh - 26, 18, 26, (90, 60, 40))
    # flag: red-gold-red
    fx = bx + bw // 2
    cv.line(fx, by - 18, fx, by - 44, INK2, 2)
    cv.rect(fx, by - 44, 26, 5, RED)
    cv.rect(fx, by - 39, 26, 8, (240, 190, 40))
    cv.rect(fx, by - 31, 26, 5, RED)
    # ballot box in front
    cv.rect(x + 14, y + h - 30, 34, 24, NAVY)
    cv.rect(x + 20, y + h - 40, 22, 12, WHITE)
    cv.rect(x + 14, y + h - 6, w - 28, 4, (160, 120, 80))
    # campaign banners on the facade
    cv.rect(bx + 6, by + 30, 26, 8, (36, 84, 150))
    cv.rect(bx + bw - 32, by + 30, 26, 8, (90, 160, 60))
    # confetti of election night
    for i in range(10):
        cx2 = x + 12 + (i * 29) % (w - 24)
        cy2 = y + 8 + (i * 17) % 26
        cv.rect(cx2, cy2, 4, 2, (200, 60, 50) if i % 2 else GOLD)


def scene_taiwan(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (200, 220, 235), (235, 240, 245))
    # strait
    cv.rect(x, y + h * 2 // 3, w, h // 3, SEA)
    for i in range(5):
        wy = y + h * 2 // 3 + 8 + i * 7
        for wx in range(x + 8 + (i % 2) * 14, x + w - 16, 30):
            cv.line(wx, wy, wx + 12, wy, (140, 185, 215), 2)
    # mainland skyline (left) with red flag
    for i, bh in enumerate((34, 48, 40)):
        bx = x + 10 + i * 22
        cv.rect(bx, y + h * 2 // 3 - bh, 18, bh, (120, 130, 145))
        for wy in range(y + h * 2 // 3 - bh + 5, y + h * 2 // 3 - 6, 8):
            cv.rect(bx + 3, wy, 4, 4, (200, 215, 230))
            cv.rect(bx + 10, wy, 4, 4, (200, 215, 230))
    cv.line(x + 28, y + h * 2 // 3 - 48, x + 28, y + h * 2 // 3 - 66,
            INK2, 2)
    cv.rect(x + 28, y + h * 2 // 3 - 66, 20, 12, RED)
    # island (right) with tower
    ix = x + w - 58
    cv.poly([(ix, y + h * 2 // 3), (ix + 18, y + h // 3),
             (ix + 34, y + h // 2), (ix + 46, y + h * 2 // 3)],
            (90, 140, 90))
    cv.poly([(ix + 20, y + h // 3), (ix + 26, y + h // 6),
             (ix + 32, y + h // 3)], (70, 110, 70))
    cv.rect(ix + 23, y + h // 6 - 12, 4, 14, (60, 90, 60))
    # speech lines across the strait
    for i in range(3):
        ly = y + 16 + i * 9
        cv.line(x + 70, ly, x + w - 70, ly, RED, 2)
    # dashed median line + patrol ship in the strait
    for i in range(6):
        mx = x + 60 + i * (w - 120) // 5
        cv.line(mx, y + h * 2 // 3 + 4, mx + 10, y + h * 2 // 3 + 4,
                WHITE, 2)
    sx, sy = x + w // 2 - 16, y + h - 20
    cv.poly([(sx, sy), (sx + 34, sy), (sx + 28, sy + 8),
             (sx + 6, sy + 8)], (70, 80, 95))
    cv.rect(sx + 12, sy - 8, 12, 8, (90, 100, 115))
    cv.line(sx + 18, sy - 8, sx + 18, sy - 16, INK2, 2)


def scene_kharkiv(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (150, 160, 175), (200, 205, 210))
    _cloud(cv, x + 40, y + 16, 16, (170, 175, 185))
    # factory with chimney
    fx, fw, fh = x + w // 5, w * 3 // 5, h // 2
    fy = y + h - fh - 8
    cv.rect(fx, fy, fw, fh, (165, 150, 135))
    cv.rect(fx + fw - 22, fy - 34, 12, 34, (140, 125, 110))
    cv.rect(fx + fw - 24, fy - 38, 16, 5, (110, 95, 80))
    for i in range(4):
        cv.rect(fx + 8 + i * (fw - 16) // 3, fy + 10, 12, 10,
                (90, 100, 115))
    # damage: dark scorch + smoke
    cv.poly([(fx + fw // 2, fy), (fx + fw // 2 + 18, fy + fh),
             (fx + fw // 2 - 6, fy + fh)], (70, 62, 58))
    for i in range(5):
        _cloud(cv, fx + fw // 2 + i * 9, fy - 8 - i * 9, 10 + i * 3,
               (105, 105, 110))
    # debris + broken windows
    for i in range(6):
        dx = fx + 6 + i * (fw - 12) // 5
        cv.poly([(dx, fy + fh), (dx + 6, fy + fh - 6),
                 (dx + 12, fy + fh)], (100, 92, 85))
    cv.line(fx + fw // 2 + 2, fy + 4, fx + fw // 2 + 12, fy + fh - 6,
            (50, 44, 40), 2)
    # rescue figures + stretcher
    _person(cv, x + 26, y + h - 26, 9, (240, 140, 30))
    _person(cv, x + w - 30, y + h - 26, 9, (240, 140, 30))
    cv.rect(x + 40, y + h - 18, w - 84, 4, (200, 60, 50))
    # ambulance with red cross
    ax, ay = x + w - 64, y + h - 40
    cv.rect(ax, ay, 44, 20, WHITE)
    cv.rect(ax + 30, ay + 4, 12, 10, (140, 180, 210))
    cv.rect(ax + 8, ay + 6, 10, 3, RED)
    cv.rect(ax + 11, ay + 2, 3, 10, RED)
    cv.circle(ax + 10, ay + 21, 4, INK)
    cv.circle(ax + 34, ay + 21, 4, INK)
    cv.rect(x, y + h - 6, w, 6, (130, 125, 115))


def scene_israel(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (250, 230, 190), (245, 215, 160))
    _sun(cv, x + 30, y + 22, 12)
    # Tel Aviv skyline
    for i, bh in enumerate((30, 44, 36, 50, 32)):
        bx = x + 12 + i * (w - 24) // 5
        cv.rect(bx, y + h - 14 - bh, 16, bh, (200, 180, 150))
        for wy in range(y + h - 10 - bh, y + h - 20, 8):
            cv.rect(bx + 3, wy, 4, 4, (120, 140, 170))
    # two figures at a table (talks)
    ty = y + h - 34
    cv.rect(x + w // 2 - 26, ty, 52, 5, (120, 85, 55))
    cv.rect(x + w // 2 - 22, ty + 5, 4, 10, (100, 70, 45))
    cv.rect(x + w // 2 + 18, ty + 5, 4, 10, (100, 70, 45))
    cv.rect(x + w // 2 - 8, ty - 5, 16, 5, WHITE)
    _person(cv, x + w // 2 - 34, ty - 6, 9, NAVY)
    _person(cv, x + w // 2 + 34, ty - 6, 9, (90, 90, 100))
    # dome silhouette behind skyline
    cv.ellipse(x + w - 30, y + h - 44, 14, 9, (215, 195, 155))
    cv.rect(x + w - 32, y + h - 44, 4, 10, (215, 195, 155))
    cv.rect(x, y + h - 8, w, 8, SAND)


def scene_saudi(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (250, 225, 175), (240, 205, 150))
    _sun(cv, x + w - 34, y + 22, 13)
    # desert + transport plane
    cv.rect(x, y + h - 16, w, 16, SAND)
    cv.poly([(x, y + h - 16), (x + w // 3, y + h - 26),
             (x + w * 2 // 3, y + h - 16)], (235, 215, 170))
    cv.poly([(x + w // 2, y + h - 16), (x + w * 3 // 4, y + h - 24),
             (x + w, y + h - 16)], (230, 208, 160))
    px, py = x + w // 4, y + h // 3
    cv.ellipse(px + 30, py, 34, 9, (120, 130, 140))
    cv.poly([(px + 8, py - 2), (px - 8, py - 16), (px + 4, py + 2)],
            (100, 110, 120))
    cv.poly([(px + 24, py + 4), (px + 34, py + 16), (px + 44, py + 4)],
            (100, 110, 120))
    # troops boarding
    for i in range(4):
        _person(cv, px + 56 + i * 13, py + 30, 8, (90, 110, 70))
    # runway markings + second flag
    for i in range(6):
        cv.rect(x + 10 + i * (w - 20) // 5, y + h - 9, 12, 3, WHITE)
    cv.line(x + w - 18, y + h - 16, x + w - 18, y + h - 48, INK2, 2)
    cv.rect(x + w - 18, y + h - 48, 20, 12, (240, 200, 60))
    cv.rect(x + w - 18, y + h - 44, 20, 4, GREEN)
    # flag
    cv.line(x + 16, y + h - 16, x + 16, y + h - 52, INK2, 2)
    cv.rect(x + 16, y + h - 52, 24, 14, GREEN)


def scene_crete(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (170, 205, 235), (220, 235, 245))
    _sun(cv, x + w - 30, y + 20, 12)
    # sea + island coast
    cv.rect(x, y + h // 2, w, h // 2, SEA)
    cv.poly([(x, y + h // 2), (x + w // 3, y + h // 3),
             (x + w // 2, y + h // 2)], (200, 175, 130))
    # rescue boat
    bx, by = x + w // 2, y + h * 2 // 3
    cv.poly([(bx, by), (bx + 44, by), (bx + 36, by + 12),
             (bx + 8, by + 12)], (230, 120, 40))
    cv.rect(bx + 16, by - 10, 16, 10, WHITE)
    cv.line(bx + 24, by - 10, bx + 24, by - 22, INK2, 2)
    cv.rect(bx + 24, by - 22, 12, 7, RED)
    # small dinghy with people
    dx, dy = x + 18, y + h - 22
    cv.poly([(dx, dy), (dx + 34, dy), (dx + 28, dy + 8),
             (dx + 6, dy + 8)], (60, 60, 70))
    _person(cv, dx + 12, dy - 2, 6, (200, 80, 60))
    _person(cv, dx + 24, dy - 2, 6, (60, 90, 160))
    # second dinghy + lighthouse on the coast
    dx2, dy2 = x + w - 52, y + h - 18
    cv.poly([(dx2, dy2), (dx2 + 30, dy2), (dx2 + 24, dy2 + 7),
             (dx2 + 6, dy2 + 7)], (80, 70, 60))
    _person(cv, dx2 + 15, dy2 - 2, 6, (200, 160, 60))
    lx = x + w // 3 - 4
    cv.rect(lx, y + h // 3 - 16, 8, 22, WHITE)
    cv.rect(lx, y + h // 3 - 10, 8, 4, RED)
    cv.rect(lx - 1, y + h // 3 - 20, 10, 4, RED)
    for i in range(4):
        wy = y + h // 2 + 10 + i * 8
        for wx in range(x + 10 + (i % 2) * 12, x + w - 14, 28):
            cv.line(wx, wy, wx + 11, wy, (140, 185, 215), 2)


def scene_ecuador(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (200, 225, 240), (240, 240, 230))
    # Andes ridge
    cv.poly([(x, y + h), (x + w // 4, y + h // 3), (x + w // 2, y + h),
             ], (120, 140, 120))
    cv.poly([(x + w // 3, y + h), (x + w * 3 // 5, y + h // 4),
             (x + w, y + h)], (100, 125, 105))
    cv.poly([(x + w * 3 // 5 - 8, y + h // 4 + 8),
             (x + w * 3 // 5, y + h // 4), (x + w * 3 // 5 + 8,
             y + h // 4 + 8)], WHITE)
    # ballot box + queue
    cv.rect(x + w // 2 - 18, y + h - 34, 36, 28, (240, 200, 60))
    cv.rect(x + w // 2 - 18, y + h - 34, 36, 6, NAVY)
    cv.rect(x + w // 2 - 8, y + h - 46, 16, 12, WHITE)
    _person(cv, x + 26, y + h - 26, 9, (60, 90, 160))
    _person(cv, x + w - 26, y + h - 26, 9, (180, 60, 60))
    _person(cv, x + 42, y + h - 24, 8, (60, 140, 90))
    _person(cv, x + w - 42, y + h - 24, 8, (150, 100, 40))
    # tricolour on the box
    cv.rect(x + w // 2 - 18, y + h - 22, 36, 4, (240, 200, 60))
    cv.rect(x + w // 2 - 18, y + h - 18, 36, 3, NAVY)
    cv.rect(x + w // 2 - 18, y + h - 15, 36, 3, RED)


def scene_trump(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (190, 210, 235), (235, 240, 245))
    # Capitol dome
    cx = x + w // 3
    cv.rect(cx - 34, y + h - 30, 68, 22, (230, 225, 215))
    cv.ellipse(cx, y + h - 30, 26, 16, (210, 205, 195))
    cv.rect(cx - 2, y + h - 58, 4, 14, (190, 185, 175))
    cv.circle(cx, y + h - 60, 3, GOLD)
    for i in range(5):
        cv.rect(cx - 28 + i * 13, y + h - 28, 4, 18, (200, 195, 185))
    for i in range(4):
        cv.rect(cx - 22 + i * 13, y + h - 24, 6, 7, (120, 140, 170))
    cv.rect(cx - 34, y + h - 34, 68, 4, (200, 195, 185))
    # AI chip
    gx, gy, gs = x + w - 52, y + h // 3, 30
    cv.rect(gx, gy, gs, gs, (40, 60, 90))
    cv.rect(gx + 7, gy + 7, gs - 14, gs - 14, (70, 140, 190))
    for i in range(4):
        cv.rect(gx + 4 + i * 7, gy - 6, 3, 6, GOLD)
        cv.rect(gx + 4 + i * 7, gy + gs, 3, 6, GOLD)
        cv.rect(gx - 6, gy + 4 + i * 7, 6, 3, GOLD)
        cv.rect(gx + gs, gy + 4 + i * 7, 6, 3, GOLD)
    # question marks of pushback
    draw_text(cv, gx + 8, gy - 26, "?", "SERIF", 20, RED)
    draw_text(cv, cx + 30, y + 12, "?", "SERIF", 16, RED)
    # stars + circuit traces from the chip
    for i in range(4):
        cv.line(gx + gs + 6, gy + 5 + i * 7, gx + gs + 18,
                gy + 5 + i * 7, GOLD, 2)
        cv.circle(gx + gs + 20, gy + 5 + i * 7, 2, GOLD)
    draw_text(cv, x + 14, y + 10, "*", "SERIF", 16, NAVY)
    draw_text(cv, x + 30, y + 16, "*", "SERIF", 12, NAVY)
    cv.rect(x, y + h - 8, w, 8, (150, 160, 140))


def scene_luxon(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (185, 215, 240), (235, 242, 248))
    # Beehive parliament (Wellington)
    bx = x + w // 2
    for i, (bw, bh) in enumerate(((56, 12), (46, 12), (36, 12),
                                  (26, 10))):
        cv.rect(bx - bw // 2, y + h - 16 - (i + 1) * 11, bw, bh,
                (215, 200, 170))
    cv.rect(bx - 3, y + h - 16 - 4 * 11 - 12, 6, 12, (190, 175, 145))
    # hills + harbour
    cv.poly([(x, y + h), (x + w // 4, y + h // 2), (x + w // 2, y + h)],
            (110, 150, 110))
    cv.poly([(x + w // 2, y + h), (x + w * 3 // 4, y + h // 2),
             (x + w, y + h)], (95, 140, 100))
    cv.rect(x, y + h - 8, w, 8, SEA)
    # handshake table
    _person(cv, bx - 40, y + h - 24, 8, NAVY)
    _person(cv, bx + 40, y + h - 24, 8, (60, 130, 90))


def scene_southsudan(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (250, 225, 175), (245, 215, 165))
    _sun(cv, x + 28, y + 20, 12)
    # registration tent
    tx, tw = x + w // 4, w // 2
    cv.poly([(tx - 6, y + h // 2), (tx + tw // 2, y + h // 5),
             (tx + tw + 6, y + h // 2)], (240, 235, 220))
    cv.rect(tx, y + h // 2, tw, h // 2 - 10, (235, 228, 210))
    cv.rect(tx + tw // 2 - 10, y + h // 2 + 6, 20, h // 2 - 16,
            (120, 100, 80))
    # queue of voters
    for i in range(4):
        _person(cv, tx + tw + 14 + i * 13, y + h - 24, 8,
                (180, 70, 60) if i % 2 else (60, 90, 160))
    # ballot card held up + flag on tent
    cv.rect(tx + tw + 10, y + h - 52, 12, 15, WHITE)
    cv.line(tx + tw // 2, y + h // 5, tx + tw // 2, y + h // 5 - 14,
            INK2, 2)
    cv.rect(tx + tw // 2, y + h // 5 - 14, 16, 5, RED)
    cv.rect(tx + tw // 2, y + h // 5 - 9, 16, 4, GOLD)
    cv.rect(tx + tw // 2, y + h // 5 - 5, 16, 4, GREEN)
    cv.rect(x, y + h - 8, w, 8, SAND)


def scene_cygnus(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (30, 45, 80), (90, 120, 170))
    # stars
    for i in range(14):
        sx = x + 8 + (i * 37) % (w - 16)
        sy = y + 6 + (i * 23) % (h // 2)
        cv.rect(sx, sy, 2, 2, WHITE)
    # rocket
    rx = x + w // 2
    cv.rect(rx - 6, y + 14, 12, h - 44, (235, 235, 240))
    cv.poly([(rx - 6, y + 14), (rx, y + 2), (rx + 6, y + 14)],
            (200, 60, 50))
    cv.circle(rx, y + 30, 3, (70, 140, 190))
    cv.poly([(rx - 6, y + h - 30), (rx - 16, y + h - 16),
             (rx - 6, y + h - 16)], (200, 60, 50))
    cv.poly([(rx + 6, y + h - 30), (rx + 16, y + h - 16),
             (rx + 6, y + h - 16)], (200, 60, 50))
    # flame + smoke
    cv.poly([(rx - 5, y + h - 30), (rx, y + h - 8),
             (rx + 5, y + h - 30)], (250, 170, 60))
    cv.poly([(rx - 3, y + h - 30), (rx, y + h - 16),
             (rx + 3, y + h - 30)], (255, 220, 130))
    _cloud(cv, rx - 18, y + h - 12, 14, (200, 205, 215))
    _cloud(cv, rx + 18, y + h - 12, 14, (200, 205, 215))
    _cloud(cv, rx - 30, y + h - 8, 10, (185, 190, 200))
    _cloud(cv, rx + 30, y + h - 8, 10, (185, 190, 200))
    # gantry tower
    cv.rect(rx - 26, y + 18, 4, h - 34, (150, 155, 165))
    for i in range(4):
        cv.line(rx - 26, y + 26 + i * 12, rx - 8, y + 26 + i * 12,
                (150, 155, 165), 2)
    # ISS silhouette top right
    ix, iy = x + w - 44, y + 16
    cv.rect(ix, iy + 6, 30, 5, (200, 205, 215))
    cv.rect(ix + 12, iy, 6, 16, (180, 185, 195))
    cv.rect(ix - 8, iy + 7, 8, 3, (90, 130, 190))
    cv.rect(ix + 30, iy + 7, 8, 3, (90, 130, 190))


SCENES = {
    "spain": scene_spain, "taiwan": scene_taiwan,
    "kharkiv": scene_kharkiv, "israel": scene_israel,
    "saudi": scene_saudi, "crete": scene_crete,
    "ecuador": scene_ecuador, "trump": scene_trump,
    "luxon": scene_luxon, "southsudan": scene_southsudan,
    "cygnus": scene_cygnus,
}

# simplified continent polygons (fractions of map box)
CONTINENTS = [
    [(0.03, 0.24), (0.07, 0.16), (0.13, 0.12), (0.20, 0.13),
     (0.26, 0.17), (0.28, 0.24), (0.25, 0.31), (0.27, 0.36),
     (0.22, 0.40), (0.18, 0.44), (0.14, 0.41), (0.10, 0.36),
     (0.06, 0.32), (0.04, 0.28)],                                    # N America
    [(0.21, 0.47), (0.26, 0.45), (0.30, 0.50), (0.31, 0.58),
     (0.28, 0.70), (0.25, 0.79), (0.22, 0.81), (0.20, 0.70),
     (0.20, 0.57)],                                                  # S America
    [(0.44, 0.20), (0.46, 0.14), (0.50, 0.11), (0.54, 0.13),
     (0.57, 0.18), (0.55, 0.24), (0.57, 0.28), (0.53, 0.31),
     (0.49, 0.30), (0.46, 0.27), (0.44, 0.24)],                       # Europe
    [(0.45, 0.35), (0.50, 0.32), (0.56, 0.33), (0.60, 0.38),
     (0.61, 0.45), (0.58, 0.55), (0.56, 0.66), (0.52, 0.73),
     (0.49, 0.70), (0.47, 0.60), (0.45, 0.48), (0.44, 0.40)],         # Africa
    [(0.57, 0.16), (0.64, 0.11), (0.74, 0.08), (0.84, 0.10),
     (0.91, 0.16), (0.93, 0.24), (0.89, 0.32), (0.84, 0.36),
     (0.80, 0.44), (0.75, 0.40), (0.70, 0.44), (0.66, 0.38),
     (0.62, 0.32), (0.59, 0.24)],                                    # Asia
    [(0.77, 0.46), (0.82, 0.45), (0.87, 0.48), (0.90, 0.54),
     (0.88, 0.60), (0.83, 0.62), (0.78, 0.57), (0.76, 0.51)],         # SEAsia
    [(0.82, 0.66), (0.88, 0.63), (0.94, 0.65), (0.96, 0.71),
     (0.93, 0.78), (0.87, 0.81), (0.82, 0.76)],                       # Oceania
]

# label offsets (dx, dy in map px) for clustered pins; a dot stays
# on the true location with a leader line to the numbered circle
PIN_OFFSETS = {
    3: (-26, 16),    # Madrid
    4: (24, 18),     # Bologna
    5: (-24, -18),   # London
    6: (26, 22),     # Crete
    7: (28, -16),    # Kharkiv
    8: (-26, 20),    # Tel Aviv
    9: (30, 14),     # Riyadh
    10: (28, -14),   # Lusail
    13: (-28, 16),   # Jakarta
    14: (26, 20),    # Bogor
    15: (30, -6),    # Banjarnegara
    1: (-24, -14),   # Washington DC
    19: (26, 18),    # Cape Canaveral
}


# ---- page furniture ------------------------------------------------
def tag_chip(cv, x, y, tag, size=11):
    col = TAG_COLORS[tag]
    tw = int(text_width(tag, "SANSB", size)) + 12
    cv.rect(int(x), int(y), tw, int(size) + 8, col)
    draw_text(cv, int(x) + 6, int(y) + 3, tag, "SANSB", size, WHITE)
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


def draw_map(cv, x, y, w, h, pins):
    cv.rect(x, y, w, h, (214, 228, 238))
    cv.rect(x, y, w, 2, INK)
    cv.rect(x, y + h - 2, w, 2, INK)
    cv.rect(x, y, 2, h, INK)
    cv.rect(x + w - 2, y, 2, h, INK)
    for poly in CONTINENTS:
        pts = [(x + int(fx * w), y + int(fy * h)) for fx, fy in poly]
        cv.poly(pts, (196, 180, 140))
    for (n, lon, lat) in pins:
        px = x + int((lon + 180) / 360 * w)
        py = y + int((90 - lat) / 180 * h)
        px = max(x + 9, min(x + w - 9, px))
        py = max(y + 9, min(y + h - 9, py))
        dx, dy = PIN_OFFSETS.get(n, (0, 0))
        lx = max(x + 11, min(x + w - 11, px + dx))
        ly = max(y + 11, min(y + h - 11, py + dy))
        if dx or dy:
            cv.line(px, py, lx, ly, RED, 1)
            cv.circle(px, py, 3, RED)
        cv.circle(lx, ly, 10, RED)
        cv.circle(lx, ly, 10, RED)
        s = str(n)
        tw = text_width(s, "SANSB", 10)
        draw_text(cv, lx - int(tw) // 2, ly - 6, s, "SANSB", 10, WHITE)


def hero_card(cv, x, y, w, h, story):
    (n, tier, region, field, kicker, head, body, source, tag,
     scene, lon, lat) = story
    card_frame(cv, x, y, w, h)
    # region colour bar on the left edge
    cv.rect(x + 2, y + 2, 6, h - 4, REGION_COLORS.get(region, NAVY))
    # scene panel across the top, taller than main cards
    sh = 176
    SCENES[scene](cv, x + 8, y + 2, w - 10, sh)
    num_badge(cv, x + 30, y + 26, n, size=19)
    tx = x + 18
    tw = w - 29
    ty = y + sh + 13
    draw_text(cv, tx, ty, kicker, "SANSB", 13, RED)
    tag_chip(cv, x + w - 11 - int(text_width(tag, "SANSB", 12)) - 12,
             ty - 2, tag, size=12)
    ty += 23
    ty = draw_wrapped(cv, tx, ty, head, "SERIF", 30, INK, tw,
                      33, max_lines=2)
    ty += 2
    draw_text(cv, tx, ty, "%s · %s" % (region, field.upper()),
              "SANSB", 11, MUTED)
    ty += 17
    draw_wrapped(cv, tx, ty, body, "SERIFR", 15.5, INK2, tw,
                 19, max_lines=6)
    draw_text(cv, tx, y + h - 20, source, "SANS", 11.5, MUTED)


def main_card(cv, x, y, w, h, story):
    (n, tier, region, field, kicker, head, body, source, tag,
     scene, lon, lat) = story
    card_frame(cv, x, y, w, h)
    cv.rect(x + 2, y + 2, 5, h - 4, REGION_COLORS.get(region, NAVY))
    sh = 108
    SCENES[scene](cv, x + 7, y + 2, w - 9, sh)
    num_badge(cv, x + 26, y + 22, n, size=17)
    tx = x + 15
    tw = w - 24
    ty = y + sh + 10
    draw_text(cv, tx, ty, kicker, "SANSB", 11, RED)
    tag_chip(cv, x + w - 9 - int(text_width(tag, "SANSB", 10)) - 12,
             ty - 2, tag, size=10)
    ty += 19
    ty = draw_wrapped(cv, tx, ty, head, "SERIF", 21, INK, tw,
                      23, max_lines=2)
    ty += 1
    draw_text(cv, tx, ty, "%s · %s" % (region, field.upper()),
              "SANSB", 10, MUTED)
    ty += 15
    draw_wrapped(cv, tx, ty, body, "SERIFR", 13.5, INK2, tw,
                 16, max_lines=5)
    draw_text(cv, tx, y + h - 16, source, "SANS", 10.5, MUTED)



TIMELINE = [
    ("08:00", "Spain polls open"),
    ("12:35", "Prabowo at Golkar, Bogor"),
    ("15:47", "Cygnus XL liftoff"),
    ("16:00", "Qatar GP lights out"),
    ("19:00", "Spain polls close"),
]

DATE_CHECK = (
    "Every story above happened or was first reported on Sunday "
    "29 November 2026. Left out as other days' news: Kunar school "
    "blast (Sat 28), Kamchatka M6.7 (28 Nov 13:15 UTC), Taiwan's "
    "vote itself (Sat 28 — Beijing's reply is 29 Nov), Myanmar "
    "strikes (26 + 28 Nov), Palmeiras final (Sat 28), Norse "
    "bankruptcy (Fri 27), Cairo tanker fire (25 Nov)."
)


def build():
    cv = Canvas(W, H, PAPER)
    m = 24
    iw = W - 2 * m
    gap = 10

    heroes = [s for s in STORIES if s[1] == 1]
    mains = [s for s in STORIES if s[1] == 2]
    extras = [s for s in STORIES if s[1] == 3]
    regions = {s[2] for s in STORIES}
    fields = {s[3] for s in STORIES}
    pictured = sum(1 for s in STORIES if s[9])

    # ---- masthead ----
    y = 14
    draw_text(cv, m, y, "THE WORLD IN ONE DAY", "SANSB", 15, INK)
    right = ("%d STORIES · %d REGIONS · %d FIELDS · %d DRAWN SCENES · "
             "ALL HAPPENED OR FIRST REPORTED ON SUN 29 NOV 2026"
             % (len(STORIES), len(regions), len(fields), pictured))
    rw = text_width(right, "SANSB", 11)
    draw_text(cv, m + iw - int(rw), y + 2, right, "SANSB", 11, INK)
    y += 22
    cv.rect(m, y, iw, 3, INK)
    y += 8
    date_s = "Sunday 29 November 2026"
    ds = fit_size(date_s, "SERIF", 68, iw)
    draw_centered(cv, W // 2, y, date_s, "SERIF", ds, INK)
    y += ds + 8
    sub = ("Spain turns right after eight years · Beijing answers "
           "Taiwan's vote · Russia claims a Kharkiv factory strike")
    draw_centered(cv, W // 2, y, sub, "SERIFR", 17, RED)
    y += 26
    cv.rect(m, y, iw, 2, INK)
    y += 8

    # ---- UTC timeline strip ----
    cv.rect(m, y, iw, 30, NAVY)
    draw_text(cv, m + 10, y + 7, "SUNDAY IN UTC", "SANSB", 13, WHITE)
    tx = m + 150
    for t, label in TIMELINE:
        draw_text(cv, tx, y + 8, t, "SANSB", 12, (250, 210, 120))
        tx += int(text_width(t, "SANSB", 12)) + 6
        draw_text(cv, tx, y + 8, label, "SANS", 12, WHITE)
        tx += int(text_width(label, "SANS", 12)) + 18
    y += 38

    # ---- regional bar ----
    counts = {}
    for s in STORIES:
        counts[s[2]] = counts.get(s[2], 0) + 1
    cx = m
    for name in REGION_ORDER:
        label = "%s %d" % (name, counts.get(name, 0))
        tw = int(text_width(label, "SANSB", 12)) + 16
        cv.rect(cx, y, tw, 22, REGION_COLORS.get(name, NAVY))
        draw_text(cv, cx + 8, y + 4, label, "SANSB", 12, WHITE)
        cx += tw + 6
    y += 30

    # ---- statistics row ----
    kw = iw // len(STATS)
    for i, (num, label, ctx) in enumerate(STATS):
        kx = m + i * kw
        if i:
            cv.rect(kx - 1, y + 2, 2, 72, (200, 192, 172))
        nw = text_width(num, "SERIF", 40)
        draw_text(cv, kx + (kw - int(nw)) // 2, y, num, "SERIF", 40, INK)
        lw = wrap(label, "SANSB", 10.5, kw - 12)
        ly = y + 44
        for ln in lw[:2]:
            tw = text_width(ln, "SANSB", 10.5)
            draw_text(cv, kx + (kw - int(tw)) // 2, ly, ln, "SANSB",
                      10.5, INK2)
            ly += 13
        cw = wrap(ctx, "SANS", 10, kw - 12)
        for ln in cw[:2]:
            tw = text_width(ln, "SANS", 10)
            draw_text(cv, kx + (kw - int(tw)) // 2, ly, ln, "SANS", 10,
                      MUTED)
            ly += 12
    y += 88
    cv.rect(m, y, iw, 2, INK)
    y += 9

    # ---- heroes: 3 across ----
    hw = (iw - 2 * gap) // 3
    hh = 470
    for i, story in enumerate(heroes):
        hero_card(cv, m + i * (hw + gap), y, hw, hh, story)
    y += hh + gap

    # ---- main grid: 4 across x 2 rows ----
    gw = (iw - 3 * gap) // 4
    gh = 330
    for r in range(2):
        for c in range(4):
            main_card(cv, m + c * (gw + gap), y + r * (gh + gap), gw,
                      gh, mains[r * 4 + c])
    y += 2 * gh + gap + gap

    # ---- bottom: ALSO list (left) + world map (right) ----
    draw_text(cv, m, y, "ALSO ON SUNDAY 29 NOVEMBER — 8 MORE DATED "
              "STORIES", "SERIF", 18, INK)
    y += 25
    cv.rect(m, y, iw, 2, INK)
    y += 9
    map_w = 640
    list_w = iw - map_w - gap
    col_w = (list_w - gap) // 2
    per_col = (len(extras) + 1) // 2
    ly = y
    for i, s in enumerate(extras):
        (n, tier, region, field, kicker, head, body, source, tag,
         scene, lon, lat) = s
        col = i // per_col
        row = i % per_col
        x = m + col * (col_w + gap)
        yy = y + row * 88
        cv.rect(x, yy + 2, 5, 52, REGION_COLORS.get(region, NAVY))
        draw_text(cv, x + 10, yy, str(n), "SANSB", 15, RED)
        tx = x + 40
        tw = int(text_width(tag, "SANSB", 9.5)) + 12
        tag_chip(cv, x + col_w - tw, yy - 1, tag, size=9.5)
        draw_wrapped(cv, tx, yy, head, "SERIF", 15.5, INK,
                     col_w - 40 - tw - 8, 17, max_lines=2)
        text = "%s (%s)" % (body, source)
        draw_wrapped(cv, tx, yy + 36, text, "SERIFR", 11.5, INK2,
                     col_w - 40, 13.5, max_lines=3)
        ly = max(ly, yy + 84)
    mx = m + list_w + gap
    draw_text(cv, mx, y - 2, "WHERE IT HAPPENED — 19 PINS", "SANSB",
              13, INK)
    pins = [(s[0], s[10], s[11]) for s in STORIES]
    draw_map(cv, mx, y + 20, map_w, 330, pins)
    draw_text(cv, mx, y + 354, "pins match the card numbers 1-19 · "
              "dots mark the true locations", "SANS", 10.5, MUTED)
    y = max(ly, y + 372) + 6

    # ---- footer: legend + date check ----
    cv.rect(m, y, iw, 2, INK)
    y += 7
    draw_text(cv, m, y, "VERIFICATION:", "SANSB", 11, INK)
    fx = m + int(text_width("VERIFICATION: ", "SANSB", 11)) + 4
    for tag in ("OFFICIAL", "CONFIRMED", "REPORTED", "CLAIM",
                "DISPUTED"):
        fx += tag_chip(cv, fx, y - 2, tag, size=10) + 6
    note = "All times UTC · provisional figures labelled"
    nw = text_width(note, "SANS", 10.5)
    draw_text(cv, m + iw - int(nw), y, note, "SANS", 10.5, MUTED)
    y += 24
    fh = 58
    cv.rect(m, y, iw, fh, (250, 240, 235))
    cv.rect(m, y, iw, 2, RED)
    cv.rect(m, y + fh - 2, iw, 2, RED)
    cv.rect(m, y, 2, fh, RED)
    cv.rect(m + iw - 2, y, 2, fh, RED)
    cv.rect(m, y, 96, fh, RED)
    draw_text(cv, m + 10, y + 10, "DATE", "SANSB", 15, WHITE)
    draw_text(cv, m + 10, y + 30, "CHECK", "SANSB", 15, WHITE)
    draw_wrapped(cv, m + 108, y + 7, DATE_CHECK, "SANS", 11, INK2,
                 iw - 122, 13, max_lines=4)
    y += fh

    assert y <= H - 8, "layout overflow: y=%d H=%d" % (y, H)
    return cv


def main():
    cv = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, cv, OUT_W, OUT_H)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
