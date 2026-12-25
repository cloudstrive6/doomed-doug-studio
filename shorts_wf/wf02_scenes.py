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
        return 540, 1200
    M.person(d, 300, 1950, 1.0, face="worry")
    friend(d, 790, 1950, 1.0, face="smile", look=-0.4)
    bubble(d, 760, 1080, "PEE?", M.pop(lt, w(wt, 6)))
    return 540, 1350


def sc_nope(img, d, lt, D, wt):
    # v7: "Before you do, look at what stung you." The answer waits for the reveal (panels v5 and v6).
    M.bg_sun(img, d, lt, (255, 230, 220), (246, 196, 180), 540, 1100)
    bubble(d, 540, 1000, "PEE?", M.pop(lt, 0.05))
    M.person(d, 540, 2050, 0.95, face="worry")
    M.chip(d, 540, 1330, "WAIT. LOOK CLOSER", 50, bg=M.DARK, k=M.pop(lt, w(wt, 3)))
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
    # v6 (panel 2026-12-25: the harpoon fired away from the finger): a fingertip presses the lid,
    # the thread shoots straight up into it, the finger yanks away, and the camera punches in.
    tf = w(wt, 5)  # "fires"
    dt = lt - tf
    if 0 <= dt < 0.4:
        M.Cam.z *= 1 + 0.22 * (1 - dt / 0.4)
    M.bg_navy(img, d, lt, 540, 1300)
    cx, cy, ck = 540, 1560, 1.3
    lid = cy - 168 * ck
    tip = -200 + M.ease(lt / max(0.2, tf)) * (lid - 10 + 200)
    if dt > 0.1:
        tip -= M.ease((dt - 0.1) / 0.3) * 520
    M.rrect(d, cx - 95, tip - 900, cx + 95, tip, 95, M.SKIN)
    M.ellipse(d, cx, tip - 70, 60, 40, (250, 214, 190))
    u = min(1.0, max(0.0, dt / 0.08))
    cell(d, cx, cy, ck, u * (lid - tip + 150) / (900 * ck) if u else 0.0, lt)
    if dt > 0.06:
        M.circle(d, cx, tip - 40, 26, (226, 58, 48))
    if 0 < dt < 0.35:
        for i in range(10):
            a2 = i * 0.628
            M.line(d, [(cx + math.cos(a2) * 230, lid + math.sin(a2) * 230), (cx + math.cos(a2) * 340, lid + math.sin(a2) * 340)],
                   (255, 240, 160), 10)
        M.Cam.cx += math.sin(lt * 90) * 18 * (1 - dt / 0.35)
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
    # v7 reveal: "So please don't pee on it. Here's what helps."
    bg_beach(img, d, lt)
    M.person(d, 300, 1950, 1.0, face="worry")
    friend(d, 790, 1950, 1.0, face="worry", look=-0.4)
    bubble(d, 760, 1060, "PEE?", 1.0)
    kx = M.pop(lt, w(wt, 2))
    if kx:
        M.line(d, [(760 - 150 * kx, 940), (760 + 150 * kx, 1180)], M.RED, 26)
        M.line(d, [(760 + 150 * kx, 940), (760 - 150 * kx, 1180)], M.RED, 26)
    M.chip(d, 540, 900, "IT CAN MAKE IT WORSE", 46, bg=M.RED, k=M.pop(lt, w(wt, 3)))
    M.chip(d, 540, 1300, "WHAT HELPS", 60, bg=M.GRN, k=M.pop(lt, w(wt, 8)))
    return 540, 1350

def sc_rinse(img, d, lt, D, wt):
    # v7: "Everywhere else, wash it with seawater and pick off the tentacles." (healthdirect bluebottle steps 1 and 2)
    bg_beach(img, d, lt)
    M.person(d, 420, 2000, 1.05, face="calm")
    tr = w(wt, 6)  # "wash": a bucket of seawater pours
    if lt > tr - 0.1:
        bx, by = 800, 1380
        M.rrect(d, bx - 110, by - 90, bx + 110, by + 90, 30, (240, 120, 80))
        M.ellipse(d, bx, by - 90, 110, 28, SEA)
        u = M.ease((lt - tr) / 0.4)
        for i in range(10):
            yy = by - 80 + i * 40 * u
            M.circle(d, bx - 140 - i * 16 * u, yy, 18, SEA)
    branch_tag(d, "BLUEBOTTLES")
    M.chip(d, 540, 820, "SEAWATER", 60, bg=SEA_D, k=M.pop(lt, w(wt, 9)))
    M.chip(d, 540, 940, "TENTACLES OFF", 48, bg=M.DARK, k=M.pop(lt, w(wt, 11)))
    return 540, 1300


def branch_tag(d, text):
    """Which branch a first-aid step belongs to, on every step frame (panel 2026-12-25)."""
    keep = (M.Cam.z, M.Cam.cx, M.Cam.cy)  # screen-fixed, just under the caption pill
    M.Cam.z, M.Cam.cx, M.Cam.cy = 1.0, M.W / 2, M.H / 2
    M.chip(d, 540, 470, text, 40, bg=M.RED if text == "TROPICAL WATERS" else SEA_D, k=1.0)
    M.Cam.z, M.Cam.cx, M.Cam.cy = keep

def sc_lift(img, d, lt, D, wt):
    M.bg_sun(img, d, lt, (255, 236, 200), (250, 214, 160), 540, 1100)
    arm(d, 1300, lt, welts=2)
    tc = w(wt, 9)  # "edge of a card"
    u = M.ease((lt - tc) / 1.0)
    tx = 260 + u * 420
    if u < 1:  # tentacle still on, being scraped
        M.line(d, [(tx + 40, 1250), (tx + 140, 1230), (tx + 240, 1260), (tx + 340, 1240)], M.shade(JELLY, 0.9), 18)
    k = M.pop(lt, tc)
    if k:
        M.rrect(d, tx - 120, 1000, tx + 20, 1260, 18, (80, 140, 230))
        M.rrect(d, tx - 100, 1030, tx - 20, 1060, 6, (250, 210, 80))
    kt = M.pop(lt, w(wt, 6))  # "tweezers"
    if kt:
        M.line(d, [(880, 700), (760, 1150)], (170, 176, 186), 14 * kt)
        M.line(d, [(920, 710), (780, 1150)], (150, 156, 166), 14 * kt)
    M.chip(d, 540, 820, "EVERYWHERE ELSE", 48, bg=SEA_D, k=M.pop(lt, w(wt, 0)))
    M.chip(d, 600, 1600, "TWEEZERS OR A CARD", 50, bg=M.DARK, k=M.pop(lt, w(wt, 6)))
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
    kt = M.pop(lt, w(wt, 4))  # thermometer on "hot"
    if kt:
        M.rrect(d, 930, 1000, 990, 1480, 30, (255, 255, 255))
        M.rrect(d, 945, 1200, 975, 1460, 15, M.RED)
        M.circle(d, 960, 1480, 44, M.RED)
    branch_tag(d, "BLUEBOTTLES")
    M.chip(d, 640, 930, "ABOUT 45 \u00b0C", 78, fg=M.WHITE, bg=M.DARK, k=M.pop(lt, w(wt, 7)))
    M.chip(d, 540, 1040, "NOT SCALDING", 46, bg=M.ORANGE, k=M.pop(lt, w(wt, 11)))
    kc = M.pop(lt, w(wt, 14))  # "twenty minutes": a timer
    if kc:
        M.circle(d, 240, 1180, 120 * kc, (255, 255, 255))
        M.circle(d, 240, 1180, 100 * kc, (250, 246, 236))
        a = -math.pi / 2 + (lt - w(wt, 14)) * 2.0
        M.line(d, [(240, 1180), (240 + math.cos(a) * 80 * kc, 1180 + math.sin(a) * 80 * kc)], M.DARK, 10)
        M.chip(d, 240, 1350, "20 MIN", 40, fg=M.DARK, bg=M.YEL, k=kc)
    kn = M.pop(lt, w(wt, 17))  # v9: "no vinegar" (healthdirect: it may increase the pain of bluebottle stings)
    if kn:
        M.chip(d, 600, 1170, "NO VINEGAR", 56, fg=M.WHITE, bg=M.RED, k=kn)
    if w(wt, 7) - 0.04 <= lt < w(wt, 14) - 0.04:  # sub-shot 2: close on the thermometer (v6, gates: 6.3 s hold)
        return 800, 1150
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
    # v6 close in three shots (panel 2026-12-25: 5.5 s static two-shot):
    # 1 two-shot, friend smiles then goes sheepish; 2 macro of the angry welts; 3 Doug close asks the question.
    t4, t7 = w(wt, 4) - 0.04, w(wt, 7) - 0.04
    if lt < t4:  # "Your friend meant well."
        bg_beach(img, d, lt)
        sheep = lt >= w(wt, 3) - 0.04
        friend(d, 790, 1950 + (40 * M.ease((lt - w(wt, 3)) / 0.4) if sheep else 0), 1.0,
               face="worry" if sheep else "smile", look=-0.3)
        M.person(d, 300, 1950, 1.0, face="worry", look=0.4, bob=math.sin(lt * 4) * 6)
        return 540, 1350
    if lt < t7:  # "Your skin disagrees."
        M.bg_sun(img, d, lt, (255, 220, 214), (246, 180, 170), 540, 1200)
        hx, hy, r = M.person(d, 620, 2700, 3.2, face="shock")  # close on Doug's stung cheek
        glow = 0.5 + 0.5 * math.sin((lt - t4) * 10)
        for seg in M.welt_segs(hx, hy, r):
            M.line(d, seg, M.mix(WELT, (255, 70, 50), glow), 26 + 12 * glow)
        M.chip(d, 540, 820, "SEAWATER, NOT PEE", 54, bg=M.RED, k=M.pop(lt, w(wt, 5)))
        return 540, 1250
    bg_beach(img, d, lt)  # "Who told you this one?"
    M.person(d, 540, 2100, 1.35, face="worry", look=0.2, bob=math.sin(lt * 4) * 8)
    bubble(d, 540, 1000, "WHO TOLD YOU?", M.pop(lt, w(wt, 7)), hw=270)
    return 540, 1350


def sc_call(img, d, lt, D, wt):
    """'In tropical waters, call an ambulance first.' (healthdirect tropical). No flash on a safety line."""
    M.img_fill(img, (20, 60, 90))
    M.rays(d, 540, 1000, (30, 76, 110), spin=lt * 0.05)
    M.person(d, 540, 2050, 0.9, face="shock")
    M.rrect(d, 380, 760, 700, 1220, 50, M.DARK)
    M.rrect(d, 400, 780, 680, 1200, 40, (250, 244, 230))
    ka = M.pop(lt, w(wt, 11))  # "ambulance" (v11: species first, "For box jellyfish, found in places like northern Australia")
    M.circle(d, 540, 980, 80 * (0.6 + 0.4 * ka), M.RED if ka else M.GRN)
    M.rrect(d, 505, 940, 575, 1020, 20, (255, 255, 255))
    if ka:
        for r in range(3):
            rr = 260 + ((lt - w(wt, 11)) * 300 + r * 140) % 420
            M.line(d, [(540 + math.cos(t / 20 * math.pi) * rr, 980 + math.sin(t / 20 * math.pi) * rr) for t in range(41)],
                   (230, 60, 50), 10)
    branch_tag(d, "BOX JELLYFISH")
    if lt < w(wt, 18) - 0.04:
        M.chip(d, 540, 1510, "LIKE NORTHERN AUSTRALIA", 42, fg=M.DARK, bg=M.YEL, k=M.pop(lt, w(wt, 6)))  # v9 panel must-fix
    else:  # v10: healthdirect "If the person is unconscious, do ... (CPR)", right after calling 000
        M.chip(d, 540, 1510, "PASSED OUT? START CPR", 44, fg=M.WHITE, bg=M.DARK, k=M.pop(lt, w(wt, 18)))
    M.chip(d, 540, 1400, "1. CALL AN AMBULANCE", 54, k=ka)
    return 540, 1150

def sc_local(img, d, lt, D, wt):
    """v10: 'Not sure what stung you? Treatment depends on the jellyfish, so get help from a lifeguard.' (healthdirect)"""
    bg_beach(img, d, lt)
    for x0, x1 in ((640, 600), (860, 900)):  # lifeguard tower legs
        M.line(d, [(x0, 1000), (x1, 1560)], (240, 240, 240), 22)
    M.rrect(d, 580, 900, 920, 1010, 20, (250, 250, 250))
    M.rrect(d, 600, 760, 900, 900, 24, M.RED)
    M.line(d, [(880, 760), (880, 560)], (240, 240, 240), 12)
    fl = math.sin(lt * 5) * 14  # red and yellow patrol flag
    M.poly(d, [(880, 560), (1010, 560 + fl), (1010, 640 + fl), (880, 640)], M.RED)
    M.poly(d, [(880, 600), (1010, 600 + fl), (1010, 640 + fl), (880, 640)], M.YEL)
    jellyfish(d, 250, 880, 0.55, lt, tent=0)
    bubble(d, 280, 700, "WHICH ONE?", M.pop(lt, w(wt, 2)), hw=200)
    M.person(d, 380, 2000, 0.85, face="worry")
    M.chip(d, 540, 1180, "IT DEPENDS ON THE JELLYFISH", 44, bg=M.DARK, k=M.pop(lt, w(wt, 5)))
    M.chip(d, 600, 1300, "GET HELP FROM A LIFEGUARD", 48, k=M.pop(lt, w(wt, 11)))
    return 540, 1150

def sc_vinegar(img, d, lt, D, wt):
    """'Pick off the tentacles or wash them off with seawater, then pour on vinegar.' (tropical steps 2 and 3)"""
    M.img_fill(img, (20, 60, 90))
    M.rays(d, 540, 1000, (30, 76, 110), spin=lt * 0.05)
    arm(d, 1450, lt, welts=2)
    u = M.ease((lt - w(wt, 0)) / 0.9)  # "Pick off": tweezers lift the tentacle away
    if u < 1:
        M.line(d, [(300, 1430 - u * 300), (450, 1400 - u * 320), (600, 1440 - u * 300), (760, 1410 - u * 320)],
               M.shade(JELLY, 0.9), 18)
        M.line(d, [(560, 700), (520, 1130 - u * 300)], (170, 176, 186), 14)
        M.line(d, [(600, 710), (540, 1130 - u * 300)], (150, 156, 166), 14)
    ks = M.pop(lt, w(wt, 5))  # "wash them off": seawater splash
    if ks and lt < w(wt, 10):
        for i in range(8):
            M.circle(d, 200 + i * 100, 1290 + ((lt * 500 + i * 40) % 140), 16, SEA)
    kv = M.pop(lt, w(wt, 11))  # "pour on vinegar"
    if kv:
        x, y = 820, 1080
        M.rrect(d, x - 80 * kv, y - 180 * kv, x + 80 * kv, y + 220 * kv, 34 * kv, (240, 236, 220))
        M.rrect(d, x - 30 * kv, y - 260 * kv, x + 30 * kv, y - 170 * kv, 10 * kv, (200, 60, 50))
        for i in range(6):
            M.circle(d, x - 60, y + 240 + ((lt * 600 + i * 60) % 120), 12, (250, 240, 200))
    branch_tag(d, "BOX JELLYFISH")
    M.chip(d, 540, 820, "2. TENTACLES OFF", 50, bg=M.DARK, k=M.pop(lt, w(wt, 0)))
    M.chip(d, 300, 1000, "3. THEN VINEGAR", 48, fg=M.DARK, bg=M.YEL, k=M.pop(lt, w(wt, 13)))
    return 540, 1200


def sc_ice(img, d, lt, D, wt):
    """'Then hold an ice pack on it, and get to hospital.' (tropical steps 4 and 5)"""
    M.img_fill(img, (20, 60, 90))
    M.rays(d, 540, 1000, (30, 76, 110), spin=lt * 0.05)
    arm(d, 1450, lt, welts=2)
    ki = M.pop(lt, w(wt, 3))  # "ice pack"
    if ki:
        M.rrect(d, 360 - 170 * ki, 1450 - 110 * ki, 360 + 170 * ki, 1450 + 110 * ki, 40 * ki, (200, 230, 250))
        M.rrect(d, 360 - 150 * ki, 1450 - 90 * ki, 360 + 150 * ki, 1450 + 90 * ki, 30 * ki, (225, 244, 255))
        for i in range(3):
            M.rrect(d, 280 + i * 70, 1410, 320 + i * 70, 1450, 8, (255, 255, 255))
    kh = M.pop(lt, w(wt, 10))  # "hospital"
    if kh:
        x, y = 760, 1030
        M.circle(d, x, y, 120 * kh, (255, 255, 255))
        M.rrect(d, x - 22 * kh, y - 75 * kh, x + 22 * kh, y + 75 * kh, 6, M.RED)
        M.rrect(d, x - 75 * kh, y - 22 * kh, x + 75 * kh, y + 22 * kh, 6, M.RED)
    branch_tag(d, "BOX JELLYFISH")
    M.chip(d, 540, 820, "4. ICE PACK", 52, fg=M.DARK, bg=(200, 230, 250), k=ki)
    M.chip(d, 380, 1180, "5. HOSPITAL", 48, k=kh)
    return 540, 1200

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
                     "j_send": sc_send, "j_call": sc_call, "j_vinegar": sc_vinegar,
                     "j_ice": sc_ice, "j_local": sc_local})
