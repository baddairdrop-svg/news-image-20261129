"""Final-redesign procedural illustrations (dark editorial theme).

New compositions for every pictured story: different viewpoints,
objects and lighting from the previous edition. Code only, no
photos, no AI rasters. Scenes receive canvas-pixel coordinates.
"""
import math

from scenes_champ import (
    _sky, _sun, _cloud, _person, _crowd, _flag, _windows, _tree,
    _waves, _smoke, _stars, _mountains, _ship, _jet,
    draw_world_map, CONTINENTS, PIN_OFFSETS,
)

__all__ = ["SCENES", "draw_world_map", "CONTINENTS", "PIN_OFFSETS"]


def scene_spainbars(cv, x, y, w, h):
    # Horizontal seat bars (PP 132, PSOE 116, Vox 52, others 50)
    # with the 176 majority line; Congress silhouette below.
    cv.vgrad(x, y, w, h, (16, 22, 42), (24, 32, 56))
    bars = [(132, (70, 130, 220)), (116, (220, 70, 80)),
            (52, (90, 190, 110)), (50, (150, 156, 168))]
    bx = x + w // 8
    bw = w * 13 // 16
    bh = h // 7
    by = y + h // 8
    for i, (seats, col) in enumerate(bars):
        yy = by + i * (bh + h // 16)
        cv.rect(bx, yy, bw, bh, (40, 48, 72))
        cv.rect(bx, yy, bw * seats // 350, bh, col)
        cv.rect(bx, yy, bw * seats // 350, 3, (255, 255, 255))
    # majority line at 176
    mx = bx + bw * 176 // 350
    cv.rect(mx, by - h // 24, 3, 4 * bh + 3 * (h // 16) + h // 12,
            (250, 210, 90))
    cv.circle(mx + 1, by - h // 16, h // 26, (250, 210, 90))
    # Congress silhouette
    ground = y + h * 15 // 16
    fx, fw = x + w * 3 // 8, w // 4
    fy = ground - h // 7
    cv.rect(fx, fy, fw, h // 7, (52, 60, 84))
    cv.poly([(fx - w // 60, fy), (fx + fw // 2, fy - h // 14),
             (fx + fw + w // 60, fy)], (66, 76, 102))
    for i in range(5):
        cx = fx + fw * (i + 1) // 6
        cv.rect(cx - fw // 40, fy + h // 40, fw // 20, h // 12,
                (120, 132, 158))
    _flag(cv, fx + fw // 2, fy - h // 14, w // 14, h // 12,
          [(196, 32, 40), (246, 196, 60), (196, 32, 40)])
    _crowd(cv, x + w // 10, y + h - 2, w * 4 // 5, 18, h // 7,
           (10, 12, 20), seed=9)


def scene_beijing(cv, x, y, w, h):
    # Press podium with microphones; strait map on the backdrop.
    cv.vgrad(x, y, w, h, (18, 26, 48), (30, 40, 66))
    # backdrop map panel
    mx, my, mw, mh = x + w // 8, y + h // 10, w * 3 // 4, h // 2
    cv.vgrad(mx, my, mw, mh, (46, 84, 130), (34, 64, 104))
    cv.poly([(mx, my + mh), (mx, my + mh // 3),
             (mx + mw // 3, my + mh // 2), (mx + mw // 4, my + mh)],
            (90, 140, 96))
    cv.ellipse(mx + mw * 3 // 4, my + mh * 3 // 5, mw // 8, mh // 4,
               (90, 140, 96))
    for i in range(4):
        yy = my + mh // 6 + i * mh // 5
        cv.line(mx + mw // 2, yy, mx + mw // 2, yy + mh // 10,
                (250, 250, 250))
    cv.frame(mx, my, mw, mh, (120, 140, 170), 3)
    # flags either side of backdrop
    _flag(cv, x + w // 20, y + h // 8, w // 11, h // 8, [(204, 32, 40)])
    _flag(cv, x + w * 17 // 20, y + h // 8, w // 11, h // 8,
          [(204, 32, 40), (40, 70, 160)])
    # podium centre foreground
    px, pw = x + w * 2 // 5, w // 5
    py = y + h * 3 // 5
    cv.poly([(px, y + h), (px + pw, y + h), (px + pw * 4 // 5, py),
             (px + pw // 5, py)], (110, 84, 58))
    cv.rect(px + pw // 10, py - h // 16, pw * 4 // 5, h // 16,
            (140, 110, 74))
    # official behind podium
    _person(cv, px + pw // 2, py + h // 12, h // 3, (30, 34, 48))
    cv.circle(px + pw // 2, py - h // 6, h // 12, (226, 190, 160))
    # microphones
    for i, dx in enumerate((-pw // 4, 0, pw // 4)):
        cv.line(px + pw // 2 + dx, py, px + pw // 2 + dx // 2,
                py - h // 7, (20, 20, 26))
        cv.circle(px + pw // 2 + dx // 2, py - h // 7, h // 30,
                  (40, 40, 48))
    # camera silhouettes bottom corners
    for cx0 in (x + w // 12, x + w * 5 // 6):
        cv.rect(cx0, y + h * 4 // 5, w // 9, h // 8, (14, 16, 24))
        cv.rect(cx0 + w // 18, y + h * 4 // 5 - h // 16, w // 18, h // 16,
                (14, 16, 24))
        cv.circle(cx0 + w // 18, y + h * 4 // 5 + h // 16, h // 24,
                  (70, 90, 120))


def scene_kharkivair(cv, x, y, w, h):
    # Aerial view: factory roof with blast hole, smoke, fire.
    cv.vgrad(x, y, w, h, (52, 56, 64), (66, 68, 72))
    # surrounding blocks / roads
    cv.rect(x, y + h * 4 // 5, w, h // 5, (44, 46, 52))
    cv.rect(x + w * 4 // 5, y, w // 5, h, (44, 46, 52))
    for i in range(5):
        cv.rect(x + i * w // 5, y + h * 4 // 5 + h // 12, w // 10, 3,
                (200, 200, 190))
    # main hall roof (top-down)
    hx, hy, hw, hh = x + w // 10, y + h // 8, w * 3 // 5, h * 3 // 5
    cv.rect(hx, hy, hw, hh, (128, 118, 110))
    for i in range(6):
        cv.rect(hx + i * hw // 6, hy, 3, hh, (104, 96, 90))
    for i in range(4):
        cv.rect(hx, hy + i * hh // 4, hw, 3, (104, 96, 90))
    _windows(cv, hx, hy, hw, hh, 6, 4, (84, 90, 100))
    # blast hole with fire
    cx0, cy0 = hx + hw * 3 // 5, hy + hh * 2 // 5
    cv.ellipse(cx0, cy0, hw // 5, hh // 4, (30, 28, 30))
    cv.ellipse(cx0, cy0, hw // 8, hh // 6, (240, 110, 40))
    cv.ellipse(cx0, cy0, hw // 14, hh // 10, (252, 196, 80))
    for i in range(5):
        ang = i * 1.26
        rx = int(cx0 + hw // 4 * math.cos(ang))
        ry = int(cy0 + hh // 3 * math.sin(ang))
        cv.poly([(rx - hw // 20, ry), (rx, ry - hh // 12),
                 (rx + hw // 20, ry)], (110, 102, 94))
    _smoke(cv, cx0 + hw // 6, cy0 - hh // 3, h // 7, (40, 40, 46), 180)
    _smoke(cv, cx0 + hw // 3, cy0 - hh // 2, h // 8, (40, 40, 46), 150)
    # second hall intact, right
    cv.rect(x + w * 3 // 4, y + h // 6, w // 6, h * 2 // 5,
            (118, 108, 100))
    _windows(cv, x + w * 3 // 4, y + h // 6, w // 6, h * 2 // 5, 3, 4,
             (84, 90, 100))
    # fire trucks on road below (top-down boxes + lights)
    for tx in (x + w // 5, x + w * 2 // 5):
        ty = y + h * 5 // 6
        cv.rect(tx, ty, w // 8, h // 10, (196, 44, 40))
        cv.rect(tx + w // 16, ty + 2, w // 16, h // 10 - 4,
                (220, 70, 60))
        cv.circle(tx + w // 16, ty + h // 20, 4, (255, 220, 120))
    # water arcs toward hole
    for i in range(6):
        t = i / 5
        wx = int(x + w // 4 + (cx0 - x - w // 4) * t)
        wy = int(y + h * 5 // 6 - h // 3 * t)
        cv.circle(wx, wy, 3, (170, 210, 240), 200)


def scene_israel_ext(cv, x, y, w, h):
    # Government building exterior, flags, empty chairs outside.
    _sky(cv, x, y, w, h, (120, 170, 220), (200, 228, 244))
    _sun(cv, x + w // 8, y + h // 5, h // 10)
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (150, 140, 118))
    # ministry block
    bx, bw = x + w // 5, w * 3 // 5
    by = ground - h * 3 // 5
    cv.rect(bx, by, bw, h * 3 // 5, (232, 226, 212))
    _windows(cv, bx, by, bw, h * 3 // 5, 6, 4, (110, 140, 170))
    cv.rect(bx - w // 40, by - h // 14, bw + w // 20, h // 14,
            (190, 182, 164))
    cv.rect(bx + bw // 2 - bw // 10, ground - h // 4, bw // 5, h // 4,
            (90, 80, 66))
    for i in range(4):
        cv.rect(bx + bw // 8 + i * bw // 5, ground - h * 3 // 5,
                bw // 14, h * 3 // 5, (246, 242, 232))
    # flags on roof + poles
    _flag(cv, bx + bw // 2, by - h // 5, w // 10, h // 9,
          [(40, 80, 180), (250, 250, 250), (40, 80, 180)])
    _flag(cv, x + w // 12, ground - h // 2, w // 11, h // 9,
          [(40, 80, 180), (250, 250, 250), (40, 80, 180)])
    _flag(cv, x + w * 5 // 6, ground - h // 2, w // 11, h // 9,
          [(250, 250, 250), (40, 80, 180), (250, 250, 250)])
    # two empty chairs + table foreground (talks collapsed)
    for cx0 in (x + w * 2 // 5, x + w * 3 // 5):
        cv.rect(cx0, ground + h // 16, w // 14, h // 14, (90, 70, 50))
        cv.rect(cx0, ground - h // 12, w // 14, h // 10, (110, 88, 62))
        cv.rect(cx0 + 2, ground + h // 16 + h // 14, 3, h // 16,
                (70, 56, 40))
        cv.rect(cx0 + w // 14 - 5, ground + h // 16 + h // 14, 3,
                h // 16, (70, 56, 40))
    cv.rect(x + w * 9 // 20, ground + h // 20, w // 10, h // 24,
            (140, 112, 74))
    cv.rect(x + w * 9 // 20 + w // 40, ground + h // 20 - h // 16,
            w // 20, h // 16, (252, 252, 250))
    # departing official silhouette
    _person(cv, x + w * 3 // 4, y + h - 2, h // 4, (52, 56, 72))
    _tree(cv, x + w // 16, ground, h // 3)
    _tree(cv, x + w * 15 // 16, ground, h // 4)


def scene_saudi_tail(cv, x, y, w, h):
    # C-130 tail + soldier formation close-up, desert dusk.
    _sky(cv, x, y, w, h, (250, 186, 110), (254, 228, 182))
    _sun(cv, x + w * 5 // 6, y + h // 4, h // 8, (255, 200, 110))
    _mountains(cv, x, y + h // 3, w, h // 4, (196, 160, 118))
    ground = y + h * 3 // 4
    cv.rect(x, ground, w, h // 4, (168, 150, 128))
    # C-130 rear fuselage + tail, left
    fx, fy = x + w // 16, ground - h // 3
    cv.ellipse(fx + w // 5, fy, w // 5, h // 6, (110, 118, 110))
    cv.poly([(fx + w // 4, fy - h // 12), (fx + w // 3, fy - h // 3),
             (fx + w * 2 // 5, fy - h // 3), (fx + w * 2 // 5, fy)],
            (96, 104, 96))
    cv.rect(fx + w // 3, fy - h // 3, w // 10, h // 12, (60, 64, 60))
    cv.rect(fx + w // 12, fy + h // 12, w // 4, h // 10, (86, 94, 86))
    # open cargo ramp
    cv.poly([(fx + w // 16, fy + h // 10), (fx + w // 4, fy + h // 10),
             (fx + w // 3, ground), (fx, ground)], (76, 84, 76))
    # crates on ramp
    for i in range(3):
        cv.rect(fx + w // 12 + i * w // 16, ground - h // 10 - i * 3,
                w // 14, h // 10, (150, 124, 84))
    # flags centre
    _flag(cv, x + w * 9 // 20, ground - h * 3 // 5, w // 10, h // 8,
          [(20, 100, 50)])
    _flag(cv, x + w * 11 // 20, ground - h * 3 // 5, w // 10, h // 8,
          [(16, 110, 60), (240, 240, 240), (16, 110, 60)])
    # formation right, two ranks
    for r in range(2):
        for i in range(6):
            _person(cv, x + w * 3 // 5 + i * w // 16,
                    y + h - r * h // 12, h // 5 - r * h // 30,
                    (66, 74, 58))
    # officer saluting front
    _person(cv, x + w // 2, y + h - 2, h // 4, (52, 60, 46))
    cv.line(x + w // 2 + w // 40, y + h - h // 5, x + w // 2 + w // 16,
            y + h - h // 4, (52, 60, 46))


def scene_crete_night(cv, x, y, w, h):
    # Night rescue: cutter searchlight on migrant boat, moon.
    _sky(cv, x, y, w, h, (10, 16, 38), (26, 40, 70))
    _stars(cv, x, y, w, h // 2, 34)
    cv.circle(x + w * 7 // 8, y + h // 6, h // 9, (240, 242, 230))
    cv.circle(x + w * 7 // 8 - h // 16, y + h // 6 - h // 20, h // 11,
              (10, 16, 38))
    sea_y = y + h * 2 // 5
    cv.vgrad(x, sea_y, w, h - h * 2 // 5, (20, 48, 80), (12, 32, 58))
    # cliffs silhouette left
    cv.poly([(x, sea_y), (x + w // 5, sea_y - h // 5),
             (x + w * 2 // 5, sea_y)], (16, 22, 34))
    # cutter left with searchlight beam to boat right
    _ship(cv, x + w // 8, y + h * 3 // 5, w // 3, h // 7,
          hull=(24, 54, 96), cabin=(200, 208, 218))
    bx, by = x + w * 3 // 4, y + h * 3 // 4
    cv.poly([(x + w // 4, y + h // 2), (bx, by - h // 10),
             (bx + w // 6, by)], (255, 240, 170), 70)
    cv.circle(x + w // 4, y + h // 2, h // 16, (255, 246, 210))
    # migrant boat in the beam
    cv.poly([(bx, by), (bx + w // 5, by), (bx + w // 6, by + h // 10),
             (bx + w // 30, by + h // 10)], (120, 96, 70))
    for i in range(6):
        _person(cv, bx + w // 30 + i * w // 36, by + 2, h // 9,
                (30, 28, 34))
    # life rings in water
    for lx in (x + w // 2, x + w * 3 // 5):
        cv.circle(lx, y + h * 4 // 5, h // 18, (240, 110, 40))
        cv.circle(lx, y + h * 4 // 5, h // 32, (20, 48, 80))
    # helicopter silhouette top
    hx, hy = x + w // 2, y + h // 6
    cv.ellipse(hx, hy, w // 12, h // 12, (18, 22, 34))
    cv.rect(hx + w // 12, hy - 2, w // 8, 4, (18, 22, 34))
    cv.line(hx - w // 10, hy - h // 10, hx + w // 10, hy - h // 10,
            (18, 22, 34))
    cv.circle(hx, hy + h // 14, 3, (255, 90, 80))
    _waves(cv, x, y + h * 5 // 6, w, 2, (150, 190, 220), step=h // 10)


def scene_ecuador_ballot(cv, x, y, w, h):
    # Close-up: hand marking ballot, ballot box, queue behind.
    _sky(cv, x, y, w, h, (140, 196, 232), (220, 240, 248))
    _mountains(cv, x, y + h // 6, w, h // 4, (120, 140, 160),
               snow=(250, 252, 255))
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (150, 132, 104))
    # school building small in background
    bx, bw = x + w * 3 // 5, w // 3
    by = ground - h // 3
    cv.rect(bx, by, bw, h // 3, (240, 226, 196))
    cv.poly([(bx - w // 40, by), (bx + bw // 2, by - h // 10),
             (bx + bw + w // 40, by)], (180, 90, 60))
    _windows(cv, bx, by + h // 16, bw, h // 6, 3, 2, (110, 150, 180))
    # big ballot paper left foreground
    px, py, pw, ph = x + w // 10, y + h // 4, w * 2 // 5, h // 2
    cv.rect(px + 6, py + 6, pw, ph, (180, 174, 158))
    cv.rect(px, py, pw, ph, (252, 252, 250))
    cv.rect(px, py, pw, ph // 6, (246, 196, 60))
    cv.rect(px, py + ph // 6, pw, ph // 12, (40, 70, 160))
    cv.rect(px, py + ph // 4, pw, ph // 12, (204, 32, 40))
    for i in range(4):
        yy = py + ph * 2 // 5 + i * ph // 7
        cv.frame(px + pw // 10, yy, pw // 8, ph // 10, (90, 90, 96), 2)
        cv.rect(px + pw // 4, yy + ph // 30, pw // 2, ph // 16,
                (170, 170, 176))
    # marked box (X) on second row
    yy = py + ph * 2 // 5 + ph // 7
    cv.line(px + pw // 10, yy, px + pw // 10 + pw // 8, yy + ph // 10,
            (30, 30, 36))
    cv.line(px + pw // 10, yy + ph // 10, px + pw // 10 + pw // 8, yy,
            (30, 30, 36))
    # pen diagonal
    cv.line(px + pw * 3 // 4, py + ph // 3, px + pw // 5,
            yy + ph // 12, (36, 60, 140))
    cv.circle(px + pw // 5, yy + ph // 12, 3, (20, 30, 70))
    # ballot box right foreground
    qx, qy = x + w * 3 // 5, ground - h // 4
    cv.rect(qx, qy, w // 5, h // 4, (70, 110, 170))
    cv.rect(qx, qy, w // 5, h // 20, (50, 84, 140))
    cv.rect(qx + w // 16, qy + h // 10, w // 10, h // 8,
            (252, 252, 250))
    # voter with inked finger
    _person(cv, qx + w // 4, ground, h // 4, (76, 64, 60))
    cv.circle(qx + w // 4 + w // 30, ground - h // 6, h // 26,
              (90, 60, 140))
    # queue behind
    for i in range(5):
        _person(cv, x + w // 2 + i * w // 12, y + h - 2, h // 6,
                (96, 70, 80) if i % 2 else (76, 64, 60))


def scene_usa_dusk(cv, x, y, w, h):
    # Capitol at dusk, GPU chip hologram above the dome.
    _sky(cv, x, y, w, h, (36, 44, 84), (120, 90, 110))
    _stars(cv, x, y, w, h // 3, 22)
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (40, 52, 44))
    cx = x + w // 2
    cv.rect(cx - w * 3 // 8, ground - h // 4, w * 3 // 4, h // 4,
            (216, 210, 200))
    _windows(cv, cx - w * 3 // 8, ground - h // 4, w * 3 // 4, h // 4,
             10, 2, (255, 220, 150))
    cv.rect(cx - w // 6, ground - h * 2 // 5, w // 3, h * 3 // 20,
            (224, 218, 208))
    for i in range(5):
        colx = cx - w // 8 + i * w // 16
        cv.rect(colx, ground - h * 2 // 5, w // 40, h * 3 // 20,
                (238, 234, 226))
    cv.poly([(cx - w // 6, ground - h * 2 // 5), (cx, ground - h // 2),
             (cx + w // 6, ground - h * 2 // 5)], (206, 200, 190))
    cv.ellipse(cx, ground - h // 2, w // 7, h // 6, (224, 220, 212))
    cv.rect(cx - w // 24, ground - h * 2 // 3, w // 12, h // 8,
            (224, 220, 212))
    cv.rect(cx - 2, ground - h * 3 // 4, 4, h // 10, (190, 186, 178))
    _flag(cv, cx + 4, ground - h * 3 // 4, w // 11, h // 11,
          [(204, 32, 40), (250, 250, 250), (204, 32, 40),
           (250, 250, 250), (40, 60, 140)])
    # hologram chip above dome
    gx, gy, gw, gh = cx - w // 8, y + h // 16, w // 4, h // 5
    cv.rect(gx, gy, gw, gh, (24, 70, 66))
    cv.frame(gx, gy, gw, gh, (90, 230, 190), 2)
    cv.rect(gx + gw // 4, gy + gh // 4, gw // 2, gh // 2,
            (60, 160, 140))
    for i in range(4):
        px = gx + gw // 6 + i * gw // 5
        cv.line(px, gy + gh, px, gy + gh + h // 14, (90, 230, 190))
        cv.line(px, gy - h // 14, px, gy, (90, 230, 190))
    for i in range(3):
        py = gy + gh // 5 + i * gh // 3
        cv.line(gx - w // 24, py, gx, py, (90, 230, 190))
        cv.line(gx + gw, py, gx + gw + w // 24, py, (90, 230, 190))
    # projection beam
    cv.poly([(cx - w // 16, ground - h * 2 // 3),
             (cx + w // 16, ground - h * 2 // 3),
             (gx + gw, gy + gh), (gx, gy + gh)], (90, 230, 190), 36)
    # flags foreground
    for i, fx in enumerate((x + w // 12, x + w * 5 // 6)):
        _flag(cv, fx, ground - h // 2 + i * h // 16, w // 10, h // 9,
              [(204, 32, 40), (250, 250, 250), (204, 32, 40),
               (250, 250, 250), (40, 60, 140)])


def scene_nz_sunset(cv, x, y, w, h):
    # Beehive at sunset from the harbour, ferry crossing.
    _sky(cv, x, y, w, h, (250, 170, 110), (252, 220, 170))
    _sun(cv, x + w * 5 // 6, y + h // 4, h // 9, (255, 200, 110))
    _mountains(cv, x, y + h // 4, w, h // 4, (120, 110, 130))
    water_y = y + h * 3 // 5
    cv.vgrad(x, water_y, w, h - h * 3 // 5, (90, 110, 150),
             (60, 84, 124))
    # sun glitter path
    for i in range(6):
        yy = water_y + i * h // 14
        cv.line(x + w * 3 // 4, yy, x + w * 11 // 12, yy,
                (255, 220, 160))
    cx = x + w * 2 // 5
    base_y = water_y
    tiers = 5
    for i in range(tiers):
        tw = w * (tiers - i) // 12
        ty = base_y - (i + 1) * h // 11
        cv.rect(cx - tw // 2, ty, tw, h // 11, (240, 230, 214))
        _windows(cv, cx - tw // 2, ty, tw, h // 11, 4 + (tiers - i),
                 1, (255, 214, 140))
        cv.rect(cx - tw // 2 - 2, ty, tw + 4, 3, (190, 178, 158))
    cv.rect(cx - 2, base_y - tiers * h // 11 - h // 12, 4, h // 12,
            (160, 152, 138))
    _flag(cv, cx + 2, base_y - tiers * h // 11 - h // 12, w // 12,
          h // 11, [(30, 60, 140), (204, 32, 40)])
    # parliament wing
    cv.rect(cx - w // 3, base_y - h // 4, w // 5, h // 4,
            (232, 222, 206))
    cv.poly([(cx - w // 3, base_y - h // 4),
             (cx - w // 3 + w // 10, base_y - h // 3),
             (cx - w // 3 + w // 5, base_y - h // 4)], (198, 188, 168))
    _windows(cv, cx - w // 3, base_y - h // 4, w // 5, h // 4, 4, 2,
             (255, 214, 140))
    # ferry crossing right
    fx, fy = x + w * 3 // 5, y + h * 3 // 4
    cv.poly([(fx, fy), (fx + w // 4, fy), (fx + w // 5, fy + h // 10),
             (fx + w // 20, fy + h // 10)], (240, 240, 244))
    cv.rect(fx + w // 16, fy - h // 10, w // 6, h // 10, (250, 250, 252))
    _windows(cv, fx + w // 16, fy - h // 10, w // 6, h // 10, 4, 1,
             (90, 120, 150))
    cv.rect(fx + w // 12, fy - h // 6, w // 20, h // 16, (60, 64, 72))
    for i in range(3):
        cv.line(fx - i * w // 24, fy + h // 10 + i * 3, fx,
                fy + h // 10 + i * 3, (255, 255, 255))
    # sailboat left
    bx, by = x + w // 8, y + h * 4 // 5
    cv.poly([(bx, by), (bx + w // 10, by), (bx + w // 12, by + h // 16),
             (bx + w // 50, by + h // 16)], (240, 240, 244))
    cv.poly([(bx + w // 20, by), (bx + w // 20, by - h // 5),
             (bx + w // 12, by)], (252, 252, 252))
    # gulls
    for gx, gy in ((x + w // 4, y + h // 6), (x + w * 2 // 3, y + h // 8)):
        cv.line(gx - w // 40, gy, gx, gy - h // 30, (70, 60, 60))
        cv.line(gx, gy - h // 30, gx + w // 40, gy, (70, 60, 60))


def scene_sudan_desk(cv, x, y, w, h):
    # Registration desk close-up: ledger, officer, queue, acacia.
    _sky(cv, x, y, w, h, (250, 196, 120), (254, 232, 190))
    _sun(cv, x + w // 8, y + h // 5, h // 8)
    ground = y + h * 4 // 5
    cv.rect(x, ground, w, h // 5, (196, 158, 104))
    # tent canopy overhead
    cv.poly([(x, y + h // 6), (x + w // 2, y + h // 20),
             (x + w, y + h // 6), (x + w, y + h // 4),
             (x, y + h // 4)], (240, 236, 224))
    cv.poly([(x + w // 2, y + h // 20), (x + w, y + h // 6),
             (x + w, y + h // 4), (x + w // 2, y + h // 5)],
            (222, 216, 200))
    for px in (x + w // 12, x + w * 11 // 12):
        cv.rect(px, y + h // 6, 4, ground - y - h // 6, (110, 92, 70))
    _flag(cv, x + w // 2 + 2, y + h // 20 - h // 10, w // 11, h // 10,
          [(204, 32, 40), (250, 250, 250), (30, 30, 34),
           (20, 120, 60)])
    # long desk centre
    dx, dw = x + w // 6, w * 2 // 3
    dy = ground - h // 5
    cv.rect(dx, dy, dw, h // 16, (140, 104, 66))
    cv.rect(dx + w // 20, dy + h // 16, 4, h // 8, (110, 84, 52))
    cv.rect(dx + dw - w // 20, dy + h // 16, 4, h // 8, (110, 84, 52))
    # open ledger + pen
    lx = dx + dw // 4
    cv.poly([(lx, dy), (lx + dw // 4, dy - h // 20),
             (lx + dw // 2, dy), (lx + dw // 4, dy + h // 30)],
            (252, 252, 250))
    for i in range(3):
        cv.line(lx + dw // 12, dy - h // 40 + i * 4,
                lx + dw // 5, dy - h // 40 + i * 4, (170, 170, 176))
        cv.line(lx + dw * 3 // 10, dy - h // 40 + i * 4,
                lx + dw * 2 // 5, dy - h // 40 + i * 4, (170, 170, 176))
    cv.line(lx + dw * 3 // 5, dy - h // 10, lx + dw * 2 // 5, dy,
            (36, 60, 140))
    # officer behind desk, voter in front signing
    _person(cv, dx + dw // 2, dy + h // 16, h // 3, (52, 84, 140))
    _person(cv, dx + dw * 3 // 4, ground, h // 3, (88, 66, 52))
    # queue winding right
    for i in range(5):
        _person(cv, x + w * 3 // 5 + i * w // 14,
                ground + (i % 2) * h // 24, h // 5,
                (64, 72, 88) if i % 2 else (88, 66, 52))
    # acacia right background
    ax = x + w * 7 // 8
    cv.rect(ax - 2, ground - h // 6, 4, h // 6, (96, 66, 40))
    cv.ellipse(ax, ground - h // 4, h // 5, h // 14, (86, 130, 66))
    # ballot box on desk end
    cv.rect(dx + dw * 5 // 6, dy - h // 9, dw // 8, h // 9,
            (70, 110, 170))
    cv.rect(dx + dw * 5 // 6, dy - h // 9, dw // 8, h // 40,
            (50, 84, 140))


def scene_cygnus_air(cv, x, y, w, h):
    # Rocket airborne: plume trail, Earth curve, ISS ahead.
    _sky(cv, x, y, w, h, (6, 8, 26), (20, 30, 62))
    _stars(cv, x, y, w, h, 52)
    # Earth curve bottom (kept inside the image box)
    cv.ellipse(x + w // 2, y + h * 7 // 8, w * 3 // 4, h // 8,
               (36, 80, 140))
    cv.ellipse(x + w // 2, y + h * 7 // 8, w * 3 // 4, h // 8,
               (70, 130, 190), 60)
    for i in range(5):
        cx0 = x + w // 6 + i * w // 6
        cv.ellipse(cx0, y + h * 5 // 6, w // 10, h // 16,
                   (240, 246, 252), 150)
    # ISS top-right
    ix, iy = x + w * 3 // 4, y + h // 7
    cv.rect(ix, iy, w // 10, h // 24, (210, 216, 226))
    cv.rect(ix - w // 12, iy - h // 40, w // 12, h // 14, (70, 100, 170))
    cv.rect(ix + w // 10, iy - h // 40, w // 12, h // 14, (70, 100, 170))
    # rocket diagonal centre, nose toward ISS
    rx, ry = x + w * 2 // 5, y + h * 3 // 5
    rw, rh = w // 16, h // 3
    cv.poly([(rx, ry), (rx + rw, ry), (rx + rw, ry - rh * 3 // 4),
             (rx + rw // 2, ry - rh), (rx, ry - rh * 3 // 4)],
            (240, 242, 246))
    cv.rect(rx, ry - rh * 3 // 5, rw, rh // 12, (200, 60, 50))
    cv.rect(rx + rw // 4, ry - rh * 2 // 5, rw // 2, rh // 6,
            (170, 176, 186))
    # plume
    cv.poly([(rx, ry), (rx + rw // 2, ry + rh // 2), (rx + rw, ry)],
            (252, 170, 60))
    cv.poly([(rx + rw // 4, ry), (rx + rw // 2, ry + rh // 3),
             (rx + rw * 3 // 4, ry)], (254, 226, 150))
    # smoke trail curving down-left (inside the box)
    for i in range(6):
        sx = rx - i * w // 18
        sy = ry + rh // 3 + i * h // 20
        _smoke(cv, sx, sy, h // 10 + i * 2, (150, 152, 164),
               160 - i * 18)
    # trajectory dashes toward ISS
    for i in range(4):
        t = i / 4
        dx = int(rx + rw // 2 + (ix - rx) * t)
        dy = int(ry - rh + (iy - (ry - rh)) * t)
        cv.circle(dx, dy, 3, (250, 210, 90), 200)
    # moon
    cv.circle(x + w // 8, y + h // 6, h // 11, (240, 242, 230))
    cv.circle(x + w // 8 - h // 18, y + h // 6 - h // 24, h // 13,
              (6, 8, 26))


SCENES = {
    "spainchart": scene_spainbars,
    "taiwan": scene_beijing,
    "kharkiv": scene_kharkivair,
    "israel": scene_israel_ext,
    "saudi": scene_saudi_tail,
    "crete": scene_crete_night,
    "ecuador": scene_ecuador_ballot,
    "usa": scene_usa_dusk,
    "nz": scene_nz_sunset,
    "sudan": scene_sudan_desk,
    "cygnus": scene_cygnus_air,
}
