"""Full-body Doug for the WF look (Bryce, 2026-12-28: "make Doug's whole body and not just the upper body so it can
also go with the motions/animations of the story").

Same head, face and red cap as the bust (wf.person with body=True), plus a yellow T-shirt torso, blue shorts, arms
and legs with elbows and knees, and shoes. Flat shapes, no ink lines, like the rest of the look. The poses are the
11 names the cloud plans already use (shorts_a2/kit.py POSES), so no script or plan change is needed.

    doug(d, x, gy, k, pose, t, facing=1, face=None, travel=0.0)
        x, gy   centre of the feet and the ground line (design units)
        k       size: the whole figure is about 775*k design units tall
        pose    stand, smile, worry, shock, point, scratch, hide, sleep, walk, run, swim
        t       seconds since the pose started (drives cycles, jumps and settles)
        facing  1 = right, -1 = left (where the walk goes, where he points, where the cap bill points)
    stride_speed(pose, k)  design units a second that keeps the feet planted in a walk or run

Angles are degrees from straight down; positive swings toward the facing side. Leg: (thigh, knee bend). Arm:
(upper arm, elbow bend). The hip height is solved so the lowest foot stands on the ground, which gives the walk its
natural bob and keeps the feet from sinking or floating.
"""
from __future__ import annotations

import math

import wf as F
import field

THIGH, SHIN, FOOT = 100, 100, 18
UPPER, FORE, HAND = 88, 82, 25
LEG_W, ARM_W = 46, 38
HIP_X, SHOULDER_X = 42, 96
TORSO = 190
SHORTS = (62, 108, 190)
SHOE = (52, 58, 84)
SOLE = (236, 236, 240)

WALK_HZ, WALK_A = 1.6, 24
RUN_HZ, RUN_A = 2.6, 40


def stride_speed(pose, k=1.0):
    """Average forward speed that matches the leg swing, so a walking Doug does not skate."""
    if pose == "walk":
        return 4 * (THIGH + SHIN) * k * WALK_HZ * math.sin(math.radians(WALK_A)) * 0.92
    if pose == "run":
        return 4 * (THIGH + SHIN) * k * RUN_HZ * math.sin(math.radians(RUN_A)) * 0.92
    return 0.0


def _pose(pose, t):
    """Joint angles and extras for one pose at time t."""
    p = dict(legs=[(0, 0), (0, 0)], arms=[(8, 10), (8, 10)], lean=0.0, lift=0.0, dx=0.0, face="calm",
             blink=False, plant=True, sit=False, look=0.5, mirror_arms=False,
             mirror_legs=False)
    br = math.sin(t * 2.2)  # breathing
    if pose == "stand":
        p["arms"] = [(6 + br, 10), (6 - br, 10)]
        p["mirror_arms"] = True
    elif pose == "smile":
        p["face"] = "smile"
        p["arms"] = [(125, 15 + 40 * (0.5 + 0.5 * math.sin(t * 9))), (6, 10)]  # waving, hand out beside the head
    elif pose == "worry":
        p["face"] = "worry"
        p["arms"] = [(35, 125), (35, 125)]  # hands up by the chin
        p["mirror_arms"] = True
        p["dx"] = math.sin(t * 40) * 3
        p["look"] = math.sin(t * 2) * 0.6
    elif pose == "shock":
        p["face"] = "shock"
        j = math.exp(-t * 5)
        p["lift"] = 120 * math.sin(min(t, 0.45) / 0.45 * math.pi) if t < 0.45 else 0.0
        p["arms"] = [(140 - 15 * (1 - j), 12), (140 - 15 * (1 - j), 12)]  # arms flung up in a V
        p["legs"] = [(18 * j + 6, 30 * j + 8), (18 * j + 6, 30 * j + 8)]
        p["lean"] = -8 * j
        p["mirror_arms"] = p["mirror_legs"] = True
    elif pose == "point":
        p["arms"] = [(92, 4), (10, 15)]
        p["look"] = 1.0
    elif pose == "scratch":
        p["face"] = "worry"
        p["arms"] = [(172, 100 + 12 * math.sin(t * 16)), (8, 12)]  # hand scratching the side of the cap
        p["look"] = -0.3
    elif pose == "hide":
        p["face"] = "worry"
        e = F.ease(t / 0.35)
        p["legs"] = [(70 * e, 125 * e), (60 * e, 125 * e)]
        p["arms"] = [(160 * e + 6 * (1 - e), 70 * e), (150 * e + 6 * (1 - e), 80 * e)]  # hands over the head
        p["mirror_arms"] = True
        p["lean"] = 18 * e
        p["dx"] = math.sin(t * 38) * 3 * e
    elif pose == "sleep":
        p.update(face="calm", blink=True, sit=True, plant=False)
        p["legs"] = [(88, 0), (84, 4)]
        p["arms"] = [(-20, 5), (-18, 5)]
        p["lean"] = -14 + 2 * br
    elif pose == "walk":
        ph = 2 * math.pi * WALK_HZ * t
        s, c = math.sin(ph), math.cos(ph)
        p["face"] = "smile"
        p["legs"] = [(WALK_A * s, 6 + 38 * max(0.0, c)), (-WALK_A * s, 6 + 38 * max(0.0, -c))]
        p["arms"] = [(-22 * s, 18), (22 * s, 18)]
        p["lean"] = 3
        p["look"] = 0.8
    elif pose == "run":
        ph = 2 * math.pi * RUN_HZ * t
        s, c = math.sin(ph), math.cos(ph)
        p["face"] = "shock"
        p["legs"] = [(RUN_A * s + 8, 15 + 85 * max(0.0, c)), (-RUN_A * s + 8, 15 + 85 * max(0.0, -c))]
        p["arms"] = [(-48 * s + 10, 85), (48 * s + 10, 85)]
        p["lean"] = 12
        p["lift"] = 14 * abs(c)
        p["look"] = 1.0
    elif pose == "swim":
        ph = 2 * math.pi * 1.4 * t
        p.update(face="worry", plant=False)
        p["arms"] = [(110 + 45 * math.sin(ph), 45), (110 + 45 * math.sin(ph + math.pi), 45)]  # doggy paddle
        p["mirror_arms"] = True
        p["legs"] = [(22 * math.sin(ph * 2), 20), (22 * math.sin(ph * 2 + math.pi), 20)]
        p["lean"] = 10
        p["lift"] = 14 * math.sin(ph)
    return p


def _rot(px, py, ox, oy, deg):
    a = math.radians(deg)
    dx, dy = px - ox, py - oy
    return ox + dx * math.cos(a) - dy * math.sin(a), oy + dx * math.sin(a) + dy * math.cos(a)


def _limb(start, a1, a2, l1, l2, f, k):
    x0, y0 = start
    x1 = x0 + f * math.sin(math.radians(a1)) * l1 * k
    y1 = y0 + math.cos(math.radians(a1)) * l1 * k
    x2 = x1 + f * math.sin(math.radians(a2)) * l2 * k
    y2 = y1 + math.cos(math.radians(a2)) * l2 * k
    return (x1, y1), (x2, y2)


def _leg(d, hip, thigh, knee, f, k, dark):
    kn, an = _limb(hip, thigh, thigh - knee, THIGH, SHIN, f, k)
    skin = F.shade(F.SKIN, 0.86) if dark else F.SKIN
    shorts = F.shade(SHORTS, 0.82) if dark else SHORTS
    mid = (hip[0] + (kn[0] - hip[0]) * 0.55, hip[1] + (kn[1] - hip[1]) * 0.55)
    if (F.PLAN or {}).get("direction")=="field": F.line(d, [mid, kn, an], field.INK, (LEG_W+8)*k)
    F.line(d, [mid, kn, an], skin, LEG_W * k)
    F.line(d, [hip, mid], shorts, (LEG_W + 10) * k)
    # shoe: points the way he faces, sole flat when the shin is upright
    sa = math.radians((thigh - knee) * 0.35)
    fx, fy = an[0] + f * 22 * k * math.cos(sa), an[1] + 14 * k + 22 * k * math.sin(sa) * f * 0
    F.ellipse(d, fx, fy + 4 * k, 44 * k, 14 * k, F.shade(SOLE, 0.85) if dark else SOLE, rot=f * sa)
    F.ellipse(d, fx, fy - 4 * k, 42 * k, 20 * k, F.shade(SHOE, 0.8) if dark else SHOE, rot=f * sa)
    return an


def _arm(d, sh, upper, elbow, f, k, dark):
    el, wr = _limb(sh, upper, upper + elbow, UPPER, FORE, f, k)
    skin = F.shade(F.SKIN, 0.86) if dark else F.SKIN
    shirt = F.shade(F.YEL, 0.82) if dark else F.YEL
    mid = (sh[0] + (el[0] - sh[0]) * 0.5, sh[1] + (el[1] - sh[1]) * 0.5)
    if (F.PLAN or {}).get("direction")=="field": F.line(d, [mid, el, wr], field.INK, (ARM_W+8)*k)
    F.line(d, [mid, el, wr], skin, ARM_W * k)
    F.line(d, [sh, mid], shirt, (ARM_W + 14) * k)
    if (F.PLAN or {}).get("direction")=="field": F.circle(d, wr[0], wr[1], (HAND+4) * k, field.INK)
    F.circle(d, wr[0], wr[1], HAND * k, skin)
    if (F.PLAN or {}).get("direction")=="field": F.circle(d, wr[0]+f*16*k,wr[1]-12*k,10*k,skin)


def _lowest(hip_y, legs, k):
    """How far below the hip the lowest sole reaches for these leg angles."""
    lo = 0.0
    for th, kn in legs:
        y = math.cos(math.radians(th)) * THIGH * k + math.cos(math.radians(th - kn)) * SHIN * k
        lo = max(lo, y)
    return lo + (FOOT + 6) * k


def doug(d, x, gy, k=0.8, pose="stand", t=0.0, facing=1, face=None, clamp=True, stage=None):
    p = _pose(pose, t)
    f = 1 if facing >= 0 else -1
    x += p["dx"]
    if clamp and F.OW > F.OH:  # the whole figure stays inside a zoomed 16:9 frame (lesson 2026-12-27)
        half, m = 200 * k * F.Cam.z, 40
        xs = min(max((x - F.Cam.cx) * F.Cam.z + F.W / 2, m + half), F.W - m - half)
        x = (xs - F.W / 2) / F.Cam.z + F.Cam.cx
    if p["sit"]:
        hip_y = gy - 22 * k
    elif p["plant"]:
        hip_y = gy - _lowest(0, p["legs"], k)
    else:
        hip_y = gy - (THIGH + SHIN + FOOT) * k
    hip_y -= p["lift"] * k
    F.DOUG[0] = True
    lean = p["lean"] * f
    if stage:
        target, lens, _ = stage
        dx,dy = target[0]-x,target[1]-(hip_y-385*k)
        desire = max(-1,min(1,dx/(160*k)))
        yaw = desire*field.ramp((t-.06)/.51)
        gaze = (desire*field.ramp(t/.18), max(-1,min(1,dy/(220*k))))
        lean += 5*yaw*field.ramp((t-.18)/.45) + 1.7*math.sin(4*t)
        if pose not in ("swim","sleep","hide"):
            F.ellipse(d,x,gy+3*k,k*140,k*15,(106,84,82))
    hips = [(x + f * HIP_X * k, hip_y), (x - f * HIP_X * k, hip_y)]  # near leg on the facing side
    sh = [_rot(x + s * SHOULDER_X * k, hip_y - (TORSO - 22) * k, x, hip_y, lean) for s in (f, -f)]
    neck = _rot(x, hip_y - (TORSO - 175) * k, x, hip_y, lean)  # person() neck base sits 175 above its y
    # far limbs first (slightly darker), then the body, then the near limbs
    _arm(d, sh[1], *p["arms"][1], -f if p["mirror_arms"] else f, k, True)
    _leg(d, hips[1], *p["legs"][1], -f if p["mirror_legs"] else f, k, True)
    top = [_rot(x + s * 98 * k, hip_y - TORSO * k, x, hip_y, lean) for s in (-1, 1)]
    bot = [_rot(x + s * 88 * k, hip_y + 8 * k, x, hip_y, lean) for s in (1, -1)]
    F.poly(d, [top[0], top[1], bot[0], bot[1]], F.YEL)
    if stage:
        hx,hy=neck[0]+13*yaw*k,neck[1]-350*k+5*k*math.sin(t*4)
        collar=_rot(x,hip_y-(TORSO-8)*k,x,hip_y,lean)
        F.line(d,[collar,(hx,hy)],field.INK,77*k)
        F.line(d,[collar,(hx,hy)],(229,150,98),63*k)
        F.line(d,[top[0],bot[1],bot[0],top[1]],field.INK,7*k)
        F.poly(d,[_rot(x+(a+20*yaw)*k,hip_y+b*k,x,hip_y,lean)
                  for a,b in [(-9,-137),(29,-137),(4,-103),(31,-103),(-24,-50),(-9,-90),(-32,-90)]],field.LIGHT)
    for s, pt in zip((-1, 1), top):  # rounded shoulders
        F.circle(d, pt[0] - s * 18 * k, pt[1] + 18 * k, 26 * k, F.YEL)
    sb = [_rot(x + s * 92 * k, hip_y - 24 * k, x, hip_y, lean) for s in (-1, 1)]
    sbb = [_rot(x + s * 92 * k, hip_y + 30 * k, x, hip_y, lean) for s in (1, -1)]
    F.poly(d, [sb[0], sb[1], sbb[0], sbb[1]], SHORTS)  # shorts waist
    _leg(d, hips[0], *p["legs"][0], f, k, False)
    if stage:
        # Lock the brim, neck and pupils to the same turned head.
        field.head(F,d,hx,hy,k,face or p["face"],yaw,gaze,lean*.65+4*yaw,
                   p["blink"] or abs(t-1.85)%3.3<.062,t)
        if pose=="point":
            field.inspect(F,d,sh[0],target,k,f,t,lens)
        else:
            _arm(d,sh[0],*p["arms"][0],f,k,False)
        return x,hip_y
    F.person(d, neck[0], neck[1], k, face=face or p["face"], look=p["look"] * f, blink=p["blink"], body=True)
    _arm(d, sh[0], *p["arms"][0], f, k, False)
    return x, hip_y
