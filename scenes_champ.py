"""Championship procedural illustrations for THE WORLD IN ONE DAY.

Every scene is drawn with code only (no photos, no AI rasters).
Each has its own viewpoint, palette, layered depth (foreground,
midground, background), lighting and event-specific objects.
Scenes receive canvas-pixel coordinates (x, y, w, h).
"""

# ---------- shared helpers ----------


def _sky(cv, x, y, w, h, top, bottom):
    cv.vgrad(x, y, w, h, top, bottom)


def _sun(cv, cx, cy, r, col=(255, 214, 120)):
    cv.circle(cx, cy, r * 3, col, 40)
    cv.circle(cx, cy, r * 2, col, 70)
    cv.circle(cx, cy, r, col)


def _cloud(cv, cx, cy, s, col=(255, 255, 255), a=200):
    cv.ellipse(cx, cy, s, s // 3, col, a)
    cv.ellipse(cx - s // 2, cy + s // 8, s * 2 // 3, s // 4, col, a)
    cv.ellipse(cx + s // 2, cy + s // 8, s * 2 // 3, s // 4, col, a)
    cv.ellipse(cx, cy + s // 6, s * 3 // 4, s // 4, col, a)


def _person(cv, cx, base_y, hgt, col):
    head_r = max(2, hgt // 7)
    cv.circle(cx, base_y - hgt + head_r, head_r, col)
    cv.rect(cx - head_r, base_y - hgt + head_r * 2, head_r * 2,
            hgt - head_r * 2, col)


def _crowd(cv, x, y, w, n, hgt, col, seed=7):
    for i in range(n):
        cx = x + (i * 37 + seed * 13) % max(1, w)
        hh = hgt - (i * 11 + seed) % max(2, hgt // 4)
        _person(cv, cx, y, hh, col)


def _flag(cv, x, y, w, h, stripes, pole=(60, 60, 70)):
    pw = max(2, w // 18)
    cv.rect(x, y, pw, h * 2, pole)
    band = h // len(stripes)
    for i, col in enumerate(stripes):
        cv.rect(x + pw, y + i * band, w, band, col)


def _windows(cv, x, y, w, h, cols, rows, col=(255, 232, 160), a=220):
    if cols < 1 or rows < 1:
        return
    cw, ch = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            if (r * 7 + c * 3) % 4 == 0:
                continue
            cv.rect(x + c * cw + cw // 4, y + r * ch + ch // 4,
                    max(2, cw // 2), max(2, ch // 2), col)


def _tree(cv, cx, base_y, hgt, trunk=(96, 66, 40),
          leaf=(52, 110, 60)):
    tw = max(2, hgt // 12)
    cv.rect(cx - tw // 2, base_y - hgt // 3, tw, hgt // 3, trunk)
    r = hgt // 3
    cv.circle(cx, base_y - hgt * 2 // 3, r, leaf)
    cv.circle(cx - r * 2 // 3, base_y - hgt // 2, r * 2 // 3, leaf)
    cv.circle(cx + r * 2 // 3, base_y - hgt // 2, r * 2 // 3, leaf)


def _waves(cv, x, y, w, rows, col=(255, 255, 255), a=120, step=18):
    for r in range(rows):
        yy = y + r * step
        for i in range(6):
            xx = x + (i * w // 6 + r * 23) % max(1, w)
            cv.line(xx, yy, xx + w // 9, yy, col)


def _smoke(cv, cx, cy, s, col=(70, 70, 78), a=150):
    cv.circle(cx, cy, s, col, a)
    cv.circle(cx + s // 2, cy - s // 2, s * 2 // 3, col, a - 30)
    cv.circle(cx - s // 3, cy - s // 3, s // 2, col, a - 50)
    cv.circle(cx + s // 4, cy - s, s // 2, col, a - 70)


def _stars(cv, x, y, w, h, n=40, seed=5):
    for i in range(n):
        sx = x + (i * 61 + seed * 17) % max(1, w)
        sy = y + (i * 37 + seed * 11) % max(1, h)
        cv.circle(sx, sy, 2, (240, 244, 255), 200)


def _mountains(cv, x, y, w, h, col, snow=None):
    pts = [(x, y + h)]
    for i in range(7):
        px = x + w * i // 6
        py = y + (h // 3 if i % 2 else h * 2 // 3)
        pts.append((px, py))
    pts.append((x + w, y + h))
    cv.poly(pts, col)
    if snow:
        for i in range(1, 6, 2):
            px = x + w * i // 6
            py = y + h // 3
            cv.poly([(px - w // 18, py + h // 5), (px, py),
                     (px + w // 18, py + h // 5)], snow)


def _ship(cv, x, y, w, h, hull=(52, 64, 84), cabin=(235, 238, 242)):
    cv.poly([(x, y), (x + w, y), (x + w * 7 // 8, y + h),
             (x + w // 8, y + h)], hull)
    cv.rect(x + w // 4, y - h * 2 // 3, w // 3, h * 2 // 3, cabin)
    cv.rect(x + w * 2 // 3, y - h // 3, w // 6, h // 3, cabin)
    cv.rect(x + w // 2, y - h, max(2, w // 30), h, (40, 44, 54))
    _windows(cv, x + w // 4, y - h * 2 // 3, w // 3, h * 2 // 3, 4, 2,
             (90, 120, 150))


def _jet(cv, cx, cy, s, col=(230, 234, 240)):
    cv.poly([(cx - s, cy), (cx + s, cy - s // 5), (cx + s, cy),
             (cx - s // 2, cy + s // 4)], col)
    cv.poly([(cx - s // 4, cy), (cx - s // 2, cy + s // 2),
             (cx, cy + s // 4)], col)
    cv.poly([(cx - s, cy), (cx - s * 3 // 4, cy - s // 2),
             (cx - s // 2, cy)], col)


# ---------- 11 main scenes ----------


def scene_spain(cv, x, y, w, h):
    # Madrid Congress at dusk: columns, lions, flag, crowd.
    _sky(cv, x, y, w, h, (250, 186, 110), (254, 230, 184))
    _sun(cv, x + w * 5 // 6, y + h // 5, h // 9)
    _cloud(cv, x + w // 5, y + h // 6, w // 9, (255, 240, 220), 170)
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (146, 122, 96))
    cv.rect(x, ground, w, 3, (110, 90, 70))
    # distant city blocks
    for i, bw in enumerate((w // 7, w // 9, w // 8)):
        bx = x + i * w // 3 + w // 40
        cv.rect(bx, ground - h // 3, bw, h // 3, (196, 160, 128))
        _windows(cv, bx, ground - h // 3, bw, h // 3, 3, 4,
                 (250, 220, 170))
    # Congress facade centre
    fx, fw = x + w * 3 // 10, w * 2 // 5
    fy = ground - h * 3 // 5
    cv.rect(fx, fy, fw, h * 3 // 5, (222, 196, 158))
    cv.poly([(fx - w // 40, fy), (fx + fw // 2, fy - h // 7),
             (fx + fw + w // 40, fy)], (200, 170, 128))
    ncol = 6
    for i in range(ncol):
        cx = fx + fw * (i + 1) // (ncol + 1)
        cv.rect(cx - fw // 40, fy + h // 12, fw // 20, h * 2 // 5,
                (238, 218, 182))
        cv.rect(cx - fw // 30, fy + h // 12, fw // 15, h // 24,
                (200, 170, 128))
    cv.rect(fx + fw // 2 - fw // 12, fy + h // 5, fw // 6, h * 2 // 5,
            (120, 92, 64))
    # steps
    for i in range(3):
        cv.rect(fx - w // 30 + i * w // 90, ground - (3 - i) * h // 22,
                fw + w // 15 - i * w // 45, h // 22, (206, 182, 146))
    # lions (stylised) flanking the steps
    for lx in (fx - w // 12, fx + fw + w // 24):
        cv.ellipse(lx + w // 24, ground - h // 14, w // 24, h // 16,
                   (176, 142, 96))
        cv.circle(lx + w // 20, ground - h // 8, h // 14, (190, 156, 106))
        cv.rect(lx + w // 30, ground - h // 10, w // 16, h // 16,
                (150, 118, 78))
    # Spanish flag on the pediment
    _flag(cv, fx + fw // 2, fy - h // 7, w // 9, h // 9,
          [(196, 32, 40), (246, 196, 60), (196, 32, 40)])
    # election crowd + banners foreground
    _crowd(cv, x + w // 20, y + h - 2, w * 9 // 10, 22, h // 5,
           (70, 56, 66), seed=3)
    for bx in (x + w // 6, x + w * 3 // 4):
        cv.rect(bx, y + h * 3 // 5, 3, h // 4, (90, 80, 70))
        cv.rect(bx + 3, y + h * 3 // 5, w // 10, h // 10,
                (196, 32, 40))


def scene_taiwan(cv, x, y, w, h):
    # Strait map: mainland left, island right, patrol ship, jet.
    _sky(cv, x, y, w, h, (168, 204, 228), (214, 234, 244))
    sea_y = y + h // 3
    cv.vgrad(x, sea_y, w, h - h // 3, (64, 120, 168), (42, 92, 140))
    # mainland coast (left)
    cv.poly([(x, sea_y - h // 6), (x + w * 3 // 10, sea_y - h // 10),
             (x + w * 2 // 5, sea_y + h // 4), (x + w // 4, y + h),
             (x, y + h)], (116, 156, 104))
    cv.poly([(x, sea_y - h // 6), (x + w * 3 // 10, sea_y - h // 10),
             (x + w * 2 // 5, sea_y + h // 4), (x + w // 3, sea_y + h // 5),
             (x + w // 6, sea_y), (x, sea_y)], (140, 178, 126))
    # Taiwan island (right)
    ix, iy = x + w * 3 // 4, sea_y + h // 8
    cv.ellipse(ix, iy + h // 6, w // 9, h // 4, (116, 156, 104))
    cv.ellipse(ix, iy + h // 6, w // 13, h // 6, (140, 178, 126))
    # dashed median line
    for i in range(5):
        yy = sea_y + i * h // 7
        cv.line(x + w // 2, yy, x + w // 2, yy + h // 16,
                (250, 250, 250))
    # patrol ship centre with wake
    _ship(cv, x + w * 2 // 5, y + h * 3 // 5, w // 4, h // 8)
    for i in range(3):
        cv.line(x + w * 2 // 5 - i * w // 20, y + h * 3 // 5 + h // 8 + i * 4,
                x + w * 2 // 5, y + h * 3 // 5 + h // 8 + i * 4,
                (255, 255, 255))
    # jet + contrail
    _jet(cv, x + w * 3 // 5, y + h // 5, w // 12)
    cv.line(x + w // 3, y + h // 4, x + w * 3 // 5 - w // 12, y + h // 5,
            (255, 255, 255))
    # flags on both coasts
    _flag(cv, x + w // 12, sea_y - h // 5, w // 11, h // 9,
          [(204, 32, 40)])
    _flag(cv, ix - w // 30, iy - h // 6, w // 13, h // 10,
          [(204, 32, 40), (40, 70, 160)])
    _waves(cv, x + w // 3, y + h * 4 // 5, w // 3, 2, step=h // 10)


def scene_kharkiv(cv, x, y, w, h):
    # Industrial plant struck: chimneys, collapsed bay, fire truck.
    _sky(cv, x, y, w, h, (150, 158, 170), (198, 200, 200))
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (104, 100, 98))
    # main hall
    hx, hw = x + w // 8, w * 3 // 5
    hy = ground - h * 2 // 5
    cv.rect(hx, hy, hw, h * 2 // 5, (140, 128, 120))
    cv.poly([(hx, hy), (hx + hw // 3, hy - h // 8),
             (hx + hw * 2 // 3, hy), (hx + hw, hy - h // 10),
             (hx + hw, hy)], (110, 100, 94))
    _windows(cv, hx, hy + h // 12, hw, h // 4, 7, 2, (70, 76, 88))
    # collapsed section (right bay): tilted roof, rubble, fire
    cx0 = hx + hw * 3 // 5
    cv.poly([(cx0, hy + h // 6), (hx + hw, hy - h // 12),
             (hx + hw, hy + h // 3), (cx0 + hw // 6, hy + h // 3)],
            (96, 88, 82))
    for i in range(4):
        rx = cx0 + i * hw // 12
        cv.poly([(rx, ground), (rx + hw // 16, ground - h // 10),
                 (rx + hw // 8, ground)], (120, 112, 104))
    for fx, fh in ((cx0 + hw // 8, h // 6), (cx0 + hw // 4, h // 5),
                   (cx0 + hw * 3 // 8, h // 7)):
        cv.poly([(fx, ground - fh // 3), (fx + hw // 24, ground - fh),
                 (fx + hw // 12, ground - fh // 3)], (240, 110, 40))
        cv.poly([(fx + hw // 48, ground - fh // 3),
                 (fx + hw // 24, ground - fh * 2 // 3),
                 (fx + hw // 16, ground - fh // 3)], (252, 196, 80))
    # chimneys + smoke
    for chx, chh in ((hx + hw // 10, h * 3 // 5),
                     (hx + hw // 4, h // 2)):
        cv.rect(chx, ground - chh, w // 18, chh, (150, 110, 96))
        cv.rect(chx - 2, ground - chh, w // 18 + 4, h // 16,
                (120, 88, 76))
        _smoke(cv, chx + w // 36, ground - chh - h // 12, h // 10)
    _smoke(cv, cx0 + hw // 5, hy - h // 6, h // 8, (60, 60, 66), 170)
    _smoke(cv, cx0 + hw // 3, hy - h // 4, h // 9, (60, 60, 66), 140)
    # fire truck right foreground + water arc
    tx, tw = x + w * 3 // 4, w // 5
    ty = ground - h // 6
    cv.rect(tx, ty, tw, h // 8, (196, 44, 40))
    cv.rect(tx + tw * 3 // 4, ty - h // 16, tw // 4, h // 16,
            (220, 70, 60))
    cv.circle(tx + tw // 5, ground - 2, h // 18, (30, 30, 36))
    cv.circle(tx + tw * 4 // 5, ground - 2, h // 18, (30, 30, 36))
    cv.line(tx + tw // 2, ty, tx - w // 12, ty - h // 5,
            (200, 200, 205))
    for i in range(5):
        t = i / 4
        wx = int(tx - w // 12 + (cx0 + hw // 6 - (tx - w // 12)) * t)
        wy = int(ty - h // 5 - h // 8 * t + h // 3 * t * t)
        cv.circle(wx, wy, 3, (170, 210, 240), 200)


def scene_israel(cv, x, y, w, h):
    # Diplomacy room: long table, flags, officials, city window.
    cv.rect(x, y, w, h, (226, 214, 196))
    # window wall with skyline
    wx, wy, ww, wh = x + w // 8, y + h // 10, w * 3 // 4, h // 2
    cv.vgrad(wx, wy, ww, wh, (150, 190, 220), (210, 232, 244))
    for i in range(6):
        bx = wx + i * ww // 6 + 2
        bh = wh // 3 + (i * 13) % (wh // 3)
        cv.rect(bx, wy + wh - bh, ww // 8, bh, (120, 140, 160))
        _windows(cv, bx, wy + wh - bh, ww // 8, bh, 2, 3,
                 (250, 240, 200))
    cv.frame(wx, wy, ww, wh, (90, 80, 70), 3)
    for i in range(1, 4):
        cv.rect(wx + i * ww // 4, wy, 3, wh, (90, 80, 70))
    # flags flanking
    _flag(cv, x + w // 20, y + h // 8, w // 10, h // 7,
          [(40, 80, 180), (250, 250, 250), (40, 80, 180)])
    _flag(cv, x + w * 17 // 20, y + h // 8, w // 10, h // 7,
          [(250, 250, 250), (40, 80, 180), (250, 250, 250)])
    # pendant lights
    for i in range(3):
        lx = x + w * (i + 1) // 4
        cv.line(lx, y, lx, y + h // 8, (90, 80, 70))
        cv.poly([(lx - w // 30, y + h // 8 + h // 14),
                 (lx, y + h // 8), (lx + w // 30, y + h // 8 + h // 14)],
                (246, 196, 60))
    # conference table
    ty = y + h * 3 // 4
    cv.poly([(x + w // 8, ty), (x + w * 7 // 8, ty),
             (x + w * 4 // 5, y + h), (x + w // 5, y + h)],
            (120, 88, 58))
    cv.poly([(x + w // 8, ty), (x + w * 7 // 8, ty),
             (x + w * 5 // 6, ty + h // 10), (x + w // 6, ty + h // 10)],
            (150, 112, 74))
    # officials seated both sides
    for i in range(5):
        px = x + w // 5 + i * w * 3 // 20
        _person(cv, px, ty + h // 12, h // 4, (52, 56, 72))
        cv.rect(px - w // 40, ty + h // 14, w // 20, h // 20,
                (250, 250, 250))
    for i in range(4):
        px = x + w // 4 + i * w * 3 // 20
        _person(cv, px, y + h + 2, h // 3, (70, 64, 58))
    # documents + water glasses on table
    for i in range(4):
        dx = x + w // 4 + i * w // 6
        cv.rect(dx, ty + h // 9, w // 16, h // 22, (252, 252, 250))
        cv.rect(dx + w // 12, ty + h // 10, w // 60, h // 18,
                (170, 210, 240))


def scene_saudi(cv, x, y, w, h):
    # C-130 on apron, hangar, both flags, formation, desert hills.
    _sky(cv, x, y, w, h, (120, 180, 226), (214, 236, 248))
    _sun(cv, x + w // 8, y + h // 5, h // 10)
    _mountains(cv, x, y + h // 3, w, h // 4, (196, 160, 118))
    ground = y + h * 3 // 4
    cv.rect(x, ground, w, h // 4, (168, 150, 128))
    cv.rect(x, ground, w, 3, (140, 124, 104))
    # hangar
    hx, hw = x + w * 3 // 5, w // 3
    hy = ground - h * 2 // 5
    cv.poly([(hx, ground), (hx, hy + h // 8),
             (hx + hw // 2, hy), (hx + hw, hy + h // 8),
             (hx + hw, ground)], (150, 156, 164))
    cv.rect(hx + hw // 6, hy + h // 6, hw * 2 // 3, h * 2 // 5 - h // 6,
            (96, 104, 114))
    for i in range(4):
        cv.rect(hx + hw // 6 + i * hw // 6, hy + h // 6, 2,
                h * 2 // 5 - h // 6, (120, 128, 138))
    # C-130 centre-left
    px, py, pw = x + w // 12, ground - h // 5, w * 2 // 5
    cv.ellipse(px + pw // 2, py, pw // 2, h // 12, (110, 118, 110))
    cv.poly([(px + pw // 3, py - h // 14), (px + pw * 2 // 3, py - h // 14),
             (px + pw * 3 // 4, py + h // 20), (px + pw // 4, py + h // 20)],
            (96, 104, 96))
    for ex in (px + pw // 3, px + pw * 3 // 5):
        cv.circle(ex, py + h // 16, h // 16, (60, 64, 60))
        cv.line(ex - h // 10, py + h // 16, ex + h // 10, py + h // 16,
                (40, 44, 40))
    cv.poly([(px + pw - w // 40, py - h // 10), (px + pw, py - h // 4),
             (px + pw, py)], (96, 104, 96))
    _windows(cv, px + pw // 6, py - h // 18, pw // 3, h // 18, 5, 1,
             (200, 226, 240))
    for wx_ in (px + pw // 4, px + pw * 3 // 5, px + pw * 4 // 5):
        cv.circle(wx_, ground - 3, h // 22, (36, 38, 42))
    cv.rect(px + pw // 5, py + h // 14, 3, h // 12, (60, 64, 60))
    cv.rect(px + pw * 3 // 5, py + h // 14, 3, h // 12, (60, 64, 60))
    # flags: Pakistan green + Saudi green with emblem band
    _flag(cv, x + w * 9 // 20, ground - h * 3 // 5, w // 10, h // 8,
          [(20, 100, 50)])
    _flag(cv, x + w * 11 // 20, ground - h * 3 // 5, w // 10, h // 8,
          [(16, 110, 60), (240, 240, 240), (16, 110, 60)])
    # soldier formation foreground
    for r in range(2):
        for i in range(8):
            _person(cv, x + w // 8 + i * w // 14, y + h - r * h // 14,
                    h // 6 - r * h // 40, (66, 74, 58))


def scene_crete(cv, x, y, w, h):
    # Coast-guard cutter + helicopter rescuing migrant boat at dusk.
    _sky(cv, x, y, w, h, (246, 170, 110), (252, 214, 160))
    _sun(cv, x + w * 7 // 8, y + h // 4, h // 9, (255, 200, 110))
    sea_y = y + h * 2 // 5
    cv.vgrad(x, sea_y, w, h - h * 2 // 5, (58, 110, 156), (34, 80, 124))
    # island cliffs left background
    cv.poly([(x, sea_y), (x + w // 5, sea_y - h // 4),
             (x + w * 2 // 5, sea_y), (x + w * 2 // 5, sea_y + h // 8),
             (x, sea_y + h // 8)], (150, 116, 88))
    cv.poly([(x + w // 10, sea_y - h // 8), (x + w // 5, sea_y - h // 4),
             (x + w // 3, sea_y - h // 10)], (176, 142, 110))
    # cutter centre
    _ship(cv, x + w * 2 // 5, y + h * 3 // 5, w // 3, h // 7,
          hull=(36, 84, 140))
    cv.rect(x + w * 2 // 5, y + h * 3 // 5, w // 3, h // 30,
            (240, 120, 40))
    # migrant boat right, low in water, people aboard
    bx, by = x + w * 3 // 4, y + h * 3 // 4
    cv.poly([(bx, by), (bx + w // 5, by), (bx + w // 6, by + h // 10),
             (bx + w // 30, by + h // 10)], (90, 70, 52))
    for i in range(6):
        _person(cv, bx + w // 30 + i * w // 36, by + 2, h // 9,
                (60, 52, 48))
    # life ring + rope between vessels
    cv.circle(x + w * 17 // 24, y + h * 7 // 10, h // 16,
              (240, 110, 40))
    cv.circle(x + w * 17 // 24, y + h * 7 // 10, h // 28,
              (58, 110, 156))
    cv.line(x + w * 2 // 3, y + h * 3 // 5, bx, by, (240, 240, 230))
    # helicopter top-left with searchlight cone
    hx, hy = x + w // 4, y + h // 6
    cv.ellipse(hx, hy, w // 12, h // 12, (230, 234, 238))
    cv.rect(hx + w // 12, hy - 2, w // 8, 4, (200, 206, 212))
    cv.line(hx - w // 10, hy - h // 10, hx + w // 10, hy - h // 10,
            (60, 64, 70))
    cv.poly([(hx, hy + h // 12), (bx + w // 10, by),
             (bx + w // 6, by)], (255, 240, 170), 60)
    _waves(cv, x, y + h * 4 // 5, w, 3, step=h // 9)
    _cloud(cv, x + w // 2, y + h // 8, w // 10, (255, 226, 200), 160)


def scene_ecuador(cv, x, y, w, h):
    # Polling station at a school, Andes behind, voter queue.
    _sky(cv, x, y, w, h, (140, 196, 232), (220, 240, 248))
    _mountains(cv, x, y + h // 5, w, h // 3, (120, 140, 160),
               snow=(250, 252, 255))
    ground = y + h * 3 // 4
    cv.rect(x, ground, w, h // 4, (150, 132, 104))
    # school building
    bx, bw = x + w * 3 // 10, w * 2 // 5
    by = ground - h * 2 // 5
    cv.rect(bx, by, bw, h * 2 // 5, (240, 226, 196))
    cv.poly([(bx - w // 40, by), (bx + bw // 2, by - h // 8),
             (bx + bw + w // 40, by)], (180, 90, 60))
    _windows(cv, bx, by + h // 12, bw, h // 5, 4, 2, (110, 150, 180))
    cv.rect(bx + bw // 2 - bw // 10, by + h // 4, bw // 5, h * 3 // 20,
            (110, 84, 60))
    # banner over door
    cv.rect(bx + bw // 6, by + h // 6, bw * 2 // 3, h // 12,
            (246, 196, 60))
    cv.rect(bx + bw // 6, by + h // 6 + h // 24, bw * 2 // 3, h // 24,
            (40, 70, 160))
    cv.rect(bx + bw // 6, by + h // 6 + h // 12, bw * 2 // 3, h // 24,
            (204, 32, 40))
    # ballot box foreground right with paper
    qx, qy = x + w * 3 // 4, ground - h // 5
    cv.rect(qx, qy, w // 7, h // 5, (70, 110, 170))
    cv.rect(qx, qy, w // 7, h // 24, (50, 84, 140))
    cv.rect(qx + w // 20, qy - h // 14, w // 14, h // 12,
            (252, 252, 250))
    cv.rect(qx + w // 20, qy - h // 14, w // 14, h // 40, (204, 32, 40))
    # voter queue snaking to the door
    for i in range(9):
        px = x + w // 12 + i * w // 14
        py = y + h - (i % 2) * h // 30
        _person(cv, px, py, h // 5, (76, 64, 60) if i % 2 else
                (96, 70, 80))
    # official with clipboard at door
    _person(cv, bx + bw // 2 + bw // 5, ground, h // 4, (40, 70, 140))
    cv.rect(bx + bw // 2 + bw // 5 + 3, ground - h // 7, w // 30,
            h // 14, (250, 248, 240))
    # trees
    _tree(cv, x + w // 8, ground, h // 3)
    _tree(cv, x + w * 7 // 8, ground, h // 4)
    _cloud(cv, x + w // 5, y + h // 8, w // 10)
    _cloud(cv, x + w * 4 // 5, y + h // 10, w // 12)


def scene_usa(cv, x, y, w, h):
    # Capitol dome + giant GPU chip foreground, flags, blue sky.
    _sky(cv, x, y, w, h, (110, 170, 226), (206, 232, 248))
    _cloud(cv, x + w // 6, y + h // 6, w // 10)
    _cloud(cv, x + w * 5 // 6, y + h // 8, w // 11)
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (140, 158, 120))
    # Capitol: wings + dome
    cx = x + w // 2
    cv.rect(cx - w * 3 // 8, ground - h // 4, w * 3 // 4, h // 4,
            (238, 234, 226))
    _windows(cv, cx - w * 3 // 8, ground - h // 4, w * 3 // 4, h // 4,
             10, 2, (120, 130, 145))
    cv.rect(cx - w // 6, ground - h * 2 // 5, w // 3, h * 3 // 20,
            (242, 238, 230))
    for i in range(5):
        colx = cx - w // 8 + i * w // 16
        cv.rect(colx, ground - h * 2 // 5, w // 40, h * 3 // 20,
                (250, 248, 242))
    cv.poly([(cx - w // 6, ground - h * 2 // 5),
             (cx, ground - h // 2), (cx + w // 6, ground - h * 2 // 5)],
            (222, 218, 208))
    cv.ellipse(cx, ground - h // 2, w // 7, h // 6, (240, 238, 232))
    cv.rect(cx - w // 24, ground - h * 2 // 3, w // 12, h // 8,
            (240, 238, 232))
    cv.rect(cx - 2, ground - h * 3 // 4, 4, h // 10, (210, 206, 198))
    _flag(cv, cx + 4, ground - h * 3 // 4, w // 11, h // 11,
          [(204, 32, 40), (250, 250, 250), (204, 32, 40),
           (250, 250, 250), (40, 60, 140)])
    # GPU chip foreground right, tilted board with traces
    gx, gy, gw, gh = x + w * 3 // 5, ground - h // 6, w // 3, h // 5
    cv.poly([(gx, gy + gh), (gx + gw // 5, gy), (gx + gw, gy + gh // 4),
             (gx + gw * 4 // 5, gy + gh)], (28, 84, 52))
    cv.poly([(gx + gw // 4, gy + gh * 3 // 5),
             (gx + gw * 2 // 5, gy + gh // 5),
             (gx + gw * 3 // 4, gy + gh * 2 // 5),
             (gx + gw * 3 // 5, gy + gh * 4 // 5)], (24, 26, 34))
    cv.poly([(gx + gw * 2 // 5, gy + gh * 2 // 5),
             (gx + gw // 2, gy + gh // 4),
             (gx + gw * 3 // 5, gy + gh * 2 // 5),
             (gx + gw // 2, gy + gh * 3 // 5)], (120, 200, 120))
    for i in range(5):
        px = gx + gw // 5 + i * gw // 8
        cv.line(px, gy + gh * 4 // 5, px + gw // 10, gy + gh // 3,
                (180, 220, 180))
    for i in range(6):
        cv.rect(gx + gw // 6 + i * gw // 9, gy + gh - 3, gw // 18, 5,
                (220, 190, 90))
    # flag poles left foreground
    for i, fx in enumerate((x + w // 12, x + w // 6)):
        _flag(cv, fx, ground - h // 2 + i * h // 16, w // 10, h // 9,
              [(204, 32, 40), (250, 250, 250), (204, 32, 40),
               (250, 250, 250), (40, 60, 140)])


def scene_nz(cv, x, y, w, h):
    # Beehive + harbour: sailboats, hills, gulls.
    _sky(cv, x, y, w, h, (130, 190, 230), (216, 240, 248))
    _mountains(cv, x, y + h // 4, w, h // 4, (110, 150, 110))
    water_y = y + h * 3 // 5
    cv.vgrad(x, water_y, w, h - h * 3 // 5, (70, 140, 180),
             (46, 104, 150))
    # Beehive: tiered cone building centre
    cx = x + w // 2
    base_y = water_y
    tiers = 5
    for i in range(tiers):
        tw = w * (tiers - i) // 12
        ty = base_y - (i + 1) * h // 11
        cv.rect(cx - tw // 2, ty, tw, h // 11, (232, 226, 214))
        _windows(cv, cx - tw // 2, ty, tw, h // 11, 4 + (tiers - i),
                 1, (100, 130, 150))
        cv.rect(cx - tw // 2 - 2, ty, tw + 4, 3, (180, 172, 156))
    cv.rect(cx - 2, base_y - tiers * h // 11 - h // 12, 4, h // 12,
            (150, 144, 130))
    _flag(cv, cx + 2, base_y - tiers * h // 11 - h // 12, w // 12,
          h // 11, [(30, 60, 140), (204, 32, 40)])
    # parliament wing left
    cv.rect(x + w // 8, base_y - h // 4, w // 5, h // 4,
            (224, 216, 202))
    cv.poly([(x + w // 8, base_y - h // 4), (x + w // 8 + w // 10,
             base_y - h // 3), (x + w // 8 + w // 5, base_y - h // 4)],
            (190, 180, 162))
    _windows(cv, x + w // 8, base_y - h // 4, w // 5, h // 4, 4, 2,
             (100, 130, 150))
    # sailboats
    for bx, bs in ((x + w // 6, w // 10), (x + w * 3 // 4, w // 12),
                   (x + w * 5 // 6, w // 14)):
        by = y + h * 4 // 5
        cv.poly([(bx, by), (bx + bs, by), (bx + bs * 4 // 5, by + h // 16),
                 (bx + bs // 5, by + h // 16)], (240, 240, 244))
        cv.poly([(bx + bs // 2, by), (bx + bs // 2, by - h // 5),
                 (bx + bs * 4 // 5, by)], (252, 252, 252))
        cv.poly([(bx + bs // 2, by), (bx + bs // 2, by - h // 6),
                 (bx + bs // 5, by)], (250, 200, 90))
    # gulls
    for gx, gy in ((x + w // 4, y + h // 6), (x + w * 2 // 3, y + h // 8),
                   (x + w * 5 // 6, y + h // 5)):
        cv.line(gx - w // 40, gy, gx, gy - h // 30, (70, 84, 96))
        cv.line(gx, gy - h // 30, gx + w // 40, gy, (70, 84, 96))
    _waves(cv, x, y + h * 7 // 8, w, 2, step=h // 12)
    _tree(cv, x + w // 16, water_y, h // 4)
    _tree(cv, x + w * 15 // 16, water_y, h // 5)


def scene_sudan(cv, x, y, w, h):
    # Voter registration: tent, acacia, queue, dust road, sun.
    _sky(cv, x, y, w, h, (250, 196, 120), (254, 232, 190))
    _sun(cv, x + w * 5 // 6, y + h // 5, h // 8)
    ground = y + h * 3 // 4
    cv.rect(x, ground, w, h // 4, (196, 158, 104))
    # dust road diagonal
    cv.poly([(x, y + h), (x + w * 2 // 5, ground), (x + w * 3 // 5, ground),
             (x + w // 3, y + h)], (216, 182, 128))
    # registration tent centre-left
    tx, tw = x + w // 6, w * 2 // 5
    ty = ground - h * 2 // 5
    cv.poly([(tx, ground), (tx + tw // 2, ty), (tx + tw, ground)],
            (240, 236, 224))
    cv.poly([(tx + tw // 2, ty), (tx + tw, ground),
             (tx + tw * 3 // 4, ground)], (222, 216, 200))
    cv.poly([(tx + tw * 2 // 5, ground), (tx + tw // 2, ty + h // 6),
             (tx + tw * 3 // 5, ground)], (120, 100, 76))
    cv.rect(tx + tw // 2 - 2, ty - h // 8, 4, h // 8, (90, 76, 60))
    _flag(cv, tx + tw // 2 + 2, ty - h // 8, w // 11, h // 10,
          [(204, 32, 40), (250, 250, 250), (30, 30, 34),
           (20, 120, 60)])
    # table with registers + officer
    cv.rect(tx + tw // 5, ground - h // 9, tw // 2, h // 18,
            (140, 104, 66))
    cv.rect(tx + tw // 4, ground - h // 9 - h // 20, tw // 6, h // 20,
            (252, 252, 250))
    cv.rect(tx + tw * 2 // 5, ground - h // 9 - h // 20, tw // 6, h // 20,
            (250, 244, 220))
    _person(cv, tx + tw // 2, ground, h // 4, (52, 84, 140))
    # long queue winding right
    for i in range(10):
        px = tx + tw + i * w // 16
        py = ground + (i % 3) * h // 30
        _person(cv, px, py, h // 5, (88, 66, 52) if i % 2 else
                (64, 72, 88))
    # acacia trees
    for ax, ah in ((x + w // 16, h // 3), (x + w * 7 // 8, h // 4)):
        cv.rect(ax - 2, ground - ah // 2, 4, ah // 2, (96, 66, 40))
        cv.ellipse(ax, ground - ah * 2 // 3, ah // 2, ah // 6,
                   (86, 130, 66))
        cv.ellipse(ax - ah // 4, ground - ah // 2, ah // 3, ah // 8,
                   (100, 146, 76))
    # distant huts
    for hx in (x + w * 3 // 5, x + w * 3 // 4):
        cv.rect(hx, ground - h // 8, w // 12, h // 8, (170, 132, 88))
        cv.poly([(hx - 3, ground - h // 8), (hx + w // 24, ground - h // 5),
                 (hx + w // 12 + 3, ground - h // 8)], (140, 104, 62))
    # birds
    for bx, by in ((x + w // 3, y + h // 7), (x + w * 2 // 5, y + h // 9)):
        cv.line(bx - w // 50, by, bx, by - h // 36, (90, 70, 50))
        cv.line(bx, by - h // 36, bx + w // 50, by, (90, 70, 50))


def scene_cygnus(cv, x, y, w, h):
    # Night launch: Falcon 9 + Cygnus XL, pad, tower, ISS, stars.
    _sky(cv, x, y, w, h, (10, 14, 38), (30, 40, 78))
    _stars(cv, x, y, w, h * 2 // 3, 46)
    cv.circle(x + w * 7 // 8, y + h // 6, h // 10, (240, 242, 230))
    cv.circle(x + w * 7 // 8 - h // 14, y + h // 6 - h // 20, h // 12,
              (10, 14, 38))
    ground = y + h * 5 // 6
    cv.rect(x, ground, w, h // 6, (26, 30, 44))
    # ISS top-left
    ix, iy = x + w // 8, y + h // 7
    cv.rect(ix, iy, w // 10, h // 24, (210, 216, 226))
    cv.rect(ix - w // 12, iy - h // 40, w // 12, h // 14, (70, 100, 170))
    cv.rect(ix + w // 10, iy - h // 40, w // 12, h // 14, (70, 100, 170))
    # launch tower
    tx = x + w * 2 // 5
    cv.rect(tx, ground - h * 3 // 5, w // 16, h * 3 // 5, (90, 96, 110))
    for i in range(5):
        cv.rect(tx, ground - h * 3 // 5 + i * h // 9, w // 16, 3,
                (120, 126, 140))
    cv.rect(tx + w // 16, ground - h // 2, w // 10, h // 20,
            (110, 116, 130))
    # rocket: booster + Cygnus capsule on top
    rx = tx + w // 7
    rw = w // 14
    top = ground - h * 3 // 4
    cv.rect(rx, top + h // 6, rw, ground - top - h // 6,
            (240, 242, 246))
    cv.poly([(rx, top + h // 6), (rx + rw // 2, top),
             (rx + rw, top + h // 6)], (230, 232, 238))
    cv.rect(rx, top + h // 4, rw, h // 20, (200, 60, 50))
    cv.rect(rx + rw // 4, top + h // 3, rw // 2, h // 12, (170, 176, 186))
    # exhaust plume + smoke billow
    cv.poly([(rx, ground), (rx + rw // 2, ground + h // 10),
             (rx + rw, ground)], (252, 170, 60))
    cv.poly([(rx + rw // 4, ground), (rx + rw // 2, ground + h // 14),
             (rx + rw * 3 // 4, ground)], (254, 226, 150))
    _smoke(cv, rx - w // 10, ground - h // 20, h // 7, (150, 152, 164), 170)
    _smoke(cv, rx + rw + w // 10, ground - h // 24, h // 8,
           (150, 152, 164), 160)
    _smoke(cv, rx + rw // 2, ground - h // 10, h // 9, (170, 172, 184), 140)
    # floodlights + service buildings
    for lx in (x + w // 6, x + w * 3 // 4):
        cv.rect(lx, ground - h // 4, 3, h // 4, (80, 86, 100))
        cv.circle(lx + 2, ground - h // 4, h // 16, (255, 240, 190), 120)
        cv.circle(lx + 2, ground - h // 4, h // 28, (255, 246, 210))
    cv.rect(x + w * 3 // 4, ground - h // 7, w // 6, h // 7, (52, 58, 74))
    _windows(cv, x + w * 3 // 4, ground - h // 7, w // 6, h // 7, 3, 2,
             (255, 232, 160))
    # ocean horizon right
    cv.rect(x + w * 3 // 5, ground - 3, w * 2 // 5, 3, (70, 110, 160))


def scene_spainchart(cv, x, y, w, h):
    # Parliament hemicycle: 350 seats as dots, majority marker,
    # Congress silhouette along the bottom.
    import math
    _sky(cv, x, y, w, h, (246, 240, 226), (252, 248, 240))
    # Congress silhouette strip at bottom
    ground = y + h * 7 // 8
    cv.rect(x, ground, w, h // 8, (222, 196, 158))
    fx, fw = x + w * 3 // 8, w // 4
    fy = ground - h // 5
    cv.rect(fx, fy, fw, h // 5, (206, 178, 138))
    cv.poly([(fx - w // 60, fy), (fx + fw // 2, fy - h // 10),
             (fx + fw + w // 60, fy)], (188, 158, 116))
    for i in range(5):
        cx = fx + fw * (i + 1) // 6
        cv.rect(cx - fw // 40, fy + h // 24, fw // 20, h // 8,
                (230, 208, 172))
    _flag(cv, fx + fw // 2, fy - h // 10, w // 14, h // 12,
          [(196, 32, 40), (246, 196, 60), (196, 32, 40)])
    # hemicycle of 350 seat dots
    parties = [(116, (200, 40, 48)),      # PSOE
               (48, (150, 150, 156)),     # others
               (2, (40, 150, 140)),       # UPN
               (132, (36, 84, 170)),      # PP
               (52, (60, 160, 80))]       # Vox
    total = sum(c for c, _ in parties)
    cx, cy = x + w // 2, y + h * 4 // 5
    rows = 8
    radii = [h * (0.30 + 0.085 * r) for r in range(rows)]
    weights = [r for r in radii]
    counts = [max(6, int(round(total * wt / sum(weights))))
              for wt in weights]
    counts[-1] += total - sum(counts)
    # seat index -> party colour, left to right
    seat_col = []
    for c, col in parties:
        seat_col += [col] * c
    idx = 0
    # fill from outer row inward, left to right within each row
    for r in range(rows - 1, -1, -1):
        rad = radii[r]
        n = counts[r]
        for i in range(n):
            ang = math.pi * (1 - (i + 0.5) / n)
            px = int(cx + rad * 1.55 * math.cos(ang))
            py = int(cy - rad * math.sin(ang))
            cv.circle(px, py, max(2, h // 60), seat_col[idx])
            idx += 1
    # majority marker at centre top
    cv.line(cx, cy - int(radii[-1]) - h // 12, cx, cy - int(radii[0]),
            (24, 26, 34), 2)
    cv.circle(cx, cy - int(radii[-1]) - h // 10, h // 28, (24, 26, 34))


SCENES = {
    "spain": scene_spain,
    "spainchart": scene_spainchart,
    "taiwan": scene_taiwan,
    "kharkiv": scene_kharkiv,
    "israel": scene_israel,
    "saudi": scene_saudi,
    "crete": scene_crete,
    "ecuador": scene_ecuador,
    "usa": scene_usa,
    "nz": scene_nz,
    "sudan": scene_sudan,
    "cygnus": scene_cygnus,
}

# ---------- 8 thumbnails ----------


def thumb_f1(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (30, 36, 60), (70, 80, 110))
    cv.rect(x, y + h * 3 // 4, w, h // 4, (52, 54, 60))
    for i in range(4):
        cv.rect(x + i * w // 4, y + h * 7 // 8, w // 8, 3, (240, 240, 240))
    cy = y + h * 3 // 5
    cv.poly([(x + w // 10, cy), (x + w * 2 // 5, cy - h // 6),
             (x + w * 3 // 5, cy - h // 6), (x + w * 9 // 10, cy),
             (x + w * 9 // 10, cy + h // 8), (x + w // 10, cy + h // 8)],
            (210, 40, 40))
    cv.rect(x + w * 2 // 5, cy - h // 4, w // 5, h // 10, (30, 30, 36))
    cv.rect(x + w // 12, cy - h // 4, w // 6, h // 12, (30, 30, 36))
    cv.circle(x + w // 4, cy + h // 8, h // 9, (24, 24, 28))
    cv.circle(x + w * 3 // 4, cy + h // 8, h // 9, (24, 24, 28))
    cv.circle(x + w // 4, cy + h // 8, h // 18, (150, 150, 158))
    cv.circle(x + w * 3 // 4, cy + h // 8, h // 18, (150, 150, 158))
    for i in range(3):
        cv.line(x, cy + i * h // 10, x + w // 8, cy + i * h // 10,
                (255, 255, 255))


def thumb_rugby(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (110, 176, 226), (200, 232, 248))
    cv.rect(x, y + h * 3 // 5, w, h * 2 // 5, (70, 150, 80))
    for i in range(4):
        cv.rect(x + i * w // 4, y + h * 3 // 5, w // 8, h * 2 // 5,
                (80, 162, 90))
    # posts
    px = x + w // 2
    cv.rect(px - w // 6, y + h // 5, 4, h * 2 // 5, (250, 250, 250))
    cv.rect(px + w // 6, y + h // 5, 4, h * 2 // 5, (250, 250, 250))
    cv.rect(px - w // 6, y + h * 2 // 5, w // 3 + 4, 4, (250, 250, 250))
    # ball in flight
    cv.ellipse(x + w * 3 // 4, y + h // 4, w // 10, h // 8, (150, 96, 58))
    cv.line(x + w * 3 // 4 - w // 12, y + h // 4, x + w * 3 // 4 + w // 12,
            y + h // 4, (250, 250, 250))
    cv.line(x + w // 2, y + h * 3 // 5, x + w * 3 // 4 - w // 12,
            y + h // 4, (255, 255, 255))
    # players
    _person(cv, x + w // 4, y + h - 2, h // 3, (30, 60, 140))
    _person(cv, x + w * 2 // 5, y + h - 2, h // 3, (240, 240, 240))
    _person(cv, x + w * 3 // 5, y + h - 2, h // 3, (30, 60, 140))


def thumb_tennis(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (140, 200, 236), (216, 240, 250))
    cv.rect(x, y + h * 3 // 5, w, h * 2 // 5, (196, 110, 70))
    cv.rect(x, y + h * 3 // 5, w, 3, (250, 250, 250))
    # net
    ny = y + h * 3 // 5
    cv.rect(x + w // 6, ny - h // 5, w * 2 // 3, h // 5, (110, 130, 150))
    cv.rect(x + w // 6, ny - h // 5, w * 2 // 3, 4, (250, 250, 250))
    for i in range(6):
        cv.line(x + w // 6 + i * w // 9, ny - h // 5,
                x + w // 6 + i * w // 9, ny, (220, 220, 226))
    # racket + ball
    rx, ry = x + w * 2 // 3, y + h // 4
    cv.ellipse(rx, ry, w // 8, h // 5, (240, 240, 244))
    cv.ellipse(rx, ry, w // 10, h // 6, (140, 200, 236))
    for i in range(-2, 3):
        cv.line(rx + i * w // 40, ry - h // 6, rx + i * w // 40,
                ry + h // 6, (240, 240, 244))
    cv.line(rx, ry + h // 5, rx + w // 10, ry + h * 2 // 5, (120, 84, 52))
    cv.circle(x + w // 3, y + h // 5, h // 10, (200, 230, 90))
    cv.line(x + w // 3, y + h // 5, rx - w // 8, ry, (255, 255, 255))
    _person(cv, x + w // 5, y + h - 2, h // 3, (240, 240, 240))


def thumb_football(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (24, 34, 64), (60, 84, 130))
    # stands
    cv.rect(x, y + h // 6, w, h // 3, (70, 80, 110))
    _crowd(cv, x, y + h // 2, w, 30, h // 6, (200, 190, 180), seed=11)
    for i in range(4):
        cv.circle(x + w * (i + 1) // 5, y + h // 10, h // 12,
                  (255, 244, 200), 110)
    cv.rect(x, y + h // 2, w, h // 2, (64, 140, 76))
    cv.ellipse(x + w // 2, y + h * 3 // 4, w // 6, h // 8, (64, 140, 76))
    cv.line(x + w // 2, y + h // 2, x + w // 2, y + h, (250, 250, 250))
    # ball
    bx, by = x + w * 2 // 3, y + h * 3 // 4
    cv.circle(bx, by, h // 9, (252, 252, 252))
    cv.circle(bx, by, h // 20, (30, 30, 36))
    cv.circle(bx - h // 12, by - h // 14, h // 26, (30, 30, 36))
    cv.circle(bx + h // 12, by + h // 14, h // 26, (30, 30, 36))
    # players
    _person(cv, x + w // 4, y + h - 2, h // 3, (204, 32, 40))
    _person(cv, x + w * 2 // 5, y + h - 2, h // 3, (140, 190, 240))
    _person(cv, x + w * 5 // 6, y + h - 2, h // 3, (204, 32, 40))


def thumb_rain(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (96, 110, 134), (150, 164, 184))
    _cloud(cv, x + w // 3, y + h // 6, w // 5, (80, 90, 108), 230)
    _cloud(cv, x + w * 2 // 3, y + h // 8, w // 6, (70, 80, 98), 230)
    # city skyline
    for i in range(5):
        bx = x + i * w // 5 + 2
        bh = h // 3 + (i * 17) % (h // 4)
        cv.rect(bx, y + h - bh, w // 6, bh, (84, 94, 112))
        _windows(cv, bx, y + h - bh, w // 6, bh, 2, 3, (255, 232, 160))
    # rain streaks
    for i in range(26):
        rx = x + (i * 41) % max(1, w)
        ry = y + h // 4 + (i * 29) % max(1, h // 2)
        cv.line(rx, ry, rx - w // 30, ry + h // 7, (200, 224, 248))
    # puddles
    for i in range(3):
        cv.ellipse(x + w * (i + 1) // 4, y + h - 4, w // 8, h // 16,
                   (140, 180, 220), 180)
    # lightning
    cv.poly([(x + w * 3 // 5, y + h // 5), (x + w * 2 // 3, y + h // 5),
             (x + w * 3 // 5, y + h * 2 // 5), (x + w * 2 // 3, y + h * 2 // 5),
             (x + w * 11 // 20, y + h // 2), (x + w * 3 // 5, y + h // 3)],
            (252, 226, 90))


def thumb_golkar(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (150, 196, 232), (224, 242, 250))
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (150, 132, 104))
    # parliament-style building with dome
    bx, bw = x + w // 6, w * 2 // 3
    by = ground - h * 2 // 5
    cv.rect(bx, by, bw, h * 2 // 5, (238, 232, 218))
    _windows(cv, bx, by, bw, h * 2 // 5, 6, 2, (110, 140, 170))
    cv.ellipse(bx + bw // 2, by - h // 16, bw // 4, h // 6,
               (70, 140, 120))
    cv.rect(bx + bw // 2 - 2, by - h // 4, 4, h // 10, (120, 120, 120))
    _flag(cv, bx + bw // 2 + 2, by - h // 4, w // 9, h // 9,
          [(204, 32, 40), (250, 250, 250)])
    # podium + speaker silhouette
    px = x + w // 2
    cv.poly([(px - w // 10, ground), (px + w // 10, ground),
             (px + w // 14, ground - h // 5), (px - w // 14, ground - h // 5)],
            (110, 84, 58))
    _person(cv, px, ground - h // 5 + h // 20, h // 4, (44, 48, 64))
    cv.line(px + w // 20, ground - h // 4, px + w // 8, ground - h // 3,
            (40, 40, 46))
    # crowd
    _crowd(cv, x + w // 10, y + h - 2, w * 4 // 5, 16, h // 6,
           (80, 70, 66), seed=5)
    _tree(cv, x + w // 12, ground, h // 3)
    _tree(cv, x + w * 11 // 12, ground, h // 4)


def thumb_flood(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (110, 140, 170), (170, 198, 220))
    _cloud(cv, x + w // 4, y + h // 7, w // 6, (96, 110, 130), 220)
    water_y = y + h * 3 // 5
    cv.vgrad(x, water_y, w, h - h * 3 // 5, (84, 128, 150), (60, 100, 126))
    # houses half-submerged
    for i, hx in enumerate((x + w // 10, x + w * 2 // 5, x + w * 7 // 10)):
        hh = h // 4 + (i * 7) % (h // 8)
        cv.rect(hx, water_y - hh // 2, w // 5, hh, (226, 204, 170))
        cv.poly([(hx - 3, water_y - hh // 2), (hx + w // 10, water_y - hh),
                 (hx + w // 5 + 3, water_y - hh // 2)], (160, 84, 58))
        cv.rect(hx + w // 16, water_y - hh // 3, w // 14, hh // 3,
                (100, 130, 160))
    # rescue boat
    bx, by = x + w // 3, y + h * 3 // 4
    cv.poly([(bx, by), (bx + w // 4, by), (bx + w // 5, by + h // 9),
             (bx + w // 24, by + h // 9)], (220, 90, 40))
    _person(cv, bx + w // 10, by + 2, h // 6, (240, 140, 40))
    _person(cv, bx + w // 6, by + 2, h // 6, (60, 90, 140))
    # palm leaning
    cv.line(x + w * 7 // 8, water_y, x + w * 3 // 4, y + h // 5,
            (110, 84, 58))
    for a in range(5):
        ex = x + w * 3 // 4 + (a - 2) * w // 16
        cv.line(x + w * 3 // 4, y + h // 5, ex, y + h // 8, (60, 140, 80))
    # rain
    for i in range(18):
        rx = x + (i * 37) % max(1, w)
        ry = y + h // 4 + (i * 23) % max(1, h // 3)
        cv.line(rx, ry, rx - w // 40, ry + h // 9, (200, 224, 248))
    _waves(cv, x, y + h * 5 // 6, w, 2, step=h // 10)


def thumb_miners(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (246, 188, 120), (252, 228, 180))
    _mountains(cv, x, y + h // 4, w, h // 3, (150, 118, 88))
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (140, 112, 80))
    # mine entrance in hillside
    mx, mw = x + w * 3 // 8, w // 4
    cv.poly([(mx - w // 12, ground), (mx + mw // 2, ground - h * 2 // 5),
             (mx + mw + w // 12, ground)], (128, 100, 74))
    cv.ellipse(mx + mw // 2, ground - h // 8, mw // 3, h // 6,
               (26, 24, 26))
    cv.rect(mx + mw // 2 - mw // 3, ground - h // 8, mw * 2 // 3, h // 8,
            (26, 24, 26))
    # timber frame
    cv.rect(mx + mw // 6, ground - h // 4, 4, h // 4, (110, 84, 56))
    cv.rect(mx + mw * 5 // 6, ground - h // 4, 4, h // 4, (110, 84, 56))
    cv.rect(mx + mw // 6, ground - h // 4, mw * 2 // 3, 4, (110, 84, 56))
    # cart on rails
    cx0 = x + w // 8
    cv.line(cx0, ground - 2, mx + mw // 2, ground - 2, (80, 80, 86))
    cv.line(cx0, ground + 2, mx + mw // 2, ground + 2, (80, 80, 86))
    cv.rect(cx0 + w // 20, ground - h // 7, w // 7, h // 9, (90, 90, 96))
    cv.poly([(cx0 + w // 20, ground - h // 7), (cx0 + w // 10, ground - h // 5),
             (cx0 + w // 20 + w // 7, ground - h // 7)], (50, 48, 52))
    cv.circle(cx0 + w // 12, ground - 2, h // 22, (40, 40, 46))
    cv.circle(cx0 + w // 12 + w // 10, ground - 2, h // 22, (40, 40, 46))
    # miners with lamps
    for px in (x + w * 3 // 4, x + w * 5 // 6):
        _person(cv, px, ground, h // 4, (70, 62, 54))
        cv.circle(px, ground - h // 4 + h // 30, h // 20, (250, 220, 120))
    # spoil heaps
    for hx in (x + w // 20, x + w * 7 // 10):
        cv.poly([(hx, ground), (hx + w // 12, ground - h // 8),
                 (hx + w // 6, ground)], (110, 92, 68))


THUMBS = {
    "f1": thumb_f1,
    "rugby": thumb_rugby,
    "tennis": thumb_tennis,
    "football": thumb_football,
    "rain": thumb_rain,
    "golkar": thumb_golkar,
    "flood": thumb_flood,
    "miners": thumb_miners,
}
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
     (-85, 66), (-80, 62), (-78, 58), (-76, 50), (-70, 45), (-66, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 31), (-81, 25), (-84, 29),
     (-89, 29), (-94, 29), (-97, 26), (-97, 20), (-95, 17), (-90, 14),
     (-83, 9), (-79, 9), (-84, 14), (-88, 15), (-92, 15), (-97, 16),
     (-102, 18), (-105, 21), (-108, 24), (-111, 28), (-114, 31),
     (-117, 33), (-121, 36), (-124, 41), (-124, 47), (-128, 51),
     (-133, 57), (-145, 60), (-155, 58), (-162, 61), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33),
     (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-69, -54),
     (-71, -54), (-73, -47), (-73, -40), (-71, -31), (-70, -20),
     (-70, -18), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4),
     (-79, 9)],
    # Africa
    [(-17, 15), (-16, 21), (-15, 27), (-10, 31), (-6, 35), (0, 36),
     (10, 37), (11, 34), (19, 30), (30, 31), (33, 28), (35, 24),
     (37, 22), (39, 20), (40, 15), (43, 12), (48, 11), (51, 12),
     (48, 5), (42, -1), (40, -7), (39, -13), (36, -20), (33, -26),
     (28, -33), (20, -35), (17, -33), (15, -27), (13, -18), (12, -10),
     (9, -2), (9, 4), (4, 6), (-3, 5), (-8, 4), (-13, 8), (-17, 15)],
    # Eurasia
    [(-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 50), (2, 51), (5, 53),
     (8, 55), (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 59),
     (30, 60), (28, 66), (32, 70), (45, 68), (58, 69), (70, 72),
     (85, 73), (100, 77), (115, 73), (130, 72), (150, 70), (170, 66),
     (178, 65), (170, 60), (158, 52), (156, 50), (142, 50), (141, 45),
     (140, 40), (135, 35), (129, 33), (122, 31), (120, 26), (114, 22),
     (108, 16), (109, 12), (106, 9), (103, 2), (100, 6), (98, 10),
     (97, 15), (94, 17), (92, 16), (89, 22), (86, 20), (80, 15),
     (77, 8), (72, 20), (68, 23), (66, 25), (61, 25), (57, 26),
     (56, 27), (50, 29), (48, 30), (50, 25), (55, 24), (59, 22),
     (55, 17), (52, 15), (45, 12), (43, 12), (42, 15), (39, 21),
     (35, 28), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40),
     (15, 38), (16, 40), (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37),
     (-6, 36), (-9, 37), (-9, 43)],
    # SE Asia islands (rough)
    [(95, 5), (100, 2), (105, -2), (110, -3), (115, -2), (119, -1),
     (120, 1), (115, 2), (108, 1), (100, 3), (95, 5)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (147, -39), (150, -37), (153, -30), (153, -25),
     (151, -24), (149, -20), (146, -19), (143, -15), (142, -11),
     (142, -17), (139, -18), (136, -15), (135, -12), (132, -11),
     (126, -14), (122, -17), (118, -20), (113, -22)],
    # New Zealand
    [(167, -46), (169, -44), (171, -42), (173, -41), (174, -40),
     (176, -38), (178, -37), (176, -36), (174, -37), (173, -39),
     (172, -41), (169, -43), (167, -45), (167, -46)],
]

# Pin label offsets (dx, dy) in map px for crowded areas.
PIN_OFFSETS = {
    1: (-14, 16), 3: (14, -16), 13: (20, 16), 6: (-16, 18),
    14: (-24, -8), 15: (-28, -20), 28: (0, -28), 30: (26, -12),
    29: (18, 16), 16: (-20, 16), 27: (18, 12), 17: (16, -16),
    22: (-22, 10), 23: (18, 18), 25: (16, -18), 26: (-18, 14),
    5: (10, 18), 4: (-16, -14),
}


def draw_world_map(cv, x, y, w, h, pins):
    def proj(lon, lat):
        px = x + int((lon + 180) / 360 * w)
        py = y + int((85 - lat) / 160 * h)
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        cv.poly(pts, (120, 164, 110))
        for i in range(len(pts)):
            cv.line(pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0],
                    pts[(i + 1) % len(pts)][1], (86, 124, 80), 1)
    for n, lon, lat in pins:
        px, py = proj(lon, lat)
        dx, dy = PIN_OFFSETS.get(n, (0, 0))
        lx, ly = px + dx, py + dy
        if dx or dy:
            cv.line(px, py, lx, ly, (179, 32, 44), 1)
        cv.circle(px, py, 3, (179, 32, 44))
        r = 11
        cv.circle(lx, ly, r, (179, 32, 44))
        cv.circle(lx, ly, r, (255, 255, 255), 0)
        s = str(n)
        # number drawn by caller font engine is unavailable here;
        # use tiny block digits via rects fallback is avoided -
        # main.py overlays numbers. Store positions on the canvas.
        if not hasattr(cv, "pin_labels"):
            cv.pin_labels = []
        cv.pin_labels.append((lx, ly, n))
