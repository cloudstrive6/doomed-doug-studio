"""WF Flat Explainer renderer for Doomed Doug, drawn in code (no AI video, no GPU).

Style studied from top "you vs your friend" science reels (2026-12-23 teardown, vault page
doomed-doug-wf-flat-explainer-style): flat vector shapes with no ink outlines and soft drop shadows,
one new picture for every phrase, HARD CUTS ONLY (no whips, wipes, zooms or whooshes between shots),
a slow push-in inside every shot, elements popping in on the word that names them, word-by-word
captions in a pill near the top with one keyword chip, voice from frame 0, no music, soft pops.
Doug is "you": round head, red beanie, yellow shirt.

    py shorts_wf/wf.py <short-dir> voice          # Charon 1.15 narration + word times
    py shorts_wf/wf.py <short-dir> preview 1.0 4.5 # still frames
    py shorts_wf/wf.py <short-dir> render          # video + sound + master -> build/final.mp4
"""
from __future__ import annotations

import json
import os
import math
import random
import re
import subprocess
import sys
import wave
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "shorts_a2"))

W, H, FPS, SS = 1080, 1920, 60, 2
# Output size and the design space. A Short draws 1:1 (1080x1920). A long-form episode (WF_ASPECT=16:9, Bryce
# 2026-12-27: "Native 8-10 min episode") keeps the same 1920-unit-tall design space, so Doug, creatures, chips and
# every plan fraction keep their proportions, and widens it to 3413 units, shown at B = 1080/1920 of a pixel per unit.
OW, OH, B = W, H, 1.0
CAP_Y, CAP_K = 300, 1.0         # caption pill: top in output pixels, text scale
ZB, CAM0, CORNER_K = 1.0, (W / 2, H / 2), 1.0   # base camera zoom and centre, corner-Doug size
if os.environ.get("WF_ASPECT") == "16:9":
    OW, OH = 1920, 1080
    B = OH / H
    W = round(OW / B)            # 3413 design units wide
    CAP_Y, CAP_K = 46, 0.8
    # first 16:9 stills (2026-12-27): Doug, animals and chips read small in the wide frame, so the camera sits 1.3x in,
    # on the band from about y 0.13 to 0.86 of the set (labels at 0.28 and the ground at 0.69 stay in view)
    ZB, CAM0, CORNER_K = 1.3, (W / 2, 920.0), 1.2
FONT = str(ROOT / "assets" / "fonts" / "Quicksand-Bold.ttf")

# palette: flat, warm, no ink lines
NAVY = (22, 30, 48)
NAVY2 = (32, 44, 70)
SKIN = (240, 190, 150)
SKIN_D = (214, 158, 120)
RED = (226, 58, 48)
RED_D = (178, 38, 34)
YEL = (250, 200, 60)
YEL_D = (222, 168, 40)
GRN = (70, 170, 110)
GRN_D = (48, 132, 84)
BROWN = (92, 62, 44)
WHITE = (255, 255, 255)
CREAM = (250, 244, 230)
GREY = (120, 128, 140)
DARK = (40, 42, 52)
BLUE = (80, 160, 230)
ORANGE = (245, 140, 50)
PURPLE = (120, 86, 170)
SHADOW = (0, 0, 0)


class Cam:
    z = 1.0
    cx = W / 2
    cy = H / 2


def T(x, y):
    return (((x - Cam.cx) * Cam.z + W / 2) * B * SS, ((y - Cam.cy) * Cam.z + H / 2) * B * SS)


def S(v):
    return v * Cam.z * B * SS


def poly(d, pts, fill):
    d.polygon([T(*p) for p in pts], fill=fill)


def circle(d, x, y, r, fill):
    X, Y = T(x, y)
    R = S(r)
    d.ellipse([X - R, Y - R, X + R, Y + R], fill=fill)


def ellipse(d, x, y, rx, ry, fill, rot=0.0, n=44):
    c, s = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        px, py = rx * math.cos(a), ry * math.sin(a)
        pts.append((x + px * c - py * s, y + px * s + py * c))
    poly(d, pts, fill)


def rrect(d, x0, y0, x1, y1, r, fill):
    a, b = T(x0, y0), T(x1, y1)
    d.rounded_rectangle([a, b], radius=S(r), fill=fill)


def line(d, pts, col, width):
    q = [T(*p) for p in pts]
    w = max(1, int(S(width)))
    d.line(q, fill=col, width=w, joint="curve")
    r = w / 2
    for x, y in (q[0], q[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def shade(c, k=0.8):
    return tuple(int(v * k) for v in c)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def pop(lt, t0, dur=0.28):
    """Scale for an element that pops in at local time t0: 0 -> 1.12 -> 1 (back-out)."""
    u = (lt - t0) / dur
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    c = 2.2
    u -= 1
    return 1 + (c + 1) * u ** 3 + c * u ** 2


def font(size):
    return ImageFont.truetype(FONT, max(8, int(size * B * SS)))


def vgrad(img, c0, c1, y0=0, y1=H):
    d = ImageDraw.Draw(img)
    a, b = int(y0 * B * SS), int(y1 * B * SS)
    for y in range(a, b, 2):
        d.line([(0, y), (OW * SS, y)], fill=mix(c0, c1, (y - a) / max(1, b - a)), width=2)


def rays(d, cx, cy, c, n=18, r=2600, spin=0.0):
    for i in range(n):
        if i % 2:
            continue
        a0 = 2 * math.pi * i / n + spin
        a1 = 2 * math.pi * (i + 1) / n + spin
        poly(d, [(cx, cy), (cx + math.cos(a0) * r, cy + math.sin(a0) * r), (cx + math.cos(a1) * r, cy + math.sin(a1) * r)], c)


CHIPS = []  # output-space boxes of chips drawn this frame (caption collision check)


def chip(d, x, y, text, size=46, fg=WHITE, bg=RED, k=1.0):
    """Rounded label chip at camera-space (x, y), scaled by pop factor k."""
    if k <= 0:
        return
    f = font(size * Cam.z * k)
    X, Y = T(x, y)
    bb = d.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    p = S(18 * k)
    d.rounded_rectangle([X - w / 2 - p, Y - h / 2 - p + S(8 * k), X + w / 2 + p, Y + h / 2 + p + S(8 * k)],
                        radius=p, fill=shade(bg, 0.7))
    d.rounded_rectangle([X - w / 2 - p, Y - h / 2 - p, X + w / 2 + p, Y + h / 2 + p], radius=p, fill=bg)
    CHIPS.append((X - w / 2 - p, Y - h / 2 - p, X + w / 2 + p, Y + h / 2 + p + S(8 * k), text))
    d.text((X - w / 2 - bb[0], Y - h / 2 - bb[1]), text, font=f, fill=fg)


# ----------------------------------------------------------------- characters (flat, no outlines)
def person(d, x, y, k=1.0, face="calm", look=0.0, hat=True, shirt=YEL, hair=None, skin=SKIN, bob=0.0,
           bumps=0, blink=False, body=False):
    """Bust: (x, y) = bottom centre of the shirt. Doug = red baseball cap + brown hair + yellow shirt.
    body=True draws the neck and head only, for the full-body rig in doug_body.py (Bryce, 2026-12-28)."""
    y -= bob
    if hat and OW > OH and not body:
        # first cloud episode (2026-12-27): sets written for the 1080-wide Short put Doug at the edges of the wider,
        # 1.3x-zoomed 16:9 frame, so he showed half off screen; keep his whole bust (shirt 230k, ears 176k) inside
        half, m = 240 * k * Cam.z, 40
        xs = min(max((x - Cam.cx) * Cam.z + W / 2, m + half), W - m - half)
        x = (xs - W / 2) / Cam.z + Cam.cx
    ellipse(d, x + 10 * k, y - 10 * k, 230 * k, 40 * k, shade(NAVY, 0.6) if False else (0, 0, 0)) if False else None
    # shirt (shoulders)
    if not body:
        poly(d, [(x - 230 * k, y), (x - 215 * k, y - 140 * k), (x - 150 * k, y - 205 * k), (x + 150 * k, y - 205 * k),
               (x + 215 * k, y - 140 * k), (x + 230 * k, y)], shade(shirt, 0.82))
        poly(d, [(x - 215 * k, y), (x - 200 * k, y - 140 * k), (x - 140 * k, y - 195 * k), (x + 140 * k, y - 195 * k),
               (x + 200 * k, y - 140 * k), (x + 215 * k, y)], shirt)
    # neck
    rrect(d, x - 42 * k, y - 250 * k, x + 42 * k, y - 175 * k, 20 * k, shade(skin, 0.86))
    ellipse(d, x, y - 192 * k, 70 * k, 22 * k, shade(shirt, 0.7))
    hx, hy, r = x, y - 370 * k, 150 * k
    # ears
    for s in (-1, 1):
        circle(d, hx + s * 146 * k, hy + 18 * k, 30 * k, shade(skin, 0.9))
    circle(d, hx, hy + 8 * k, r, shade(skin, 0.9))
    circle(d, hx, hy, r, skin)
    if hair:
        poly(d, [(hx + math.cos(math.radians(a)) * r * 1.03, hy - 12 * k + math.sin(math.radians(a)) * r * 0.95)
                 for a in range(180, 361, 10)] + [(hx + r * 0.9, hy - 30 * k), (hx - r * 0.9, hy - 30 * k)], hair)
        poly(d, [(hx - r * 1.0, hy - 40 * k), (hx - r * 0.2, hy - 80 * k), (hx + r * 0.5, hy - 50 * k),
                 (hx + r * 1.0, hy - 40 * k), (hx + r, hy - 90 * k), (hx - r, hy - 90 * k)], hair)
    if hat:
        DOUG[0] = True
    welts_on = hat and PLAN is not None and PLAN.get("doug_welts")
    if hat:  # Doug's red baseball cap over brown hair (whatif_bible: "red baseball cap (always on)")
        for sd in (-1, 1):  # brown hair showing at the sides under the cap
            poly(d, [(hx + sd * r * 0.99, hy - 30 * k), (hx + sd * r * 1.0, hy + 14 * k), (hx + sd * r * 0.80, hy - 6 * k),
                     (hx + sd * r * 0.72, hy - 30 * k)], BROWN)
        cy0 = hy - 30 * k
        dome = [(hx + math.cos(math.radians(a)) * r * 1.0, cy0 + math.sin(math.radians(a)) * r * 0.86)
                for a in range(180, 361, 8)]
        poly(d, dome, RED)
        for sd in (-1, 1):  # panel seams
            line(d, [(hx + sd * r * 0.42, cy0 - r * 0.78), (hx + sd * r * 0.62, cy0 - 4 * k)], RED_D, 5 * k)
        circle(d, hx, cy0 - r * 0.86, 13 * k, RED_D)  # top button
        # peak: rounded bill sticking out to Doug's left, darker underside first
        sd = 1 if look >= 0 else -1
        bx = hx + sd * r * 0.62
        ellipse(d, bx, cy0 + 8 * k, r * 0.92, 30 * k, RED_D)
        ellipse(d, bx, cy0 + 1 * k, r * 0.90, 25 * k, RED)
        rrect(d, hx - r * 1.0, cy0 - 14 * k, hx + r * 1.0, cy0 + 6 * k, 8 * k, RED_D)  # band
    # face
    ex = look * 16 * k
    for s in (-1, 1):
        cx_, cy_ = hx + s * 52 * k + ex, hy + 36 * k
        if blink:
            line(d, [(cx_ - 18 * k, cy_), (cx_ + 18 * k, cy_)], DARK, 7 * k)
        elif face == "shock":
            circle(d, cx_, cy_, 26 * k, WHITE)
            circle(d, cx_ + ex * 0.3, cy_, 12 * k, DARK)
        else:
            ellipse(d, cx_, cy_, 16 * k, 21 * k, DARK)
            circle(d, cx_ + 5 * k, cy_ - 7 * k, 6 * k, WHITE)
        # brows
        if face in ("worry", "shock"):
            line(d, [(cx_ - 22 * k, cy_ - 40 * k - s * 0 * k), (cx_ + 22 * k, cy_ - 50 * k if s < 0 else cy_ - 40 * k)]
                 if s < 0 else [(cx_ - 22 * k, cy_ - 50 * k), (cx_ + 22 * k, cy_ - 40 * k)], shade(skin, 0.55), 7 * k)
        else:
            line(d, [(cx_ - 20 * k, cy_ - 44 * k), (cx_ + 20 * k, cy_ - 46 * k)], shade(skin, 0.55), 7 * k)
    # cheeks
    for s in (-1, 1):
        circle(d, hx + s * 92 * k + ex, hy + 80 * k, 20 * k, mix(skin, RED, 0.28))
    mx, my = hx + ex, hy + 100 * k
    if face == "smile":
        poly(d, [(mx - 40 * k, my - 6 * k)] + [(mx + math.cos(math.radians(a)) * 40 * k, my - 6 * k + math.sin(math.radians(a)) * 30 * k)
                                             for a in range(0, 181, 15)], (150, 60, 60))
    elif face == "shock":
        ellipse(d, mx, my + 6 * k, 20 * k, 26 * k, (120, 40, 40))
    elif face == "worry":
        line(d, [(mx - 30 * k, my + 10 * k), (mx, my - 2 * k), (mx + 30 * k, my + 10 * k)], (140, 70, 60), 7 * k)
    else:
        line(d, [(mx - 26 * k, my), (mx + 26 * k, my + 2 * k)], (140, 70, 60), 7 * k)
    rnd = random.Random(7)
    for i in range(bumps):  # red bite bumps on the face
        bx = hx + rnd.uniform(-110, 110) * k
        by = hy + rnd.uniform(-10, 120) * k
        circle(d, bx, by, 15 * k, (232, 110, 100))
        circle(d, bx - 3 * k, by - 3 * k, 6 * k, (245, 150, 140))
    if welts_on:  # the sting marks stay on his left cheek all reel
        for seg in welt_segs(hx, hy, r):
            line(d, seg, (236, 96, 96), 8 * k)
    return hx, hy, r


def welt_segs(hx, hy, r):
    return [[(hx + (-0.71 + 0.133 * i) * r, hy + (0.47 + 0.12 * i) * r),
             (hx + (-0.356 + 0.133 * i) * r, hy + (0.40 + 0.12 * i) * r)] for i in range(3)]


def mosquito(d, x, y, k=1.0, t=0.0, flip=False, female=True, eggs=0, body=(64, 66, 78)):
    s = -1 if flip else 1
    flap = math.sin(t * 70) * 0.5 + 0.5
    ellipse(d, x - 18 * k * s, y - 40 * k, 62 * k, (16 + 14 * flap) * k, (205, 228, 240), rot=s * (-0.55 - 0.35 * flap))
    ellipse(d, x - 6 * k * s, y - 34 * k, 52 * k, (12 + 12 * flap) * k, (228, 242, 250), rot=s * (-0.25 - 0.3 * flap))
    for i in range(3):
        bx = x + (i - 1) * 18 * k
        line(d, [(bx, y + 8 * k), (bx + (i - 1) * 34 * k, y + 46 * k), (bx + (i - 1) * 54 * k, y + 84 * k)], body, 4 * k)
    ellipse(d, x - 44 * k * s, y + 6 * k, 50 * k, 15 * k, body, rot=s * 0.18)
    for i in range(4):
        line(d, [(x - (22 + i * 17) * k * s, y - 4 * k), (x - (24 + i * 17) * k * s, y + 18 * k)], (190, 192, 200), 4 * k)
    for i in range(eggs):
        ellipse(d, x - (26 + i * 15) * k * s, y + 8 * k, 7 * k, 9 * k, (255, 248, 220))
    circle(d, x + 4 * k * s, y - 2 * k, 18 * k, shade(body, 0.9))
    circle(d, x + 26 * k * s, y - 6 * k, 12 * k, shade(body, 0.8))
    circle(d, x + 29 * k * s, y - 9 * k, 4 * k, (230, 80, 70))
    line(d, [(x + 34 * k * s, y - 2 * k), (x + 78 * k * s, y + 14 * k)], shade(body, 0.8), 4 * k)
    if not female:
        for j in (-1, 1):
            line(d, [(x + 32 * k * s, y - 8 * k), (x + 60 * k * s, y - 8 * k + j * 16 * k)], shade(body, 0.8), 3 * k)


def swarm(d, cx, cy, n, t, rad=220, k=0.7, seed=1, appear=None, lt=0.0):
    rnd = random.Random(seed)
    for i in range(n):
        a0 = rnd.uniform(0, 2 * math.pi)
        sp = rnd.uniform(0.9, 1.6) * (1 if i % 2 else -1)
        rr = rad * rnd.uniform(0.6, 1.1)
        a = a0 + t * sp
        x = cx + math.cos(a) * rr
        y = cy + math.sin(a) * rr * 0.6 + math.sin(t * 3 + i) * 14
        kk = k
        if appear is not None:
            kk = k * pop(lt, appear + i * 0.06)
            if kk <= 0:
                continue
        mosquito(d, x, y, kk, t + i, flip=math.cos(a) * sp > 0)


# ----------------------------------------------------------------- backgrounds
def bg_dusk(img, d, lt):
    vgrad(img, (252, 168, 108), (122, 84, 160), 0, 1300)
    circle(d, 760, 900, 150, (255, 214, 140))
    poly(d, [(-400, 1180), (1480, 1180), (1480, 2600), (-400, 2600)], (82, 150, 92))
    for i in range(-3, 14):  # fence
        x = i * 110
        poly(d, [(x, 1200), (x + 80, 1200), (x + 80, 980), (x + 40, 940), (x, 980)], (196, 140, 96))
    rrect(d, -400, 1020, 1480, 1050, 8, (170, 118, 78))
    for i in range(12):  # string lights
        x = -100 + i * 120
        y = 600 + math.sin(i * 0.9) * 30
        circle(d, x, y, 14, (255, 230, 140) if (i + int(lt * 3)) % 3 else (255, 250, 210))


def bg_navy(img, d, lt, cx=540, cy=900):
    img.paste(NAVY, (0, 0, OW * SS, OH * SS))
    rays(d, cx, cy, NAVY2, spin=lt * 0.05)


def bg_sun(img, d, lt, c0=(255, 222, 150), c1=(250, 180, 110), cx=540, cy=1000):
    img.paste(c1, (0, 0, OW * SS, OH * SS))
    rays(d, cx, cy, c0, spin=lt * 0.06)


# ----------------------------------------------------------------- scenes
# each: (img, d, lt, D, wt) -> camera focus (cx, cy).  wt = local start time of each word in the line.
def w(wt, i):
    return wt[min(i, len(wt) - 1)] if wt else 0.0


def sc_hook(img, d, lt, D, wt):
    t_cut = w(wt, 5)  # "and never your friend?" -> hard cut to the two-shot
    bg_dusk(img, d, lt)
    if lt < t_cut - 0.04:
        Cam.cx, Cam.cy = 540, 1150
        person(d, 540, 2000, 1.55, face="worry", look=0.3, bumps=2, bob=math.sin(lt * 8) * 4)
        swarm(d, 540, 1150, 7, lt * 1.6, rad=420, k=1.1, seed=3)
        return "close"
    person(d, 300, 1900, 1.0, face="worry", bumps=3, look=0.2)
    person(d, 790, 1900, 1.0, face="smile", hat=False, shirt=GRN, hair=BROWN, skin=(200, 150, 110), look=-0.4)
    swarm(d, 300, 1300, 8, lt * 1.5, rad=260, k=0.8, seed=5)
    return "two"


def sc_calling(img, d, lt, D, wt):
    bg_navy(img, d, lt, 540, 1150)
    for i in range(4):  # signal rings off the skin
        u = ((lt * 0.8) + i * 0.25) % 1.0
        r = 200 + u * 700
        c = mix(YEL, NAVY, u)
        for a in range(0, 360, 4):
            a0, a1 = math.radians(a), math.radians(a + 2)
            line(d, [(540 + math.cos(a0) * r, 1150 + math.sin(a0) * r), (540 + math.cos(a1) * r, 1150 + math.sin(a1) * r)], c, 10)
    person(d, 540, 1800, 1.25, face="worry", bumps=4 if lt > w(wt, 0) else 2)
    k = pop(lt, w(wt, 6))
    swarm(d, 540, 1050, 6, lt * 1.4, rad=480, k=0.9, seed=9, appear=w(wt, 7), lt=lt)
    chip(d, 540, 640, "YOUR SKIN", 52, k=pop(lt, w(wt, 4)))
    return 540, 1150


def sc_breath(img, d, lt, D, wt):
    t_cut = w(wt, 5)  # "Every time you breathe out..." -> trail shot
    if lt < t_cut - 0.04:
        bg_sun(img, d, lt)
        person(d, 540, 1900, 1.35, face="calm", look=0.2)
        mosquito(d, 540 + 260 + math.sin(lt * 3) * 20, 900, 1.6, lt, flip=True)
        for i in range(3):  # sniff lines near the mosquito
            k = pop(lt, w(wt, 2) + i * 0.08)
            if k:
                line(d, [(640 - i * 40, 860 + i * 30), (600 - i * 40, 870 + i * 30)], WHITE, 10 * k)
        return 540, 1150
    bg_navy(img, d, lt, 200, 1300)
    person(d, 320, 1950, 0.9, face="calm", look=0.6)
    tb = w(wt, 9)  # "trail"
    for i in range(9):  # CO2 puffs drifting right
        u = (lt * 0.25 + i / 9) % 1.0
        x = 380 + u * 640
        y = 1330 - u * 260 + math.sin(u * 9 + i) * 30
        r = 34 + u * 40
        k = pop(lt, t_cut + i * 0.07)
        if k:
            circle(d, x, y, r * k, mix((170, 200, 220), NAVY, u * 0.6))
    chip(d, 640, 1080, "CO\u2082", 64, bg=BLUE, k=pop(lt, w(wt, 15)))
    mx = 980 - ease((lt - w(wt, 19)) / 1.8) * 260
    mosquito(d, mx, 1000 + math.sin(lt * 4) * 16, 1.1, lt, flip=True)
    k = pop(lt, w(wt, 21))
    if k:
        line(d, [(380, 820), (960, 820)], WHITE, 6 * k)
        for s, xx in ((1, 380), (-1, 960)):
            poly(d, [(xx, 820), (xx + s * 34, 800), (xx + s * 34, 840)], WHITE)
        chip(d, 670, 900, "METRES AWAY", 44, fg=NAVY, bg=WHITE, k=k)
    return 540, 1250


def sc_heat(img, d, lt, D, wt):
    img.paste((60, 30, 90), (0, 0, OW * SS, OH * SS))
    rays(d, 540, 1150, (76, 40, 110), spin=lt * 0.05)
    k = ease((lt - w(wt, 3)) / 0.5)
    for i in range(5, 0, -1):  # thermal glow halo
        circle(d, 540, 1330, (180 + i * 70) * (0.6 + 0.4 * k), mix((80, 30, 100), (250, 120, 50), (1 - i / 6) * k))
    person(d, 540, 1900, 1.2, face="calm", skin=mix(SKIN, (255, 150, 60), k * 0.6), shirt=mix(YEL, (255, 90, 40), k * 0.5))
    for i in range(4):  # heat waves
        x0 = 300 + i * 160
        pts = [(x0 + math.sin((lt * 4) + j * 0.7 + i) * 18, 860 - j * 40) for j in range(9)]
        if k > 0.2:
            line(d, pts, (255, 190, 120), 9)
    mosquito(d, 860 + math.sin(lt * 5) * 10, 760 + math.cos(lt * 4) * 10, 1.3, lt, flip=True)
    chip(d, 540, 680, "BODY HEAT", 54, bg=ORANGE, k=pop(lt, w(wt, 5)))
    return 540, 1150


def sc_land(img, d, lt, D, wt):
    vgrad(img, (255, 236, 214), (250, 214, 186), 0, H)
    poly(d, [(-300, 1300), (1400, 1250), (1400, 2600), (-300, 2600)], SKIN)  # skin surface, macro
    rnd = random.Random(4)
    for i in range(40):
        circle(d, rnd.uniform(-100, 1180), rnd.uniform(1330, 1950), rnd.uniform(5, 10), SKIN_D)
    for i in range(14):  # hairs
        x = rnd.uniform(0, 1080)
        y = rnd.uniform(1300, 1900)
        line(d, [(x, y), (x + 20, y - 70)], shade(SKIN_D, 0.85), 5)
    tl_ = w(wt, 2)  # "land"
    u = ease((lt - 0.0) / max(0.3, tl_ + 0.3))
    y = 500 + u * 680
    mosquito(d, 540, y, 3.0, lt if u < 1 else lt * 0.15, flip=True)
    k = pop(lt, w(wt, 4))  # "taste"
    if k:
        for i in range(6):
            a = math.radians(200 + i * 28)
            line(d, [(780 + math.cos(a) * 60, 1270 + math.sin(a) * 60), (780 + math.cos(a) * (60 + 50 * k), 1270 + math.sin(a) * (60 + 50 * k))], RED, 9)
        chip(d, 540, 760, "SKIN CHECK", 56, k=k)
    return 540, 1150


def lab_box(d, x, y, lt, lean=0.0, n=8, wt0=0.0):
    rrect(d, x - 330, y - 230, x + 330, y + 230, 30, (196, 226, 240))
    rrect(d, x - 310, y - 210, x + 310, y + 210, 24, (226, 242, 250))
    for s, lab in ((-1, "A"), (1, "B")):
        rrect(d, x + s * 250 - 50, y - 120, x + s * 250 + 50, y + 120, 20, (160, 200, 220))
        chip(d, x + s * 250, y - 170, lab, 40, bg=DARK)
        # nylon sock in each port
        poly(d, [(x + s * 250 - 30, y - 70), (x + s * 250 + 30, y - 70), (x + s * 250 + 26, y + 60),
                 (x + s * 250 + 50, y + 90), (x + s * 250 - 10, y + 96), (x + s * 250 - 30, y + 60)], (236, 210, 196))
    rnd = random.Random(2)
    for i in range(n):
        bx = rnd.uniform(-180, 180)
        by = rnd.uniform(-140, 140)
        tx = -200 + rnd.uniform(-40, 40)
        u = lean * rnd.uniform(0.7, 1.0)
        mosquito(d, x + bx + (tx - bx) * u + math.sin(lt * 5 + i) * 10, y + by + math.cos(lt * 4 + i) * 10, 0.45, lt + i,
                 flip=(tx - bx) < 0)


def sc_lab(img, d, lt, D, wt):
    vgrad(img, (214, 238, 250), (170, 214, 236), 0, H)
    poly(d, [(-300, 1500), (1400, 1500), (1400, 2600), (-300, 2600)], (120, 150, 175))
    rrect(d, -300, 1480, 1400, 1530, 10, (150, 180, 205))
    # scientist: grey hair, lab coat, glasses (own character)
    hx, hy, r = person(d, 250, 1520, 0.85, face="calm", hat=False, shirt=WHITE, hair=(200, 200, 206), look=0.8)
    for s in (-1, 1):
        cx_ = hx + s * 52 * 0.85 + 0.8 * 16 * 0.85
        X, Y = T(cx_, hy + 36 * 0.85)
        R = S(30 * 0.85)
        d.ellipse([X - R, Y - R, X + R, Y + R], outline=DARK, width=int(S(6)))
    lab_box(d, 680, 1250, lt, lean=ease((lt - w(wt, 8)) / 1.2), n=9)
    chip(d, 540, 760, "ROCKEFELLER UNIVERSITY", 46, bg=DARK, k=pop(lt, w(wt, 2)))
    chip(d, 540, 880, "DENGUE MOSQUITOES", 40, fg=DARK, bg=YEL, k=pop(lt, w(wt, 6)))
    return 540, 1150


def molecule(d, x, y, k, lt, i):
    pts = [(x + math.cos(j * 1.05 + i) * 36 * k * (1 + (j % 2) * 0.2), y + math.sin(j * 1.05 + i) * 36 * k) for j in range(5)]
    line(d, pts, (240, 240, 250), 6 * k)
    for j, (px, py) in enumerate(pts):
        circle(d, px, py, (11 if j % 2 else 9) * k, (250, 90, 80) if j == 4 else (230, 232, 240))


def sc_acids(img, d, lt, D, wt):
    bg_navy(img, d, lt, 540, 1300)
    circle(d, 540, 1300, 520, (46, 60, 92))
    circle(d, 540, 1300, 480, SKIN)
    rnd = random.Random(11)
    for i in range(22):
        circle(d, 540 + rnd.uniform(-380, 380), 1300 + rnd.uniform(-380, 380), rnd.uniform(6, 12), SKIN_D)
    t_b = w(wt, 17)  # "bacteria"
    for i in range(7):
        a = i * 0.9
        bx, by = 540 + math.cos(a) * 260, 1360 + math.sin(a) * 200
        k = pop(lt, t_b + i * 0.05)
        if k:
            ellipse(d, bx + math.sin(lt * 3 + i) * 8, by, 46 * k, 26 * k, GRN if i % 2 else PURPLE, rot=a)
            for s in (-1, 1):
                circle(d, bx + s * 14 * k, by - 4 * k, 5 * k, WHITE)
    t_a = w(wt, 5)  # "fatty acids"
    for i in range(6):
        u = ((lt - t_a) * 0.35 + i / 6) % 1.0 if lt > t_a else 0
        k = pop(lt, t_a + i * 0.08)
        if k:
            molecule(d, 380 + i * 64, 1250 - u * 520, k, lt, i)
    for i in range(5):  # skin oil droplets on "oil"
        k = pop(lt, w(wt, 14) + i * 0.06)
        if k:
            ox, oy = 300 + i * 120, 1560 + (i % 2) * 40
            poly(d, [(ox, oy - 40 * k)] + [(ox + math.cos(math.radians(a_)) * 24 * k, oy + math.sin(math.radians(a_)) * 24 * k)
                                          for a_ in range(-30, 211, 15)], YEL)
    chip(d, 540, 770, "CARBOXYLIC ACIDS", 52, k=pop(lt, w(wt, 8)))
    return 540, 1200


def sc_x100(img, d, lt, D, wt):
    bg_sun(img, d, lt, (255, 234, 190), (252, 206, 150), 540, 1400)
    base = 1700
    hl = 620 * ease((lt - w(wt, 4)) / 0.9)
    rrect(d, 170, base - 60, 450, base, 16, BLUE)
    rrect(d, 630, base - max(60, hl), 910, base, 16, RED)
    person(d, 310, base + 380, 0.55, face="smile", hat=False, shirt=GRN, hair=BROWN, skin=(200, 150, 110))
    person(d, 770, base + 380, 0.55, face="worry", bumps=3)
    mosquito(d, 310, base - 130, 0.8, lt, flip=True)
    swarm(d, 770, base - max(60, hl) - 130, 10, lt * 1.4, rad=200, k=0.55, seed=8, appear=w(wt, 4), lt=lt)
    chip(d, 770, base - max(60, hl) - 260, "\u00d7 100+", 74, k=pop(lt, w(wt, 6)))
    chip(d, 310, base - 260, "LOWEST", 36, fg=DARK, bg=WHITE, k=pop(lt, w(wt, 12)))
    chip(d, 770, base + 70, "TOP", 36, fg=DARK, bg=WHITE, k=pop(lt, w(wt, 1)))
    return 540, 1250


def sc_years(img, d, lt, D, wt):
    bg_navy(img, d, lt, 540, 1100)
    rrect(d, 290, 760, 790, 1300, 40, shade(WHITE, 0.82))
    rrect(d, 290, 740, 790, 1280, 40, WHITE)
    rrect(d, 290, 740, 790, 880, 40, RED)
    rrect(d, 290, 830, 790, 880, 0, RED)
    for s in (-1, 1):
        rrect(d, 540 + s * 140 - 14, 700, 540 + s * 140 + 14, 790, 12, GREY)
    n = "LATER"
    f = font(120 * Cam.z)
    X, Y = T(540, 1080)
    txt = n
    bb = d.textbbox((0, 0), txt, font=f)
    d.text((X - (bb[2] - bb[0]) / 2 - bb[0], Y - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=DARK)
    u = (lt * 2) % 1.0  # a page flips over every half second: time passing
    if u < 0.5:
        rrect(d, 290, 880, 790, 880 + 400 * (1 - u * 2), 20, (236, 236, 240))
    chip(d, 540, 810, "YEARS", 46, bg=RED)
    person(d, 540, 2050, 0.75, face="worry", bumps=4)
    swarm(d, 540, 1500, 9, lt * 1.5, rad=260, k=0.6, seed=12)
    chip(d, 540, 1390, "YEARS LATER: SAME", 50, fg=DARK, bg=YEL, k=pop(lt, w(wt, 2)))
    return 540, 1150


def shirt_icon(d, x, y, c, k):
    if k <= 0:
        return
    s = 1.0 * k
    poly(d, [(x - 120 * s, y - 100 * s), (x - 40 * s, y - 130 * s), (x + 40 * s, y - 130 * s), (x + 120 * s, y - 100 * s),
             (x + 160 * s, y - 30 * s), (x + 100 * s, y - 5 * s), (x + 90 * s, y + 130 * s), (x - 90 * s, y + 130 * s),
             (x - 100 * s, y - 5 * s), (x - 160 * s, y - 30 * s)], c if c != WHITE else (244, 244, 248))
    ellipse(d, x, y - 128 * s, 40 * s, 16 * s, shade(c, 0.7) if c != WHITE else (210, 210, 216))


def sc_colours(img, d, lt, D, wt):
    t_cut = w(wt, 4)  # after "Your clothes matter too." -> the colour board
    vgrad(img, (236, 244, 250), (210, 226, 238), 0, H)
    if lt < t_cut - 0.04:
        rrect(d, 140, 700, 940, 1700, 40, (200, 214, 226))
        for i, c in enumerate((RED, GRN, DARK, BLUE)):  # wardrobe rail
            shirt_icon(d, 270 + i * 180, 1100, c, 0.7)
        line(d, [(170, 930), (910, 930)], GREY, 12)
        return 540, 1150
    if lt < w(wt, 12) - 0.04:  # "After they smell your breath": small Doug breathes, a mosquito turns to him
        person(d, 540, 1900, 0.8, face="calm")
        for i in range(6):
            u = (lt * 0.3 + i / 6) % 1.0
            circle(d, 540 + u * 380, 1500 - u * 420, 26 + u * 30, mix((170, 200, 220), (230, 238, 246), u))
        mosquito(d, 920 - ease((lt - w(wt, 9)) / 1.0) * 160, 1000, 1.2, lt, flip=True)
        chip(d, 540, 700, "THEY FLY TO", 44, bg=DARK, k=pop(lt, w(wt, 10)))
        return 540, 1150
    top = [(RED, "red", 12), (ORANGE, "orange", 13), (DARK, "black", 14), ((60, 210, 220), "cyan", 16)]
    bot = [(GRN, "green", 19), (BLUE, "blue", 20), (WHITE, "white", 22)]
    for i, (c, _n, wi) in enumerate(top):
        x = 195 + i * 230
        k = pop(lt, w(wt, wi))
        shirt_icon(d, x, 950, c, k * 0.72)
        if k:
            swarm(d, x, 880, 3, lt * 1.6, rad=120, k=0.4, seed=20 + i)
    for i, (c, _n, wi) in enumerate(bot):
        x = 220 + i * 320
        k = pop(lt, w(wt, wi) - 0.25)
        shirt_icon(d, x, 1500, c, k)
        if k and lt > w(wt, wi) + 0.05:
            line(d, [(x - 90, 1410), (x + 90, 1590)], RED, 18)
            line(d, [(x + 90, 1410), (x - 90, 1590)], RED, 18)
    chip(d, 540, 690, "THEY FLY TO", 44, bg=DARK, k=pop(lt, w(wt, 10)))
    chip(d, 540, 1240, "IGNORED", 44, fg=DARK, bg=WHITE, k=pop(lt, w(wt, 18)))
    return 540, 1150


def sc_female(img, d, lt, D, wt):
    bg_sun(img, d, lt, (255, 226, 226), (246, 186, 190), 540, 1100)
    mosquito(d, 560 + math.sin(lt * 3) * 14, 1080, 3.2, lt, flip=True, eggs=5 if lt > w(wt, 10) else 0)
    chip(d, 360, 760, "FEMALE", 54, k=pop(lt, w(wt, 2)))
    k = pop(lt, w(wt, 7))  # "blood"
    if k:
        x, y = 860, 1460
        poly(d, [(x, y - 120 * k)] + [(x + math.cos(math.radians(a)) * 70 * k, y + math.sin(math.radians(a)) * 70 * k)
                                     for a in range(-30, 211, 10)], RED)
        circle(d, x - 22 * k, y - 10 * k, 16 * k, (255, 140, 130))
    chip(d, 330, 1500, "EGGS", 50, fg=DARK, bg=CREAM, k=pop(lt, w(wt, 10)))
    return 540, 1150


def sc_magnet(img, d, lt, D, wt):
    bg_dusk(img, d, lt)
    person(d, 300, 1900, 1.0, face="worry", bumps=5)
    person(d, 790, 1900, 1.0, face="smile", hat=False, shirt=GRN, hair=BROWN, skin=(200, 150, 110), look=-0.3)
    swarm(d, 300, 1300, 10, lt * 1.6, rad=260, k=0.75, seed=31)
    chip(d, 300, 840, "MOSQUITO MAGNET", 46, k=pop(lt, w(wt, 5)))
    k = ease((lt - w(wt, 14)) / 0.4)  # "skin": Doug glows
    if k:
        for i in range(3):
            r = 200 + i * 60 + (lt * 120) % 60
            for a in range(0, 360, 6):
                a0, a1 = math.radians(a), math.radians(a + 3)
                line(d, [(300 + math.cos(a0) * r, 1530 + math.sin(a0) * r), (300 + math.cos(a1) * r, 1530 + math.sin(a1) * r)],
                     (255, 236, 150), 7 * k)
    return 540, 1200


def sc_hide(img, d, lt, D, wt):
    vgrad(img, (236, 244, 250), (206, 224, 236), 0, H)
    rays(d, 540, 1150, (226, 236, 246), spin=lt * 0.05)
    white = lt > w(wt, 0) - 0.04
    shirt = (246, 246, 250) if white else YEL
    if lt > w(wt, 2):
        shirt = GRN if int((lt - w(wt, 2)) * 1.2) % 2 else (246, 246, 250)
    person(d, 540, 1900, 1.2, face="smile" if lt > w(wt, 5) else "calm", shirt=shirt)
    u = ease((lt - w(wt, 4)) / 0.8)
    rnd = random.Random(41)
    for i in range(7):
        a0 = rnd.uniform(0, 2 * math.pi)
        x = 540 + math.cos(a0 + lt) * 300 + (1 if i % 2 else -1) * u * 800
        y = 1150 + math.sin(a0 + lt) * 200 - u * 500
        mosquito(d, x, y, 0.8, lt + i, flip=(i % 2 == 0))
    chip(d, 540, 760, "HARDER TO SPOT", 50, fg=DARK, bg=WHITE, k=pop(lt, w(wt, 6)))
    return 540, 1150


def sc_send(img, d, lt, D, wt):
    bg_sun(img, d, lt, (255, 230, 170), (250, 196, 120), 540, 1000)
    person(d, 540, 2250, 1.1, face="smile", look=0.0)
    rrect(d, 330, 700, 750, 1560, 60, DARK)  # phone, own design
    rrect(d, 350, 720, 730, 1540, 48, CREAM)
    f = font(40 * Cam.z)
    X, Y = T(540, 790)
    d.text((X, Y), "Share", font=f, fill=DARK, anchor="mm")
    names = [("YOUR FRIEND", GRN), ("MUM", BLUE), ("GROUP CHAT", PURPLE)]
    for i, (n, c) in enumerate(names):
        y = 900 + i * 150
        circle(d, 430, y, 46, c)
        X, Y = T(500, y)
        d.text((X, Y), n, font=font(34 * Cam.z), fill=DARK, anchor="lm")
    k = pop(lt, w(wt, 4))  # "friend": the friend's row lights up
    if k:
        rrect(d, 370, 840, 710, 960, 30, mix(CREAM, GRN, 0.25 * k))
        circle(d, 430, 900, 46, GRN)
        X, Y = T(500, 900)
        d.text((X, Y), "YOUR FRIEND", font=font(34 * Cam.z), fill=DARK, anchor="lm")
    mosquito(d, 860 + math.sin(lt * 4) * 20, 640, 1.0, lt, flip=True)
    return 540, 1150


SCENES = {"hook": sc_hook, "calling": sc_calling, "breath": sc_breath, "heat": sc_heat, "land": sc_land,
          "lab": sc_lab, "acids": sc_acids, "x100": sc_x100, "years": sc_years, "colours": sc_colours,
          "female": sc_female, "magnet": sc_magnet, "hide": sc_hide, "send": sc_send}

# ----------------------------------------------------------------- captions (word by word, top pill)
KEY = set()
COLLIDE = []
DOUG = [False]   # set by person() when Doug (the cap) is drawn in this frame
DOUG_SEEN = {}   # line index -> [frames with Doug, frames sampled]


def caption(img, words, t):
    """words: [{w, s, e}] for the current line. Shows a chunk of up to 3 words; spoken words white,
    the next ones dim; keywords sit on a red chip."""
    if not words:
        return
    chunks, cur = [], []
    for x in words:
        cur.append(x)
        if len(cur) == 3 or x["w"].endswith((".", ",", "?", "!")):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    ch = chunks[0]
    for c in chunks:
        if t >= c[0]["s"] - 0.05:
            ch = c
    d = ImageDraw.Draw(img)
    u = SS * CAP_K   # caption sizes are output pixels (a 16:9 episode uses a smaller pill at the top)
    f = ImageFont.truetype(FONT, int(62 * u))
    gap = 18 * u
    ws = [d.textlength(x["w"], font=f) for x in ch]
    total = sum(ws) + gap * (len(ws) - 1)
    pad = 30 * u
    y = CAP_Y * SS
    x0 = (OW * SS - total) / 2
    box = (int(x0 - pad), int(y - 22 * u), int(x0 + total + pad), int(y + 82 * u))
    for c in CHIPS:  # a chip under the caption pill is a layout bug
        if c[0] < box[2] and c[2] > box[0] and c[1] < box[3] and c[3] > box[1]:
            COLLIDE.append((round(t, 2), c[4]))
    region = img.crop(box)
    # darker pill so unspoken words read (panel 2026-12-24: "grey on grey")
    img.paste(Image.blend(region, Image.new("RGB", region.size, (24, 24, 30)), 0.84), box[:2])
    x = x0
    for xw, wd in zip(ch, ws):
        spoken = t >= xw["s"] - 0.02
        key = re.sub(r"[^a-z0-9]", "", xw["w"].lower()) in KEY
        if key and spoken:
            d.rounded_rectangle([x - 10 * u, y - 10 * u, x + wd + 10 * u, y + 74 * u], radius=14 * u, fill=RED)
        d.text((x, y), xw["w"], font=f, fill=WHITE if spoken else (170, 174, 186))
        x += wd + gap


# ----------------------------------------------------------------- timeline + frames
TL = None
PLAN = None


HITS = []
FLASHED = set()


def hit_times(tl, plan):
    return [ln["words"][min(wi, len(ln["words"]) - 1)]["s"] for ln, pl in zip(tl["lines"], plan["lines"])
            for wi in pl.get("hits", [])]


class _Here:
    """This module's globals as attributes (SCENES, PLAN, person, chip, Cam...)."""

    def __getattr__(self, k):
        return globals()[k]


def _init(tl, plan):
    global TL, PLAN, KEY, HITS
    TL, PLAN = tl, plan
    HITS = hit_times(tl, plan)
    KEY = {k.lower() for k in plan.get("keywords", [])}
    mod = plan.get("scenes_module")  # per-reel scenes: shorts_wf/<module>.py with register(M) adding to M.SCENES
    if mod:
        import importlib
        sys.path.insert(0, str(HERE))
        # the automated kit gets a view of THIS module's globals: in a Windows pool worker sys.modules[__name__] was
        # not the module whose PLAN _init had just set (2026-12-26), so the kit drew with an empty plan
        importlib.import_module(mod).register(_Here() if mod == "wfkit" else sys.modules[__name__])


def shot_bounds(i):
    lines = TL["lines"]
    s0 = 0.0 if i == 0 else lines[i]["start"] - 0.05
    s1 = lines[i + 1]["start"] - 0.05 if i + 1 < len(lines) else TL["total"]
    return s0, s1


def frame(n):
    t = n / FPS
    lines = TL["lines"]
    i = 0
    for j in range(len(lines)):
        if t >= shot_bounds(j)[0]:
            i = j
    s0, s1 = shot_bounds(i)
    lt = t - s0
    ln = lines[i]
    wt = [x["s"] - s0 for x in ln["words"]]
    img = Image.new("RGB", (OW * SS, OH * SS), WHITE)
    d = ImageDraw.Draw(img)
    CHIPS.clear()
    Cam.z, (Cam.cx, Cam.cy) = ZB, CAM0
    fn = SCENES[PLAN["lines"][i]["scene"]]
    # draw once to learn the focus/sub-shot, then push in toward it (slow, linear, 1.00 -> 1.07 per sub-shot)
    probe = fn(Image.new("RGB", (8, 8)), ImageDraw.Draw(Image.new("RGB", (8, 8))), lt, s1 - s0, wt)
    sub0 = 0.0
    for cut_word in PLAN["lines"][i].get("cuts", []):
        if lt >= wt[min(cut_word, len(wt) - 1)] - 0.04:
            sub0 = wt[min(cut_word, len(wt) - 1)] - 0.04
    Cam.z = ZB * (1.0 + 0.07 * min(1.0, (lt - sub0) / 4.0))
    if isinstance(probe, tuple):
        Cam.cx, Cam.cy = probe
    elif probe == "close":
        Cam.cx, Cam.cy = W / 2, CAM0[1] + 190
    CHIPS.clear()
    DOUG[0] = False
    fn(img, d, lt, s1 - s0, wt)
    pl = PLAN["lines"][i]
    if not DOUG[0] and PLAN.get("doug_always", True):
        # Bryce, 2026-12-24: Doug stays in danger through every reel. Shots without him get him reacting
        # in the bottom-left corner (face from the line's "react", shock on its "hits" words).
        face = pl.get("react", "worry")
        for h in pl.get("hits", []):
            if 0 <= lt - wt[min(h, len(wt) - 1)] < 0.8:
                face = "shock"
        # panel 2026-12-24: the 0.52 corner Doug "reads as a sticker"; now 0.8 (head about 22% of the width)
        # and he jumps up on a hit
        jump = 0.0
        for h in pl.get("hits", []):
            dh = lt - wt[min(h, len(wt) - 1)]
            if 0 <= dh < 0.5:
                jump = 60 * math.sin(math.pi * dh / 0.5)
        keep = (Cam.z, Cam.cx, Cam.cy)  # screen-fixed: camera moves and punches must not push him off frame
        Cam.z, Cam.cx, Cam.cy = 1.0, W / 2, H / 2
        if PLAN.get("direction")=="field":
            import field
            k=.8*CORNER_K
            x=215*CORNER_K
            y=H-288*k-jump
            rrect(d,x-177*k,y+114*k,x+177*k,H+180,57*k,YEL)
            field.head(sys.modules[__name__] if __name__=="wf" else _Here(),d,x,y,k,face,
                       .74*field.ramp(lt/.4),(.83,-.7),4*math.sin(lt*3),1.22<lt<1.32,lt)
        else:
            person(d, 215 * CORNER_K, 1990, 0.8 * CORNER_K, face=face, bob=math.sin(lt * 5) * 5 + jump)
        Cam.z, Cam.cx, Cam.cy = keep
    seen = DOUG_SEEN.setdefault(i, [0, 0])
    seen[0] += DOUG[0]
    seen[1] += 1
    if not PLAN.get("cinema") and PLAN.get("direction")=="field" and i+1<len(lines) and s1-t<.56:
        current, following = [row["scene"] for row in PLAN["source"]["lines"][i:i+2]]
        if (current["set"]=="beach" and following["set"]=="ocean"
                and not CHIPS and s1-s0>1.1 and not PLAN["lines"][i].get("hits")):
            # The shoreline passes above the camera. Incoming actors start at the narration cue.
            import field, wfkit
            field.dive(sys.modules[__name__] if __name__=="wf" else _Here(),wfkit,img,t,s1,i)
    # hit punch (panel 2026-12-24: "no flash at the hits"): white flash 0.15 s + whole-frame shake 0.35 s
    for ht in HITS:
        dt = t - ht
        if 0 <= dt < 0.35:
            rnd = random.Random(int(t * FPS))
            amp = 22 * B * SS * (1 - dt / 0.35)
            sh = Image.new("RGB", img.size, WHITE)
            sh.paste(img, (int(rnd.uniform(-amp, amp)), int(rnd.uniform(-amp, amp))))
            img = sh
            if dt < 0.15:
                img = Image.blend(img, Image.new("RGB", img.size, WHITE), 0.8 * (1 - dt / 0.15))
            FLASHED.add(round(ht, 2))
    caption(img, ln["words"], t)
    return img.resize((OW, OH), Image.LANCZOS).tobytes()


# ----------------------------------------------------------------- voice + word times
def voice(dirp: Path):
    from studio.config import load_dotenv, load_config
    from studio import tts
    load_dotenv()
    plan = json.loads((dirp / "plan.json").read_text(encoding="utf-8"))
    b = dirp / "build"
    b.mkdir(exist_ok=True)
    v = load_config()["voice"]
    lead, gap = 0.05, 0.14
    pcm, t, lines = tts._silence(lead), lead, []
    for ln in plan["lines"]:
        a, real = tts.synthesize(ln["text"], v, b / "tts_cache")
        assert real, "no real voice (key missing)"
        dur = len(a) / 2 / tts.SAMPLE_RATE
        lines.append({"id": ln["id"], "text": ln["text"], "start": round(t, 3), "end": round(t + dur, 3)})
        pcm += a + tts._silence(gap)
        t += dur + gap
    pcm += tts._silence(0.3)
    with wave.open(str(b / "narration.wav"), "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(tts.SAMPLE_RATE); wv.writeframes(pcm)
    total = len(pcm) / 2 / tts.SAMPLE_RATE
    # word times: whisper words inside each line, matched by order; proportional fallback
    try:
        import numpy as np
        from faster_whisper import WhisperModel
        audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
        import scipy.signal as sg  # noqa: F401
    except Exception:
        audio = None
    hw = []
    if audio is not None:
        import numpy as np
        a16 = np.interp(np.arange(0, len(audio), 1.5), np.arange(len(audio)), audio).astype(np.float32)
        m = WhisperModel("small.en", device="cpu", compute_type="int8")
        segs, _ = m.transcribe(a16, word_timestamps=True)
        hw = [(x.start, x.end) for s in segs for x in s.words]
    for ln in lines:
        toks = ln["text"].split()
        inside = [x for x in hw if ln["start"] - 0.1 <= x[0] < ln["end"] + 0.05]
        if len(inside) == len(toks):
            ln["words"] = [{"w": tk, "s": round(max(ln["start"], a), 3), "e": round(e, 3)} for tk, (a, e) in zip(toks, inside)]
            ln["align"] = "whisper"
        else:
            L = sum(len(tk) + 2 for tk in toks)
            acc, ws = 0, []
            for tk in toks:
                s = ln["start"] + (ln["end"] - ln["start"]) * acc / L
                acc += len(tk) + 2
                ws.append({"w": tk, "s": round(s, 3), "e": round(ln["start"] + (ln["end"] - ln["start"]) * acc / L, 3)})
            ln["words"] = ws
            ln["align"] = f"proportional ({len(inside)} heard vs {len(toks)})"
    (b / "timeline.json").write_text(json.dumps({"total": total, "lines": lines}, indent=1), encoding="utf-8", newline="\n")
    n = sum(len(x["text"].split()) for x in lines)
    print(f"total {total:.1f}s, {n} words, {n / total:.2f} words/s;",
          sum(1 for x in lines if x["align"] == "whisper"), "of", len(lines), "lines whisper-aligned")


def loudness(f):
    o = subprocess.run(["ffmpeg", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r" I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])


def run(cmd):
    subprocess.run(cmd, check=True)


def pop_times(tl, plan):
    """Soft pop under every chip/element entrance: the word indexes listed per line in plan 'pops'."""
    out = []
    for ln, pl in zip(tl["lines"], plan["lines"]):
        for wi in pl.get("pops", []):
            out.append(ln["words"][min(wi, len(ln["words"]) - 1)]["s"])
    return out


def _render_sample(n):
    import tideframe
    before = tideframe.pastes
    result = frame(n)
    return result, tideframe.pastes != before


def render(dirp: Path, original=None):
    b = dirp / "build"
    tl = json.loads((b / "timeline.json").read_text(encoding="utf-8"))
    plan = json.loads((dirp / "plan.json").read_text(encoding="utf-8"))
    _init(tl, plan)
    vid = b / "video_noaudio.mp4"
    n = int(tl["total"] * FPS)
    if os.environ.get("WF_SOUND_ONLY") == "1" and vid.exists():   # local sound-mix fixes: keep the drawn frames
        _sound(b, tl, plan, vid)
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt",
                           "yuv420p", str(vid)], stdin=subprocess.PIPE)
    workers = int(os.environ.get("WF_RENDER_WORKERS", "0")) or None
    rig = os.environ.get("WF_TIDEFRAME")
    used = 0
    with Pool(processes=workers, initializer=_init, initargs=(tl, plan)) as p:
        for k, (fb, animated) in enumerate(p.imap(_render_sample, range(n), chunksize=8)):
            used += int(animated)
            ff.stdin.write(fb)
            if k % 600 == 0:
                print(f"frame {k}/{n}", flush=True)
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg encode failed")
    if original is None:
        _sound(b, tl, plan, vid)
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(original),
             "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-movflags", "+faststart", str(b / "final.mp4")])


    if rig:
        import tideframe
        tideframe.record(b, rig, used, n, OW, OH)


def _sound(b, tl, plan, vid):
    # sound: narration + soft pops (no whooshes, no music), compress, gain to -14 LUFS, limit
    # Native peaks direct acting and camera only. Never print stock effects into a native stem.
    native = bool(plan.get("cinema_foley"))
    if not native:
        popf = b / "pop.wav"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=880:d=0.09", "-af",
             "afade=t=in:d=0.005,afade=t=out:st=0.02:d=0.07,asetrate=48000*0.9,aresample=48000,volume=0.22", str(popf)])
        hitf = b / "hit.wav"
        # layered thud: a pure 120 Hz tone vanished on phone speakers (panel 2026-12-24: hit only 1-2 dB over the bed),
        # so 90/180/360 Hz partials plus a short noise crack, and the voice ducks under it
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
             "aevalsrc='0.55*sin(2*PI*90*t)*exp(-5*t)+0.45*sin(2*PI*180*t)*exp(-7*t)+0.35*sin(2*PI*360*t)*exp(-12*t)"
             "+0.5*(random(0)*2-1)*exp(-45*t)':d=0.6:s=48000", "-af", "afade=t=in:d=0.003,volume=1.0", str(hitf)])
    narration=b / "narration.wav"
    if plan.get("cinema_foley"):
        narration=b / "location.wav"
        run(["ffmpeg","-y","-loglevel","error","-i",str(b/"narration.wav"),"-i",str(b/"foley.wav"),
             "-filter_complex","[0:a]aresample=48000[v];[v][1:a]amix=inputs=2:duration=first:normalize=0",
             "-c:a","pcm_f32le",str(narration)])
    elif plan.get("direction")=="field":
        import field, wfkit
        field.atmosphere(b,tl,plan,wfkit.direct_poses(plan["source"]["lines"]))
        narration=b / "location.wav"
        run(["ffmpeg","-y","-loglevel","error","-i",str(b / "narration.wav"),"-i",str(b / "field.wav"),
             "-filter_complex","[0:a]aresample=48000[v];[v][1:a]amix=inputs=2:duration=first:normalize=0",
             "-c:a","pcm_f32le",str(narration)])
    hits = [] if native else hit_times(tl, plan)
    # the thud level adapts: a loud hook line or a music riser can sit within 6 dB of it (first automated WF build,
    # 2026-12-26: +4.4 dB at 1.9 s). Raise the thud by the shortfall and remix, at most 3 tries, at most +12 dB.
    hit_db = 0.0
    for attempt in range(3):
        pts = []
        if not native:
            hitf_g = b / "hit_g.wav"
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(hitf), "-af", f"volume={hit_db}dB", str(hitf_g)])
            pts = pop_times(tl, plan)
            inp = ["-i", str(narration)] + sum([["-i", str(popf)] for _ in pts], []) + sum([["-i", str(hitf_g)] for _ in hits], [])
        pts = pts + hits
        if pts:
            fc = ";".join(f"[{i + 1}:a]adelay={int(s * 1000)}|{int(s * 1000)}[p{i}]" for i, s in enumerate(pts))
            duck = "".join(f",volume=0.3:enable='between(t,{h - 0.02:.3f},{h + 0.4:.3f})'" for h in hits)
            fc += (f";[0:a]aresample=48000{duck}[n];{''.join(f'[p{i}]' for i in range(len(pts)))}amix=inputs={len(pts)}:normalize=0[ps];"
                   "[n][ps]amix=inputs=2:normalize=0:duration=first[a]")
            run(["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-filter_complex", fc, "-map", "[a]", str(b / "mix.wav")])
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(narration), "-ar", "48000", str(b / "mix.wav")])
        mus = plan.get("music")  # Bryce, 2026-12-25: "Yes, add music". The music team's bed, ducked under the voice stem
        if mus:
            import shutil
            shutil.copy(b / "mix.wav", b / "voice_fx.wav")  # voice + pops + hits stem, kept for music_mix_qa
            run([mus.get("python", "D:/AI-Video/MusicTeam/.venv/Scripts/python.exe"), "-I",
                 mus.get("duck", "Z:/Bryce-Brain/tools/music_duck.py"),
                 "--voice", str(b / "voice_fx.wav"), "--music", mus["bed"], "--phone-gap", str(mus.get("phone_gap", 20)),
                 "--out-music", str(b / "music_ducked.wav"), "--out-mix", str(b / "mix.wav"), "--lufs", "-20"])
        g = 15.0
        for _ in range(5):
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(b / "mix.wav"), "-af",
                 f"acompressor=threshold=-24dB:ratio=3:attack=5:release=80,volume={g}dB,"
                 "alimiter=limit=0.76:level=false:attack=2:release=40", "-ar", "48000", str(b / "master.wav")])
            I, _ = loudness(b / "master.wav")
            if abs(I + 14) < 0.4:
                break
            g += -14 - I
        if native:
            break
        # hit check: each hit must sit at least 6 dB over the 1 s before it in the master, else stop
        with wave.open(str(b / "master.wav")) as wv:
            sr, ch = wv.getframerate(), wv.getnchannels()
            import numpy as np
            a = np.frombuffer(wv.readframes(wv.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, ch).mean(1)
        bad, rms_rise = [], {}
        for h in hits:
            def rms(s0, s1):
                seg = a[max(0, int(s0 * sr)):int(s1 * sr)]
                return 20 * math.log10(float(np.sqrt((seg ** 2).mean())) + 1e-6)
            rise = rms(h, h + 0.2) - rms(h - 1.2, h - 0.2)
            rms_rise[h] = rise
            print(f"hit at {h:.2f}s: {rise:+.1f} dB over the second before")
            if rise < 6:
                bad.append(h)
        if not bad or hit_db >= 12:
            break
        short = max(6 - (rms_rise[h]) for h in bad)
        hit_db = min(12.0, hit_db + 2 * short + 1.0)   # the compressor and limiter give back about half of a raise
        print(f"raising the thud to {hit_db:+.1f} dB and remixing")
    if not native and bad:
        sys.exit(f"hit too quiet at {bad}: needs 6 dB over the bed")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(b / "master.wav"), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(b / "final.mp4")])
    I, pk = loudness(b / "final.mp4")
    print(f"final {b / 'final.mp4'}  {tl['total']:.1f}s  {I} LUFS  peak {pk} dBFS")


AID_WORDS = re.compile(r"\b(rinse|wash|vinegar|soak|hot water|ice|tentacles?|ambulance|emergency|tweezers|hospital)\b", re.I)


def first_aid_check(plan):
    """First-aid lines must follow the source's own step order (wf02 v1, v5 and v6 each broke it, 2026-12-24/25).
    plan "aid_source": {branch: {"url": ..., "steps": [verbatim source step, ...]}}; every line that names a
    first-aid action carries "aid": [[branch, step_number], ...]; within a branch the steps never go backwards."""
    bad = []
    src = plan.get("aid_source", {})
    last = {}
    for ln in plan["lines"]:
        tags = ln.get("aid")
        if "aid" not in ln:  # "aid": [] marks a line that names an action word but gives no first aid
            if AID_WORDS.search(ln["text"]):
                bad.append(f"untagged first-aid line: {ln['text'][:50]}")
            continue
        if not tags:
            continue
        for br, st in tags:
            if br not in src or not (1 <= st <= len(src[br].get("steps", []))):
                bad.append(f"{ln['id']}: no source step {br} {st}")
            elif st < last.get(br, 0):
                bad.append(f"{ln['id']}: {br} step {st} after step {last[br]}")
            else:
                last[br] = st
    # scope (wf02 v9 trust fail, 2026-12-25): a guideline covers only the waters or species its source names.
    # Every branch carries "scope" (verbatim from the source, e.g. "Bluebottles ... eastern coastline of Australia"),
    # and a first-aid line may not stretch a branch to the whole world.
    for br, v in src.items():
        if not v.get("scope"):
            bad.append(f"aid_source {br}: no 'scope' (quote where or which species this guideline covers)")
    # species (wf02 v10 trust fail, 2026-12-25): a region alone is not a scope; the first line of each branch must
    # say which jellyfish it is for. Branch "names": ["box jellyfish", ...]; branches for any sting set "names": [].
    for br, v in src.items():
        names = v.get("names")
        if names is None:
            bad.append(f"aid_source {br}: no 'names' (the species this guideline is for; [] only for any sting)")
            continue
        first = next((ln for ln in plan["lines"] if any(t[0] == br for t in ln.get("aid") or [])), None)
        if names and first and not any(n.lower() in first["text"].lower() for n in names):
            bad.append(f"{first['id']}: first {br} line names none of {names}")
    for ln in plan["lines"]:
        if ln.get("aid") and WORLD_WORDS.search(ln["text"]):
            bad.append(f"{ln['id']}: first-aid line claims a world-wide scope: {WORLD_WORDS.search(ln['text']).group(0)!r}")
        for txt in ln.get("tags_on_screen", []):
            if WORLD_WORDS.search(txt):
                bad.append(f"{ln['id']}: on-screen tag claims a world-wide scope: {txt!r}")
    return bad


WORLD_WORDS = re.compile(r"\b(everywhere( else)?|anywhere|wherever|always|all jellyfish|any jellyfish|every sting)\b", re.I)


def main():
    dirp = Path(sys.argv[1]).resolve()
    cmd = sys.argv[2]
    if cmd == "voice":
        voice(dirp)
    elif cmd == "preview":
        tl = json.loads((dirp / "build" / "timeline.json").read_text(encoding="utf-8"))
        plan = json.loads((dirp / "plan.json").read_text(encoding="utf-8"))
        _init(tl, plan)
        for s in sys.argv[3:]:
            Image.frombytes("RGB", (OW, OH), frame(int(float(s) * FPS))).save(dirp / "build" / f"prev_{s}.png")
    elif cmd == "check":
        tl = json.loads((dirp / "build" / "timeline.json").read_text(encoding="utf-8"))
        plan = json.loads((dirp / "plan.json").read_text(encoding="utf-8"))
        _init(tl, plan)
        visible_words = {}
        for n in range(0, int(tl["total"] * FPS), 15):
            frame(n)
            for chip_box in CHIPS:
                visible_words[chip_box[4]] = True
        if plan.get("cinema") in (7, 8, 9):
            (dirp / "build" / "visible.json").write_text(json.dumps(list(visible_words)), encoding="utf-8")
        bad = sorted(set(c[1] for c in COLLIDE))
        print("caption collisions:", len(COLLIDE), bad)
        peaks = sum(len(x.get("hits", [])) for x in plan["lines"])
        print("emotional peaks marked (plan 'hits'):", peaks)  # panel scored emotion 60 on wf01 and wf02 (2026-12-24)
        n = len(plan["lines"])
        on = [k for k in range(n) if DOUG_SEEN.get(k, [0, 1])[0] >= 0.6 * DOUG_SEEN.get(k, [0, 1])[1]]
        doug_ok = len(on) >= 0.8 * n and 0 in on and n - 1 in on  # Doug in danger through the reel (Bryce, 2026-12-24)
        print(f"Doug on screen in {len(on)} of {n} lines (needs 80%, first and last):", "ok" if doug_ok else "FAIL")
        for h in HITS:  # every hit must flash (panel 2026-12-24 saw no flash on wf02 v3)
            frame(int(math.ceil(h * FPS)))
        flash_ok = all(round(h, 2) in FLASHED for h in HITS)
        print(f"hits flashing: {len(FLASHED)} of {len(HITS)}", "ok" if flash_ok else "FAIL")
        # share bait fails the trust gate (wf02 v2 and v3 notes, v4 trust FAIL, 2026-12-25)
        bait = re.compile(r"\b(send this to|share this|tag (a|your|someone)|tag the|comment if|follow for)\b", re.I)
        baits = [x["text"] for x in plan["lines"] if bait.search(x["text"])]
        print("share-bait lines:", baits or "none", "FAIL" if baits else "ok")
        aid_bad = first_aid_check(plan)
        print("first-aid order:", aid_bad or "ok", "FAIL" if aid_bad else "")
        sys.exit(1 if COLLIDE or peaks < 1 or not doug_ok or not flash_ok or baits or aid_bad else 0)
    elif cmd == "picture-only":
        render(dirp, dirp.parent / "original.mp4")
    elif cmd == "render":
        render(dirp)


if __name__ == "__main__":
    main()
