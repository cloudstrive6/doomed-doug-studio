"""A2 Modern Pop Short renderer for Doomed Doug, drawn in code (no AI video).

Look: Doug as a beanie stick figure (red beanie, white round head, yellow shirt, black stick limbs),
a white tech studio with a tiled perspective floor, and flat colour scenes. 1080x1920, 60 fps.

Usage: py shorts_a2/a2pop.py shorts_a2/s01-botfly [--preview SECONDS...]
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SS = 1080, 1920, 60, 2
ROOT = Path(__file__).resolve().parents[1]
FONT = str(ROOT / "assets" / "fonts" / "Bangers-Regular.ttf")
FONT2 = str(ROOT / "assets" / "fonts" / "BowlbyOneSC-Regular.ttf")

INK = (24, 24, 28)
RED = (224, 53, 43)
RED_D = (176, 34, 30)
YEL = (250, 204, 46)
WHITE = (255, 255, 255)
SKIN = (243, 201, 165)
DERM = (232, 150, 146)
FAT = (247, 220, 140)
LARVA = (246, 236, 214)

KEYWORDS = {"mosquito", "botfly", "passenger", "eggs", "hatch", "larva", "skin", "spines", "backward",
            "weeks", "ten", "moves", "fly", "nursery", "disease", "warmth", "glues", "grows", "bump"}


# ----------------------------------------------------------------- camera + primitives
class Cam:
    z = 1.0
    cx = W / 2
    cy = H / 2
    dx = 0.0  # whip offset in output pixels


def T(x, y):
    return (((x - Cam.cx) * Cam.z + W / 2 + Cam.dx) * SS, ((y - Cam.cy) * Cam.z + H / 2) * SS)


def S(v):
    return v * Cam.z * SS


def poly(d, pts, fill=None, outline=INK, width=6):
    q = [T(*p) for p in pts]
    d.polygon(q, fill=fill)
    if outline and width:
        d.line(q + [q[0]], fill=outline, width=max(1, int(S(width))), joint="curve")


def line(d, pts, col=INK, width=9):
    q = [T(*p) for p in pts]
    w = max(1, int(S(width)))
    d.line(q, fill=col, width=w, joint="curve")
    r = w / 2
    for x, y in (q[0], q[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def circle(d, x, y, r, fill=None, outline=INK, width=6):
    X, Y = T(x, y)
    R = S(r)
    d.ellipse([X - R, Y - R, X + R, Y + R], fill=fill, outline=outline if width else None,
              width=max(1, int(S(width))) if width else 0)


def ellipse(d, x, y, rx, ry, fill=None, outline=INK, width=6, rot=0.0, n=40):
    pts = []
    c, s = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = 2 * math.pi * i / n
        px, py = rx * math.cos(a), ry * math.sin(a)
        pts.append((x + px * c - py * s, y + px * s + py * c))
    poly(d, pts, fill=fill, outline=outline, width=width)


def rrect(d, x0, y0, x1, y1, r, fill=None, outline=INK, width=6):
    a, b = T(x0, y0), T(x1, y1)
    d.rounded_rectangle([a, b], radius=S(r), fill=fill, outline=outline if width else None,
                        width=max(1, int(S(width))) if width else 0)


def vgrad(img, y0, y1, c0, c1):
    """Full-width vertical gradient in output-space y (not affected by camera zoom)."""
    d = ImageDraw.Draw(img)
    a, b = int(y0 * SS), int(y1 * SS)
    for y in range(a, b, 2):
        t = (y - a) / max(1, b - a)
        col = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        d.line([(0, y), (W * SS, y)], fill=col, width=2)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def font(size, path=FONT):
    return ImageFont.truetype(path, int(size * SS))


def label(d, x, y, text, size=70, fill=WHITE, bg=INK, pad=22, path=FONT2):
    """Pop label chip (camera-space position)."""
    f = font(size * Cam.z, path)
    X, Y = T(x, y)
    bb = d.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    p = S(pad)
    d.rounded_rectangle([X - w / 2 - p, Y - h / 2 - p, X + w / 2 + p, Y + h / 2 + p], radius=p, fill=bg,
                        outline=INK, width=int(S(5)))
    d.text((X - w / 2 - bb[0], Y - h / 2 - bb[1]), text, font=f, fill=fill)


# ----------------------------------------------------------------- characters
def doug(d, x, y, k=1.0, walk=None, arm_l=(200, 250), arm_r=(-20, 70), face="calm", look=0.0, lean=0.0,
         bob=0.0, hat=None, shirt=None):
    """Beanie stick figure. (x, y) = feet. Arm angles in degrees (0 = right, 90 = down)."""
    y = y - bob
    hip = (x + lean * 0.3 * k, y - 170 * k)
    neck = (x + lean * k, y - 330 * k)
    head = (neck[0] + lean * 0.2 * k, neck[1] - 78 * k)
    # legs
    if walk is not None:
        sw = math.sin(walk * 2 * math.pi) * 28
        legs = [(90 + sw, 90 + sw * 0.4), (90 - sw, 90 - sw * 0.4)]
    else:
        legs = [(100, 92), (80, 88)]
    for th, sh in legs:
        knee = (hip[0] + math.cos(math.radians(th)) * 88 * k, hip[1] + math.sin(math.radians(th)) * 88 * k)
        foot = (knee[0] + math.cos(math.radians(sh)) * 84 * k, knee[1] + math.sin(math.radians(sh)) * 84 * k)
        line(d, [hip, knee, foot], width=11 * k)
        line(d, [foot, (foot[0] + 22 * k, foot[1])], width=13 * k)
    # arms (behind shirt start at shoulders)
    sh_l = (neck[0] - 44 * k, neck[1] + 22 * k)
    sh_r = (neck[0] + 44 * k, neck[1] + 22 * k)
    for sp, (a1, a2) in ((sh_l, arm_l), (sh_r, arm_r)):
        el = (sp[0] + math.cos(math.radians(a1)) * 80 * k, sp[1] + math.sin(math.radians(a1)) * 80 * k)
        hd = (el[0] + math.cos(math.radians(a2)) * 74 * k, el[1] + math.sin(math.radians(a2)) * 74 * k)
        line(d, [sp, el, hd], width=10 * k)
        circle(d, hd[0], hd[1], 10 * k, fill=INK, width=0)
    # shirt
    poly(d, [(neck[0] - 30 * k, neck[1] - 4 * k), (neck[0] + 30 * k, neck[1] - 4 * k),
             (neck[0] + 62 * k, neck[1] + 18 * k), (neck[0] + 72 * k, neck[1] + 60 * k),
             (neck[0] + 46 * k, neck[1] + 66 * k), (hip[0] + 42 * k, hip[1] + 4 * k),
             (hip[0] - 42 * k, hip[1] + 4 * k), (neck[0] - 46 * k, neck[1] + 66 * k),
             (neck[0] - 72 * k, neck[1] + 60 * k), (neck[0] - 62 * k, neck[1] + 18 * k)],
         fill=shirt or YEL, width=6 * k)
    # head
    hx, hy, r = head[0], head[1], 74 * k
    circle(d, hx, hy, r, fill=WHITE, width=7 * k)
    # beanie: dome + band
    dome = [(hx + math.cos(math.radians(a)) * r * 1.02, hy - 8 * k + math.sin(math.radians(a)) * r * 0.98)
            for a in range(180, 361, 10)]
    poly(d, dome + [(hx + r * 1.02, hy - 4 * k), (hx - r * 1.02, hy - 4 * k)], fill=hat or RED, width=7 * k)
    rrect(d, hx - r * 1.08, hy - 22 * k, hx + r * 1.08, hy + 4 * k, 12 * k,
          fill=tuple(int(c * 0.78) for c in hat) if hat else RED_D, width=6 * k)
    # face
    ex = look * 10 * k
    if face == "sleep":
        for s_ in (-1, 1):
            line(d, [(hx + s_ * 24 * k - 9 * k, hy + 30 * k), (hx + s_ * 24 * k + 9 * k, hy + 30 * k)], width=5 * k)
        line(d, [(hx - 10 * k, hy + 56 * k), (hx + 10 * k, hy + 56 * k)], width=5 * k)
    elif face == "shock":
        for s in (-1, 1):
            circle(d, hx + s * 24 * k + ex, hy + 30 * k, 11 * k, fill=WHITE, width=5 * k)
            circle(d, hx + s * 24 * k + ex, hy + 30 * k, 4 * k, fill=INK, width=0)
        ellipse(d, hx + ex, hy + 58 * k, 10 * k, 13 * k, fill=INK, width=0)
    else:
        for s in (-1, 1):
            circle(d, hx + s * 24 * k + ex, hy + 30 * k, 7 * k, fill=INK, width=0)
        if face == "worry":
            line(d, [(hx - 14 * k + ex, hy + 60 * k), (hx + ex, hy + 54 * k), (hx + 14 * k + ex, hy + 60 * k)],
                 width=5 * k)
        elif face == "smile":
            line(d, [(hx - 16 * k + ex, hy + 52 * k), (hx + ex, hy + 60 * k), (hx + 16 * k + ex, hy + 52 * k)],
                 width=5 * k)
        else:
            line(d, [(hx - 12 * k + ex, hy + 56 * k), (hx + 12 * k + ex, hy + 56 * k)], width=5 * k)
    return {"head": head, "neck": neck, "hip": hip, "sh_l": sh_l, "sh_r": sh_r}


def mosquito(d, x, y, k=1.0, t=0.0, eggs=0, flip=False):
    s = -1 if flip else 1
    flap = math.sin(t * 60) * 0.5 + 0.5
    for wy in (-1,):
        ellipse(d, x - 10 * k * s, y - 30 * k, 50 * k, (14 + 10 * flap) * k, fill=(215, 235, 245), width=3 * k,
                rot=s * (-0.5 - 0.3 * flap))
    for i in range(3):  # legs
        bx = x + (i - 1) * 16 * k
        line(d, [(bx, y + 6 * k), (bx + (i - 1) * 30 * k, y + 40 * k), (bx + (i - 1) * 46 * k, y + 70 * k)],
             width=3 * k)
    ellipse(d, x - 34 * k * s, y + 4 * k, 40 * k, 11 * k, fill=(70, 70, 80), width=3 * k, rot=s * 0.15)  # abdomen
    for i in range(3):
        line(d, [(x - (20 + i * 16) * k * s, y - 4 * k), (x - (20 + i * 16) * k * s, y + 14 * k)],
             col=(200, 200, 205), width=3 * k)
    circle(d, x + 4 * k * s, y - 2 * k, 14 * k, fill=(55, 55, 65), width=3 * k)
    circle(d, x + 22 * k * s, y - 4 * k, 9 * k, fill=(40, 40, 48), width=3 * k)
    line(d, [(x + 30 * k * s, y - 2 * k), (x + 62 * k * s, y + 10 * k)], width=3 * k)  # proboscis
    for i in range(eggs):
        ellipse(d, x - (18 + i * 13) * k * s, y + 18 * k, 7 * k, 10 * k, fill=(255, 252, 235), width=2.5 * k)


def botfly(d, x, y, k=1.0, t=0.0, flip=False):
    s = -1 if flip else 1
    flap = math.sin(t * 50) * 0.5 + 0.5
    ellipse(d, x - 20 * k * s, y - 46 * k, 70 * k, (22 + 14 * flap) * k, fill=(225, 238, 245), width=4 * k,
            rot=s * (-0.6 - 0.3 * flap))
    for i in range(3):
        bx = x + (i - 1) * 22 * k
        line(d, [(bx, y + 20 * k), (bx + (i - 1) * 24 * k, y + 56 * k), (bx + (i - 1) * 34 * k, y + 86 * k)],
             width=5 * k)
    ellipse(d, x - 46 * k * s, y + 8 * k, 56 * k, 40 * k, fill=(46, 92, 170), width=5 * k)  # metallic blue abdomen
    ellipse(d, x - 58 * k * s, y - 2 * k, 18 * k, 9 * k, fill=(140, 185, 240), outline=None, width=0)
    circle(d, x + 10 * k * s, y, 38 * k, fill=(150, 120, 70), width=5 * k)  # hairy thorax
    for i in range(10):
        a = i / 10 * 2 * math.pi
        line(d, [(x + 10 * k * s + math.cos(a) * 34 * k, y + math.sin(a) * 34 * k),
                 (x + 10 * k * s + math.cos(a) * 46 * k, y + math.sin(a) * 46 * k)], width=3 * k)
    circle(d, x + 52 * k * s, y - 4 * k, 26 * k, fill=(200, 60, 40), width=5 * k)  # head / big eye
    circle(d, x + 60 * k * s, y - 10 * k, 7 * k, fill=WHITE, outline=None, width=0)


def larva(d, x, y, k=1.0, t=0.0, rot=0.0, spines=True):
    """Fat segmented larva with rings of backward spines; rot in radians (0 = head right)."""
    c, s = math.cos(rot), math.sin(rot)

    def P(u, v):
        return (x + u * c - v * s, y + u * s + v * c)

    wig = math.sin(t * 6)
    segs = 7
    for i in range(segs):
        u = (i - segs / 2) * 26 * k
        rr = (34 - abs(i - 3.2) * 4) * k
        v = wig * 6 * k * math.sin(i)
        cx, cy = P(u, v)
        ellipse(d, cx, cy, 18 * k, rr, fill=LARVA, width=5 * k, rot=rot)
        if spines and 1 <= i <= 5:
            for j in range(-2, 3):
                bx, by = P(u + 10 * k, v + j * rr * 0.38)
                tx, ty = P(u - 4 * k, v + j * rr * 0.38 + (3 if j >= 0 else -3) * k)
                line(d, [(bx, by), (tx, ty)], col=(90, 60, 40), width=3.5 * k)
    hx, hy = P(segs / 2 * 26 * k - 4 * k, wig * 4 * k)
    circle(d, hx, hy, 12 * k, fill=(60, 40, 30), width=3 * k)


# ----------------------------------------------------------------- backgrounds
def studio_bg(img, d, floor_y=1260):
    vgrad(img, 0, H, (246, 248, 250), (226, 231, 236))
    # wall light panels
    for i in range(3):
        x0 = 120 + i * 300
        rrect(d, x0, 260, x0 + 240, 980, 30, fill=(252, 253, 255), outline=(214, 220, 226), width=4)
    fy = floor_y
    a, b = T(-2000, fy), T(3000, H + 600)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(240, 242, 245))
    vx, vy = W / 2, fy - 380
    for i in range(-14, 15):  # perspective grid
        x_far = vx + i * 70
        x_near = vx + i * 300
        line(d, [(x_far, fy), (x_near, H + 600)], col=(212, 218, 224), width=3)
    yy = fy
    step = 30
    while yy < H + 600:
        line(d, [(-2000, yy), (3000, yy)], col=(212, 218, 224), width=3)
        step *= 1.32
        yy += step
    line(d, [(-2000, fy), (3000, fy)], col=(200, 207, 214), width=4)


def jungle_bg(img, d, t=0.0, scroll=0.0):
    vgrad(img, 0, 1250, (120, 205, 228), (222, 244, 236))
    poly(d, [(-400, 1150), (-100, 760), (200, 1000), (480, 700), (760, 980), (1050, 740), (1500, 1150)],
         fill=(94, 140, 122), width=0, outline=None)
    poly(d, [(-400, 1250), (0, 980), (300, 1120), (620, 930), (900, 1100), (1500, 1000), (1500, 1250)],
         fill=(64, 120, 90), width=0, outline=None)
    for i in range(8):  # trees with parallax
        x = ((i * 260 - scroll * 0.6) % 2080) - 500
        line(d, [(x, 1300), (x + 10, 900)], col=(92, 64, 40), width=26)
        for j in range(5):
            a = -0.3 + j * 0.7
            ellipse(d, x + 10 + math.cos(a) * 90, 880 + math.sin(a) * 40, 110, 40, fill=(52, 150, 88),
                    width=5, rot=a * 0.6)
        circle(d, x + 10, 870, 46, fill=(70, 172, 100), width=5)
    a = T(-2000, 1300)
    d.rectangle([0, a[1], W * SS, H * SS], fill=(124, 92, 56))
    poly(d, [(-500, 1300), (1600, 1300), (1600, 1380), (-500, 1380)], fill=(88, 160, 80), width=0, outline=None)
    for i in range(14):
        x = ((i * 150 - scroll) % 2100) - 500
        poly(d, [(x, 1310), (x + 30, 1220), (x + 60, 1310)], fill=(70, 150, 70), width=4)


def skin_section(img, d, t=0.0, bump=0.0):
    vgrad(img, 0, H, (250, 236, 226), (244, 222, 210))
    top = 760
    # bump profile
    def ty(x):
        return top - bump * 120 * math.exp(-((x - 540) / 170) ** 2)
    pts = [(x, ty(x)) for x in range(-300, 1400, 20)]
    poly(d, pts + [(1400, 2400), (-300, 2400)], fill=DERM, width=8)
    poly(d, pts + [(x, ty(x) + 90) for x in range(1380, -301, -20)], fill=SKIN, width=6)
    for i in range(9):  # fat lobules
        x = 60 + i * 130 + (i % 2) * 40
        ellipse(d, x, 1650 + (i % 3) * 60, 70, 50, fill=FAT, width=5)
    for i in range(5):  # hairs
        x = 120 + i * 210
        line(d, [(x, ty(x) + 140), (x + 10, ty(x)), (x + 30, ty(x) - 90)], col=(70, 50, 40), width=5)
    label(d, 880, 700 - bump * 40, "SKIN", 46)


# ----------------------------------------------------------------- captions
def caption(img, text, t, start, end):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        n = 3 if len(words) - i > 4 else len(words) - i
        n = min(n, 3)
        chunks.append(words[i:i + n])
        i += n
    lens = [sum(len(w) + 1 for w in c) for c in chunks]
    tot = sum(lens)
    u = (t - start) / max(0.01, end - start)
    if u < 0 or t > end + 0.15:
        return
    acc, idx = 0, len(chunks) - 1
    for j, L in enumerate(lens):
        acc += L / tot
        if u < acc:
            idx = j
            break
    ch = chunks[idx]
    d = ImageDraw.Draw(img)
    f = font(104)
    y = 1440 * SS
    widths = [d.textlength(w.upper(), font=f) + 34 * SS for w in ch]
    x = (W * SS - sum(widths)) / 2
    for w, ww in zip(ch, widths):
        key = w.strip(".,?!:").lower() in KEYWORDS
        d.text((x, y), w.upper(), font=f, fill=YEL if key else WHITE, stroke_width=int(9 * SS),
               stroke_fill=INK)
        x += ww


# ----------------------------------------------------------------- scenes  (lt = local time, D = duration)
def sc_hook(img, d, lt, D):
    Cam.z = 1.0 + 0.06 * lt / D
    studio_bg(img, d)
    doug(d, 540, 1300, 1.25, face="worry" if lt < 1.2 else "shock", look=math.sin(lt * 3) * 0.6,
         arm_r=(-60, -100) if lt > 1.4 else (-20, 70))
    a = lt * 2.4
    mosquito(d, 540 + math.cos(a) * 260, 640 + math.sin(a * 1.6) * 90, 1.7, lt, eggs=3 if lt > 1.4 else 0,
             flip=math.sin(a) > 0)
    if lt > 1.4:
        label(d, 540, 330, "PASSENGER?", 64, fill=YEL)


def sc_hike(img, d, lt, D):
    Cam.z = 1.0
    jungle_bg(img, d, lt, scroll=lt * 160)
    doug(d, 470, 1330, 1.1, walk=lt * 1.4, bob=abs(math.sin(lt * 1.4 * 2 * math.pi)) * 6,
         arm_l=(110 + math.sin(lt * 9) * 20, 100), arm_r=(70 - math.sin(lt * 9) * 20, 90), face="smile")
    # backpack
    rrect(d, 380, 900, 430, 1030, 16, fill=(60, 130, 200), width=5)
    label(d, 540, 340, "CENTRAL AMERICA", 58)


def sc_grab(img, d, lt, D):
    Cam.z = 1.05
    studio_bg(img, d)
    u = ease(lt / (D * 0.45))
    mx, my = 760 - u * 120, 780
    fx = -200 + u * (mx - 70 + 200)
    fy = 560 + u * (my - 120 - 560)
    eggs = min(5, int(max(0.0, lt - D * 0.5) / (D * 0.08)))
    mosquito(d, mx, my + math.sin(lt * 5) * 10, 2.0, lt, eggs=eggs, flip=True)
    botfly(d, fx, fy + math.sin(lt * 7) * 8, 1.7, lt)
    label(d, 540, 330, "HUMAN BOTFLY", 66, fill=YEL)
    if eggs:
        label(d, 640, 1150, "EGGS", 52, bg=RED)


def sc_bite(img, d, lt, D):
    z = 1.0 + 0.7 * ease((lt - 0.3) / 1.2)
    Cam.z, Cam.cx, Cam.cy = z, 540 + 120 * (z - 1) / 0.7, 960 - 80 * (z - 1) / 0.7
    jungle_bg(img, d, lt, scroll=0)
    doug(d, 470, 1330, 1.1, face="calm" if lt < D * 0.6 else "worry", arm_r=(10, 20))
    hand = (470 + 44 * 1.1 + 80 * 1.1 * math.cos(math.radians(10)), 0)
    ax, ay = 590, 965
    u = ease(lt / 1.0)
    mosquito(d, 900 - (900 - ax) * u, 600 + (ay - 46 - 600) * u, 1.1, lt, eggs=0 if lt > D * 0.55 else 4,
             flip=True)
    if lt > D * 0.55:  # hatched: tiny larvae dropping onto the arm
        for i in range(3):
            k = (lt - D * 0.55) * 1.5
            circle(d, ax - 20 + i * 14, ay - 20 + min(14, k * 20), 4, fill=LARVA, width=2)
        label(d, ax, ay - 190, "HATCH!", 50, fill=YEL)


def sc_enter(img, d, lt, D):
    Cam.z = 1.0
    skin_section(img, d, lt)
    u = ease(lt / D)
    larva(d, 540, 700 + u * 380, 0.55 + u * 0.15, lt, rot=math.pi / 2, spines=False)
    label(d, 540, 330, "IT DIGS IN", 66, fill=YEL)


def sc_bump(img, d, lt, D):
    Cam.z = 1.12
    studio_bg(img, d)
    sc = math.sin(lt * 14) * 18
    f = doug(d, 540, 1330, 1.25, face="calm", arm_l=(150, 20 + sc), arm_r=(60, 100))
    # bump on right forearm
    ellipse(d, 540 + 44 * 1.25 + 60, 1330 - 330 * 1.25 + 22 * 1.25 + 120, 26, 20, fill=(240, 120, 110), width=5)
    label(d, 760, 960, "ITCHY", 44, fill=RED, bg=WHITE)
    rrect(d, 360, 250, 720, 420, 24, fill=WHITE, width=6)
    label(d, 540, 335, "WEEK 1", 74, fill=RED, bg=WHITE)


def sc_spines(img, d, lt, D):
    Cam.z = 1.0 + 0.25 * ease(lt / D)
    skin_section(img, d, lt, bump=0.3)
    larva(d, 540, 1180, 2.2, lt, rot=0.15)
    if lt > D * 0.45:
        label(d, 540, 560, "BACKWARD SPINES", 58, fill=YEL)
        for i, (x, y) in enumerate(((420, 1040), (660, 1030), (560, 1330))):
            line(d, [(x, y - 130), (x, y - 50)], col=RED, width=8)
            poly(d, [(x - 16, y - 64), (x + 16, y - 64), (x, y - 36)], fill=RED, outline=None, width=0)


def sc_weeks(img, d, lt, D):
    Cam.z = 1.0
    skin_section(img, d, lt, bump=0.3 + 0.7 * ease(lt / D))
    g = 1.2 + 1.3 * ease(lt / D)
    larva(d, 540, 1150, g, lt, rot=-0.1)
    wk = 5 + int(5 * min(0.999, lt / D))
    rrect(d, 330, 250, 750, 470, 26, fill=WHITE, width=6)
    rrect(d, 330, 250, 750, 320, 26, fill=RED, width=6)
    label(d, 540, 395, f"WEEK {wk}", 76, fill=INK, bg=WHITE, pad=6)


def sc_moves(img, d, lt, D):
    shake = math.sin(lt * 70) * 8 if lt > 0.6 else 0
    Cam.z, Cam.cx = 1.5, 600 + shake
    Cam.cy = 960
    studio_bg(img, d)
    doug(d, 540, 1330, 1.25, face="shock", arm_l=(150, 30), arm_r=(60, 100), look=0.6)
    bx, by = 540 + 44 * 1.25 + 60, 1330 - 330 * 1.25 + 22 * 1.25 + 120
    w = 1 + 0.25 * math.sin(lt * 20)
    ellipse(d, bx, by, 34 * w, 26 / w, fill=(236, 110, 100), width=5)
    circle(d, bx, by - 2, 5, fill=INK, width=0)


def sc_exit(img, d, lt, D):
    Cam.z = 1.0
    jungle_bg(img, d, lt, scroll=0)
    doug(d, 380, 1330, 1.1, face="shock", arm_r=(-10, 0))
    ax, ay = 380 + 44 * 1.1 + 160, 1330 - 330 * 1.1 + 24
    u = ease(lt / (D * 0.35))
    v = ease((lt - D * 0.35) / (D * 0.25))
    if lt < D * 0.7:
        x = ax + 40 * u + 20 * v
        y = ay - 20 * (1 - u) + v * (1300 - ay)
        larva(d, x, y, 0.75, lt, rot=-0.4 * (1 - u) + math.pi / 2 * v, spines=True)
    else:
        w = ease((lt - D * 0.7) / (D * 0.25))
        ellipse(d, ax + 60, 1315, 40, 22, fill=(70, 45, 30), width=5)  # pupa
        botfly(d, ax + 60 + w * 200, 1300 - w * 700, 0.9 + 0.2 * w, lt)
        if w > 0.3:
            label(d, 760, 540, "NEW FLY", 50, fill=YEL)
    label(d, 540, 330, "IT LEAVES", 66, fill=YEL)


def sc_end(img, d, lt, D):
    Cam.z = 1.0 + 0.04 * lt / D
    studio_bg(img, d)
    late = lt > D * 0.45
    doug(d, 540, 1330, 1.25, face="worry" if late else "smile", arm_l=(160, 230), arm_r=(20, -40))
    if not late:
        label(d, 540, 360, "NO KNOWN DISEASE", 64, fill=WHITE, bg=(40, 160, 90))
    else:
        rrect(d, 300, 220, 780, 470, 30, fill=(255, 225, 235), width=7)
        label(d, 540, 345, "NURSERY", 84, fill=(220, 80, 120), bg=(255, 225, 235), pad=4)
        larva(d, 360, 560, 0.6, lt, spines=False)
        larva(d, 720, 560, 0.6, lt + 1, rot=math.pi, spines=False)


SCENES = {"hook": sc_hook, "hike": sc_hike, "grab": sc_grab, "bite": sc_bite, "enter": sc_enter, "bump": sc_bump,
          "spines": sc_spines, "weeks": sc_weeks, "moves": sc_moves, "exit": sc_exit, "end": sc_end}

TL = None


def _scene_img(i, t, dx=0.0):
    lines = TL["lines"]
    s0 = 0.0 if i == 0 else lines[i]["start"] - 0.1
    s1 = lines[i + 1]["start"] - 0.1 if i + 1 < len(lines) else TL["total"]
    img = Image.new("RGB", (W * SS, H * SS), WHITE)
    d = ImageDraw.Draw(img)
    Cam.z, Cam.cx, Cam.cy, Cam.dx = 1.0, W / 2, H / 2, dx
    SCENES[lines[i]["id"]](img, d, max(0.0, t - s0), s1 - s0)
    return img


def frame(n):
    t = n / FPS
    lines = TL["lines"]
    i = 0
    for j, ln in enumerate(lines):
        if t >= ln["start"] - 0.1:
            i = j
    since = t - (lines[i]["start"] - 0.1)
    WH = 0.2
    if i > 0 and since < WH:  # whip: old slides left, new slides in from the right
        k = ease(since / WH)
        img = _scene_img(i, t, dx=W * (1 - k))
        old = _scene_img(i - 1, t, dx=-W * k)
        cut = int(W * (1 - k) * SS)
        img.paste(old.crop((0, 0, cut, H * SS)), (0, 0))
    else:
        img = _scene_img(i, t)
    cur = next((ln for ln in lines if ln["start"] <= t <= ln["end"] + 0.15), None)
    if cur:
        caption(img, cur["text"], t, cur["start"], cur["end"])
    return img.resize((W, H), Image.LANCZOS).tobytes()


def _init(tl):
    global TL
    TL = tl


def main():
    d = Path(sys.argv[1])
    tl = json.loads((d / "build" / "timeline.json").read_text())
    _init(tl)
    if "--preview" in sys.argv:
        for s in sys.argv[sys.argv.index("--preview") + 1:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(d / "build" / f"prev_{s}.png")
        return
    n = int(tl["total"] * FPS)
    out = d / "build" / "video_noaudio.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf",
                           "18", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    with Pool(initializer=_init, initargs=(tl,)) as p:
        for k, b in enumerate(p.imap(frame, range(n), chunksize=8)):
            ff.stdin.write(b)
            if k % 600 == 0:
                print(f"frame {k}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out)


if __name__ == "__main__":
    main()
