"""A2 Modern Pop scene kit: draws any validated scene plan (shorts_a2/plan.py) with reusable parts.

Nothing in a plan is ever executed: the plan only picks names from the fixed lists below and numbers inside the
ranges plan.py allows. Coordinates in a plan are fractions of the 1080x1920 frame (x 0..1 left to right, y 0..1 top to
bottom); the ground line is y = GROUND.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw

import a2pop as P
from a2pop import (INK, RED, YEL, WHITE, LARVA, W, H, SS, Cam, T, poly, line, circle, ellipse, rrect, vgrad, ease,
                   label, doug, mosquito, botfly, larva, studio_bg, jungle_bg, skin_section)

GROUND = 0.69
GREEN = (40, 160, 90)


def hexcol(s, default=(120, 120, 120)):
    try:
        s = s.lstrip("#")
        return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return default


def shade(c, k=0.75):
    return tuple(int(v * k) for v in c)


# ----------------------------------------------------------------- sets
def set_ocean(img, d, t):
    vgrad(img, 0, H, (70, 170, 215), (14, 52, 98))
    for i in range(5):  # light rays
        x = 120 + i * 230 + math.sin(t * 0.5 + i) * 30
        poly(d, [(x, 0), (x + 90, 0), (x + 260, 1400), (x + 120, 1400)], fill=(110, 195, 230), outline=None, width=0)
    a = T(-2000, 1420)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(196, 170, 120))
    for i in range(7):
        x = 60 + i * 170
        poly(d, [(x, 1430), (x + 20, 1300 - (i % 3) * 60), (x + 40, 1430)], fill=(60, 150, 90), width=4)
    for i in range(10):
        y = (1500 - (t * 120 + i * 157) % 1500)
        circle(d, 100 + (i * 97) % 900, y, 8 + i % 3 * 4, fill=(190, 230, 250), width=3)


def set_beach(img, d, t):
    vgrad(img, 0, 900, (120, 205, 238), (225, 245, 250))
    poly(d, [(-300, 900), (1400, 900), (1400, 1150), (-300, 1150)], fill=(40, 150, 200), width=0, outline=None)
    for i in range(6):
        x = (i * 230 + t * 40) % 1300 - 100
        line(d, [(x, 1000 + i % 2 * 50), (x + 80, 990 + i % 2 * 50)], col=WHITE, width=6)
    a = T(-2000, 1150)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(240, 214, 150))
    circle(d, 880, 260, 80, fill=(255, 220, 90), width=6)


def set_home(img, d, t):
    vgrad(img, 0, H, (250, 240, 226), (236, 220, 200))
    rrect(d, 640, 300, 960, 640, 18, fill=(170, 220, 245), width=7)
    line(d, [(800, 300), (800, 640)], width=6)
    line(d, [(640, 470), (960, 470)], width=6)
    a = T(-2000, 1330)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(196, 150, 104))
    for i in range(12):
        line(d, [(-200 + i * 140, 1330), (-200 + i * 140, 2400)], col=(176, 130, 88), width=4)
    rrect(d, 60, 1080, 420, 1330, 26, fill=(110, 140, 200), width=7)  # sofa
    rrect(d, 60, 980, 420, 1120, 26, fill=(130, 160, 215), width=7)


def set_desert(img, d, t):
    vgrad(img, 0, 1200, (255, 180, 110), (255, 230, 170))
    circle(d, 800, 330, 110, fill=(255, 240, 160), width=0)
    poly(d, [(-300, 1250), (100, 1000), (500, 1180), (900, 960), (1400, 1250)], fill=(226, 160, 90), width=0,
         outline=None)
    a = T(-2000, 1250)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(240, 196, 120))
    for x in (130, 930):
        rrect(d, x, 1000, x + 50, 1300, 24, fill=(70, 150, 80), width=6)
        rrect(d, x - 50, 1080, x, 1110, 12, fill=(70, 150, 80), width=5)
        rrect(d, x - 50, 1010, x - 20, 1110, 14, fill=(70, 150, 80), width=5)


def set_night(img, d, t):
    vgrad(img, 0, 1300, (18, 24, 60), (50, 60, 110))
    circle(d, 820, 300, 70, fill=(250, 245, 210), width=0)
    rnd = random.Random(3)
    for i in range(40):
        x, y = rnd.uniform(0, 1080), rnd.uniform(0, 1000)
        circle(d, x, y, 3 + 2 * (math.sin(t * 3 + i) > 0.6), fill=WHITE, outline=None, width=0)
    for i in range(6):
        x = i * 210 - 40
        poly(d, [(x - 90, 1320), (x, 820 + (i % 2) * 80), (x + 90, 1320)], fill=(16, 40, 34), width=0, outline=None)
    a = T(-2000, 1320)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(28, 46, 40))


def set_cave(img, d, t):
    vgrad(img, 0, H, (70, 56, 48), (36, 28, 24))
    for i in range(8):
        x = i * 150
        poly(d, [(x, 0), (x + 70, 0), (x + 35, 160 + (i % 3) * 70)], fill=(96, 80, 68), width=4)
    a = T(-2000, 1330)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(84, 68, 58))
    for i in range(6):
        ellipse(d, 80 + i * 190, 1340, 70, 26, fill=(110, 92, 80), width=4)


def set_swamp(img, d, t):
    vgrad(img, 0, 1100, (150, 180, 140), (200, 215, 170))
    for i in range(7):
        x = i * 170
        line(d, [(x, 1200), (x + 10, 700)], col=(80, 70, 50), width=24)
        ellipse(d, x + 10, 680, 120, 50, fill=(70, 110, 70), width=5)
    a = T(-2000, 1180)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(70, 96, 70))
    for i in range(12):
        x = (i * 100 + t * 20) % 1200 - 60
        line(d, [(x, 1180), (x - 10, 1080)], col=(110, 140, 70), width=6)


def set_sky(img, d, t):
    vgrad(img, 0, H, (110, 190, 240), (215, 238, 250))
    for i in range(5):
        x = (i * 300 + t * 30) % 1500 - 200
        y = 300 + (i * 230) % 1100
        for j in range(3):
            circle(d, x + j * 70, y - (j == 1) * 30, 60, fill=WHITE, outline=None, width=0)


def set_city(img, d, t):
    vgrad(img, 0, 1300, (150, 200, 235), (230, 240, 248))
    for i in range(7):
        x = i * 165 - 20
        h = 400 + (i * 137) % 380
        rrect(d, x, 1330 - h, x + 140, 1330, 6, fill=(170 + i % 3 * 20, 175, 195), width=6)
        for r in range(int(h / 90)):
            rrect(d, x + 25, 1330 - h + 30 + r * 90, x + 60, 1330 - h + 70 + r * 90, 4, fill=(250, 240, 180), width=3)
    a = T(-2000, 1330)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(110, 110, 120))
    for i in range(8):
        line(d, [(i * 160, 1500), (i * 160 + 80, 1500)], col=WHITE, width=8)


def set_body(img, d, t):
    """Inside the body: red cells drifting in a vessel."""
    vgrad(img, 0, H, (200, 70, 80), (130, 30, 46))
    for i in range(16):
        x = (i * 173 + t * 90) % 1300 - 100
        y = 200 + (i * 241) % 1500
        ellipse(d, x, y, 46, 30, fill=(230, 80, 80), width=5, rot=i)
        ellipse(d, x, y, 18, 10, fill=(200, 60, 64), outline=None, width=0, rot=i)


def set_studio(img, d, t):
    studio_bg(img, d)


def set_jungle(img, d, t):
    jungle_bg(img, d, t, scroll=0)


def set_skin(img, d, t):
    skin_section(img, d, t, bump=0.2)


SETS = {"studio": set_studio, "jungle": set_jungle, "ocean": set_ocean, "beach": set_beach, "home": set_home,
        "desert": set_desert, "night": set_night, "cave": set_cave, "swamp": set_swamp, "sky": set_sky,
        "city": set_city, "skin": set_skin, "body": set_body}

# ----------------------------------------------------------------- creatures  f(d, x, y, k, t, c1, c2, flip)


def cr_insect(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    for i in range(3):
        bx = x + (i - 1) * 22 * k
        line(d, [(bx, y), (bx + (i - 1) * 30 * k, y + 40 * k), (bx + (i - 1) * 40 * k, y + 64 * k)], width=4 * k)
    ellipse(d, x - 40 * k * s, y, 40 * k, 26 * k, fill=c1, width=4 * k)
    for j in range(3):
        line(d, [(x - (25 + j * 14) * k * s, y - 22 * k), (x - (25 + j * 14) * k * s, y + 22 * k)], col=c2,
             width=4 * k)
    circle(d, x + 6 * k * s, y - 4 * k, 22 * k, fill=shade(c1), width=4 * k)
    circle(d, x + 34 * k * s, y - 8 * k, 16 * k, fill=c2, width=4 * k)
    line(d, [(x + 40 * k * s, y - 20 * k), (x + 60 * k * s, y - 50 * k)], width=3 * k)


def cr_fly(d, x, y, k, t, c1, c2, flip):
    botfly(d, x, y, k, t, flip)


def cr_mosquito(d, x, y, k, t, c1, c2, flip):
    mosquito(d, x, y, k, t, 0, flip)


def cr_larva(d, x, y, k, t, c1, c2, flip):
    larva(d, x, y, k, t, rot=math.pi if flip else 0.0, spines=True)


def cr_worm(d, x, y, k, t, c1, c2, flip):
    pts = [(x + (i - 6) * 18 * k, y + math.sin(t * 5 + i * 0.7) * 14 * k) for i in range(13)]
    line(d, pts, col=INK, width=30 * k)
    line(d, pts, col=c1, width=22 * k)
    circle(d, pts[-1 if not flip else 0][0], pts[-1 if not flip else 0][1], 5 * k, fill=INK, width=0)


def cr_spider(d, x, y, k, t, c1, c2, flip):
    for s in (-1, 1):
        for i in range(4):
            a = math.radians(-50 + i * 30) + math.sin(t * 8 + i) * 0.08
            kx, ky = x + s * math.cos(a) * 60 * k, y - math.sin(a) * 40 * k
            line(d, [(x, y), (kx, ky - 20 * k), (x + s * math.cos(a) * 100 * k, y + 50 * k)], width=5 * k)
    ellipse(d, x, y + 20 * k, 46 * k, 40 * k, fill=c1, width=5 * k)
    circle(d, x, y - 24 * k, 26 * k, fill=shade(c1), width=5 * k)
    for i in range(4):
        circle(d, x - 12 * k + i * 8 * k, y - 30 * k, 4 * k, fill=c2, outline=None, width=0)
    ellipse(d, x, y + 26 * k, 14 * k, 18 * k, fill=c2, outline=None, width=0)


def cr_snake(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    pts = [(x - s * (i * 26) * k, y + math.sin(t * 4 + i * 0.6) * 26 * k) for i in range(14)]
    line(d, pts, col=INK, width=44 * k)
    line(d, pts, col=c1, width=34 * k)
    for i in range(1, 13, 2):
        circle(d, pts[i][0], pts[i][1], 7 * k, fill=c2, outline=None, width=0)
    hx, hy = pts[0]
    ellipse(d, hx + s * 14 * k, hy, 34 * k, 22 * k, fill=c1, width=5 * k)
    circle(d, hx + s * 22 * k, hy - 8 * k, 5 * k, fill=INK, width=0)
    line(d, [(hx + s * 46 * k, hy), (hx + s * 66 * k, hy + 4 * k), (hx + s * 74 * k, hy - 4 * k)], col=RED,
         width=3 * k)


def cr_eel(d, x, y, k, t, c1, c2, flip):
    """Eel or electric eel: a long fish with a fin ribbon along its belly, blunt head, no tongue."""
    s = -1 if flip else 1
    pts = [(x - s * (i * 26) * k, y + math.sin(t * 4 + i * 0.55) * 20 * k) for i in range(14)]
    fin = [(px, py + 20 * k) for px, py in pts[1:13]]
    line(d, fin, col=INK, width=22 * k)
    line(d, fin, col=c2, width=14 * k)
    line(d, pts, col=INK, width=46 * k)
    line(d, pts, col=c1, width=36 * k)
    hx, hy = pts[0]
    ellipse(d, hx + s * 10 * k, hy, 34 * k, 24 * k, fill=c1, width=5 * k)
    poly(d, [(hx - s * 6 * k, hy + 6 * k), (hx - s * 26 * k, hy + 28 * k), (hx + s * 4 * k, hy + 16 * k)], fill=c2,
         width=4 * k)
    circle(d, hx + s * 22 * k, hy - 8 * k, 5 * k, fill=INK, width=0)
    line(d, [(hx + s * 30 * k, hy + 8 * k), (hx + s * 42 * k, hy + 6 * k)], width=4 * k)


def cr_fish(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    wag = math.sin(t * 9) * 10 * k
    poly(d, [(x - 60 * k * s, y), (x - 100 * k * s, y - 34 * k + wag), (x - 100 * k * s, y + 34 * k + wag)], fill=c2,
         width=4 * k)
    ellipse(d, x, y, 70 * k, 38 * k, fill=c1, width=5 * k)
    circle(d, x + 38 * k * s, y - 8 * k, 9 * k, fill=WHITE, width=3 * k)
    circle(d, x + 40 * k * s, y - 8 * k, 4 * k, fill=INK, width=0)
    poly(d, [(x - 10 * k * s, y - 36 * k), (x + 20 * k * s, y - 60 * k), (x + 26 * k * s, y - 30 * k)], fill=c2,
         width=4 * k)


def cr_shark(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    wag = math.sin(t * 6) * 14 * k
    poly(d, [(x - 120 * k * s, y), (x - 180 * k * s, y - 60 * k + wag), (x - 160 * k * s, y + 4 * k),
             (x - 180 * k * s, y + 50 * k + wag)], fill=c1, width=5 * k)
    poly(d, [(x + 150 * k * s, y + 6 * k), (x + 60 * k * s, y - 46 * k), (x - 130 * k * s, y - 20 * k),
             (x - 130 * k * s, y + 22 * k), (x + 40 * k * s, y + 50 * k)], fill=c1, width=6 * k)
    poly(d, [(x + 150 * k * s, y + 6 * k), (x + 40 * k * s, y + 50 * k), (x - 100 * k * s, y + 24 * k),
             (x + 40 * k * s, y + 18 * k)], fill=c2, width=5 * k)
    poly(d, [(x, y - 40 * k), (x - 30 * k * s, y - 110 * k), (x - 60 * k * s, y - 30 * k)], fill=c1, width=5 * k)
    circle(d, x + 90 * k * s, y - 10 * k, 7 * k, fill=INK, width=0)
    for i in range(5):
        px = x + (60 + i * 14) * k * s
        poly(d, [(px, y + 26 * k), (px + 7 * k * s, y + 14 * k), (px + 14 * k * s, y + 26 * k)], fill=WHITE,
             width=2 * k)


def cr_jelly(d, x, y, k, t, c1, c2, flip):
    for i in range(6):
        bx = x - 50 * k + i * 20 * k
        pts = [(bx + math.sin(t * 3 + i + j * 0.6) * 10 * k, y + j * 30 * k) for j in range(7)]
        line(d, pts, col=c2, width=5 * k)
    pulse = 1 + 0.08 * math.sin(t * 4)
    dome = [(x + math.cos(math.radians(a)) * 70 * k * pulse, y + math.sin(math.radians(a)) * 60 * k)
            for a in range(180, 361, 10)]
    poly(d, dome, fill=c1, width=5 * k)


def cr_crab(d, x, y, k, t, c1, c2, flip):
    for s in (-1, 1):
        for i in range(3):
            line(d, [(x + s * 40 * k, y + 10 * k + i * 10 * k), (x + s * 80 * k, y + 20 * k + i * 12 * k),
                     (x + s * 96 * k, y + 50 * k + i * 10 * k)], width=5 * k)
        snap = 1 + 0.2 * math.sin(t * 8)
        line(d, [(x + s * 50 * k, y - 10 * k), (x + s * 80 * k, y - 50 * k)], width=6 * k)
        ellipse(d, x + s * 92 * k, y - 66 * k, 24 * k, 16 * k * snap, fill=c1, width=5 * k)
    ellipse(d, x, y + 10 * k, 70 * k, 42 * k, fill=c1, width=6 * k)
    for s in (-1, 1):
        line(d, [(x + s * 16 * k, y - 26 * k), (x + s * 20 * k, y - 50 * k)], width=4 * k)
        circle(d, x + s * 20 * k, y - 54 * k, 8 * k, fill=WHITE, width=3 * k)


def cr_frog(d, x, y, k, t, c1, c2, flip):
    hop = abs(math.sin(t * 3)) * 20 * k
    y -= hop
    for s in (-1, 1):
        ellipse(d, x + s * 50 * k, y + 30 * k, 34 * k, 18 * k, fill=shade(c1), width=5 * k)
    ellipse(d, x, y, 70 * k, 50 * k, fill=c1, width=6 * k)
    for s in (-1, 1):
        circle(d, x + s * 34 * k, y - 46 * k, 20 * k, fill=c1, width=5 * k)
        circle(d, x + s * 34 * k, y - 46 * k, 8 * k, fill=INK, width=0)
    line(d, [(x - 30 * k, y + 6 * k), (x, y + 16 * k), (x + 30 * k, y + 6 * k)], width=4 * k)
    for i in range(4):
        circle(d, x - 30 * k + i * 22 * k, y - 10 * k + (i % 2) * 12 * k, 7 * k, fill=c2, outline=None, width=0)


def cr_bird(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    flap = math.sin(t * 10)
    poly(d, [(x - 10 * k * s, y), (x - 70 * k * s, y - 60 * k * flap), (x + 20 * k * s, y - 4 * k)], fill=shade(c1),
         width=4 * k)
    ellipse(d, x, y, 50 * k, 28 * k, fill=c1, width=5 * k)
    circle(d, x + 46 * k * s, y - 20 * k, 22 * k, fill=c1, width=5 * k)
    poly(d, [(x + 64 * k * s, y - 24 * k), (x + 92 * k * s, y - 16 * k), (x + 64 * k * s, y - 10 * k)], fill=c2,
         width=3 * k)
    circle(d, x + 52 * k * s, y - 26 * k, 4 * k, fill=INK, width=0)
    poly(d, [(x - 46 * k * s, y), (x - 80 * k * s, y - 16 * k), (x - 80 * k * s, y + 16 * k)], fill=c1, width=4 * k)


def cr_beast(d, x, y, k, t, c1, c2, flip):
    """Generic four-legged animal (wolf, bear, big cat, hippo...) by colour and size."""
    s = -1 if flip else 1
    step = math.sin(t * 7) * 12 * k
    for i, ox in enumerate((-60, -30, 40, 70)):
        sw = step if i % 2 else -step
        line(d, [(x + ox * k * s, y - 20 * k), (x + ox * k * s + sw, y + 50 * k)], width=14 * k)
    line(d, [(x - 90 * k * s, y - 40 * k), (x - 130 * k * s, y - 80 * k + step)], width=10 * k)
    ellipse(d, x, y - 40 * k, 100 * k, 46 * k, fill=c1, width=6 * k)
    circle(d, x + 100 * k * s, y - 80 * k, 40 * k, fill=c1, width=6 * k)
    for e in (-1, 1):
        poly(d, [(x + (88 + e * 18) * k * s, y - 112 * k), (x + (92 + e * 24) * k * s, y - 140 * k),
                 (x + (104 + e * 10) * k * s, y - 116 * k)], fill=c1, width=4 * k)
    ellipse(d, x + 132 * k * s, y - 70 * k, 18 * k, 14 * k, fill=c2, width=4 * k)
    circle(d, x + 108 * k * s, y - 92 * k, 6 * k, fill=INK, width=0)
    for i in range(3):
        poly(d, [(x + (118 + i * 6) * k * s, y - 58 * k), (x + (121 + i * 6) * k * s, y - 46 * k),
                 (x + (124 + i * 6) * k * s, y - 58 * k)], fill=WHITE, width=2 * k)


def cr_croc(d, x, y, k, t, c1, c2, flip):
    s = -1 if flip else 1
    jaw = max(0.0, math.sin(t * 3)) * 0.35
    line(d, [(x - 120 * k * s, y), (x - 220 * k * s, y + math.sin(t * 4) * 16 * k)], col=INK, width=40 * k)
    line(d, [(x - 120 * k * s, y), (x - 220 * k * s, y + math.sin(t * 4) * 16 * k)], col=c1, width=30 * k)
    ellipse(d, x - 30 * k * s, y, 110 * k, 34 * k, fill=c1, width=6 * k)
    for i in range(5):
        poly(d, [(x - (100 - i * 34) * k * s, y - 30 * k), (x - (86 - i * 34) * k * s, y - 46 * k),
                 (x - (72 - i * 34) * k * s, y - 30 * k)], fill=shade(c1), width=3 * k)
    poly(d, [(x + 60 * k * s, y - 10 * k), (x + 200 * k * s, y - 10 * k - jaw * 90 * k),
             (x + 200 * k * s, y + 6 * k - jaw * 90 * k), (x + 60 * k * s, y + 10 * k)], fill=c1, width=5 * k)
    poly(d, [(x + 60 * k * s, y + 10 * k), (x + 200 * k * s, y + 14 * k), (x + 200 * k * s, y + 30 * k),
             (x + 60 * k * s, y + 30 * k)], fill=c2, width=5 * k)
    circle(d, x + 80 * k * s, y - 24 * k, 10 * k, fill=YEL, width=3 * k)
    for i in range(6):
        px = x + (80 + i * 20) * k * s
        poly(d, [(px, y + 12 * k), (px + 6 * k * s, y + 24 * k), (px + 12 * k * s, y + 12 * k)], fill=WHITE,
             width=2 * k)


def cr_octopus(d, x, y, k, t, c1, c2, flip):
    for i in range(8):
        a = math.radians(200 + i * 20)
        pts = [(x + math.cos(a) * (40 + j * 22) * k + math.sin(t * 3 + i + j) * 8 * k,
                y + 30 * k + j * 22 * k * 0.9) for j in range(6)]
        line(d, pts, col=INK, width=22 * k)
        line(d, pts, col=c1, width=15 * k)
    ellipse(d, x, y - 20 * k, 66 * k, 80 * k, fill=c1, width=6 * k)
    for sx in (-1, 1):
        circle(d, x + sx * 24 * k, y + 10 * k, 12 * k, fill=WHITE, width=4 * k)
        circle(d, x + sx * 24 * k, y + 12 * k, 5 * k, fill=INK, width=0)
    for i in range(4):
        circle(d, x - 30 * k + i * 20 * k, y - 50 * k + (i % 2) * 10 * k, 6 * k, fill=c2, outline=None, width=0)


def cr_blob(d, x, y, k, t, c1, c2, flip):
    """Microbe or amoeba."""
    pts = [(x + math.cos(a) * (60 + 10 * math.sin(t * 4 + a * 3)) * k,
            y + math.sin(a) * (50 + 10 * math.cos(t * 3 + a * 2)) * k) for a in [i / 24 * 2 * math.pi
                                                                                 for i in range(24)]]
    poly(d, pts, fill=c1, width=5 * k)
    circle(d, x + 10 * k, y - 6 * k, 18 * k, fill=c2, width=4 * k)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        line(d, [(x + math.cos(a) * 62 * k, y + math.sin(a) * 52 * k),
                 (x + math.cos(a) * 78 * k, y + math.sin(a) * 66 * k)], width=3 * k)


def cr_person(d, x, y, k, t, c1, c2, flip):
    """Another stick person (a doctor, a friend): feet at (x, y)."""
    doug(d, x, y, k * 0.9, face="calm", hat=c1, shirt=c2, arm_l=(110, 100), arm_r=(70, 80))


CREATURES = {"insect": cr_insect, "fly": cr_fly, "mosquito": cr_mosquito, "larva": cr_larva, "worm": cr_worm,
             "spider": cr_spider, "snake": cr_snake, "fish": cr_fish, "shark": cr_shark, "jelly": cr_jelly,
             "crab": cr_crab, "eel": cr_eel, "frog": cr_frog, "bird": cr_bird, "beast": cr_beast, "croc": cr_croc,
             "octopus": cr_octopus, "blob": cr_blob, "person": cr_person}

# ----------------------------------------------------------------- doug poses
POSES = {
    "stand": dict(arm_l=(110, 100), arm_r=(70, 80), face="calm"),
    "smile": dict(arm_l=(160, 230), arm_r=(20, -40), face="smile"),
    "worry": dict(arm_l=(150, 30), arm_r=(30, 150), face="worry"),
    "shock": dict(arm_l=(210, 250), arm_r=(-30, -70), face="shock"),
    "point": dict(arm_l=(110, 100), arm_r=(-10, -10), face="calm"),
    "scratch": dict(arm_l=(150, 20), arm_r=(60, 100), face="calm"),
    "hide": dict(arm_l=(230, 330), arm_r=(-50, 210), face="worry"),
    "sleep": dict(arm_l=(110, 100), arm_r=(70, 80), face="sleep"),
    "walk": dict(arm_l=(110, 100), arm_r=(70, 90), face="smile"),
    "run": dict(arm_l=(150, 60), arm_r=(30, 120), face="shock"),
    "swim": dict(arm_l=(200, 180), arm_r=(-20, 0), face="worry"),
}

LABEL_COLORS = {"yellow": (YEL, INK), "red": (WHITE, (200, 40, 40)), "green": (WHITE, GREEN),
                "white": (INK, WHITE)}


def _path(a, u, motion, t, rnd):
    """Position (fractions) of an actor at progress u (0..1) for one motion."""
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
        e = u * u
        return fx + (tx - fx) * e, fy + (ty - fy) * e
    if motion == "orbit":
        a_ = t * 2.2 + rnd
        return fx + math.cos(a_) * 0.2, fy + math.sin(a_ * 1.4) * 0.07
    if motion == "pounce":
        e = ease((u - 0.45) / 0.25)
        return fx + (tx - fx) * e, fy + (ty - fy) * e - math.sin(min(1, max(0, e)) * math.pi) * 0.06
    return fx, fy  # grow, wiggle


def draw_actor(d, a, lt, D, idx):
    kind = CREATURES[a["kind"]]
    u = max(0.0, min(1.0, lt / max(0.1, D)))
    n = a.get("count", 1)
    c1, c2 = hexcol(a.get("color", "#777777")), hexcol(a.get("color2", "#333333"), (40, 40, 40))
    for j in range(n):
        rnd = idx * 1.7 + j * 2.3
        x, y = _path(a, u, a.get("motion", "still"), lt, rnd)
        if n > 1:
            x += ((j * 37) % 11 - 5) * 0.025
            y += ((j * 53) % 9 - 4) * 0.02
        k = a.get("size", 1.0)
        if a.get("motion") == "grow":
            k *= 0.3 + 0.7 * ease(u * 1.4)
        if a.get("motion") == "wiggle":
            x += math.sin(lt * 25 + j) * 0.006
        flip = (a.get("to") or a["from"])[0] < a["from"][0]
        if a.get("motion") == "orbit":
            flip = math.sin(lt * 2.2 + rnd) > 0
        kind(d, x * W, y * H, k, lt + j * 0.37, c1, c2, flip)
        if a.get("label") and j == 0:
            label(d, x * W, y * H - 150 * k, a["label"], 40, fill=YEL)


def card(d, c, lt, D):
    typ, val = c["type"], str(c.get("value", ""))
    if typ == "calendar":
        rrect(d, 330, 250, 750, 470, 26, fill=WHITE, width=6)
        rrect(d, 330, 250, 750, 320, 26, fill=RED, width=6)
        label(d, 540, 395, val, 70, fill=INK, bg=WHITE, pad=6)
    elif typ == "counter":  # counts up to the number in val, keeps any text after it
        num = "".join(ch for ch in val if ch.isdigit() or ch == ".")
        try:
            target = float(num)
            # reaches the spoken value in 0.35 s: a slow count showed "Up to 14 km/h" for 2 s while the voice said
            # seventeen, and the trust check blocked it (a2-0010, 2026-12-24)
            cur = target * ease(min(1.0, lt / 0.35))
            shown = val.replace(num, f"{cur:,.0f}" if target >= 10 else f"{cur:.1f}", 1)
        except ValueError:
            shown = val
        label(d, 540, 380, shown, 96, fill=YEL)
    elif typ == "meter":
        try:
            frac = max(0.0, min(1.0, float(val.rstrip("%")) / 100))
        except ValueError:
            frac = 0.5
        rrect(d, 190, 330, 890, 420, 40, fill=WHITE, width=7)
        f = frac * ease(lt / max(0.4, D * 0.6))
        if f > 0.03:
            rrect(d, 196, 336, 196 + 688 * f, 414, 36, fill=RED, width=0)
        label(d, 540, 470, val, 50, fill=INK, bg=WHITE)
    elif typ in ("check", "cross"):
        col = GREEN if typ == "check" else (200, 40, 40)
        circle(d, 540, 380, 110, fill=col, width=8)
        if typ == "check":
            line(d, [(485, 385), (530, 430), (605, 330)], col=WHITE, width=24)
        else:
            line(d, [(490, 330), (590, 430)], col=WHITE, width=24)
            line(d, [(590, 330), (490, 430)], col=WHITE, width=24)
        if val:
            label(d, 540, 540, val, 48, fill=WHITE, bg=col)


DOUG_TALL = 492   # Doug's height in frame pixels at scale 1 (measured from doug(), 2026-12-22)


def top_band(sc):
    """Lowest pixel row used by the top label and card, or 0 when neither is shown."""
    if sc.get("card") and sc.get("label"):
        return 690
    if sc.get("card"):
        return 600
    return 400 if sc.get("label") else 0


def draw_scene(img, sc, lt, D):
    d = ImageDraw.Draw(img)
    z = sc.get("zoom", 1.0)
    Cam.z = 1.0 + (z - 1.0) * ease(lt / max(0.5, D))
    f = sc.get("focus", [0.5, 0.5])
    prog = (Cam.z - 1.0) / (z - 1.0) if z > 1.0 else 0.0
    Cam.cx, Cam.cy = W / 2 + (f[0] * W - W / 2) * prog, H / 2 + (f[1] * H - H / 2) * prog
    if sc.get("shake") and lt > 0.3:
        Cam.cx += math.sin(lt * 70) * 8
    SETS[sc["set"]](img, d, lt)
    dg = sc.get("doug")
    actors = sc.get("actors", [])
    behind = [a for a in actors if a.get("layer") == "back"]
    front = [a for a in actors if a.get("layer") != "back"]
    for i, a in enumerate(behind):
        draw_actor(d, a, lt, D, i)
    if dg:
        p = dict(POSES[dg.get("pose", "stand")])
        walk = None
        x = dg.get("x", 0.5)
        if dg.get("pose") in ("walk", "run"):
            walk = lt * (1.4 if dg["pose"] == "walk" else 2.4)
            x += (dg.get("to_x", x) - x) * ease(lt / max(0.5, D))
        if dg.get("pose") == "scratch":
            p["arm_l"] = (150, 20 + math.sin(lt * 14) * 18)
        bob = abs(math.sin((walk or 0) * 2 * math.pi)) * 6 if walk else 0
        y, scale = dg.get("y", GROUND) * H, dg.get("scale", 1.1)
        top = top_band(sc)
        if top:  # a label or card is on screen: Doug's head must clear it (the label once sat on his face)
            scale = min(scale, (GROUND * H - top - 10) / DOUG_TALL)
            y = max(y, top + DOUG_TALL * scale + 10)
        doug(d, x * W, y, scale, walk=walk, bob=bob,
             look=math.sin(lt * 2) * 0.4 if p["face"] in ("worry", "shock") else 0.0, **p)
    for i, a in enumerate(front):
        draw_actor(d, a, lt, D, i + len(behind))
    if sc.get("card"):
        card(d, sc["card"], lt, D)
    if sc.get("label"):
        fg, bg = LABEL_COLORS.get(sc.get("label_color", "yellow"), LABEL_COLORS["yellow"])
        label(d, 540, 330 if not sc.get("card") else 620, sc["label"], 66, fill=fg, bg=bg)
    if sc.get("big"):
        pop = 0.6 + 0.4 * ease(lt / 0.35)
        Cam.z, Cam.cx, Cam.cy = 1.0, W / 2, H / 2
        label(d, 540, 1150, sc["big"], int(150 * pop), fill=YEL, pad=30)
