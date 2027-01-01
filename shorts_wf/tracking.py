"""Directed V7 shots. World motion, actors and occlusion are rendered at the current audio time."""
from math import sin, cos, pi, hypot, ceil
from functools import lru_cache
import re
import os

from PIL import Image, ImageDraw, ImageColor

import field

LAB = ('samples','comparison','airflow','tunnel','target')

@lru_cache(None)
def color(s):
    return ImageColor.getrgb("#" + s)


def smooth(t):
    u = min(1., max(0., t))
    return u*u*(3-2*u)


def design(plan):
    src = plan["source"]
    lines = src["lines"]
    story = src.get("framework") or {}
    turns = {q["line"] for q in story.get("rehooks", [])}
    beats = {b["from"]: b["beat"] for b in story.get("beats", [])}
    title = src.get("title", "").lower()
    cold = "frog" in title and any(w in title for w in ("froz", "freez", "winter"))
    insect = "mosquito" in title
    result = []
    frozen = False
    for i, row in enumerate(lines):
        sc, ident = row["scene"], row["id"]
        words = row["text"].lower()
        cut = sc["set"]
        # Choose the visual scale from the actual evidence, never a random new location.
        locked = (ident in plan.get("hold_pose", ()) or str(sc.get("label", "")).lower() in
                  ("no pulse", "perfectly still") or "without moving a single muscle" in words)
        if cold:
            if re.search(r"back in autumn|chest starts moving|first breath of spring|begins? to thaw|you.re beginning to thaw|winter survival powers|halfway through celebrating|your trouble begins|you.re standing up", words):
                frozen = False
            if re.search(r"heart just stopped|completely still|final beat of this freeze|no pulse|without a single twitch|heart has stopped|arms have joined your legs", words):
                frozen = True
            locked |= frozen
        if cold and cut in ("swamp", "night"):
            cut = "twilight" if cut == "night" else "tundra"
            if not locked and re.search(r"autumn|fallen|leaves|forest floor|bedroom|leaf litter", words):
                cut = "litter"
            if re.search(r"spring|pond|water|hop|breeding", words) and not locked:
                cut = "melt"
        if cut in ("body", "skin"):
            if cut == "skin":
                cut = "layers"
            elif re.search(r"cell|water|shrink|membrane|neighbour|fluid|urea|ice|frost", words):
                cut = "cell"
            elif re.search(r"sugar|glucose|glycogen|liver", words):
                cut = "sugar"
            else:
                cut = "vessel"
        if cut == "studio":
            cut = "tunnel" if insect else "bench"
        if insect and cut == "tunnel":
            if "skin" in words:
                cut="samples"
            elif "orange" in words and "green" in words:
                cut="comparison"
            elif re.search(r"\bred dot\b",words):
                cut="target"
            elif "carbon dioxide" in words:
                cut="airflow"
            elif "colored dots" in words:
                cut="tunnel"
        beat = ("hook" if i == 0 else "payoff" if i == len(lines)-1 or ident == story.get("reward")
                else "question" if ident in turns or words.endswith("?") else "reveal" if
                "chapter_title" in row or ident in beats else "action")
        subject = "creature" if sc.get("actors") else "face"
        if cut in ("cell", "sugar", "tunnel", "layers", "vessel"):
            subject = "detail"
        if beat == "hook":
            shot = "open"
        elif beat in ("payoff", "question"):
            shot = "reaction"
        elif beat == "reveal":
            shot = "pull"
        elif sc.get("doug", {}).get("pose") in ("walk", "run", "swim"):
            shot = "track"
        elif subject == "detail":
            shot = ("macro", "pull", "track")[i % 3]
        else:
            shot = ("push", "track", "reaction", "pull", "orbit")[i % 5]
        if result and result[-1]["shot"] == shot and beat == "action":
            shot = "pull" if shot != "pull" else "push"
        prev = result[-1]["set"] if result else ""
        join = "cut"
        if i and prev != cut:
            if cut in ("cell", "vessel", "sugar", "layers", "airflow", "target", "samples"):
                join = "dive"
            elif prev in ("cell", "vessel", "sugar", "layers"):
                join = "surface"
            elif cut in ("tundra", "litter", "twilight", "melt", "jungle", "swamp"):
                join = "trunk"
            else:
                join = "pass"
        elif i and i % 3 == 1 and beat == "action":
            join = "travel"
        # Give the viewer an unobstructed reverse angle between travelling joins.
        if i>1 and result[-1]["join"]!="cut" and beat!="reveal" and len(lines)>24:
            join="cut"
        if i and beat == "payoff":
            join = "cut"
        result.append(dict(set=cut, shot=shot, beat=beat, join=join, subject=subject, still=locked))
    if plan.get("cinema") in (8, 9):
        import staging
        board = staging.direct(plan, result)
        return staging.sequence(plan,board) if plan["cinema"]==9 else board
    return result


def camera(F, K, i, u, t):
    seq = F.PLAN["board"]
    shot = seq[i]["shot"]
    landscape = F.OW > F.OH
    sc = F.PLAN["source"]["lines"][i]["scene"]
    hero = sc.get("doug") or {"x": .22}
    dx = hero.get("x", .5)
    fx = (sc.get("actors") or [{"from": (.72 if dx < .5 else .28, .58)}])[0]["from"][0]
    if shot == "track" and hero.get("to_x") is not None:
        dx += (hero["to_x"] - dx)*smooth(u*1.4)
    z0, z1 = {"reveal": (1.09,1.38), "steady":(1.08,1.08), "arc":(1.11,1.32), "sightline":(1.46,1.2), "open": (2.28, 1.22), "track": (1.32, 1.63), "pull": (2.04, 1.16),
              "reaction": (1.46, 2.12), "macro": (1.28, 2.23), "orbit": (1.75, 1.31),
              "push": (1.14, 1.89)}[shot]
    if seq[i]["still"] and len(sc.get("actors", [])) >= 2:
        z0, z1 = 1.43, 1.15
    if not landscape:
        z0, z1 = 1+(z0-1)*.49, 1+(z1-1)*.49
    if seq[i].get("framing") and not seq[i]["still"]:
        # Vary height and scale across a continuing exchange.
        angle = seq[i]["framing"]
        if angle == "reverse":
            z0,z1 = (1.86,1.33) if landscape else (1.37,1.09)
        elif angle == "insert":
            z0,z1 = (1.31,2.11) if landscape else (1.18,1.46)
    # Retain directional velocity through a run of related shots.
    s = .30*u+.70*smooth(u)
    zoom = z0+(z1-z0)*s
    pull = shot in ("open", "pull")
    close = 1-s if pull else s
    follow = (dx-.5)*(.43+.42*close)
    if shot in ("track", "macro", "orbit"):
        follow = (dx-.5)*.47*(1-s)+(fx-.5)*.53*s
    arc = sin(t*.68 + .1)*.115
    x = F.W*(.5+follow+arc*(.95-.58*close))
    y = (1090 if landscape else 1010)+54*sin(t*.88)
    if F.PLAN.get("cinema")==9:
        if shot=="steady":
            return F.W*.5, F.H*.5, 1.04
        axis=1 if fx>=dx else -1
        if len(sc.get("actors",[]))>1 or (not hero.get("pose") and sc.get("actors")):
            # Keep a moving group in view. Move toward the first subject on its insert.
            actors=sc["actors"]
            targets=[((1-s)*a["from"][0]+s*(a.get("to") or a["from"])[0],
                      (1-s)*a["from"][1]+s*(a.get("to") or a["from"])[1]) for a in actors]
            tx,ty=targets[0] if shot=="macro" else tuple(sum(v)/len(v) for v in zip(*targets))
            if shot=="macro":
                zoom=1.19+.52*s
            elif shot in ("open","reaction","track"):
                zoom=1.12+.23*(1-s if shot=="open" else s)
            x=F.W*(.5+(tx-.5)*.84)
            y=F.H*(.5+(ty-.5)*.74)
        elif shot=="reveal":
            y=F.H*(.47+.085*s)
            x=F.W*(.5+axis*.086*s)
        elif shot=="sightline":
            y=F.H*(.59-.085*s)
            x=F.W*(.5+axis*(.105-.16*s))
        elif shot=="arc":
            y=F.H*(.525-.048*sin(pi*s))
            x=F.W*(.5+axis*(s-.5)*.135)
            zoom+=.085*sin(pi*s)
        elif shot=="macro":
            x=F.W*(.5+(fx-.5)*.78*s)
        reach=max(0,.5-.5/zoom)
        x=max((.5-reach)*F.W,min((.5+reach)*F.W,x))
        y=max(F.H/(2*zoom),min(F.H-F.H/(2*zoom),y))
    # Avoid trimming the cap in an extreme close-up.
    if seq[i]["still"]:
        if len(sc.get("actors", [])) >= 2:
            x = F.W*(.5+.022*sin(t*.9))
        y += 108
    elif shot in ("reaction", "open", "push") and hero.get("pose") not in ("hide", "sleep"):
        y -= 86*close
    if sc.get("set") not in ("body", "skin", "studio", "swamp", "night"):
        reach = max(0, .5-.5/zoom)
        x = max((.5-reach)*F.W, min((.5+reach)*F.W, x))
        y = max(F.H/(2*zoom), min(F.H-F.H/(2*zoom), y))
    return x, y, zoom


def set_camera(F, cam):
    F.Cam.cx, F.Cam.cy, F.Cam.z = cam


def neutral(F):
    set_camera(F, (F.W/2, F.H/2, 1.0))


def ring(F, d, x, y, r, col, thickness):
    p, q = F.T(x, y)
    radius = F.S(r)
    d.ellipse((p-radius, q-radius, p+radius, q+radius), outline=color(col), width=max(1, round(F.S(thickness))))


def tree(F, d, x, y, r, tint, snow):
    F.line(d, [(x,y),(x,y-r*.65)], color(tint), .051*r)
    for j in range(4):
        a = y-r*(.14+.19*j)
        w = r*(.24-.035*j)
        top = a-r*.43
        F.poly(d, [(x-w,a),(x,top),(x+w,a),(x+.4*w,a-.04*r),(x,a+.015*r),
                   (x-.47*w,a-.023*r)], color(tint))
        if snow:
            F.poly(d, [(x-w,a),(x,top),(x+.80*w,a-.08*r),(x+.17*w,a-.18*r),
                       (x+.02*w,a-.11*r),(x-.28*w,a-.16*r)], color(snow))


def north(F, img, d, loc, t, pan, ice):
    w, h = F.W, F.H
    night, autumn, spring = loc=="twilight", loc=="litter", loc=="melt"
    sky, light, far, near, floor = (
        ("101f47","528ab1","294574","182e58","9fc8e9") if night else
        ("e98f5d","ffe6ac","b25b42","603748","da7838") if autumn else
        ("4cbfc3","fff3bc","539678","155261","75d3be") if spring else
        ("3678ac","f9e7cd","6e9db9","234769","d9f4ff"))
    F.vgrad(img, color(sky), color(light), 0, 1160)
    F.rrect(d, -10,1157,w+10,h+10,0,color(floor))
    sx = (w*.73-pan*.16+190)%(w+380)-190
    F.circle(d, sx,552,148,color("fff5c4"))
    if night:
        F.circle(d, sx+49,501,128,color("355885"))
        for j in range(40):
            F.circle(d,(j*173-pan*.08)%w, (j*231)%800, 2+j%4, color("d6f8ff"))
    first = int(pan*.18//710)
    for j in range(first-2,first+ceil(w/710)+3):
        x = j*710-pan*.18
        y = 460+110*sin(j*18)
        F.poly(d,[(x-820,1180),(x,y),(x+730,1180)],color(far))
        F.poly(d,[(x-252,y+221),(x,y),(x+243,y+238),(x+83,y+154),
                  (x+36,y+208),(x-60,y+118)],color("d8eeef" if not autumn else "ffd689"))
    for layer in range(2):
        step = (147,345)[layer]
        drift = (pan*(.38+.3*layer))%step
        for j in range(-1,ceil(w/step)+3):
            x = j*step-drift
            y = 1160+80*layer+45*sin((x+pan*.68)*.003)
            height = (410+layer*310)*(1+.22*sin((x+pan*(.38+.3*layer))*.008))
            tree(F,d,x,y,height,near if layer else far,
                 ("bcdded" if not night else "7eaccf") if layer and not (spring or autumn) else None)
    for j in range(3):
        pts = [(x,1110+j*185+64*sin(.003*x+pan*.002+j*2)) for x in range(-100,w+151,90)]
        F.poly(d,pts+[(w+120,h+10),(-100,h+10)], color(
            (["efb764","e78d43","bc5534"] if autumn else ["75d9ca","49acc1","2f819f"] if spring else
             ["8bbddd","b5dbf2","e7f6ff"] if not night else ["527ea9","76a4d0","adcfed"])[j]))
    for j in range(45):
        x = (j*389-pan*.88)%(w+190)-95
        y = 1250+(j*137)%690
        if autumn:
            F.ellipse(d,x,y,46,13,color(("9a463b","ffcb59","ce592e")[j%3]),sin(j*4))
        else:
            F.ellipse(d,x,y,17+(j*27)%60,5,color("96dce4" if spring else "ffffff"))
    if ice and not autumn:
        for j in range(76):
            F.circle(d,(j*213-pan*.44+t*(34+j%17))%(w+50)-25,
                     (j*379+t*(72+j%80))%h,3+j%6,color("f5ffff"))


def prism(F,d,x,y,k):
    # Hollow ice frame. The pose remains readable through the cut faces.
    def shape(points, tint):
        F.poly(d, [(x+a*k,y+b*k) for a,b in points],color(tint))
    shape([(-382,25),(-411,-439),(-236,-824),(108,-879),(371,-666),(412,-80),(309,22)],"7fc4e4")
    shape([(-349,-46),(-360,-419),(-218,-770),(90,-829),(318,-640),(353,-107),(278,-37)],"4697c7")
    shape([(-411,-439),(-236,-824),(108,-879),(-137,-692)],"d5fbff")
    shape([(108,-879),(371,-666),(412,-80),(278,-530)],"a4e8ff")
    shape([(-382,25),(-411,-439),(-310,-159),(309,22)],"b1efff")
    for a,b in [(-242,-610),(261,-373),(-318,-265)]:
        for dx,dy in [(9,47),(-29,-6),(25,-29)]:
            F.line(d,[(x+a*k,y+b*k),(x+(a+dx)*k,y+(b+dy)*k)],color("f4ffff"),7*k)

def lab(F,d,img,t,pan,tunnel):
    w,h=F.W,F.H
    F.vgrad(img,color("112948"), color("397597"))
    for j in range(-1,ceil(w/310)+2):
        x=j*310-(pan*.38)%310
        F.rrect(d,x,100,x+299,1410,14,color("214564"))
        for k in range(3):
            F.rrect(d,x+32,321+330*k,x+260,599+330*k,22,color("356687"))
            for n in range(4):
                F.circle(d,x+80+38*n,385+330*k,9,color("75e7ce" if (j+k+n)%3 else "ffcc66"))
    F.rrect(d,-50,1320,w+50,h+20,0,color("153750"))
    for j in range(-12,13):
        x=w*.5+j*300-(pan%300)
        F.line(d,[(w*.5+(x-w*.5)*.4,1320),(x,h)],color("2e526d"),5)
    for y in [1360,1465,1620,1850]:
        F.line(d,[(0,y),(w,y)],color("347391"),6)
    if tunnel:
        for y in (622,1356):
            F.line(d,[(0,y),(w,y)], color("06192c"),70)
            F.line(d,[(0,y-8),(w,y-8)],color("85ebf5"),10)
        for j in range(36):
            x = (j*413+t*365-pan*.57)%(w+240)-150
            y = 690+((j*107)%590)+18*sin(t*2+j)
            F.line(d,[(x,y),(x+34+j%7*18,y)],color("70c7d6"),4)


def micro(F,d,img,t,pan,loc,still):
    w,h=F.W,F.H
    cool=loc=="cell"
    F.vgrad(img,color("172750" if cool else "671c48"),color("5579ae" if cool else "e76568"))
    for side in (-1,1):
        for j in range(2):
            points=[(x,960+side*(590+130*j+92*sin(.0037*x+pan*.0024+t*.24))) for x in range(-180,w+201,60)]
            F.poly(d,points+[(w+200,960+side*1140),(-180,960+side*1140)],color(
                (("43619e","193868") if cool else ("ac3059","7c214a"))[j]))
    for j in range(27):
        flow=0 if still else t*(75+j%5*38)
        x=(j*477+flow-pan*(.45+.13*(j%4)))%(w+370)-185
        y=370+(j*197)%1180+(0 if still else sin(t*.86+j*4)*48)
        r=42+34*sin(j*11)
        if cool or loc=="sugar":
            hexagon(F,d,x,y,r*.46,"ffbc51" if not cool else "70accd",t*.19+j)
        else:
            for k,c in [(1,"b02747"),(.87,"f75c62"),(.53,"c12e50")]:
                F.ellipse(d,x,y,r*k,r*k*.61,color(c),j*1.3+flow*.0009,20)
    if loc=="layers":
        for j in range(3):
            pts=[(x,780+j*145+48*sin((x+pan)*.006)) for x in range(-70,w+101,52)]
            F.poly(d,pts+[(x,y+150) for x,y in reversed(pts)],color(("ffc495","ee876c","c85168")[j]))
        for x in range(-2,ceil(w/160)+2):
            a=x*160-pan%160
            y=780+48*sin((a+pan)*.006)
            F.line(d,[(a,y),(a-24,y-86),(a-45,y-132)],color("602b47"),9)


def hexagon(F,d,x,y,r,tint,a=0):
    F.poly(d,[(x+cos(a+i*pi/3)*r,y+sin(a+i*pi/3)*r) for i in range(6)],color(tint))


def specimen(F,d,loc,x,y,r,u,t,words):
    # Use one consistently marked cell as the camera's point of reference.
    if loc=="cell":
        shrink = re.search("shrink|leaves|losing|smaller|lost|leaving",words)
        thaw = re.search("returns|thaw|back in|melting",words)
        flow = smooth(u*1.35) if shrink else (1-smooth(u*1.35) if thaw else .25)
        radius=r*(.94-.22*flow)
        for size,c in [(1.04,"152448"),(1,"a9fbec"),(.94,"56c6cc"),(.87,"3499b2")]:
            F.circle(d,x,y,radius*size,color(c))
        F.circle(d,x-radius*.18,y+radius*.1,.38*radius,color("255c92"))
        F.circle(d,x-radius*.23,y+radius*.06,.17*radius,color("74a6df"))
        for j in range(12):
            a=j*2.4+t*.22
            k=radius*(.52+.22*sin(j))
            F.circle(d,x+k*cos(a),y+k*sin(a),r*.043,color("abf8ec"))
        if shrink or thaw:
            for j in range(7):
                a=j*pi*2/7+.1
                v=r*(.46+flow*.97)
                F.circle(d,x+cos(a)*v,y+sin(a)*v,.075*r,color("d8fdff"))
        if re.search("ice|freez|frost|cold",words):
            for j in range(6):
                a=j*pi/3
                xx,yy=x+r*1.28*cos(a),y+r*1.28*sin(a)
                hexagon(F,d,xx,yy,r*.19,"daffff",a)
                hexagon(F,d,xx,yy,r*.13,"90d3fc",a)
    if loc=="sugar":
        for j in range(6):
            a=j*2.4
            k=.67*r*(1-smooth(u*.93)) if "store" in words else r*(.34+.62*smooth(u))
            xx,yy=x+k*cos(a),y+k*sin(a)
            hexagon(F,d,xx,yy,r*.32,"ac582f",a+u)
            hexagon(F,d,xx,yy-r*.03,r*.27,"ffd060",a+u)
            F.circle(d,xx-r*.08,yy-r*.11,r*.05,color("fff2ba"))
    if loc=="tunnel":
        swatches=["f3bc93","a76749","653629","ce8a5c"] if "skin" in words else (
            ["57af73","fff6db"] if "green" in words and "orange" not in words else
            ["fa4844","ff943b","62ad62","fffbee"] if re.search("dots|orange|color|green",words)
            else ["ef4139","fffbee"])
        for j,c in enumerate(swatches):
            xx=x+(j-(len(swatches)-1)/2)*r*1.66/len(swatches)
            rad=.66*r/len(swatches)
            F.circle(d,xx,y,rad+8,color("12283c"))
            F.circle(d,xx,y,rad,color(c))


def foreground(F,d,loc,t,pan):
    w,h=F.W,F.H
    cold=loc in ("tundra","twilight","melt","litter")
    if cold and os.environ.get("WF_TIDEFRAME"):
        # Independent depth planes keep the distant mountain ridge anchored.
        for j in range(28):
            near=j%3==0
            x=(j*977-pan*(1.4 if near else .34)+41*sin(t*1.7+j))%(w+48)-24
            y=(j*713+t*(211 if near else 86))%(h+44)-22
            if 380 < y < 1010 and .12*w < x < .88*w:
                continue
            F.circle(d,x,y,6 if near else 3,color("fff5d4" if loc in ("litter","melt") else "ffffff"))
    if cold or loc in ("swamp","jungle","beach","ocean"):
        for j in range(15):
            x=(j*327-pan*1.35)%(w+400)-200
            y=1900+sin(j*1.1)*45 if cold else 1848+sin(j*1.1)*70
            for k in range(3):
                a=j*1.8+k*.9+.09*sin(t*1.7)
                tint=("31627c","225069","4c8096") if cold else ("0e4949","113a3d","307369")
                F.ellipse(d,x+64*cos(a),y+59*sin(a),131,23,color(tint[k]),a,18)
    if loc in ("vessel","sugar","cell","layers"):
        for j in range(4):
            x=(j*1317-pan*1.8)%(w+750)-375
            F.ellipse(d,x,h-24+sin(j)*64,247,113,color("2a3c70" if loc=="cell" else "95254d"),j*.54)


def marsh(F,img,d,t,pan):
    w=F.W
    F.vgrad(img,color("6c4771"),color("ffba73"),0,1180)
    F.rrect(d,-10,1177,w+10,F.H+10,0,color("246c79"))
    a=.68*w-pan*.08
    a=(a+260)%(w+520)-260
    F.circle(d,a,832,231,color("ffde87"))
    for j in range(14):
        x=(361*j-pan*.27)%(w+480)-240
        F.ellipse(d,x,547+j*211%290,200,12,color("ef9982"))
    for layer in range(3):
        u=pan*(.24+layer*.12)
        col=color(("a75866","593e60","163f54")[layer])
        for j in range(-1,ceil(w/156)+2):
            x=j*156-u%156
            y=1025+layer*73+93*sin(x*.006+u*.006)
            F.ellipse(d,x,y,152,132,col)
            F.rrect(d,x-86,min(y,1225),x+86,1230,0,col)
    for j in range(48):
        x=(433*j-pan*.82)%(w+220)-110
        y=1260+j*233%640+9*sin(t*2+j)
        F.ellipse(d,x,y,27+j*13%88,4+j%3,color(("81c5b0","439199","f1b474")[j%3]))
    for j in range(36):
        x=(209*j-pan*.66+12*sin(t+j))%w
        F.circle(d,x,770+j*149%460+24*sin(t*1.3+j),4+2*sin(t*3+j),color("ffe798"))


def chamber(F,d,w,h,u,t,wide):
    # Recede through a row of portal frames. The nearest steel lip passes the lens.
    x=w*.5+.22*w*sin(.86*t)
    y=h*.55+83*sin(t*.9)
    for j in range(5):
        a=((j+.32*t)%5)/5
        r=.14+.94*a*a
        x0,y0=x*(1-r),y*(1-r)
        x1,y1=x+(w-x)*r,y+(h-y)*r
        for inset,c,lw in [(0,"16334a",22), (12,"54b1c4",5)]:
            F.line(d,[(x0+inset,y0),(x0+inset,y1),(x1-inset,y1),(x1-inset,y0),(x0+inset,y0)],color(c),lw)
    for j in range(16):
        a=j*2*pi/16
        F.line(d,[(x+cos(a)*72,y+sin(a)*72),(x+cos(a)*177,y+sin(a)*177)],color("5298ab"),16)
    F.circle(d,x,y,64,color("15273d"))


def sample_panel(F,d,loc,t,u,sc,words,wide):
    w,h=F.W,F.H
    # Wind-tunnel cross section, control target and colour comparisons.
    q=smooth(u*.98)
    lab=(sc.get("label","")+" "+words).lower()
    if loc=="airflow":
        chamber(F,d,w,h,u,t,wide)
        for j in range(26):
            a=j*2.4
            r=78+(j*123+245*t)%655
            x=w*.5+cos(a)*r
            y=h*.53+sin(a)*r
            F.line(d,[(x,y),(x+cos(a)*49,y+sin(a)*49)],color("a7f4ed"),7)
    if loc=="samples":
        swatches=["ffceac","db9467","ad684b","734133"]
        for j,c in enumerate(swatches):
            x=w*(.23+.18*j+.055*sin(t*.8))
            y=1030+92*sin(2.7*u+j*1.3)
            a=min(225,w*.081)
            F.rrect(d,x-a,y-195,x+a,y+195,25,color("10293f"))
            F.rrect(d,x-a+9,y-185,x+a-9,y+162,19,color(c))
            F.line(d,[(x-a*.59,y+99),(x+a*.59,y+99)],color("ebc4a8"),5)
    if loc=="comparison":
        red=u<.52
        colors=["f24a42","ff943b","fffbed"] if red else ["4dac64","fffbed"]
        for j,c in enumerate(colors):
            x=w*(.50+(j-(len(colors)-1)/2)*.29)
            y=980
            r=min(235,w*.119)*(.84+.16*sin(u*6.28)**2)
            F.circle(d,x,y,r+17,color("13273f"))
            F.circle(d,x,y,r,color(c))
            ring(F,d,x,y,r+29,"86bcbf",5)
    if loc=="target":
        for j,c in enumerate(["ef4345","fffbe5"]):
            x=w*(.29+.43*j+.12*q)
            y=1015+81*sin(t*1.2)
            r=min(w*.139,248)*(.76+.5*q)
            F.circle(d,x,y,r+18,color("102940"))
            F.circle(d,x,y,r,color(c))
            if j==0:
                ring(F,d,x,y,r+33+25*sin(t*2),"ffd672",6)
    if loc=="tunnel":
        specimen(F,d,"tunnel",w*.5+.11*w*sin(t*.79),1030, min(485,w*.405)*(.78+.34*q),u,t,words)


def scene(F,K,img,i,t,offset=0):
    d=ImageDraw.Draw(img)
    lo,hi=F.shot_bounds(i)
    duration=max(.1,hi-lo)
    lt=max(0,min(t-lo,duration))
    u=lt/duration
    shot=F.PLAN["board"][i]
    row=F.PLAN["source"]["lines"][i]
    loc,still=shot["set"],shot["still"]
    sc=row["scene"]
    w,h=F.W,F.H
    wide=F.OW>F.OH
    if shot.get("action")=="glider":
        import glider
        glider.draw(F,d,img,i,t,u,offset)
        return
    x,y,z=camera(F,K,i,u,t)
    if os.environ.get("WF_TIDEFRAME") and not still and shot["shot"] != "steady":
        # Match the lens and camera path on both sides of a continuous travel join.
        for n, delta in [(i,t-lo),(i+1,t-hi)]:
            if 0<n<len(F.PLAN["board"]) and abs(delta)<.35 and F.PLAN["board"][n]["join"]=="travel":
                prior=F.PLAN["board"][n-1]
                following=F.PLAN["board"][n]
                if prior["still"] or following["still"] or "steady" in (prior["shot"],following["shot"]):
                    continue
                end=F.shot_bounds(n)[0]
                a=camera(F,K,n-1,1.,end)
                b=camera(F,K,n,0.,end)
                r=smooth(.5+delta/.7)
                weight=smooth(1-abs(delta)/.35)
                x,y,z=[v+(aa+(bb-aa)*r-v)*weight for aa,bb,v in zip(a,b,(x,y,z))]
                z+=.052*weight
    pan=(x-w*.5)+144*t+offset*w
    neutral(F)
    if shot.get("action") == "school" and not wide:
        import school
        school.render(F,K,img,d,i,t,u,offset)
        return
    if shot.get("action") == "chase" and wide:
        import staging
        staging.chase(F,d,img,shot,t,u,offset)
        return
    if loc in ("tundra","twilight","melt","litter"):
        north(F,img,d,loc,t,pan,loc in ("twilight","tundra"))
    elif loc in ("cell","sugar","layers","vessel"):
        micro(F,d,img,t,pan,loc,still)
    elif loc=="swamp":
        marsh(F,img,d,t,pan)
    elif loc in LAB or loc=="bench":
        lab(F,d,img,t,pan,loc in LAB)
        if loc in LAB:
            sample_panel(F,d,loc,t,u,sc,row["text"].lower(),wide)
    else:
        set_camera(F,(x+offset*w*.33,y,z))
        K.SETS[sc["set"]](img,d,t)
        field.habitat(F,d,sc["set"],t,i)
    set_camera(F,(x+offset*w*.26,y,z))
    if shot.get("action") == "exchange":
        import staging
        if staging.exchange(F,K,img,d,i,t,lt,duration,offset,shot,sc):
            neutral(F)
            foreground(F,d,loc,t,pan)
            return
    hero=sc.get("doug")
    actors=sc.get("actors") or []
    px=(hero or {}).get("x",.22)
    if not wide and hero:
        px=max(.245,min(.755,px))
    if wide and loc in ("cell","sugar","tunnel"):
        px=.25 if px < .5 else .75
    # Establish the relationship before tracking toward a detail.
    side=1 if px < .5 else -1
    ax,ay=((actors or [{"from":[px+.24*side,.52]}])[0]["from"])
    fx=x+(w*.19/z)*side
    fy=y+50
    if loc in ("cell","sugar"):
        if not wide:
            fx=x
            fy=y-125/z
        magnification = 1 if loc=="cell" else .75+.65*(smooth(u) if shot["shot"]!="pull" else 1-smooth(u))
        specimen(F,d,loc,fx,fy,(410 if wide else 288)/z*magnification,u,t,row["text"].lower())
    order=list(enumerate(actors))
    if F.PLAN.get("cinema")==9 and not wide and not still:
        order.sort(key=lambda item:-item[1].get("size",1))
    for j,a in order:
        if loc in ("tunnel","cell","sugar") and a["kind"] in ("blob","person"):
            continue
        target=dict(a)
        target.pop("label",None)
        if loc in ("cell","layers","sugar","vessel") and a["kind"] in ("frog","person","bird","beast"):
            # Body shots are cutaways, never animals inside a blood vessel.
            continue
        if loc in LAB and a["kind"]=="mosquito":
            xx=w*(.11+.79*smooth(u)) if loc!="target" else w*(.78-.37*smooth(u))
            yy=(1390-145*smooth(u) if loc=="target" else 1480+34*sin(t*2.7+j))
            neutral(F)
            for m in range(min(a.get("count",1),3)):
                F.mosquito(d,xx-122*m+70*j,yy-27*m+41*j,
                           (.71 if not wide else 1.19)*(.75+.45*sin(pi*u)),t+.42*m,flip=loc=="target")
            set_camera(F,(x+offset*w*.26,y,z))
            continue
        elif loc=="swamp" and a["kind"]=="mosquito" and not wide:
            neutral(F)
            xx=w*(.78+.095*sin(t*1.82))
            yy=864+144*sin(t*2.14)
            F.mosquito(d,xx,yy,1.17+.34*sin(t*1.8),t,flip=True)
            if i==0 and u>.5:
                for v in range(8):
                    travel=(u*4+v*.122)%1
                    ring(F,d,w*(.34+travel*.30),1080-133*travel+36*sin(v+5*u),5+14*travel,"c7f9fd",4)
            set_camera(F,(x+offset*w*.26,y,z))
            continue
        elif loc in ("tundra", "twilight", "litter", "melt") and a["kind"]=="frog":
            slot=(a["from"][0]-.5)*1.14
            if still and len(actors)==1 and wide:
                slot=.305 if px<=.5 else -.305
            gx=(x+slot*w/z)/w
            target["from"]=[gx,.734]
            if a.get("to"):
                target["to"]=[gx+(a["to"][0]-a["from"][0])*.52,.734]
            target["size"]=min(1.95,a.get("size",1)*1.38)
        elif not wide:
            target["from"]=[max(.15,min(.85,a["from"][0])),a["from"][1]]
            if F.PLAN.get("cinema")==9 and not still:
                # Frame the entire trajectory, using the same transform on both endpoints.
                scale=min(a.get("size",1), (1.58 if len(actors)>1 else 2.15)/max(1,z*.8))
                target["size"]=scale
                pad=min(.38,(189*scale*z+12)/w)
                bounds=[((point[0]*w-x)*z/w+.5) for point in (a["from"],a.get("to") or a["from"])]
                span=max(bounds)-min(bounds)
                fit=min(1.,(1-2*pad)/max(.001,span))
                start=max(pad,min(1-pad-span*fit,min(bounds)))
                for key,pos in zip(("from","to"),bounds):
                    if a.get(key):
                        target[key]=[x/w+(start+(pos-min(bounds))*fit-.5)/z,a[key][1]]
        K.draw_actor(d,target,.8 if still and a["kind"]=="frog" else lt+.32,duration+.32,j,0,.38)
    if loc in LAB and not hero and not still:
        neutral(F)
        if shot.get("framing"):
            import staging
            staging.bust(F,d,w*.19 if i%2 else w*.81,1550,1.16 if wide else .78,t,u,
                         1 if i%2 else -1,shot["framing"]=="reaction",-.7)
            return
        # Let Doug follow the evidence with his eyes instead of a fixed corner reaction.
        k=.84 if wide else .65
        side_x=268 if i%2 else w-268
        head_y=1650 if wide else 1610
        F.rrect(d,side_x-148*k,head_y+104*k,side_x+148*k,h+100,64,color("fac532"))
        F.line(d,[(side_x,head_y+85*k),(side_x,head_y+152*k)],color("efab69"),73*k)
        field.head(F,d,side_x,head_y+sin(t*3)*6,k,"worry" if i%3 else "shock",
                   (.65 if i%2 else -.65),(.66 if i%2 else -.66,-.81),sin(t*1.4)*6,t%3.8<.09,t)
    if hero or still:
        dg=dict(hero or {})
        if loc=="swamp":
            neutral(F)
            for j in range(4):
                y0=1530+j*100
                F.rrect(d,-80,y0,w+80,y0+95,3,color(("885542","a56643")[j%2]))
                for n in range(9):
                    xx=(n*481-pan*1.5)%(w+110)-65
                    F.line(d,[(xx,y0+40),(xx+62,y0+38)],color("714037"),6)
            set_camera(F,(x+offset*w*.26,y,z))
            dg["y"]=min(.845,(y+(.36*h)/z)/h)-.13
        dg["x"]=px
        pose=F.PLAN["blocking"][i] or "stand"
        dg["pose"]="sleep" if still else pose
        dg["scale"]=1.24 if wide else 1.12
        if loc in ("cell","sugar","tunnel") and not wide:
            dg["scale"]=.93
            dg["y"]=.765
        if still and loc in ("tundra","twilight","litter"):
            gx=px*w
            if wide:
                half=180*F.Cam.z+40
                gx=(min(w-half,max(half,(gx-F.Cam.cx)*z+w/2))-w/2)/z+F.Cam.cx
            gy=min(1585,h*(dg.get("y",K.GROUND)+.13))
            prism(F,d,gx,gy,.91)
        target=(ax*w,ay*h) if actors else (fx,fy)
        if loc in ("cell","sugar","tunnel"):
            target=(fx,fy)
        if pose=="point" and hero and not still and len(actors)==1 and actors[0]["kind"] in ("insect","fly","mosquito","worm","larva","spider","crab") and not actors[0].get("label"):
            # Reserve inspection for a target within arm's reach.
            distance=hypot(ax*w-px*w,ay*h-1020)
            lens=180<distance<275 and actors[0].get("motion")=="still" and not wide
        else:
            lens=False
        K.draw_doug(d,dg,0 if still else lt,duration,None,sc["set"],(target,lens,target[0]))
    neutral(F)
    foreground(F,d,loc,t,pan)

def illustration_label(text):
    """Keep animated examples distinct from actual footage or a documented experiment."""
    key = re.sub(r"[^a-z]+", " ", str(text).lower()).strip()
    if key in {"control trial","control experiment","controlled trial"}:
        return "Comparison"
    if key in {"field footage","real footage","actual footage","live footage"}:
        return "Animation"
    return text


def labels(F,d,i,t):
    # Keep typography sensor-fixed, independent of the world camera.
    neutral(F)
    row=F.PLAN["source"]["lines"][i]
    sc=row["scene"]
    wide=F.OW>F.OH
    w=F.W
    a,b=F.shot_bounds(i)
    local=t-a
    words=F.TL["lines"][i]["words"]
    def stamp(text,y,when,tint,size):
        if not text or t<when:
            return
        k=F.pop(t,when,.21)
        if F.PLAN.get("cinema") in (8,9):
            text=illustration_label(text)
        text=text.upper()
        factor=min(1.,(w*.84)/(max(1,len(text))*size*.76))
        F.chip(d,w/2,y,text,size*factor,F.NAVY if tint=="ffcf52" else F.WHITE,color(tint),k)
    if i==0 and not (sc.get("card") or {}).get("type") in ("check","cross"):
        question=F.PLAN["title"].split("#")[0].strip()
        if not wide and len(question)>25 and len(question.split())>1:
            parts=question.split()
            split=min(range(1,len(parts)),key=lambda n:abs(len(" ".join(parts[:n]))-len(" ".join(parts[n:]))))
            stamp(" ".join(parts[:split]),528,a-.3,"172741",58)
            stamp(" ".join(parts[split:]),630,a-.3,"c63746",58)
            stamp(sc.get("label"),755,a+1.7,"ffcf52",45)
            return
        stamp(question,344 if wide else 518,a-.3,"172741",78 if wide else 49)
        if local<1.25:
            return
    base=(500 if not wide else 317) if i else (647 if not wide else 471)
    label=sc.get("label")
    card=sc.get("card",{}).get("value")
    key=sc.get("big") or card
    actor_label=next((v.get("label") for v in sc.get("actors",[]) if v.get("label")),None)
    if F.PLAN["board"][i].get("action")=="chase" and actor_label in ("Intact link","Link offline"):
        actor_label=None
    if not label:
        label=actor_label
    elif actor_label and actor_label!=label:
        stamp(actor_label,1260 if not wide else 1550,a+.52,"172741",45)
    card_data=sc.get("card") or {}
    if card_data.get("type") in ("check","cross","meter","counter"):
        import wfkit
        if F.PLAN.get("cinema") in (8,9) and card_data.get("value"):
            card_data=dict(card_data,value=illustration_label(card_data["value"]))
        wfkit.card(d,card_data,local,b-a,min(.4,(b-a)*.2))
        key=sc.get("big") if not label else None
    if F.PLAN["board"][i]["set"]=="comparison" and local/(b-a)<.52:
        label, key = None, None
    onset=words[min(len(words)-1,len(words)//3)]["s"] if words else a
    stamp(label,base,max(onset,a+1.23 if not i else a+.18),"ffcf52",59 if wide else 49)
    if key and key!=label:
        stamp(str(key),base+(130 if wide else 121),a+.4,"c63746",68 if wide else 52)


def render(F,K,img,i,t):
    a,b=F.shot_bounds(i)
    board=F.PLAN["board"]
    # A foreground edge carries the camera between the two live, independently drawn spaces.
    n=i+1 if i+1<len(board) and b-t<.36 else i if i and t-a<.36 else None
    if n is not None and board[n]["join"]!="cut":
        boundary=F.shot_bounds(n)[0]
        span=min(.35,(F.shot_bounds(n)[1]-boundary)*.23,(boundary-F.shot_bounds(n-1)[0])*.23)
        u=smooth(.5+(t-boundary)/(2*max(.001,span)))
    else:
        u=0.
    if 0<u<1:
        kind=board[n]["join"]
        if kind=="occlude":
            # A near-field root covers the frame before changing location.
            # At the midpoint the entire old subject is masked.
            outgoing=u<.5
            scene(F,K,img,n-1 if outgoing else n,t,.16*(u if outgoing else u-1))
            neutral(F)
            w,h=F.W,F.H
            edge=w*(1.31-2.84*u)
            d=ImageDraw.Draw(img)
            for shift,tint in [(0,"326466"),(.04,"12384a"),(.09,"092739")]:
                x=edge+shift*w
                F.poly(d,[(x,0),(x+w*1.24,0),(x+w*1.36,h),(x+w*.08,h)],color(tint))
            labels(F,d,i,t)
            return
        inward=kind in ("dive","surface")
        direction=1 if n%4 < 2 else -1
        scene(F,K,img,n-1,t,0 if inward else direction*u)
        nxt=Image.new("RGB",img.size)
        scene(F,K,nxt,n,t,0 if inward else direction*(u-1))
        neutral(F)
        d=ImageDraw.Draw(img)
        w,h=F.W,F.H
        if inward:
            mask=Image.new("L",img.size)
            m=ImageDraw.Draw(mask)
            x=w*(.5+.13*sin(n*1.7)*(1-u))
            y=h*(.54-.04*u)
            r=hypot(w,h)*.58*u**1.32
            v=F.B*F.SS
            m.ellipse(((x-r)*v,(y-r)*v,(x+r)*v,(y+r)*v),fill=255)
            img.paste(nxt,(0,0),mask)
            ring(F,d,x,y,r,"8a2448" if kind=="dive" else "2f6189",max(2,min(r*.18,72)))
            ring(F,d,x,y,r,"ff9391" if kind=="dive" else "c1fcff",max(2,min(r*.025,12)))
        else:
            seam=(w+480)*(1-u)-240 if direction==1 else (w+480)*u-240
            sx=int(max(0,min(img.width,seam*F.B*F.SS)))
            box=(sx,0,img.width,img.height) if direction==1 else (0,0,sx,img.height)
            img.paste(nxt.crop(box),box)
            if kind=="trunk" or board[n]["set"] in ("twilight","litter","tundra","melt","swamp","jungle"):
                F.poly(d,[(seam-95,0),(seam+212,0),(seam+77,h),(seam-195,h)],color("142f45"))
                F.line(d,[(seam+123,0),(seam+49,570),(seam+12,1470),(seam-58,h)],color("254858"),41)
                for j in range(6):
                    F.ellipse(d,seam+(153 if j%2 else -102),230+j*282,162,43,color("235069"),.6 if j%2 else -.6)
            else:
                F.line(d,[(seam+50,0),(seam-35,h)],color("12304a"),164)
                F.line(d,[(seam+31,0),(seam-54,h)],color("28708b"),21)
    else:
        scene(F,K,img,i,t)
    labels(F,ImageDraw.Draw(img),i,t)
