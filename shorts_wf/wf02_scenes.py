"""Scenes for reel wf02 (jellyfish sting), same WF flat explainer rules as wf.py: flat shapes, no outlines,
one picture per phrase, pops on the named word, hard cuts only. register(M) adds them to M.SCENES."""
from __future__ import annotations

import math
import random

M = None

SEA = (60, 170, 220)
SEA_D = (40, 130, 190)
SAND = (244, 214, 160)
SAND_D = (226, 190, 130)
JELLY = (236, 150, 210)
JELLY_D = (200, 110, 180)
VENOM = (150, 80, 200)
WELT = (236, 96, 96)


def w(wt, i):
    return wt[min(i, len(wt) - 1)] if wt else 0.0


def bg_beach(img, d, lt):
    M.vgrad(img, (150, 214, 248), (206, 236, 252), 0, 1000)
    M.circle(d, 820, 420, 110, (255, 226, 120))
    for i in range(3):
        M.ellipse(d, 200 + i * 300 + math.sin(lt * 0.4 + i) * 20, 300 + i * 60, 110, 40, (255, 255, 255))
    M.poly(d, [(-400, 1000), (1480, 1000), (1480, 1350), (-400, 1350)], SEA)
    for i in range(-2, 12):  # wave lines
        x = i * 120 + (lt * 40) % 120
        M.line(d, [(x, 1080), (x + 50, 1066), (x + 100, 1080)], (130, 205, 240), 8)
    M.poly(d, [(-400, 1330), (1480, 1300), (1480, 2600), (-400, 2600)], SAND)
    rnd = random.Random(5)
    for i in range(30):
        M.circle(d, rnd.uniform(-100, 1180), rnd.uniform(1360, 2000), rnd.uniform(4, 8), SAND_D)


def jellyfish(d, x, y, k=1.0, t=0.0, tent=5, box=False, col=JELLY):
    """Bell at (x, y). Pulses. box=True draws a cube-shaped box jellyfish bell."""
    p = 1 + math.sin(t * 3) * 0.06
    if box:
        M.rrect(d, x - 90 * k * p, y - 80 * k, x + 90 * k * p, y + 60 * k, 30 * k, (190, 220, 240))
        M.rrect(d, x - 70 * k * p, y - 60 * k, x + 70 * k * p, y + 40 * k, 24 * k, (214, 236, 250))
        legs = [(-80, 0), (-30, 0), (30, 0), (80, 0)]
        for i, (dx, _) in enumerate(legs):
            pts = [(x + dx * k + math.sin(t * 2 + j * 0.6 + i) * 14 * k, y + 60 * k + j * 46 * k) for j in range(8)]
            M.line(d, pts, (170, 205, 230), 5 * k)
        return
    for i in range(tent):
        dx = (i - (tent - 1) / 2) * 34 * k
        pts = [(x + dx + math.sin(t * 2 + j * 0.7 + i) * 16 * k, y + 30 * k + j * 44 * k) for j in range(8)]
        M.line(d, pts, M.shade(col, 0.85), 6 * k)
    M.ellipse(d, x, y + 22 * k, 120 * k * p, 30 * k, M.shade(col, 0.8))
    M.poly(d, [(x + math.cos(math.radians(a)) * 120 * k * p, y + math.sin(math.radians(a)) * 110 * k / p)
               for a in range(180, 361, 10)] + [(x + 120 * k * p, y + 22 * k), (x - 120 * k * p, y + 22 * k)], col)
    M.ellipse(d, x - 40 * k, y - 50 * k, 30 * k, 18 * k, M.mix(col, (255, 255, 255), 0.5), rot=-0.4)
    for s in (-1, 1):
        M.circle(d, x + s * 34 * k, y - 10 * k, 9 * k, M.DARK)


def friend(d, x, y, k=1.0, face="smile", look=0.0):
    return M.person(d, x, y, k, face=face, hat=False, shirt=M.GRN, hair=M.BROWN, skin=(200, 150, 110), look=look)


def bubble(d, x, y, text, k, fg=None, bg=(255, 255, 255), hw=170):
    if k <= 0:
        return
    M.rrect(d, x - hw * k, y - 80 * k, x + hw * k, y + 80 * k, 50 * k, bg)
    M.poly(d, [(x - 40 * k, y + 70 * k), (x + 10 * k, y + 70 * k), (x - 60 * k, y + 130 * k)], bg)
    f = M.font(64 * M.Cam.z * k)
    X, Y = M.T(x, y)
    d.text((X, Y), text, font=f, fill=fg or M.DARK, anchor="mm")


def arm(d, y0, lt, welts=3, x0=-100, x1=1180):
    """A forearm across the frame (macro), skin colour, with red welt lines."""
    M.rrect(d, x0, y0 - 150, x1, y0 + 150, 150, M.SKIN_D)
    M.rrect(d, x0, y0 - 140, x1, y0 + 130, 140, M.SKIN)
    for i in range(welts):
        pts = [(180 + i * 40 + j * 110, y0 - 60 + i * 50 + math.sin(j * 1.3 + i) * 26) for j in range(7)]
        M.line(d, pts, WELT, 16)


def cell(d, x, y, k, fired=0.0, lt=0.0):
    """Stinging cell: capsule with a lid and a coiled thread. fired 0..1 shoots the thread out upward."""
    M.ellipse(d, x, y, 120 * k, 170 * k, (210, 236, 250))
    M.ellipse(d, x, y + 10 * k, 100 * k, 150 * k, (236, 248, 255))
    if fired <= 0:
        for j in range(5):  # coil
            M.ellipse(d, x, y + 60 * k - j * 34 * k, 64 * k, 16 * k, (120, 90, 180))
            M.ellipse(d, x, y + 60 * k - j * 34 * k, 52 * k, 9 * k, (236, 248, 255))
        M.ellipse(d, x, y - 168 * k, 46 * k, 14 * k, (150, 190, 220))  # lid
        return
    M.ellipse(d, x - 50 * k, y - 196 * k, 46 * k, 14 * k, (150, 190, 220), rot=-0.9)  # lid flipped open
    L = 900 * k * min(1.0, fired)
    M.line(d, [(x, y - 160 * k), (x, y - 160 * k - L)], (120, 90, 180), 12 * k)
    for j in range(int(L / (60 * k))):  # barbs
        yy = y - 200 * k - j * 60 * k
        for s in (-1, 1):
            M.line(d, [(x, yy), (x + s * 26 * k, yy + 26 * k)], (120, 90, 180), 6 * k)


# ----------------------------------------------------------------- scenes
def sc_hook(img, d, lt, D, wt):
    bg_beach(img, d, lt)
    jellyfish(d, 820, 1110, 0.9 if lt < w(wt, 2) - 0.04 else 0.6, lt)
    if lt < w(wt, 2) - 0.04:  # Doug alone, stung: welts on his cheek
        M.person(d, 540, 2000, 1.5, face="shock", bumps=0)
        for i in range(3):
            M.line(d, [(380 + i * 30, 1520 + i * 34), (460 + i * 30, 1500 + i * 34)], WELT, 12)
        return 540, 1200
    M.person(d, 300, 1950, 1.0, face="worry")
    friend(d, 790, 1950, 1.0, face="smile", look=-0.4)
    bubble(d, 760, 1080, "PEE?", M.pop(lt, w(wt, 6)))
    return 540, 1350


def sc_nope(img, d, lt, D, wt):
    M.bg_sun(img, d, lt, (255, 220, 220), (246, 180, 180), 540, 1100)
    k = M.pop(lt, 0.05)
    bubble(d, 540, 1000, "PEE?", k)
    kx = M.pop(lt, w(wt, 1))
    if kx:
        M.line(d, [(540 - 220 * kx, 820), (540 + 220 * kx, 1180)], M.RED, 34)
        M.line(d, [(540 + 220 * kx, 820), (540 - 220 * kx, 1180)], M.RED, 34)
    M.person(d, 540, 2050, 0.95, face="shock")
    M.chip(d, 540, 1330, "IT CAN MAKE IT WORSE", 46, k=M.pop(lt, w(wt, 3)))
    return 540, 1150


def sc_tentacle(img, d, lt, D, wt):
    M.bg_navy(img, d, lt, 540, 900)
    jellyfish(d, 300, 640, 1.1, lt, tent=0)
    pts = [(300 + j * 95 + math.sin(lt * 1.5 + j * 0.5) * 20, 740 + j * 120) for j in range(9)]
    M.line(d, pts, M.shade(JELLY, 0.85), 34)
    t0 = w(wt, 6)  # "thousands"
    rnd = random.Random(3)
    for i in range(60):
        j = rnd.uniform(0, 7.9)
        a, b = pts[int(j)], pts[int(j) + 1]
        u = j - int(j)
        x, y = a[0] + (b[0] - a[0]) * u + rnd.uniform(-18, 18), a[1] + (b[1] - a[1]) * u + rnd.uniform(-18, 18)
        k = M.pop(lt, t0 + i * 0.012)
        if k:
            M.circle(d, x, y, 9 * k, (250, 240, 255))
    M.chip(d, 720, 1720, "STINGING CELLS", 52, bg=JELLY_D, k=M.pop(lt, w(wt, 9)))
    return 540, 1150


def sc_harpoon(img, d, lt, D, wt):
    M.bg_navy(img, d, lt, 540, 1150)
    cell(d, 540, 1200, 2.0, 0.0, lt)
    M.chip(d, 540, 700, "COILED HARPOON", 54, bg=VENOM, k=M.pop(lt, w(wt, 4)))
    return 540, 1150


def sc_fire(img, d, lt, D, wt):
    M.bg_navy(img, d, lt, 540, 1300)
    tf = w(wt, 5)  # "fires"
    u = (lt - tf) / 0.12
    tx = 1300 - M.ease(lt / max(0.2, tf)) * 560  # a finger tip comes in from the right
    M.rrect(d, tx, 1460, tx + 700, 1640, 90, M.SKIN)
    M.ellipse(d, tx + 70, 1550, 40, 60, (250, 214, 190))
    cell(d, 470, 1500, 1.3, max(0.0, u), lt)
    if 0 < lt - tf < 0.35:  # flash on the fire
        for i in range(10):
            a = i * 0.628
            M.line(d, [(470 + math.cos(a) * 200, 1240 + math.sin(a) * 200), (470 + math.cos(a) * 320, 1240 + math.sin(a) * 320)],
                   (255, 240, 160), 10)
    if 0 < lt - tf < 0.35:
        M.Cam.cx += math.sin(lt * 90) * 18 * (1 - (lt - tf) / 0.35)
    # v5: no millionth-of-a-second figure (it was measured on Hydra, not a jellyfish; panel 2026-12-25)
    M.chip(d, 540, 800, "ONE OF THE FASTEST IN NATURE", 44, fg=M.DARK, bg=M.YEL, k=M.pop(lt, w(wt, 9)))
    return 540, 1250


def sc_stab(img, d, lt, D, wt):
    M.vgrad(img, (255, 236, 220), (250, 210, 190), 0, H_())
    M.poly(d, [(-300, 1100), (1400, 1100), (1400, 2600), (-300, 2600)], M.SKIN)
    M.poly(d, [(-300, 1100), (1400, 1100), (1400, 1160), (-300, 1160)], M.SKIN_D)
    for i in range(3):  # threads stab down through the skin surface
        x = 300 + i * 240
        u = M.ease((lt - w(wt, 1) - i * 0.08) / 0.25)
        if not u:
            M.line(d, [(x, 600), (x, 1020)], (120, 90, 180), 12)
            M.poly(d, [(x - 18, 1020), (x + 18, 1020), (x, 1060)], (120, 90, 180))
        if u:
            M.line(d, [(x, 600), (x, 1100 + 400 * u)], (120, 90, 180), 12)
            for j in range(6):
                yy = 1150 + j * 60
                if yy < 1100 + 400 * u:
                    for s in (-1, 1):
                        M.line(d, [(x, yy), (x + s * 22, yy - 22)], (120, 90, 180), 6)
        kv = M.ease((lt - w(wt, 6) - i * 0.1) / 0.6)  # "pumps": venom cloud spreads
        if kv:
            M.circle(d, x, 1450, 40 + 110 * kv, M.mix(M.SKIN, VENOM, 0.6))
            M.circle(d, x, 1450, 30 + 70 * kv, VENOM)
    M.chip(d, 540, 860, "VENOM", 60, bg=VENOM, k=M.pop(lt, w(wt, 8)))
    return 540, 1200


def sc_stuck(img, d, lt, D, wt):
    M.bg_sun(img, d, lt, (255, 232, 200), (250, 206, 160), 540, 1100)
    arm(d, 1250, lt, welts=2)
    rnd = random.Random(9)
    for i in range(3):  # tentacle bits stuck on the arm, cells blinking: still loaded
        pts = [(260 + i * 230 + j * 40, 1180 + i * 20 + math.sin(j) * 20) for j in range(5)]
        M.line(d, pts, M.shade(JELLY, 0.9), 18)
        for j in range(8):
            px, py = pts[0][0] + rnd.uniform(0, 160), pts[0][1] + rnd.uniform(-20, 30)
            on = (int(lt * 6) + j) % 3 == 0
            M.circle(d, px, py, 8, (255, 255, 255) if on else (240, 210, 240))
    M.chip(d, 540, 820, "STILL LOADED", 56, k=M.pop(lt, w(wt, 8)))
    return 540, 1150


def sc_trigger(img, d, lt, D, wt):
    M.img_fill(img, (40, 30, 60))
    M.rays(d, 540, 1250, (60, 40, 86), spin=lt * 0.08)
    arm(d, 1350, lt, welts=3)
    drops = [(w(wt, 0), 380, (250, 220, 90), "PEE"), (w(wt, 2), 720, (150, 210, 250), "FRESH WATER")]
    burst = 0.0
    for t0, x, col, lab in drops:
        u = M.ease((lt - t0) / 0.45)
        if lt > t0:
            y = 500 + u * 700
            M.poly(d, [(x, y - 70)] + [(x + math.cos(math.radians(a)) * 46, y + math.sin(math.radians(a)) * 46)
                                       for a in range(-30, 211, 12)], col)
            M.chip(d, x, 780, lab, 40, fg=M.DARK, bg=col)
        if u >= 1:
            burst = max(burst, lt - t0 - 0.45)
    M.person(d, 540, 2100, 0.75, face="shock" if burst > 0 else "worry")
    if 0 < burst < 0.4:
        M.Cam.cx += math.sin(lt * 90) * 20 * (1 - burst / 0.4)
        M.Cam.cy += math.cos(lt * 80) * 12 * (1 - burst / 0.4)
    if burst > 0:  # the peak: dozens of harpoons fire out of the arm
        rnd = random.Random(21)
        for i in range(40):
            x = rnd.uniform(120, 960)
            a = math.radians(rnd.uniform(-140, -40))
            L = min(1.0, (burst - rnd.uniform(0, 0.4)) / 0.1) * rnd.uniform(140, 300)
            if L > 0:
                M.line(d, [(x, 1260), (x + math.cos(a) * L, 1260 + math.sin(a) * L)], (190, 150, 250), 7)
    M.chip(d, 540, 1290, "MORE STINGS", 60, k=M.pop(lt, w(wt, 6)))
    return 540, 1250


def sc_helps(img, d, lt, D, wt):
    bg_beach(img, d, lt)
    M.person(d, 300, 1950, 1.0, face="worry")
    friend(d, 790, 1950, 1.0, face="calm", look=-0.4)
    M.chip(d, 540, 900, "WHAT HELPS", 60, bg=M.GRN, k=M.pop(lt, w(wt, 3)))
    return 540, 1350


def sc_rinse(img, d, lt, D, wt):
    bg_beach(img, d, lt)
    tg = w(wt, 0)  # "Get out of the water": Doug walks up the sand
    M.person(d, 420, 2000 - M.ease((lt - tg) / 1.0) * 60, 1.05, face="calm")
    tr = w(wt, 6)  # "rinse": a bucket of seawater pours
    if lt > tr - 0.1:
        bx, by = 800, 1380
        M.rrect(d, bx - 110, by - 90, bx + 110, by + 90, 30, (240, 120, 80))
        M.ellipse(d, bx, by - 90, 110, 28, SEA)
        u = M.ease((lt - tr) / 0.4)
        for i in range(10):
            yy = by - 80 + i * 40 * u
            M.circle(d, bx - 140 - i * 16 * u, yy, 18, SEA)
    M.chip(d, 540, 900, "SEAWATER", 60, bg=SEA_D, k=M.pop(lt, w(wt, 9)))
    return 540, 1300


def sc_lift(img, d, lt, D, wt):
    M.bg_sun(img, d, lt, (255, 236, 200), (250, 214, 160), 540, 1100)
    arm(d, 1300, lt, welts=2)
    tc = w(wt, 8)  # "edge of a card"
    u = M.ease((lt - tc) / 1.0)
    tx = 260 + u * 420
    if u < 1:  # tentacle still on, being scraped
        M.line(d, [(tx + 40, 1250), (tx + 140, 1230), (tx + 240, 1260), (tx + 340, 1240)], M.shade(JELLY, 0.9), 18)
    k = M.pop(lt, tc)
    if k:
        M.rrect(d, tx - 120, 1000, tx + 20, 1260, 18, (80, 140, 230))
        M.rrect(d, tx - 100, 1030, tx - 20, 1060, 6, (250, 210, 80))
    kt = M.pop(lt, w(wt, 5))  # "tweezers"
    if kt:
        M.line(d, [(880, 700), (760, 1150)], (170, 176, 186), 14 * kt)
        M.line(d, [(920, 710), (780, 1150)], (150, 156, 166), 14 * kt)
    M.chip(d, 600, 1600, "TWEEZERS OR A CARD", 50, bg=M.DARK, k=M.pop(lt, w(wt, 5)))
    return 540, 1200


def sc_soak(img, d, lt, D, wt):
    M.bg_sun(img, d, lt, (255, 226, 190), (248, 190, 140), 540, 1100)
    M.ellipse(d, 540, 1520, 380, 70, (90, 160, 210))  # basin
    M.poly(d, [(160, 1520), (920, 1520), (840, 1760), (240, 1760)], (110, 180, 230))
    M.ellipse(d, 540, 1520, 340, 52, (170, 220, 250))
    M.rrect(d, 300, 1440, 820, 1540, 50, M.SKIN)  # forearm in the water
    for i in range(4):  # steam
        x0 = 340 + i * 110
        pts = [(x0 + math.sin(lt * 3 + j * 0.8 + i) * 16, 1420 - j * 50) for j in range(7)]
        M.line(d, pts, (255, 255, 255), 10)
    kt = M.pop(lt, w(wt, 5))  # thermometer on "hot"
    if kt:
        M.rrect(d, 930, 1000, 990, 1480, 30, (255, 255, 255))
        M.rrect(d, 945, 1200, 975, 1460, 15, M.RED)
        M.circle(d, 960, 1480, 44, M.RED)
    M.chip(d, 540, 820, "ABOUT 45 \u00b0C", 60, fg=M.DARK, bg=M.YEL, k=M.pop(lt, w(wt, 8)))
    M.chip(d, 540, 940, "NOT SCALDING", 46, bg=M.ORANGE, k=M.pop(lt, w(wt, 12)))
    kc = M.pop(lt, w(wt, 15))  # "twenty minutes": a timer
    if kc:
        M.circle(d, 240, 1180, 120 * kc, (255, 255, 255))
        M.circle(d, 240, 1180, 100 * kc, (250, 246, 236))
        a = -math.pi / 2 + (lt - w(wt, 15)) * 2.0
        M.line(d, [(240, 1180), (240 + math.cos(a) * 80 * kc, 1180 + math.sin(a) * 80 * kc)], M.DARK, 10)
        M.chip(d, 240, 1350, "20 MIN", 40, fg=M.DARK, bg=M.YEL, k=kc)
    return 540, 1250


def sc_box(img, d, lt, D, wt):
    M.img_fill(img, (20, 60, 90))
    M.rays(d, 540, 1000, (30, 76, 110), spin=lt * 0.05)
    if lt < w(wt, 7) - 0.04:  # "If breathing gets hard, call emergency services."
        M.person(d, 540, 2050, 0.9, face="shock")
        kp = M.pop(lt, 0.05)  # v5: phone up from the first word (panel saw an empty frame at 30.5 to 32 s)
        hard = lt - w(wt, 3)
        if 0 <= hard < 1.2:  # "hard": red alarm rings, the late peak
            for r in range(3):
                rr = 160 + ((hard * 700 + r * 160) % 480)
                M.line(d, [(540 + math.cos(t / 20 * math.pi) * rr, 1500 + math.sin(t / 20 * math.pi) * rr) for t in range(41)],
                       (230, 60, 50), 14)
        if kp:
            M.rrect(d, 380, 700, 700, 1160, 50, M.DARK)
            M.rrect(d, 400, 720, 680, 1140, 40, (250, 244, 230))
            M.circle(d, 540, 920, 80 * kp, M.GRN)
            M.rrect(d, 505, 880, 575, 960, 20, (255, 255, 255))
        M.chip(d, 540, 1290, "CALL EMERGENCY", 54, k=M.pop(lt, w(wt, 4)))
        return 540, 1150
    jellyfish(d, 420, 1000, 1.5, lt, box=True)  # "In tropical waters, also pour on vinegar."
    M.chip(d, 540, 760, "TROPICAL WATERS", 52, bg=M.RED, k=M.pop(lt, w(wt, 8)))
    kv = M.pop(lt, w(wt, 13))
    if kv:
        x, y = 820, 1500
        M.rrect(d, x - 80 * kv, y - 180 * kv, x + 80 * kv, y + 220 * kv, 34 * kv, (240, 236, 220))
        M.rrect(d, x - 30 * kv, y - 260 * kv, x + 30 * kv, y - 170 * kv, 10 * kv, (200, 60, 50))
        M.chip(d, x, y + 20, "VINEGAR", 38, fg=M.DARK, bg=M.YEL, k=kv)
    return 540, 1100


def sc_send(img, d, lt, D, wt):
    # v5 close (panel 2026-12-25): callback, no share ask. "Your friend meant well. Your skin disagrees. Who told you this one?"
    bg_beach(img, d, lt)
    sheep = lt >= w(wt, 4) - 0.04
    friend(d, 790, 1950 + (40 * M.ease(min(1.0, (lt - w(wt, 4)) / 0.4)) if sheep else 0), 1.0,
           face="worry" if sheep else "smile", look=-0.3)
    ks = M.pop(lt, w(wt, 5))  # "skin": the welts flare on Doug's cheek
    face = "shock" if ks and lt < w(wt, 7) else ("worry" if not ks else "calm")
    M.person(d, 300, 1950, 1.0, face=face, look=0.4, bob=math.sin(lt * 4) * 6)
    if ks:
        glow = 0.5 + 0.5 * math.sin((lt - w(wt, 5)) * 9)
        col = M.mix(WELT, (255, 90, 70), glow)
        for i in range(3):
            M.line(d, [(195 + i * 20, 1640 + i * 22), (250 + i * 20, 1626 + i * 22)], col, 9)
    M.chip(d, 540, 960, "SEAWATER, NOT PEE", 50, bg=M.RED, k=M.pop(lt, w(wt, 5)))
    bubble(d, 340, 1190, "WHO TOLD YOU?", M.pop(lt, w(wt, 7)), hw=270)
    return 540, 1350

def H_():
    return M.H


def register(m):
    global M
    M = m
    if not hasattr(m, "img_fill"):
        m.img_fill = lambda img, c: img.paste(c, (0, 0, m.W * m.SS, m.H * m.SS))
    m.SCENES.update({"j_hook": sc_hook, "j_nope": sc_nope, "j_tentacle": sc_tentacle, "j_harpoon": sc_harpoon,
                     "j_fire": sc_fire, "j_stab": sc_stab, "j_stuck": sc_stuck, "j_trigger": sc_trigger,
                     "j_helps": sc_helps, "j_rinse": sc_rinse, "j_lift": sc_lift, "j_soak": sc_soak, "j_box": sc_box,
                     "j_send": sc_send})
