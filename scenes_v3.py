"""Third-generation illustrations for news-image-20261129.

Fresh compositions, light broadsheet palette. 11 pictured
scenes + 18 mini thumbs for the ALSO ON SUNDAY stories.
All original procedural drawings; helpers from scenes_champ.
Scenes receive canvas-pixel coordinates (x, y, w, h) and must
stay inside their box (no clipping).
"""
import math

from scenes_champ import (
    _sky, _sun, _cloud, _person, _crowd, _flag, _windows,
    _tree, _waves, _smoke, _stars, _mountains, _ship, _jet,
    draw_world_map, CONTINENTS, PIN_OFFSETS,
)


# ---------------- pictured scenes (new compositions) ----------------

def scene_spain_chamber(cv, x, y, w, h):
    """Congress chamber interior: curved seat rows, party blocks."""
    cv.vgrad(x, y, w, h, (58, 46, 66), (30, 24, 38))
    cv.rect(x + w // 3, y + h // 12, w // 3, h // 3, (84, 68, 92))
    cv.circle(x + w // 2, y + h // 4, h // 12, (212, 172, 66))
    cv.rect(x + w // 2 - 2, y + h // 4, 4, h // 10, (160, 120, 40))
    cv.rect(x + w // 2 - w // 18, y + h // 2, w // 9, h // 6,
            (96, 64, 40))
    _person(cv, x + w // 2, y + h // 2, h // 5, (40, 40, 52))
    cx, cy = x + w // 2, y + h // 2
    parties = [((52, 96, 196), 132), ((196, 52, 64), 116),
               ((52, 150, 84), 52), ((140, 140, 150), 50)]
    total = 350
    for row in range(5):
        r = int(h * (0.34 + row * 0.13))
        n = 26 + row * 6
        for i in range(n):
            frac = i / n
            col = parties[-1][0]
            acc = 0
            for pc, seats in parties:
                acc += seats / total
                if frac <= acc:
                    col = pc
                    break
            ang = math.radians(200 - frac * 220)
            px = int(cx + r * 1.9 * math.cos(ang))
            py = int(cy + r * math.sin(ang) * 0.9)
            if y + 4 < py < y + h - 4 and x + 2 < px < x + w - 2:
                cv.circle(px, py, max(2, h // 40), col)
    cv.rect(x, y + h - h // 10, w, h // 10, (44, 34, 50))


def scene_taiwan_strait(cv, x, y, w, h):
    """Aerial strait: two coasts, patrol ships, dashed median line."""
    cv.vgrad(x, y, w, h, (70, 130, 180), (46, 96, 150))
    cv.poly([(x, y), (x + w // 5, y), (x + w // 7, y + h),
             (x, y + h)], (96, 150, 92))
    cv.poly([(x + w, y), (x + w * 4 // 5, y),
             (x + w * 6 // 7, y + h), (x + w, y + h)],
            (110, 164, 100))
    _mountains(cv, x, y + h // 8, w // 6, h // 4, (84, 130, 80))
    _mountains(cv, x + w * 5 // 6, y + h // 8, w // 6, h // 4,
               (92, 142, 86))
    for i in range(7):
        yy = y + i * h // 7
        cv.rect(x + w // 2 - 2, yy, 4, h // 14, (240, 240, 230))
    _ship(cv, x + w // 3, y + h // 3, w // 7, h // 10, (70, 78, 92),
          (196, 52, 64))
    _ship(cv, x + w * 3 // 5, y + h * 3 // 5, w // 8, h // 11,
          (86, 94, 108), (52, 96, 196))
    _ship(cv, x + w * 2 // 5, y + h * 4 // 5, w // 9, h // 12,
          (70, 78, 92), (196, 52, 64))
    _jet(cv, x + w * 3 // 5, y + h // 7, w // 9, (52, 58, 72))
    _jet(cv, x + w * 2 // 3, y + h // 5, w // 11, (52, 58, 72))
    _waves(cv, x + w // 4, y + h - h // 8, w // 2, 2, (120, 180, 220))
    _cloud(cv, x + w // 3, y + h // 10, w // 6, (240, 246, 252), 200)


def scene_kharkiv_street(cv, x, y, w, h):
    """Street level: factory gate, damaged block, fire crew."""
    _sky(cv, x, y, w, h, (150, 164, 182), (196, 202, 210))
    _smoke(cv, x + w * 3 // 5, y + h // 6, h // 5, (90, 92, 100), 170)
    _smoke(cv, x + w * 2 // 3, y + h // 5, h // 6, (110, 112, 120),
           150)
    ground = y + h * 4 // 5
    cv.rect(x + w // 8, y + h // 4, w // 2, ground - y - h // 4,
            (128, 116, 108))
    _windows(cv, x + w // 8 + 6, y + h // 4 + 6, w // 2 - 12,
             ground - y - h // 4 - 12, 4, 3, (52, 56, 66))
    cv.circle(x + w * 3 // 8, y + h // 2, h // 9, (40, 36, 36))
    cv.circle(x + w * 3 // 8, y + h // 2, h // 14, (240, 120, 40))
    cv.circle(x + w * 3 // 8, y + h // 2, h // 22, (250, 200, 90))
    cv.rect(x + w * 5 // 8, y + h // 8, w // 16, ground - y - h // 8,
            (140, 84, 72))
    cv.rect(x + w * 5 // 8 - 2, y + h // 8, w // 16 + 4, h // 20,
            (110, 64, 54))
    cv.rect(x + w // 16, ground - h // 5, 4, h // 5, (70, 74, 84))
    cv.rect(x + w // 16, ground - h // 5, w // 5, h // 16,
            (240, 240, 235))
    cv.rect(x, ground, w, h - (ground - y), (84, 86, 94))
    cv.rect(x, ground + h // 16, w, 3, (240, 240, 230))
    tx, ty = x + w * 3 // 4, ground - h // 6
    cv.rect(tx, ty, w // 6, h // 7, (196, 52, 48))
    cv.rect(tx + w // 9, ty - h // 12, w // 18, h // 12, (170, 44, 40))
    cv.circle(tx + w // 24, ground - 2, h // 22, (30, 30, 34))
    cv.circle(tx + w // 8, ground - 2, h // 22, (30, 30, 34))
    for i in range(9):
        t = i / 8
        wx = int(tx - t * w // 3)
        wy = int(ty - h // 10 - (1 - (2 * t - 1) ** 2) * h // 6)
        cv.circle(wx, wy, 3, (150, 200, 240))
    _person(cv, tx - w // 16, ground, h // 4, (60, 60, 66))
    _person(cv, tx - w // 8, ground, h // 4, (60, 60, 66))
    for dx in (w // 6, w // 4, w * 2 // 5):
        cv.poly([(x + dx, ground), (x + dx + 10, ground - 6),
                 (x + dx + 18, ground)], (96, 92, 88))


def scene_israel_table(cv, x, y, w, h):
    """Negotiating table: two leaders, flags, papers."""
    cv.vgrad(x, y, w, h, (226, 220, 204), (196, 188, 168))
    cv.rect(x + w // 4, y + h // 10, w // 2, h // 2, (240, 236, 222))
    cv.rect(x + w // 2 - 2, y + h // 10, 4, h // 2, (170, 160, 140))
    _flag(cv, x + w // 10, y + h // 8, w // 7, h // 6,
          [(36, 84, 180), (240, 240, 240), (36, 84, 180)])
    _flag(cv, x + w * 4 // 5, y + h // 8, w // 7, h // 6,
          [(36, 84, 180), (240, 240, 240), (36, 84, 180)])
    ground = y + h * 4 // 5
    cv.rect(x + w // 6, ground - h // 7, w * 2 // 3, h // 16,
            (96, 64, 40))
    cv.rect(x + w // 6 + 6, ground - h // 7 + h // 16, 6,
            h // 7 - h // 16, (80, 52, 32))
    cv.rect(x + w * 5 // 6 - 12, ground - h // 7 + h // 16, 6,
            h // 7 - h // 16, (80, 52, 32))
    cv.rect(x + w // 3, ground - h // 7 - 4, w // 9, 4, (250, 250, 246))
    cv.rect(x + w * 3 // 5, ground - h // 7 - 4, w // 9, 4,
            (250, 250, 246))
    _person(cv, x + w // 4, ground, h * 2 // 5, (34, 38, 56))
    _person(cv, x + w * 3 // 4, ground, h * 2 // 5, (52, 44, 40))
    _person(cv, x + w // 8, ground, h // 3, (70, 74, 88))
    _person(cv, x + w * 7 // 8, ground, h // 3, (70, 74, 88))
    cv.rect(x, ground, w, h - (ground - y), (150, 138, 116))


def scene_saudi_aircraft(cv, x, y, w, h):
    """Transport aircraft on dawn runway, troops boarding."""
    _sky(cv, x, y, w, h, (250, 196, 130), (240, 150, 110))
    _sun(cv, x + w // 6, y + h // 4, h // 9, (252, 214, 120))
    ground = y + h * 3 // 4
    cv.rect(x, ground, w, h - (ground - y), (120, 110, 100))
    cv.rect(x, ground + h // 12, w, 3, (240, 240, 230))
    ax, ay = x + w // 4, ground - h // 3
    aw = w // 2
    cv.rect(ax, ay, aw, h // 6, (88, 96, 108))
    cv.poly([(ax + aw, ay), (ax + aw + w // 10, ay + h // 16),
             (ax + aw, ay + h // 6)], (88, 96, 108))
    cv.poly([(ax, ay), (ax - w // 14, ay - h // 5),
             (ax + w // 12, ay - h // 5), (ax + w // 12, ay)],
            (76, 84, 96))
    cv.rect(ax - w // 14 + 3, ay - h // 5 + 3, w // 16, h // 12,
            (36, 120, 70))
    cv.rect(ax - w // 14 + 3, ay - h // 5 + 3 + h // 12, w // 16,
            h // 12, (240, 240, 240))
    for i in range(6):
        cv.rect(ax + w // 10 + i * w // 14, ay + h // 16, w // 22,
                h // 22, (200, 220, 240))
    cv.poly([(ax, ay + h // 6), (ax - w // 8, ground),
             (ax + w // 14, ground), (ax + w // 14, ay + h // 6)],
            (70, 78, 90))
    cv.circle(ax + w // 8, ground - 2, h // 18, (30, 30, 34))
    cv.circle(ax + aw - w // 8, ground - 2, h // 18, (30, 30, 34))
    for i in range(4):
        _person(cv, ax - w // 10 - i * w // 16, ground, h // 4,
                (92, 96, 70))
    cv.rect(x + w * 4 // 5, ground - h // 9, w // 9, h // 9,
            (140, 116, 80))
    cv.rect(x + w * 4 // 5 + 4, ground - h // 9 - h // 12, w // 11,
            h // 12, (150, 124, 86))


def scene_crete_rescue(cv, x, y, w, h):
    """Coast guard cutter alongside migrant dinghy, life ring."""
    _sky(cv, x, y, w, h, (140, 190, 230), (200, 228, 246))
    _sun(cv, x + w * 4 // 5, y + h // 5, h // 10, (252, 226, 130))
    _cloud(cv, x + w // 4, y + h // 8, w // 5, (250, 252, 255), 220)
    sea = y + h * 3 // 5
    cv.vgrad(x, sea, w, h - (sea - y), (52, 120, 180), (36, 90, 150))
    _waves(cv, x, sea + h // 12, w, 2, (140, 200, 240))
    _ship(cv, x + w // 12, sea - h // 14, w // 3, h // 9,
          (240, 244, 248), (196, 52, 48))
    dx = x + w * 3 // 5
    cv.poly([(dx, sea + h // 12), (dx + w // 4, sea + h // 12),
             (dx + w // 5, sea + h // 6), (dx + w // 20,
             sea + h // 6)], (230, 120, 40))
    for i in range(5):
        _person(cv, dx + w // 20 + i * w // 22, sea + h // 10,
                h // 6, (240, 150, 40))
    cv.circle(x + w // 2, sea + h // 10, h // 14, (240, 240, 240))
    cv.circle(x + w // 2, sea + h // 10, h // 22, (52, 120, 180))
    cv.rect(x + w // 2 - h // 14, sea + h // 10 - 3, h // 7, 6,
            (220, 60, 50))
    cv.line(x + w // 3, sea, dx + w // 16, sea + h // 10,
            (240, 230, 200), 2)
    cv.poly([(x + w * 6 // 7, sea), (x + w, sea - h // 8),
             (x + w, sea)], (120, 140, 96))


def scene_ecuador_polling(cv, x, y, w, h):
    """Polling station: booths, ballot box, queue."""
    cv.vgrad(x, y, w, h, (238, 234, 222), (214, 208, 192))
    ground = y + h * 4 // 5
    cv.rect(x + w // 6, y + h // 10, w * 2 // 3, h // 8, (36, 84, 180))
    cv.rect(x + w // 6, y + h // 10 + h // 16, w * 2 // 3, 3,
            (240, 200, 60))
    for i in range(3):
        bx = x + w // 10 + i * w // 5
        cv.rect(bx, ground - h // 3, w // 7, h // 3, (200, 196, 186))
        cv.rect(bx, ground - h // 3, w // 7, h // 10, (170, 166, 156))
        cv.rect(bx + w // 14 - 3, ground - h // 5, 6, h // 5,
                (120, 116, 106))
    bx = x + w * 3 // 5
    cv.rect(bx, ground - h // 4, w // 6, h // 4, (60, 90, 160))
    cv.rect(bx + w // 24, ground - h // 4 - 3, w // 12, 4, (30, 44, 80))
    cv.rect(bx + w // 20, ground - h // 4 - h // 8, w // 16, h // 8,
            (250, 250, 246))
    _person(cv, bx + w // 4, ground, h * 2 // 5, (150, 60, 90))
    cv.circle(bx + w // 4 + w // 18, ground - h * 2 // 5, 3,
              (60, 40, 120))
    for i, col in enumerate(((70, 110, 170), (170, 90, 60),
                             (90, 150, 90))):
        _person(cv, x + w // 8 + i * w // 12, ground, h // 3, col)
    cv.rect(x + w * 5 // 6, ground - h // 6, w // 8, h // 6,
            (120, 90, 60))
    _person(cv, x + w * 5 // 6 + w // 16, ground - h // 6, h // 4,
            (50, 54, 70))
    cv.rect(x, ground, w, h - (ground - y), (170, 162, 146))


def scene_usa_hearing(cv, x, y, w, h):
    """Congressional hearing room: dais, microphones, chip placard."""
    cv.vgrad(x, y, w, h, (120, 96, 74), (84, 66, 50))
    for i in range(3):
        cv.rect(x + w // 8 + i * w // 3, y + h // 12, w // 16,
                h * 3 // 5, (214, 204, 184))
    _flag(cv, x + w * 2 // 5, y + h // 8, w // 5, h // 7,
          [(160, 40, 50), (240, 240, 240), (36, 60, 140)])
    ground = y + h * 4 // 5
    cv.rect(x + w // 10, ground - h // 4, w * 4 // 5, h // 8,
            (96, 64, 40))
    for i in range(4):
        mx = x + w // 5 + i * w // 6
        _person(cv, mx, ground - h // 8, h // 4, (34, 38, 56))
        cv.line(mx, ground - h // 4, mx + 6, ground - h // 4 - h // 10,
                (30, 30, 34), 2)
        cv.circle(mx + 6, ground - h // 4 - h // 10, 3, (30, 30, 34))
    cv.rect(x + w // 3, ground - h // 12, w // 3, h // 12, (80, 54, 34))
    _person(cv, x + w // 2, ground, h // 3, (44, 48, 64))
    px, py = x + w * 3 // 4, ground - h // 3
    cv.rect(px, py, w // 7, h // 5, (36, 120, 90))
    cv.rect(px + w // 28, py + h // 20, w // 14, h // 10,
            (200, 230, 210))
    for i in range(4):
        cv.rect(px + 3 + i * w // 28, py - 4, 3, 4, (180, 180, 180))
        cv.rect(px + 3 + i * w // 28, py + h // 5, 3, 4, (180, 180, 180))
    cv.rect(x, ground, w, h - (ground - y), (110, 88, 64))


def scene_nz_handshake(cv, x, y, w, h):
    """Two leaders shake hands before the Beehive, flags, harbour."""
    _sky(cv, x, y, w, h, (170, 210, 240), (220, 238, 250))
    _sun(cv, x + w * 5 // 6, y + h // 5, h // 10, (252, 226, 130))
    ground = y + h * 4 // 5
    bx = x + w // 6
    for i in range(5):
        tw = w // 4 - i * w // 24
        cv.rect(bx + (w // 4 - tw) // 2, ground - h // 8 - i * h // 9,
                tw, h // 10, (196, 186, 166))
    cv.rect(bx + w // 8 - 2, ground - h // 8 - 5 * h // 9 - h // 12, 4,
            h // 12, (120, 110, 90))
    _windows(cv, bx + 8, ground - h // 8 - 4 * h // 9, w // 4 - 16,
             h // 3, 4, 3, (90, 120, 150))
    _flag(cv, x + w * 2 // 5, y + h // 6, w // 8, h // 7,
          [(36, 60, 140), (220, 60, 60)])
    _flag(cv, x + w // 2, y + h // 6, w // 8, h // 7,
          [(240, 240, 240), (36, 60, 140)])
    _person(cv, x + w * 3 // 5, ground, h * 2 // 5, (34, 38, 56))
    _person(cv, x + w * 3 // 4, ground, h * 2 // 5, (90, 44, 60))
    cv.line(x + w * 3 // 5 + w // 24, ground - h // 4,
            x + w * 3 // 4 - w // 24, ground - h // 4, (238, 200, 160),
            3)
    _person(cv, x + w * 7 // 8, ground, h // 3, (60, 64, 76))
    cv.rect(x + w * 7 // 8 - w // 20, ground - h // 3, w // 14,
            h // 12, (30, 30, 34))
    cv.rect(x, ground, w, h - (ground - y), (140, 190, 220))
    _waves(cv, x, ground + h // 14, w, 1, (200, 230, 248))


def scene_sudan_queue(cv, x, y, w, h):
    """Registration queue seen from behind, desk, acacia shade."""
    _sky(cv, x, y, w, h, (250, 214, 150), (244, 190, 120))
    _sun(cv, x + w // 8, y + h // 5, h // 10, (252, 226, 130))
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h - (ground - y), (196, 160, 110))
    _tree(cv, x + w * 5 // 6, ground, h * 2 // 5, (110, 84, 56),
          (90, 130, 70))
    cv.rect(x + w * 3 // 5, ground - h // 6, w // 5, h // 6,
            (120, 90, 60))
    cv.rect(x + w * 3 // 5 + 4, ground - h // 6 - 4, w // 8, 4,
            (250, 248, 240))
    _person(cv, x + w * 7 // 10, ground - h // 6, h // 4, (60, 90, 160))
    cv.rect(x + w * 4 // 5, ground - h // 5, w // 9, h // 5,
            (240, 240, 240))
    cv.rect(x + w * 4 // 5, ground - h // 5, w // 9, h // 16,
            (200, 60, 50))
    cols = [(200, 90, 60), (60, 130, 170), (220, 180, 70),
            (120, 170, 90), (170, 90, 150), (240, 240, 235)]
    for i in range(6):
        px = x + w // 10 + i * w // 12
        ph = h // 3 + (i % 2) * h // 20
        cv.rect(px - w // 36, ground - ph + h // 8, w // 18, ph - h // 8,
                cols[i])
        cv.circle(px, ground - ph + h // 12, h // 16, (120, 80, 52))
        cv.rect(px - w // 36, ground - ph + h // 16, w // 18, h // 16,
                cols[i])
    _flag(cv, x + w * 2 // 5, y + h // 8, w // 8, h // 7,
          [(200, 60, 50), (40, 40, 40), (240, 240, 240)])


def scene_cygnus_pad(cv, x, y, w, h):
    """Launch pad liftoff: tower, plume, hold-down smoke, ISS."""
    _sky(cv, x, y, w, h, (30, 44, 86), (70, 96, 150))
    _stars(cv, x, y, w, h // 2, 14, 5)
    ground = y + h * 5 // 6
    cv.rect(x, ground, w, h - (ground - y), (52, 58, 70))
    tx = x + w // 3
    cv.rect(tx, ground - h // 14, w // 4, h // 14, (96, 102, 116))
    for i in range(4):
        cv.rect(tx + w // 5, ground - h // 14 - i * h // 6, w // 22,
                h // 6, (120, 126, 140))
    cv.rect(tx + w // 5, ground - h // 14 - 4 * h // 6, w // 22, 4,
            (120, 126, 140))
    rx = tx + w // 12
    ry = ground - h // 14 - h // 2
    cv.rect(rx, ry, w // 16, h // 2, (240, 242, 246))
    cv.poly([(rx, ry), (rx + w // 32, ry - h // 8),
             (rx + w // 16, ry)], (220, 60, 50))
    cv.rect(rx, ry + h // 6, w // 16, h // 16, (36, 84, 180))
    cv.poly([(rx, ry + h // 2), (rx + w // 32, ground - h // 14),
             (rx + w // 16, ry + h // 2)], (250, 190, 80))
    cv.poly([(rx + 2, ry + h // 2), (rx + w // 32, ground - h // 10),
             (rx + w // 16 - 2, ry + h // 2)], (252, 230, 150))
    _smoke(cv, tx - w // 8, ground - h // 12, h // 6, (200, 204, 214),
           180)
    _smoke(cv, tx + w // 3, ground - h // 12, h // 6, (200, 204, 214),
           180)
    _smoke(cv, tx + w // 10, ground - h // 16, h // 5, (220, 224, 232),
           200)
    ix, iy = x + w * 3 // 4, y + h // 6
    cv.rect(ix, iy, w // 10, h // 18, (240, 240, 240))
    cv.rect(ix - w // 12, iy + 1, w // 12, h // 26, (90, 130, 200))
    cv.rect(ix + w // 10, iy + 1, w // 12, h // 26, (90, 130, 200))
    for i in range(5):
        t = i / 4
        px = int(rx + w // 32 + t * (ix - rx))
        py = int(ry - h // 10 - t * (ry - iy) * 0.6)
        if y + 2 < py < y + h - 2:
            cv.circle(px, py, 2, (240, 230, 160))


SCENES = {
    "spainchart": scene_spain_chamber,
    "taiwan": scene_taiwan_strait,
    "kharkiv": scene_kharkiv_street,
    "israel": scene_israel_table,
    "saudi": scene_saudi_aircraft,
    "crete": scene_crete_rescue,
    "ecuador": scene_ecuador_polling,
    "usa": scene_usa_hearing,
    "nz": scene_nz_handshake,
    "sudan": scene_sudan_queue,
    "cygnus": scene_cygnus_pad,
}


# ---------------- 18 unique thumbs for ALSO ON SUNDAY ----------------

def _t_factory(cv, x, y, w, h):  # 12 Canada/Stellantis
    cv.rect(x, y, w, h, (200, 220, 240))
    cv.rect(x + w // 8, y + h // 3, w * 3 // 5, h * 2 // 3,
            (150, 120, 100))
    cv.rect(x + w * 3 // 5, y + h // 8, w // 8, h * 7 // 8,
            (120, 96, 80))
    cv.circle(x + w * 4 // 5, y + h // 4, h // 4, (240, 200, 60))
    cv.rect(x + w * 4 // 5 - 2, y + h // 8, 4, h // 3, (160, 120, 30))


def _t_rubble(cv, x, y, w, h):  # 13 Zaporizhzhia
    cv.rect(x, y, w, h, (190, 196, 206))
    cv.rect(x + w // 6, y + h // 6, w // 3, h // 2, (130, 120, 110))
    cv.poly([(x + w // 2, y + h), (x + w * 2 // 3, y + h // 2),
             (x + w * 5 // 6, y + h)], (100, 94, 88))
    cv.circle(x + w * 2 // 3, y + h * 2 // 5, h // 6, (240, 120, 40))
    _person(cv, x + w * 5 // 6, y + h, h // 2, (240, 140, 40))


def _t_fire(cv, x, y, w, h):  # 14 Namur
    cv.rect(x, y, w, h, (60, 54, 70))
    cv.rect(x + w // 5, y + h // 3, w * 3 // 5, h * 2 // 3,
            (150, 140, 130))
    cv.poly([(x + w // 5, y + h // 3), (x + w // 2, y + h // 8),
             (x + w * 4 // 5, y + h // 3)], (90, 80, 70))
    cv.circle(x + w // 2, y + h // 2, h // 4, (240, 110, 36))
    cv.circle(x + w // 2, y + h // 2, h // 7, (252, 200, 90))
    _smoke(cv, x + w * 2 // 3, y + h // 6, h // 4, (90, 90, 98), 170)


def _t_peerage(cv, x, y, w, h):  # 15 Mandelson
    cv.rect(x, y, w, h, (226, 220, 200))
    cv.rect(x + w // 4, y + h // 4, w // 2, h * 3 // 4, (150, 140, 120))
    cv.poly([(x + w // 4, y + h // 4), (x + w // 2, y + h // 10),
             (x + w * 3 // 4, y + h // 4)], (110, 100, 84))
    cv.circle(x + w // 2, y + h // 2, h // 5, (212, 172, 66))
    cv.line(x + w // 4, y + h // 4, x + w * 3 // 4, y + h * 3 // 4,
            (190, 36, 48), 3)


def _t_peaceforce(cv, x, y, w, h):  # 16 Gaza force pilot
    cv.rect(x, y, w, h, (210, 200, 180))
    cv.rect(x, y + h * 3 // 4, w, h // 4, (150, 140, 118))
    _flag(cv, x + w // 3, y + h // 6, w // 4, h // 5,
          [(70, 140, 200), (240, 240, 240)])
    _person(cv, x + w * 2 // 3, y + h, h * 2 // 3, (90, 120, 170))
    cv.circle(x + w * 2 // 3, y + h // 3, h // 7, (70, 140, 200))


def _t_currency(cv, x, y, w, h):  # 17 Iran rial
    cv.rect(x, y, w, h, (240, 238, 230))
    cv.line(x + w // 8, y + h // 5, x + w * 2 // 5, y + h * 2 // 5,
            (190, 36, 48), 3)
    cv.line(x + w * 2 // 5, y + h * 2 // 5, x + w * 3 // 5,
            y + h // 3, (190, 36, 48), 3)
    cv.line(x + w * 3 // 5, y + h // 3, x + w * 6 // 7, y + h * 4 // 5,
            (190, 36, 48), 3)
    cv.poly([(x + w * 6 // 7, y + h * 4 // 5), (x + w * 3 // 4,
             y + h * 4 // 5), (x + w * 6 // 7, y + h * 3 // 5)],
            (190, 36, 48))
    cv.circle(x + w // 4, y + h * 3 // 4, h // 5, (150, 160, 130))


def _t_medical(cv, x, y, w, h):  # 18 Ebola
    cv.rect(x, y, w, h, (240, 244, 238))
    cv.poly([(x + w // 6, y + h), (x + w // 2, y + h // 4),
             (x + w * 5 // 6, y + h)], (250, 250, 248))
    cv.rect(x + w // 2 - 3, y + h * 2 // 5, 6, h // 3, (200, 40, 40))
    cv.rect(x + w // 2 - h // 6, y + h * 2 // 5 + h // 8, h // 3, 6,
            (200, 40, 40))


def _t_mine(cv, x, y, w, h):  # 19 Balochistan miners
    cv.rect(x, y, w, h, (220, 200, 170))
    _mountains(cv, x, y + h // 3, w, h // 3, (150, 130, 110))
    cv.rect(x + w // 6, y + h * 3 // 5, w // 3, h // 4, (80, 84, 96))
    cv.circle(x + w // 4, y + h * 5 // 6, h // 8, (30, 30, 34))
    cv.circle(x + w * 2 // 5, y + h * 5 // 6, h // 8, (30, 30, 34))
    cv.rect(x + w * 3 // 5, y + h * 3 // 5, w // 5, h // 5, (40, 40, 44))


def _t_bridge(cv, x, y, w, h):  # 20 Bangladesh
    cv.rect(x, y, w, h, (190, 220, 240))
    cv.rect(x, y + h * 3 // 5, w, h // 8, (120, 126, 140))
    cv.rect(x + w // 4, y + h // 5, w // 14, h * 2 // 5, (120, 126, 140))
    cv.rect(x + w * 2 // 3, y + h // 5, w // 14, h * 2 // 5,
            (120, 126, 140))
    cv.rect(x, y + h * 3 // 4, w, h // 4, (80, 140, 190))
    cv.circle(x + w // 2, y + h // 2, h // 7, (240, 120, 40))


def _t_rain(cv, x, y, w, h):  # 21 BMKG
    cv.rect(x, y, w, h, (170, 200, 230))
    _cloud(cv, x + w // 3, y + h // 4, w // 3, (240, 246, 252), 230)
    for i in range(5):
        cv.line(x + w // 5 + i * w // 7, y + h // 2,
                x + w // 5 + i * w // 7 - 4, y + h * 3 // 4,
                (60, 110, 190), 2)
    cv.poly([(x + w // 6, y + h), (x + w // 3, y + h * 3 // 4),
             (x + w // 2, y + h)], (90, 160, 90))
    cv.poly([(x + w // 2, y + h), (x + w * 2 // 3, y + h * 4 // 5),
             (x + w * 5 // 6, y + h)], (100, 170, 96))


def _t_speech(cv, x, y, w, h):  # 22 Prabowo
    cv.rect(x, y, w, h, (120, 40, 50))
    cv.rect(x + w // 3, y + h // 2, w // 3, h // 2, (90, 60, 40))
    _person(cv, x + w // 2, y + h // 2, h // 2, (34, 38, 56))
    cv.line(x + w // 2 + w // 10, y + h // 3, x + w // 2 + w // 6,
            y + h // 5, (30, 30, 34), 2)
    cv.circle(x + w // 2 + w // 6, y + h // 5, 3, (30, 30, 34))
    _crowd(cv, x, y + h, w, 8, h // 3, (60, 50, 60))


def _t_flood(cv, x, y, w, h):  # 23 Koh Samui
    cv.rect(x, y, w, h, (150, 190, 220))
    cv.rect(x, y + h // 2, w, h // 2, (90, 140, 190))
    cv.rect(x + w // 5, y + h * 2 // 5, w // 3, h // 4, (240, 240, 240))
    cv.rect(x + w // 4, y + h // 3, w // 5, h // 8, (200, 220, 240))
    _waves(cv, x, y + h * 3 // 5, w, 1, (180, 220, 250))
    _tree(cv, x + w * 4 // 5, y + h // 2, h // 3, (110, 84, 56),
          (80, 150, 80))


def _t_coastguard(cv, x, y, w, h):  # 24 Philippines
    cv.rect(x, y, w, h, (150, 200, 235))
    cv.rect(x, y + h * 3 // 5, w, h * 2 // 5, (52, 120, 180))
    _ship(cv, x + w // 10, y + h // 2, w // 3, h // 6, (240, 244, 248),
          (220, 60, 50))
    _ship(cv, x + w * 3 // 5, y + h * 3 // 5, w // 4, h // 7,
          (200, 204, 212), (200, 60, 50))
    _waves(cv, x, y + h * 3 // 4, w, 1, (150, 200, 240))


def _t_jets(cv, x, y, w, h):  # 25 PLA patrols
    cv.rect(x, y, w, h, (120, 180, 230))
    _jet(cv, x + w // 5, y + h // 4, w // 3, (52, 58, 72))
    _jet(cv, x + w // 2, y + h // 2, w // 4, (52, 58, 72))
    cv.ellipse(x + w * 3 // 4, y + h * 4 // 5, w // 5, h // 8,
               (240, 230, 190))
    cv.rect(x, y + h * 4 // 5, w, h // 5, (52, 120, 180))


def _t_f1(cv, x, y, w, h):  # 26 Antonelli
    cv.rect(x, y, w, h, (40, 44, 60))
    cv.rect(x, y + h * 3 // 4, w, h // 4, (70, 74, 86))
    cv.poly([(x + w // 8, y + h * 3 // 5), (x + w // 3, y + h // 3),
             (x + w * 3 // 5, y + h // 3), (x + w * 5 // 6,
             y + h * 3 // 5)], (180, 40, 50))
    cv.circle(x + w // 4, y + h * 3 // 4, h // 7, (20, 20, 24))
    cv.circle(x + w * 3 // 4, y + h * 3 // 4, h // 7, (20, 20, 24))
    cv.rect(x + w * 5 // 6, y + h // 5, w // 10, h // 5, (180, 40, 50))


def _t_rugby(cv, x, y, w, h):  # 27 France rugby
    cv.rect(x, y, w, h, (90, 160, 90))
    cv.rect(x + w // 3, y + h // 6, 3, h * 2 // 3, (240, 240, 240))
    cv.rect(x + w * 2 // 3, y + h // 6, 3, h * 2 // 3, (240, 240, 240))
    cv.rect(x + w // 3, y + h // 2, w // 3, 3, (240, 240, 240))
    cv.ellipse(x + w // 2, y + h * 3 // 4, w // 8, h // 6,
               (160, 90, 50))


def _t_tennis(cv, x, y, w, h):  # 28 Italy tennis
    cv.rect(x, y, w, h, (70, 130, 90))
    cv.rect(x, y + h // 2, w, 3, (240, 240, 240))
    cv.ellipse(x + w * 2 // 5, y + h // 3, w // 6, h // 4,
               (200, 200, 200))
    cv.line(x + w * 2 // 5, y + h // 2, x + w // 3, y + h * 4 // 5,
            (140, 100, 60), 3)
    cv.circle(x + w * 3 // 4, y + h // 4, h // 7, (220, 230, 90))


def _t_football(cv, x, y, w, h):  # 29 Arsenal
    cv.rect(x, y, w, h, (80, 150, 80))
    cv.rect(x, y + h // 3, w, 3, (240, 240, 240))
    cv.ellipse(x + w // 2, y + h * 2 // 3, w // 6, h // 6,
               (250, 250, 250))
    cv.circle(x + w // 2, y + h * 2 // 3, h // 12, (40, 40, 44))


THUMBS = {
    12: _t_factory, 13: _t_rubble, 14: _t_fire, 15: _t_peerage,
    16: _t_peaceforce, 17: _t_currency, 18: _t_medical,
    19: _t_mine, 20: _t_bridge, 21: _t_rain, 22: _t_speech,
    23: _t_flood, 24: _t_coastguard, 25: _t_jets, 26: _t_f1,
    27: _t_rugby, 28: _t_tennis, 29: _t_football,
}
