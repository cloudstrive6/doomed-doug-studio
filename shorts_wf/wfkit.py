"""WF flat-explainer scene kit for automated Shorts: draws a checked cloud plan (shorts_a2/plan.py format) in the WF
look that Doomed Doug moved to on 2026-12-25 (Bryce: "Switch the cloud Shorts to the new WF style").

The plan is untrusted data and nothing in it is executed: it only picks names from the fixed tables below (the same
names as shorts_a2/kit.py, so the writer, the plan checker and every trust rule stay the same) and numbers inside
the ranges plan.py allows. The look comes from shorts_wf/wf.py: flat shapes with no ink outlines, Doug full body in his
red cap (bust for corner reactions), red chips, word-timed captions in a pill near the top, hard cuts, a slow push-in, elements
popping in on the beat, a white flash and shake on the hit.

    register(wf_module, plan)   adds one scene per line to wf.SCENES and returns the WF plan fields
"""
from __future__ import annotations

import math
import os
import random

import wf as F
import field
import doug_body as DB
from wf import (W, H, NAVY, SKIN, RED, RED_D, YEL, GRN, GRN_D, BROWN, WHITE, CREAM, GREY, DARK, BLUE, ORANGE,
                PURPLE, poly, circle, ellipse, rrect, line, shade, mix, ease, pop, vgrad, rays, chip)

GROUND = 0.69
TOP_SAFE = 0.24          # the caption pill sits at y 0.14 to 0.20: nothing from the plan is drawn above this line
LABEL_Y, CARD_Y, BIG_Y = 545, 730, 920   # clear of the caption pill even at the full push-in (1.07, 60 px)
CX = W / 2               # centre of the design space: 540 in a Short, 1706 in a 16:9 episode
XS = W / 1080            # how many Short-widths the stage is (1.0, or 3.16 in a 16:9 episode)


def hexcol(s, default=(120, 120, 120)):
    try:
        s = s.lstrip("#")
        return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return default


# ----------------------------------------------------------------- sets (flat, soft, slow drift)
def _hills(d, y, col, amp, n, drift, seed):
    rnd = random.Random(seed)
    pts = [(-200, H + 40)]
    for i in range(n + 1):
        x = -200 + i * (W + 400) / n
        pts.append((x + drift, y - amp * (0.5 + 0.5 * math.sin(i * 1.7 + rnd.random()))))
    pts.append((W + 200, H + 40))
    poly(d, pts, col)


def tiles():
    """x offsets that repeat a Short-wide (1080) set piece across the stage, centred: [0] in a Short."""
    n = max(1, math.ceil(W / 1080 - 0.15))
    return [(W - n * 1080) / 2 + j * 1080 for j in range(n)]


def set_studio(img, d, t):
    vgrad(img, (250, 236, 210), (246, 214, 170))
    rays(d, W / 2, 1000, (252, 228, 190), spin=t * 0.03)
    rrect(d, -50, GROUND * H + 40, W + 50, H + 50, 0, (232, 196, 150))


def set_jungle(img, d, t):
    vgrad(img, (170, 226, 200), (120, 196, 160))
    _hills(d, 1000, (96, 172, 130), 160, 5, math.sin(t * 0.2) * 10, 1)
    for i, x in enumerate(o + v for o in tiles() for v in (90, 330, 760, 1000)):
        rrect(d, x - 22, 760 + i % 2 * 60, x + 22, GROUND * H + 60, 18, (120, 86, 60))
        for a in range(5):
            ang = -2.6 + a * 0.55 + math.sin(t * 1.3 + i) * 0.04
            ellipse(d, x + math.cos(ang) * 120, 760 + i % 2 * 60 + math.sin(ang) * 70, 130, 42, GRN_D if a % 2 else GRN,
                    rot=ang)
    rrect(d, -50, GROUND * H + 30, W + 50, H + 50, 0, (86, 150, 96))


def set_ocean(img, d, t):
    vgrad(img, (110, 200, 236), (20, 70, 130))
    n = 5 if XS < 1.2 else 7                  # wide frames: fewer, more spread shafts (a dense row read as a barcode)
    for i in range(n):
        x = (80 + i * 240 if n == 5 else W * (i + 0.2) / n) + math.sin(t * 0.4 + i) * 25
        if (F.PLAN or {}).get("direction")=="field":
            for j in range(19):
                y=j*80
                def edge(a):return x+a*.088
                tint=mix((110,200,236),(20,70,130),y/H)
                poly(d,[(edge(y),y),(edge(y)+113,y),(edge(y+81)+113,y+81),(edge(y+81),y+81)],
                     mix(tint,(176,239,241),.2*(1-j/20)))
        else:
            poly(d, [(x, 0), (x + 80, 0), (x + 220, 1500), (x + 110, 1500)], (130, 210, 240))
    for i in range(int(14 * XS)):
        rnd = random.Random(i)
        y = (rnd.uniform(400, 1800) - t * 60 * (0.5 + rnd.random())) % 1500 + 400
        circle(d, rnd.uniform(40, W - 40), y, rnd.uniform(5, 12), (170, 225, 245))
    poly(d, [(-50, H + 40), (-50, 1650), (300 * XS, 1610), (700 * XS, 1660), (W + 50, 1620), (W + 50, H + 40)], (210, 186, 130))


def set_beach(img, d, t):
    vgrad(img, (150, 214, 245), (196, 232, 250), 0, 760)
    circle(d, W - 220, 260, 110, (255, 226, 120))
    rrect(d, -50, 760, W + 50, 1060, 0, (60, 170, 220))
    for i in range(int(7 * XS)):
        x = (i * 190 + t * 30) % (W + 200) - 100
        line(d, [(x, 820 + i % 3 * 60), (x + 40, 805 + i % 3 * 60), (x + 80, 820 + i % 3 * 60)], (150, 215, 240), 6)
    rrect(d, -50, 1040, W + 50, H + 50, 0, (240, 212, 150))
    rnd = random.Random(3)
    for _ in range(int(26 * XS)):
        circle(d, rnd.uniform(0, W), rnd.uniform(1100, H), 4, (222, 192, 130))


def set_home(img, d, t):
    vgrad(img, (250, 240, 224), (240, 226, 204))
    for o in tiles():
        rrect(d, o + 120, 380, o + 520, 760, 18, (190, 226, 246))
        line(d, [(o + 320, 380), (o + 320, 760)], WHITE, 14)
        line(d, [(o + 120, 570), (o + 520, 570)], WHITE, 14)
        rrect(d, o + 700, 430, o + 960, 1000, 12, (200, 150, 110))
        circle(d, o + 740, 720, 12, (240, 200, 90))
    rrect(d, -50, GROUND * H + 40, W + 50, H + 50, 0, (196, 150, 112))


def set_desert(img, d, t):
    vgrad(img, (255, 214, 150), (250, 180, 110))
    circle(d, CX, 640, 200, (255, 236, 170))
    _hills(d, 1150, (236, 176, 108), 120, 4, 0, 4)
    _hills(d, 1320, (222, 156, 92), 90, 3, math.sin(t * 0.3) * 8, 5)
    for x in (o + v for o in tiles() for v in (180, 900)):
        rrect(d, x - 26, 980, x + 26, 1300, 26, (86, 150, 96))
        rrect(d, x - 90, 1060, x - 40, 1160, 22, (86, 150, 96))
        rrect(d, x + 40, 1020, x + 90, 1120, 22, (86, 150, 96))


def set_night(img, d, t):
    vgrad(img, (24, 30, 60), (52, 50, 96))
    rnd = random.Random(9)
    for i in range(int(40 * XS)):
        tw = 0.6 + 0.4 * math.sin(t * 2 + i)
        circle(d, rnd.uniform(0, W), rnd.uniform(0, 1100), rnd.uniform(2, 5) * tw, (240, 236, 200))
    circle(d, W - 260, 300, 90, (250, 240, 200))
    circle(d, W - 290, 280, 90, (40, 44, 80))
    _hills(d, 1250, (34, 44, 70), 150, 4, 0, 6)
    rrect(d, -50, GROUND * H + 40, W + 50, H + 50, 0, (30, 40, 62))


def set_cave(img, d, t):
    vgrad(img, (70, 60, 70), (40, 34, 44))
    for i in range(int(7 * XS + 0.5)):
        x = i * 170 + 40
        poly(d, [(x - 60, -10), (x + 60, -10), (x + 5, 220 + (i * 53) % 160)], (56, 48, 58))
    ellipse(d, CX, 1000, 520 * XS, 420, (90, 78, 86))
    rrect(d, -50, GROUND * H + 30, W + 50, H + 50, 0, (64, 54, 62))


def set_swamp(img, d, t):
    vgrad(img, (180, 200, 150), (130, 160, 110))
    _hills(d, 1000, (104, 136, 90), 120, 5, 0, 7)
    rrect(d, -50, 1150, W + 50, H + 50, 0, (90, 116, 80))
    for i in range(int(6 * XS + 0.5)):
        x = (i * 210 + 60)
        ellipse(d, x, 1250 + (i % 2) * 120, 90, 26, (110, 160, 90))
        line(d, [(x + 40, 1240), (x + 50, 1080 + math.sin(t + i) * 6)], (96, 120, 70), 8)
        ellipse(d, x + 50, 1070 + math.sin(t + i) * 6, 12, 34, (130, 90, 60))


def set_sky(img, d, t):
    vgrad(img, (120, 196, 245), (200, 232, 252))
    for i in range(int(5 * XS + 0.5)):
        x = (i * 300 + t * 40) % (W + 400) - 200
        y = 300 + (i * 260) % 1200
        for dx, r in ((0, 70), (60, 90), (130, 64)):
            circle(d, x + dx, y, r, WHITE)


def set_city(img, d, t):
    vgrad(img, (190, 220, 245), (226, 238, 250))
    for i, (x, h) in enumerate((o + x, h) for o in tiles() for x, h in ((60, 620), (230, 820), (420, 540), (600, 900),
                                                                      (800, 700), (980, 560))):
        rrect(d, x - 90, GROUND * H - h, x + 90, GROUND * H + 40, 10, (150, 166, 196) if i % 2 else (126, 144, 178))
        for r in range(int(h / 110)):
            for c in (-1, 1):
                rrect(d, x + c * 40 - 18, GROUND * H - h + 50 + r * 110, x + c * 40 + 18, GROUND * H - h + 100 + r * 110,
                      5, (230, 240, 250))
    rrect(d, -50, GROUND * H + 40, W + 50, H + 50, 0, (120, 124, 134))


def set_body(img, d, t):
    vgrad(img, (250, 214, 210), (236, 160, 160))
    for i in range(int(9 * XS + 0.5)):
        rnd = random.Random(i)
        x = (rnd.uniform(0, W) + t * 50 * (0.4 + rnd.random())) % (W + 200) - 100
        y = rnd.uniform(300, 1800)
        ellipse(d, x, y, 46, 30, (214, 70, 70))
        ellipse(d, x, y, 22, 12, (236, 110, 110))


def set_skin(img, d, t):
    vgrad(img, (200, 230, 250), (230, 244, 252), 0, 900)
    rrect(d, -50, 900, W + 50, 1060, 0, SKIN)
    rrect(d, -50, 1040, W + 50, 1400, 0, (236, 170, 150))
    rrect(d, -50, 1380, W + 50, H + 50, 0, (250, 220, 170))
    for x in range(60, W, 160):
        line(d, [(x, 900), (x + 10, 840)], BROWN, 5)


SETS = {"studio": set_studio, "jungle": set_jungle, "ocean": set_ocean, "beach": set_beach, "home": set_home,
        "desert": set_desert, "night": set_night, "cave": set_cave, "swamp": set_swamp, "sky": set_sky,
        "city": set_city, "skin": set_skin, "body": set_body}


# ----------------------------------------------------------------- creatures f(d, x, y, k, t, c1, c2, flip), flat
def _eye(d, x, y, r=11, look=0.0):
    circle(d, x, y, r, WHITE)
    circle(d, x + look * r * 0.3, y, r * 0.55, DARK)


def cr_insect(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    for i in (-1, 0, 1):
        ph = math.sin(t * 14 + i) * 8 * k
        line(d, [(x + i * 34 * k, y + 10 * k), (x + i * 44 * k + ph, y + 46 * k)], c2, 6 * k)
    ellipse(d, x - s * 40 * k, y, 54 * k, 36 * k, c1)
    ellipse(d, x + s * 20 * k, y - 4 * k, 34 * k, 28 * k, shade(c1, 0.85))
    circle(d, x + s * 58 * k, y - 8 * k, 22 * k, c2)
    _eye(d, x + s * 66 * k, y - 14 * k, 7 * k, s)
    for a in (-1, 1):
        line(d, [(x + s * 70 * k, y - 26 * k), (x + s * (92 + a * 6) * k, y - 58 * k)], c2, 4 * k)


def cr_fly(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    for a in (-1, 1):
        ellipse(d, x - s * 6 * k, y - 34 * k, 34 * k, 16 * k, (220, 236, 246), rot=a * 0.6 + math.sin(t * 40) * 0.3)
    ellipse(d, x, y, 44 * k, 28 * k, c1)
    circle(d, x + s * 40 * k, y - 4 * k, 22 * k, c2)
    circle(d, x + s * 48 * k, y - 10 * k, 12 * k, (200, 50, 50))


def cr_mosquito(d, x, y, k, t, c1, c2, flip):
    F.mosquito(d, x, y, k * 0.9, t, flip=flip)


def cr_larva(d, x, y, k, t, c1, c2, flip):
    for i in range(6):
        circle(d, x + (i - 2.5) * 24 * k, y + math.sin(t * 6 + i) * 6 * k, (26 - abs(i - 2.5) * 2) * k,
               c1 if i % 2 else shade(c1, 0.88))
    circle(d, x + (3.2 if not flip else -3.2) * 24 * k, y - 4 * k, 6 * k, DARK)


def cr_worm(d, x, y, k, t, c1, c2, flip):
    pts = [(x + (i - 5) * 22 * k, y + math.sin(t * 5 + i * 0.8) * 16 * k) for i in range(11)]
    line(d, pts, c1, 30 * k)
    hx, hy = pts[0] if flip else pts[-1]
    _eye(d, hx, hy - 6 * k, 7 * k)


def cr_spider(d, x, y, k, t, c1, c2, flip):
    for side in (-1, 1):
        for i in range(4):
            a = side * (0.5 + i * 0.32)
            ph = math.sin(t * 10 + i) * 0.08
            kx, ky = x + side * (60 + i * 6) * k, y - (20 - i * 14) * k
            line(d, [(x, y), (kx, ky - 30 * k), (kx + side * 40 * k, y + 50 * k + ph * 100)], c2, 7 * k)
    ellipse(d, x, y + 10 * k, 56 * k, 46 * k, c1)
    circle(d, x, y - 40 * k, 34 * k, shade(c1, 0.85))
    for dx in (-12, 12):
        _eye(d, x + dx * k, y - 46 * k, 8 * k)


def cr_snake(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    pts = [(x - s * (i - 6) * 26 * k, y + math.sin(t * 4 + i * 0.7) * 22 * k) for i in range(13)]
    line(d, pts, c1, 36 * k)
    for i in range(1, 12, 2):
        circle(d, pts[i][0], pts[i][1], 9 * k, c2)
    hx, hy = pts[0]
    ellipse(d, hx + s * 14 * k, hy, 34 * k, 24 * k, c1)
    _eye(d, hx + s * 20 * k, hy - 10 * k, 7 * k, s)


def cr_eel(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    pts = [(x - s * (i - 6) * 28 * k, y + math.sin(t * 3 + i * 0.6) * 18 * k) for i in range(13)]
    line(d, pts, c1, 46 * k)
    line(d, [(p[0], p[1] - 22 * k) for p in pts[2:]], shade(c1, 0.8), 10 * k)   # long back fin, no forked tongue
    hx, hy = pts[0]
    ellipse(d, hx + s * 12 * k, hy, 40 * k, 28 * k, c1)
    _eye(d, hx + s * 22 * k, hy - 10 * k, 8 * k, s)
    line(d, [(hx + s * 30 * k, hy + 10 * k), (hx + s * 48 * k, hy + 8 * k)], shade(c1, 0.6), 5 * k)


def cr_fish(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    w = math.sin(t * 8) * 10 * k
    poly(d, [(x - s * 60 * k, y), (x - s * 110 * k, y - 40 * k + w), (x - s * 110 * k, y + 40 * k + w)], c2)
    ellipse(d, x, y, 76 * k, 46 * k, c1)
    poly(d, [(x - s * 10 * k, y - 40 * k), (x + s * 20 * k, y - 70 * k), (x + s * 30 * k, y - 36 * k)], c2)
    _eye(d, x + s * 40 * k, y - 10 * k, 10 * k, s)


def cr_shark(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    w = math.sin(t * 5) * 14 * k
    poly(d, [(x - s * 130 * k, y), (x - s * 200 * k, y - 70 * k + w), (x - s * 180 * k, y + w), (x - s * 200 * k, y + 60 * k + w)], c1)
    ellipse(d, x, y, 160 * k, 56 * k, c1)
    ellipse(d, x + s * 10 * k, y + 20 * k, 130 * k, 28 * k, (236, 240, 244))
    poly(d, [(x - s * 30 * k, y - 50 * k), (x + s * 10 * k, y - 130 * k), (x + s * 50 * k, y - 50 * k)], shade(c1, 0.85))
    _eye(d, x + s * 100 * k, y - 12 * k, 9 * k, s)
    for i in range(3):
        line(d, [(x + s * (50 - i * 14) * k, y - 10 * k), (x + s * (46 - i * 14) * k, y + 12 * k)], shade(c1, 0.7), 4 * k)


def cr_jelly(d, x, y, k, t, c1, c2, flip):
    for i in range(6):
        tx = x + (i - 2.5) * 22 * k
        line(d, [(tx, y + 20 * k), (tx + math.sin(t * 3 + i) * 14 * k, y + 110 * k),
                 (tx + math.sin(t * 3 + i + 1) * 18 * k, y + 190 * k)], c2, 6 * k)
    dome = [(x + math.cos(math.radians(a)) * 80 * k, y + 20 * k + math.sin(math.radians(a)) * 76 * k * (1 + 0.05 * math.sin(t * 4)))
            for a in range(180, 361, 10)]
    poly(d, dome, c1)
    ellipse(d, x, y + 22 * k, 82 * k, 16 * k, shade(c1, 0.85))
    if (F.PLAN or {}).get("direction")=="field":
        line(d,dome[12:26],mix(c1,WHITE,.7),4*k)
        for j in range(5):
            ellipse(d,x+(j-2)*29*k,y+18*k,15*k,10*k,mix(c1,WHITE,.28))
    for dx in (-24, 24):
        _eye(d, x + dx * k, y - 12 * k, 9 * k)


def cr_crab(d, x, y, k, t, c1, c2, flip):
    for side in (-1, 1):
        for i in range(3):
            line(d, [(x + side * 40 * k, y + i * 10 * k), (x + side * 86 * k, y + 30 * k + i * 12 * k)], shade(c1, 0.8), 7 * k)
        cx = x + side * 100 * k
        cy = y - 50 * k + math.sin(t * 6 + side) * 8 * k
        line(d, [(x + side * 50 * k, y - 10 * k), (cx, cy + 20 * k)], c1, 12 * k)
        ellipse(d, cx, cy, 30 * k, 22 * k, c1)
        poly(d, [(cx, cy), (cx + side * 36 * k, cy - 26 * k), (cx + side * 40 * k, cy - 4 * k)], shade(c1, 0.75))
    ellipse(d, x, y, 70 * k, 44 * k, c1)
    for dx in (-18, 18):
        line(d, [(x + dx * k, y - 36 * k), (x + dx * k, y - 60 * k)], shade(c1, 0.7), 5 * k)
        _eye(d, x + dx * k, y - 64 * k, 9 * k)


def cr_frog(d, x, y, k, t, c1, c2, flip):
    hop = abs(math.sin(t * 3)) * 18 * k
    y -= hop
    for side in (-1, 1):
        ellipse(d, x + side * 54 * k, y + 30 * k, 34 * k, 20 * k, shade(c1, 0.85))
    ellipse(d, x, y, 72 * k, 52 * k, c1)
    ellipse(d, x, y + 16 * k, 46 * k, 26 * k, mix(c1, WHITE, 0.45))
    for dx in (-34, 34):
        circle(d, x + dx * k, y - 44 * k, 20 * k, c1)
        _eye(d, x + dx * k, y - 46 * k, 11 * k)
    line(d, [(x - 22 * k, y - 6 * k), (x + 22 * k, y - 6 * k)], shade(c1, 0.55), 5 * k)


def cr_bird(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    flap = math.sin(t * 9) * 0.7
    ellipse(d, x - s * 10 * k, y - 20 * k, 60 * k, 20 * k, shade(c1, 0.8), rot=-s * flap)
    ellipse(d, x, y, 58 * k, 40 * k, c1)
    circle(d, x + s * 46 * k, y - 26 * k, 28 * k, c1)
    poly(d, [(x + s * 68 * k, y - 30 * k), (x + s * 96 * k, y - 22 * k), (x + s * 68 * k, y - 16 * k)], c2)
    _eye(d, x + s * 52 * k, y - 32 * k, 8 * k, s)
    poly(d, [(x - s * 50 * k, y - 6 * k), (x - s * 96 * k, y - 20 * k), (x - s * 90 * k, y + 14 * k)], shade(c1, 0.75))


def cr_beast(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    step = math.sin(t * 6) * 10 * k
    for i, lx in enumerate((-60, -30, 40, 70)):
        rrect(d, x + s * lx * k - 12 * k, y, x + s * lx * k + 12 * k, y + 70 * k + (step if i % 2 else -step) * 0.3, 10 * k,
              shade(c1, 0.8))
    ellipse(d, x, y - 10 * k, 100 * k, 56 * k, c1)
    circle(d, x + s * 96 * k, y - 46 * k, 42 * k, c1)
    for e in (-1, 1):
        circle(d, x + s * (80 + e * 22) * k, y - 84 * k, 14 * k, shade(c1, 0.8))
    _eye(d, x + s * 108 * k, y - 54 * k, 9 * k, s)
    circle(d, x + s * 134 * k, y - 40 * k, 9 * k, c2)
    line(d, [(x - s * 96 * k, y - 20 * k), (x - s * 140 * k, y - 50 * k + step)], c1, 10 * k)


def cr_croc(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    jaw = max(0.0, math.sin(t * 2.5)) * 24 * k
    poly(d, [(x - s * 120 * k, y), (x - s * 230 * k, y + 10 * k), (x - s * 120 * k, y + 30 * k)], shade(c1, 0.85))
    ellipse(d, x - s * 30 * k, y, 120 * k, 40 * k, c1)
    for i in range(5):
        circle(d, x - s * (90 - i * 40) * k, y - 34 * k, 12 * k, shade(c1, 0.8))
    poly(d, [(x + s * 70 * k, y - 20 * k), (x + s * 200 * k, y - 10 * k - jaw), (x + s * 200 * k, y), (x + s * 70 * k, y)], c1)
    poly(d, [(x + s * 70 * k, y), (x + s * 196 * k, y + 4 * k), (x + s * 190 * k, y + 22 * k), (x + s * 70 * k, y + 24 * k)],
         shade(c1, 0.85))
    for i in range(5):
        tx = x + s * (90 + i * 22) * k
        poly(d, [(tx, y - 2 * k - jaw * (i / 5)), (tx + s * 8 * k, y + 10 * k), (tx + s * 16 * k, y - 2 * k - jaw * (i / 5))], WHITE)
    _eye(d, x + s * 86 * k, y - 34 * k, 10 * k, s)


def cr_octopus(d, x, y, k, t, c1, c2, flip):
    for i in range(8):
        a = math.pi * (0.1 + i * 0.8 / 7)
        pts = [(x + math.cos(a) * j * 22 * k + math.sin(t * 3 + i + j * 0.5) * 8 * k * j / 6,
                y + 40 * k + math.sin(a) * j * 20 * k) for j in range(7)]
        line(d, pts, shade(c1, 0.88), 16 * k * 0.8)
    ellipse(d, x, y - 20 * k, 70 * k, 80 * k, c1)
    for dx in (-24, 24):
        _eye(d, x + dx * k, y + 4 * k, 11 * k)


def cr_blob(d, x, y, k, t, c1, c2, flip):
    pts = [(x + math.cos(a / 10) * (60 + 8 * math.sin(t * 4 + a)) * k, y + math.sin(a / 10) * (52 + 8 * math.cos(t * 3 + a)) * k)
           for a in range(0, 63, 3)]
    poly(d, pts, c1)
    circle(d, x + 10 * k, y - 6 * k, 20 * k, c2)


def cr_person(d, x, y, k, t, c1, c2, flip):
    if (F.PLAN or {}).get("direction")=="field":
        field.companion(F,d,x,y,k,t,flip,c1)
        return
    F.person(d, x, y + 40 * k, min(0.6, 0.4 * k), face="calm", look=-0.5 if flip else 0.5, hat=False, shirt=c1 if c1 != (119, 119, 119) else GRN,
             hair=BROWN, bob=math.sin(t * 3) * 3)


CREATURES = {"insect": cr_insect, "fly": cr_fly, "mosquito": cr_mosquito, "larva": cr_larva, "worm": cr_worm,
             "spider": cr_spider, "snake": cr_snake, "fish": cr_fish, "shark": cr_shark, "jelly": cr_jelly,
             "crab": cr_crab, "eel": cr_eel, "frog": cr_frog, "bird": cr_bird, "beast": cr_beast, "croc": cr_croc,
             "octopus": cr_octopus, "blob": cr_blob, "person": cr_person}

# Doug's poses (the plan names; the full-body rig in doug_body.py draws each one). (face, how he moves)
POSES = {"stand": ("calm", "still"), "smile": ("smile", "still"), "worry": ("worry", "tremble"),
         "shock": ("shock", "jolt"), "point": ("calm", "still"), "scratch": ("worry", "itch"),
         "hide": ("worry", "duck"), "sleep": ("calm", "sleep"), "walk": ("smile", "walk"),
         "run": ("shock", "run"), "swim": ("worry", "swim")}


# ----------------------------------------------------------------- actors, Doug, cards
def _path(a, u, motion, t, rnd):
    fx, fy = a["from"]
    tx, ty = a.get("to") or a["from"]
    if motion == "still":
        return fx, fy + math.sin(t * 2 + rnd) * 0.004
    if motion == "fly":
        e = ease(u)
        return fx + (tx - fx) * e + math.sin(t * 3 + rnd) * 0.02, fy + (ty - fy) * e + math.sin(t * 5 + rnd) * 0.015
    if motion in ("crawl", "swim"):
        return fx + (tx - fx) * u, fy + (ty - fy) * u + (math.sin(t * 4 + rnd) * 0.01 if motion == "swim" else 0)
    if motion == "drop":
        return fx + (tx - fx) * u * u, fy + (ty - fy) * u * u
    if motion == "orbit":
        a_ = t * 2.2 + rnd
        return fx + math.cos(a_) * 0.2, fy + math.sin(a_ * 1.4) * 0.07
    if motion == "pounce":
        e = ease((u - 0.45) / 0.25)
        return fx + (tx - fx) * e, fy + (ty - fy) * e - math.sin(min(1, max(0, e)) * math.pi) * 0.06
    return fx, fy


def draw_actor(d, a, lt, D, idx, t_in, floor=TOP_SAFE + 0.03):
    k_in = pop(lt, t_in)
    if k_in <= 0:
        return
    kind = CREATURES[a["kind"]]
    u = max(0.0, min(1.0, (lt - t_in) / max(0.1, D - t_in)))
    c1, c2 = hexcol(a.get("color", "#777777")), hexcol(a.get("color2", "#333333"), (40, 40, 40))
    n = a.get("count", 1)
    for j in range(n):
        rnd = idx * 1.7 + j * 2.3
        x, y = _path(a, u, a.get("motion", "still"), lt, rnd)
        if n > 1:
            x += ((j * 37) % 11 - 5) * 0.025
            y += ((j * 53) % 9 - 4) * 0.02
        y = max(floor, y)
        k = a.get("size", 1.0) * k_in
        if a.get("motion") == "grow":
            k *= 0.3 + 0.7 * ease(u * 1.4)
        if a.get("motion") == "wiggle":
            x += math.sin(lt * 25 + j) * 0.006
        flip = (a.get("to") or a["from"])[0] < a["from"][0]
        if a.get("motion") == "orbit":
            flip = math.sin(lt * 2.2 + rnd) > 0
        kind(d, x * W, y * H, k, lt + j * 0.37, c1, c2, flip)
        if a.get("label") and j == 0:
            chip(d, x * W, max(floor * H + 60, LABEL_Y + 100, y * H - 150 * k), a["label"].upper(), 38, fg=DARK, bg=YEL, k=k_in)


def draw_doug(d, dg, lt, D, hit_lt, set_name=None, stage=None):
    """Scene Doug, full body (Bryce, 2026-12-28: "Yes, wire it in"; rig in doug_body.py). He stands in the
    foreground: feet 0.13 of the height below his plan y, so his head stays under the label, card and shout chips.
    Walk and run travel at the stride speed (no skating) toward to_x, then he stands. The bust stays for the
    corner reaction shots in wf.py."""
    pose = dg.get("pose", "stand")
    if pose not in POSES:
        pose = "stand"
    k = max(0.62, min(0.9, 0.75 * dg.get("scale", 1.1) / 1.1))   # a 0.5-scale Doug read as a speck in 16:9
    x0 = dg.get("x", 0.5) * W
    feet = dg.get("y", GROUND) * H + 0.13 * H
    feet = min(feet, (H - 80) if F.OW <= F.OH else 1585.0)   # 16:9: the 1.3x camera at its full push-in shows to y 1610
    facing = 1 if x0 < CX else -1
    x = x0
    if pose in ("walk", "run"):
        to = dg.get("to_x")
        tx = to * W if to is not None and abs(to * W - x0) > 20 else x0 + facing * (0.18 * 1080 if XS < 1.2 else 0.12 * W)
        dist = tx - x0
        facing = 1 if dist >= 0 else -1
        went = DB.stride_speed(pose, k) * lt
        if went >= abs(dist):
            x, pose = tx, "stand"
        else:
            x = x0 + facing * went
    face = None
    if set_name in WATER_SETS:
        # Underwater he swims; a standing pose there floated in mid-water above the sand (a2-0023, Bryce 2026-12-29:
        # "Yes, fix both"). He keeps the planned pose's face; hide and sleep lie on the sand instead.
        if pose in ("hide", "sleep"):
            feet = min(_sand_y(x) + 25, (H - 80) if F.OW <= F.OH else 1585.0)
        else:
            if pose != "swim":
                face = {"smile": "smile", "shock": "shock", "run": "shock", "walk": "smile"}.get(pose)
            pose = "swim"
            feet = min(feet, _sand_y(x) - 120 * k)   # never paddling with his feet in the sand
    if hit_lt is not None and 0 <= lt - hit_lt < 0.8:
        face = "shock"
    if stage and pose=="point":
        # Keep the arm on the planted side even if an animal crosses him.
        facing=1 if stage[2]>=x else -1
    if stage and os.environ.get("WF_TIDEFRAME"):
        import tideframe
        if tideframe.draw(F, d, x, feet, k, pose, lt, facing, stage):
            return
    DB.doug(d, x, feet, k, pose, lt, facing=facing, face=face, stage=stage)


WATER_SETS = ("ocean",)


def _sand_y(x):
    """Top of the ocean set's sand at design x (the polygon drawn in set_ocean)."""
    pts = [(-50, 1650), (300 * XS, 1610), (700 * XS, 1660), (W + 50, 1620)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * max(0.0, min(1.0, (x - x0) / (x1 - x0)))
    return pts[-1][1]


# Action poses Doug can take from what the line says (first cloud Shorts, 2026-12-29: the stagers picked stand, worry
# and shock almost every time, so Doug watched instead of acting). Checked in order; the first match wins.
ACTION_WORDS = (
    ("run", ("run", "runs", "running", "ran", "flee", "flees", "fled", "fleeing", "chase", "chases", "chased",
             "chasing", "escape", "escapes", "escaped", "sprint", "sprints", "race", "races", "racing", "bolt", "bolts")),
    ("hide", ("hide", "hides", "hiding", "hid", "sneak", "sneaks", "sneaky", "duck", "ducks", "cower", "cowers")),
    ("swim", ("swim", "swims", "swimming", "swam", "dive", "dives", "diving", "dove", "underwater")),
    ("scratch", ("itch", "itches", "itchy", "scratch", "scratches", "scratching", "bite", "bites", "bitten", "sting",
                 "stings", "stung", "nibble", "nibbles")),
    ("sleep", ("sleep", "sleeps", "sleeping", "asleep", "nap", "naps", "bed", "bedtime", "snore", "snores")),
    ("walk", ("walk", "walks", "walking", "walked", "wander", "wanders", "explore", "explores", "exploring", "step",
              "steps", "stroll", "strolls", "march", "marches", "travel", "travels", "hike", "hikes", "climb", "climbs")),
    ("point", ("look", "looks", "see", "spot", "spots", "there", "meet", "watch", "watches", "check", "behold")),
)
ACTIONS = ("walk", "run", "hide", "point", "swim", "scratch", "sleep")
CALM = ("stand", "smile", "worry")


def direct_poses(lines):
    """Doug's pose per line (None where the line has no scene Doug). A calm pose (stand, smile, worry) becomes an
    action when the line's words name one; then, while fewer than a third of Doug's scenes act, a calm Doug beside an
    animal points at it and a worried one hides from it. Shock stays: it is the reaction the hit words time."""
    poses = []
    for ln in lines:
        dg = ln["scene"].get("doug")
        if not dg:
            poses.append(None)
            continue
        p = dg.get("pose", "stand")
        p = p if p in POSES else "stand"
        if p in CALM:
            words = {w.strip(".,!?;:'\"()").lower() for w in ln["text"].split()}
            for act, keys in ACTION_WORDS:
                if words & set(keys):
                    p = act
                    break
        poses.append(p)
    have = [i for i, p in enumerate(poses) if p]
    need = -(-len(have) // 3)
    acting = sum(1 for p in poses if p in ACTIONS)
    for calm, act in (("stand", "point"), ("smile", "point"), ("worry", "hide")):
        for i in have[1::2] + have[0::2]:
            if acting >= need:
                return poses
            if poses[i] == calm and lines[i]["scene"].get("actors"):
                poses[i] = act
                acting += 1
    return poses


def card(d, c, lt, D, t_in):
    k = pop(lt, t_in)
    if k <= 0:
        return
    typ, val = c["type"], str(c.get("value", ""))
    y = CARD_Y
    if typ == "calendar":
        rrect(d, CX - 190 * k, y - 100 * k + 10, CX + 190 * k, y + 100 * k + 10, 26 * k, shade(CREAM, 0.8))
        rrect(d, CX - 190 * k, y - 100 * k, CX + 190 * k, y + 100 * k, 26 * k, WHITE)
        rrect(d, CX - 190 * k, y - 100 * k, CX + 190 * k, y - 40 * k, 26 * k, RED)
        if val:
            chip(d, CX, y + 25, val, 60, fg=DARK, bg=WHITE, k=k)
    elif typ == "counter":   # reaches the spoken number in 0.35 s, never a long wrong count (trust rule 2026-12-24)
        num = "".join(ch for ch in val if ch.isdigit() or ch == ".")
        try:
            target = float(num)
            cur = target * ease(min(1.0, (lt - t_in) / 0.35))
            shown = val.replace(num, f"{cur:,.0f}" if target >= 10 else f"{cur:.1f}", 1)
        except ValueError:
            shown = val
        chip(d, CX, y, shown, 96, fg=DARK, bg=YEL, k=k)
    elif typ == "meter":
        try:
            frac = max(0.0, min(1.0, float(val.rstrip("%")) / 100))
        except ValueError:
            frac = 0.5
        rrect(d, CX - 350, y - 40, CX + 350, y + 40, 40, (230, 230, 236))
        f = frac * ease((lt - t_in) / max(0.4, D * 0.6))
        if f > 0.03:
            rrect(d, CX - 344, y - 34, CX - 344 + 688 * f, y + 34, 34, RED)
        chip(d, CX, y + 100, val, 48, fg=WHITE, bg=DARK, k=k)
    elif typ in ("check", "cross"):
        col = GRN if typ == "check" else RED
        circle(d, CX, y + 8, 100 * k, shade(col, 0.75))
        circle(d, CX, y, 100 * k, col)
        if typ == "check":
            line(d, [(CX - 50 * k, y + 5 * k), (CX - 10 * k, y + 45 * k), (CX + 60 * k, y - 45 * k)], WHITE, 22 * k)
        else:
            line(d, [(CX - 45 * k, y - 45 * k), (CX + 45 * k, y + 45 * k)], WHITE, 22 * k)
            line(d, [(CX + 45 * k, y - 45 * k), (CX - 45 * k, y + 45 * k)], WHITE, 22 * k)
        if val:
            chip(d, CX, y + 160, val, 46, fg=WHITE, bg=col, k=k)


# ----------------------------------------------------------------- one scene per line
def _word_index(words, text):
    """Index of the first spoken word that contains the shout's letters, else the middle word."""
    key = "".join(ch for ch in (text or "").lower() if ch.isalpha())
    for i, w in enumerate(words):
        if key and key[:4] in "".join(ch for ch in w.lower() if ch.isalpha()):
            return i
    return max(0, len(words) // 2)


def wf_fields(plan: dict, max_hits: int = 3, *, cinema=False) -> dict:
    """WF plan from a cloud plan: per line the scene name, pop words, hit words and corner-Doug reaction.
    A long-form episode passes a higher max_hits and its lines keep their "chapter" (the music makes one arc each)."""
    lines = []
    for i, ln in enumerate(plan["lines"]):
        sc = ln["scene"]
        words = ln["text"].split()
        n = len(words)
        pops = [0] if sc.get("actors") else []
        if sc.get("label"):
            pops.append(min(n - 1, max(1, n // 3)))
        if sc.get("card"):
            pops.append(min(n - 1, max(0, n // 4)))
        hits = []
        if sc.get("shake") or sc.get("big"):
            hits = [_word_index(words, sc.get("big", ""))]
        # "aid": [] says the line gives no first aid (advice is refused upstream by shorts_a2/plan.py)
        lines.append({"id": ln["id"], "text": ln["text"], "scene": f"auto_{i}", "pops": sorted(set(pops)),
                      "hits": hits[:1], "react": "shock" if hits else "worry", "aid": [],
                      **({"chapter": ln["chapter"]} if "chapter" in ln else {})})
    if not any(ln["hits"] for ln in lines):   # every Short needs one peak (WF check; emotion 60 without one)
        shocked = [i for i, ln in enumerate(plan["lines"]) if (ln["scene"].get("doug") or {}).get("pose") == "shock"]
        i = shocked[0] if shocked else min(len(lines)-1, max(1, len(lines) * 2 // 5))
        lines[i]["hits"] = [max(0, len(lines[i]["text"].split()) // 2)]
        lines[i]["react"] = "shock"
    # the WF check wants one peak: keep at most 3 hits in the whole Short (two science peaks and the punchline)
    seen = 0
    for ln in lines:
        if ln["hits"]:
            seen += 1
            if seen > max_hits:
                ln["hits"] = []
    spec = {"id": plan["id"], "title": plan["title"], "keywords": plan.get("keywords", []), "lines": lines,
            "doug_always": True, "direction": "classic" if os.environ.get("WF_CLASSIC")=="1" else "field", "scenes_module": "wfkit", "source": plan}
    if cinema and spec["direction"] == "field":
        import tracking
        spec["cinema"] = cinema if cinema in (8, 9) else 7
        spec["board"] = tracking.design(spec)
        spec["blocking"] = direct_poses(plan["lines"])
    return spec


_SHARED = ("poly", "circle", "ellipse", "rrect", "line", "shade", "mix", "ease", "pop", "vgrad", "rays", "chip")


def register(M, plan: dict | None = None):
    """Add one WF scene per cloud-plan line to wf.SCENES (M is the wf module; the cloud plan rides in PLAN["source"]).

    wf.py runs as a script, so M is __main__ (or __mp_main__ in a worker), a different module object from the `wf`
    imported above. Rebind every shared helper to M, so Doug's on-screen flag, the camera push-in and the caption
    collision list are the renderer's own (the first test drew two Dougs, 2026-12-26)."""
    global F
    F = M
    g = globals()
    for name in _SHARED:
        g[name] = getattr(M, name)
    DB.F = M   # the rig draws with the renderer's own helpers, camera and Doug flag too
    plan = plan or M.PLAN["source"]
    hits = {ln["scene"]: ln["hits"] for ln in M.PLAN["lines"]}
    poses = direct_poses(plan["lines"])
    if M.PLAN.get("cinema") in (7, 8, 9):
        import tracking
        M.PLAN["board"] = tracking.design(M.PLAN)
        M.PLAN["blocking"] = poses
    for i, ln in enumerate(plan["lines"]):
        if poses[i]:
            ln = {**ln, "scene": {**ln["scene"], "doug": {**ln["scene"]["doug"], "pose": poses[i]}}}
        M.SCENES[f"auto_{i}"] = _make_scene(ln, i, hits.get(f"auto_{i}", []))


def _make_scene(ln, idx, hits):
    sc = ln["scene"]
    words = ln["text"].split()
    n = len(words)

    def scene(img, d, lt, D, wt):
        at = lambda wi: wt[min(max(0, wi), len(wt) - 1)] if wt else 0.0
        hit_lt = at(hits[0]) if hits else None
        if img.size[0] < 16:   # the probe call: say where to push in
            z = sc.get("zoom", 1.0)
            if z > 1.0 and isinstance(sc.get("focus"), list):
                # the WF push-in only reaches 1.07, so the view can move 35 px sideways and 60 px up or down before an
                # edge of the set shows (first test: an A2 focus point slid the frame half off, 2026-12-26)
                fx = max(-35.0, min(35.0, sc["focus"][0] * W - W / 2))
                fy = max(-60.0, min(60.0, sc["focus"][1] * H - H / 2))
                return (F.CAM0[0] + fx, F.CAM0[1] + fy)
            return None
        if F.PLAN.get("cinema") in (7, 8, 9):
            import sys, tracking
            tracking.render(F, sys.modules[__name__], img, idx, F.shot_bounds(idx)[0] + lt)
            return None
        live=F.PLAN.get("direction")=="field"
        clock=F.shot_bounds(idx)[0]+lt if live else lt
        if live:
            # Move along the line of sight, returning to the neutral axis at the edit.
            move=math.sin(math.pi*min(1,lt/max(.01,D)))**2
            focus=sc.get("focus") or (sc.get("actors") or [{}])[0].get("from") or [.5,.5]
            F.Cam.cx=F.CAM0[0]+max(-32,min(32,(focus[0]-.5)*W))*move
            F.Cam.cy=F.CAM0[1]+max(-34,min(34,(focus[1]-.5)*H))*move
            F.Cam.z=F.ZB*(1+.068*move)
            # Track across a continuous patch of ground without disturbing text-safe shots.
            if sc.get("doug") and not (sc.get("label") or sc.get("big") or sc.get("card")):
                hero=sc["doug"]
                center=hero.get("x",.5)
                focus_x=focus[0] if isinstance(focus,(list,tuple)) else .5
                push=.16*move if abs(focus_x-center)<.43 and .22<center<.78 else 0
                F.Cam.z+=push
                F.Cam.cx+=W*push*(center-.5)
                F.Cam.cy+=H*push*.21
        SETS[sc["set"]](img, d, clock)
        if live:
            field.habitat(F,d,sc["set"],clock,idx)
        actors = sc.get("actors", [])
        # keep actors clear of the chips: below the card or shout word, or below the label (first test: a card on a face)
        floor = 0.52 if (sc.get("card") or sc.get("big")) else (0.35 if sc.get("label") else TOP_SAFE + 0.03)
        back = [a for a in actors if a.get("layer") == "back"]
        front = [a for a in actors if a.get("layer") != "back"]
        stage=None
        if live and sc.get("doug"):
            dg=sc["doug"]
            side=1 if dg.get("x",.5)<.5 else -1
            target=(CX+side*W*.26,H*.54)
            lens=False
            if actors:
                a=actors[0]
                px,py=_path(a,min(1,lt/max(.1,D)),a.get("motion","still"),lt,0)
                target=(px*W,max(floor,py)*H)
                lens=(dg.get("pose")=="point" and sc["set"] not in WATER_SETS
                      and a.get("motion","still") in ("still","crawl")
                      and not a.get("label") and len(actors)==1 and a.get("count",1)==1
                      and a["kind"] in ("insect","fly","mosquito","larva","spider","worm","crab"))
                if lens:
                    # Reject an empty inspection or a lens across the face, including moving subjects.
                    k=max(.62,min(.9,.75*dg.get("scale",1.1)/1.1))
                    feet=min(dg.get("y",GROUND)*H+.13*H,H-80 if F.OW<=F.OH else 1585.)
                    x0=dg.get("x",.5)*W
                    def reachable(pos):
                        dx=(pos[0]*W-x0)*(1 if a["from"][0]*W>=x0 else -1)/k
                        dy=(max(floor,pos[1])*H-feet)/k
                        return 258<=dx<=308 and math.hypot(dx-166,dy+480)<150
                    lens=(.27<dg.get("x",.5)<.73 and all(reachable(pos) for pos in (a["from"],a.get("to") or a["from"])))
                if lens:
                    back,front=[a],[]
            stage=(target,lens,(actors[0]["from"][0]*W if actors else target[0]))
        still = live and (ln["id"] in F.PLAN.get("hold_pose", ()) or
                          str(sc.get("label", "")).lower() in ("no pulse", "perfectly still"))

        def actor(a, j, delay):
            frozen = still and a["kind"] == "frog"
            draw_actor(d, a, 0.8 if frozen else lt, D, j, 0 if frozen else delay, floor)

        for j, a in enumerate(back):
            actor(a, j, 0.12 * j)
        if still:
            # Camera and surroundings can move. No gestures, flinches, eye tracking or hit reactions.
            held = {**(sc.get("doug") or {"x": 0.2, "scale": 1.0}), "pose": "sleep"}
            draw_doug(d, held, 0, D, None, sc["set"], ((CX, H / 2), False, CX))
        elif sc.get("doug"):
            draw_doug(d, sc["doug"], lt, D, hit_lt, sc.get("set"),stage)
        for j, a in enumerate(front):
            actor(a, j + len(back), 0.12 * (j + len(back)))
        if sc.get("card"):
            card(d, sc["card"], lt, D, at(max(0, n // 4)))
        if sc.get("label"):
            col = {"yellow": (DARK, YEL), "red": (WHITE, RED), "green": (WHITE, GRN)}.get(sc.get("label_color"), (WHITE, RED))
            chip(d, CX, LABEL_Y, sc["label"].upper(), 50, fg=col[0], bg=col[1], k=pop(lt, at(max(1, n // 3))))
        if sc.get("big") and (hit_lt is not None or sc.get("big")):
            hit_lt = hit_lt if hit_lt is not None else at(_word_index(words, sc["big"]))
            chip(d, CX, BIG_Y, sc["big"].upper(), 110, fg=WHITE, bg=RED, k=pop(lt, hit_lt, 0.22))
        return None

    return scene
