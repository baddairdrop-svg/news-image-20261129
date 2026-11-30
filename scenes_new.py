"""Original procedural illustrations for THE WORLD IN ONE DAY.

Every scene is drawn with code only (no photos, no AI rasters),
each with its own viewpoint, palette and composition. Scenes
receive canvas-pixel coordinates (x, y, w, h) and draw inside
that box.
"""

# ---------- shared helpers ----------


def _sky(cv, x, y, w, h, top, bottom):
    cv.vgrad(x, y, w, h, top, bottom)


def _sun(cv, cx, cy, r, col=(255, 214, 120)):
    cv.circle(cx, cy, r * 2, col, 60)
    cv.circle(cx, cy, r, col)


def _cloud(cv, cx, cy, s, col=(255, 255, 255), a=200):
    cv.ellipse(cx, cy, s, s // 3, col, a)
    cv.ellipse(cx - s // 2, cy + s // 8, s * 2 // 3, s // 4, col, a)
    cv.ellipse(cx + s // 2, cy + s // 8, s * 2 // 3, s // 4, col, a)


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
    cv.rect(x, y, max(2, w // 18), h * 2, pole)
    band = h // len(stripes)
    for i, col in enumerate(stripes):
        cv.rect(x + max(2, w // 18), y + i * band, w, band, col)


def _shadow(cv, x, y, w, h, a=90):
    cv.ellipse(x + w // 2, y + h, w // 2, max(2, h // 6), (20, 20, 30), a)


# ---------- 11 main scenes ----------


def scene_spain(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (246, 178, 106), (252, 226, 178))
    _sun(cv, x + w * 4 // 5, y + h // 5, h // 10)
    ground = y + h * 3 // 4
    cv.rect(x, ground, w, h // 4, (150, 128, 104))
    # Congress of Deputies: steps, columns, pediment
    bx, bw = x + w // 6, w * 2 // 3
    by = y + h // 4
    cv.poly([(bx, by + h // 10), (bx + bw // 2, by),
             (bx + bw, by + h // 10)], (232, 222, 200))
    cv.rect(bx, by + h // 10, bw, h // 16, (240, 232, 214))
    for i in range(7):
        cx = bx + bw // 12 + i * bw // 7
        cv.rect(cx, by + h // 10 + h // 16, bw // 22,
                ground - by - h // 6, (244, 238, 222))
        cv.rect(cx - 1, by + h // 10 + h // 16, bw // 22 + 2, 3,
                (214, 204, 182))
    cv.rect(bx - w // 30, ground - h // 12, bw + w // 15, h // 12,
            (222, 210, 186))
    for i in range(3):
        cv.rect(bx - w // 20 - i * 3, ground - i * h // 40,
                bw + w // 10 + i * 6, h // 40, (206, 194, 168))
    # Spanish flag on the roof
    _flag(cv, bx + bw // 2 - 2, by - h // 8, w // 8, h // 9,
          [(198, 40, 50), (250, 196, 60), (198, 40, 50)])
    # lion statues flanking the steps
    for lx in (bx - w // 12, bx + bw + w // 24):
        cv.rect(lx, ground - h // 10, w // 16, h // 10, (196, 186, 164))
        cv.circle(lx + w // 32, ground - h // 10, w // 28,
                  (206, 196, 174))
    _crowd(cv, x + w // 12, y + h - 4, w * 5 // 6, 14, h // 6,
           (70, 60, 70))


def scene_taiwan(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (140, 188, 228), (196, 224, 246))
    # mainland (left) and island (right) as map-like landmasses
    cv.poly([(x, y), (x + w // 3, y), (x + w * 2 // 5, y + h // 3),
             (x + w // 3, y + h * 2 // 3), (x + w * 2 // 5, y + h),
             (x, y + h)], (108, 160, 96))
    cv.poly([(x + w * 3 // 4, y + h // 6), (x + w * 7 // 8, y + h // 4),
             (x + w * 5 // 6, y + h * 3 // 4), (x + w * 2 // 3, y + h // 2)],
            (88, 146, 86))
    # strait with dashed median line
    for i in range(6):
        yy = y + i * h // 6 + h // 12
        cv.line(x + w // 2, yy, x + w // 2 + w // 24, yy + h // 14,
                (240, 120, 90), 3)
    # patrol ship in the strait
    sx, sy = x + w * 9 // 16, y + h * 3 // 5
    cv.poly([(sx, sy), (sx + w // 5, sy), (sx + w // 6, sy + h // 10),
             (sx + w // 24, sy + h // 10)], (70, 80, 96))
    cv.rect(sx + w // 12, sy - h // 12, w // 14, h // 12, (90, 102, 120))
    cv.line(sx + w // 10, sy - h // 12, sx + w // 10, sy - h // 5,
            (60, 66, 80), 2)
    for i in range(4):
        cv.ellipse(sx - i * w // 16, sy + h // 8, w // 18, h // 40,
                   (255, 255, 255), 150)
    # jet overhead
    jx, jy = x + w * 3 // 5, y + h // 5
    cv.poly([(jx, jy), (jx + w // 7, jy + h // 20), (jx + w // 16, jy + h // 8),
             (jx - w // 20, jy + h // 10)], (86, 96, 112))
    cv.line(jx - w // 6, jy + h // 16, jx, jy + h // 16, (255, 255, 255), 3)
    _cloud(cv, x + w // 5, y + h // 8, w // 8)
    _cloud(cv, x + w * 4 // 5, y + h // 9, w // 10)


def scene_kharkiv(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (96, 104, 128), (176, 160, 150))
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (88, 84, 88))
    # factory block with broken roofline
    bx, bw = x + w // 8, w * 3 // 5
    by = y + h // 4
    cv.rect(bx, by, bw, ground - by, (150, 138, 130))
    cv.poly([(bx + bw * 2 // 5, by), (bx + bw * 3 // 5, by + h // 6),
             (bx + bw * 4 // 5, by)], (96, 104, 128))
    for r in range(3):
        for c in range(6):
            wx = bx + 8 + c * bw // 6
            wy = by + 8 + r * (ground - by) // 4
            col = (60, 58, 64) if (r + c) % 3 else (210, 170, 90)
            cv.rect(wx, wy, bw // 10, (ground - by) // 7, col)
    # chimneys and smoke
    for cx in (bx + bw // 6, bx + bw * 2 // 3):
        cv.rect(cx, by - h // 5, bw // 14, h // 5, (120, 110, 104))
    for i in range(7):
        cv.circle(bx + bw // 6 + i * w // 22, by - h // 5 - i * h // 16,
                  w // 16 + i * 2, (70, 68, 76), 170 - i * 18)
    # fire glow in the breach
    cv.ellipse(bx + bw * 3 // 5, by + h // 6, w // 12, h // 9,
               (240, 130, 50), 200)
    cv.ellipse(bx + bw * 3 // 5, by + h // 6, w // 20, h // 14,
               (255, 200, 90), 220)
    # fire truck foreground
    tx, ty = x + w * 3 // 5, ground - h // 7
    cv.rect(tx, ty, w // 4, h // 9, (196, 40, 44))
    cv.rect(tx + w // 5, ty - h // 16, w // 12, h // 16, (214, 60, 60))
    cv.rect(tx + w // 24, ty - h // 22, w // 7, h // 22, (230, 230, 235))
    for wx in (tx + w // 20, tx + w // 5):
        cv.circle(wx, ty + h // 9, h // 22, (30, 30, 36))
    cv.line(tx + w // 16, ty - h // 16, bx + bw * 3 // 5, by + h // 8,
            (170, 210, 240), 3)


def scene_israel(cv, x, y, w, h):
    # interior: panelled wall, tall windows, long table
    cv.vgrad(x, y, w, h, (238, 230, 214), (214, 200, 176))
    for i in range(3):
        wx = x + w // 10 + i * w // 3
        cv.rect(wx, y + h // 12, w // 6, h // 2, (190, 212, 232))
        cv.frame(wx, y + h // 12, w // 6, h // 2, (120, 104, 82), 3)
        cv.line(wx + w // 12, y + h // 12, wx + w // 12, y + h // 12 + h // 2,
                (120, 104, 82), 2)
    # flags either side
    _flag(cv, x + w // 24, y + h // 8, w // 9, h // 7,
          [(40, 84, 170), (250, 250, 250), (40, 84, 170)])
    _flag(cv, x + w * 5 // 6, y + h // 8, w // 9, h // 7,
          [(40, 84, 170), (250, 250, 250), (40, 84, 170)])
    # long table with seated silhouettes
    ty = y + h * 3 // 5
    cv.poly([(x + w // 8, ty + h // 4), (x + w // 4, ty),
             (x + w * 3 // 4, ty), (x + w * 7 // 8, ty + h // 4)],
            (120, 88, 58))
    cv.rect(x + w // 8, ty + h // 4, w * 3 // 4, h // 14, (100, 72, 46))
    for i in range(5):
        px = x + w // 4 + i * w // 9
        _person(cv, px, ty + 4, h // 5, (44, 48, 66))
    for i in range(4):
        px = x + w * 2 // 7 + i * w // 9
        cv.rect(px, ty + h // 16, w // 14, h // 20, (252, 250, 244))
    cv.rect(x, y + h - h // 10, w, h // 10, (150, 128, 100))


def scene_saudi(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (252, 196, 130), (250, 232, 200))
    _sun(cv, x + w // 6, y + h // 4, h // 9)
    ground = y + h * 2 // 3
    cv.rect(x, ground, w, h // 3, (176, 168, 158))
    cv.rect(x, ground + h // 8, w, 3, (240, 236, 226))
    # hangar
    hx = x + w * 3 // 5
    cv.poly([(hx, ground), (hx, y + h // 3), (hx + w // 5, y + h // 4),
             (hx + w * 2 // 5, y + h // 3), (hx + w * 2 // 5, ground)],
            (140, 148, 156))
    cv.rect(hx + w // 12, y + h // 2, w // 4, ground - y - h // 2,
            (104, 112, 120))
    # C-130 transport on the apron
    px, py = x + w // 10, ground - h // 8
    cv.ellipse(px + w // 5, py, w // 5, h // 11, (104, 112, 104))
    cv.poly([(px + w * 2 // 5, py - h // 20), (px + w // 2, py - h // 4),
             (px + w * 11 // 20, py - h // 4), (px + w * 9 // 20, py)],
            (96, 104, 96))
    cv.poly([(px + w // 6, py - h // 16), (px + w * 5 // 16, py - h // 5),
             (px + w * 3 // 8, py - h // 5), (px + w // 4, py - h // 16)],
            (88, 96, 88))
    for i in range(4):
        cv.circle(px + w // 8 + i * w // 14, py - h // 40, 3,
                  (40, 46, 44))
    for wx in (px + w // 10, px + w // 4):
        cv.circle(wx, py + h // 11, h // 24, (30, 32, 34))
    # flags of the pact partners
    _flag(cv, x + w * 4 // 5, y + h // 3, w // 10, h // 8,
          [(30, 110, 60), (30, 110, 60)])
    _flag(cv, x + w * 7 // 8, y + h // 3, w // 10, h // 8,
          [(30, 110, 60), (250, 250, 250), (30, 110, 60)])


def scene_crete(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (150, 200, 238), (214, 236, 248))
    sea = y + h * 2 // 5
    cv.vgrad(x, sea, w, h - h * 2 // 5, (52, 130, 186), (30, 92, 150))
    # rocky coast right
    cv.poly([(x + w * 3 // 4, sea), (x + w * 7 // 8, y + h // 4),
             (x + w, y + h // 3), (x + w, y + h), (x + w * 4 // 5, y + h)],
            (168, 150, 126))
    # coast-guard cutter
    bx, by = x + w // 8, sea + h // 6
    cv.poly([(bx, by), (bx + w // 3, by), (bx + w // 4, by + h // 9),
             (bx + w // 16, by + h // 9)], (240, 244, 248))
    cv.rect(bx, by - h // 20, w // 3, h // 20, (220, 60, 50))
    cv.rect(bx + w // 10, by - h // 9, w // 10, h // 14, (250, 250, 252))
    cv.line(bx + w // 6, by - h // 9, bx + w // 6, by - h // 5,
            (80, 88, 100), 2)
    # small migrant boat with people
    mx, my = x + w * 9 // 16, sea + h // 3
    cv.poly([(mx, my), (mx + w // 6, my), (mx + w // 7, my + h // 12),
             (mx + w // 30, my + h // 12)], (120, 96, 70))
    for i in range(5):
        _person(cv, mx + w // 24 + i * w // 36, my + 2, h // 8,
                (60, 54, 60))
    # helicopter with searchlight
    hx, hy = x + w * 3 // 5, y + h // 8
    cv.ellipse(hx, hy, w // 12, h // 14, (240, 140, 40))
    cv.rect(hx + w // 12, hy - 2, w // 8, 4, (200, 110, 30))
    cv.line(hx - w // 10, hy - h // 12, hx + w // 10, hy - h // 12,
            (60, 60, 66), 3)
    cv.poly([(hx - w // 20, hy + h // 14), (hx + w // 20, hy + h // 14),
             (mx + w // 12, my)], (255, 240, 170), 90)
    for i in range(5):
        cv.ellipse(x + i * w // 5 + w // 12, sea + h // 2 + (i % 2) * 4,
                   w // 14, 3, (255, 255, 255), 130)


def scene_ecuador(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (170, 208, 240), (226, 240, 250))
    # Andes backdrop
    cv.poly([(x, y + h // 2), (x + w // 4, y + h // 6),
             (x + w // 2, y + h // 2)], (120, 140, 168))
    cv.poly([(x + w // 5, y + h // 2), (x + w * 3 // 5, y + h // 8),
             (x + w, y + h // 2)], (140, 158, 182))
    cv.poly([(x + w * 3 // 5 - w // 16, y + h // 8 + h // 12),
             (x + w * 3 // 5, y + h // 8),
             (x + w * 3 // 5 + w // 16, y + h // 8 + h // 12)],
            (250, 250, 252))
    ground = y + h * 3 // 4
    cv.rect(x, ground, w, h // 4, (140, 168, 110))
    # school polling station
    bx, bw = x + w // 5, w * 3 // 5
    by = y + h * 2 // 5
    cv.rect(bx, by, bw, ground - by, (246, 240, 222))
    cv.poly([(bx - w // 24, by), (bx + bw // 2, by - h // 8),
             (bx + bw + w // 24, by)], (176, 84, 60))
    for i in range(4):
        cv.rect(bx + bw // 10 + i * bw // 4, by + h // 10, bw // 8,
                h // 7, (120, 160, 200))
    cv.rect(bx + bw * 2 // 5, ground - h // 5, bw // 5, h // 5,
            (110, 78, 52))
    _flag(cv, bx + bw // 2 - 2, by - h // 4, w // 9, h // 9,
          [(250, 200, 50), (40, 80, 170), (210, 50, 50)])
    # voter queue and ballot box
    for i in range(6):
        _person(cv, bx - w // 14 + i * w // 16, y + h - 4, h // 6,
                (66, 60, 74))
    cv.rect(bx + bw + w // 16, ground + h // 12, w // 10, h // 9,
            (250, 250, 252))
    cv.frame(bx + bw + w // 16, ground + h // 12, w // 10, h // 9,
             (90, 90, 100), 2)
    cv.rect(bx + bw + w // 12, ground + h // 12 + 3, w // 16, 3,
            (90, 90, 100))


def scene_usa(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (120, 178, 232), (204, 230, 248))
    _cloud(cv, x + w // 6, y + h // 8, w // 9)
    _cloud(cv, x + w * 5 // 6, y + h // 10, w // 11)
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (120, 168, 100))
    # Capitol dome
    cx = x + w * 2 // 5
    base = ground
    cv.rect(cx - w // 4, base - h // 5, w // 2, h // 5, (244, 242, 236))
    for i in range(6):
        cv.rect(cx - w // 4 + w // 20 + i * w // 13, base - h // 5,
                w // 40, h // 5, (222, 220, 212))
    cv.rect(cx - w // 6, base - h // 3, w // 3, h // 8, (240, 238, 232))
    cv.ellipse(cx, base - h // 3, w // 7, h // 6, (238, 236, 230))
    cv.rect(cx - 2, base - h // 3 - h // 5, 4, h // 9, (200, 198, 190))
    cv.circle(cx, base - h // 3 - h // 5, 4, (176, 141, 38))
    # wings
    cv.rect(cx - w * 2 // 5, base - h // 7, w // 6, h // 7,
            (238, 236, 230))
    cv.rect(cx + w // 4, base - h // 7, w // 6, h // 7, (238, 236, 230))
    # GPU chip foreground right
    gx, gy, gs = x + w * 3 // 5, y + h // 2, w // 4
    cv.rect(gx, gy, gs, gs * 3 // 4, (34, 96, 60))
    cv.rect(gx + gs // 4, gy + gs // 6, gs // 2, gs * 5 // 12,
            (24, 24, 30))
    cv.rect(gx + gs // 3, gy + gs // 4, gs // 3, gs // 4, (60, 64, 74))
    for i in range(5):
        cv.line(gx + i * gs // 5, gy - h // 16, gx + i * gs // 5, gy,
                (200, 176, 90), 3)
        cv.line(gx + i * gs // 5, gy + gs * 3 // 4,
                gx + i * gs // 5, gy + gs * 3 // 4 + h // 16,
                (200, 176, 90), 3)
    cv.circle(gx + gs // 2, gy + gs * 3 // 8, gs // 12, (118, 220, 140))


def scene_nz(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (140, 196, 236), (216, 238, 250))
    # harbour
    sea = y + h * 3 // 5
    cv.vgrad(x, sea, w, h * 2 // 5, (70, 140, 190), (46, 106, 160))
    # hills behind
    cv.poly([(x, sea), (x + w // 3, y + h // 4), (x + w * 3 // 5, sea)],
            (96, 140, 96))
    cv.poly([(x + w // 2, sea), (x + w * 4 // 5, y + h // 3), (x + w, sea)],
            (110, 152, 104))
    # the Beehive: stepped cone tower
    cx = x + w * 2 // 5
    base = sea
    for i in range(5):
        ww = w // 3 - i * w // 18
        cv.rect(cx - ww // 2, base - (i + 1) * h // 11, ww, h // 11,
                (226, 214, 192) if i % 2 else (214, 200, 176))
    cv.rect(cx - 3, base - 5 * h // 11 - h // 14, 6, h // 14,
            (120, 110, 96))
    _flag(cv, cx, base - 5 * h // 11 - h // 7, w // 11, h // 10,
          [(30, 60, 130), (30, 60, 130), (30, 60, 130)])
    # parliament wing
    cv.rect(cx + w // 5, base - h // 6, w // 4, h // 6, (232, 224, 204))
    for i in range(4):
        cv.rect(cx + w // 5 + 6 + i * w // 17, base - h // 6 + 4, w // 30,
                h // 8, (140, 170, 200))
    # boat on the harbour
    bx, by = x + w * 3 // 5, sea + h // 8
    cv.poly([(bx, by), (bx + w // 6, by), (bx + w // 7, by + h // 14),
             (bx + w // 30, by + h // 14)], (250, 250, 252))
    cv.line(bx + w // 12, by, bx + w // 12, by - h // 6, (90, 90, 100), 2)
    cv.poly([(bx + w // 12, by - h // 6), (bx + w // 12, by),
             (bx + w // 6, by)], (250, 250, 252))


def scene_sudan(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (252, 214, 150), (252, 238, 204))
    _sun(cv, x + w * 5 // 6, y + h // 6, h // 9)
    ground = y + h * 3 // 5
    cv.rect(x, ground, w, h * 2 // 5, (206, 170, 118))
    # acacia tree
    tx = x + w * 4 // 5
    cv.line(tx, ground + h // 8, tx, y + h // 4, (110, 84, 56), 5)
    cv.line(tx, y + h // 3, tx - w // 8, y + h // 5, (110, 84, 56), 3)
    cv.line(tx, y + h // 3, tx + w // 8, y + h // 5, (110, 84, 56), 3)
    cv.ellipse(tx, y + h // 5, w // 6, h // 10, (96, 138, 70))
    # registration tent
    bx, bw = x + w // 8, w // 2
    by = ground - h // 6
    cv.poly([(bx, by), (bx + bw // 2, by - h // 7), (bx + bw, by)],
            (240, 236, 226))
    cv.rect(bx, by, bw, ground - by + h // 10, (246, 242, 234))
    cv.rect(bx + bw * 2 // 5, by + h // 12, bw // 5,
            ground - by + h // 10 - h // 12, (120, 100, 80))
    # officials at a table
    cv.rect(bx + bw // 6, ground + h // 16, bw // 2, h // 16,
            (140, 108, 74))
    for i in range(2):
        _person(cv, bx + bw // 4 + i * bw // 4, ground + h // 16,
                h // 6, (70, 62, 58))
    # queue of voters
    for i in range(7):
        _person(cv, bx + bw + w // 16 + i * w // 18, y + h - 4,
                h // 6, (88, 70, 56))
    # flag
    _flag(cv, x + w // 16, y + h // 5, w // 9, h // 8,
          [(30, 30, 30), (200, 40, 40), (30, 120, 60)])


def scene_cygnus(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (10, 14, 38), (36, 44, 84))
    # stars
    for i in range(26):
        sx = x + (i * 53 + 17) % max(1, w)
        sy = y + (i * 29 + 7) % max(1, h // 2)
        cv.circle(sx, sy, 2, (255, 255, 240), 200)
    # ISS silhouette top right
    ix, iy = x + w * 3 // 4, y + h // 7
    cv.rect(ix, iy, w // 5, h // 26, (210, 216, 228))
    cv.rect(ix + w // 12, iy - h // 16, w // 26, h // 16, (210, 216, 228))
    cv.rect(ix - w // 8, iy - h // 20, w // 10, h // 14, (70, 110, 190))
    cv.rect(ix + w // 5 + w // 40, iy - h // 20, w // 10, h // 14,
            (70, 110, 190))
    # launch tower
    ground = y + h * 7 // 8
    cv.rect(x, ground, w, h // 8, (26, 30, 44))
    tx = x + w * 2 // 5
    cv.rect(tx - w // 12, y + h // 4, w // 18, ground - y - h // 4,
            (120, 128, 142))
    for i in range(5):
        cv.line(tx - w // 12, y + h // 4 + i * h // 9, tx,
                y + h // 4 + i * h // 9 + h // 18, (120, 128, 142), 2)
    # rocket rising with flame and smoke
    rx = tx + w // 16
    ry = y + h // 5
    cv.rect(rx, ry + h // 10, w // 16, h // 3, (240, 242, 246))
    cv.poly([(rx, ry + h // 10), (rx + w // 32, ry),
             (rx + w // 16, ry + h // 10)], (240, 242, 246))
    cv.rect(rx, ry + h // 6, w // 16, h // 24, (200, 60, 50))
    cv.poly([(rx + w // 32, ry + h // 10 + h // 3),
             (rx - w // 40, ry + h * 3 // 5),
             (rx + w // 32 + w // 20, ry + h * 3 // 5)],
            (255, 170, 60), 230)
    cv.poly([(rx + w // 32, ry + h // 10 + h // 3),
             (rx + w // 60, ry + h // 2),
             (rx + w // 32 + w // 30, ry + h // 2)], (255, 230, 150), 240)
    for i in range(6):
        cv.ellipse(rx + w // 32 + (i % 3 - 1) * w // 10,
                   ground - h // 12 + (i // 3) * h // 20, w // 9,
                   h // 14, (200, 204, 216), 130)
    cv.circle(rx + w // 32, ry + h // 10 + h // 3, w // 8,
              (255, 190, 90), 110)


SCENES = {
    "spain": scene_spain,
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


# ---------- 8 additional-news thumbnails ----------


def thumb_f1(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (30, 36, 66), (70, 84, 128))
    cv.rect(x, y + h * 3 // 4, w, h // 4, (40, 42, 52))
    for i in range(4):
        cv.rect(x + i * w // 4, y + h * 3 // 4, w // 8, 3, (240, 240, 240))
    # car silhouette
    cy = y + h * 3 // 5
    cv.poly([(x + w // 8, cy), (x + w * 3 // 8, cy - h // 5),
             (x + w * 5 // 8, cy - h // 5), (x + w * 7 // 8, cy)],
            (40, 200, 180))
    cv.rect(x + w * 3 // 8, cy - h // 3, w // 4, h // 8, (30, 160, 150))
    for wx in (x + w // 4, x + w * 3 // 4):
        cv.circle(wx, cy + h // 10, h // 9, (16, 16, 20))
        cv.circle(wx, cy + h // 10, h // 18, (180, 184, 190))
    # chequered flag
    fx = x + w * 4 // 5
    cv.rect(fx, y + 2, 2, h // 2, (220, 220, 224))
    for r in range(3):
        for c in range(3):
            col = (20, 20, 24) if (r + c) % 2 else (245, 245, 245)
            cv.rect(fx + 2 + c * w // 18, y + 2 + r * h // 12, w // 18,
                    h // 12, col)


def thumb_rugby(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (86, 160, 90), (60, 130, 70))
    cv.rect(x, y + h // 2, w, 3, (245, 245, 245))
    # goal posts
    px = x + w // 2
    cv.rect(px - w // 5, y + h // 8, 3, h // 2, (245, 245, 245))
    cv.rect(px + w // 5, y + h // 8, 3, h // 2, (245, 245, 245))
    cv.rect(px - w // 5, y + h // 3, w * 2 // 5 + 3, 3, (245, 245, 245))
    # ball in flight
    cv.ellipse(x + w // 3, y + h // 3, w // 9, h // 8, (140, 90, 50))
    cv.line(x + w // 3 - w // 12, y + h // 3, x + w // 3 + w // 12,
            y + h // 3, (245, 240, 230), 2)
    # players
    _person(cv, x + w // 5, y + h - 3, h // 3, (30, 60, 130))
    _person(cv, x + w * 4 // 5, y + h - 3, h // 3, (30, 110, 60))


def thumb_tennis(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (196, 110, 70), (170, 92, 58))
    # net
    cv.rect(x, y + h // 2, w, h // 10, (40, 40, 48))
    for i in range(8):
        cv.line(x + i * w // 8, y + h // 2, x + i * w // 8,
                y + h // 2 + h // 10, (120, 120, 128), 1)
    cv.rect(x, y + h // 2 - 3, w, 3, (250, 250, 250))
    # racket
    rx, ry = x + w * 2 // 3, y + h // 4
    cv.ellipse(rx, ry, w // 6, h // 5, (250, 250, 250))
    cv.ellipse(rx, ry, w // 7, h // 6, (196, 110, 70))
    cv.line(rx, ry + h // 6, rx + w // 8, ry + h * 2 // 5, (90, 60, 40), 4)
    # ball
    cv.circle(x + w // 4, y + h // 3, h // 10, (210, 230, 90))
    cv.line(x + w // 4 - w // 10, y + h // 3 + h // 12, x + w // 4,
            y + h // 3, (255, 255, 255), 2)


def thumb_football(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (80, 156, 84), (58, 126, 66))
    # goal
    gx, gy = x + w // 6, y + h // 4
    cv.rect(gx, gy, w * 2 // 3, 4, (250, 250, 250))
    cv.rect(gx, gy, 4, h // 2, (250, 250, 250))
    cv.rect(gx + w * 2 // 3, gy, 4, h // 2, (250, 250, 250))
    for i in range(5):
        cv.line(gx + i * w // 8, gy, gx + i * w // 8, gy + h // 2,
                (220, 228, 220), 1)
    # ball heading in
    bx, by = gx + w // 3, gy + h // 8
    cv.circle(bx, by, h // 8, (250, 250, 250))
    cv.circle(bx, by, h // 20, (30, 30, 36))
    cv.line(bx - w // 5, by + h // 8, bx - h // 10, by, (255, 255, 255), 2)
    # player
    _person(cv, x + w * 4 // 5, y + h - 3, h // 3, (200, 40, 44))


def thumb_rain(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (110, 130, 160), (150, 168, 192))
    _cloud(cv, x + w // 3, y + h // 4, w // 4, (70, 80, 100), 235)
    _cloud(cv, x + w * 2 // 3, y + h // 5, w // 5, (84, 94, 114), 235)
    for i in range(9):
        rx = x + (i * 23 + 9) % max(1, w)
        ry = y + h // 2 + (i * 13) % max(1, h // 3)
        cv.line(rx, ry, rx - 3, ry + h // 7, (220, 234, 250), 2)
    # umbrella + puddle
    ux = x + w // 2
    cv.poly([(ux - w // 4, y + h * 3 // 5), (ux, y + h * 2 // 5),
             (ux + w // 4, y + h * 3 // 5)], (200, 50, 60))
    cv.line(ux, y + h * 3 // 5, ux, y + h - 4, (60, 50, 50), 3)
    cv.ellipse(ux, y + h - 3, w // 4, 3, (120, 160, 210), 180)


def thumb_golkar(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (250, 214, 90), (238, 186, 60))
    # banyan tree emblem simplified: trunk + canopy
    cx = x + w // 2
    cv.ellipse(cx, y + h // 3, w // 3, h // 4, (60, 130, 60))
    cv.rect(cx - 3, y + h // 3, 6, h // 3, (110, 80, 50))
    for i in range(4):
        cv.line(cx, y + h // 3 + i * 3, cx - w // 5 + i * w // 12,
                y + h * 2 // 3, (110, 80, 50), 2)
    # podium
    cv.rect(x + w // 4, y + h * 3 // 4, w // 2, h // 5, (140, 100, 40))
    cv.rect(x + w // 5, y + h * 3 // 4 - 4, w * 3 // 5, 5, (110, 78, 30))
    _person(cv, cx, y + h * 3 // 4 - 2, h // 4, (50, 46, 60))


def thumb_flood(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (150, 190, 226), (200, 224, 242))
    water = y + h * 2 // 5
    cv.vgrad(x, water, w, h - h * 2 // 5, (90, 150, 200), (60, 120, 178))
    # palm leaning
    px = x + w // 5
    cv.line(px, y + h - 2, px + w // 8, y + h // 4, (120, 96, 64), 4)
    for i in range(5):
        cv.line(px + w // 8, y + h // 4, px + w // 8 + (i - 2) * w // 7,
                y + h // 8 + abs(i - 2) * 3, (60, 140, 70), 3)
    # submerged house + car roof
    cv.rect(x + w // 2, water - h // 6, w // 3, h // 6, (240, 230, 210))
    cv.poly([(x + w // 2 - 3, water - h // 6),
             (x + w * 2 // 3, water - h // 3),
             (x + w * 5 // 6 + 3, water - h // 6)], (170, 80, 60))
    cv.rect(x + w // 8, water + h // 8, w // 4, h // 10, (60, 80, 110))
    for i in range(4):
        cv.ellipse(x + i * w // 4 + w // 10, water + h // 3, w // 10, 2,
                   (255, 255, 255), 140)


def thumb_miners(cv, x, y, w, h):
    cv.vgrad(x, y, w, h, (240, 200, 150), (250, 230, 190))
    # mountains
    cv.poly([(x, y + h), (x + w // 3, y + h // 4), (x + w * 2 // 3, y + h)],
            (150, 120, 96))
    cv.poly([(x + w // 3, y + h), (x + w * 2 // 3, y + h // 6), (x + w, y + h)],
            (132, 104, 84))
    # mine entrance
    mx = x + w * 2 // 5
    cv.poly([(mx, y + h), (mx, y + h * 3 // 5), (mx + w // 8, y + h // 2),
             (mx + w // 4, y + h * 3 // 5), (mx + w // 4, y + h)],
            (40, 34, 30))
    # coal truck
    tx, ty = x + w // 12, y + h * 3 // 4
    cv.rect(tx, ty, w // 3, h // 7, (70, 70, 78))
    cv.rect(tx + w // 3, ty + h // 20, w // 8, h // 8, (90, 90, 98))
    cv.poly([(tx + 2, ty), (tx + w // 6, ty - h // 8), (tx + w // 3, ty)],
            (36, 34, 36))
    for wx in (tx + w // 12, tx + w // 3):
        cv.circle(wx, ty + h // 7, h // 16, (24, 24, 28))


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

# ---------- world map ----------

# Simplified continent outlines as (lon, lat) polygons.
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
    13: (-34, -20), 15: (16, -26), 16: (-36, 2), 17: (16, 18),
    1: (-10, -22), 3: (16, -20), 6: (-36, 8), 19: (14, 10),
    14: (18, 16), 5: (14, -18), 12: (-30, -14),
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
