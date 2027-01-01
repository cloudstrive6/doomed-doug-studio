"""Camera-aware character and field detail for both portrait and landscape shots."""

import math
from PIL import Image, ImageDraw

INK = (38, 29, 52)
LIGHT = (255, 248, 223)
RED = (211, 46, 54)
SKIN = (255, 215, 161)


def ramp(t):
    u = min(1.0, max(0.0, t))
    return u * u * (3 - 2 * u)


def head(F, d, x, y, k, face, yaw, gaze, tilt, blink, t):
    """Move eyes before the skull, compress the far cheek and rotate the brim around the crown."""
    F.DOUG[0] = True
    import tideframe
    if tideframe.head(F,d,x,y,k,face,yaw,gaze,tilt,blink):
        return
    angle = math.radians(tilt)
    c, s = math.cos(angle), math.sin(angle)

    def at(a, b):
        return x + k * (c * a - s * b), y + k * (s * a + c * b)

    def oval(a, b, w, h, col, edge=0):
        if edge:
            F.ellipse(d, *at(a, b), (w + edge) * k, (h + edge) * k, INK, angle)
        F.ellipse(d, *at(a, b), w * k, h * k, col, angle)

    def line(points, col, w):
        F.line(d, [at(*p) for p in points], col, w * k)

    shock = face == "shock"
    fear = face in ("worry", "shock")
    for side in (-1, 1):
        oval(143 * side - 9 * yaw, 11, 21, 29, SKIN, 6)
    oval(0, 0, 147, 147, (220, 137, 92), 8)
    oval(5, -8, 140, 142, SKIN)
    near = -1 if yaw > 0 else 1
    oval(near * 130, -42, 21, 62, (88, 43, 46))
    for side in (-1, 1):
        a = side * 47 + 47 * yaw
        b = 3 + 5 * side * yaw
        w = (30 if shock else 26) * (1 - 0.23 * yaw * side)
        h = 37 if shock else 32
        if blink or face == "sleep":
            line([(a - 19, b - 3), (a, b + 6), (a + 19, b - 3)], INK, 6)
        else:
            oval(a, b, w, h, LIGHT, 5)
            px = a + gaze[0] * w * 0.43
            py = b + gaze[1] * 13
            oval(px, py, 11, 16, INK)
            oval(px + 3, py - 6, 4, 4, LIGHT)
        lift = -49 - (9 if shock else 0) + side * 5 * math.sin(4 * t)
        line(
            [
                (a - 23, lift + (9 if fear else 2) * -side),
                (a, lift - 7),
                (a + 21, lift + (9 if fear else 2) * side),
            ],
            INK,
            6,
        )
        oval(side * 85 + 32 * yaw, 49, 16, 7, (237, 143, 106))
    lip = 43 * yaw
    if shock:
        oval(lip, 76, 23, 23 + 5 * math.sin(t * 10), INK)
        oval(lip, 86, 13, 6, (249, 105, 114))
    else:
        depth = 17 if face == "smile" else (-14 if fear else 4)
        line(
            [(lip + v, 72 + depth * (1 - (v / 27) ** 2)) for v in range(-27, 28, 3)],
            INK,
            7,
        )
    for rad, col in [(151, INK), (143, (238, 54, 52))]:
        F.poly(
            d,
            [
                at(
                    rad * math.cos(i * math.pi / 32),
                    -76 + 0.8 * rad * math.sin(i * math.pi / 32),
                )
                for i in range(32, 65)
            ],
            col,
        )
    line([(-114, -134), (-90, -160), (-57, -175)], (255, 125, 93), 8)
    oval(-9, -199, 14, 7, RED, 4)
    line([(23 * yaw, -188), (48 * yaw, -132), (46 * yaw, -81)], (175, 39, 54), 5)
    oval(57 * yaw, -128, 26, 26, LIGHT)
    line(
        [
            (57 * yaw - 7, -141),
            (57 * yaw - 7, -115),
            (57 * yaw + 4, -116),
            (57 * yaw + 12, -125),
            (57 * yaw + 12, -133),
            (57 * yaw + 4, -141),
            (57 * yaw - 7, -141),
        ],
        RED,
        6,
    )
    # Lower edge of the crown and visor
    a, b = -138 + min(0, 58 * yaw), 138 + max(0, 58 * yaw)
    line([(a, -77), (b, -77)], INK, 39)
    line([(a, -77), (b, -77)], (186, 37, 49), 26)
    line([(a, -84), (b, -84)], (255, 114, 85), 5)


def reach(shoulder, target, length, side):
    """Equal links with a consistent elbow pole. Never extend beyond the arm span."""
    x, y = shoulder
    dx, dy = target[0] - x, target[1] - y
    dist = math.hypot(dx, dy)
    ux, uy = (dx / dist, dy / dist) if dist else (side, 0)
    half = min(0.995 * length, dist * 0.5)
    bend = side * math.sqrt(max(0, length * length - half * half))
    return (x + half * ux - bend * uy, y + half * uy + bend * ux), (
        x + 2 * half * ux,
        y + 2 * half * uy,
    )


def inspect(F, d, sh, target, k, f, t, lens):
    """Ease out of a resting stance. Grip, handle, glass and magnified image share a pivot."""
    u = ramp((t - 0.08) / 0.53)
    tx, ty = target
    if not lens:
        tx = sh[0] + f * max(110 * k, f * (tx - sh[0]))
        ty = max(sh[1] - 116 * k, min(sh[1] + 140 * k, ty))
    tx = sh[0] + (tx - sh[0]) * u
    ty = sh[1] + (ty - sh[1]) * u + 150 * k * (1 - u)
    angle = math.atan2(ty - sh[1], tx - sh[0])
    ux, uy = math.cos(angle), math.sin(angle)
    if lens:
        tx -= f * 59 * k * u
        ty += 102 * k * u
    el, wr = reach(sh, (tx, ty), 85 * k, f)
    if lens:
        x, y = wr[0] + f * 59 * k, wr[1] - 102 * k
        radius = 77 * k
        xx, yy = F.T(x, y)
        r = max(2, round(F.S(radius)))
        box = (round(xx) - r, round(yy) - r)
        # Refraction samples only the painted stage, before overlays and captions.
        if (
            xx - r >= 0
            and yy - r >= 0
            and xx + r < d._image.width
            and yy + r < d._image.height
        ):
            a = round(r * 0.69)
            patch = d._image.crop(
                (round(xx) - a, round(yy) - a, round(xx) + a, round(yy) + a)
            )
            mask = Image.new("L", (2 * r, 2 * r))
            ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
            d._image.paste(patch.resize(mask.size, Image.BILINEAR), box, mask)
        F.line(d, [wr, (x - f * 38 * k, y + 66 * k)], INK, 25 * k)
        for rad, col, width in [
            (radius, INK, 14),
            (radius, (72, 188, 191), 6),
            (radius - 13 * k, LIGHT, 3),
        ]:
            F.line(
                d,
                [
                    (
                        x + rad * math.cos(i * math.pi / 24),
                        y + rad * math.sin(i * math.pi / 24),
                    )
                    for i in (range(48 + 1) if width != 3 else range(27, 34))
                ],
                col,
                width * k,
            )
    F.line(d, [sh, el, wr], INK, 45 * k)
    F.line(d, [sh, el, wr], SKIN, 31 * k)
    F.line(d, [sh, ((sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2)], F.YEL, 42 * k)
    F.circle(d, *wr, 27 * k, INK)
    F.circle(d, *wr, 20 * k, SKIN)
    if not lens:
        tip = (wr[0] + ux * 39 * k, wr[1] + uy * 39 * k)
        F.line(d, [wr, tip], INK, 21 * k)
        F.line(d, [wr, tip], SKIN, 12 * k)
    for j in (-1, 0, 1):
        F.line(
            d,
            [
                (wr[0] - 9 * k, wr[1] + j * 10 * k),
                (wr[0] + 8 * k, wr[1] + (j * 10 - 3) * k),
            ],
            (191, 111, 75),
            3 * k,
        )


def habitat(F, d, name, t, idx):
    """Layered silhouettes, moving specular detail and contact textures."""
    W = F.W
    count = math.ceil(W / 540)
    drift = 44 * math.sin(t * 0.39)
    if name in ("beach", "sky", "desert"):
        for j in range(count + 1):
            x = j * 510 + drift - 58
            for dx, dy, r in [(0, 0, 80), (73, -21, 63), (136, 4, 44)]:
                F.ellipse(
                    d, x + dx, 501 + (j % 3) * 62 + dy, r, r * 0.35, (255, 241, 214)
                )
        if name == "beach":
            for x in range(-200, W + 300, 520):
                F.poly(
                    d,
                    [
                        (x + drift, 758),
                        (x + 120 + drift, 682),
                        (x + 213 + drift, 722),
                        (x + 272 + drift, 695),
                        (x + 423 + drift, 758),
                    ],
                    (88, 142, 155),
                )
            for j in range(9 * count):
                x = (j * 181 + 35 * math.sin(j + t * 1.7)) % W
                y = 790 + j * 47 % 245
                F.line(d, [(x, y), (x + 26 + j % 4 * 11, y)], (178, 234, 237), 5)
            for j in range(2):
                F.line(
                    d,
                    [
                        (x, 1045 + 23 * j + 9 * math.sin(0.022 * x + t * 2 + j))
                        for x in range(-50, W + 90, 18)
                    ],
                    [(108, 196, 219), (255, 244, 216)][j],
                    21 - j * 8,
                )
        if name != "sky":
            for j in range(count * 26):
                x = j * 191 % W
                y = 1150 + j * 277 % 705
                F.ellipse(d, x, y, 6 + j % 5 * 4, 3, (207, 165, 104))
                F.line(d, [(x - 4, y - 4), (x + 4, y - 4)], (255, 233, 180), 3)
        if name == "beach":
            coast(F, d, t)
    elif name in ("ocean", "swamp", "jungle", "cave", "night"):
        if name == "jungle":
            canopy(F, d, t)
        if name == "ocean":
            reef(F, d, t)
        water = name == "ocean"
        for j in range(count * 18):
            x = (j * 173 + drift + 12 * math.sin(t + j)) % W
            y = 490 + (j * 93 - t * (21 if water else 4)) % 1130
            if water:
                r = 4 + j % 4 * 3
                F.ellipse(d, x, y, r, r, (141, 222, 233))
                F.circle(d, x - r * 0.3, y - r * 0.4, r * 0.28, LIGHT)
            elif name != "cave":
                F.circle(d, x, y, 2 + j % 3, (242, 222, 150))
        for side in (1, -1):
            x = W * (0.5 - side * 0.46)
            for j in range(7):
                h = 150 + (j * 167) % 475
                blade = [
                    (
                        x + side * (j * 33 + 24 * math.sin(i * 0.55 + t + j)),
                        1820 - i * h / 10,
                    )
                    for i in range(11)
                ]
                F.line(d, blade, (13, 76, 83) if water else (30, 62, 58), 18)
                for i in (3, 5, 7):
                    a, b = blade[i]
                    F.ellipse(
                        d,
                        a + side * 24,
                        b - 24,
                        42,
                        15,
                        (29, 125, 122) if water else (63, 114, 70),
                        -0.72 * side,
                    )
    elif name in ("home", "city", "studio"):
        vanish = (W * (0.5 + 0.09 * math.sin(0.58 * t)), 1080)
        col = {
            "home": (186, 135, 101),
            "studio": (211, 167, 129),
            "city": (80, 89, 115),
        }[name]
        for j in range(-count, count + 1):
            F.line(
                d, [(vanish[0] + j * 151, 1540), (vanish[0] + j * 310, 1940)], col, 4
            )
        for y in (1540, 1610, 1710, 1850):
            F.line(d, [(0, y), (W, y)], col, 4)
    elif name in ("body", "skin"):
        for j in range(9 * count):
            x = (j * 167 + drift * 0.4) % W
            y = 1570 + (j * 67) % 310
            F.ellipse(d, x, y, 51, 23, (175, 73, 89), 0.36 * math.sin(t + j))
            F.ellipse(d, x, y, 29, 13, (231, 133, 135), 0.36 * math.sin(t + j))


def atmosphere(folder, tl, plan, poses):
    """Deterministic mono foley, written in short blocks even for full episodes."""
    import wave
    import numpy as np
    from scipy.signal import butter, sosfilt
    from doug_body import WALK_HZ, RUN_HZ

    rate = 48000
    rng = np.random.default_rng(716)
    lines = tl["lines"]

    def start(i):
        return round(rate * (lines[i]["start"] - 0.05)) if i else 0

    with wave.open(str(folder / "field.wav"), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        for i, line in enumerate(plan["source"]["lines"]):
            end = start(i + 1) if i + 1 < len(lines) else round(rate * tl["total"])
            n = max(0, end - start(i))
            buf = np.zeros(n)

            def noise(at, duration, lo, hi, amp, attack, body=0):
                offset = int(at * rate)
                m = min(int(duration * rate), n - offset)
                if m < 3:
                    return
                t = np.arange(m) / rate
                pad = sosfilt(
                    butter(2, [lo, hi], fs=rate, btype="bandpass", output="sos"),
                    rng.normal(size=m),
                )
                pad /= max(1e-6, np.max(abs(pad)))
                if body:
                    pad += 0.52 * np.sin(2 * math.pi * t * (body - 48 * t))
                envelope = np.minimum(1, t / attack) * np.minimum(
                    1, (m / rate - t) / 0.025
                )
                buf[offset : offset + m] += (
                    amp * pad * envelope * np.exp(-t * 3.7 / duration)
                )

            scene = line["scene"]
            name = scene["set"]
            if name in ("beach", "ocean", "jungle", "swamp", "cave"):
                for at in np.arange(0, n / rate, 1.25):
                    noise(
                        at,
                        2.3,
                        80,
                        680 if name in ("ocean", "cave") else 3100,
                        0.009 if name != "jungle" else 0.005,
                        0.5,
                    )
            if (
                i + 1 < len(lines)
                and name == "beach"
                and plan["source"]["lines"][i + 1]["scene"]["set"] == "ocean"
            ):
                noise(max(0, n / rate - 0.47), 0.5, 130, 3500, 0.045, 0.17)
            pose = poses[i]
            if name == "ocean" and pose:
                noise(0.13, 0.65, 145, 730, 0.019, 0.1)
            elif pose in ("walk", "run"):
                from doug_body import stride_speed
                import wf

                dg = scene["doug"]
                k = max(0.62, min(0.9, 0.75 * dg.get("scale", 1.1) / 1.1))
                dist = (
                    abs(dg.get("to_x") - dg.get("x", 0.5)) * wf.W
                    if dg.get("to_x") is not None
                    else 0
                )
                if dist <= 20:
                    dist = 0.18 * 1080 if wf.W == 1080 else 0.12 * wf.W
                for at in np.arange(
                    0.07,
                    min(n / rate, dist / stride_speed(pose, k)),
                    0.5 / (WALK_HZ if pose == "walk" else RUN_HZ),
                ):
                    noise(at, 0.16, 115, 1220, 0.086, 0.004, 180)
            elif pose in ("point", "scratch", "hide"):
                noise(0.08, 0.54, 450, 3200, 0.055, 0.19)
                if pose == "point" and scene.get("actors"):
                    noise(0.56, 0.09, 950, 3800, 0.046, 0.002, 660)
            out.writeframes(
                np.round(np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes()
            )


def dive(F, kit, img, t, boundary, i):
    u = ramp(1 - (boundary - t) / 0.56)
    if not u:
        return
    w, h = img.size
    split = round(h * (1 - u))
    old = F.Cam.cx, F.Cam.cy, F.Cam.z
    F.Cam.cx, F.Cam.cy = F.CAM0
    F.Cam.z = F.ZB
    water = Image.new("RGB", img.size)
    d = ImageDraw.Draw(water)
    kit.SETS["ocean"](water, d, t)
    habitat(F, d, "ocean", t, i + 1)
    F.Cam.cx, F.Cam.cy, F.Cam.z = old
    if split:
        # The rising surface occludes the foreground instead of lifting faces under captions.
        offset = round(0.07 * h * math.sin(u * math.pi))
        img.paste(img.crop((0, offset, w, min(h, offset + split))), (0, 0))
    img.paste(water, (0, split))
    d = ImageDraw.Draw(img)
    if split > 0:
        crest = [
            (
                x,
                split
                + int(h * 0.014 * math.sin(x * 14 / w + t * 6) * math.sin(math.pi * u)),
            )
            for x in range(-12, w + 16, 12)
        ]
        d.line(
            crest,
            fill=(173, 244, 237),
            width=max(1, int(h * 0.015 * math.sin(math.pi * u))),
        )


def companion(F, d, x, y, k, t, flip, shirt):
    # Stand on the same plane as the lead and follow him with a delayed glance.
    k = min(1.4, k)
    f = -1 if flip or x > F.W / 2 else 1
    skin = (181, 109, 77)
    bottom = y + 165 * k
    F.ellipse(d, x, bottom, 97 * k, 11 * k, (107, 83, 75))
    for side in (-1, 1):
        ankle = x + side * 43 * k
        F.line(
            d, [(x + side * 26 * k, y + 37 * k), (ankle, bottom - 18 * k)], INK, 21 * k
        )
        F.ellipse(d, ankle, bottom - 12 * k, 31 * k, 14 * k, INK)
        F.line(
            d,
            [(ankle - 23 * k, bottom - 6 * k), (ankle + 23 * k, bottom - 6 * k)],
            LIGHT,
            4 * k,
        )
    F.rrect(d, x - 68 * k, y - 29 * k, x + 68 * k, y + 57 * k, 14 * k, INK)
    F.rrect(d, x - 72 * k, y - 132 * k, x + 72 * k, y + 15 * k, 20 * k, INK)
    F.rrect(d, x - 66 * k, y - 125 * k, x + 66 * k, y + 8 * k, 17 * k, shirt)
    for j in range(3):
        F.line(
            d,
            [(x - 56 * k, y - (13 + 15 * j) * k), (x + 56 * k, y - (13 + 15 * j) * k)],
            (137, 222, 193),
            6 * k,
        )
    for side in (-1, 1):
        lift = ramp((t - 0.25) / 0.48) if side == f else 0
        a = (x + side * 60 * k, y - 72 * k)
        b = (x + side * 90 * k, y - 15 * k)
        c = (x + side * (90 + 36 * lift) * k, y + (49 - 131 * lift) * k)
        F.line(d, [a, b, c], INK, 21 * k)
        F.line(d, [a, b, c], skin, 13 * k)
        F.circle(d, *c, 15 * k, INK)
        F.circle(d, *c, 11 * k, skin)
    y -= 158 * k + 6 * k * math.sin(t * 4)
    F.circle(d, x, y, 104 * k, INK)
    F.circle(d, x, y, 97 * k, skin)
    for i in range(8):
        F.circle(
            d,
            x + (i - 3.5) * 23 * k,
            y - (60 + 24 * math.sin(i * math.pi / 7)) * k,
            27 * k,
            INK,
        )
    for side in (-1, 1):
        xx = x + (side * 33 + 12 * f) * k
        F.ellipse(d, xx, y, 22 * k, 28 * k, INK)
        F.ellipse(d, xx, y, 18 * k, 24 * k, LIGHT)
        F.ellipse(d, xx + 7 * k * f, y, 9 * k, 14 * k, INK)
        F.line(
            d,
            [
                (xx - 16 * k, y - (37 + 5 * side) * k),
                (xx + 16 * k, y - (37 - 5 * side) * k),
            ],
            INK,
            5 * k,
        )
    F.ellipse(d, x + 9 * f * k, y + 49 * k, 17 * k, (6 + 10 * ramp(t / 0.6)) * k, INK)


def coast(F, d, t):
    """A distant working lighthouse, foam, dune grasses and glints on the water."""
    w = F.W
    x = w * 0.79 + 26 * math.sin(0.77 * t)
    y = 747
    F.poly(
        d,
        [
            (x - 215, y + 19),
            (x - 117, y - 16),
            (x - 57, y - 14),
            (x + 24, y - 42),
            (x + 126, y - 19),
            (x + 236, y + 19),
        ],
        (53, 95, 113),
    )
    F.poly(
        d,
        [(x - 45, y - 22), (x - 29, y - 226), (x + 32, y - 226), (x + 51, y - 22)],
        (255, 228, 175),
    )
    F.poly(
        d,
        [(x + 16, y - 22), (x + 6, y - 226), (x + 32, y - 226), (x + 51, y - 22)],
        (204, 143, 105),
    )
    for i in range(2):
        v = y - 60 - 80 * i
        F.poly(
            d,
            [
                (x - 40 + 6 * i, v),
                (x - 37 + 6 * i, v - 33),
                (x + 44 - 6 * i, v - 33),
                (x + 47 - 6 * i, v),
            ],
            (204, 69, 58),
        )
        F.rrect(d, x - 8, v - 28, x + 6, v - 8, 5, (66, 53, 68))
    F.rrect(d, x - 27, y - 278, x + 27, y - 224, 2, (47, 58, 78))
    F.rrect(d, x - 20, y - 267, x + 20, y - 231, 2, (255, 213, 111))
    F.circle(d, x + 9 * math.sin(t * 3), y - 250, 10, LIGHT)
    F.poly(d, [(x - 48, y - 270), (x, y - 306), (x + 48, y - 270)], (151, 53, 57))
    F.line(d, [(x - 44, y - 224), (x + 45, y - 224)], (59, 49, 66), 10)
    for j in range(3):
        xx = w * 0.15 + 80 * j + 130 * math.sin(0.19 * t)
        yy = 525 + 42 * math.sin(j * 4)
        F.line(
            d,
            [(xx - 22, yy), (xx, yy + 14), (xx + 19, yy + 8 * math.sin(j + t * 4))],
            (49, 80, 101),
            5,
        )
    for j in range(18):
        xx = x + 45 * math.sin(j * 3 + t * 1.8)
        F.line(d, [(xx, 782 + j * 14), (xx + 33, 782 + j * 14)], (255, 226, 165), 3)
    for sign in (-1, 1):
        x = w * 0.5 + sign * (w * 0.49 - 23)
        for j in range(11):
            tip = x + sign * (j - 5) * 32 + math.sin(j + t * 2) * 7
            F.poly(
                d,
                [(x - 26, 1930), (tip, 1610 + 107 * math.sin(j)), (x + 33, 1930)],
                [(66, 97, 76), (74, 127, 88), (151, 156, 76)][j % 3],
            )


def canopy(F, d, t):
    w = F.W
    # Foreground boughs have a faster parallax factor than the distant hills.
    for s in (-1, 1):
        x = w * (0.5 + 0.45 * s) + (w / 2 - F.Cam.cx) * 0.5
        for j in range(4):
            xx = x - s * 123 * j
            h = 460 - 64 * j + 41 * math.sin(j + s)
            F.ellipse(d, xx, 245, 223, h * 0.5, (26, 88, 76))
            for u in range(7):
                a = u * 0.43 + 0.2 + 0.045 * math.sin(t + j)
                F.ellipse(
                    d,
                    xx + 108 * math.cos(a),
                    h - 100 + 68 * math.sin(a),
                    92,
                    36,
                    (34, 107, 83) if u % 2 else (29, 78, 74),
                    a,
                )
            F.line(
                d,
                [
                    (xx + 23 * math.sin(i * 0.32 + t * 0.5), h - 84 + i * (17 + j * 2))
                    for i in range(14)
                ],
                (36, 103, 74),
                6,
            )
        for j in range(20):
            a = j * 1.83 + t * 0.03
            px = x + math.cos(a) * 194
            py = 1550 + j * 17
            F.ellipse(
                d,
                px,
                py,
                125,
                46,
                [(24, 84, 71), (35, 112, 75), (31, 69, 66)][j % 3],
                a,
            )
            F.line(
                d,
                [
                    (px - 95 * math.cos(a), py - 95 * math.sin(a)),
                    (px + 95 * math.cos(a), py + 95 * math.sin(a)),
                ],
                (83, 143, 87),
                4,
            )


def reef(F, d, t):
    w = F.W
    for j in range(round(w / 90)):
        x = j * 91
        y = 1680 + 48 * math.sin(0.015 * x)
        F.ellipse(d, x, y, 100, 54, (36, 84, 111))
        F.ellipse(d, x, y - 16, 87, 31, (52, 105, 121))
        for k in range(3):
            F.ellipse(d, x + k * 27, y - 14 + 13 * math.sin(j * k), 7, 4, (29, 68, 99))
    for sign in (-1, 1):
        x = w * (0.5 + 0.38 * sign)
        for j in range(5):
            x1 = x + sign * (j - 2) * 37
            y = 1617 - 63 * math.sin(j)
            color = (236, 109, 98) if j % 2 else (248, 154, 107)
            F.line(d, [(x, 1740), (x1, 1660), (x1, y)], color, 17)
            F.line(
                d,
                [(x1, y + 45), (x1 + sign * 24, y + 24), (x1 + sign * 24, y - 19)],
                color,
                10,
            )
